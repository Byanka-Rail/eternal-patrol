# v6.87 — periscope lag when zooming on a sinking ship: smoke puffs scale with magnification (6× = 4× radius,
# 16× area) and hundreds overlap → fill-rate bound on phones. Cap puff radius and thin puffs to a fixed
# overdraw budget (alpha raised to keep the same density).
import sys
p=sys.argv[1]; h=open(p,encoding='utf-8').read()
def rep(a,b,cnt=1):
    global h
    assert h.count(a)==cnt,(a[:80],h.count(a)); h=h.replace(a,b)
old="""  function puffAt(c, x, y, r, rgb, a) { if (a <= 0.003 || r < 0.5) return; c.globalAlpha = Math.min(1, a);"""
assert h.count(old)==2
h=h.replace(old,"""  function puffAt(c, x, y, r, rgb, a) { if (a <= 0.003 || r < 0.5) return; r = Math.min(r, c.canvas.width * 0.22); c.globalAlpha = Math.min(1, a);""")
# seafx
rep("""    const list = parts.map(p => ({ p, q: proj(p.x, p.y, Math.max(0, p.z)) })).filter(o => o.q).sort((a, b) => b.q.r - a.q.r);
    for (const { p, q } of list) {
      const a = Math.min(1, p.age * 4) * (1 - p.age / p.life), sz = Math.max(0.7, p.s * q.k);""",
"""    const list = parts.map(p => ({ p, q: proj(p.x, p.y, Math.max(0, p.z)) })).filter(o => o.q).sort((a, b) => b.q.r - a.q.r);
    /* v6.87 — 덧칠 예산: 확대하면 연기 덩어리가 화면을 몇 겹으로 덮어 폰이 버벅였다 */
    let pTot = 0; const rCap = W * 0.22;
    for (const o of list) if (o.p.k === 'smoke' || o.p.k === 'steam' || o.p.k === 'fire') { const r = Math.min(rCap, Math.max(0.7, o.p.s * o.q.k) * 1.35); pTot += 4 * r * r; }
    const pKeep = Math.min(1, (W * H * 2.5) / Math.max(1, pTot));
    for (const { p, q } of list) {
      if (pKeep < 1 && (p.k === 'smoke' || p.k === 'steam' || p.k === 'fire') &&
          (p._kr != null ? p._kr : (p._kr = Math.random())) > pKeep) continue;
      const a = Math.min(1, p.age * 4) * (1 - p.age / p.life) * (pKeep < 1 ? Math.min(2.2, 1 / pKeep) : 1), sz = Math.max(0.7, p.s * q.k);""")
# fx v647
rep("""    const list = parts.map(p => ({ p, q: P(p.x, p.y, Math.max(0, p.z)) })).filter(o => o.q).sort((a, b) => b.q.r - a.q.r);
    for (const { p, q } of list) { const a = 1 - p.age / p.life;
      if (p.k === 'osm') { puffAt(c, q.x, q.y, Math.max(1, p.s * q.k) * 1.35, [22, 20, 20], 0.28 * Math.min(1, p.age * 2) * a); }""",
"""    const list = parts.map(p => ({ p, q: P(p.x, p.y, Math.max(0, p.z)) })).filter(o => o.q).sort((a, b) => b.q.r - a.q.r);
    let oTot = 0; for (const o of list) if (o.p.k === 'osm') { const r = Math.min(W * 0.22, Math.max(1, o.p.s * o.q.k) * 1.35); oTot += 4 * r * r; }
    const oKeep = Math.min(1, (W * H * 2) / Math.max(1, oTot));
    for (const { p, q } of list) { const a = 1 - p.age / p.life;
      if (p.k === 'osm') { if (oKeep < 1 && (p._kr != null ? p._kr : (p._kr = Math.random())) > oKeep) continue;
        puffAt(c, q.x, q.y, Math.max(1, p.s * q.k) * 1.35, [22, 20, 20], 0.28 * Math.min(1, p.age * 2) * a * Math.min(2.2, 1 / oKeep)); }""")
open(p,'w',encoding='utf-8').write(h); print('p11 ok')

h=open(p,encoding='utf-8').read()
a="""  function glow(c, x, y, rad, rgb, a) { if (a <= 0.002 || rad <= 1) return; const gr"""
assert h.count(a)==1
h=h.replace(a,"""  function glow(c, x, y, rad, rgb, a) { if (a <= 0.002 || rad <= 1) return; rad = Math.min(rad, c.canvas.width * 0.35); const gr""")
a="""    for (const o of oils) { const q = P(o.x, o.y, 0); if (!q) continue; const half = Math.max(4, o.r * q.k), fade = Math.min(1, (o.life - o.t) / 40);"""
assert h.count(a)==1
h=h.replace(a,"""    for (const o of oils) { const q = P(o.x, o.y, 0); if (!q) continue; const half = Math.min(W * 1.2, Math.max(4, o.r * q.k)), fade = Math.min(1, (o.life - o.t) / 40);""")
a="""      const hMax = Math.max(3, 14 * q.k * 3) * fade, n = 28, stepX = half * 2 / n;"""
assert h.count(a)==1
h=h.replace(a,"""      const hMax = Math.min(H * 0.3, Math.max(3, 14 * q.k * 3)) * fade, n = 28, stepX = half * 2 / n;""")
open(p,'w',encoding='utf-8').write(h); print('p11b ok')
