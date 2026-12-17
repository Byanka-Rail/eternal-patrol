/* ══════════ V6.77 훈련 출항 — 신참 함장의 첫 초계 ══════════
   처음부터 모든 것을 가르치지 않는다. 이야기 한 편 안에 **최소한의 전투**만 넣는다.
     ① 출항 장면  ② 항해(대화 몇 줄, 사령부는 「교전은 피하라」)  ③ 새벽 어스름에서 상선과 맞닥뜨림 — 우연한 전투
     ④ 전투: 잠망경 올림 → 배를 찾는다 → 두 번 관측 → 표적 → 발사 → 잠망경 내리고 깊이 잠항  ⑤ 영웅이 되어 귀항
   전투는 빠른 전투 판(단독 상선, 맑음)에 상선을 가까이(1,500m · 앞을 가로지르는 침로) 붙여 놓고 시작한다. 호위는 없다.
   그 단계에 필요한 단추만 누를 수 있다(기초 훈련과 같은 방식). 전역 저장은 건드리지 않는다. */
(function EP_V677_TRAINING() {
  'use strict';
  const U = window.UBOAT; if (!U) return;
  const $ = id => document.getElementById(id);
  const norm = a => ((a % 360) + 360) % 360;
  const diff = (a, b) => { let d = norm(b - a); if (d > 180) d -= 360; return d; };
  const p3 = v => String(Math.round(norm(v))).padStart(3, '0');
  const KNOT = U.KNOT || 0.514444;
  const buzz = ms => { try { navigator.vibrate && navigator.vibrate(ms); } catch (e) {} };
  const snd = (k, o) => { try { window.Snd && Snd.event && Snd.event(k, o || {}); } catch (e) {} };
  const paneOn = name => !!document.querySelector('.pane.on[data-pane="' + name + '"]');
  const subOn = g => { const b = document.querySelector('.epSubBar button.on'); return b && b.dataset.g === g; };
  const click = sel => { const b = document.querySelector(sel); if (b) b.click(); return !!b; };
  const SART = () => window.EP_V676_SUBART;
  const telKn = g => { const t = (U.TELEGRAPH || []).find(x => x.id === g.orders.speed.telegraph); return t ? (U.telegraphKn ? U.telegraphKn(t, g.boat) : t.kn) : g.orders.speed.value / KNOT; };
  const PD = () => (U.UB && U.UB.periscopeDepth) || 14;

  /* ── 표적 ── */
  function ship(g) { const ships = (g.convoy && g.convoy.ships) || []; return ships.find(s => s.id === S.shipId) || ships[0] || null; }
  function contact(g) { const s = ship(g); return s && (g.contacts || []).find(c => c.unitId === s.id) || null; }
  function brgTo(g) { const s = ship(g); return s ? norm(Math.atan2(s.x - g.boat.x, s.y - g.boat.y) * 180 / Math.PI) : g.boat.heading; }
  function obsN(g) { const c = contact(g); return c ? c.obs.length : 0; }
  function lastObsT(g) { const c = contact(g); const o = c && c.obs[c.obs.length - 1]; return o ? o.t : -1e9; }
  const sunk = g => { const s = ship(g); return !!(s && !s.alive); };
  function rangeTo(g) { const s = ship(g); return s ? Math.hypot(s.x - g.boat.x, s.y - g.boat.y) : 9999; }

  let S = {};
  /* 훈련에서는 첫 발이 맞아야 이야기가 선다 — 두 번 관측한 뒤 「노련한 부장이 계산판을 맞춘다」:
     해법을 실제 침로·속력·위치에 맞춰 둔다(본 게임에서는 관측 오차가 그대로 남는다). */
  function tdc(g) { const s = ship(g), c = contact(g); if (!s || !c || !c.obs.length) return;
    const o = c.obs[c.obs.length - 1], age = g.time - o.t;
    o.x = s.x - Math.sin(s.heading * Math.PI / 180) * s.speed * age; o.y = s.y - Math.cos(s.heading * Math.PI / 180) * s.speed * age;
    c.courseEstimate = s.heading; c.speedEstimate = s.speed; S.tdc = true; }
  const CH = ['접근', '잠망경', '해법과 발사', '이탈'];
  /* v6.84.3 — 접근(옛 기초 훈련에서 가져옴): 청음으로 방위를 잡고, 그쪽으로 침로를 돌려 반속으로 다가간 뒤 잠망경 심도로 */
  const APPROACH = [
    { ch: 0, t: '소리를 듣는다', say: () => ['청음수', '스크루 하나, 느립니다. 무거운 화물선 같습니다. 훈련 표적선 소리하고는 다릅니다.'], allow: [], spot: ['#hydroSlot'], next: true,
      enter: () => { click('#tabs button[data-tab="situ"]'); setTimeout(() => click('#viewRow button[data-view="hydro"]'), 120); },
      text: g => '30m 아래에서는 아무것도 보이지 않습니다. 청음기가 스크루 소리를 잡았습니다 — 뻗은 선이 <b>소리가 오는 방위 ' + p3(brgTo(g)) + '°</b>입니다. 거리는 아직 모릅니다.',
      done: () => !!S.next },
    { ch: 0, t: '침로를 소리 쪽으로', say: () => ['부장', '소리 쪽으로 돌리시죠. 천천히 다가가면 됩니다.'], allow: ['#epCompass', '.epNudge button'], spot: ['#epCompass'],
      enter: () => { click('#tabs button[data-tab="boat"]'); setTimeout(() => click('.epSubBar button[data-g="helm"]'), 120); },
      text: g => '컴퍼스 링을 끌어 호박색 표식을 <b>' + p3(brgTo(g)) + '°</b>에 맞추십시오. 소리가 오는 쪽입니다.',
      done: g => Math.abs(diff(g.orders.heading.value, brgTo(g))) <= 10 },
    { ch: 0, t: '반속 전진', say: () => ['기관장', '반속이요? 전지는 넉넉합니다. 조용히 밀겠습니다.'], allow: ['#epTelegraph', '#tgRow button'], spot: ['#epTelegraph', '#tgRow'],
      enter: () => click('.epSubBar button[data-g="eng"]'),
      text: () => '전신기 레버를 <b>반속(4kn)</b>쯤으로 올리십시오. 빠를수록 시끄럽지만 지금은 호위가 없습니다.',
      done: g => telKn(g) >= 3.8 },
    { ch: 0, t: '다가간다', say: g => ['청음수', rangeTo(g) > 2600 ? '소리가 조금씩 커집니다…' : '가깝습니다. 스크루가 철썩거리는 게 다 들립니다.'], allow: [], spot: ['#boatChartDock'], enter: () => click('#tsRow button[data-ts="8"]'),
      text: g => '시계를 ×8로 돌렸습니다. 상선도 움직이니 부장이 침로를 소리 쪽으로 계속 고쳐 잡습니다. 거리 약 <b>' + Math.round(rangeTo(g) / 100) * 100 + 'm</b> — <b>1,800m</b> 안이면 올라갑니다.',
      done: g => { const want = brgTo(g); if (Math.abs(diff(g.orders.heading.value, want)) > 6) { if (U.issueCourseOrder) U.issueCourseOrder(want, 'PLAYER'); else g.orders.heading.value = want; }
        const sh = ship(g); if (sh && S.shead != null) { sh.heading = S.shead; sh.speed = 6 * KNOT; }   /* 항로 조종이 침로를 바꾸지 못하게 */
        return rangeTo(g) <= 1800; },
      exit: () => click('#tsRow button[data-ts="1"]') },
    { ch: 0, t: '잠망경 심도로', say: () => ['부장', '올라가겠습니다. 다들 숨소리도 줄이고.'], allow: ['#epDepthSvg', '#depRow button[data-dp="PERISCOPE"]'], spot: ['#depRow button[data-dp="PERISCOPE"]'],
      enter: () => click('.epSubBar button[data-g="depth"]'),
      text: g => '심도에서 <b>잠망경 심도</b>를 누르십시오. 지금 <b>' + Math.round(g.boat.depth) + 'm</b> — 떠오르는 데 조금 걸립니다.',
      done: g => g.boat.depth <= PD() + 1.5, exit: () => { click('#tsRow button[data-ts="1"]'); click('#tabs button[data-tab="obs"]'); } },
  ];
  const STEPS = APPROACH.concat([
    { ch: 1, t: '잠망경 올림', say: () => ['부장', '잠망경은 잠깐만 올립니다. 오래 두면 물자국이 남습니다.'], allow: ['#btnPeri', '[data-k="peri"]'], spot: ['#btnPeri'], text: () => '함장님, 잠망경 심도입니다. <b>잠망경 올림</b>을 누르십시오.', done: g => !!g.boat.periscope },
    { ch: 1, t: '배를 찾는다', say: () => ['부장', '회색 칠한 화물선입니다. 갑판에 짐이 산더미 — 보급선이군요.'], allow: ['#cvPeri', '#btnPl', '#btnPr'],
      text: g => '잠망경 화면을 <b>손으로 좌우로 끌어</b> 상선을 십자선에 놓으십시오. 견시가 본 방위는 <b>' + p3(brgTo(g)) + '°</b>, 지금 보는 곳은 ' + p3(g.boat.periscopeBearing) + '°.',
      done: g => Math.abs(diff(g.boat.periscopeBearing, brgTo(g))) <= 3 },
    { ch: 1, t: '관측 기록', say: () => ['부장', '방위, 거리 받아 적겠습니다.'], allow: ['#btnObserve', '#cvPeri', '#btnPl', '#btnPr'], spot: ['#btnObserve'], enter: g => { S.obs0 = obsN(g); },
      text: () => '십자선에 걸렸습니다. <b>관측 기록</b> — 방위와 거리가 적힙니다.', done: g => obsN(g) >= S.obs0 + 1 },
    { ch: 2, t: '한 번 더 본다', say: () => ['부장', '서두르지 마십시오. 훈련 때처럼 한 번 더 보면 맞습니다. 처음엔 다들 이걸 못 참습니다.'], allow: ['#btnObserve', '#cvPeri', '#btnPl', '#btnPr'], spot: ['#btnObserve'], enter: g => { S.obs1 = obsN(g); S.t1 = lastObsT(g); },
      text: g => { const left = Math.max(0, Math.ceil(15 - (g.time - S.t1))); return left > 0
        ? '한 번 본 것은 점일 뿐입니다. 배가 움직인 뒤 다시 보면 <b>침로와 속력</b>이 나옵니다 — 부장이 두 점으로 계산판을 맞춥니다. <b>' + left + '초</b> 기다렸다가 다시 <b>관측 기록</b>.'
        : '지금입니다 — 상선을 십자선에 두고 <b>관측 기록</b>.'; },
      done: g => obsN(g) >= S.obs1 + 1 && (g.time - S.t1) >= 12, exit: g => tdc(g) },
    { ch: 2, t: '공격 탭', say: () => ['부장', '해법 나왔습니다. 침로·속력, 계산판에 걸었습니다.'], allow: ['#tabs button[data-tab="attack"]'], text: () => '해법이 섰습니다. 아래 <b>공격</b> 탭.', done: () => paneOn('torp') },
    { ch: 2, t: '표적을 고른다', allow: ['#epPlot', '#attackTargetPick button'], spot: ['#epPlot'],
      enter: () => { try { window.selectContact && window.selectContact(null); } catch (e) {} },
      text: () => '표적판에서 <b>■ 상선</b>을 누르십시오.',
      done: g => { const c = contact(g); if (!c || g.selectedContactId !== c.id) return false; const s = U.solution(c.id); return !!(s && s.ready); } },
    { ch: 2, t: '발사관', say: () => ['어뢰병', '관 전부 장전돼 있습니다. 어느 관이든 명령만 주십시오!'], allow: ['#tubes button', '#epAtk .tb'], spot: ['#epAtk .tubes', '#tubes'], enter: () => { const on = document.querySelector('#tubes button.on'); if (on) on.click(); },
      text: () => '초록 램프가 켜진 <b>발사관 하나</b>를 누르십시오.', done: () => !!document.querySelector('#tubes button.on:not(:disabled)') },
    { ch: 2, t: '발사', say: () => ['부장', '이번엔 연습탄이 아닙니다. ……함장님 명령입니다.'], allow: ['#btnFire', '#epAtk .fire'], spot: ['#epAtk .fire', '#btnFire'], enter: g => { S.torp0 = (g.torpedoes || []).length; tdc(g); },
      text: () => '<b>발 사</b>를 <b>길게</b> 누르십시오. 다 채워지기 전에 놓으면 취소됩니다.', done: g => (g.torpedoes || []).length > S.torp0 },
    { ch: 2, t: '어뢰 주행', say: g => sunk(g) ? ['견시', '명중! 불기둥이 하늘까지 — 탄약을 실었나 봅니다!'] : ['청음수', '어뢰 달립니다… 곧게 갑니다…'], allow: [], spot: [], enter: g => { S.fireT = g.time; click('#tsRow button[data-ts="4"]'); },
      text: g => sunk(g) ? '<b>명중!</b> 상선이 기울어집니다.' : '어뢰가 달립니다 — <b>' + Math.round(g.time - S.fireT) + '초</b>. 시계를 ×4로 돌렸습니다.',
      done: g => (sunk(g) && g.time - S.fireT > 5) || (!(g.torpedoes || []).length && g.time - S.fireT > 8) || g.time - S.fireT > 160,
      exit: g => { click('#tsRow button[data-ts="1"]');
        if (!sunk(g)) { S.misses = (S.misses || 0) + 1; S.jump = TUBE_STEP; } } },          /* 빗나가면 발사관부터 다시 */
    { ch: 3, t: '잠망경 내림', say: () => ['통신사', '상선이 조난 신호를 칩니다! 근처에 구축함이 있으면 달려올 겁니다.'], allow: ['#tabs button[data-tab="obs"]', '#btnPeri', '[data-k="peri"]'], spot: ['[data-k="peri"]', '#btnPeri'],
      text: () => '폭음은 사방에 들립니다. 먼저 <b>잠망경 내림</b>(관측 탭).', done: g => !g.boat.periscope },
    { ch: 3, t: '깊이 잠항', say: () => ['부장', '약층 밑으로 숨겠습니다. 위에서는 물이 거울처럼 소리를 튕겨 냅니다.'], allow: ['#tabs button[data-tab="boat"]', '.epSubBar button[data-g="depth"]', '#epDepthSvg', '#depRow button'], spot: ['#depRow button[data-dp="LAYER_BELOW"]'],
      enter: () => { if (!paneOn('boat')) click('#tabs button[data-tab="boat"]'); setTimeout(() => click('.epSubBar button[data-g="depth"]'), 120); },
      text: () => '함내 → 심도에서 <b>약층 아래</b>를 누르십시오. 수온약층 밑으로 내려가면 위에서 잘 못 듣습니다.',
      done: g => g.orders.depth.value >= 55 },
    { ch: 3, t: '조용히 빠진다', say: g => ['청음수', g.boat.depth > 45 ? '멀리서 고속 스크루… 구축함입니다. 우리 쪽은 아닙니다.' : '침몰음이 들립니다. 쇠가 꺾이는 소리…'], allow: [], spot: [], enter: g => { S.outT = g.time; click('#tsRow button[data-ts="4"]'); },
      text: g => '배가 가라앉습니다 — 심도 <b>' + Math.round(g.boat.depth) + 'm</b>. 미속으로 그 자리를 떠납니다.',
      done: g => g.time - S.outT > 40 || g.boat.depth >= 50 },
  ]);
  const TUBE_STEP = STEPS.findIndex(x => x.t === '발사관');

  /* ── 겉옷(기초 훈련과 같은 모양을 쓴다) ── */
  let on = false, idx = -1, spot = null, card = null;
  function ensureUI() {
    if (spot) return;
    spot = document.createElement('div'); spot.id = 'epTutSpot'; document.body.appendChild(spot);
    card = document.createElement('div'); card.id = 'epTutCard'; document.body.appendChild(card);
    card.addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return;
      if (b.dataset.act === 'next') { S.next = true; return; }
      if (b.dataset.act === 'quit') { if (confirm('훈련 출항을 그만둘까요?')) location.reload(); }
      else if (b.dataset.act === 'home') location.reload();
      else if (b.dataset.act === 'war') { try { sessionStorage.setItem('ep.afterTraining', 'war'); } catch (e) {} location.reload(); } });
  }
  const INTERACTIVE = 'button, input, select, textarea, a, [role="button"], summary, #epCompass, #epTelegraph, #epDepthSvg, #epPlot, #cvPeri, #cvChart, #cvHydro, [data-cid], .epCand';
  function gate(e) {
    if (!on) return; if (e.isTrusted === false) return;
    const t = e.target instanceof Element ? e.target.closest(INTERACTIVE) : null; if (!t) return;
    if (t.closest('#epTutCard')) return;
    const st = STEPS[idx]; if (st && st.allow.some(sel => t.closest(sel))) return;
    e.stopImmediatePropagation(); e.preventDefault();
    if (e.type === 'pointerdown') buzz(15);
  }
  for (const ev of ['pointerdown', 'mousedown', 'click']) document.addEventListener(ev, gate, true);
  document.addEventListener('touchstart', gate, { capture: true, passive: false });

  function rectOf(sels) { let r = null;
    for (const sel of sels) for (const el of document.querySelectorAll(sel)) { if (!(el.offsetParent || el instanceof SVGElement)) continue;
      const b = el.getBoundingClientRect(); if (b.width < 2 || b.height < 2 || b.bottom < 0 || b.top > innerHeight) continue;
      r = r ? { left: Math.min(r.left, b.left), top: Math.min(r.top, b.top), right: Math.max(r.right, b.right), bottom: Math.max(r.bottom, b.bottom) } : { left: b.left, top: b.top, right: b.right, bottom: b.bottom }; }
    return r; }
  function render(g, fresh) {
    const st = STEPS[idx]; if (!st || !card) return;
    const sels = st.spot || st.allow;
    /* 목표가 화면 밖이면 끌어온다 — 보이는 것 가운데 첫째(공격 띠가 숨어 있으면 아래 발사관 칸) */
    if (fresh || !S.scrolled) { let el = null; for (const sel of sels) { for (const e of document.querySelectorAll(sel)) if (e.offsetParent || e instanceof SVGElement) { el = e; break; } if (el) break; }
      if (el) { S.scrolled = true; const b = el.getBoundingClientRect(); if (b.top < 120 || b.bottom > innerHeight - 190) try { el.scrollIntoView({ block: 'center' }); } catch (e) {} } }
    const r = rectOf(sels);
    if (r) { spot.className = ''; Object.assign(spot.style, { left: (r.left - 6) + 'px', top: (r.top - 6) + 'px', width: (r.right - r.left + 12) + 'px', height: (r.bottom - r.top + 12) + 'px' }); }
    else { spot.className = 'none soft'; Object.assign(spot.style, { left: '-20px', top: '-20px', width: '0px', height: '0px' }); }
    const pct = Math.round(idx / STEPS.length * 100);
    card.className = '';
    card.innerHTML = '<div class="ch">훈련 출항 · ' + CH[st.ch] + '<span>' + (idx + 1) + ' / ' + STEPS.length + '</span></div><h4>' + st.t + '</h4>' + (st.say && g ? (function () { const q = st.say(g); return q ? '<div class="say"><span>' + q[0] + '</span>' + q[1] + '</div>' : ''; })() : '') + '<p>' + (g ? st.text(g) : '') + '</p>' +
      '<div class="foot"><div class="bar"><i style="width:' + pct + '%"></i></div>' + (st.next ? '<button type="button" class="go" data-act="next">다음</button>' : '') + '<button type="button" data-act="quit">그만두기</button></div>';
    const ch = card.offsetHeight || 120, topY = 58, botY = innerHeight - 64 - ch;
    const cost = y => r ? Math.max(0, Math.min(y + ch, r.bottom) - Math.max(y, r.top)) : 0;
    card.style.top = (cost(botY) <= cost(topY) ? botY : topY) + 'px'; card.style.bottom = 'auto';
  }
  function enter(i) { idx = i; S.scrolled = false; S.next = false; const st = STEPS[i]; const g = U.state(); if (st && st.enter && g) try { st.enter(g); } catch (e) {} render(g, true); }
  function tick() {
    if (!on) return; const g = U.state(); if (!g) return; const st = STEPS[idx]; if (!st) return;
    if (st.done(g)) { if (st.exit) try { st.exit(g); } catch (e) {} buzz(8);
      if (S.jump != null) { const j = S.jump; S.jump = null; enter(j); return; }
      if (idx + 1 >= STEPS.length) { battleDone(g); return; }
      enter(idx + 1); return; }
    render(g, false);
  }
  setInterval(tick, 200);

  /* ── 이야기 ── */
  function wait(ms) { return new Promise(r => setTimeout(r, ms)); }
  async function start() {
    S = { tons: 0 };
    const sa = SART(); if (!sa) return;
    try { window.EP_V637_TITLE && EP_V637_TITLE.stop && EP_V637_TITLE.stop(); } catch (e) {}
    await sa.play('out', { boatId: 'TYPE_VIIC', pennants: 0, dur: 7, hold: true,
      cap: '<div style="font:600 15px system-ui;letter-spacing:.14em;margin-bottom:5px">훈 련 출 항</div>로리앙 앞바다 · 신참 함장의 첫 훈련 · Type VIIC' });
    await sa.play('out', { boatId: 'TYPE_VIIC', pennants: 0, dur: 35, hold: true, wx: { night: 0.3, sea: 2, vis: 0.8, id: 'haze' }, cap: '',
      lines: [
        { at: 0.6, who: '전대장', text: '잠항 훈련 세 번, 연습 어뢰 한 발. 해 지기 전에 돌아오게.' },
        { at: 4.2, who: '부장', text: '연습 어뢰는 머리에 화약이 없습니다. 맞혀도 쿵 소리뿐이죠.' },
        { at: 7.8, who: '기관장', text: '그래도 나머지 관에는 진짜가 그대로 실려 있습니다. 늘 그렇듯이.' },
        { at: 11.4, who: '— 훈련 해역 —', text: '잠항 훈련 두 번째. 견시가 수평선을 봅니다.' },
        { at: 14.8, who: '견시', urgent: true, text: '연기! 우현 수평선 — 훈련 표적이 아닙니다. 진짜 상선입니다!', snd: 'watchbell' },
        { at: 18.4, who: '부장', text: '적 깃발입니다. 혼자 갑니다. 호위는 안 보입니다.' },
        { at: 21.8, who: '항해사', text: '우린 훈련 나온 겁니다, 함장님. 보고만 하고 돌아가도 아무도 뭐라 안 합니다.' },
        { at: 25.4, who: '기관장', text: '……관에 든 건 진짜입니다.' },
        { at: 28.8, who: '', text: '모두가 함장을 봅니다.' },
        { at: 31.2, who: '함장', urgent: true, text: '……해보자. 잠항, 30m. 소리로 다가간다.', snd: 'emergency' },
      ] });
    startBattle();
    setTimeout(() => { const s2 = SART(); if (s2 && s2.release && !on) s2.release(); }, 5000);   /* 판이 안 열리면 막이라도 걷는다 */
  }
  function startBattle() {
    if (!click('#btnQuick')) return;
    setTimeout(() => {
      click('#diffList button[data-diff="EASY"]'); click('#scnList [data-scn="LONE"]');
      const seed = $('qSeed'), wx = $('qWeather'); if (seed) seed.value = '1000'; if (wx) wx.value = 'clear';
      setTimeout(() => { click('#diffGo');
        setTimeout(() => { setup(); }, 700); }, 150);
    }, 250);
  }
  /* 판을 이야기에 맞춘다 — 상선 하나를 1,500m 우현 앞에, 우리 앞을 가로지르는 침로로. 호위는 없다. 우리는 잠망경 심도. */
  function setup() {
    const g = U.state(); if (!g) return;
    try { U.setAutocrewPreset('MANUAL'); } catch (e) {}
    for (const e of (g.escorts || [])) { e.alive = false; e.x = g.boat.x + 60000; e.y = g.boat.y + 60000; }
    const ships = (g.convoy && g.convoy.ships) || [];
    const s = ships[0]; if (!s) return;
    for (const o of ships) if (o !== s) { o.alive = false; o.x = g.boat.x + 60000; }
    S.shipId = s.id;
    const h = g.boat.heading, brg = norm(h + 42), R = 3200;
    s.x = g.boat.x + Math.sin(brg * Math.PI / 180) * R; s.y = g.boat.y + Math.cos(brg * Math.PI / 180) * R;
    s.heading = norm(brg + 120); S.shead = s.heading; s.speed = 6 * KNOT; s.zigUntil = 1e9; s.zigzag = false;
    S.tons = s.tonnage || s.tons || 5200; S.name = s.name || '상선';
    g.boat.depth = 30; g.boat.periscope = false; if (U.issueDepthOrder) U.issueDepthOrder(30, 'PLAYER'); else g.orders.depth.value = 30;
    click('#tsRow button[data-ts="1"]');
    ensureUI(); on = true; document.body.classList.add('epTutOn'); enter(0);
    setTimeout(() => { const sa = SART(); if (sa && sa.release) sa.release(); }, 450);   /* 판이 다 차린 뒤에 검은 막을 걷는다 */
  }
  async function battleDone(g) {
    on = false; document.body.classList.remove('epTutOn');
    if (spot) spot.remove(); if (card) card.remove(); spot = card = null;
    click('#tsRow button[data-ts="1"]');
    const sa = SART(); const tons = Math.round(S.tons || 5200);
    try { localStorage.setItem('ep.trainingDone', '1'); } catch (e) {}
    await sa.play('in', { boatId: 'TYPE_VIIC', pennants: 1, dur: 21, wx: { night: 0.42, sea: 1.5, vis: 0.95, id: 'clear' },
      cap: '<div style="font:600 15px system-ui;letter-spacing:.14em;margin-bottom:5px">귀 항</div>로리앙 · 훈련 출항 · 뜻밖의 격침 1척 · ' + tons.toLocaleString() + '톤',
      lines: [
        { at: 0.8, who: '부장', text: '훈련 나갔다가 깃발 한 장 — ' + tons.toLocaleString() + '톤. 탄약을 실은 보급선이었습니다.' },
        { at: 4.6, who: '기관장', text: '연습 어뢰는 쏘지도 않고 그대로 가져왔습니다.' },
        { at: 8.4, who: '갑판장', text: '부두에 군악대가 나와 있습니다. 훈련 나간 배를 마중 나온 건 처음 봅니다.', snd: 'portbell' },
        { at: 12.2, who: '전대장', text: '연습 어뢰 한 발 쏘고 오랬더니 진짜를 쏘고 왔군. 이번엔 훈장이다. 다음엔 보고부터 하게.' },
        { at: 16.6, who: '', text: '훈련 나간 신참 함장이 영웅이 되어 돌아왔다. 그리고 이제, 진짜 전쟁이다.' },
      ] });
    final();
  }
  function final() {
    ensureUI(); spot.className = 'none'; spot.style.width = '0px';
    card.className = 'done'; card.style.top = 'auto'; card.style.bottom = '66px';
    card.innerHTML = '<div class="ch">훈련 출항 끝</div><h4>전투는 이 다섯 가지로 시작합니다</h4>' +
      '<p><b>청음</b>으로 다가가 · <b>잠망경</b>으로 보고 · <b>두 번 관측</b>해 해법을 세우고 · 발사를 <b>길게 눌러</b> 쏘고 · 잠망경을 내리고 <b>약층 아래</b>로 빠진다.<br>' +
      '실전은 이 위에 호위가 얹힙니다. 더 자세한 것은 교범(훈련·전술실험)에 있습니다.</p>' +
      '<div class="foot"><button type="button" class="go" data-act="war">전역 시작</button><button type="button" data-act="home">처음 화면</button></div>';
  }

  function init() {
    const anchor = $('btnBasicTut') || $('btnStart'); if (!anchor || $('btnTrainSortie')) return;
    if (!$('epTrainCss')) { const st = document.createElement('style'); st.id = 'epTrainCss';
      st.textContent = '#btnTrainSortie{border-color:var(--green)!important;color:var(--green)!important}#btnTrainSortie small{display:block;font-size:10.5px;color:var(--dim);font-weight:400;margin-top:2px}' +
        '#epTutCard .say{margin:3px 0 6px;padding:5px 9px;border-left:2px solid #4d6878;background:rgba(120,150,170,.08);border-radius:0 6px 6px 0;color:#d9e3e8;font-size:12.5px;line-height:1.45}' +
        '#epTutCard .say span{display:block;color:#9fc4d8;font-size:10.5px;letter-spacing:.08em;margin-bottom:1px}'; document.head.appendChild(st); }
    const b = document.createElement('button'); b.id = 'btnTrainSortie'; b.type = 'button'; b.className = anchor.className;
    b.style.width = '100%';
    b.innerHTML = '훈련 출항 — 신참 함장, 뜻밖의 적<small>훈련 · 진짜 상선 · 할까 말까 · 공격 · 귀항 · 최소한의 전투법 · 5분</small>';
    b.addEventListener('click', start);
    anchor.parentNode.insertBefore(b, anchor);
    try { if (sessionStorage.getItem('ep.afterTraining') === 'war') { sessionStorage.removeItem('ep.afterTraining'); setTimeout(() => click('#btnStart'), 600); } } catch (e) {}
    window.EP_V677_TRAINING = { version: '6.77.0', start, startBattle, setup, get step() { return idx; }, get on() { return on; } };
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init, { once: true }); else setTimeout(init, 0);
})();
