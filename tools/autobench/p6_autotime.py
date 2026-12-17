# v6.85.2 — the auto mission also sets the time scale (함장이 배속을 누르면 그때부터 함장이 맡는다)
import sys
p=sys.argv[1]; h=open(p,encoding='utf-8').read()
def rep(a,b,cnt=1):
    global h
    assert h.count(a)==cnt,(a[:80],h.count(a)); h=h.replace(a,b)

rep("""        teacher: null, teacherAt: -999,
        _mem: {},
      },""","""        teacher: null, teacherAt: -999,
        _mem: {},
        autoTime: false,          /* v6.85.2 — 자동임무가 배속까지 정하는가 */
      },""")
rep("""  function requestTimeScale(scale) {
    if (!G) return;
    const tc = G.timeControl;""","""  function requestTimeScale(scale) {
    if (!G) return;
    const tc = G.timeControl;
    /* v6.85.2 — 함장이 배속을 직접 누르면 그때부터 배속은 함장의 것이다 */
    if (G.autoMission && G.autoMission.enabled && G.autoMission.autoTime) {
      G.autoMission.autoTime = false;
      report('P2', 'exec', '배속은 함장이 직접 맡습니다 — 「자동 배속」을 누르면 부장이 다시 맡습니다.');
    }""")
# helper
rep("""  function setTimeControlMode(id) {""","""  /* ══════════ v6.85.2 — 자동 배속 ══════════
     자동임무가 돌고 있으면 **볼 것이 있는 순간만 느리게** 간다. 오래 기다리는 접근·이탈은 빠르게,
     잠망경 관측·발사·명중·폭뢰는 천천히. 사건 브레이크와 위험 상한은 그대로 위에서 누른다 —
     이 함수는 「요청 배율」만 바꾼다. 확인을 기다리는 사건 정지는 몇 초 보여 준 뒤 스스로 넘긴다. */
  function autoTimeTarget() {
    const m = G.autoMission, b = G.boat, st = m.state;
    if (G.pendingApproval || G.pendingDecision) return 1;
    /* 어뢰가 닿기 직전 — 명중을 본다 */
    const own = G.torpedoes.filter(t => !t.dead && t.targetUnitId);
    if (own.length) {
      let soon = 1e9;
      for (const t of own) {
        const u = units().find(z => z.id === t.targetUnitId);
        if (u) soon = Math.min(soon, dist(t.x, t.y, u.x, u.y) / Math.max(1, t.speed));
      }
      return soon < 25 ? 1 : 4;
    }
    /* 폭뢰·헤지호그가 물속에 있다 */
    if (G.charges.length) return 2;
    const tgt = m.targetContactId ? G.contacts.find(c => c.id === m.targetContactId) : null;
    const r = tgt && tgt.rangeEstimate != null ? tgt.rangeEstimate : null;
    const held = G.escorts.some(e => !e.sunk && e.alertState === 'CONTACT');
    switch (st) {
      case 'ATTACK_READY': case 'FIRE_DECISION': case 'ATTACK': return 2;
      case 'SURFACE_RUSH': return 2;
      case 'ATTACK_SETUP': case 'REPOSITION':
        return b.periscope ? 2 : (r != null && r < 3000) ? 4 : (r != null && r < 6000) ? 8 : 16;
      case 'POST_ATTACK': return 4;
      case 'EVADE': return held ? 4 : 8;
      case 'LONG_HUNT_RESOLUTION': return 8;
      case 'ESCAPE': return 16;
      case 'DIVE_POINT': case 'SUBMERGED_AMBUSH': return (r != null && r < 4000) ? 4 : 16;
      case 'COMPLETE': case 'ABORT': return 16;
      default:    /* IDLE · OPEN_DISTANCE · SURFACE_RUN · INTERCEPT · CONTACT_LOST */
        return (r != null && r < 5000) || held ? 8 : 32;
    }
  }
  function autoTimeStep() {
    const m = G.autoMission;
    if (!m || !m.enabled || !m.autoTime || G.outcome) return;
    const tc = G.timeControl;
    /* 사건 정지는 6초 보여 주고 넘긴다 — 지켜보는 사람이 읽을 시간 */
    if (tc.brakeUntilAck && G.time - tc.brakeAt > 6) acknowledgeBrake();
    const want = autoTimeTarget();
    if (want === tc.requested) { m._atWant = null; return; }
    /* 느리게는 곧바로, 빠르게는 같은 답이 몇 초 이어질 때만 — 배속이 깜빡이지 않게 */
    if (want > tc.requested) {
      if (m._atWant !== want) { m._atWant = want; m._atSince = G.time; return; }
      if (G.time - m._atSince < 4) return;
    }
    m._atWant = null;
    tc.requested = want; tc.locked = false; tc.dropReason = null;
    tc.stats.systemChanges++;
    applyEffectiveTimeScale();
  }
  function setAutoTime(on) {
    if (!G) return false;
    G.autoMission.autoTime = !!on;
    if (on) autoTimeStep();
    return true;
  }

  function setTimeControlMode(id) {""")
rep("""    m.enabled = true;
    /* 사전 교전 판정이 정한 자리에서 연다""","""    m.enabled = true;
    m.autoTime = opts.autoTime !== false;      /* v6.85.2 — 기본은 부장이 배속까지 */
    /* 사전 교전 판정이 정한 자리에서 연다""")
# call each auto-mission tick
rep("""  function updateAutoMission(dt) {
    const m = G.autoMission;
    if (!m.enabled) return;""","""  function updateAutoMission(dt) {
    const m = G.autoMission;
    if (!m.enabled) return;
    autoTimeStep();""")
# export
rep("""    acknowledgeBrake: acknowledgeBrake,""","""    acknowledgeBrake: acknowledgeBrake,
    setAutoTime: setAutoTime,""")
# UI: button + note
rep("""<button class="mini" data-ts="64">×64</button>
</div>
<div class="cp-note" id="cpTsNote">""","""<button class="mini" data-ts="64">×64</button>
<button class="mini" id="cpAutoTs" style="display:none">자동 배속</button>
</div>
<div class="cp-note" id="cpTsNote">""")
rep("""    const note = $('cpTsNote');
    if (note) note.textContent = msg ||""","""    /* v6.85.2 — 자동임무가 배속을 쥐고 있는가 */
    const gsA = U.state(), amA = gsA && gsA.autoMission;
    const atBtn = $('cpAutoTs');
    if (atBtn) {
      atBtn.style.display = amA && amA.enabled ? '' : 'none';
      atBtn.classList.toggle('on', !!(amA && amA.enabled && amA.autoTime));
    }
    const note = $('cpTsNote');
    if (note && amA && amA.enabled && amA.autoTime && !msg)
      note.textContent = '자동 배속 — 부장이 상황에 맞춰 정합니다. 배속을 누르면 함장이 맡습니다.';
    else if (note) note.textContent = msg ||""")
rep("""  document.querySelectorAll('#tsRow button, #cpTsRow button').forEach(
    b => b.addEventListener('click', () => setTs(+b.dataset.ts)));""","""  document.querySelectorAll('#tsRow button, #cpTsRow button').forEach(b => {
    if (b.id === 'cpAutoTs') b.addEventListener('click', () => { U.setAutoTime(true); syncTs(); });
    else b.addEventListener('click', () => setTs(+b.dataset.ts));
  });""")
open(p,'w',encoding='utf-8').write(h); print('p6 ok')
