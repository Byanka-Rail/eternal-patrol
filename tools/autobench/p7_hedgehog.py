# v6.85.3 — Hedgehog lands where the launcher throws it: a ~40 m circle about 230 m ahead of the escort's bow.
# Before: the pattern was centred on the escort's contact estimate wherever it was (150–460 m), i.e. the launcher
# aimed itself. The comment in the code already said «배 앞 약 230m 에 지름 60m 짜리 원»; the code did not.
# Now the escort must steer so the target is there when it fires — a moving, turning boat is harder to hit.
import sys
p=sys.argv[1]; h=open(p,encoding='utf-8').read()
def rep(a,b,cnt=1):
    global h
    assert h.count(a)==cnt,(a[:80],h.count(a)); h=h.replace(a,b)
rep("""    const aimOff = Math.abs(angleDiff(esc.heading, brg));
    const hhLeft = esc.hhAmmo != null ? esc.hhAmmo : 0;
    if (esc.hedgehog && hhLeft > 0 && ranged && c.rangeError <= 120 &&
        score >= doc.attackConf + 0.08 && rng > 150 && rng < 460 && aimOff < 12 &&
        time - esc.lastAttackAt > 18) {""",
"""    const aimOff = Math.abs(angleDiff(esc.heading, brg));
    const hhLeft = esc.hhAmmo != null ? esc.hhAmmo : 0;
    /* v6.85.3 — 발사대는 고정이다. 탄은 늘 뱃머리 앞 같은 거리에 떨어진다 —
       표적이 그 자리에 있을 때(거리 ±35m, 방위 ±5°) 쏜다. */
    if (esc.hedgehog && hhLeft > 0 && ranged && c.rangeError <= 120 &&
        score >= doc.attackConf + 0.08 && Math.abs(rng - HH_THROW) < 35 && aimOff < 5 &&
        time - esc.lastAttackAt > 18) {""")
rep("""    const br = c.bearing * Math.PI / 180;
    /* 배 앞 약 230m 에 지름 60m 짜리 원으로 떨어진다 */
    const px = e.x + Math.sin(br) * (c.rangeEstimate * 0.92 + 40);
    const py = e.y + Math.cos(br) * (c.rangeEstimate * 0.92 + 40);
    for (let i = 0; i < 24; i++) {
      const a = (i / 24) * Math.PI * 2, r = 26 + (i % 3) * 7;""",
"""    /* v6.85.3 — 뱃머리 앞 약 230m 에 지름 40m 남짓한 원으로 떨어진다. 겨누는 것은 배 전체다 —
       발사대는 접촉을 따라 돌지 않는다. */
    const br = e.heading * Math.PI / 180;
    const px = e.x + Math.sin(br) * HH_THROW + gauss(8);
    const py = e.y + Math.cos(br) * HH_THROW + gauss(8);
    for (let i = 0; i < 24; i++) {
      const a = (i / 24) * Math.PI * 2, r = 19 + (i % 3) * 3;""")
rep("""        x: px + Math.cos(a) * r + gauss(14), y: py + Math.sin(a) * r + gauss(14),
        z: 0, hedgehog: true, armDepth: 999, t0: G.time,""","""        x: px + Math.cos(a) * r + gauss(5), y: py + Math.sin(a) * r + gauss(5),
        z: 0, hedgehog: true, armDepth: 999, t0: G.time,""")
# constant in both scopes (escort AI module and engine)
i=h.index("  function datumOf(esc, c, time) {")
h=h[:i]+"  const HH_THROW = 230;                   /* v6.85.3 — 헤지호그가 떨어지는 거리(뱃머리 앞) */\n"+h[i:]
i=h.index("  function throwHedgehog(e, cmd) {")
h=h[:i]+"  const HH_THROW = 230;\n"+h[i:]
open(p,'w',encoding='utf-8').write(h); print('p7 ok')
