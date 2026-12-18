/* ══════════ v6.91.0 상황 화면 효과 ══════════
   기존 입자(먼지·물방울·기포)에 더해, 무슨 일이 벌어졌는지 **한눈에 알 수 있는** 빛의 신호를 얹는다.
   · 탐신음 맞음  — 처음 들릴 때·호위가 우리를 새로 쥘 때·아주 가까울 때만, 온 쪽에서 푸른 파면이 쓸고 지나간다.
   · 어뢰 발사    — 함수(아래)·함미(위)에서 압축공기 파동이 퍼지고, 발사 수만큼 시간차로 터진다.
   · 가까운 폭뢰  — 흰 섬광, 충격파 고리, 붉은 테두리. 아주 가까우면 조명이 나갔다가 붉은 비상등이 깜빡인다.
   · 거친 바다    — 물 위에서는 물보라와 흘러내리는 물막, 얕은 물속에서는 너울이 화면을 느리게 오르내린다.
   · 압궤 위험    — 안전심도 아래에서 위험도에 비례해 붉은 테두리가 맥박친다.
   누르는 데는 방해하지 않는다(통과). 동작 줄이기 설정이면 움직임은 줄이고 색 신호만 남긴다. */
(function EP_SITFX(){
  'use strict';
  const U = window.UBOAT; if (!U) return;
  const reduced = () => !!(window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches);
  const rnd = (a, b) => a + Math.random() * (b - a);
  let pingSt = { lastHeard: null, held: false, lastCloseFx: -1e9 };
  let cv, cx, W = 0, H = 0, dpr = 1, FX = [], lastG = null, seen = new WeakSet(), sprayAcc = 0, last = performance.now(), dirty = false;
  function size() { dpr = Math.min(1.5, window.devicePixelRatio || 1); W = innerWidth; H = innerHeight; cv.width = Math.round(W * dpr); cv.height = Math.round(H * dpr); }
  let onAt = -1e9, onVal = false;
  function visible() {
    const now = performance.now(); if (now - onAt < 200) return onVal && !!U.state(); onAt = now;
    const app = document.getElementById('app'); if (!app || !U.state()) return (onVal = false);
    if (document.body.classList.contains('inworld') || document.body.classList.contains('inhq')) return (onVal = false);
    if (app.offsetParent === null && getComputedStyle(app).display === 'none') return (onVal = false);
    return (onVal = !document.querySelector('#world.on') && !document.querySelector('#ovStart.on') && !document.querySelector('#ovEnd.on'));
  }
  const add = o => { if (FX.length < 80) FX.push(Object.assign({ age: 0 }, o)); };

  /* ── 사건 ── */
  U.on((kind, d) => {
    if (!visible()) return;
    const g = U.state(); if (!g) return;
    if (kind === 'ping') {
      /* 탐신음은 호위마다 몇 초에 한 번씩 온다 — 전부 그리면 화면을 볼 수 없다.
         그리는 것은 세 가지뿐: ① 한동안 조용하다가 처음 들린 탐신음 ② 호위가 우리를 **새로 쥔** 순간
         ③ 아주 가까운(1.2km 안) 탐신음 — 이것도 30초에 한 번. (실측: 어려움 호송선단 30분, 탐신음 551번 → 그림 48번) */
      const gt = g.time, held = (g.escorts || []).some(e => !e.sunk && e.alertState === 'CONTACT');
      const close = d && d.range != null && d.range < 1200;
      const first = gt - (pingSt.lastHeard == null ? -1e9 : pingSt.lastHeard) > 60;
      const grabbed = held && !pingSt.held;
      pingSt.lastHeard = gt; pingSt.held = held;
      let why = first ? 'first' : grabbed ? 'grab' : (close && gt - pingSt.lastCloseFx > 30) ? 'close' : null;
      if (!why) return;
      if (why === 'close') pingSt.lastCloseFx = gt;
      pingSt.fx = (pingSt.fx || 0) + 1;
      const side = d && d.pan != null ? (d.pan < -0.15 ? -1 : d.pan > 0.15 ? 1 : 0) : 0;
      const k = why === 'grab' ? 1 : why === 'close' ? 0.7 : 0.5;
      add({ t: 'ping', side, k, life: 1.25 });
      if (why === 'grab') add({ t: 'ping', side, k: 0.7, life: 1.25, delay: 0.22 });
    } else if (kind === 'fire') {
      const n = Math.max(1, Math.min(6, (d && d.count) || 1)), aft = !!(d && d.aft);
      for (let i = 0; i < n; i++) add({ t: 'launch', aft, life: 0.9, delay: i * 0.28, x: 0.5 + (i - (n - 1) / 2) * 0.07 });
    }
  });

  function scan(g, dt) {
    const b = g.boat;
    for (const bm of (g.booms || [])) {
      if (seen.has(bm)) continue; seen.add(bm); if (g.time - bm.t > 1.5) continue;
      const dz = (bm.depth != null ? bm.depth : 0) - b.depth, dd = Math.hypot(bm.x - b.x, bm.y - b.y, dz);
      if (dd > 380 || (bm.depth != null && bm.depth < 3 && b.depth > 10 && dd > 200)) continue;
      const k = Math.pow(1 - dd / 380, 1.3);
      /* 폭발 방향 — 선수 기준으로 화면 왼쪽·오른쪽 */
      const brg = Math.atan2(bm.x - b.x, bm.y - b.y) * 180 / Math.PI, rel = ((brg - (b.heading || 0)) % 360 + 540) % 360 - 180;
      add({ t: 'boom', k, life: 0.9 + k * 0.8, sx: 0.5 + Math.sin(rel * Math.PI / 180) * 0.42, sy: 0.5 - Math.cos(rel * Math.PI / 180) * 0.38 });
      if (k > 0.55) add({ t: 'redlight', k, life: 2.8 });
    }
    /* 거친 바다 */
    const sea = (g.weather && g.weather.sea) || 0;
    if (b.depth <= 3 && sea >= 4) {
      sprayAcc += dt * (sea - 3) * 0.09;
      if (sprayAcc > 1) { sprayAcc = 0; add({ t: 'spray', k: Math.min(1, (sea - 3) / 4), life: 2.6, side: Math.random() < 0.5 ? -1 : 1 }); }
    }
  }
  function edge(side, a, rgb) {   /* side −1 왼쪽, 1 오른쪽, 0 위아래 전체 */
    if (a <= 0.004) return;
    const w = Math.max(W, H) * 0.32;
    if (side === 0) {
      const g1 = cx.createRadialGradient(W / 2, H / 2, Math.min(W, H) * 0.35, W / 2, H / 2, Math.hypot(W, H) * 0.62);
      g1.addColorStop(0, 'rgba(' + rgb + ',0)'); g1.addColorStop(1, 'rgba(' + rgb + ',' + a.toFixed(3) + ')');
      cx.fillStyle = g1; cx.fillRect(0, 0, W, H); return;
    }
    const x0 = side < 0 ? 0 : W, g2 = cx.createLinearGradient(x0, 0, x0 - side * w, 0);
    g2.addColorStop(0, 'rgba(' + rgb + ',' + a.toFixed(3) + ')'); g2.addColorStop(1, 'rgba(' + rgb + ',0)');
    cx.fillStyle = g2; cx.fillRect(side < 0 ? 0 : W - w, 0, w, H);
  }

  function draw(dt, g) {
    cx.setTransform(dpr, 0, 0, dpr, 0, 0); cx.clearRect(0, 0, W, H);
    const rm = reduced();
    /* 너울 — 얕은 물속·물 위, 거친 바다 */
    const sea = (g.weather && g.weather.sea) || 0, b = g.boat;
    if (sea >= 5 && b.depth <= 22) {
      const k = Math.min(1, (sea - 4) / 4) * (b.depth <= 3 ? 1 : 1 - b.depth / 26);
      const ph = g.time * (2 * Math.PI / 9), off = rm ? 0 : Math.sin(ph) * H * 0.06;
      const gr = cx.createLinearGradient(0, H * 0.62 + off, 0, H);
      gr.addColorStop(0, 'rgba(10,40,48,0)'); gr.addColorStop(1, 'rgba(10,40,48,' + (0.22 * k).toFixed(3) + ')');
      cx.fillStyle = gr; cx.fillRect(0, 0, W, H);
      const gt = cx.createLinearGradient(0, 0, 0, H * 0.3 - off);
      gt.addColorStop(0, 'rgba(10,40,48,' + (0.14 * k * (0.5 + 0.5 * Math.sin(ph + 1.4))).toFixed(3) + ')'); gt.addColorStop(1, 'rgba(10,40,48,0)');
      cx.fillStyle = gt; cx.fillRect(0, 0, W, H);
    }
    /* v6.92 고장 — 기울기와 비상등 */
    let hs = null; try { hs = U.hullStatus && U.hullStatus(); } catch (e) {}
    if (hs && !hs.outcome) {
      const pt = hs.pitch || 0;
      if (Math.abs(pt) > 1.5) {   /* 낮은 쪽(이물이 숙이면 왼쪽=함수 쪽)으로 어둠과 물이 고인다 */
        const k = Math.min(1, Math.abs(pt) / 14), low = pt > 0 ? 0 : W;
        const gr = cx.createLinearGradient(low, 0, W - low, 0);
        gr.addColorStop(0, 'rgba(0,10,16,' + (0.38 * k).toFixed(3) + ')'); gr.addColorStop(0.55, 'rgba(0,10,16,0)');
        cx.fillStyle = gr; cx.fillRect(0, 0, W, H);
        /* 수평 기준선 두 줄 — 배가 기운 만큼 화면에 대해 기울어 보인다 */
        const ang = -pt * Math.PI / 180 * (rm ? 0.6 : 1);
        cx.save(); cx.translate(W / 2, H * 0.5); cx.rotate(ang);
        cx.strokeStyle = 'rgba(255,190,90,' + (0.16 + 0.18 * k).toFixed(3) + ')'; cx.lineWidth = 1; cx.setLineDash([10, 8]);
        for (const yy of [-H * 0.3, H * 0.3]) { cx.beginPath(); cx.moveTo(-W, yy); cx.lineTo(W, yy); cx.stroke(); }
        cx.setLineDash([]); cx.restore();
      }
      if (hs.faults && hs.faults.battery && hs.faults.battery.gas > 0.02) {   /* 염소가스 — 누런 안개가 아래에서 차오른다 */
        const k = Math.min(1, hs.faults.battery.gas), ph = performance.now() / 1000;
        const gr = cx.createLinearGradient(0, H, 0, H * (0.55 - 0.35 * k));
        gr.addColorStop(0, 'rgba(150,160,40,' + (0.34 * k).toFixed(3) + ')'); gr.addColorStop(1, 'rgba(150,160,40,0)');
        cx.fillStyle = gr; cx.fillRect(0, 0, W, H);
        cx.fillStyle = 'rgba(160,170,60,' + (0.06 + 0.05 * Math.sin(ph * 0.7)).toFixed(3) + ')'; cx.fillRect(0, 0, W, H);
      }
      if (hs.faults && hs.faults.lights > 0) {
        const fl = Math.random() < 0.06 ? 0.55 : 1;
        cx.fillStyle = 'rgba(60,0,0,' + (0.30 * fl).toFixed(3) + ')'; cx.fillRect(0, 0, W, H);
        edge(0, 0.30 * fl, '40,0,0');
      }
    }
    /* 압궤 위험 */
    try { const h = U.hullStatus && U.hullStatus(); if (h && h.zone === 'CRUSH' && !h.outcome) {
      const beat = 0.5 + 0.5 * Math.sin(performance.now() / 1000 * (2 + h.risk * 4) * Math.PI);
      edge(0, (0.12 + 0.33 * h.risk) * (0.55 + 0.45 * beat), '150,10,10'); } } catch (e) {}

    for (const f of FX) {
      if (f.delay > 0) { f.delay -= dt; continue; }
      f.age += dt; const u = Math.min(1, f.age / f.life), a = 1 - u;
      if (f.t === 'ping') {
        const sx = f.side < 0 ? -W * 0.15 : f.side > 0 ? W * 1.15 : W / 2, sy = f.side === 0 ? -H * 0.2 : H * 0.45;
        const R = Math.hypot(W, H) * 1.25 * u;
        cx.lineWidth = 2 + 10 * a; cx.strokeStyle = 'rgba(120,215,255,' + (0.55 * f.k * a).toFixed(3) + ')';
        cx.beginPath(); cx.arc(sx, sy, Math.max(1, R), 0, 6.283); cx.stroke();
        cx.lineWidth = 1; cx.strokeStyle = 'rgba(200,240,255,' + (0.35 * f.k * a).toFixed(3) + ')';
        cx.beginPath(); cx.arc(sx, sy, Math.max(1, R - 14), 0, 6.283); cx.stroke();
        edge(f.side, 0.32 * f.k * Math.pow(a, 1.5), '70,170,230');
      } else if (f.t === 'launch') {
        const x = W * f.x, y = f.aft ? -10 : H + 10, dir = f.aft ? 1 : -1;
        if (f.age < 0.12) { cx.fillStyle = 'rgba(230,245,255,' + (0.12 * (1 - f.age / 0.12)).toFixed(3) + ')'; cx.fillRect(0, 0, W, H); }
        const R = Math.min(W, H) * (0.08 + 0.55 * Math.pow(u, 0.6));
        cx.lineWidth = 2 + 6 * a; cx.strokeStyle = 'rgba(215,238,255,' + (0.5 * a).toFixed(3) + ')';
        cx.beginPath(); cx.ellipse(x, y, R * 1.4, R * 0.8, 0, 0, 6.283); cx.stroke();
        cx.strokeStyle = 'rgba(215,238,255,' + (0.28 * a).toFixed(3) + ')'; cx.lineWidth = 1.2;
        for (let i = 0; i < 7; i++) { const ox = (i - 3) * 9, L = (40 + 160 * u) * (0.6 + 0.4 * Math.sin(i * 2.1));
          cx.beginPath(); cx.moveTo(x + ox, y + dir * R * 0.5); cx.lineTo(x + ox * 1.6, y + dir * (R * 0.5 + L)); cx.stroke(); }
      } else if (f.t === 'boom') {
        if (f.age < 0.18) { cx.fillStyle = 'rgba(255,250,235,' + (0.55 * f.k * (1 - f.age / 0.18)).toFixed(3) + ')'; cx.fillRect(0, 0, W, H); }
        const R = Math.hypot(W, H) * (0.05 + 0.9 * Math.pow(u, 0.7));
        cx.lineWidth = 3 + 16 * a * f.k; cx.strokeStyle = 'rgba(255,235,210,' + (0.42 * f.k * a).toFixed(3) + ')';
        cx.beginPath(); cx.arc(W * f.sx, H * f.sy, R, 0, 6.283); cx.stroke();
        edge(0, 0.45 * f.k * Math.pow(a, 1.2), '120,15,8');
      } else if (f.t === 'redlight') {
        /* 아주 가까운 폭발 — 주 조명이 나가고 비상등(붉은 빛)이 깜빡이며 들어온다 */
        const on = u < 0.18 ? 0 : (Math.random() < 0.82 ? 1 : 0.35);
        const dark = u < 0.18 ? 0.55 * f.k * (1 - u / 0.18 * 0.4) : 0;
        if (dark > 0) { cx.fillStyle = 'rgba(0,0,0,' + dark.toFixed(3) + ')'; cx.fillRect(0, 0, W, H); }
        if (on) { cx.fillStyle = 'rgba(110,0,0,' + (0.22 * f.k * a * on).toFixed(3) + ')'; cx.fillRect(0, 0, W, H); edge(0, 0.35 * f.k * a * on, '90,0,0'); }
      } else if (f.t === 'spray') {
        if (!f.drops) { f.drops = []; const n = Math.round(30 + 60 * f.k); for (let i = 0; i < n; i++) f.drops.push({ x: f.side < 0 ? rnd(-20, W * 0.6) : rnd(W * 0.4, W + 20), y: rnd(-40, H * 0.15), vx: f.side * rnd(-60, -10) * -1, vy: rnd(120, 420), r: rnd(1, 2.6) }); }
        const sheet = Math.max(0, 1 - f.age / 1.8);
        if (sheet > 0) { const h = H * (0.08 + 0.55 * (1 - sheet)); const gr = cx.createLinearGradient(0, 0, 0, h);
          gr.addColorStop(0, 'rgba(180,215,230,0)'); gr.addColorStop(0.8, 'rgba(180,215,230,' + (0.10 * f.k * sheet).toFixed(3) + ')'); gr.addColorStop(1, 'rgba(180,215,230,0)');
          cx.fillStyle = gr; cx.fillRect(0, 0, W, h); }
        cx.fillStyle = 'rgba(210,232,245,' + (0.6 * a).toFixed(3) + ')';
        for (const p of f.drops) { p.vy += 600 * dt; p.x += p.vx * dt; p.y += p.vy * dt; cx.fillRect(p.x, p.y, p.r, p.r * 2.2); }
      }
    }
    FX = FX.filter(f => f.delay > 0 || f.age < f.life);
  }
  function frame(now) {
    requestAnimationFrame(frame); const rdt = Math.min(0.05, (now - last) / 1000); last = now;
    const g = U.state(), on = g && visible();
    if (g !== lastG) { lastG = g; FX = []; seen = new WeakSet(); pingSt = { lastHeard: null, held: false, lastCloseFx: -1e9 }; }
    if (!on) { if (dirty) { cx.setTransform(1, 0, 0, 1, 0, 0); cx.clearRect(0, 0, cv.width, cv.height); dirty = false; FX = []; } return; }
    const gt = g.time, dt = frame.gt == null ? 0 : Math.max(0, Math.min(1, gt - frame.gt)); frame.gt = gt;
    scan(g, dt);
    let need = FX.length > 0;
    const sea = (g.weather && g.weather.sea) || 0; if (sea >= 5 && g.boat.depth <= 22) need = true;
    try { const h = U.hullStatus && U.hullStatus(); if (h && (h.zone === 'CRUSH' || Math.abs(h.pitch || 0) > 1.5 || (h.faults && (h.faults.lights > 0 || (h.faults.battery && h.faults.battery.gas > 0.02))))) need = true;
 } catch (e) {}
    if (!need) { if (dirty) { cx.setTransform(1, 0, 0, 1, 0, 0); cx.clearRect(0, 0, cv.width, cv.height); dirty = false; } return; }
    dirty = true; draw(rdt, g);
  }
  function init() {
    cv = document.createElement('canvas'); cv.id = 'epSitFx';
    cv.style.cssText = 'position:fixed;inset:0;z-index:57;pointer-events:none;width:100%;height:100%;display:block;background:transparent';
    document.body.appendChild(cv); cx = cv.getContext('2d'); size(); addEventListener('resize', size);
    requestAnimationFrame(frame);
    window.EP_V691_SITFX = { version: '6.91.0', count: () => FX.length, pingFx: () => pingSt.fx || 0,
      test: { ping: (side, held) => add({ t: 'ping', side: side || 0, k: held ? 1 : 0.5, life: 1.25 }),
              fire: (n, aft) => { for (let i = 0; i < (n || 1); i++) add({ t: 'launch', aft: !!aft, life: 0.9, delay: i * 0.28, x: 0.5 + (i - ((n || 1) - 1) / 2) * 0.07 }); },
              fault: kind => { const g = U.state(); if (!g) return; const F = g.faults || (g.faults = {}); F.lastAt = -1e9; if (kind === 'planes') F.planes = { dir: 1, ang: 12, left: 90, total: 90, aft: true }; else if (kind === 'lights') F.lights = { left: 40 }; else if (kind === 'battery') { F.battery = { lost: 0.3, cut: 200, gas: 0 }; g.boat.flood = 0.3; } else if (kind === 'periscope') F.periscope = { fix: 0, said: -1e9 }; else if (kind === 'air') F.airLeak = { left: 90 }; else { F.floodEnd = 1; g.boat.flood = 0.35; } },
      boom: k => { add({ t: 'boom', k: k || 0.9, life: 1.6, sx: 0.3, sy: 0.4 }); if ((k || 0.9) > 0.55) add({ t: 'redlight', k: k || 0.9, life: 2.8 }); },
              spray: k => add({ t: 'spray', k: k || 1, life: 2.6, side: 1 }) } };
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init, { once: true }); else init();
})();
