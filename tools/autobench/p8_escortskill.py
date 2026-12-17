# v6.86.0 — smarter escorts
#  (1) lead: veteran/hound escorts aim where the boat will be when the charges/hedgehog reach it (rookie: none)
#  (2) creeping attack (hound, or veteran in the late war): one escort holds the boat on ASDIC from ~1.2 km and
#      talks a second escort, running at 5 kn without pinging, over the top; it lays a 12-charge pattern.
#      No «함저 음영» warning — the crew only hears a slow screw closing while the pinging stays far away.
import sys
p=sys.argv[1]; h=open(p,encoding='utf-8').read()
def rep(a,b,cnt=1):
    global h
    assert h.count(a)==cnt,(a[:80],h.count(a)); h=h.replace(a,b)

rep("""    /* 「경계로 돌아가라」 — 호위대장이 무전으로 내리는 명령. 접촉과 무관하다. */
    'recall',
  ];""","""    /* 「경계로 돌아가라」 — 호위대장이 무전으로 내리는 명령. 접촉과 무관하다. */
    'recall',
    /* v6.86 — 기어가기 공격의 역할과 지시 받은 표적점(지시함이 무전으로 불러 준 값) */
    'creep',
  ];
  /* v6.86 — 얼마나 앞을 보고 겨누는가. 신참은 지금 자리, 노련한 배는 갈 자리를 본다. */
  const LEAD = { rookie: 0, veteran: 0.4, hound: 0.7 };
  function ledPoint(esc, c, dat, sinkT, doc) {
    const k = LEAD[esc.doctrine] != null ? LEAD[esc.doctrine] : 0.6;
    if (!k || c.motionCourse == null || !(c.motionSpeed > 0.3)) return dat;
    const run = Math.hypot(dat.x - esc.x, dat.y - esc.y) / Math.max(4, doc.attackSpeed * KNOT);
    const T = Math.min(120, sinkT + run * 0.5);
    const d = Math.min(400, c.motionSpeed * T * k);
    const x = dat.x + Math.sin(c.motionCourse * Math.PI / 180) * d;
    const y = dat.y + Math.cos(c.motionCourse * Math.PI / 180) * d;
    return { x: x, y: y, r: Math.hypot(x - esc.x, y - esc.y) };
  }""")

# creeping roles — right after the ping decision
rep("""    if (wantPing && time - esc.lastPingAt >= doc.pingPeriod) out.sonarCommand = 'PING';
""","""    if (wantPing && time - esc.lastPingAt >= doc.pingPeriod) out.sonarCommand = 'PING';

    /* ══════════ v6.86 — 기어가기 공격 ══════════
       공격함: 핑을 끄고 5노트로 지시함이 불러 주는 점 위로 간다. 점 위에서 12발을 깐다.
       지시함: 900m 밖에서 탐신을 계속하며 위치를 불러 준다 — 돌입하지 않는다(그래서 함저 음영이 없다). */
    if (esc.creep && esc.creep.role === 'ATTACK') {
      const cr = esc.creep;
      setState('CONTACT');
      out.mode = 'ATTACK'; out.sonarCommand = null;
      const sinkT = (cr.depth || 60) / 3.0;
      let tx = cr.x, ty = cr.y;
      if (cr.course != null && cr.speed > 0.3) {
        tx += Math.sin(cr.course * Math.PI / 180) * cr.speed * sinkT;
        ty += Math.cos(cr.course * Math.PI / 180) * cr.speed * sinkT;
      }
      out.desiredHeading = headTo(esc, { x: tx, y: ty });
      /* 조용히 — 그러나 잠수함보다는 빨라야 따라잡는다 */
      const far = Math.hypot(tx - esc.x, ty - esc.y);
      out.desiredSpeed = (far > 1100 ? 12 : Math.min(8, Math.max(5, (cr.speed || 0) / KNOT + 2.5))) * KNOT;
      out.note = 'creep-attack:' + Math.round(Math.hypot(tx - esc.x, ty - esc.y));
      if (Math.hypot(tx - esc.x, ty - esc.y) < 70 && esc.dcAmmo > 0)
        out.weaponCommand = { type: 'DC', contactId: '__creep', creep: true, depthGuess: cr.depth,
                              depthErr: null, aimX: tx, aimY: ty, solutionMode: 'CREEP', solutionAge: 0 };
      return out;
    }
    if (esc.creep && esc.creep.role === 'DIRECT') {
      const cr = esc.creep;
      setState('CONTACT');
      out.mode = 'TRACK';
      if (time - esc.lastPingAt >= doc.pingPeriod) out.sonarCommand = 'PING';
      const dx = esc.x - cr.x, dy = esc.y - cr.y, dl = Math.hypot(dx, dy) || 1;
      const st = { x: cr.x + dx / dl * 900, y: cr.y + dy / dl * 900 };
      const off = Math.hypot(st.x - esc.x, st.y - esc.y);
      out.desiredHeading = off > 80 ? headTo(esc, st) : headTo(esc, { x: cr.x, y: cr.y });
      out.desiredSpeed = (off > 300 ? 10 : 6) * KNOT;
      out.note = 'creep-direct';
      return out;
    }
""")

# lead for hedgehog gate
rep("""    const aimOff = Math.abs(angleDiff(esc.heading, brg));
    const hhLeft = esc.hhAmmo != null ? esc.hhAmmo : 0;""","""    /* v6.86 — 노련한 배는 탄이 가라앉는 동안 잠수함이 갈 자리를 겨눈다 */
    const hhP = ledPoint(esc, c, dat, (c.depthEstimate != null ? c.depthEstimate : 60) / 4.8, doc);
    const hhBrg = norm360(Math.atan2(hhP.x - esc.x, hhP.y - esc.y) * 180 / Math.PI);
    const aimOff = Math.abs(angleDiff(esc.heading, hhBrg));
    const hhLeft = esc.hhAmmo != null ? esc.hhAmmo : 0;""")
rep("""        score >= doc.attackConf + 0.08 && Math.abs(rng - HH_THROW) < 35 && aimOff < 5 &&
        time - esc.lastAttackAt > 18) {
      out.mode = 'ATTACK';
      out.desiredHeading = brg;""","""        score >= doc.attackConf + 0.08 && Math.abs(hhP.r - HH_THROW) < 35 && aimOff < 5 &&
        time - esc.lastAttackAt > 18) {
      out.mode = 'ATTACK';
      out.desiredHeading = hhBrg;""")
# lead for DC run
rep("""      out.mode = 'ATTACK';
      out.desiredHeading = brg;
      out.desiredSpeed = doc.attackSpeed * KNOT;
      if (rng <= DC_DROP_R) {
        out.weaponCommand = { type: 'DC', contactId: c.id,
                              depthGuess: c.depthEstimate != null ? c.depthEstimate : null,
                              depthErr: c.depthError != null ? c.depthError : null,
                              aimX: dat.x, aimY: dat.y,""","""      out.mode = 'ATTACK';
      /* v6.86 — 폭뢰가 그 깊이까지 가라앉는 동안 잠수함이 갈 자리로 돈다 */
      const dcP = ledPoint(esc, c, dat, (c.depthEstimate != null ? c.depthEstimate : 60) / 3.0, doc);
      out.desiredHeading = norm360(Math.atan2(dcP.x - esc.x, dcP.y - esc.y) * 180 / Math.PI);
      out.desiredSpeed = doc.attackSpeed * KNOT;
      if (dcP.r <= DC_DROP_R) {
        out.weaponCommand = { type: 'DC', contactId: c.id,
                              depthGuess: c.depthEstimate != null ? c.depthEstimate : null,
                              depthErr: c.depthError != null ? c.depthError : null,
                              aimX: dcP.x, aimY: dcP.y,""")

# host: dropPattern for creeping
rep("""  function dropPattern(e, cmd) {
    const c = e.sensorContacts.find(z => z.id === cmd.contactId) ||
              e.sharedContacts.find(z => z.id === cmd.contactId);
    if (!c) return;""","""  function dropPattern(e, cmd) {
    const c = cmd.creep ? { lastUpdate: G.time } :
              (e.sensorContacts.find(z => z.id === cmd.contactId) ||
               e.sharedContacts.find(z => z.id === cmd.contactId));
    if (!c) return;
    if (cmd.creep) e._creepDropped = true;""")
rep("""      for (const lat of [-35, 35]) {""","""      for (const lat of (cmd.creep ? [-50, -17, 17, 50] : [-35, 35])) {""")

# host: coordinator
rep("""  function updateEscorts(dt) {
    assignHolder();""","""  /* ══════════ v6.86 — 기어가기 공격 지휘 ══════════
     1944년 워커 대령의 지원전대가 쓴 방법. 접촉을 쥔 배(사냥개, 또는 후반의 노련한 배)가
     깊이 숨은 잠수함을 확실히 잡고 있으면, 다른 한 척을 조용히 머리 위로 몰아넣는다.
     지시함이 부르는 좌표는 **자기 음탐 접촉값**이다 — 실제 자함 좌표를 쓰지 않는다. */
  function creepCoordinator() {
    const net = G.escortNet;
    const alive = G.escorts.filter(e => !e.sunk);
    const end = () => {
      for (const e of alive) { e.creep = null; e._creepDropped = false; }
      net.creep = null; net.creepCool = G.time + 150;
    };
    if (net.creep) {
      const cr = net.creep;
      const D = alive.find(e => e.id === cr.director), A = alive.find(e => e.id === cr.attacker);
      const c = D && D.sensorContacts[0];
      /* 반향이 몇 번 비어도 지시함은 작도판 위에서 위치를 밀어 가며 계속 불러 준다(45초까지) */
      if (!D || !A || A.dcAmmo <= 0 || !c || c.lastUpdate == null || G.time - c.lastUpdate > 45 ||
          G.time - cr.since > 300 || A._creepDropped) { end(); return; }
      const ageC = G.time - c.lastUpdate, mv = c.motionCourse != null && c.motionSpeed > 0.3;
      const px = c.x + (mv ? Math.sin(d2r(c.motionCourse)) * c.motionSpeed * ageC : 0);
      const py = c.y + (mv ? Math.cos(d2r(c.motionCourse)) * c.motionSpeed * ageC : 0);
      D.creep = { role: 'DIRECT', x: px, y: py };
      A.creep = { role: 'ATTACK', x: px, y: py, course: c.motionCourse, speed: c.motionSpeed || 0,
                  depth: c.depthEstimate != null ? c.depthEstimate : 60 };
      if (!cr.noticed && dist(A.x, A.y, G.boat.x, G.boat.y) < 700) {
        cr.noticed = true;
        report('P0', 'hydro', '탐신음은 멀리서 계속되는데 — 느린 스크류 하나가 머리 위로 다가옵니다.');
      }
      return;
    }
    if (G.time < (net.creepCool || 0) || alive.length < 2) return;
    const D = alive.find(e => e.id === net.holder);
    if (!D) return;
    if (!(D.doctrine === 'hound' || (D.dcDepthEra === 'LATE' && D.doctrine === 'veteran'))) return;
    const c = D.sensorContacts[0];
    if (!c || c.source !== 'active' || c.rangeError == null || c.rangeError > 200 ||
        G.time - c.lastUpdate > 10 || c.confidence < 0.6 || c.x == null) return;
    if (c.depthEstimate != null && c.depthEstimate < 45) return;   /* 얕으면 그냥 친다 */
    let A = null, best = 2200;
    for (const e of alive) {
      if (e === D || e.dcAmmo < 12) continue;
      const r = dist(e.x, e.y, c.x, c.y);
      if (r < best) { best = r; A = e; }
    }
    if (!A) return;
    net.creep = { director: D.id, attacker: A.id, since: G.time, noticed: false };
    replayEvent('CREEP', c.x, c.y, D.id + ' 지시 · ' + A.id + ' 기어가기 공격 개시');
  }

  function updateEscorts(dt) {
    assignHolder();
    creepCoordinator();""")
rep("""      if (e.id === G.escortNet.holder) e.recall = false;""","""      if (e.id === G.escortNet.holder || e.creep) e.recall = false;""")

# auto mission: the slow-screw warning is a cue to break hard, like «함저 음영»
rep("""                blind: G.reports.some(r => r.priority === 'P0' && G.time - r.t < 40 && /함저 음영/.test(r.text)) },""",
"""                blind: G.reports.some(r => r.priority === 'P0' && G.time - r.t < 40 && /함저 음영|느린 스크류 하나가/.test(r.text)) },""")
open(p,'w',encoding='utf-8').write(h); print('p8 ok')

# (3) an attack run, once started, is carried through (was: aborted the moment the contact score dipped
#     between two pings — measured 183 aborted runs vs 3 completed in 5 hard convoy games)
h=open(p,encoding='utf-8').read()
a="""    if (ranged && score >= doc.attackConf && rng < 900 && esc.dcAmmo > 0 && time - esc.lastAttackAt > 22) {"""
assert h.count(a)==1
h=h.replace(a,"""    /* v6.86 — 돌입을 시작했으면 핑 사이에 접촉 점수가 잠깐 처져도 끝까지 간다. 예전에는 문턱 근처에서
       돌입과 추적이 매 박자 뒤바뀌어, 돌입 183번 가운데 3번만 투하까지 갔다(상급 호송 5판). */
    const runOn = esc.mode === 'ATTACK';
    if (ranged && score >= doc.attackConf * (runOn ? 0.55 : 1) && rng < (runOn ? 1300 : 900) &&
        esc.dcAmmo > 0 && time - esc.lastAttackAt > 22) {""")
open(p,'w',encoding='utf-8').write(h); print('p8.3 ok')

# (4) contact lost in the middle of a run: finish it on the plot (timed run, last solution) instead of circling
h=open(p,encoding='utf-8').read()
a="""    /* 접촉이 흐려졌으면 재획득 기동 — 마지막 지점을 크게 돌며 다시 훑는다 */
    if (c.lostAt != null || score < 0.25) {"""
assert h.count(a)==1
h=h.replace(a,"""    /* v6.86 — 돌입 중에 반향을 놓쳤다: 작도판의 마지막 위치로 시간을 재며 그대로 달려 들어가 던진다
       (예전에는 그 자리에서 재획득 원을 돌다 끝났다). 40초 넘게 낡았으면 포기. */
    if (esc.mode === 'ATTACK' && ranged && c.x != null && time - c.lastUpdate < 40 && rng < 900 &&
        esc.dcAmmo > 0 && time - esc.lastAttackAt > 22 && (c.lostAt != null || score < 0.25)) {
      const pP = ledPoint(esc, c, dat, (c.depthEstimate != null ? c.depthEstimate : 60) / 3.0, doc);
      out.mode = 'ATTACK';
      out.desiredHeading = norm360(Math.atan2(pP.x - esc.x, pP.y - esc.y) * 180 / Math.PI);
      out.desiredSpeed = doc.attackSpeed * KNOT;
      if (pP.r <= DC_DROP_R) {
        out.weaponCommand = { type: 'DC', contactId: c.id,
                              depthGuess: c.depthEstimate != null ? c.depthEstimate : null,
                              depthErr: c.depthError != null ? c.depthError : null,
                              aimX: pP.x, aimY: pP.y, solutionMode: 'LAST_SOLUTION',
                              solutionAge: Math.max(0, time - c.lastUpdate) };
        out.note = 'plot-attack';
      } else out.note = 'plot-run:' + Math.round(pP.r);
      return out;
    }
    /* 접촉이 흐려졌으면 재획득 기동 — 마지막 지점을 크게 돌며 다시 훑는다 */
    if (c.lostAt != null || score < 0.25) {""")
h=h.replace("  const LEAD = { rookie: 0, veteran: 0.4, hound: 0.7 };","  const LEAD = { rookie: 0, veteran: 0.4, hound: 0.7 };")
open(p,'w',encoding='utf-8').write(h); print('p8.4 ok')
