s=open('ep_training.js').read()
def rep(a,b):
    global s
    assert s.count(a)==1,(a[:60],s.count(a)); s=s.replace(a,b)
rep("  const SART = () => window.EP_V676_SUBART;","""  const SART = () => window.EP_V676_SUBART;
  const telKn = g => { const t = (U.TELEGRAPH || []).find(x => x.id === g.orders.speed.telegraph); return t ? (U.telegraphKn ? U.telegraphKn(t, g.boat) : t.kn) : g.orders.speed.value / KNOT; };
  const PD = () => (U.UB && U.UB.periscopeDepth) || 14;""")
rep("  const sunk = g => { const s = ship(g); return !!(s && !s.alive); };","  const sunk = g => { const s = ship(g); return !!(s && !s.alive); };\n  function rangeTo(g) { const s = ship(g); return s ? Math.hypot(s.x - g.boat.x, s.y - g.boat.y) : 9999; }")
rep("  const CH = ['잠망경', '해법과 발사', '이탈'];\n  const STEPS = [\n","""  const CH = ['접근', '잠망경', '해법과 발사', '이탈'];
  /* v6.84.3 — 접근(옛 기초 훈련에서 가져옴): 청음으로 방위를 잡고, 그쪽으로 침로를 돌려 반속으로 다가간 뒤 잠망경 심도로 */
  const APPROACH = [
    { ch: 0, t: '소리를 듣는다', allow: [], spot: ['#hydroSlot'], next: true,
      enter: () => { click('#tabs button[data-tab="situ"]'); setTimeout(() => click('#viewRow button[data-view="hydro"]'), 120); },
      text: g => '30m 아래에서는 아무것도 보이지 않습니다. 청음기가 스크루 소리를 잡았습니다 — 뻗은 선이 <b>소리가 오는 방위 ' + p3(brgTo(g)) + '°</b>입니다. 거리는 아직 모릅니다.',
      done: () => !!S.next },
    { ch: 0, t: '침로를 소리 쪽으로', allow: ['#epCompass', '.epNudge button'], spot: ['#epCompass'],
      enter: () => { click('#tabs button[data-tab="boat"]'); setTimeout(() => click('.epSubBar button[data-g="helm"]'), 120); },
      text: g => '컴퍼스 링을 끌어 호박색 표식을 <b>' + p3(brgTo(g)) + '°</b>에 맞추십시오. 소리가 오는 쪽입니다.',
      done: g => Math.abs(diff(g.orders.heading.value, brgTo(g))) <= 10 },
    { ch: 0, t: '반속 전진', allow: ['#epTelegraph', '#tgRow button'], spot: ['#epTelegraph', '#tgRow'],
      enter: () => click('.epSubBar button[data-g="eng"]'),
      text: () => '전신기 레버를 <b>반속(4kn)</b>쯤으로 올리십시오. 빠를수록 시끄럽지만 지금은 호위가 없습니다.',
      done: g => telKn(g) >= 3.8 },
    { ch: 0, t: '다가간다', allow: [], spot: ['#boatChartDock'], enter: () => click('#tsRow button[data-ts="8"]'),
      text: g => '시계를 ×8로 돌렸습니다. 상선도 움직이니 부장이 침로를 소리 쪽으로 계속 고쳐 잡습니다. 거리 약 <b>' + Math.round(rangeTo(g) / 100) * 100 + 'm</b> — <b>1,800m</b> 안이면 올라갑니다.',
      done: g => { const want = brgTo(g); if (Math.abs(diff(g.orders.heading.value, want)) > 6) g.orders.heading.value = want; return rangeTo(g) <= 1800; },
      exit: () => click('#tsRow button[data-ts="1"]') },
    { ch: 0, t: '잠망경 심도로', allow: ['#epDepthSvg', '#depRow button[data-dp="PERISCOPE"]'], spot: ['#depRow button[data-dp="PERISCOPE"]'],
      enter: () => click('.epSubBar button[data-g="depth"]'),
      text: g => '심도에서 <b>잠망경 심도</b>를 누르십시오. 지금 <b>' + Math.round(g.boat.depth) + 'm</b> — 떠오르는 데 조금 걸립니다.',
      done: g => g.boat.depth <= PD() + 1.5, exit: () => { click('#tsRow button[data-ts="1"]'); click('#tabs button[data-tab="obs"]'); } },
  ];
  const STEPS = APPROACH.concat([
""")
a=s.index("  const STEPS = APPROACH.concat([\n"); b=s.index("  ];\n\n  /* ── 겉옷",a)
body=s[a:b]
body=body.replace("{ ch: 2,","{ ch: 3,").replace("{ ch: 1,","{ ch: 2,").replace("{ ch: 0, t: '잠망경 올림'","{ ch: 1, t: '잠망경 올림'").replace("{ ch: 0, t: '배를 찾는다'","{ ch: 1, t: '배를 찾는다'").replace("{ ch: 0, t: '관측 기록'","{ ch: 1, t: '관측 기록'")
s=s[:a]+body+"  ]);\n  const TUBE_STEP = STEPS.findIndex(x => x.t === '발사관');\n\n  /* ── 겉옷"+s[b+len("  ];\n\n  /* ── 겉옷"):]
rep("if (!sunk(g)) { S.misses = (S.misses || 0) + 1; S.jump = 6; } } },","if (!sunk(g)) { S.misses = (S.misses || 0) + 1; S.jump = TUBE_STEP; } } },")
rep("      '<div class=\"foot\"><div class=\"bar\"><i style=\"width:' + pct + '%\"></i></div><button type=\"button\" data-act=\"quit\">그만두기</button></div>';",
    "      '<div class=\"foot\"><div class=\"bar\"><i style=\"width:' + pct + '%\"></i></div>' + (st.next ? '<button type=\"button\" class=\"go\" data-act=\"next\">다음</button>' : '') + '<button type=\"button\" data-act=\"quit\">그만두기</button></div>';")
rep("      if (b.dataset.act === 'quit') { if (confirm('훈련 출항을 그만둘까요?')) location.reload(); }",
    "      if (b.dataset.act === 'next') { S.next = true; return; }\n      if (b.dataset.act === 'quit') { if (confirm('훈련 출항을 그만둘까요?')) location.reload(); }")
rep("  function enter(i) { idx = i; S.scrolled = false;","  function enter(i) { idx = i; S.scrolled = false; S.next = false;")
rep("{ at: 16.2, who: '견시', urgent: true, text: '연기! 우현 앞쪽, 가깝습니다 — 새벽 어스름에서 상선이 튀어나왔습니다!', snd: 'watchbell' },\n        { at: 19.8, who: '함장', urgent: true, text: '잠항! 잠망경 심도로!', snd: 'emergency' },",
    "{ at: 16.2, who: '견시', urgent: true, text: '연기! 우현 앞쪽 수평선 — 새벽 어스름 속에 상선 한 척!', snd: 'watchbell' },\n        { at: 19.8, who: '함장', urgent: true, text: '잠항, 30m! 소리로 다가간다.', snd: 'emergency' },")
rep("    const h = g.boat.heading, brg = norm(h + 42), R = 1500;\n    s.x = g.boat.x + Math.sin(brg * Math.PI / 180) * R; s.y = g.boat.y + Math.cos(brg * Math.PI / 180) * R;\n    s.heading = norm(h - 95);",
    "    const h = g.boat.heading, brg = norm(h + 42), R = 3200;\n    s.x = g.boat.x + Math.sin(brg * Math.PI / 180) * R; s.y = g.boat.y + Math.cos(brg * Math.PI / 180) * R;\n    s.heading = norm(brg + 120);")
rep("    const pd = (U.UB && U.UB.periscopeDepth) || 14;\n    g.boat.depth = pd; if (U.issueDepthOrder) U.issueDepthOrder(pd, 'PLAYER'); else g.orders.depth.value = pd;\n    click('#tsRow button[data-ts=\"1\"]'); click('#tabs button[data-tab=\"obs\"]');",
    "    g.boat.depth = 30; g.boat.periscope = false; if (U.issueDepthOrder) U.issueDepthOrder(30, 'PLAYER'); else g.orders.depth.value = 30;\n    click('#tsRow button[data-ts=\"1\"]');")
rep("'<p><b>잠망경</b>으로 보고 · <b>두 번 관측</b>해 해법을 세우고 · 발사를 <b>길게 눌러</b> 쏘고 · 잠망경을 내리고 <b>약층 아래</b>로 빠진다.<br>' +\n      '실전은 이 위에 접근과 호위가 얹힙니다. 더 자세한 것은 교범(훈련·전술실험)에 있습니다.</p>'",
    "'<p><b>청음</b>으로 다가가 · <b>잠망경</b>으로 보고 · <b>두 번 관측</b>해 해법을 세우고 · 발사를 <b>길게 눌러</b> 쏘고 · 잠망경을 내리고 <b>약층 아래</b>로 빠진다.<br>' +\n      '실전은 이 위에 호위가 얹힙니다. 더 자세한 것은 교범(훈련·전술실험)에 있습니다.</p>'")
rep("'<div class=\"ch\">훈련 출항 끝</div><h4>전투는 이 네 가지로 시작합니다</h4>'","'<div class=\"ch\">훈련 출항 끝</div><h4>전투는 이 다섯 가지로 시작합니다</h4>'")
open('ep_training.js','w').write(s); print('ok')
