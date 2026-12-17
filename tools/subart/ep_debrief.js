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
    if (!sunk.length && !tracked.length && !hasTruth) { box.remove(); return; }
    let html = '';
    if (sunk.length) html += '<h4>' + T('격침한 배', 'Ships sunk', '撃沈した艦船') + '</h4><div class="epRow" id="epDbSunk"></div>';
    if (tracked.length) html += '<h4>' + T('추적한 배 — 우리가 본 것과 실제', 'Ships tracked — what we thought and what they were', '追跡した艦船 — 判断と実際') + '</h4><div class="epRow" id="epDbTrk"></div>';
    if (hasTruth) html += '<button class="go" id="epDbTruth" type="button">' + T('3D 복기 — 실제로 일어난 일', '3D replay — what really happened', '3D再現 — 実際に起きたこと') + '</button>';
    box.innerHTML = html;
    if (hasTruth) $('epDbTruth').addEventListener('click', () => openTruth(g));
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
      const ok = guessId ? guessId === u.shipType : (guessWar == null ? null : guessWar === isWar(u));
      const cl = closest(g.replay, u.id);
      const row = $('epDbTrk'); if (!row) return;
      row.appendChild(card(ph, c.id + ' — ' + (u.name || className(u)), [
        T('우리 판단 ', 'We thought ', '判断 ') + '<i>' + esc(guess) + '</i>' + (ok === true ? ' <em class="ok">✓</em>' : ok === false ? ' <em class="no">✗</em>' : ''),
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
    '#epDebrief .ok{color:#2e7d4f;font-style:normal;font-weight:700}#epDebrief .no{color:#b03a2e;font-style:normal;font-weight:700}' +
    '#epDebrief #epDbTruth{width:100%;margin-top:8px}' +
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
  document.head.appendChild(css);
  function hook() {
    const ov = $('ovEnd'); if (!ov) return;
    let was = false;
    new MutationObserver(() => {
      const on = ov.classList.contains('on');
      if (on && !was) setTimeout(() => { buildGallery().catch(e => console.warn(e)); }, 60);
      if (!on) closeTruth();
      was = on;
    }).observe(ov, { attributes: true, attributeFilter: ['class'] });
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', hook, { once: true }); else hook();
  window.EP_DEBRIEF = { buildGallery: buildGallery, openTruth: () => { const g = U() && U().state(); if (g) openTruth(g); }, photo: photo };
})();
