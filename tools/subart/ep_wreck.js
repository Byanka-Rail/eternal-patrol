/* v6.82 — 맞고도 떠 있는 배가 내려앉고 기운다. 침몰·연기·불은 v6.47 연출(EP_SEAFX)이 3D 그림으로 그린다.
   (아래 옛 설명은 참고용)
   피격과 침몰을 잠망경에 보인다. 3D 그림과 2D(저사양) 그림 모두 같은 연출을 쓴다.
   · 손상(떠 있음): 흘수가 내려앉고 기울며, 맞은 자리에서 연기(불이 났으면 불꽃)가 오른다.
   · 침몰: 선수나 선미부터 들어가며 반대쪽이 들린다. 용골하 폭발이면 가운데가 꺾여 두 동강으로 V자를 그리며 가라앉는다.
     유조선은 불기둥과 검은 연기, 바다 위 불이 남는다. 다 가라앉은 뒤 잠시 거품과 연기만 남는다.
   그림 자체는 건드리지 않는다 — 물선 위만 보이도록 잘라 내고, 돌리고, 내려 그린다. */
(function () {
  'use strict';
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const ease = t => t * t * (3 - 2 * t);
  function hash(s) { let h = 2166136261; s = String(s); for (let i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 16777619); } return h >>> 0; }
  function rng(seed) { let a = seed >>> 0 || 1; return () => { a = (a + 0x6D2B79F5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }

  /* 연기 — 덩어리 몇 개가 바람 방향으로 흘러가며 퍼진다. 밤엔 어둡고, 불이 있으면 아래가 붉다. */
  function smoke(c, x, y, scale, amt, t, P, seed, fire) {
    if (amt <= 0.02 || scale < 1.5) return;
    const R = rng(seed), night = clamp(+P.night || 0, 0, 1);
    const wind = (R() < 0.5 ? -1 : 1) * (0.6 + R() * 0.5);
    const base = night > 0.6 ? [20, 22, 24] : [52, 54, 56], N = 14;
    c.save();
    for (let i = 0; i < N; i++) {
      const life = ((t * 0.09 + i / N + R() * 0.02) % 1);
      const rise = life * scale * 3.4, drift = life * life * scale * 4.2 * wind;
      const r = scale * (0.35 + life * 1.5);
      const a = amt * (1 - life) * 0.42;
      const px = x + drift + Math.sin(t * 0.7 + i * 1.7) * scale * 0.12, py = y - rise;
      const g = c.createRadialGradient(px, py, 0, px, py, r);
      const col = 'rgba(' + base.join(',') + ',';
      g.addColorStop(0, col + a.toFixed(3) + ')'); g.addColorStop(1, col + '0)');
      c.fillStyle = g; c.beginPath(); c.arc(px, py, r, 0, Math.PI * 2); c.fill();
    }
    if (fire > 0.05) {
      const fl = 0.75 + 0.25 * Math.sin(t * 11 + seed) * Math.sin(t * 7.3);
      const fr = scale * (0.5 + fire * 0.9) * fl;
      const g = c.createRadialGradient(x, y, 0, x, y - fr * 0.3, fr);
      g.addColorStop(0, 'rgba(255,214,140,' + (0.85 * fire).toFixed(3) + ')');
      g.addColorStop(0.45, 'rgba(236,110,40,' + (0.55 * fire).toFixed(3) + ')');
      g.addColorStop(1, 'rgba(160,40,10,0)');
      c.globalCompositeOperation = 'lighter';
      c.fillStyle = g; c.beginPath(); c.ellipse(x, y - fr * 0.25, fr * 0.8, fr, 0, 0, Math.PI * 2); c.fill();
      c.globalCompositeOperation = 'source-over';
    }
    c.restore();
  }
  function waterGlow(c, x, y, w, fire, P) {
    const night = clamp(+P.night || 0, 0, 1); if (fire < 0.05 || night < 0.3) return;
    c.save(); c.globalCompositeOperation = 'lighter';
    const g = c.createRadialGradient(x, y + 2, 0, x, y + 2, w * 0.6);
    g.addColorStop(0, 'rgba(255,120,40,' + (0.35 * fire * night).toFixed(3) + ')'); g.addColorStop(1, 'rgba(255,120,40,0)');
    c.fillStyle = g; c.beginPath(); c.ellipse(x, y + 3, w * 0.6, Math.max(3, w * 0.05), 0, 0, Math.PI * 2); c.fill();
    c.restore();
  }
  function foam(c, x, y, w, a) {
    if (a <= 0.02) return;
    c.save(); c.globalAlpha = a; c.fillStyle = 'rgba(214,226,230,0.55)';
    c.beginPath(); c.ellipse(x, y + 1, w * 0.5, Math.max(1.5, w * 0.025), 0, 0, Math.PI * 2); c.fill(); c.restore();
  }

  /* v.sink = {p, age, keel, tanker, seed} · v.dmg = 0..1 손상 정도 · v.hitAge 맞은 뒤 시간(초)
     o = {x, waterline, w, h, hTrue, W, now, paint, draw} — draw()는 지금 자리에 배를 그린다. */
  function draw(c, v, o) {
    const P = o.paint || {}, seed = hash(v.unitId != null ? v.unitId : v.contactId || 'x');
    const R = rng(seed);
    const aob = (v.aob == null ? 90 : v.aob) * Math.PI / 180, sideF = Math.abs(Math.sin(aob)), endF = Math.abs(Math.cos(aob));
    const bowRight = !!v.mirror;
    const hp = Math.max(4, o.hTrue || o.h), wp = o.w, x = o.x, wl = o.waterline;
    const clipAbove = () => { c.beginPath(); c.rect(-1e4, -1e4, 2e4, wl + 0.5 + 1e4); c.clip(); };
    /* 떠 있는 손상함 — 흘수 침하와 경사(연기·불은 v6.47 연출이 맡는다). 침몰은 v6.47 잔해 연출이 그린다. */
    const d = clamp(v.dmg || 0, 0, 1);
    if (d <= 0) { o.draw(); return true; }
    const list = (R() < 0.5 ? -1 : 1) * d * 7, trim = (R() < 0.6 ? 1 : -1) * d * 3;
    const rot = (trim * sideF * (bowRight ? 1 : -1) + list * endF * 0.6) * Math.PI / 180;
    c.save(); clipAbove();
    c.translate(x, wl + d * hp * 0.16); c.rotate(rot); c.translate(-x, -wl);
    o.draw(); c.restore();
    return true;
  }
  window.EP_WRECK = { version: '6.82.0', draw };
})();
