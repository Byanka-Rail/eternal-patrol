# v6.85.1 — wake sighting made physical + best torpedoes loaded first
#  engine: a steam-torpedo wake is seen at a range that depends on light, visibility and sea; the lookout's shout
#          and the helm take 8–18 s; the ship then swings at its real rate of turn (was: 1400 m day or night,
#          ~1 s, and a 55° instant jump)
#  engine: tubes are filled with the best type first (wakeless, reliable) — Gato starts with Mark 18 in the tubes
#  auto:   wake aim uses the same rule (sighting range comes from the host, delay and turn rate are averages)
import sys
p=sys.argv[1]; h=open(p,encoding='utf-8').read()
def rep(a,b,cnt=1):
    global h
    assert h.count(a)==cnt,(a[:80],h.count(a)); h=h.replace(a,b)

# ---- loading order ----
rep("""    const order = list.map(t => t.id);""",
"""    /* v6.85.1 — 발사관은 **좋은 어뢰부터** 채운다: 자국 없는 것, 덜 불발인 것, 정직하게 달리는 것, 빠른 것.
       유도어뢰는 귀한 물건이라 예비로 둔다. (예전에는 「주력」부터 채워 Gato 는 열 문이 전부 Mark 14 였다.) */
    const rankT = t => (t.homing ? 0 : 1000) + (t.wake ? 0 : 300) + (1 - (t.dudChance || 0)) * 200 -
                       (t.runsDeepBy || 0) * 15 + (t.speed || 0);
    const order = list.slice().sort((a, z) => rankT(z) - rankT(a)).map(t => t.id);""")

# ---- engine: sighting rule ----
rep("""  function torpTouchesHull(t, u, oldR) {""",
"""  /* ══════════ v6.85.1 — 흰 줄은 언제 보이는가 ══════════
     맑은 낮 2km. 시정이 나쁘면, 밤이면, 바다가 거칠면(흰 파도가 거품을 감춘다) 훨씬 가까워야 보인다.
     본 뒤에도 견시가 외치고 함교가 타를 꺾기까지 시간이 걸리고, 배는 제 선회율로 돈다. */
  const WAKE_SPOT_RATE = 0.35, WAKE_REACT_MIN = 5, WAKE_REACT_VAR = 7;
  function wakeSeeRange() {
    const vis = G.weather.vis != null ? G.weather.vis : 1, night = G.night || 0, sea = G.weather.sea || 1;
    return 2000 * (0.35 + 0.65 * vis) * (1 - 0.75 * night) * clamp(1.15 - 0.12 * sea, 0.55, 1);
  }
  function torpTouchesHull(t, u, oldR) {""")
rep("""        for (const m of G.convoy.ships) {
          if (!m.alive || m.sawWake) continue;
          if (dist(t.x, t.y, m.x, m.y) < 1400 && rnd() < dt * 0.9 * G.weather.vis) {
            m.sawWake = true;
            m.heading = norm360(m.heading + (rnd() < 0.5 ? -55 : 55));   /* 뱃머리를 돌린다 */
            m.speed = Math.min(m.speed * 1.25, 9 * KNOT);
            report('P1', 'weap', m.name + ' 이(가) 항적을 보고 침로를 틀었습니다.');
          }
        }""",
"""        const seeR = wakeSeeRange();
        for (const m of G.convoy.ships) {
          if (!m.alive || m.sawWake || m.wakeAlarm) continue;
          if (dist(t.x, t.y, m.x, m.y) < seeR && rnd() < dt * WAKE_SPOT_RATE) {
            /* 보았다 — 그러나 키를 꺾는 것은 조금 뒤다(실제 선회는 updateConvoy 가 한다) */
            /* 견시가 외치는 것은 「어뢰 항적, 좌현 몇 도」다. 함교는 **항적과 나란해지도록** 돈다(빗기기 —
               배의 폭만 내준다). 대개 덜 도는 쪽을 고르지만 늘 그렇지는 않다. */
            const h1 = t.heading, h2 = norm360(t.heading + 180);
            const near = Math.abs(angleDiff(m.heading, h1)) <= Math.abs(angleDiff(m.heading, h2)) ? h1 : h2;
            const far = near === h1 ? h2 : h1;
            m.wakeAlarm = { at: G.time + WAKE_REACT_MIN + rnd() * WAKE_REACT_VAR, to: rnd() < 0.75 ? near : far };
          }
        }""")
rep("""      m.x += Math.sin(d2r(m.heading)) * m.speed * dt;
      m.y += Math.cos(d2r(m.heading)) * m.speed * dt;
    }
    G.convoy.x += Math.sin(d2r(G.convoy.course)) * G.convoy.speed * dt;""",
"""      /* v6.85.1 — 항적을 본 배: 반응 시간이 지나면 뱃머리를 돌리기 **시작한다** */
      if (m.wakeAlarm && !m.sawWake && G.time >= m.wakeAlarm.at) {
        m.sawWake = true;
        m.wakeTurnTo = m.wakeAlarm.to;
        m.speed = Math.min(m.speed * 1.25, 9 * KNOT);
        report('P1', 'weap', m.name + ' 이(가) 항적을 보고 침로를 틀기 시작했습니다.');
      }
      if (m.wakeTurnTo != null) {
        const rate = clamp(2.0 - (m.tonnage || 5000) / 10000, 0.8, 1.8);   /* °/s — 작은 배가 빨리 돈다 */
        const dh = angleDiff(m.heading, m.wakeTurnTo);
        m.heading = norm360(m.heading + clamp(dh, -rate * dt, rate * dt));
        if (Math.abs(dh) < 0.5) m.wakeTurnTo = null;
      }
      m.x += Math.sin(d2r(m.heading)) * m.speed * dt;
      m.y += Math.cos(d2r(m.heading)) * m.speed * dt;
    }
    G.convoy.x += Math.sin(d2r(G.convoy.course)) * G.convoy.speed * dt;""")
_a="""      env: { vis: G.weather.vis, sea: G.weather.sea, night: G.night || 0,"""
_i=h.index(_a, h.index("const acts = window.AutoMission.decide({"))
h=h[:_i]+"""      env: { vis: G.weather.vis, sea: G.weather.sea, night: G.night || 0, wakeSeeM: wakeSeeRange(),"""+h[_i+len(_a):]

# ---- auto: same rule ----
a=h.index("  const WAKE_SEEN_M = 1400,"); b=h.index("  /* 두 갈래가 배 반 척 안쪽이면")
h=h[:a]+"""  /* v6.85.1 — 보이는 거리는 호스트가 준다(함장도 날씨·밤을 안다). 반응 시간과 선회율은 평균값이다 —
     표적의 실제 톤수는 모른다. 못 보는 거리·조건이면 null: 원래 조우점 그대로 쏜다. */
  const WAKE_RUSH = 1.25, WAKE_RUSH_CAP = 9 * KN,
        WAKE_SPOT_S = 1 / 0.35, WAKE_REACT_S = 8.5, WAKE_TURN_RATE = 1.3;
  function wakeAim(own, pos, c, sel, env) {
    if (!sel || !sel.wake || !pos || !c || c.courseEstimate == null || c.speedEstimate == null) return null;
    const seeM = env && typeof env === 'object' && env.wakeSeeM != null ? env.wakeSeeM : 2000;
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
                     own.y + dy * s * ts - (pos.y + uy * v * ts)) < seeM) break;
    }
    if (ts >= T) return null;                              /* 닿을 때까지 못 본다 */
    ts += WAKE_SPOT_S + WAKE_REACT_S;
    if (T - ts < 3) return null;                           /* 보더라도 꺾기 전에 닿는다 */
    const v2 = Math.min(v * WAKE_RUSH, WAKE_RUSH_CAP);
    const out = [];
    const torpH = Math.atan2(dx, dy);
    for (const hT of [torpH, torpH + Math.PI]) {
      /* 그 배가 항적과 나란해지도록(이쪽 또는 저쪽으로) 돌았다면 t초 뒤 어디 있는가 */
      let dd = hT - cr; while (dd > Math.PI) dd -= 2 * Math.PI; while (dd <= -Math.PI) dd += 2 * Math.PI;
      const sgn = dd < 0 ? -1 : 1, lim = Math.abs(dd) * 180 / Math.PI;
      const at = (t) => {
        if (t <= ts) return { x: pos.x + ux * v * t, y: pos.y + uy * v * t };
        let x = pos.x + ux * v * ts, y = pos.y + uy * v * ts, hd = 0;
        for (let k = ts; k < t; k += 1) {
          const st = Math.min(1, t - k);
          hd = Math.min(lim, hd + WAKE_TURN_RATE * st);
          const h = cr + sgn * d2r(hd);
          x += Math.sin(h) * v2 * st; y += Math.cos(h) * v2 * st;
        }
        return { x: x, y: y };
      };
      let t = T, P = at(T);
      for (let i = 0; i < 8; i++) { P = at(t); t = Math.hypot(P.x - own.x, P.y - own.y) / s; }
      const rx = P.x - own.x, ry = P.y - own.y, rl = Math.hypot(rx, ry) || 1;
      const den = rx * uy - ry * ux;
      if (Math.abs(den) < rl * 0.20) return null;         /* 항적과 거의 나란한 사격 — 벌려도 소용없다 */
      const wx = lx - own.x, wy = ly - own.y;
      out.push(clamp((wx * ry - wy * rx) / den, -450, 450));
    }
    return out;
  }
"""+h[b:]
n=h.count("inp.env && inp.env.vis), ")
assert n==3,n
h=h.replace("inp.env && inp.env.vis), ","inp.env), ")
# four-tube salvo only when the wake will actually be seen in time
rep("""        if (sel.wake && rangeEst > 700 && sel.pool > sel.tubes.length)""",
    """        if (sel.wake && rangeEst > 700 && sel.pool > sel.tubes.length &&
            wakeAim(inp.own, pos, target, sel, inp.env))""")
open(p,'w',encoding='utf-8').write(h); print('p5 ok')
