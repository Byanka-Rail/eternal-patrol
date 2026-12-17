/* v6.87 — 결과 화면: 격침한 배와 추적한 배의 사진, 그리고 「실제로 일어난 일」 3D 복기.
   전투 중에는 아무것도 하지 않는다. 판이 끝나 결과 화면이 열릴 때만 G.replay.truth 를 읽는다.
   사진은 잠망경 3D 그림(EP_SHIP3D_DATA)을 그대로 쓰고, 없으면 옆모습 선화로 대신한다. */
(function EP_V687_DEBRIEF() {
  'use strict';
  const $ = id => document.getElementById(id);
  const U = () => window.UBOAT;
  const LANG = () => { try { return window.Lang && Lang.get ? Lang.get() : 'ko'; } catch (e) { return 'ko'; } };
  const T = (ko, en, ja) => { const l = LANG(); return l === 'en' ? (en || ko) : l === 'ja' ? (ja || ko) : ko; };
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const d2r = d => d * Math.PI / 180;
  const norm = a => ((a % 360) + 360) % 360;
  const adiff = (a, b) => { let d = norm(b - a); if (d > 180) d -= 360; return d; };
  const esc = s => String(s == null ? '' : s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  const mmss = t => { t = Math.max(0, Math.round(t)); return Math.floor(t / 60) + ':' + String(t % 60).padStart(2, '0'); };

  /* ─────────── 그림 ─────────── */
  const IMGS = {};
  function spriteFor(cls, aob) {
    const D = window.EP_SHIP3D_DATA || {}, d = cls && D[cls];
    if (!d) return null;
    const i = clamp(Math.round(Math.abs(aob) / d.step), 0, d.views.length - 1);
    const key = cls + ':' + i;
    let im = IMGS[key];
    if (!im) { im = new Image(); im.decoding = 'async'; im.src = 'data:image/webp;base64,' + d.views[i].src; IMGS[key] = im; }
    return { im: im, v: d.views[i], d: d };
  }
  const ready = im => im && im.complete && im.naturalWidth > 0;
  const loaded = im => new Promise(r => { if (ready(im)) r(); else { im.onload = () => r(); im.onerror = () => r(); setTimeout(r, 1500); } });

  /* 옆모습 선화 — 3D 그림이 없는 함종(뱃머리 +x, 흘수선 y=0) */
  const SHAPE = {
    mer: { hull: [[-0.50,-0.10],[-0.47,-0.16],[-0.35,-0.16],[-0.35,-0.12],[0.30,-0.12],[0.30,-0.17],[0.45,-0.17],[0.53,-0.19],[0.47,0.05],[-0.45,0.05]],
           boxes: [[-0.07,-0.27,0.17,0.15],[-0.02,-0.36,0.07,0.09]] },
    esc: { hull: [[-0.50,-0.08],[0.04,-0.08],[0.04,-0.13],[0.47,-0.13],[0.54,-0.16],[0.47,0.05],[-0.46,0.05]],
           boxes: [[0.06,-0.28,0.13,0.15],[-0.10,-0.25,0.08,0.17]] },
  };
  function lineShip(c, x, y, len, kind, dir, fill, stroke) {
    const S = SHAPE[kind] || SHAPE.mer, X = v => x + v * len * dir, Y = v => y + v * len;
    c.save(); c.fillStyle = fill; c.strokeStyle = stroke; c.lineWidth = Math.max(1, len / 90); c.lineJoin = 'round';
    c.beginPath(); S.hull.forEach((q, i) => i ? c.lineTo(X(q[0]), Y(q[1])) : c.moveTo(X(q[0]), Y(q[1]))); c.closePath(); c.fill(); c.stroke();
    for (const b of S.boxes) { const a = X(b[0]), z = X(b[0] + b[2]); c.beginPath(); c.rect(Math.min(a, z), Y(b[1]), Math.abs(z - a), b[3] * len); c.fill(); c.stroke(); }
    c.restore();
  }
  const isWar = u => !!(u && (u.kind === 'escort' || u.category === 'warship'));
  /* 비슷한 함종 — 정확히 맞히지 못했어도 같은 갈래면 △ (구축함 ↔ 호위함, 경순 ↔ 중순, 상선 ↔ 유조선) */
  const FAMILY = { ESCORT: 'small', DESTROYER: 'small', LIGHT_CRUISER: 'cruiser', HEAVY_CRUISER: 'cruiser',
                   CARRIER: 'air', SEAPLANE_CARRIER: 'air', MERCHANT: 'trade', TANKER: 'trade', BATTLESHIP: 'capital' };

  /* ─────────── 사진 한 장 ───────────
     잠망경으로 찍은 기록 사진처럼 — 바랜 색, 입자, 모서리 그늘. 격침된 배는 기울어 가라앉고 연기를 올린다. */
  async function photo(u, sunk, W, H, seed) {
    const cv = document.createElement('canvas'); cv.width = W; cv.height = H;
    const c = cv.getContext('2d');
    let rs = (seed || 7) >>> 0; const rnd = () => ((rs = (rs * 1664525 + 1013904223) >>> 0) / 4294967296);
    const hz = H * 0.56;
    let g = c.createLinearGradient(0, 0, 0, hz);
    g.addColorStop(0, '#8d999c'); g.addColorStop(1, '#c9cfcb'); c.fillStyle = g; c.fillRect(0, 0, W, hz);
    g = c.createLinearGradient(0, hz, 0, H); g.addColorStop(0, '#5d6a6e'); g.addColorStop(1, '#2e383b'); c.fillStyle = g; c.fillRect(0, hz, W, H - hz);
    c.strokeStyle = 'rgba(220,226,222,.25)'; c.lineWidth = 1;
    for (let i = 0; i < 26; i++) { const y = hz + 3 + Math.pow(rnd(), 1.6) * (H - hz); const x = rnd() * W, l = 6 + rnd() * 26 * (y / H);
      c.beginPath(); c.moveTo(x, y); c.lineTo(x + l, y); c.stroke(); }
    const cls = u.classRef && u.classRef.id;
    const sp = spriteFor(cls, 72);
    const wl = hz + H * 0.13;
    const tilt = sunk ? d2r(sunk.tilt) : 0, drop = sunk ? sunk.drop : 0;
    if (sp) await loaded(sp.im);
    c.save();
    /* 가라앉는 배는 물 아래가 보이지 않는다 */
    if (sunk) { c.beginPath(); c.rect(0, 0, W, wl + 2); c.clip(); }
    if (sp && ready(sp.im)) {
      const s = (W * 0.74) / sp.v.w;
      const w = sp.v.w * s, h = sp.v.h * s;
      c.translate(W / 2, wl + drop * h); c.rotate(tilt);
      c.drawImage(sp.im, -sp.v.ax * s, -sp.v.ay * s, w, h);
    } else {
      c.translate(W / 2, wl + drop * W * 0.1); c.rotate(tilt);
      lineShip(c, 0, 0, W * 0.72, isWar(u) ? 'esc' : 'mer', 1, '#3d4548', '#20272a');
    }
    c.restore();
    if (sunk) {
      /* 기름 불 · 연기 */
      const fx = W / 2 + (sunk.tilt > 0 ? -1 : 1) * W * 0.12;
      for (let i = 0; i < 16; i++) {
        const k = i / 16, x = fx + (rnd() - 0.5) * W * 0.18 - k * W * 0.22, y = wl - k * H * 0.62 - rnd() * 8, r = 8 + k * 30 + rnd() * 8;
        const sg = c.createRadialGradient(x, y, 0, x, y, r);
        sg.addColorStop(0, 'rgba(38,38,38,' + (0.55 - k * 0.3).toFixed(2) + ')'); sg.addColorStop(1, 'rgba(38,38,38,0)');
        c.fillStyle = sg; c.beginPath(); c.arc(x, y, r, 0, 7); c.fill();
      }
      const fg = c.createRadialGradient(fx, wl - 2, 0, fx, wl - 2, 18); fg.addColorStop(0, 'rgba(255,196,120,.9)'); fg.addColorStop(1, 'rgba(255,120,40,0)');
      c.fillStyle = fg; c.beginPath(); c.arc(fx, wl - 2, 18, 0, 7); c.fill();
    }
    /* 잠망경 눈금 */
    c.strokeStyle = 'rgba(20,20,20,.55)'; c.lineWidth = 1;
    c.beginPath(); c.moveTo(0, hz); c.lineTo(W, hz); c.moveTo(W / 2, hz - 10); c.lineTo(W / 2, hz + 10); c.stroke();
    for (let k = -4; k <= 4; k++) { if (!k) continue; const x = W / 2 + k * W * 0.1; c.beginPath(); c.moveTo(x, hz - 4); c.lineTo(x, hz + 4); c.stroke(); }
    /* 바랜 사진 — 세피아, 입자, 그늘 */
    const out = document.createElement('canvas'); out.width = W; out.height = H;
    const o = out.getContext('2d');
    try { o.filter = 'sepia(.55) contrast(1.08) brightness(.98)'; } catch (e) {}
    o.drawImage(cv, 0, 0); o.filter = 'none';
    const id = o.getImageData(0, 0, W, H), px = id.data;
    for (let i = 0; i < px.length; i += 4) { const n = (rnd() - 0.5) * 26; px[i] += n; px[i + 1] += n; px[i + 2] += n; }
    o.putImageData(id, 0, 0);
    const vg = o.createRadialGradient(W / 2, H / 2, Math.min(W, H) * 0.35, W / 2, H / 2, Math.max(W, H) * 0.72);
    vg.addColorStop(0, 'rgba(0,0,0,0)'); vg.addColorStop(1, 'rgba(0,0,0,.55)'); o.fillStyle = vg; o.fillRect(0, 0, W, H);
    return out;
  }

  /* ─────────── 결과 화면 ─────────── */
  function unitsAll(g) { return (g.convoy && g.convoy.ships || []).concat(g.escorts || []); }
  function className(u) { return (u.classRef && (u.classRef.ko || u.classRef.name)) || u.name || u.id; }
  function typeLabel(id) { const W = window.WARSHIPS; return id && W && W.TYPES && W.TYPES[id] ? W.TYPES[id].label : null; }
  function closest(R, uid) {
    let best = null;
    for (const f of R.truth || []) {
      const row = (f.s || []).find(r => r[0] === uid) || (f.e || []).find(r => r[0] === uid);
      if (!row) continue;
      const d = Math.hypot(row[1] - f.b[0], row[2] - f.b[1]);
      if (best == null || d < best) best = d;
    }
    return best;
  }
  async function buildGallery() {
    const ov = $('ovEnd'); if (!ov) return;
    const g = U() && U().state && U().state(); if (!g || !g.replay) return;
    let box = $('epDebrief');
    if (box) box.remove();
    box = document.createElement('div'); box.id = 'epDebrief';
    const anchor = $('btnReplay'); if (!anchor) return;
    anchor.parentNode.insertBefore(box, anchor);
    const all = unitsAll(g);
    const sunk = all.filter(u => (u.kind === 'escort' ? u.sunk : (u.alive === false && u.sinkT != null)));
    const seen = new Set();
    const tracked = [];
    for (const c of g.contacts || []) {
      if (!c.unitId || seen.has(c.unitId)) continue;
      const u = all.find(z => z.id === c.unitId); if (!u) continue;
      seen.add(c.unitId);
      if (sunk.includes(u)) continue;
      tracked.push({ c: c, u: u });
    }
    const hasTruth = (g.replay.truth || []).length > 1;
    /* 한 장 요약은 늘 만들 수 있다 */
    let html = '';
    if (sunk.length) html += '<h4>' + T('격침한 배', 'Ships sunk', '撃沈した艦船') + '</h4><div class="epRow" id="epDbSunk"></div>';
    if (tracked.length) html += '<h4>' + T('추적한 배 — 우리가 본 것과 실제', 'Ships tracked — what we thought and what they were', '追跡した艦船 — 判断と実際') + '</h4><div class="epRow" id="epDbTrk"></div>';
    html += '<button class="go" id="epDbCard" type="button">' + T('결과 한 장 이미지', 'One-page result image', '結果を一枚の画像に') + '</button>';
    if (hasTruth) html += '<button class="go" id="epDbTruth" type="button">' + T('3D 복기 — 실제로 일어난 일', '3D replay — what really happened', '3D再現 — 実際に起きたこと') + '</button>';
    box.innerHTML = html;
    if (hasTruth) $('epDbTruth').addEventListener('click', () => openTruth(g));
    $('epDbCard').addEventListener('click', () => openSummary());
    const card = (cv, title, lines) => {
      const d = document.createElement('div'); d.className = 'card';
      cv.className = 'ph'; d.appendChild(cv);
      const t = document.createElement('div'); t.className = 'cap';
      t.innerHTML = '<b>' + esc(title) + '</b>' + lines.map(l => '<span>' + l + '</span>').join('');
      d.appendChild(t); return d;
    };
    let k = 1;
    for (const u of sunk) {
      const ph = await photo(u, { tilt: (k % 2 ? 1 : -1) * (5 + (k * 3) % 7), drop: 0.18 + (k % 3) * 0.06 }, 300, 170, 1000 + k * 77);
      const when = u.sinkT != null ? mmss(u.sinkT) : null;
      const row = $('epDbSunk'); if (!row) return;
      row.appendChild(card(ph, u.name || className(u), [
        esc(className(u)) + (u.tonnage ? ' · ' + Math.round(u.tonnage).toLocaleString() + T('톤', ' t', 't') : ''),
        when ? T('격침 ', 'sunk at ', '撃沈 ') + when : T('격침', 'sunk', '撃沈')]));
      k++;
    }
    for (const it of tracked) {
      const { c, u } = it;
      const ph = await photo(u, null, 300, 170, 2000 + k * 53);
      const guessId = c.ident ? (c.ident.saved || c.ident.top) : null;
      const guess = typeLabel(guessId) || (c.classification === 'ESCORT' ? T('호위함', 'escort', '護衛艦') : c.classification === 'MERCHANT' ? T('상선', 'merchant', '商船') : T('미상', 'unknown', '不明'));
      const real = typeLabel(u.shipType) || (isWar(u) ? T('군함', 'warship', '軍艦') : T('상선', 'merchant', '商船'));
      const guessWar = guessId ? isWar({ category: window.WARSHIPS && WARSHIPS.TYPES[guessId] ? WARSHIPS.TYPES[guessId].category : null })
                             : c.classification === 'ESCORT' ? true : c.classification === 'MERCHANT' ? false : null;
      const ok = guessId ? (guessId === u.shipType ? true : (FAMILY[guessId] && FAMILY[guessId] === FAMILY[u.shipType]) ? 'near' : false)
                         : (guessWar == null ? null : guessWar === isWar(u));
      const cl = closest(g.replay, u.id);
      const row = $('epDbTrk'); if (!row) return;
      row.appendChild(card(ph, c.id + ' — ' + (u.name || className(u)), [
        T('우리 판단 ', 'We thought ', '判断 ') + '<i>' + esc(guess) + '</i>' + (ok === true ? ' <em class="ok">✓</em>' : ok === 'near' ? ' <em class="near">△ ' + T('비슷한 함종', 'close', '近い') + '</em>' : ok === false ? ' <em class="no">✗</em>' : ''),
        T('실제 ', 'Actually ', '実際 ') + '<i>' + esc(className(u)) + '</i> · ' + esc(real) + (u.tonnage ? ' · ' + Math.round(u.tonnage).toLocaleString() + T('톤', ' t', 't') : ''),
        cl != null ? T('가장 가까이 ', 'closest ', '最接近 ') + Math.round(cl).toLocaleString() + 'm' : '']));
      k++;
    }
  }

  /* ─────────── 3D 복기 ─────────── */
  let V = null;
  function lerpRow(a, b, f) { return a && b ? [a[0], a[1] + (b[1] - a[1]) * f, a[2] + (b[2] - a[2]) * f, a[3] + adiff(a[3], b[3]) * f, b[4], b[5]] : (a || b); }
  function frameAt(R, t) {
    const F = R.truth; if (!F.length) return null;
    let lo = 0, hi = F.length - 1;
    if (t <= F[0].t) return { f: F[0], n: F[0], k: 0 };
    if (t >= F[hi].t) return { f: F[hi], n: F[hi], k: 0 };
    while (hi - lo > 1) { const m = (lo + hi) >> 1; if (F[m].t <= t) lo = m; else hi = m; }
    return { f: F[lo], n: F[hi], k: (t - F[lo].t) / Math.max(1, F[hi].t - F[lo].t) };
  }
  function openTruth(g) {
    const R = g.replay; if (!R || !R.truth || R.truth.length < 2) return;
    let ov = $('epTruth3D');
    if (!ov) { ov = document.createElement('div'); ov.id = 'epTruth3D'; document.body.appendChild(ov); }
    ov.innerHTML =
      '<canvas id="epT3c"></canvas>' +
      '<div class="top"><b>' + T('3D 복기 — 실제로 일어난 일', '3D replay — what really happened', '3D再現 — 実際に起きたこと') + '</b>' +
      '<span id="epT3t">0:00</span><button type="button" id="epT3x">' + T('닫기', 'Close', '閉じる') + '</button></div>' +
      '<div class="ev" id="epT3ev"></div>' +
      '<div class="bot"><input type="range" id="epT3s" min="0" max="1000" value="0">' +
      '<div class="btns"><button type="button" id="epT3p">▶</button>' +
      '<button type="button" data-sp="10">×10</button><button type="button" data-sp="30" class="on">×30</button><button type="button" data-sp="90">×90</button>' +
      '<button type="button" id="epT3b" class="on">' + T('우리가 믿은 자리', 'What we believed', '我々の推定') + '</button>' +
      '<button type="button" id="epT3f" class="on">' + T('자함 따라가기', 'Follow boat', '自艦追従') + '</button></div>' +
      '<div class="leg">' + T('드래그 = 돌리기 · 두 손가락/휠 = 확대 · 깊이는 4배로 늘려 그렸습니다 · 노란 ■ = 그때 우리가 추정한 자리, 점선 = 실제와의 차이',
        'Drag to orbit · pinch/wheel to zoom · depth drawn ×4 · yellow ■ = where we thought it was, dashed = the error',
        'ドラッグで回転 · ピンチ/ホイールで拡大 · 深度は4倍 · 黄■ = 推定位置') + '</div></div>';
    ov.classList.add('on');
    const t0 = R.truth[0].t, t1 = R.truth[R.truth.length - 1].t;
    V = { g: g, R: R, t: t0, t0: t0, t1: t1, play: true, sp: 30, yaw: d2r(200), pitch: 0.36, dist: 2600,
          belief: true, follow: true, tx: R.truth[0].b[0], ty: R.truth[0].b[1], last: performance.now(), drag: null };
    const cv = $('epT3c');
    const fit = () => { const r = window.devicePixelRatio || 1; cv.width = Math.round(cv.clientWidth * r); cv.height = Math.round(cv.clientHeight * r); };
    fit(); V.fit = fit; window.addEventListener('resize', fit);
    $('epT3x').onclick = closeTruth;
    $('epT3p').onclick = () => { V.play = !V.play; if (V.play && V.t >= V.t1) V.t = V.t0; };
    ov.querySelectorAll('[data-sp]').forEach(b => b.onclick = () => { V.sp = +b.dataset.sp; ov.querySelectorAll('[data-sp]').forEach(x => x.classList.toggle('on', x === b)); });
    $('epT3b').onclick = e => { V.belief = !V.belief; e.currentTarget.classList.toggle('on', V.belief); };
    $('epT3f').onclick = e => { V.follow = !V.follow; e.currentTarget.classList.toggle('on', V.follow); };
    $('epT3s').oninput = e => { V.t = V.t0 + (V.t1 - V.t0) * (+e.target.value / 1000); V.play = false; };
    const pts = new Map();
    cv.onpointerdown = e => { cv.setPointerCapture(e.pointerId); pts.set(e.pointerId, { x: e.clientX, y: e.clientY }); V.pinch = null; };
    cv.onpointermove = e => {
      const p = pts.get(e.pointerId); if (!p) return;
      if (pts.size >= 2) {
        const a = [...pts.values()]; const d0 = Math.hypot(a[0].x - a[1].x, a[0].y - a[1].y);
        p.x = e.clientX; p.y = e.clientY;
        const b = [...pts.values()]; const d1 = Math.hypot(b[0].x - b[1].x, b[0].y - b[1].y);
        if (d0 > 0 && d1 > 0) V.dist = clamp(V.dist * d0 / d1, 600, 30000);
        return;
      }
      V.yaw -= (e.clientX - p.x) * 0.006; V.pitch = clamp(V.pitch + (e.clientY - p.y) * 0.004, 0.08, 1.45);
      p.x = e.clientX; p.y = e.clientY;
    };
    const up = e => pts.delete(e.pointerId);
    cv.onpointerup = up; cv.onpointercancel = up;
    cv.onwheel = e => { e.preventDefault(); V.dist = clamp(V.dist * Math.exp(e.deltaY * 0.0012), 600, 30000); };
    requestAnimationFrame(loop);
  }
  function closeTruth() { const ov = $('epTruth3D'); if (ov) ov.classList.remove('on'); if (V && V.fit) window.removeEventListener('resize', V.fit); V = null; }
  function loop(now) {
    if (!V) return;
    const dt = Math.min(0.1, (now - V.last) / 1000); V.last = now;
    if (V.play) { V.t += dt * V.sp; if (V.t >= V.t1) { V.t = V.t1; V.play = false; } }
    try { render(); } catch (e) { console.warn(e); }
    requestAnimationFrame(loop);
  }
  const ZX = 4;       /* 깊이 과장 */
  function render() {
    const cv = $('epT3c'); if (!cv || !V) return;
    const c = cv.getContext('2d'), W = cv.width, H = cv.height, DPR = window.devicePixelRatio || 1;
    const R = V.R, g = V.g, fa = frameAt(R, V.t); if (!fa) return;
    const row = (list, list2, id) => lerpRow((list || []).find(r => r[0] === id), (list2 || []).find(r => r[0] === id), fa.k);
    const bf = fa.f.b, bn = fa.n.b;
    const B = { x: bf[0] + (bn[0] - bf[0]) * fa.k, y: bf[1] + (bn[1] - bf[1]) * fa.k, d: bf[2] + (bn[2] - bf[2]) * fa.k,
                h: bf[3] + adiff(bf[3], bn[3]) * fa.k };
    if (V.follow) { V.tx += (B.x - V.tx) * 0.12; V.ty += (B.y - V.ty) * 0.12; }
    /* 카메라 */
    const cp = Math.cos(V.pitch), C = { x: V.tx + V.dist * cp * Math.sin(V.yaw), y: V.ty + V.dist * cp * Math.cos(V.yaw), z: V.dist * Math.sin(V.pitch) };
    let fx = V.tx - C.x, fy = V.ty - C.y, fz = -C.z; const fl = Math.hypot(fx, fy, fz); fx /= fl; fy /= fl; fz /= fl;
    let rx = fy, ry = -fx, rz = 0; const rl = Math.hypot(rx, ry) || 1; rx /= rl; ry /= rl;
    const ux = ry * fz - rz * fy, uy = rz * fx - rx * fz, uz = rx * fy - ry * fx;
    const foc = Math.min(W, H) * 0.95;
    const P = (x, y, z) => { const dx = x - C.x, dy = y - C.y, dz = z - C.z; const zc = dx * fx + dy * fy + dz * fz;
      if (zc < 10) return null; return [W / 2 + (dx * rx + dy * ry + dz * rz) / zc * foc, H * 0.46 - (dx * ux + dy * uy + dz * uz) / zc * foc, zc]; };
    const line = (pts, col, w, dash) => { c.strokeStyle = col; c.lineWidth = w * DPR; c.setLineDash(dash ? dash.map(v => v * DPR) : []); c.beginPath(); let on = false;
      for (const q of pts) { const s = P(q[0], q[1], q[2]); if (!s) { on = false; continue; } if (on) c.lineTo(s[0], s[1]); else { c.moveTo(s[0], s[1]); on = true; } } c.stroke(); c.setLineDash([]); };
    /* 바탕 */
    const bg = c.createLinearGradient(0, 0, 0, H); bg.addColorStop(0, '#0d1a24'); bg.addColorStop(1, '#03080c'); c.fillStyle = bg; c.fillRect(0, 0, W, H);
    const big = 9000, step = 1000;
    const gx0 = Math.round(V.tx / step) * step, gy0 = Math.round(V.ty / step) * step;
    /* 수온약층 */
    const th = g.thermo && g.thermo.depth ? g.thermo.depth : null;
    if (th) { const z = -th * ZX, r = 5000;
      line([[gx0 - r, gy0 - r, z], [gx0 + r, gy0 - r, z], [gx0 + r, gy0 + r, z], [gx0 - r, gy0 + r, z], [gx0 - r, gy0 - r, z]], 'rgba(95,208,255,.28)', 1, [6, 6]); }
    /* 물속 — 우리 배의 자취와 몸 */
    /* 잠망경 심도와 30m 사이를 오르내린 자취가 톱니가 되지 않게 깊이만 다섯 점 평균 */
    const past = R.truth.filter(f => f.t <= V.t);
    const trk = past.map((f, i) => { let sd = 0, n = 0; for (let j = Math.max(0, i - 2); j <= Math.min(past.length - 1, i + 2); j++) { sd += past[j].b[2]; n++; }
      return [f.b[0], f.b[1], -(sd / n) * ZX]; });
    trk.push([B.x, B.y, -B.d * ZX]);
    line(trk, 'rgba(61,255,160,.38)', 1.2);
    /* 폭발 — 물속(폭뢰)은 수면 아래에 */
    for (const bm of R.booms || []) {
      const age = V.t - bm[0]; if (age < 0 || age > 8) continue;
      const s = P(bm[1], bm[2], -bm[3] * ZX); if (!s) continue;
      const rr = (bm[4] ? 26 : 14) * DPR * (0.4 + age / 5) * clamp(4000 / s[2], 0.4, 3);
      c.strokeStyle = 'rgba(255,176,32,' + (1 - age / 8).toFixed(2) + ')'; c.lineWidth = 2 * DPR;
      c.beginPath(); c.arc(s[0], s[1], rr, 0, 7); c.stroke();
    }
    /* 우리 배 */
    {
      const L = 67 * clamp(V.dist / 1300, 1.5, 8), hr = d2r(B.h), z = -B.d * ZX;
      const hx = Math.sin(hr), hy = Math.cos(hr), sx = hy, sy = -hx;
      const ring = [];
      for (let i = 0; i <= 16; i++) { const a = i / 16 * Math.PI * 2; ring.push([B.x + hx * Math.cos(a) * L / 2 + sx * Math.sin(a) * L * 0.06, B.y + hy * Math.cos(a) * L / 2 + sy * Math.sin(a) * L * 0.06, z]); }
      const sc = ring.map(q => P(q[0], q[1], q[2]));
      if (sc.every(Boolean)) { c.fillStyle = 'rgba(12,42,32,.9)'; c.strokeStyle = '#3dffa0'; c.lineWidth = 1.6 * DPR;
        c.beginPath(); sc.forEach((s, i) => i ? c.lineTo(s[0], s[1]) : c.moveTo(s[0], s[1])); c.closePath(); c.fill(); c.stroke(); }
      line([[B.x, B.y, z], [B.x, B.y, z + L * 0.12]], '#3dffa0', 2);
      line([[B.x, B.y, z], [B.x, B.y, 0]], 'rgba(61,255,160,.35)', 1, [3, 4]);
      const s = P(B.x, B.y, z);
      if (s) { c.fillStyle = '#3dffa0'; c.font = (11 * DPR) + 'px system-ui'; c.textAlign = 'center'; c.fillText(Math.round(B.d) + 'm', s[0], s[1] + 16 * DPR); }
    }
    /* 수면 — 반투명 판과 격자 */
    {
      const q = [[gx0 - big, gy0 - big, 0], [gx0 + big, gy0 - big, 0], [gx0 + big, gy0 + big, 0], [gx0 - big, gy0 + big, 0]].map(v => P(v[0], v[1], v[2]));
      if (q.every(Boolean)) { c.fillStyle = 'rgba(40,90,120,.22)'; c.beginPath(); q.forEach((s, i) => i ? c.lineTo(s[0], s[1]) : c.moveTo(s[0], s[1])); c.closePath(); c.fill(); }
      for (let k = -9; k <= 9; k++) {
        const a = 0.16 * (1 - Math.abs(k) / 10);
        line([[gx0 + k * step, gy0 - big, 0], [gx0 + k * step, gy0 + big, 0]], 'rgba(143,208,255,' + a.toFixed(2) + ')', 1);
        line([[gx0 - big, gy0 + k * step, 0], [gx0 + big, gy0 + k * step, 0]], 'rgba(143,208,255,' + a.toFixed(2) + ')', 1);
      }
    }
    /* 어뢰 */
    for (const k in R.torps || {}) {
      const a = R.torps[k]; const pts = a.p.filter(p => p[0] <= V.t);
      if (!pts.length) continue;
      const done = a.p[a.p.length - 1][0] < V.t - 30;
      line(pts.map(p => [p[1], p[2], 2]), a.wake ? 'rgba(255,240,220,' + (done ? '.25' : '.85') + ')' : 'rgba(255,106,90,' + (done ? '.25' : '.85') + ')', a.wake ? 2.2 : 1.4);
    }
    /* 배들 — 먼 것부터 */
    const items = [];
    const all = unitsAll(g);
    for (const r of fa.f.s || []) { const q = row(fa.f.s, fa.n.s, r[0]); items.push({ q: q, u: all.find(z => z.id === r[0]), esc: false }); }
    for (const r of fa.f.e || []) { const q = row(fa.f.e, fa.n.e, r[0]); items.push({ q: q, u: all.find(z => z.id === r[0]), esc: true }); }
    for (const it of items) it.s = P(it.q[1], it.q[2], 0);
    items.sort((a, b) => (b.s ? b.s[2] : 0) - (a.s ? a.s[2] : 0));
    const ppmBase = s => foc / s[2];
    for (const it of items) {
      const { q, u, s } = it; if (!s || !u) continue;
      const alive = q[4] === 1;
      const sinkT = u.kind === 'escort' ? null : u.sinkT;
      let sinkK = 0;
      if (!alive) { const since = sinkT != null ? V.t - sinkT : 999; if (since > 240) { c.strokeStyle = 'rgba(255,176,32,.5)'; c.lineWidth = 1.5 * DPR;
          c.beginPath(); c.moveTo(s[0] - 5 * DPR, s[1] - 5 * DPR); c.lineTo(s[0] + 5 * DPR, s[1] + 5 * DPR); c.moveTo(s[0] + 5 * DPR, s[1] - 5 * DPR); c.lineTo(s[0] - 5 * DPR, s[1] + 5 * DPR); c.stroke(); continue; }
        sinkK = clamp(since / 240, 0, 1); }
      const ex = clamp(V.dist / 1300, 1.5, 8);
      const ppm = ppmBase(s) * ex;
      const bc = norm(Math.atan2(C.x - q[1], C.y - q[2]) * 180 / Math.PI);
      const aob = adiff(q[3], bc);
      const sp = spriteFor(u.classRef && u.classRef.id, aob);
      c.save();
      c.globalAlpha = 1 - sinkK * 0.75;
      if (sp && ready(sp.im)) {
        const imgPpm = sp.d.ppd / (sp.d.R0 * Math.PI / 180);
        /* 실제 크기로는 점이 된다 — 옆모습이 화면에서 최소 70px 은 되게 */
        const side = sp.d.views[Math.floor(sp.d.views.length / 2)] || sp.v;
        const k = Math.max(ppm / imgPpm, (70 * DPR) / side.w * clamp(3000 / s[2], 0.55, 1.6)), w = sp.v.w * k, h = sp.v.h * k;
        try { c.filter = 'brightness(1.55) contrast(1.05)'; } catch (e) {}
        c.beginPath(); c.rect(0, 0, W, s[1] + 1); c.clip();
        const yy = s[1] - sp.v.ay * k + sinkK * h * 0.9;
        if (aob > 0) c.drawImage(sp.im, s[0] - sp.v.ax * k, yy, w, h);
        else { c.translate(s[0] - (sp.v.w - sp.v.ax) * k + w, yy); c.scale(-1, 1); c.drawImage(sp.im, 0, 0, w, h); }
      } else {
        const len = ((u.classRef && u.classRef.len) || (it.esc ? 90 : 130)) * ppm;
        lineShip(c, s[0], s[1] + sinkK * len * 0.15, Math.max(10 * DPR, len * Math.abs(Math.sin(d2r(aob))) + len * 0.15), it.esc ? 'esc' : 'mer', aob > 0 ? 1 : -1, '#2a3338', it.esc ? '#ff6a5a' : '#8fd0ff');
      }
      c.restore();
      /* 호위의 눈 — 우리를 쥐고 있으면 붉은 고리 */
      if (it.esc && alive && q[5]) {
        c.strokeStyle = q[5] === 2 ? 'rgba(255,106,90,.85)' : 'rgba(255,176,32,.6)'; c.lineWidth = 1.5 * DPR;
        c.beginPath(); c.ellipse(s[0], s[1], 16 * DPR, 6 * DPR, 0, 0, 7); c.stroke();
      }
      if (V.dist < 9000) { c.fillStyle = it.esc ? 'rgba(255,150,140,.9)' : 'rgba(190,220,240,.85)'; c.font = (10 * DPR) + 'px system-ui'; c.textAlign = 'center';
        c.fillText((u.name || u.id) + (alive ? '' : ' †'), s[0], s[1] + 14 * DPR); }
    }
    /* 우리가 믿은 자리 */
    if (V.belief) {
      for (const r of fa.f.c || []) {
        const n = (fa.n.c || []).find(z => z[0] === r[0]);
        const ex = n ? r[2] + (n[2] - r[2]) * fa.k : r[2], ey = n ? r[3] + (n[3] - r[3]) * fa.k : r[3];
        const tr = items.find(it => it.u && it.u.id === r[1]);
        const s = P(ex, ey, 0); if (!s) continue;
        if (tr && tr.s) line([[ex, ey, 0], [tr.q[1], tr.q[2], 0]], 'rgba(255,176,32,.55)', 1, [3, 4]);
        c.strokeStyle = '#ffb020'; c.lineWidth = 1.4 * DPR; c.strokeRect(s[0] - 4 * DPR, s[1] - 4 * DPR, 8 * DPR, 8 * DPR);
        c.fillStyle = '#ffb020'; c.font = (9.5 * DPR) + 'px system-ui'; c.textAlign = 'left'; c.fillText(r[0], s[0] + 6 * DPR, s[1] - 5 * DPR);
      }
    }
    /* 시간 · 사건 */
    $('epT3t').textContent = mmss(V.t) + ' / ' + mmss(V.t1);
    const sl = $('epT3s'); if (sl && document.activeElement !== sl) sl.value = String(Math.round((V.t - V.t0) / Math.max(1, V.t1 - V.t0) * 1000));
    $('epT3p').textContent = V.play ? '❚❚' : '▶';
    const evs = (R.events || []).filter(e => e.t <= V.t && e.t > V.t - 45).slice(-3);
    $('epT3ev').innerHTML = evs.map(e => '<div>' + mmss(e.t) + ' · ' + esc(e.text) + '</div>').join('');
  }

  /* ─────────── 한 장 요약 이미지 ───────────
     친구에게 보내는 한 장. 결과 · 숫자 · 어뢰 · 하이라이트(격침 장면과 가장 위험했던 순간) · 전장 지도.
     밝은 종이 바탕 — 게임 화면과 다른 「보고서」의 얼굴. */
  const CC = { bg: '#eef1f4', card: '#ffffff', line: '#d6dde3', ink: '#1c2329', dim: '#6a7680', blue: '#1f5f99',
               green: '#1f7a4d', red: '#b03a2e', amber: '#a8741a', bar: '#6f9fc8' };
  function rr(c, x, y, w, h, r) { c.beginPath(); c.moveTo(x + r, y); c.arcTo(x + w, y, x + w, y + h, r); c.arcTo(x + w, y + h, x, y + h, r);
    c.arcTo(x, y + h, x, y, r); c.arcTo(x, y, x + w, y, r); c.closePath(); }
  function cardBox(c, x, y, w, h) { c.save(); c.shadowColor = 'rgba(30,50,70,.08)'; c.shadowBlur = 6; c.shadowOffsetY = 1;
    rr(c, x, y, w, h, 12); c.fillStyle = CC.card; c.fill(); c.restore(); c.strokeStyle = CC.line; c.lineWidth = 1.5; rr(c, x, y, w, h, 12); c.stroke(); }
  function tx(c, s, x, y, font, col, align) { c.font = font; c.fillStyle = col; c.textAlign = align || 'left'; c.textBaseline = 'alphabetic'; c.fillText(s, x, y); }
  function fitText(c, s, maxW) { if (c.measureText(s).width <= maxW) return s; while (s.length > 1 && c.measureText(s + '…').width > maxW) s = s.slice(0, -1); return s + '…'; }
  const F = (w, px) => (w || 400) + ' ' + px + 'px "Noto Sans KR", "Apple SD Gothic Neo", system-ui, sans-serif';
  /* 위에서 내려다본 작은 지도 — 진실 기록으로 그린다 */
  function miniMap(c, x, y, w, h, R, opt) {
    c.save(); rr(c, x, y, w, h, 4); c.clip();
    c.fillStyle = '#0f1820'; c.fillRect(x, y, w, h);
    const span = opt.span, cx = opt.cx, cy = opt.cy, k = Math.min(w, h) / span;
    const X = v => x + w / 2 + (v - cx) * k, Y = v => y + h / 2 - (v - cy) * k;
    c.strokeStyle = 'rgba(143,208,255,.10)'; c.lineWidth = 1;
    const st = span > 6000 ? 2000 : span > 2500 ? 1000 : 500;
    for (let v = Math.floor((cx - span) / st) * st; v < cx + span; v += st) { c.beginPath(); c.moveTo(X(v), y); c.lineTo(X(v), y + h); c.stroke(); }
    for (let v = Math.floor((cy - span) / st) * st; v < cy + span; v += st) { c.beginPath(); c.moveTo(x, Y(v)); c.lineTo(x + w, Y(v)); c.stroke(); }
    const t0 = opt.t0 != null ? opt.t0 : -1e9, t1 = opt.t1 != null ? opt.t1 : 1e9;
    const frames = (R.truth || []).filter(f => f.t >= t0 && f.t <= t1);
    const path = (get, col, lw, dash) => { c.strokeStyle = col; c.lineWidth = lw; c.setLineDash(dash || []); c.beginPath(); let on = false;
      for (const f of frames) { const q = get(f); if (!q) { on = false; continue; } if (on) c.lineTo(X(q[0]), Y(q[1])); else { c.moveTo(X(q[0]), Y(q[1])); on = true; } } c.stroke(); c.setLineDash([]); };
    const ids = new Set(); for (const f of frames) { for (const r of f.s || []) ids.add('s' + r[0]); for (const r of f.e || []) ids.add('e' + r[0]); }
    for (const id of ids) {
      const esc = id[0] === 'e', uid = id.slice(1);
      const hi = opt.hi && opt.hi === uid;
      path(f => { const r = (esc ? f.e : f.s || []).find(z => z[0] === uid); return r && r[4] ? [r[1], r[2]] : null; },
           esc ? 'rgba(255,106,90,.75)' : hi ? 'rgba(143,208,255,.95)' : 'rgba(143,208,255,.45)', hi ? 2.2 : 1.4);
    }
    for (const kk in R.torps || {}) { const a = R.torps[kk]; const pts = a.p.filter(p => p[0] >= t0 && p[0] <= t1); if (pts.length < 2) continue;
      c.strokeStyle = a.hit ? '#ffcf7a' : 'rgba(255,255,255,.55)'; c.lineWidth = 1.3; c.beginPath(); pts.forEach((p, i) => i ? c.lineTo(X(p[1]), Y(p[2])) : c.moveTo(X(p[1]), Y(p[2]))); c.stroke(); }
    path(f => [f.b[0], f.b[1]], '#3dffa0', 2);
    for (const bm of R.booms || []) { if (bm[0] < t0 || bm[0] > t1) continue; const bx = X(bm[1]), by = Y(bm[2]);
      if (bx < x || bx > x + w || by < y || by > y + h) continue;
      c.strokeStyle = bm[4] ? 'rgba(255,176,32,.9)' : 'rgba(255,106,90,.6)'; c.lineWidth = 1.2; c.beginPath(); c.arc(bx, by, bm[4] ? 6 : 4, 0, 7); c.stroke(); }
    for (const m of opt.sinks || []) { const sx = X(m[0]), sy = Y(m[1]); c.strokeStyle = '#ff6a5a'; c.lineWidth = 2.2;
      c.beginPath(); c.moveTo(sx - 6, sy - 6); c.lineTo(sx + 6, sy + 6); c.moveTo(sx + 6, sy - 6); c.lineTo(sx - 6, sy + 6); c.stroke(); }
    /* 방위 · 축척 */
    tx(c, '↑N', x + 8, y + h - 10, F(600, 12), 'rgba(220,230,240,.8)');
    const bar = st * k; c.strokeStyle = 'rgba(220,230,240,.7)'; c.lineWidth = 1.5;
    c.beginPath(); c.moveTo(x + w - 10 - bar, y + h - 12); c.lineTo(x + w - 10, y + h - 12); c.stroke();
    tx(c, (st >= 1000 ? st / 1000 + ' km' : st + ' m'), x + w - 10, y + h - 17, F(500, 11), 'rgba(220,230,240,.8)', 'right');
    if (opt.label) tx(c, opt.label, x + 8, y + 16, F(500, 11), 'rgba(220,230,240,.75)');
    c.restore();
  }
  function posAt(R, uid, t) {
    let best = null;
    for (const f of R.truth || []) { const r = (f.s || []).find(z => z[0] === uid) || (f.e || []).find(z => z[0] === uid);
      if (r && (best == null || Math.abs(f.t - t) < Math.abs(best.t - t))) best = { t: f.t, x: r[1], y: r[2] }; }
    return best;
  }
  async function buildSummary() {
    const g = U() && U().state && U().state(); if (!g || !g.replay) return null;
    const R = g.replay, a = U().aar ? U().aar() : {}, shots = U().shots ? U().shots() : [];
    const q = window.EP_LASTQUICK || null;
    const all = unitsAll(g);
    const sunk = all.filter(u => (u.kind === 'escort' ? u.sunk : (u.alive === false && u.sinkT != null)));
    const W = 1080, P = 36;
    /* 하이라이트 고르기: 격침 장면(최대 3) + 가장 위험했던 순간 */
    const hl = [];
    for (const u of sunk.slice(0, 3)) {
      const sp = u.sinkT != null ? posAt(R, u.id, u.sinkT) : null;
      hl.push({ kind: 'sink', u: u, t: u.sinkT, at: sp });
    }
    let danger = null;
    /* 물속에서 터진 것(폭뢰·헤지호그)만 — 어뢰 명중은 수면이다. 400m 밖이면 「위험」이라 부르지 않는다 */
    for (const bm of R.booms || []) { if (bm[4] || bm[3] < 6) continue;
      const f = frameAt(R, bm[0]); if (!f) continue; const b = f.f.b;
      const d = Math.hypot(bm[1] - b[0], bm[2] - b[1], (bm[3] - b[2]));
      if (!danger || d < danger.d) danger = { d: d, bm: bm, bx: b[0], by: b[1], bd: b[2] }; }
    if (danger && danger.d > 400) danger = null;
    if (danger && hl.length < 4) hl.push({ kind: 'danger', t: danger.bm[0], danger: danger });
    const rowsHl = Math.ceil(hl.length / 2);
    const H = 150 + 170 + 20 + 150 + 20 + 150 + 60 + rowsHl * 336 + 20 + 460 + 120;
    const cv = document.createElement('canvas'); cv.width = W; cv.height = H;
    const c = cv.getContext('2d');
    c.fillStyle = CC.bg; c.fillRect(0, 0, W, H);
    /* 머리 */
    let y = 64;
    tx(c, 'ETERNAL PATROL', P, y, F(800, 34), CC.blue);
    tx(c, T('전투 결과', 'Battle report', '戦闘結果'), P, y + 34, F(600, 19), CC.ink);
    const seed = q && q.seed != null ? q.seed : null;
    tx(c, seed != null ? T('판 번호 ', 'Seed ', 'シード ') + seed : (a.theater || ''), W - P, y, F(700, 22), CC.ink, 'right');
    const d = new Date();
    const sub = [q ? L2(q.theaterName) : null, q ? L2(q.scenarioKo) : null, 'v' + (window.EP_BUILD || ''),
                 d.getFullYear() + '. ' + (d.getMonth() + 1) + '. ' + d.getDate() + '.'].filter(Boolean).join(' · ');
    tx(c, sub, W - P, y + 30, F(400, 15), CC.dim, 'right');
    c.strokeStyle = CC.line; c.lineWidth = 2; c.beginPath(); c.moveTo(P, y + 52); c.lineTo(W - P, y + 52); c.stroke();
    /* 결과 · 숫자 */
    y = 150;
    const titleTxt = ($('endTitle') && $('endTitle').textContent || '').trim() || (a.survived ? T('생환', 'Survived', '生還') : T('상실', 'Lost', '喪失'));
    const reasonTxt = ($('endReason') && $('endReason').textContent || '').trim();
    const win = a.survived !== false;
    cardBox(c, P, y, 300, 150);
    tx(c, T('결과', 'Result', '結果'), P + 20, y + 30, F(400, 15), CC.dim);
    c.font = F(800, 50); const tw = c.measureText(titleTxt).width; const fs = tw > 250 ? Math.floor(50 * 250 / tw) : 50;
    tx(c, titleTxt, P + 150, y + 96, F(800, fs), win ? CC.green : CC.red, 'center');
    /* 사유는 두 줄까지 */
    c.font = F(400, 13); { const words = reasonTxt.split(' '); let l1 = '', l2 = '';
      for (const wd of words) { if (!l2 && c.measureText(l1 + wd + ' ').width < 262) l1 += wd + ' '; else l2 += wd + ' '; }
      tx(c, l1.trim(), P + 20, y + (l2 ? 118 : 132), F(400, 13), CC.dim); if (l2) tx(c, fitText(c, l2.trim(), 262), P + 20, y + 136, F(400, 13), CC.dim); }
    const sx = P + 320, sw = W - P - sx; cardBox(c, sx, y, sw, 150);
    const mmT = Math.round(a.elapsed || g.time || 0);
    const cells = [
      [T('경과', 'Elapsed', '経過'), Math.floor(mmT / 3600) + ':' + String(Math.floor(mmT / 60) % 60).padStart(2, '0') + ':' + String(mmT % 60).padStart(2, '0')],
      [T('격침', 'Sunk', '撃沈'), (a.sunkCount || 0) + T('척', '', '隻')],
      [T('격침 톤수', 'Tonnage', 'トン数'), (a.sunkTons || 0).toLocaleString()],
      [T('어뢰 발사 · 명중', 'Torpedoes · hits', '魚雷 発射・命中'), (a.torpFired || 0) + ' · ' + (a.torpHit || 0)],
      [T('피탐 시간', 'Detected', '被探知'), Math.round(a.detectedSec || 0) + T('초', 's', '秒')],
      [T('선체 · 전지', 'Hull · battery', '船体・電池'), Math.max(0, Math.round(a.hp || 0)) + '% · ' + Math.round((a.battery || 0) * 100) + '%'],
    ];
    cells.forEach((cl, i) => { const cx = sx + 20 + (i % 3) * (sw - 40) / 3, cy = y + 30 + Math.floor(i / 3) * 64;
      tx(c, cl[0], cx, cy, F(400, 14), CC.dim); tx(c, cl[1], cx, cy + 32, F(700, 27), CC.ink); });
    /* 어뢰 · 결과 */
    y += 170;
    const half = (W - P * 2 - 20) / 2;
    cardBox(c, P, y, half, 150);
    tx(c, T('어뢰 종류', 'Torpedo types', '魚雷種別'), P + 20, y + 30, F(400, 15), CC.dim);
    const byT = {}; for (const s of shots) { const o = byT[s.type] = byT[s.type] || { n: 0, h: 0 }; o.n++; if (s.hit) o.h++; }
    const tnames = Object.keys(byT);
    if (!tnames.length) tx(c, T('쏘지 않았다', 'None fired', '発射なし'), P + 20, y + 70, F(500, 17), CC.dim);
    tnames.slice(0, 3).forEach((k, i) => { const yy = y + 66 + i * 30;
      tx(c, k, P + 20, yy, F(700, 18), CC.ink);
      tx(c, byT[k].n + T('발 · ', ' fired · ', '発 · ') + byT[k].h + T('명중', ' hit', '命中'), P + half - 20, yy, F(400, 16), CC.dim, 'right'); });
    const bx2 = P + half + 20; cardBox(c, bx2, y, half, 150);
    tx(c, T('어뢰의 끝', 'How they ended', '魚雷の結末'), bx2 + 20, y + 30, F(400, 15), CC.dim);
    const CAUSE = { HIT: T('명중', 'Hit', '命中'), DUD: T('불발', 'Dud', '不発'), TARGET_EVADED: T('회피당함', 'Evaded', '回避'),
                    DEPTH_MISS: T('밑으로 지나감', 'Ran under', '下を通過'), MISS: T('빗나감', 'Missed', '外れ'), PREMATURE: T('조기 폭발', 'Premature', '早爆') };
    const byC = {}; for (const s of shots) { const k = s.dud ? 'DUD' : s.depthMiss ? 'DEPTH_MISS' : s.premat ? 'PREMATURE' : (s.cause === 'HIT' || s.cause === 'TARGET_EVADED') ? s.cause : 'MISS'; byC[k] = (byC[k] || 0) + 1; }
    const ck = Object.keys(byC).sort((p1, p2) => byC[p2] - byC[p1]).slice(0, 3);
    const mx = Math.max(1, ...Object.values(byC));
    tx(c, T('계 ', 'Total ', '計 ') + shots.length + T('발', '', '発'), bx2 + half - 20, y + 30, F(700, 15), CC.amber, 'right');
    ck.forEach((k, i) => { const yy = y + 66 + i * 30;
      tx(c, CAUSE[k] || k, bx2 + 20, yy, F(400, 16), CC.ink);
      c.fillStyle = k === 'HIT' ? CC.green : CC.bar; c.fillRect(bx2 + 150, yy - 13, (half - 260) * byC[k] / mx, 14);
      tx(c, byC[k] + T('발', '', '発'), bx2 + half - 20, yy, F(700, 16), CC.ink, 'right'); });
    /* 작은 칸 넷 */
    y += 170;
    const qw = (W - P * 2 - 60) / 4;
    const gradeEl = $('endScore') && $('endScore').querySelector('div');
    const grade = gradeEl ? gradeEl.textContent.trim() : '—';
    const ptsM = ($('endScore') && $('endScore').textContent || '').match(/([\d,]+)\s*점/);
    const trackedN = new Set((g.contacts || []).filter(c2 => c2.unitId).map(c2 => c2.unitId)).size;
    const identOk = (g.contacts || []).filter(c2 => c2.unitId && c2.ident && (c2.ident.saved || c2.ident.top)).filter(c2 => { const u = all.find(z => z.id === c2.unitId); return u && (c2.ident.saved || c2.ident.top) === u.shipType; }).length;
    const pats = (R.asw || []).filter(z => z.kind === 'PATTERN');
    const quads = [
      [T('평가', 'Grade', '評価'), [[grade, ptsM ? ptsM[1] + T('점', ' pts', '点') : '']]],
      [T('접촉', 'Contacts', '接触'), [[T('추적', 'tracked', '追跡'), trackedN + T('척', '', '隻')], [T('함종 적중', 'ID right', '識別的中'), identOk + T('척', '', '隻')]]],
      [T('대잠 공격', 'ASW attacks', '対潜攻撃'), [[T('폭뢰 묶음', 'DC patterns', '爆雷'), pats.length + T('회', '', '回')], [T('근접', 'near', '至近'), (a.dcNear || 0) + T('회', '', '回')]]],
      [T('생환', 'Escape', '生還'), [[T('최대 심도', 'max depth', '最大深度'), Math.round(Math.max(0, ...(R.truth || []).map(f => f.b[2]))) + 'm'], [T('귀환', 'home', '帰還'), a.survived ? T('가능', 'yes', '可') : T('불가', 'no', '不可')]]],
    ];
    quads.forEach((qd, i) => { const xx = P + i * (qw + 20); cardBox(c, xx, y, qw, 150);
      tx(c, qd[0], xx + 18, y + 30, F(400, 15), CC.dim);
      qd[1].forEach((r2, j) => { if (i === 0) { tx(c, r2[0], xx + 18, y + 92, F(800, 46), CC.amber); tx(c, r2[1], xx + qw - 18, y + 90, F(700, 17), CC.ink, 'right'); return; }
        tx(c, r2[0], xx + 18, y + 70 + j * 32, F(400, 16), CC.ink); tx(c, r2[1], xx + qw - 18, y + 70 + j * 32, F(700, 17), CC.ink, 'right'); }); });
    /* 하이라이트 */
    y += 190;
    tx(c, T('하이라이트', 'Highlights', 'ハイライト'), P, y, F(700, 21), CC.ink);
    y += 16;
    const NUM = ['①', '②', '③', '④'];
    for (let i = 0; i < hl.length; i++) {
      const h1 = hl[i], hx = P + (i % 2) * (half + 20), hy = y + Math.floor(i / 2) * 336;
      cardBox(c, hx, hy, half, 316);
      const mw = (half - 52) / 2, mh = 180, my = hy + 112;
      if (h1.kind === 'sink') {
        const u = h1.u, sl = (a.sunkList || []).find(z => z.name === u.name);
        c.font = F(700, 19); tx(c, fitText(c, NUM[i] + ' ' + mmss(h1.t) + ' · ' + T('격침', 'Sunk', '撃沈') + ' → ' + (u.name || className(u)), half - 40), hx + 20, hy + 34, F(700, 19), CC.ink);
        tx(c, className(u) + (u.tonnage ? ' · ' + Math.round(u.tonnage).toLocaleString() + T('톤', ' t', 't') : '') + (sl && sl.hits ? ' · ' + T('명중 ', 'hits ', '命中 ') + sl.hits : ''), hx + 20, hy + 62, F(600, 15), CC.green);
        const cl = closest(R, u.id);
        tx(c, (cl != null ? T('가장 가까이 ', 'closest ', '最接近 ') + Math.round(cl).toLocaleString() + 'm · ' : '') + (isWar(u) ? T('군함', 'warship', '軍艦') : T('상선', 'merchant', '商船')),
           hx + 20, hy + 88, F(400, 14), CC.dim);
        if (h1.at) miniMap(c, hx + 20, my, mw, mh, R, { cx: h1.at.x, cy: h1.at.y, span: 3200, t0: h1.t - 600, t1: h1.t + 60, hi: u.id, sinks: [[h1.at.x, h1.at.y]], label: T('위에서 · 북쪽 위', 'Plan · north up', '平面・北が上') });
        const ph = await photo(u, { tilt: (i % 2 ? -1 : 1) * 7, drop: 0.2 }, Math.round(mw * 2), Math.round(mh * 2), 3000 + i * 91);
        c.drawImage(ph, hx + 32 + mw, my, mw, mh);
        tx(c, T('잠망경 사진', 'Periscope photo', '潜望鏡写真'), hx + 40 + mw, my + mh - 10, F(500, 11), 'rgba(255,255,255,.85)');
      } else {
        const dg = h1.danger;
        tx(c, NUM[i] + ' ' + mmss(h1.t) + ' · ' + T('가장 위험했던 순간', 'Closest call', '最も危なかった瞬間'), hx + 20, hy + 34, F(700, 19), CC.ink);
        tx(c, T('폭뢰 ', 'Depth charge ', '爆雷 ') + Math.round(dg.d) + T('m 거리에서 터짐', ' m away', 'm で炸裂'), hx + 20, hy + 62, F(600, 15), CC.red);
        tx(c, T('우리 심도 ', 'our depth ', '自艦深度 ') + Math.round(dg.bd) + 'm · ' + T('폭발 심도 ', 'burst depth ', '炸裂深度 ') + Math.round(dg.bm[3]) + 'm', hx + 20, hy + 88, F(400, 14), CC.dim);
        miniMap(c, hx + 20, my, mw, mh, R, { cx: dg.bx, cy: dg.by, span: 2400, t0: h1.t - 300, t1: h1.t + 60, label: T('위에서 · 북쪽 위', 'Plan · north up', '平面・北が上') });
        /* 시간-심도 그림 — 그때 우리가 어디까지 내려가 있었나 */
        const dx = hx + 32 + mw, frs = (R.truth || []).filter(f => f.t >= h1.t - 150 && f.t <= h1.t + 90);
        c.save(); rr(c, dx, my, mw, mh, 4); c.clip(); c.fillStyle = '#0f1820'; c.fillRect(dx, my, mw, mh);
        const dMax = Math.max(60, ...frs.map(f => f.b[2]), dg.bm[3]) * 1.15;
        const XT = t => dx + (t - (h1.t - 150)) / 240 * mw, YD = v => my + 14 + v / dMax * (mh - 28);
        c.strokeStyle = 'rgba(143,208,255,.5)'; c.beginPath(); c.moveTo(dx, YD(0)); c.lineTo(dx + mw, YD(0)); c.stroke();
        c.strokeStyle = '#3dffa0'; c.lineWidth = 2; c.beginPath(); frs.forEach((f, j) => j ? c.lineTo(XT(f.t), YD(f.b[2])) : c.moveTo(XT(f.t), YD(f.b[2]))); c.stroke();
        for (const bm of R.booms || []) { if (bm[4] || bm[3] < 6 || bm[0] < h1.t - 150 || bm[0] > h1.t + 90) continue; c.fillStyle = bm === dg.bm ? '#ffb020' : 'rgba(255,106,90,.75)';
          c.beginPath(); c.arc(XT(bm[0]), YD(bm[3]), bm === dg.bm ? 6 : 3.5, 0, 7); c.fill(); }
        tx(c, T('시간 → · 깊이 ↓', 'time → · depth ↓', '時間→・深度↓'), dx + 8, my + mh - 10, F(500, 11), 'rgba(220,230,240,.8)');
        c.restore();
      }
    }
    /* 전장 */
    y += rowsHl * 336 + 4;
    cardBox(c, P, y, half, 440);
    tx(c, T('전장', 'Battlefield', '戦場'), P + 20, y + 34, F(700, 19), CC.ink);
    const xs = [], ys = []; for (const f of R.truth || []) { xs.push(f.b[0]); ys.push(f.b[1]); for (const r of (f.s || []).concat(f.e || [])) { xs.push(r[1]); ys.push(r[2]); } }
    if (xs.length) {
      const x0 = Math.min(...xs), x1 = Math.max(...xs), y0 = Math.min(...ys), y1 = Math.max(...ys);
      const span = Math.max(x1 - x0, y1 - y0) * 1.08 + 400;
      tx(c, (span / 1000).toFixed(0) + ' km · ' + T('위가 북', 'north up', '上が北'), P + half - 20, y + 34, F(400, 14), CC.dim, 'right');
      const sinks = sunk.map(u => u.sinkT != null ? posAt(R, u.id, u.sinkT) : null).filter(Boolean).map(p2 => [p2.x, p2.y]);
      miniMap(c, P + 20, y + 52, half - 40, 350, R, { cx: (x0 + x1) / 2, cy: (y0 + y1) / 2, span: span, sinks: sinks });
      const lg = [['#3dffa0', T('우리 배', 'our boat', '自艦')], ['rgba(143,208,255,.9)', T('상선', 'merchants', '商船')], ['#ff6a5a', T('호위', 'escorts', '護衛')], ['#ffcf7a', T('명중 어뢰', 'hits', '命中魚雷')]];
      lg.forEach((l, i) => { const lx = P + 20 + i * ((half - 40) / 4); c.fillStyle = l[0]; c.fillRect(lx, y + 418, 14, 4); tx(c, l[1], lx + 20, y + 424, F(400, 13), CC.dim); });
    }
    /* 함장 — 옵션에서 정한 프로필 이미지와 이름. 없으면 우리 배 */
    const bx3 = P + half + 20; cardBox(c, bx3, y, half, 440);
    const cap = captainProfile();
    if (cap.img) {
      const im = new Image(); im.src = cap.img; await loaded(im);
      c.save(); rr(c, bx3 + 20, y + 20, half - 40, 230, 8); c.clip();
      c.fillStyle = '#1b2a36'; c.fillRect(bx3 + 20, y + 20, half - 40, 230);
      if (ready(im)) { const bw = half - 40, bh = 230, sc = Math.max(bw / im.naturalWidth, bh / im.naturalHeight);
        const iw = im.naturalWidth * sc, ih = im.naturalHeight * sc;
        c.drawImage(im, bx3 + 20 + (bw - iw) / 2, y + 20 + (bh - ih) / 2, iw, ih); }
      c.restore();
      c.font = F(800, 28);
      tx(c, fitText(c, '“' + (cap.name || T('함장', 'Captain', '艦長')) + '”', half - 40), bx3 + 20, y + 290, F(800, 28), CC.ink);
      tx(c, [T('함장', 'Captain', '艦長'), g.spec && g.spec.name, g.spec && g.spec.navy].filter(Boolean).join(' · '), bx3 + 20, y + 320, F(400, 15), CC.dim);
    } else {
    c.save(); rr(c, bx3 + 20, y + 20, half - 40, 230, 8); c.clip();
    const sky = c.createLinearGradient(0, y + 20, 0, y + 250); sky.addColorStop(0, '#1c3550'); sky.addColorStop(0.62, '#4f7393'); sky.addColorStop(0.63, '#20384c'); sky.addColorStop(1, '#0d1b26');
    c.fillStyle = sky; c.fillRect(bx3 + 20, y + 20, half - 40, 230);
    const key = { TYPE_VIIC: 'VIIC', GATO: 'GATO', I_15: 'I15' }[g.spec && g.spec.id];
    const SD = window.EP_SUBART_DATA && key && window.EP_SUBART_DATA[key];
    if (SD && SD.side) { const im = new Image(); im.src = SD.side; await loaded(im);
      if (ready(im)) { const iw = half - 70, ih = iw * im.naturalHeight / im.naturalWidth; c.drawImage(im, bx3 + 35, y + 20 + 230 * 0.63 - ih * 0.66, iw, ih); } }
    c.restore();
    tx(c, (g.spec && g.spec.name) || '', bx3 + 20, y + 290, F(800, 26), CC.ink);
    tx(c, [cap.name ? T('함장 ', 'Captain ', '艦長 ') + cap.name : null, g.spec && g.spec.navy, q ? L2(q.eraKo) + ' ' + (q.eraYears || '') : null].filter(Boolean).join(' · '), bx3 + 20, y + 320, F(400, 15), CC.dim);
    }
    /* 꼬리 */
    /* 함장의 지금까지 — 총 작전시간 · 출격 · 격침 */
    { const cr = careerStats(), cy = y + 350, cw = (half - 40) / 3;
      c.strokeStyle = CC.line; c.lineWidth = 1; c.beginPath(); c.moveTo(bx3 + 20, cy - 8); c.lineTo(bx3 + half - 20, cy - 8); c.stroke();
      const hh = Math.floor(cr.sec / 3600), mm2 = Math.floor(cr.sec / 60) % 60;
      const cells2 = [[T('총 작전시간', 'Time at sea', '総作戦時間'), hh + T('시간 ', 'h ', '時間 ') + mm2 + T('분', 'm', '分')],
                      [T('출격 · 생환', 'Sorties · home', '出撃・生還'), cr.sorties + ' · ' + cr.home],
                      [T('격침 톤수', 'Tonnage sunk', '撃沈トン数'), cr.tons.toLocaleString() + T('톤', ' t', 't')]];
      cells2.forEach((cl, i) => { const cx2 = bx3 + 20 + i * cw;
        tx(c, cl[0], cx2, cy + 18, F(400, 13), CC.dim); tx(c, cl[1], cx2, cy + 46, F(700, 19), CC.ink); });
      tx(c, T('격침 ', 'Sunk ', '撃沈 ') + cr.ships + T('척 · 어뢰 명중률 ', ' ships · torpedo hits ', '隻・魚雷命中率 ') + (cr.fired ? Math.round(cr.hits / cr.fired * 100) : 0) + '%',
         bx3 + 20, cy + 72, F(400, 13), CC.dim); }
    y += 464;
    c.strokeStyle = CC.line; c.lineWidth = 2; c.beginPath(); c.moveTo(P, y); c.lineTo(W - P, y); c.stroke();
    tx(c, 'github.com/Byanka-Rail/eternal-patrol', P, y + 34, F(700, 17), CC.blue);
    tx(c, 'Byanka@noloo.org', W - P, y + 30, F(400, 15), CC.dim, 'right');
    tx(c, 'ETERNAL PATROL · ' + T('한 장 요약', 'one-page summary', '一枚要約'), W - P, y + 50, F(400, 12), CC.dim, 'right');
    /* 남는 아래 여백을 잘라 낸다 */
    const outH = Math.min(H, Math.ceil(y + 72));
    const out = document.createElement('canvas'); out.width = W; out.height = outH;
    out.getContext('2d').drawImage(cv, 0, 0);
    return out;
  }
  function L2(s) { try { return typeof window.L === 'function' ? window.L(s) : s; } catch (e) { return s; } }
  async function openSummary() {
    let ov = $('epSummary');
    if (!ov) { ov = document.createElement('div'); ov.id = 'epSummary'; document.body.appendChild(ov); }
    ov.innerHTML = '<div class="bar"><b>' + T('한 장 요약', 'One-page summary', '一枚要約') + '</b><span id="epSumMsg">' + T('그리는 중…', 'Drawing…', '作成中…') + '</span>' +
      '<button type="button" id="epSumShare">' + T('저장 · 공유', 'Save · share', '保存・共有') + '</button><button type="button" id="epSumX">' + T('닫기', 'Close', '閉じる') + '</button></div><div class="img" id="epSumImg"></div>';
    ov.classList.add('on');
    $('epSumX').onclick = () => ov.classList.remove('on');
    let cv = null;
    try { cv = await buildSummary(); } catch (e) { console.warn(e); }
    if (!cv) { $('epSumMsg').textContent = T('만들 수 없었습니다', 'Could not draw', '作成できません'); return; }
    const url = cv.toDataURL('image/png');
    const img = new Image(); img.src = url; img.alt = 'ETERNAL PATROL'; $('epSumImg').appendChild(img);
    $('epSumMsg').textContent = T('이미지를 길게 눌러도 저장됩니다', 'Long-press the image to save', '長押しでも保存できます');
    const name = 'ETERNAL_PATROL_' + (window.EP_LASTQUICK && window.EP_LASTQUICK.seed != null ? window.EP_LASTQUICK.seed : Date.now()) + '.png';
    $('epSumShare').onclick = async () => {
      /* 안드로이드 앱: 사진첩에 넣고 공유 창 */
      try { if (window.EternalApp && typeof EternalApp.shareImage === 'function') { EternalApp.shareImage(url.split(',')[1], name); return; } } catch (e) {}
      try {
        const blob = await new Promise(r => cv.toBlob(r, 'image/png'));
        const file = new File([blob], name, { type: 'image/png' });
        if (navigator.canShare && navigator.canShare({ files: [file] })) { await navigator.share({ files: [file], title: 'ETERNAL PATROL' }); return; }
      } catch (e) { if (e && e.name === 'AbortError') return; }
      const aEl = document.createElement('a'); aEl.href = url; aEl.download = name; document.body.appendChild(aEl); aEl.click(); aEl.remove();
    };
  }

  /* ─────────── 함장 경력 — 판이 끝날 때마다 한 번씩 쌓는다 ─────────── */
  const CAREER_KEY = 'ep.captain.career';
  function careerStats() {
    let o = null; try { o = JSON.parse(localStorage.getItem(CAREER_KEY) || 'null'); } catch (e) {}
    return Object.assign({ sec: 0, sorties: 0, home: 0, ships: 0, tons: 0, fired: 0, hits: 0 }, o || {});
  }
  function recordCareer() {
    const u = U(); const g = u && u.state && u.state(); if (!g || g.__careerCounted || !g.outcome) return;
    g.__careerCounted = true;
    let a = {}; try { a = u.aar ? u.aar() : {}; } catch (e) {}
    const cr = careerStats();
    cr.sec += Math.round(a.elapsed || g.time || 0); cr.sorties += 1; if (a.survived) cr.home += 1;
    cr.ships += a.sunkCount || 0; cr.tons += Math.round(a.sunkTons || 0);
    cr.fired += a.torpFired || 0; cr.hits += a.torpHit || 0;
    try { localStorage.setItem(CAREER_KEY, JSON.stringify(cr)); } catch (e) {}
  }

  /* ─────────── 함장 프로필 (옵션) ─────────── */
  function captainProfile() {
    let img = null, name = '';
    try { img = localStorage.getItem('ep.captain.img'); name = localStorage.getItem('ep.captain.name') || ''; } catch (e) {}
    return { img: img, name: name };
  }
  /* 고른 사진은 긴 변 640px JPEG 로 줄여 기기에만 둔다 */
  function shrinkImage(file) {
    return new Promise((res, rej) => {
      const fr = new FileReader();
      fr.onerror = rej;
      fr.onload = () => { const im = new Image(); im.onerror = rej; im.onload = () => {
        const k = Math.min(1, 640 / Math.max(im.naturalWidth, im.naturalHeight));
        const cv = document.createElement('canvas'); cv.width = Math.round(im.naturalWidth * k); cv.height = Math.round(im.naturalHeight * k);
        cv.getContext('2d').drawImage(im, 0, 0, cv.width, cv.height); res(cv.toDataURL('image/jpeg', 0.85)); };
        im.src = fr.result; };
      fr.readAsDataURL(file);
    });
  }
  function buildCaptainOpt() {
    const anchor = $('epShip3dOpt') || $('epPeriFxOpt') || $('voiceOptV6241');
    if (!anchor) { setTimeout(buildCaptainOpt, 400); return; }
    if ($('epCaptainOpt')) return;
    const d = document.createElement('div'); d.className = 'startOpt'; d.id = 'epCaptainOpt';
    d.innerHTML = '<label>' + T('함장 프로필', 'Captain profile', '艦長プロフィール') + '</label>' +
      '<div class="epCapRow"><div class="epCapPic" id="epCapPic"></div><div class="epCapCol">' +
      '<input type="text" id="epCapName" maxlength="24" placeholder="' + T('함장 이름', 'Captain name', '艦長名') + '">' +
      '<div class="lampRow"><button class="mini" type="button" id="epCapPick">' + T('사진 고르기', 'Choose picture', '写真を選ぶ') + '</button>' +
      '<button class="mini" type="button" id="epCapClear">' + T('지우기', 'Clear', '消す') + '</button></div></div></div>' +
      '<input type="file" id="epCapFile" accept="image/*" style="display:none">' +
      '<div class="startOptNote" id="epCapCareer"></div>' +
      '<div class="startOptNote">' + T('결과 한 장 이미지의 마지막 칸에 들어갑니다. 사진은 이 기기에만 저장됩니다.',
        'Goes in the last panel of the one-page result image. The picture stays on this device.', '結果画像の最後の枠に入ります。写真はこの端末にだけ保存されます。') + '</div>';
    anchor.parentNode.insertBefore(d, anchor.nextSibling);
    const sync = () => { const cp = captainProfile(); const pic = $('epCapPic');
      pic.style.backgroundImage = cp.img ? 'url(' + cp.img + ')' : 'none'; pic.textContent = cp.img ? '' : T('사진 없음', 'No picture', '写真なし');
      if (document.activeElement !== $('epCapName')) $('epCapName').value = cp.name;
      const cr = careerStats();
      $('epCapCareer').textContent = T('지금까지 — ', 'So far — ', 'これまで — ') + Math.floor(cr.sec / 3600) + T('시간 ', 'h ', '時間 ') + (Math.floor(cr.sec / 60) % 60) + T('분 작전 · 출격 ', 'm at sea · sorties ', '分作戦・出撃 ') +
        cr.sorties + T('회(생환 ', ' (home ', '回(生還 ') + cr.home + T(') · 격침 ', ') · sunk ', ')・撃沈 ') + cr.ships + T('척 ', ' ships ', '隻 ') + cr.tons.toLocaleString() + T('톤', ' t', 't'); };
    d.addEventListener('focusin', sync);
    $('epCapName').addEventListener('input', e => { try { localStorage.setItem('ep.captain.name', e.target.value.trim()); } catch (er) {} });
    $('epCapPick').addEventListener('click', () => $('epCapFile').click());
    $('epCapFile').addEventListener('change', async e => { const f = e.target.files && e.target.files[0]; if (!f) return;
      try { const url = await shrinkImage(f); localStorage.setItem('ep.captain.img', url); }
      catch (er) { alert(T('사진을 저장하지 못했습니다(용량이 크거나 읽을 수 없는 형식).', 'Could not save the picture.', '写真を保存できませんでした。')); }
      e.target.value = ''; sync(); });
    $('epCapClear').addEventListener('click', () => { try { localStorage.removeItem('ep.captain.img'); } catch (er) {} sync(); });
    sync();
  }

  /* ─────────── 붙이기 ─────────── */
  const css = document.createElement('style');
  css.textContent =
    '#epDebrief{margin:10px 0 2px}#epDebrief h4{margin:14px 0 7px;font:600 12px system-ui;color:var(--amber,#ffb020);letter-spacing:.04em;text-align:left}' +
    '#epDebrief .epRow{display:grid;grid-template-columns:1fr 1fr;gap:10px;align-items:stretch}' +
    '#epDebrief .card{min-width:0;background:#e9e3d4;padding:5px 5px 7px;border-radius:2px;box-shadow:0 2px 8px rgba(0,0,0,.5);color:#2a2622;display:flex;flex-direction:column}' +
    '#epDebrief .card .ph{aspect-ratio:300/170;height:auto}' +
    '#epDebrief .ph{width:100%;display:block}' +
    '#epDebrief .cap{font:10.5px/1.45 system-ui;margin-top:5px;overflow-wrap:anywhere}#epDebrief .cap b{display:block;font:600 12px system-ui;margin-bottom:2px}' +
    '#epDebrief .cap span{display:block}#epDebrief .cap i{font-style:normal;font-weight:600}' +
    '#epDebrief .near{color:#a8741a;font-style:normal;font-weight:700}#epDebrief .ok{color:#2e7d4f;font-style:normal;font-weight:700}#epDebrief .no{color:#b03a2e;font-style:normal;font-weight:700}' +
    '#epDebrief #epDbTruth,#epDebrief #epDbCard{width:100%;margin-top:8px}' +
    '#epSummary{position:fixed;inset:0;z-index:9810;background:rgba(3,8,12,.96);display:none;flex-direction:column}#epSummary.on{display:flex}' +
    '#epSummary .bar{display:flex;align-items:center;gap:8px;padding:10px 12px;color:#cfe6f2;font:13px system-ui;flex-wrap:wrap}' +
    '#epSummary .bar b{font-weight:600}#epSummary .bar span{flex:1;color:#7d8d9a;font-size:11.5px;min-width:120px}' +
    '#epSummary button{background:#122029;color:#cfe6f2;border:1px solid #2b4250;border-radius:8px;padding:7px 10px;font:12px system-ui}' +
    '#epSummary #epSumShare{border-color:#ffb020;color:#ffb020}' +
    '#epSummary .img{flex:1;overflow:auto;padding:0 10px 16px;-webkit-overflow-scrolling:touch}#epSummary .img img{width:100%;display:block;border-radius:6px}' +
    '#epTruth3D{position:fixed;inset:0;z-index:9800;background:#03080c;display:none;touch-action:none}#epTruth3D.on{display:block}' +
    '#epTruth3D canvas{position:absolute;inset:0;width:100%;height:100%}' +
    '#epTruth3D .top{position:absolute;left:0;right:0;top:0;display:flex;align-items:center;gap:10px;padding:10px 12px;background:linear-gradient(#03080cee,#03080c00);color:#cfe6f2;font:13px system-ui}' +
    '#epTruth3D .top b{flex:1;font-weight:600}#epTruth3D .top span{font-variant-numeric:tabular-nums;color:#8fd0ff}' +
    '#epTruth3D button{background:#122029;color:#cfe6f2;border:1px solid #2b4250;border-radius:8px;padding:7px 10px;font:12px system-ui}' +
    '#epTruth3D button.on{border-color:#3dffa0;color:#3dffa0}' +
    '#epTruth3D .ev{position:absolute;left:12px;right:12px;top:46px;font:11.5px system-ui;color:#ffcf7a;text-shadow:0 1px 2px #000}' +
    '#epTruth3D .bot{position:absolute;left:0;right:0;bottom:0;padding:8px 12px 14px;background:linear-gradient(#03080c00,#03080cf2 30%)}' +
    '#epTruth3D .bot input{width:100%}#epTruth3D .btns{display:flex;flex-wrap:wrap;gap:6px;margin-top:6px}' +
    '#epTruth3D .leg{margin-top:6px;font:10.5px/1.4 system-ui;color:#7d8d9a}';
  css.textContent +=
    '#epCaptainOpt .epCapRow{display:flex;gap:10px;align-items:center}' +
    '#epCaptainOpt .epCapPic{flex:0 0 64px;height:64px;border-radius:8px;border:1px solid var(--steel,#2b4250);background:#122029 center/cover no-repeat;' +
    'display:flex;align-items:center;justify-content:center;font:10px system-ui;color:var(--dim,#7d8d9a)}' +
    '#epCaptainOpt .epCapCol{flex:1;min-width:0;display:flex;flex-direction:column;gap:6px}' +
    '#epCaptainOpt input[type=text]{width:100%;box-sizing:border-box;background:#0d1820;color:var(--ink,#cfe6f2);border:1px solid var(--steel,#2b4250);border-radius:6px;padding:7px 8px;font:13px system-ui}';
  document.head.appendChild(css);
  function hook() {
    const ov = $('ovEnd'); if (!ov) return;
    let was = false;
    new MutationObserver(() => {
      const on = ov.classList.contains('on');
      if (on && !was) setTimeout(() => { try { recordCareer(); } catch (e) {} buildGallery().catch(e => console.warn(e)); }, 60);
      if (!on) closeTruth();
      was = on;
    }).observe(ov, { attributes: true, attributeFilter: ['class'] });
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', () => { hook(); setTimeout(buildCaptainOpt, 50); }, { once: true });
  else { hook(); setTimeout(buildCaptainOpt, 50); }
  window.EP_DEBRIEF = { careerStats: careerStats, buildGallery: buildGallery, buildSummary: buildSummary, openSummary: openSummary, openTruth: () => { const g = U() && U().state(); if (g) openTruth(g); }, photo: photo };
})();
