import sys
p=sys.argv[1]; h=open(p,encoding='utf-8').read()
def rep(a,b,cnt=1):
    global h
    assert h.count(a)==cnt, (a[:60], h.count(a))
    h=h.replace(a,b)
# sink start times
rep("          m.alive = false;\n          G.stats.sunkTons += m.tonnage; G.stats.sunkCount++;",
    "          m.alive = false; m.sinkT = G.time; m.sinkKeel = !!keel;      /* v6.82 — 침몰 연출 시작 */\n          G.stats.sunkTons += m.tonnage; G.stats.sunkCount++;")
rep("          e.sunk = true; e.alive = false; e.speed = 0;","          e.sunk = true; e.alive = false; e.speed = 0; e.sinkT = G.time; e.sinkKeel = false;")
rep("        u.alive = false;\n","        u.alive = false; u.sinkT = G.time; u.sinkKeel = false;\n")
rep("            m.damaged = true;\n","            m.damaged = true; m.hitT = G.time;\n")
# visuals: sinking ships stay in view (render only) for the length of their sinking
rep("""      if (!u.alive) continue;
      const r = dist(b.x, b.y, u.x, u.y);
      if (r > visMax) continue;""","""      let sinkV682 = null;
      if (!u.alive) {
        /* v6.82 — 가라앉는 배는 그림에만 남는다(접촉·해법에는 안 쓴다) */
        if (!render || u.sinkT == null || u.submarineTarget) continue;
        const dur = sinkDurV682(u), age = G.time - u.sinkT;
        if (age > dur + 45) continue;
        sinkV682 = { p: Math.min(1, age / dur), age: age, dur: dur, keel: !!u.sinkKeel, tanker: !!u.tanker };
      }
      const r = dist(b.x, b.y, u.x, u.y);
      if (r > visMax) continue;""")
rep("""      let c = G.contacts.find(z => z.unitId === u.id);
      if (!c) { c = newContact(u.id, norm360(trueB + gauss(1)), 'visual'); }
      c.visual = true;
      const observed = c.visualUpdatedAt != null;""","""      let c = sinkV682 ? null : G.contacts.find(z => z.unitId === u.id);
      if (!sinkV682 && !c) { c = newContact(u.id, norm360(trueB + gauss(1)), 'visual'); }
      if (c) c.visual = true;
      const observed = !!c && c.visualUpdatedAt != null;""")
rep("      const id = c.ident || null;\n      const savedKo","      const id = (c && c.ident) || null;\n      const savedKo")
rep("        contactId: c.id,\n","        contactId: c ? c.id : null,\n")
rep("        v.unitId = u.id; v.speed = (u.speed || 0) / KNOT;\n","""        v.unitId = u.id; v.speed = (u.speed || 0) / KNOT;
        /* v6.82 — 손상·침몰 상태 */
        v.sink = sinkV682;
        if (!sinkV682 && (u.damaged || (u.damageState && u.damageState.impacts))) {
          const ds = u.damageState;
          v.dmg = ds ? Math.min(1, Math.max(ds.flooding || 0, (ds.structure || 0) * 0.8)) : Math.min(1, (u.hits || 1) / Math.max(1, u.hitsToSink || 2));
          v.fire = ds ? (ds.fire || 0) : 0;
          v.hitAge = u.hitT != null ? G.time - u.hitT : null;
        }
""")
rep("  function getPeriscopeVisuals(viewBearing, halfAngle, opts) {","""  /* v6.82 — 가라앉는 데 걸리는 시간(게임 초). 큰 배일수록 오래, 용골하 폭발이면 빨리. */
  function sinkDurV682(u) {
    const t = u.tonnage || (u.classRef && u.classRef.tons) || 3000;
    let d = Math.max(90, Math.min(900, 140 + t / 28));
    if (u.sinkKeel) d *= 0.6;
    if (u.tanker) d *= 1.25;
    return d;
  }
  function getPeriscopeVisuals(viewBearing, halfAngle, opts) {""")
# drawing: wrap ship draw so the wreck module can clip/rotate/lower it
a="      const drew3d = !!(window.EP_SHIP3D && window.EP_SHIP3D.draw(c, v, { x: x0, waterline: waterline, pxPerDeg: pxPerDeg,"
i=h.index(a); j=h.index("      c.restore();\n",i)
body=h[i:j]
inner=body.replace("      const drew3d =","        const drew3d =").replace("      if (!drew3d &&","        if (!drew3d &&").replace("        c.fillStyle = '#050809'; c.fillRect(x0 - w / 2, waterline - h, w, h);\n        c.fillRect(x0 - w * 0.08, waterline - h * 1.9, w * 0.16, h * 0.9);\n      }\n","          c.fillStyle = '#050809'; c.fillRect(x0 - w / 2, waterline - h, w, h);\n          c.fillRect(x0 - w * 0.08, waterline - h * 1.9, w * 0.16, h * 0.9);\n        }\n")
new=("      const drawShipV682 = () => {\n"+inner+"      };\n"
     "      /* v6.82 — 손상·침몰이면 연출 모듈이 물선 위만 잘라 기울이고 내려 그린다 */\n"
     "      if (window.EP_WRECK && (v.sink || v.dmg)) {\n"
     "        const use3d = !!(window.EP_SHIP3D && window.EP_SHIP3D.enabled && window.EP_SHIP3D.classes().indexOf(v.silClass) >= 0);\n"
     "        window.EP_WRECK.draw(c, v, { x: x0, waterline: waterline, w: use3d ? Math.max(8, v.apparentWidth * pxPerDeg) : w, h: h,\n"
     "          hTrue: use3d ? v.apparentHeight * pxPerDeg : h, now: now, draw: drawShipV682,\n"
     "          paint: { night: g.night || 0, wx: g.weather.id } });\n"
     "      } else drawShipV682();\n")
h=h[:i]+new+h[j:]
open(p,'w',encoding='utf-8').write(h); print('ok')
