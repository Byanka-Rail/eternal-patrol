# v6.85 fix 4 (engine) — depth charges are dropped from the ship, not thrown 900 m.
# The escort AI issued the DC command the moment a ranged contact was inside 900 m, and the host placed the
# pattern on the aim point wherever the escort was. Measured: every pattern in the bench was dropped with the
# escort 440–900 m away, one pattern per 22 s, without ever running in. The game's own text says the opposite
# («폭뢰와 달리 머리 위로 갈 필요가 없다» for guns; «함저 음영 — 공격함이 바로 위로 들어와»).
# Now: inside 900 m the escort commits to an attack run; it drops when it is over the datum.
import sys
p=sys.argv[1]; h=open(p,encoding='utf-8').read()
def rep(a,b,cnt=1):
    global h
    assert h.count(a)==cnt,(a[:80],h.count(a)); h=h.replace(a,b)
rep("""      if (ranged && rng < 950 && esc.dcAmmo > 0 && time - esc.lastAttackAt > 22 &&
          c.confidence * memory >= doc.attackConf * 0.38) {""",
"""      /* v6.85 — 예상점 위에 올라와야 던진다(예전에는 950m 밖에서도 그 자리에 떨어졌다) */
      if (ranged && rng <= DC_DROP_R && esc.dcAmmo > 0 && time - esc.lastAttackAt > 22 &&
          c.confidence * memory >= doc.attackConf * 0.38) {""")
rep("""    if (ranged && score >= doc.attackConf && rng < 900 && esc.dcAmmo > 0 && time - esc.lastAttackAt > 22) {
      out.mode = 'ATTACK';
      out.desiredHeading = brg;
      out.desiredSpeed = doc.attackSpeed * KNOT;
      out.weaponCommand = { type: 'DC', contactId: c.id,
                            depthGuess: c.depthEstimate != null ? c.depthEstimate : null,
                            depthErr: c.depthError != null ? c.depthError : null,
                            aimX: dat.x, aimY: dat.y,
                            solutionMode: 'DIRECT', solutionAge: Math.max(0, time - c.lastUpdate) };
      out.note = 'attack';
      return out;
    }""",
"""    if (ranged && score >= doc.attackConf && rng < 900 && esc.dcAmmo > 0 && time - esc.lastAttackAt > 22) {
      /* v6.85 — **폭뢰는 배에서 굴려 떨어뜨린다.** 900m 안쪽이면 돌입을 시작하고, 표적 위에 올라섰을 때
         던진다. 예전에는 900m 안에 들기만 하면 그 자리에서 표적 좌표에 폭뢰가 떨어졌다 — 호위가 제자리에서
         22초마다 한 묶음씩 던질 수 있었고, 「머리 위로 들어온다 → 함저 음영 → 그 틈에 꺾는다」가 일어나지 않았다. */
      out.mode = 'ATTACK';
      out.desiredHeading = brg;
      out.desiredSpeed = doc.attackSpeed * KNOT;
      if (rng <= DC_DROP_R) {
        out.weaponCommand = { type: 'DC', contactId: c.id,
                              depthGuess: c.depthEstimate != null ? c.depthEstimate : null,
                              depthErr: c.depthError != null ? c.depthError : null,
                              aimX: dat.x, aimY: dat.y,
                              solutionMode: 'DIRECT', solutionAge: Math.max(0, time - c.lastUpdate) };
        out.note = 'attack';
      } else out.note = 'attack-run:' + Math.round(rng);
      return out;
    }""")
i=h.index("  function datumOf(esc, c, time) {")
h=h[:i]+"  /* v6.85 — 폭뢰 투하 거리: 함미 투하대와 K-포가 닿는 범위 */\n  const DC_DROP_R = 120;\n"+h[i:]
open(p,'w',encoding='utf-8').write(h); print('p4 ok')
