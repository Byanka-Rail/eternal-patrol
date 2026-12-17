/* ══════════ V6.76 잠수함 그림 — 함 상태 측면도 · 출항/귀항 장면 ══════════
   세 척(Type VIIC 1943 · Gato급 1943 · I-15/B1형 1942)을 실제 치수와 도면 비례로 3D 모델링해 렌더링한 그림이다.
   · 함 상태 측면도: 손상(심도조종 → 앞뒤 수평타, 기관 → 기관실)과 침수(선체 안 물)를 그림 위에 겹친다.
   · 출항 · 귀항: 사령부에서 출항하면, 그리고 살아서 모항에 돌아오면 짧은 장면을 보여 준다(누르면 넘긴다).
     바다와 하늘은 제목 화면과 같은 바다 그리기를 쓴다. 독일 보트가 격침하고 돌아오면 잠망경에 격침 깃발(Wimpel)을 단다. */
(function EP_V676_SUBART() {
  'use strict';
  const A = window.EP_SUBART_DATA; if (!A) return;
  const $ = id => document.getElementById(id);
  const LANG = () => { try { return window.Lang && Lang.get ? Lang.get() : 'ko'; } catch (e) { return 'ko'; } };
  const T = (ko, en, ja) => { const l = LANG(); return l === 'en' ? en : l === 'ja' ? ja : ko; };
  const KEY = { TYPE_VIIC: 'VIIC', GATO: 'GATO', I_15: 'I15' };
  const NAME = { VIIC: ['Type VIIC', 'Type VIIC', 'VIIC型'], GATO: ['Gato급', 'Gato class', 'ガトー級'], I15: ['I-15형 (B1형)', 'I-15 class (Type B1)', '伊十五型 (巡潜乙型)'] };
  const img = {};
  function load(k, which) {
    const id = k + '_' + which; if (img[id]) return img[id];
    const im = new Image(); im.decoding = 'async'; im.src = A[k][which]; img[id] = im; return im;
  }
  const ready = im => im && im.complete && im.naturalWidth > 0;

  /* ─────────────── 함 상태 측면도 ─────────────── */
  let sv = null;
  function buildSide() {
    const card = [...document.querySelectorAll('.pane[data-pane="boat"] > .card')].find(c => { const h = c.querySelector(':scope > h3'); return h && h.textContent.trim().startsWith('함 상태'); });
    if (!card) return null;
    const wrap = document.createElement('div'); wrap.id = 'epSideView';
    wrap.style.cssText = 'position:relative;margin:2px 0 8px;border-radius:8px;overflow:hidden;background:linear-gradient(180deg,#5b6a75 0%,#46545e 52%,#2b363e 100%)';
    const cv = document.createElement('canvas'); cv.style.cssText = 'display:block;width:100%;height:auto';
    wrap.appendChild(cv);
    const h3 = card.querySelector(':scope > h3'); h3.after(wrap);
    return { wrap, cv, key: '', k: null, off: document.createElement('canvas') };
  }
  function drawSide(b, spec) {
    if (!sv || !sv.wrap.isConnected) sv = buildSide(); if (!sv) return;
    /* 화면 배치는 0.5초마다만 잰다(매 장면 재면 배치 계산을 강제한다) */
    const nowT = performance.now();
    if (!sv.mAt || nowT - sv.mAt > 500) { sv.mAt = nowT; sv.vis = !!sv.wrap.offsetParent || sv.wrap.style.display === 'none'; sv.cw = sv.wrap.clientWidth || 360; }
    if (!sv.vis) return;                                                         /* 함 상태 묶음이 닫혀 있으면 그리지 않는다 */
    const k = KEY[spec && spec.id]; sv.wrap.style.display = k ? '' : 'none'; if (!k) return;
    const im = load(k, 'side'); if (!ready(im)) { im.onload = () => { sv.key = ''; }; return; }
    const M = A[k].meta.side, dmg = b.damage || {}, flood = +b.flood || 0, hp = +b.hp || 0;
    const dpr = Math.min(2, window.devicePixelRatio || 1), W = Math.max(200, Math.round(sv.cw || 360));
    const H = Math.round(W * M.h / M.w) + 18;
    const pulse = (dmg.depthCtrl > 0.1 || dmg.engine > 0.1 || flood > 0.02) ? Math.round(performance.now() / 160) % 8 : 0;
    const key = [k, W, dpr, LANG(), Math.round(hp), Math.round((dmg.depthCtrl || 0) * 20), Math.round((dmg.engine || 0) * 20), Math.round(flood * 40), pulse].join('|');
    if (key === sv.key) return; sv.key = key;
    const cv = sv.cv; if (cv.width !== Math.round(W * dpr) || cv.height !== Math.round(H * dpr)) { cv.width = Math.round(W * dpr); cv.height = Math.round(H * dpr); }
    const c = cv.getContext('2d'); c.setTransform(dpr, 0, 0, dpr, 0, 0); c.clearRect(0, 0, W, H);
    const ih = W * M.h / M.w, X = x => (x - M.x0) / (M.x1 - M.x0) * W, Z = z => (M.z1 - z) / (M.z1 - M.z0) * ih;
    /* 그림 + 겹침은 배 모양 안에서만 — 따로 그린 뒤 붙인다 */
    const o = sv.off; o.width = cv.width; o.height = Math.round(ih * dpr); const x = o.getContext('2d');
    x.setTransform(dpr, 0, 0, dpr, 0, 0); x.clearRect(0, 0, W, ih); x.drawImage(im, 0, 0, W, ih);
    x.globalCompositeOperation = 'source-atop';
    const glow = 0.55 + 0.45 * Math.sin(pulse / 8 * Math.PI * 2);
    const zone = (r, sev) => { if (sev <= 0.1) return; const a = (sev > 0.5 ? 0.40 : 0.24) * (0.7 + 0.3 * glow);
      x.fillStyle = 'rgba(230,70,50,' + a.toFixed(3) + ')'; x.fillRect(X(r[0]), 0, X(r[1]) - X(r[0]), ih); };
    zone(M.zones.bow, dmg.depthCtrl || 0); zone(M.zones.stern, dmg.depthCtrl || 0); zone(M.zones.engine, dmg.engine || 0);
    if (flood > 0.02) { /* 선체 안에 찬 물 — 용골에서부터 차오른다 */
      const top = Z(-5.0 + Math.min(1, flood) * 6.0);
      x.fillStyle = 'rgba(60,140,210,' + (0.42 + 0.12 * glow).toFixed(3) + ')'; x.fillRect(0, top, W, ih - top);
      x.fillStyle = 'rgba(170,220,255,.55)'; x.fillRect(0, top, W, 1.2); }
    if (hp < 100) { x.fillStyle = 'rgba(0,0,0,' + (Math.min(0.35, (100 - hp) / 100 * 0.45)).toFixed(3) + ')'; x.fillRect(0, 0, W, ih); }
    x.globalCompositeOperation = 'source-over';
    c.drawImage(o, 0, 0, W, ih);
    /* 글씨 — 손상 자리 이름, 아래 줄에 함명 */
    c.font = '600 10.5px system-ui'; c.textBaseline = 'top';
    const tag = (r, txt, col) => { const cx = (X(r[0]) + X(r[1])) / 2, w = c.measureText(txt).width + 10;
      c.fillStyle = 'rgba(10,14,18,.78)'; c.fillRect(cx - w / 2, ih * 0.06, w, 16); c.fillStyle = col; c.textAlign = 'center'; c.fillText(txt, cx, ih * 0.06 + 3); };
    if ((dmg.depthCtrl || 0) > 0.1) { const t = T('수평타', 'Planes', '潜舵'); tag(M.zones.bow, t, '#ff9a86'); tag(M.zones.stern, t, '#ff9a86'); }
    if ((dmg.engine || 0) > 0.1) tag(M.zones.engine, T('기관', 'Engines', '機関'), '#ff9a86');
    if (flood > 0.02) tag(M.zones.ctrl, T('침수 ', 'Flooding ', '浸水 ') + Math.round(flood * 100) + '%', '#9fd4ff');
    c.textAlign = 'left'; c.fillStyle = 'rgba(190,205,215,.78)'; c.font = '500 10.5px system-ui';
    c.fillText(T(NAME[k][0], NAME[k][1], NAME[k][2]) + ' · ' + T('선체 ', 'Hull ', '船体 ') + Math.round(hp) + '%', 6, ih + 3);
    c.textAlign = 'right'; c.fillStyle = 'rgba(150,165,175,.6)';
    c.fillText(Math.round((M.x1 - M.x0) * 10) / 10 + ' m', W - 6, ih + 3);
  }

  /* ─────────────── 출항 · 귀항 장면 ─────────────── */
  let SC = null;
  function homePortName(C) {
    try { const TH = window.THEATERS && (window.THEATERS.THEATERS || window.THEATERS), t = TH && TH[C.theater]; if (!t || !t.ports) return '';
      let best = null, bd = 1e9; for (const p of t.ports) { if (p.role !== 'HOME') continue; const d = Math.hypot(p.x - C.x, p.y - C.y); if (d < bd) { bd = d; best = p; } }
      return best ? best.name : ''; } catch (e) { return ''; }
  }
  function waterline(im) {   /* 그림 아래 가장자리 = 물에 닿는 선. 세로줄마다 한 번 재 둔다 */
    if (im._wl) return im._wl;
    const w = im.naturalWidth, h = im.naturalHeight, o = document.createElement('canvas'); o.width = w; o.height = h;
    const x = o.getContext('2d'); x.drawImage(im, 0, 0); const d = x.getImageData(0, 0, w, h).data, wl = new Float32Array(w);
    for (let i = 0; i < w; i++) { let y = h - 1; while (y > 0 && d[(y * w + i) * 4 + 3] < 40) y--; wl[i] = y > 0 ? y : -1; }
    im._wl = wl; return wl;
  }
  function makeFake(night, sea, vis, wxId) {
    return { time: 0, night: night, theater: 'ATLANTIC', weather: { id: wxId, vis: vis, sea: sea }, boat: { depth: 0, periscopeBearing: 90, heading: 90, elev: 0, x: 0, y: 0 } };
  }
  function play(kind, info) {
    const k = KEY[info.boatId]; if (!k) return Promise.resolve();
    const im = load(k, 'quarter');
    return new Promise(res => {
      const go = () => {
        let ov = $('epSail');
        if (!ov) { ov = document.createElement('div'); ov.id = 'epSail';
          ov.style.cssText = 'position:fixed;inset:0;z-index:9300;background:#05080b;opacity:0;transition:opacity .6s;touch-action:none';
          ov.innerHTML = '<canvas style="position:absolute;inset:0;width:100%;height:100%"></canvas>' +
            '<div id="epSailCap" style="position:absolute;left:0;right:0;bottom:12%;text-align:center;color:#dfe8ee;font:500 13px system-ui;letter-spacing:.06em;text-shadow:0 1px 6px #000;opacity:0;transition:opacity 1s"></div>' +
            '<div id="epSailLine" style="position:absolute;left:18px;right:18px;top:14%;text-align:left;color:#e8eef2;font:500 14.5px/1.5 system-ui;text-shadow:0 1px 8px #000;opacity:0;transition:opacity .5s"></div>' +
            '<div id="epSailSkip" style="position:absolute;right:14px;bottom:18px;color:rgba(220,230,236,.55);font:12px system-ui">' + '</div>';
          document.body.appendChild(ov); }
        const cv = ov.querySelector('canvas'), cap = $('epSailCap');
        $('epSailSkip').textContent = T('누르면 넘깁니다', 'Tap to skip', 'タップでスキップ');
        cap.innerHTML = info.cap; cap.style.opacity = 0;
        ov.style.display = 'block'; requestAnimationFrame(() => { ov.style.opacity = 1; });
        const wx = info.wx || (kind === 'out' ? { night: 0.12, sea: 2.5, vis: 0.85, id: 'haze' } : { night: 0.48, sea: 2, vis: 0.95, id: 'clear' });
        const lines = Array.isArray(info.lines) ? info.lines : [], lineEl = $('epSailLine'); let lineIx = -1;
        lineEl.style.opacity = 0; lineEl.innerHTML = '';
        const fake = makeFake(wx.night, wx.sea, wx.vis, wx.id);
        const sc = document.createElement('canvas'), sx = sc.getContext('2d');
        const foam = []; let t0 = performance.now(), raf = 0, done = false;
        const DUR = info.dur || 7.5;
        SC = { stop: () => finish() };
        function finish() { if (done) return; done = true; cancelAnimationFrame(raf); lineEl.style.opacity = 0;
          /* v6.84.4 — hold: 검은 막을 걷지 않고 다음 장면(또는 판 준비)으로 넘긴다 — 사이에 제목 화면이 비치지 않게 */
          if (info.hold) { try { const x = cv.getContext('2d'); x.fillStyle = '#05080b'; x.fillRect(0, 0, cv.width, cv.height); } catch (e) {} cap.style.opacity = 0; SC = null; setTimeout(res, 80); return; }
          ov.style.opacity = 0; setTimeout(() => { ov.style.display = 'none'; SC = null; res(); }, 620); }
        ov.onclick = finish;
        setTimeout(() => { cap.style.opacity = 1; }, 900);
        const wl = waterline(im), MQ = A[k].meta.quarter;
        /* 장면 빛에 맞춰 배를 물들인다(흐린 낮은 차갑게, 해 질 녘은 어둡고 따뜻하게) — 한 번만 */
        const tint = document.createElement('canvas'); tint.width = im.naturalWidth; tint.height = im.naturalHeight;
        { const x = tint.getContext('2d'); x.drawImage(im, 0, 0); x.globalCompositeOperation = 'source-atop';
          x.fillStyle = kind === 'out' ? 'rgba(52,64,74,.16)' : 'rgba(40,26,24,.55)'; x.fillRect(0, 0, tint.width, tint.height);
          const g = x.createLinearGradient(0, 0, 0, tint.height); g.addColorStop(0, 'rgba(255,255,255,0)'); g.addColorStop(1, 'rgba(0,0,0,.25)'); x.fillStyle = g; x.fillRect(0, 0, tint.width, tint.height); }
        function frame(now) {
          const t = (now - t0) / 1000; if (t > DUR) { finish(); return; }
          /* 대사 — 시각이 되면 한 줄씩 바꾼다 */
          { let ix = -1; for (let i = 0; i < lines.length; i++) if (t >= lines[i].at) ix = i;
            if (ix !== lineIx) { lineIx = ix; const L = lines[ix];
              if (L) { lineEl.style.opacity = 0; setTimeout(() => { lineEl.innerHTML = (L.who ? '<div style="font:600 11px system-ui;letter-spacing:.1em;color:' + (L.urgent ? '#ffb27a' : '#9fc4d8') + ';margin-bottom:3px">' + L.who + '</div>' : '') + L.text; lineEl.style.opacity = 1; }, 220);
                if (L.snd) try { window.Snd && Snd.event && Snd.event(L.snd, L.sndOpt || {}); } catch (e) {} } } }
          const dpr = Math.min(2, window.devicePixelRatio || 1), W = ov.clientWidth, H = ov.clientHeight;
          if (cv.width !== Math.round(W * dpr) || cv.height !== Math.round(H * dpr)) { cv.width = Math.round(W * dpr); cv.height = Math.round(H * dpr); }
          const c = cv.getContext('2d'); c.setTransform(dpr, 0, 0, dpr, 0, 0);
          /* 바다와 하늘 — 제목 화면과 같은 그리기. 가로로 길게 그려 위아래를 맞춘다 */
          /* 세로로 긴 화면에서는 바다 그리기가 아래쪽(가까운 물)을 못 그린다 — 제목 화면처럼 가로로 넓게 그려 가운데만 쓴다 */
          const OV = window.ObservationVisuals, U = window.UBOAT, q = 0.42, WIDE = Math.max(1, (H / W) * 0.85), SW = Math.round(W * WIDE * q), SH = Math.round(H * q);
          if (sc.width !== SW || sc.height !== SH) { sc.width = SW; sc.height = SH; }
          let ok = false;
          if (OV && U && OV.paintBase) { const real = U.state; fake.time = t + 40; U.state = () => fake;
            try { OV.paintBase(sx, SW, SH, { visibility: wx.vis, seaState: wx.sea, time: fake.time, phase: 0.37, horizonRatio: 0.40 }); ok = true; } catch (e) {} finally { U.state = real; } }
          if (ok) c.drawImage(sc, (SW - W * q) / 2, 2, W * q, SH - 2, 0, 0, W, H);
          else { const g = c.createLinearGradient(0, 0, 0, H); g.addColorStop(0, '#45525c'); g.addColorStop(0.4, '#8b98a0'); g.addColorStop(0.401, '#2a3a44'); g.addColorStop(1, '#0d161c'); c.fillStyle = g; c.fillRect(0, 0, W, H); }
          /* 배 — 가로를 화면보다 넓게, 천천히 지나간다. 출항은 오른쪽으로, 귀항은 왼쪽으로 */
          const bw = Math.max(W * 1.04, 420), s = bw / MQ.w, bh = MQ.h * s;
          const u = t / DUR, slide = (kind === 'out' ? -0.16 + 0.30 * u : 0.14 - 0.30 * u) * W;
          const bx = (W - bw) / 2 + slide, by = H * 0.60 - bh * 0.62;
          const bob = Math.sin(t * 1.3) * 2.2, roll = Math.sin(t * 0.9 + 0.6) * 0.008;
          c.save();
          if (kind === 'in') { c.translate(W, 0); c.scale(-1, 1); }
          const bxx = kind === 'in' ? W - bx - bw : bx;
          c.translate(bxx + bw / 2, by + bh / 2 + bob); c.rotate(roll); c.translate(-bw / 2, -bh / 2);
          /* 물에 비친 어두운 그림자 */
          c.fillStyle = 'rgba(0,0,0,.18)';
          c.beginPath(); for (let i = 0; i <= 40; i++) { const px = i / 40 * MQ.w, yy = wl[Math.min(wl.length - 1, Math.round(px))]; if (yy < 0) continue; c.lineTo(px * s, yy * s + 2); }
          for (let i = 40; i >= 0; i--) { const px = i / 40 * MQ.w, yy = wl[Math.min(wl.length - 1, Math.round(px))]; if (yy < 0) continue; c.lineTo(px * s, yy * s + 10 + 8 * i / 40); }
          c.closePath(); c.fill();
          c.drawImage(tint, 0, 0, bw, bh);
          /* 물에 닿는 선 — 선체를 따라 하얗게 부서지는 얇은 띠(이물 쪽이 굵다) */
          c.lineCap = 'round';
          for (let i = 0; i < 60; i++) { const px0 = i / 60 * MQ.w, px1 = (i + 1) / 60 * MQ.w, y0 = wl[Math.min(wl.length - 1, Math.round(px0))], y1 = wl[Math.min(wl.length - 1, Math.round(px1))];
            if (y0 < 0 || y1 < 0) continue; const bowness = px0 / MQ.w, flick = 0.65 + 0.35 * Math.sin(t * 7 + i * 1.3);
            c.strokeStyle = 'rgba(226,232,236,' + ((0.10 + 0.32 * bowness * bowness) * flick).toFixed(3) + ')'; c.lineWidth = 1 + 2.5 * bowness;
            c.beginPath(); c.moveTo(px0 * s, y0 * s - 0.5); c.lineTo(px1 * s, y1 * s - 0.5); c.stroke(); }
          /* 격침 깃발 — 잠망경에서 함교 뒤쪽으로 줄을 늘어뜨린다 */
          if (info.pennants > 0) {
            const m = MQ.mast, ax = m[0] * s, ay = m[1] * s + 4, ex = ax - 70 * s * 2.2, ey = ay + 62 * s * 2.2, n = Math.min(10, info.pennants);
            c.strokeStyle = 'rgba(20,20,22,.9)'; c.lineWidth = 1; c.beginPath(); c.moveTo(ax, ay); c.quadraticCurveTo((ax + ex) / 2, ey - 6, ex, ey); c.stroke();
            for (let i = 0; i < n; i++) { const f = (i + 0.6) / (n + 0.2), px = ax + (ex - ax) * f, py = ay + (ey - ay) * f + Math.sin(f * Math.PI) * 4;
              const flap = Math.sin(t * 5 + i * 1.7) * 3, L = 16 + 4 * Math.sin(i * 2.3);
              c.fillStyle = 'rgba(238,238,232,.95)'; c.beginPath(); c.moveTo(px, py); c.lineTo(px - L * 0.25, py + L + flap); c.lineTo(px + 4, py + 2); c.closePath(); c.fill(); } }
          c.restore();
          /* 이물 물결과 뒤로 흐르는 항적 — 물에 닿는 선을 따라 거품을 뿌린다 */
          const dir = kind === 'out' ? 1 : -1, mapX = px => kind === 'out' ? bx + px * s : W - (bx + px * s);
          for (let j = 0; j < 3; j++) { const r = Math.random(), px = (0.55 + 0.45 * Math.sqrt(r)) * MQ.w, yy = wl[Math.min(wl.length - 1, Math.round(px))]; if (yy < 0) continue;
            const bowness = (px / MQ.w - 0.55) / 0.45;
            foam.push({ x: mapX(px), y: by + bob + yy * s + 0.5, vx: -dir * (20 + 40 * (1 - bowness)), vy: Math.random() * 0.8, a: 0.20 + 0.25 * bowness, r: 0.8 + 1.6 * Math.random(), len: 4 + 10 * Math.random(), life: 0.7 + Math.random() * 1.2, age: 0 }); }
          { const st = MQ.stern, yy = by + bob + st[1] * s + 2; for (let j = 0; j < 2; j++) foam.push({ x: mapX(st[0]) - dir * Math.random() * 20, y: yy + Math.random() * 4, vx: -dir * (25 + Math.random() * 15), vy: (Math.random() - 0.5) * 1.2, a: 0.22, r: 1 + Math.random() * 1.6, len: 10 + 16 * Math.random(), life: 2 + Math.random() * 2.5, age: 0 }); }
          const dt = 1 / 60;
          for (let i = foam.length - 1; i >= 0; i--) { const p = foam[i]; p.age += dt; if (p.age > p.life) { foam.splice(i, 1); continue; }
            p.x += p.vx * dt; p.y += p.vy * dt; p.vx *= 0.985; p.len += dt * 6;
            const a = p.a * Math.sin(Math.PI * Math.min(1, p.age / p.life)); c.fillStyle = 'rgba(222,229,233,' + a.toFixed(3) + ')';
            c.beginPath(); c.ellipse(p.x, p.y, p.len, p.r * 0.6, 0, 0, 6.283); c.fill(); }
          if (foam.length > 900) foam.splice(0, foam.length - 900);
          /* 위아래 검은 띠와 시작·끝 어둠 */
          const vig = c.createLinearGradient(0, 0, 0, H); vig.addColorStop(0, 'rgba(0,0,0,.55)'); vig.addColorStop(0.16, 'rgba(0,0,0,0)'); vig.addColorStop(0.78, 'rgba(0,0,0,0)'); vig.addColorStop(1, 'rgba(0,0,0,.7)');
          c.fillStyle = vig; c.fillRect(0, 0, W, H);
          const fade = Math.max(0, 1 - t / 0.9) + Math.max(0, (t - (DUR - 1.0)) / 1.0);
          if (fade > 0) { c.fillStyle = 'rgba(5,8,11,' + Math.min(1, fade).toFixed(3) + ')'; c.fillRect(0, 0, W, H); }
          raf = requestAnimationFrame(frame);
        }
        raf = requestAnimationFrame(frame);
      };
      if (ready(im)) go(); else { im.onload = go; im.onerror = () => res(); }
    });
  }

  function captionOut() {
    const C = window.Campaign && Campaign.state && Campaign.state(); if (!C) return null;
    const k = KEY[C.boatId]; if (!k) return null;
    const port = homePortName(C), day = ($('wDay') && $('wDay').textContent) || '';
    return { boatId: C.boatId, pennants: 0,
      cap: '<div style="font:600 15px system-ui;letter-spacing:.14em;margin-bottom:5px">' + T('출 항', 'OUTWARD BOUND', '出 港') + '</div>' +
           [port, day, T(NAME[k][0], NAME[k][1], NAME[k][2])].filter(Boolean).join(' · ') };
  }
  function captionIn(rep) {
    const C = window.Campaign && Campaign.state && Campaign.state(); if (!C || !rep) return null;
    const k = KEY[C.boatId]; if (!k) return null;
    const port = homePortName(C), n = rep.sunkCount || 0;
    const sunk = n ? T('격침 ' + n + '척 · ' + (rep.tonnage || 0).toLocaleString() + '톤', n + ' sunk · ' + (rep.tonnage || 0).toLocaleString() + ' t', '撃沈 ' + n + '隻 · ' + (rep.tonnage || 0).toLocaleString() + 'トン') : T('전과 없음', 'No sinkings', '戦果なし');
    return { boatId: C.boatId, pennants: k === 'VIIC' ? n : 0,
      cap: '<div style="font:600 15px system-ui;letter-spacing:.14em;margin-bottom:5px">' + T('귀 항', 'HOME', '帰 港') + '</div>' +
           [port, T(rep.days + '일', rep.days + ' days', rep.days + '日'), sunk].filter(Boolean).join(' · ') };
  }
  function fxOff() { try { return localStorage.getItem('ep.sailScene') === 'off'; } catch (e) { return false; } }

  /* 출항 — 사령부 「출항」 단추가 새 초계를 만든 직후 부른다 */
  function onDepart() {
    if (fxOff()) return; const info = captionOut(); if (info) play('out', info);
  }
  /* 귀항 — 보고서를 열기 직전에 부른다. 장면을 시작했으면 true(끝나면 then 을 부른다) */
  function beforeReport(then) {
    const rep = window.Campaign && Campaign.patrolReport && Campaign.patrolReport(), C = window.Campaign && Campaign.state && Campaign.state();
    const home = rep && rep.survived && String(rep.reason || '').indexOf('귀항') >= 0;
    if (!home || fxOff() || !C || C._epSailShown) return false;
    const info = captionIn(rep); if (!info) return false;
    C._epSailShown = true; play('in', info).then(() => { try { then(); } catch (e) {} });
    return true;
  }
  /* hold 로 붙잡아 둔 검은 막을 천천히 걷는다 */
  function release() { const ov = $('epSail'); if (!ov || ov.style.display === 'none') return; ov.style.opacity = 0; setTimeout(() => { if (!SC) ov.style.display = 'none'; }, 650); }
  window.EP_V676_SUBART = { version: '6.76.0', drawSide, play, release, stop: () => SC && SC.stop(), captionOut, captionIn, onDepart, beforeReport };
})();
