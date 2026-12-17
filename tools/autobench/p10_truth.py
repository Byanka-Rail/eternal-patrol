# v6.87.0 — record the truth for the 3D debrief: every ship, escort, torpedo and explosion, and what we believed
import sys
p=sys.argv[1]; h=open(p,encoding='utf-8').read()
def rep(a,b,cnt=1):
    global h
    assert h.count(a)==cnt,(a[:80],h.count(a)); h=h.replace(a,b)
rep("""      replay: { events: [], states: [], track: [], enemyTrack: [], convoyTrack: [],
                clues: [], asw: [], step: 5 },""","""      replay: { events: [], states: [], track: [], enemyTrack: [], convoyTrack: [],
                clues: [], asw: [], step: 5,
                /* v6.87 — 진실 기록(3D 복기). 판이 끝나기 전에는 아무도 읽지 않는다 */
                truth: [], booms: [], torps: {} },""")
rep("""      for (const k of ['events', 'states', 'track', 'enemyTrack', 'convoyTrack', 'clues', 'asw'])""",
    """      for (const k of ['events', 'states', 'track', 'enemyTrack', 'convoyTrack', 'clues', 'asw', 'truth', 'booms'])""")
rep("""    if (R.track.length > REPLAY_MAX) {
      thinOut(R.track); thinOut(R.convoyTrack);""","""    /* v6.87 — 진실의 한 장면: 모든 배의 실제 자리, 그리고 그때 우리가 믿은 자리 */
    if (R.truth) {
      const fr = { t: Math.round(G.time),
        b: [Math.round(b.x), Math.round(b.y), Math.round(b.depth), Math.round(b.heading), b.periscope ? 1 : 0],
        s: G.convoy.ships.map(m => [m.id, Math.round(m.x), Math.round(m.y), Math.round(m.heading || 0), m.alive ? 1 : 0]),
        e: G.escorts.map(e => [e.id, Math.round(e.x), Math.round(e.y), Math.round(e.heading || 0), e.sunk ? 0 : 1,
                                e.alertState === 'CONTACT' ? 2 : (e.alertState === 'SEARCH' || e.alertState === 'LOST') ? 1 : 0]),
        c: G.contacts.filter(c => c.rangeEstimate != null && c.unitId).map(c => {
             const r = d2r(c.bearing);
             return [c.id, c.unitId, Math.round(b.x + Math.sin(r) * c.rangeEstimate), Math.round(b.y + Math.cos(r) * c.rangeEstimate)];
           }) };
      R.truth.push(fr);
    }
    if (R.track.length > REPLAY_MAX) {
      if (R.truth) thinOut(R.truth);
      thinOut(R.track); thinOut(R.convoyTrack);""")
# torpedo paths (every 2 s, per torpedo) and explosions
rep("""  function updateReplayTrack(dt) {
    const R = G.replay;
    if (!R) return;""","""  function updateReplayTrack(dt) {
    const R = G.replay;
    if (!R) return;
    if (R.torps && G.time - (R._torpAt || -99) >= 2) {
      R._torpAt = G.time;
      for (const t of G.torpedoes) {
        if (t.dead) continue;
        const k = t.tube + ':' + Math.round(t.t0);
        const a = R.torps[k] || (R.torps[k] = { wake: !!t.wake, hit: false, p: [] });
        a.p.push([Math.round(G.time), Math.round(t.x), Math.round(t.y)]);
      }
    }
    if (R.booms) for (const bm of G.booms) {
      if (bm._rec) continue; bm._rec = true;
      R.booms.push([Math.round(bm.t), Math.round(bm.x), Math.round(bm.y), Math.round(bm.depth || 0), bm.big ? 1 : 0]);
      if (R.booms.length > 900) R.booms.shift();
    }""")
rep("""    G.torpedoes = G.torpedoes.filter(t => !t.dead && (G.time - t.t0) * t.speed < UB.torpedoRange);""",
"""    /* v6.87 — 끝난 어뢰는 끝난 자리와 결과를 남긴다(3D 복기) */
    if (G.replay && G.replay.torps) for (const t of G.torpedoes) {
      if (!t.dead && (G.time - t.t0) * t.speed < UB.torpedoRange) continue;
      const a = G.replay.torps[t.tube + ':' + Math.round(t.t0)];
      if (a && !a.closed) { a.closed = true; a.hit = !!t.hitOk; a.p.push([Math.round(G.time), Math.round(t.x), Math.round(t.y)]); }
    }
    G.torpedoes = G.torpedoes.filter(t => !t.dead && (G.time - t.t0) * t.speed < UB.torpedoRange);""")
open(p,'w',encoding='utf-8').write(h); print('p10 ok')
