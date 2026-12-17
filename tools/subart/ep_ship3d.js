/* v6.78 — 3D 선박 그림(잠망경). Blender로 모델링한 배를 사각 10° 간격으로 미리 구워 두고,
   보는 사각에 가장 가까운 장을 고른다. 빛·거리·날씨는 그릴 때 입힌다(채색 실루엣과 같은 공식).
   그림이 없는 함종은 지금의 2D 그림을 그대로 쓴다. */
(function () {
  'use strict';
  const D = window.EP_SHIP3D_DATA || {};
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const mix = (a, b, t) => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t];
  const IMG = {};            // cls -> [Image per view]
  function imgs(cls) {
    const d = D[cls]; if (!d) return null;
    if (!IMG[cls]) IMG[cls] = d.views.map(v => { const im = new Image(); im.src = 'data:image/webp;base64,' + v.src; return im; });
    return IMG[cls];
  }
  const EXPO = { clear: 1, haze: 0.93, fog: 0.86, gale: 0.74, squall: 0.7 };
  const HOR = { clear: [150, 170, 181], haze: [168, 172, 168], fog: [146, 152, 151], gale: [92, 102, 108], squall: [82, 94, 102] };
  const NIGHT = [8, 11, 15];
  function light(P) {
    const wx = HOR[P.wx] ? P.wx : 'clear';
    const night = clamp(+P.night || 0, 0, 1), n = clamp((night - 0.35) / 0.4, 0, 1);
    const dusk = P.dusk != null ? +P.dusk : Math.exp(-Math.pow((night - 0.5) / 0.14, 2)) * (wx === 'clear' ? 1 : 0.5);
    let hor = P.hor && P.hor.length === 3 ? P.hor : mix(mix(HOR[wx], wx === 'clear' ? [16, 25, 34] : [11, 15, 19], n), [206, 128, 78], dusk * 0.55);
    const vis = clamp(+P.vis || 1, 0.2, 1);
    let hz = 1 - Math.exp(-Math.max(0, P.range) / (6800 * vis));
    if (wx === 'fog') hz = Math.min(1, hz * 1.3);
    hz = clamp(hz * 0.9, 0, 0.9);
    const q = (v, s) => Math.round(v * s) / s;
    return { expo: q(EXPO[wx], 50), dusk: q(dusk, 20), n: q(n * 0.85, 40), hz: q(hz, 40),
             hor: hor.map(c => Math.round(c / 3) * 3) };
  }
  const cache = new Map();
  function tinted(cls, i, im, E) {
    const key = cls + i + '|' + E.expo + '|' + E.dusk + '|' + E.n + '|' + E.hz + '|' + E.hor.join(',');
    let cv = cache.get(key); if (cv) return cv;
    cv = document.createElement('canvas'); cv.width = im.naturalWidth; cv.height = im.naturalHeight;
    const c = cv.getContext('2d');
    c.drawImage(im, 0, 0);
    /* 노출 · 해질녘 붉은 기 — 곱하기로 입히고 원래 알파로 다시 오려 낸다 */
    const k = 0.8 * (1 - 0.55 * E.dusk), m = [255 * E.expo * k, 255 * E.expo * k, 255 * E.expo * k];
    if (E.dusk > 0.02) { m[0] *= 1 + 0.18 * E.dusk; m[1] *= 1 - 0.04 * E.dusk; m[2] *= 1 - 0.2 * E.dusk; }
    c.globalCompositeOperation = 'multiply';
    c.fillStyle = 'rgb(' + m.map(v => Math.round(clamp(v, 0, 255))).join(',') + ')'; c.fillRect(0, 0, cv.width, cv.height);
    c.globalCompositeOperation = 'destination-in'; c.drawImage(im, 0, 0);
    c.globalCompositeOperation = 'source-atop';
    if (E.n > 0) { c.globalAlpha = E.n; c.fillStyle = 'rgb(' + NIGHT.join(',') + ')'; c.fillRect(0, 0, cv.width, cv.height); }
    if (E.hz > 0) { c.globalAlpha = E.hz; c.fillStyle = 'rgb(' + E.hor.join(',') + ')'; c.fillRect(0, 0, cv.width, cv.height); }
    if (cache.size > 80) cache.clear();
    cache.set(key, cv);
    return cv;
  }
  /* v: getPeriscopeVisuals 항목(aob·mirror·range·silClass). o: {x, waterline, pxPerDeg, paint}. 그렸으면 true */
  function draw(ctx, v, o) {
    const cls = v.silClass, d = D[cls];
    if (!d || v.aob == null || !window.EP_SHIP3D.enabled) return false;
    const L = imgs(cls), i = clamp(Math.round(v.aob / d.step), 0, L.length - 1), im = L[i], mv = d.views[i];
    if (!im.complete || !im.naturalWidth) return false;
    const s = (d.R0 / Math.max(30, v.range)) * (o.pxPerDeg / d.ppd);
    const w = mv.w * s, h = mv.h * s;
    if (h < 3) return false;
    const P = o.paint || {};
    const cv = tinted(cls, i, im, light({ wx: P.wx, night: P.night, dusk: P.dusk, hor: P.hor, vis: P.vis, range: v.range }));
    /* 기준점 — 배 중심의 흘수선. 렌더는 뱃머리가 오른쪽이다; 반대쪽에서 보면 좌우를 뒤집는다 */
    const ax = (v.mirror ? mv.ax : mv.w - mv.ax) * s, y = o.waterline - mv.ay * s;
    ctx.save();
    ctx.globalAlpha = 1;
    ctx.imageSmoothingEnabled = true; ctx.imageSmoothingQuality = 'high';
    if (v.mirror) ctx.drawImage(cv, o.x - ax, y, w, h);
    else { ctx.translate(o.x - ax + w, y); ctx.scale(-1, 1); ctx.drawImage(cv, 0, 0, w, h); }
    ctx.restore();
    return true;
  }
  let enabled = true;
  try { enabled = localStorage.getItem('ep.ship3d') !== '0'; } catch (e) {}
  /* ── 옵션 — 배 그림: 3D / 저사양(2D) ── */
  function buildOpt() {
    const anchor = document.getElementById('epPeriFxOpt') || document.getElementById('voiceOptV6241');
    if (!anchor || document.getElementById('epShip3dOpt')) return;
    const LLx = (k, e, j) => (window.Lang && Lang.get && Lang.get() === 'en') ? e : (window.Lang && Lang.get && Lang.get() === 'ja') ? j : k;
    const d = document.createElement('div'); d.className = 'startOpt'; d.id = 'epShip3dOpt';
    d.innerHTML = '<label>' + LLx('배 그림', 'Ship art', '艦船の絵') + '</label><div class="lampRow">' +
      '<button class="mini" data-s3="1">' + LLx('3D — 사각대로 보임', '3D — true angle on the bow', '3D — 実際の方位角') + '</button>' +
      '<button class="mini" data-s3="0">' + LLx('저사양 — 2D 그림', 'Low spec — 2D art', '軽量 — 2Dの絵') + '</button></div>' +
      '<div class="startOptNote">' + LLx('3D 그림이 있는 함종만 바뀝니다. 느린 기기에선 「저사양」.', 'Only classes with 3D art change. Use Low spec on slow devices.', '3Dの絵がある艦種だけ変わります。遅い端末では「軽量」。') + '</div>';
    anchor.parentNode.insertBefore(d, anchor.nextSibling);
    const sync = () => d.querySelectorAll('[data-s3]').forEach(b => b.classList.toggle('on', (b.dataset.s3 === '1') === enabled));
    d.addEventListener('click', e => { const b = e.target.closest('[data-s3]'); if (!b) return; window.EP_SHIP3D.enabled = b.dataset.s3 === '1'; sync(); });
    sync();
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', () => setTimeout(buildOpt, 0), { once: true }); else setTimeout(buildOpt, 0);
  window.EP_SHIP3D = { version: '6.78.0', draw, classes: () => Object.keys(D),
                       get enabled() { return enabled; }, set enabled(x) { enabled = !!x; try { localStorage.setItem('ep.ship3d', x ? '1' : '0'); } catch (e) {} } };
})();
