# v6.85 fix 2 — torpedo handling.
#  (a) engine: every torpedo is aimed with ITS OWN speed (was: boat's primary torpedo speed for all types)
#  (b) auto: choose tubes by torpedo type (wakeless & reliable first), keep bow/aft unmixed
#  (c) auto: running depth from target draft and the type's known deep-running (was: fixed 4 m)
#  (d) auto: steam torpedoes leave a wake -> target turns away; aim aft by the expected lag, add a tube
#  (e) auto: reload the better type first
import sys
p=sys.argv[1]; h=open(p,encoding='utf-8').read()
def rep(a,b,cnt=1):
    global h
    assert h.count(a)==cnt,(a[:80],h.count(a)); h=h.replace(a,b)

# ---------- (a) engine ----------
rep("  function solution(contactId) {\n    const b = G.boat;",
    "  function solution(contactId, torpSpd) {\n    const b = G.boat;\n    const tsp = torpSpd > 0 ? torpSpd : UB.torpedoSpeed;   /* v6.85 — 어뢰 종류마다 속력이 다르다 */")
rep("    let tof = dist(b.x, b.y, px, py) / UB.torpedoSpeed, lx = px, ly = py;","    let tof = dist(b.x, b.y, px, py) / tsp, lx = px, ly = py;")
rep("      tof = dist(b.x, b.y, lx, ly) / UB.torpedoSpeed;\n    }\n    const brg = bearing(b.x, b.y, lx, ly);","      tof = dist(b.x, b.y, lx, ly) / tsp;\n    }\n    const brg = bearing(b.x, b.y, lx, ly);")
rep("""      const off = offs[n] != null ? offs[n] : 0;
      const aimX = sol.leadX + ux * off, aimY = sol.leadY + uy * off;""",
"""      const off = offs[n] != null ? offs[n] : 0;
      const ty = torpType(b.torp.tubeType[t]);
      /* v6.85 — 조우점은 **그 어뢰의 속력**으로 잡는다. 예전에는 주력 어뢰 속력 하나로 전부 계산해서,
         느린 전기어뢰(Mk18·T92)나 빠른 증기어뢰(G7a)를 섞어 쏘면 그 발들은 처음부터 엇나갔다. */
      const solT = (ty.speed && Math.abs(ty.speed - UB.torpedoSpeed) > 0.3) ? (solution(contactId, ty.speed) || sol) : sol;
      const aimX = solT.leadX + ux * off, aimY = solT.leadY + uy * off;""")
rep("""      const spread = clamp(angleDiff(sol.bearingToLead, bearing(b.x, b.y, aimX, aimY)), -18, 18);
      const ty = torpType(b.torp.tubeType[t]);
      if (ty.wake) wakeShot = true;""",
"""      const spread = clamp(angleDiff(solT.bearingToLead, bearing(b.x, b.y, aimX, aimY)), -18, 18);
      if (ty.wake) wakeShot = true;""")
rep("      const finalHeading = norm360(sol.bearingToLead + spread + gauss(0.35));","      const finalHeading = norm360(solT.bearingToLead + spread + gauss(0.35));")

# ---------- host: tell the auto mission what is in the tubes ----------
rep("      loadedTubes: b.torp.bowLoaded.map((v, i) => (v ? i : -1)).filter(i => i >= 0),\n      escapeSeconds: G.escapeTimer,",
"""      loadedTubes: b.torp.bowLoaded.map((v, i) => (v ? i : -1)).filter(i => i >= 0),
      /* v6.85 — 발사관마다 무엇이 들었는가, 그리고 잠망경으로 본 표적의 흘수(함장 화면의 심도 조언과 같은 값) */
      torp: (function () {
        const tubes = {};
        b.torp.bowLoaded.forEach((v, i) => { if (!v) return; const ty = torpType(b.torp.tubeType[i]);
          tubes[i] = { id: ty.id, name: ty.name, speed: ty.speed, wake: !!ty.wake, deepBy: ty.runsDeepBy || 0,
                       dud: ty.dudChance || 0, homing: !!ty.homing }; });
        const draft = {};
        for (const c of G.contacts) { if (c.visualUpdatedAt == null || c.unitId == null) continue;
          const u = G.convoy.ships.find(z => z.id === c.unitId); if (u && u.draft) draft[c.id] = u.draft; }
        return { tubes: tubes, draft: draft, keelBreak: !!fuzeOf(b.torp.fuze).keelBreak };
      })(),
      escapeSeconds: G.escapeTimer,""")

# ---------- (b)(c)(d) auto helpers ----------
rep("  /* ══════════ 발사 가치 ══════════",
"""  /* ══════════ v6.85 — 어느 어뢰를, 얼마나 깊게, 어디를 겨눠 ══════════
     예전에는 「장전된 앞 번호 발사관부터, 주행심도 4m, 조우점 한가운데」였다. 실측(216판) —
     Mark 14 는 명중 2%·회피 94%였다. 자국을 본 표적이 뱃머리를 돌리는데 원래 자리를 겨눴고,
     설정보다 3m 깊게 달리는 어뢰를 4m 에 맞춰 작은 배 밑으로 보냈다. */
  function torpRank(k) {
    if (!k) return 0;
    return (k.homing ? 0 : 1000) + (k.wake ? 0 : 300) + (1 - (k.dud || 0)) * 200 -
           (k.deepBy || 0) * 15 + (k.speed || 0);
  }
  function tubeInfo(inp, t) { return (inp.torp && inp.torp.tubes && inp.torp.tubes[t]) || null; }
  /* 함수와 함미는 섞지 않는다(발사기가 거부한다). 좋은 어뢰부터 — 자국 없는 것, 덜 불발인 것, 빠른 것. */
  function pickTubes(inp, pool, n) {
    const bowN = inp.limits && inp.limits.bowTubes != null ? inp.limits.bowTubes : 99;
    let side = (pool || []).filter(t => t < bowN);
    if (!side.length) side = (pool || []).slice();
    const ranked = side.map((t, i) => ({ t: t, i: i, r: torpRank(tubeInfo(inp, t)) }))
      .sort((a, z) => (z.r - a.r) || (a.i - z.i)).map(z => z.t);
    return salvoInfo(inp, ranked.slice(0, Math.max(0, n)), side.length);
  }
  function salvoInfo(inp, tubes, poolN) {
    let speed = null, wakeSpeed = null, deepBy = 0;
    for (const t of tubes) {
      const k = tubeInfo(inp, t); if (!k) continue;
      if (speed == null || k.speed < speed) speed = k.speed;
      if (k.wake && (wakeSpeed == null || k.speed < wakeSpeed)) wakeSpeed = k.speed;
      deepBy = Math.max(deepBy, k.deepBy || 0);
    }
    return { tubes: tubes, pool: poolN == null ? tubes.length : poolN, speed: speed,
             wake: wakeSpeed != null, wakeSpeed: wakeSpeed, deepBy: deepBy };
  }
  /* 접촉신관은 흘수보다 얕게, 자기신관은 용골 아래로. 깊게 달리는 어뢰는 그만큼 얕게 맞춘다.
     흘수는 잠망경으로 본 표적만 안다 — 모르면 가장 얕은 상선도 맞는 2.5m. */
  function runDepthFor(inp, c, sel) {
    const draft = inp.torp && inp.torp.draft ? inp.torp.draft[c.id] : null;
    const deep = sel ? (sel.deepBy || 0) : 0;
    if (inp.torp && inp.torp.keelBreak)
      return +Math.max(1, (draft != null ? draft + 1.5 : 6) - deep).toFixed(1);
    /* 얕게 달린다고 손해 볼 것은 없다 — 주행 오차로 더 깊어져도 용골 위에 남도록 여유를 둔다 */
    const want = draft != null ? clamp(draft - 2, 1.5, 3) : 2.5;
    return +Math.max(0.5, want - deep).toFixed(1);
  }
  /* 증기어뢰의 흰 줄을 본 배는 뱃머리를 크게 돌리고 속력을 올린다 — 왼쪽일지 오른쪽일지는 모른다.
     그래서 **원래 조우점은 거의 빈 바다가 된다.** 두 갈래 각각에 대해 「그 배가 그렇게 돌았다면
     어뢰가 만나는 자리」를 풀어, 그 방향이 원래 항적과 만나는 점을 조준점으로 삼는다.
     가까우면 돌 틈이 없어 두 점이 원래 자리로 모인다. (아래 숫자는 상선 견시의 반응 규칙과 같은 값이다.) */
  const WAKE_SEEN_M = 1400, WAKE_TURN_DEG = 55, WAKE_RUSH = 1.25, WAKE_RUSH_CAP = 9 * KN;
  function wakeAim(own, pos, c, sel, vis) {
    if (!sel || !sel.wake || !pos || !c || c.courseEstimate == null || c.speedEstimate == null) return null;
    const s = Math.max(5, sel.wakeSpeed || 20), v = c.speedEstimate;
    const cr = d2r(c.courseEstimate), ux = Math.sin(cr), uy = Math.cos(cr);
    let T = Math.hypot(pos.x - own.x, pos.y - own.y) / s, lx = pos.x, ly = pos.y;
    for (let i = 0; i < 6; i++) {
      lx = pos.x + ux * v * T; ly = pos.y + uy * v * T;
      T = Math.hypot(lx - own.x, ly - own.y) / s;
    }
    const dl = Math.hypot(lx - own.x, ly - own.y) || 1, dx = (lx - own.x) / dl, dy = (ly - own.y) / dl;
    let ts = 0;
    for (; ts < T; ts += 0.5) {
      if (Math.hypot(own.x + dx * s * ts - (pos.x + ux * v * ts),
                     own.y + dy * s * ts - (pos.y + uy * v * ts)) < WAKE_SEEN_M) break;
    }
    ts = Math.min(T, ts + 1 / Math.max(0.2, 0.9 * (vis != null ? vis : 1)));
    if (T - ts < 2) return null;
    const psx = pos.x + ux * v * ts, psy = pos.y + uy * v * ts;
    const v2 = Math.min(v * WAKE_RUSH, WAKE_RUSH_CAP);
    const out = [];
    for (const sg of [-1, 1]) {
      const h = cr + sg * d2r(WAKE_TURN_DEG), hx = Math.sin(h), hy = Math.cos(h);
      let t = T, ix = lx, iy = ly;
      for (let i = 0; i < 8; i++) {
        ix = psx + hx * v2 * Math.max(0, t - ts); iy = psy + hy * v2 * Math.max(0, t - ts);
        t = Math.hypot(ix - own.x, iy - own.y) / s;
      }
      const rx = ix - own.x, ry = iy - own.y, rl = Math.hypot(rx, ry) || 1;
      const den = rx * uy - ry * ux;
      if (Math.abs(den) < rl * 0.20) return null;         /* 항적과 거의 나란한 사격 — 벌려도 소용없다 */
      const wx = lx - own.x, wy = ly - own.y;
      out.push(clamp((wx * ry - wy * rx) / den, -450, 450));
    }
    return out;
  }
  /* 두 갈래가 배 반 척 안쪽이면 한 부채를 그만큼 옮기고, 벌어지면 발을 나눠 양쪽에 건다. */
  function wakeFan(plan, aim, c, tof, time) {
    const base = plan && plan.offsets ? plan.offsets : [0];
    if (!aim) return base;
    const len = plan && plan.parts ? plan.parts.len : 95;
    const a = aim[0], b = aim[1], n = base.length;
    if (Math.abs(a - b) < len * 0.5 || n < 2) {
      const m = n < 2 ? a : (a + b) / 2;
      return base.map(o => o + m);
    }
    const nA = Math.ceil(n / 2), nB = n - nA;
    const pa = fanPlan(c, tof, time, nA), pb = fanPlan(c, tof, time, nB);
    const oa = pa && pa.offsets ? pa.offsets : [0], ob = pb && pb.offsets ? pb.offsets : [0];
    return oa.slice(0, nA).map(o => o + a).concat(ob.slice(0, nB).map(o => o + b));
  }

  /* ══════════ 발사 가치 ══════════""")
i=h.index("    decide: decide,", h.index("function fanPlan(c, tof, time, tubes)")); h=h[:i]+"    decide: decide, torpRank: torpRank, wakeAim: wakeAim, wakeFan: wakeFan,"+h[i+len("    decide: decide,"):]

# main attack site
rep("""        const nTube = Math.min((inp.loadedTubes || []).length,
                               inp.doctrine === 'AGGRESSIVE' ? 3 : 2);
        /* 어뢰 주행시간 — 산개 폭은 이 시간 동안 벌어지는 오차가 정한다 */
        const tSpeed = (inp.limits && inp.limits.torpedoSpeed) || 15.4;""",
"""        /* v6.85 — 발사관을 종류로 고른다. 자국이 남는 어뢰로 멀리서 쏠 때는 네 발 — 표적이 어느 쪽으로 돌든 두 발씩 걸린다. */
        const nWant = Math.min((inp.loadedTubes || []).length,
                               inp.doctrine === 'AGGRESSIVE' ? 3 : 2);
        let sel = pickTubes(inp, inp.loadedTubes, nWant);
        if (sel.wake && rangeEst > 700 && sel.pool > sel.tubes.length)
          sel = pickTubes(inp, inp.loadedTubes, 4);
        const nTube = sel.tubes.length;
        /* 어뢰 주행시간 — 산개 폭은 이 시간 동안 벌어지는 오차가 정한다 */
        const tSpeed = sel.speed || (inp.limits && inp.limits.torpedoSpeed) || 15.4;""")
rep("""              tubes: multiPlan ? multiPlan.salvos.reduce((a, z) => a.concat(z.tubes), [])
                               : inp.loadedTubes.slice(0, nTube),
              runDepth: 4,""",
"""              tubes: multiPlan ? multiPlan.salvos.reduce((a, z) => a.concat(z.tubes), [])
                               : sel.tubes,
              runDepth: runDepthFor(inp, target, sel),""")
rep("""              fan: { offsets: plan ? plan.offsets : [0],
                     width: plan ? Math.round(plan.width) : 0,
                     ok: plan ? plan.ok : true },""",
"""              fan: { offsets: wakeFan(plan, wakeAim(inp.own, pos, target, sel, inp.env && inp.env.vis), target, tof, inp.time),
                     width: plan ? Math.round(plan.width) : 0,
                     ok: plan ? plan.ok : true },""")

# multi-target salvo
rep("    const usable = bowLoaded.slice(0, lim0.tubes);\n    if (!usable.length) return null;",
    "    const usable = pickTubes(inp, bowLoaded, lim0.tubes).tubes;   /* v6.85 — 좋은 어뢰부터 */\n    if (!usable.length) return null;")
rep("""      const tSpeed = (inp.limits && inp.limits.torpedoSpeed) || 15.4;
      const tof = Math.max(10, range / tSpeed);
      const one = fanPlan(calc, tof, inp.time, 1);""",
"""      const tSpeed = salvoInfo(inp, usable).speed || (inp.limits && inp.limits.torpedoSpeed) || 15.4;
      const tof = Math.max(10, range / tSpeed);
      const one = fanPlan(calc, tof, inp.time, 1);""")
rep("""      salvos.push({ contactId: z.contact.id, tubes: tubes, runDepth: 4,""",
"""      const selZ = salvoInfo(inp, tubes);
      plan = Object.assign({}, plan, { offsets: wakeFan(plan, wakeAim(inp.own, z.pos, z.calc || z.contact, selZ, inp.env && inp.env.vis), z.calc || z.contact, z.tof, inp.time) });
      salvos.push({ contactId: z.contact.id, tubes: tubes, runDepth: runDepthFor(inp, z.contact, selZ),""")

rep("                        range: range, gyro: gyro, tof: tof,","                        range: range, gyro: gyro, tof: tof, pos: pos,")
# surface rush
rep("""          const nT = Math.min(pickT.length, 3);
          const tSpd = (inp.limits && inp.limits.torpedoSpeed) || 15.4;
          const plan = fanPlan(target, Math.max(10, rangeEst / tSpd), inp.time, nT);""",
"""          const nT = Math.min(pickT.length, 3);
          const selR = salvoInfo(inp, pickT.map((t, i) => ({ t: t, i: i, r: torpRank(tubeInfo(inp, t)) }))
            .sort((a, z) => (z.r - a.r) || (a.i - z.i)).map(z => z.t).slice(0, nT));
          const tSpd = selR.speed || (inp.limits && inp.limits.torpedoSpeed) || 15.4;
          const plan = fanPlan(target, Math.max(10, rangeEst / tSpd), inp.time, nT);""")
rep("""            tubes: pickT.slice(0, nT), runDepth: 4,""","""            tubes: selR.tubes, runDepth: runDepthFor(inp, target, selR),""")
rep("""            fan: { offsets: plan ? plan.offsets : [0],
                   width: plan ? Math.round(plan.width) : 0, ok: true },""",
"""            fan: { offsets: wakeFan(plan, wakeAim(inp.own, pos, target, selR, inp.env && inp.env.vis), target, Math.max(10, rangeEst / tSpd), inp.time),
                   width: plan ? Math.round(plan.width) : 0, ok: true },""")

# ---------- (e) reload the better type first ----------
rep("""          const p = m._approved;
          m._approved = null;
          if (!p) break;""",
"""          const p = m._approved;
          m._approved = null;
          if (!p) break;
          /* v6.85 — 다시 채울 어뢰도 고른다: 남은 것 가운데 자국 없고 믿을 만한 쪽부터 */
          { const st = G.boat.torp.stock || {}; let best = null, bs = -1;
            for (const ty of torpTypes()) { if (!(st[ty.id] > 0)) continue;
              const r = window.AutoMission.torpRank({ speed: ty.speed, wake: !!ty.wake, deepBy: ty.runsDeepBy || 0, dud: ty.dudChance || 0, homing: !!ty.homing });
              if (r > bs) { bs = r; best = ty.id; } }
            if (best && best !== G.boat.torp.pick) { G.boat.torp.pick = best;
              report('P2', 'weap', '재장전은 ' + torpType(best).name + ' 부터 — 남은 것 가운데 가장 믿을 만합니다.'); } }""")
open(p,'w',encoding='utf-8').write(h); print('p2 ok')
