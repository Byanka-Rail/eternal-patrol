# v6.85 fix 3 — evasion while an escort actually holds us.
# Measured: after firing in a convoy the boat crept away at 3.5–5 kn in a straight line while an escort with a firm
# ASDIC contact dropped a pattern every ~22 s on the last fix; two or three patterns and the boat was gone.
# A charge needs depth/3 seconds to sink — what saves the boat is how far it has moved from the last fix by then.
import sys
p=sys.argv[1]; h=open(p,encoding='utf-8').read()
def rep(a,b,cnt=1):
    global h
    assert h.count(a)==cnt,(a[:80],h.count(a)); h=h.replace(a,b)

# host: the crew's «함저 음영» call is something the captain hears too
a="""                spotted: G.reports.some(r => r.priority === 'P0' && G.time - r.t < 45 &&
                                             /보았|레이더|잠망경을 본/.test(r.text)) },"""
b="""                spotted: G.reports.some(r => r.priority === 'P0' && G.time - r.t < 45 &&
                                             /보았|레이더|잠망경을 본/.test(r.text)),
                /* v6.85 — 「함저 음영」 보고: 공격함이 머리 위로 들어와 마지막 해법으로 던지려 한다 */
                blind: G.reports.some(r => r.priority === 'P0' && G.time - r.t < 40 && /함저 음영/.test(r.text)) },"""
i=h.index(a, h.index("const acts = window.AutoMission.decide({")); h=h[:i]+b+h[i+len(a):]

rep("""        if (ph === 'BREAK') {
          /* 초기 변침 — 폭뢰가 떨어지는 중이면 최대한 내려간다 */""",
"""        /* ══════════ v6.85 — 물렸을 때 ══════════
           호위가 능동 음탐으로 우리를 쥐고 있으면 약 22초마다 한 묶음씩 **마지막으로 잡힌 자리**에
           떨어진다. 폭뢰가 가라앉는 데는 심도÷3초가 걸린다 — 그 사이 그 자리에서 얼마나 벗어났는가가
           전부다. 그래서 물린 동안에는 조용히 기는 것이 아니라 **깊이, 전속으로** 달린다. 호위의 폭뢰는
           유한하다(예닐곱 묶음). 「함저 음영」 보고가 오면 적은 우리가 가던 방향 앞쪽에 던진다 —
           그때 크게 꺾는다. */
        if (d.depthCharging && (mem.lastDcAt == null || inp.time - mem.lastDcAt > 4))
          out.push({ type: 'memo', key: 'lastDcAt', value: inp.time });
        const dcRecent = d.depthCharging || (mem.lastDcAt != null && inp.time - mem.lastDcAt < 40);
        /* 가까운 탐신음(1.2km 안쪽)은 청음 거리 추정이 없어도 「붙었다」는 뜻이다 */
        const gripped = (d.activeContact || d.detected) && (nearestEscort(inp) < 1200 || !!d.pingedClose);
        const pressed = dcRecent || gripped || !!d.blind;
        if (pressed) {
          if (ph !== 'BREAK') setPh('BREAK');
          const batt = inp.own.battery != null ? inp.own.battery : 1;
          const flank = inp.limits && inp.limits.submergedKn ? inp.limits.submergedKn : doc.evadeKn;
          /* 전지가 3분의 1 아래면 전속은 접는다 — 전지가 바닥나 떠오르는 것이 폭뢰보다 확실한 끝이다 */
          const kn = batt < 0.35 ? doc.evadeKn
                   : (dcRecent || d.blind) ? Math.max(doc.evadeKn, flank)
                   : Math.max(doc.evadeKn, flank * 0.65);
          let side = mem.evSide;
          if (side == null) {
            side = (th.bearing != null && angleDiff(th.bearing, inp.own.heading) < 0) ? -1 : 1;
            out.push({ type: 'memo', key: 'evSide', value: side });
          }
          let crs = mem.evCrs;
          if (d.blind) {
            /* 음영 한 번에 한 번만 꺾는다 */
            if (mem.evBlindAt == null || inp.time - mem.evBlindAt > 55) {
              crs = Math.round(norm360(inp.own.heading + side * 80));
              out.push({ type: 'memo', key: 'evBlindAt', value: inp.time });
              out.push({ type: 'memo', key: 'evCrs', value: crs });
              out.push({ type: 'memo', key: 'evCrsAt', value: inp.time });
            }
          } else if ((mem.evBlindAt == null || inp.time - mem.evBlindAt > 45) &&
                     (crs == null || mem.evCrsAt == null || inp.time - mem.evCrsAt > 12)) {
            /* **달려드는 배에게는 뱃머리를 준다.** 꼬리를 보이며 달아나면 반향이 가장 크고, 헤지호그가
               닿는 거리(150~460m)에 세 배 오래 머문다. 마주 보고 밑으로 지나가면 그 구간이 짧고,
               지나친 배는 크게 돌아와야 한다. */
            crs = Math.round(th.bearing != null ? norm360(th.bearing) : away);
            out.push({ type: 'memo', key: 'evCrs', value: crs });
            out.push({ type: 'memo', key: 'evCrsAt', value: inp.time });
          }
          order('depth', deepMax);
          order('course', crs != null ? crs : Math.round(away));
          order('speed', kn);
          out.push({ type: 'silent', value: false });
        } else if (ph === 'BREAK') {
          if (mem.evSide != null) out.push({ type: 'memo', key: 'evSide', value: null });
          if (mem.evCrs != null) out.push({ type: 'memo', key: 'evCrs', value: null });
          /* 초기 변침 — 폭뢰가 떨어지는 중이면 최대한 내려간다 */""")

rep("""        const PH_KO = { BREAK: '단서 방향에서 벗어나는 중입니다',""",
"""        const PH_KO = { BREAK: pressed ? (d.blind ? '머리 위로 들어옵니다 — 크게 꺾습니다'
                                                   : '물렸습니다 — 깊이, 전속으로 그 자리를 벗어납니다')
                                       : '단서 방향에서 벗어나는 중입니다',""")
rep("""              : '폭뢰가 멎으면 거리를 벌기 시작합니다',""",
    """              : pressed ? '폭뢰는 마지막으로 잡힌 자리에 떨어집니다 — 떨어질 때 거기 없으면 됩니다'
              : '폭뢰가 멎으면 거리를 벌기 시작합니다',""")

a="""        const deepMax = inp.limits && inp.limits.safeDepth
          ? Math.max(hideDepth, inp.limits.safeDepth - 15) : hideDepth;
        const belowLayer = !!inp.own.belowThermo;"""
b="""        const deepMax0 = inp.limits && inp.limits.safeDepth
          ? Math.max(hideDepth, inp.limits.safeDepth - 15) : hideDepth;
        /* v6.85 — 바다가 그만큼 깊지 않으면 바닥 위까지만 */
        const deepMax = (inp.env && inp.env.seabed) ? Math.min(deepMax0, Math.max((pr.PERISCOPE || 14) + 2, inp.env.seabed - 12)) : deepMax0;
        const belowLayer = !!inp.own.belowThermo;"""
rep(a,b)

# after firing: leave the firing point, quietly but not at a crawl
rep("""        order('depth', hideDepth);
        order('speed', 2.2);
        out.push({ type: 'silent', value: true });
        if (target) order('course', Math.round(norm360(target.bearing + 180)));""",
"""        order('depth', hideDepth);
        /* v6.85 — 어뢰가 닿는 순간 호위는 **쏜 자리**를 안다(항적·폭발음을 거꾸로 짚는다). 그들이 오기 전
           몇 분 동안 그 자리에서 얼마나 벗어났는가가 그 뒤를 정한다. 정숙은 지키되 기어가지는 않는다. */
        order('speed', Math.min(4.5, Math.max(2.2, doc.evadeKn)));
        out.push({ type: 'silent', value: true });
        if (target) order('course', Math.round(norm360(target.bearing + 180)));""")
open(p,'w',encoding='utf-8').write(h); print('p3 ok')
