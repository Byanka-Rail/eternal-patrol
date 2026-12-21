    /* ══════ v6.97 시작 상황 ══════
       늘 「잠항한 채 코앞」에서만 열면 대공 경보기(Metox·Naxos·SD)는 울릴 일이 없다. 그래서 물 위에서 여는 판을 둘 둔다.
         NIGHT_CHARGE  (초계대) 밤, 물 위에서 충전 중. 전지가 모자라다. 초계대는 8~12km 밖에서 넓게 훑는 중이고
                       초계기가 다가온다 — 언제 내려가느냐가 첫 판단이다. 일찍 내려가면 전지가 모자라 물속에서 오래 못 버틴다.
         AIR_APPROACH  (선단) 물 위로 선단 앞을 향해 달리는 중, 경보기에 초계기가 걸렸다. 선단은 9~11km,
                       진로에서 옆으로 4~5km 비켜 있어 물속 속력으론 늦다 — 물 위로 더 달릴 것인가, 내려갈 것인가.
       빠른 전투(QUICK)와 캠페인 조우에만 건다. 훈련·시험은 기하를 그대로 둔다. opts.opener 로 고를 수 있다(false 면 끈다). */
    const isPatrolSc = opts.scenario === 'PATROL' || opts.encounterKind === 'PATROL';
    let OPN = opts.opener || null;
    if (OPN == null && opts.opener !== false && ((opts.mode === 'QUICK' && opts.scenario) || opts.encounterKind) && G.escorts.length) {
      const om = (opts.surfaced ? 2 : 1) * (opts.openerMul != null ? opts.openerMul : 1);
      const u = rnd();
      if (isPatrolSc) { if (u < 0.28 * om) OPN = 'NIGHT_CHARGE'; }
      else if (G.convoy.ships.length >= 2 && G.scenario !== 'WARSHIP' && u < 0.20 * om) OPN = 'AIR_APPROACH';
    }
    if (OPN === 'AIR_APPROACH' && !G.convoy.ships.length) OPN = null;
    G.opener = OPN || null;
    const surfaceStart = (b, kn) => {
      b.depth = 0; b.targetDepth = 0; b.periscope = false; b.snorkel = false;
      b.speed = kn * KNOT; b.targetSpeed = kn * KNOT; b.silent = false;
      if (b.wake) b.wake.length = 0;
      G._belowThermo = false;
    };
    const keepAway = (x, y, minR) => {
      for (let k = 0; k < 30; k++) {
        let w = null, wd = 1e9;
        for (const e of G.escorts) { if (e.sunk) continue; const d = Math.hypot(e.x - x, e.y - y); if (d < wd) { wd = d; w = e; } }
        if (!w || wd >= minR) break;
        const a = Math.atan2(x - w.x, y - w.y); x += Math.sin(a) * (minR - wd + 80); y += Math.cos(a) * (minR - wd + 80);
      }
      return [x, y];
    };
    if (OPN === 'NIGHT_CHARGE') {
      const b = G.boat, live = G.escorts.filter(e => !e.sunk);
      const cx = live.reduce((s, e) => s + e.x, 0) / live.length, cy = live.reduce((s, e) => s + e.y, 0) / live.length;
      let ang = Math.atan2(b.x - cx, b.y - cy); if (!isFinite(ang)) ang = rnd() * Math.PI * 2;
      const R0 = 8500 + rnd() * 3500;
      const q = keepAway(cx + Math.sin(ang) * R0, cy + Math.cos(ang) * R0, 7800);
      b.x = q[0]; b.y = q[1];
      G.night = Math.max(G.night || 0, 0.82);
      b.battery = Math.min(b.battery, 0.20 + rnd() * 0.15);
      b.heading = b.targetHeading = norm360(r2d(ang) + gauss(40));
      surfaceStart(b, 6);
    } else if (OPN === 'AIR_APPROACH') {
      const b = G.boat, cr = d2r(G.convoy.course), cxc = G.convoy.x || 0, cyc = G.convoy.y || 0;
      const lead = 9000 + rnd() * 2200, off = (4000 + rnd() * 1400) * (rnd() < 0.5 ? -1 : 1);
      let x = cxc + Math.sin(cr) * lead + Math.cos(cr) * off, y = cyc + Math.cos(cr) * lead - Math.sin(cr) * off;
      const q = keepAway(x, y, 6500); b.x = q[0]; b.y = q[1];
      /* 선단 진로 위 앞쪽 한 점을 향해 달리고 있었다 */
      const aimX = cxc + Math.sin(cr) * (lead * 0.55), aimY = cyc + Math.cos(cr) * (lead * 0.55);
      b.heading = b.targetHeading = norm360(bearing(b.x, b.y, aimX, aimY));
      surfaceStart(b, Math.min(15, (UB.surfaceSpeed || 8) / KNOT * 0.9));
    }
