s=open('ep_training.js').read()
def rep(a,b):
    global s
    assert s.count(a)==1,(a[:70],s.count(a)); s=s.replace(a,b)
# ── opening voyage: characters, the order, the decision
a=s.index("    await sa.play('out', { boatId: 'TYPE_VIIC', pennants: 0, dur: 23, hold: true,")
b=s.index("      ] });\n    startBattle();",a)
s=s[:a]+"""    await sa.play('out', { boatId: 'TYPE_VIIC', pennants: 0, dur: 31, hold: true, wx: { night: 0.35, sea: 2, vis: 0.8, id: 'haze' }, cap: '',
      lines: [
        { at: 0.6, who: '부장', text: '항구를 벗어났습니다. 부두에서들 수군대더군요 — 함장님 첫 초계라고.' },
        { at: 4.3, who: '기관장', text: '디젤 둘 다 이상 없습니다. 이 배가 저보다 어리지만 고집은 셉니다.' },
        { at: 8.0, who: '— 사흘째 —', text: '견시 넷이 수평선을 봅니다. 바다뿐입니다.' },
        { at: 11.6, who: '사령부 무전', text: '「이번 초계는 훈련이다. 교전은 피하라.」', snd: 'radio' },
        { at: 15.2, who: '부장', text: '훈련이라도 바다는 진짜입니다, 함장님.' },
        { at: 18.8, who: '견시', urgent: true, text: '연기! 우현 앞쪽 수평선 — 새벽 어스름 속에 상선 한 척!', snd: 'watchbell' },
        { at: 22.4, who: '부장', text: '혼자 다닙니다. 호위도 없습니다. ……명령은 피하라였습니다.' },
        { at: 26.4, who: '함장', urgent: true, text: '잠항, 30m. 소리로 다가간다.', snd: 'emergency' },
"""+s[b:]
# ── crew voices inside the battle cards
says = {
 "'소리를 듣는다'": "say: () => ['청음수', '스크루 하나, 느립니다. 무거운 화물선 같습니다. 아직 우리를 못 들었습니다.'],",
 "'침로를 소리 쪽으로'": "say: () => ['부장', '소리 쪽으로 돌리시죠. 천천히 다가가면 됩니다.'],",
 "'반속 전진'": "say: () => ['기관장', '반속이요? 전지는 넉넉합니다. 조용히 밀겠습니다.'],",
 "'다가간다'": "say: g => ['청음수', rangeTo(g) > 2600 ? '소리가 조금씩 커집니다…' : '가깝습니다. 스크루가 철썩거리는 게 다 들립니다.'],",
 "'잠망경 심도로'": "say: () => ['부장', '올라가겠습니다. 다들 숨소리도 줄이고.'],",
 "'잠망경 올림'": "say: () => ['부장', '잠망경은 잠깐만 올립니다. 오래 두면 물자국이 남습니다.'],",
 "'배를 찾는다'": "say: () => ['부장', '회색 칠한 화물선입니다. 갑판에 짐이 산더미 — 보급선이군요.'],",
 "'관측 기록'": "say: () => ['부장', '방위, 거리 받아 적겠습니다.'],",
 "'한 번 더 본다'": "say: () => ['부장', '서두르지 마십시오. 한 번 더 보면 맞습니다. 처음엔 다들 이걸 못 참습니다.'],",
 "'공격 탭'": "say: () => ['부장', '해법 나왔습니다. 침로·속력, 계산판에 걸었습니다.'],",
 "'발사관'": "say: () => ['어뢰병', '관 전부 장전돼 있습니다. 어느 관이든 명령만 주십시오!'],",
 "'발사'": "say: () => ['부장', '……함장님 명령입니다.'],",
 "'어뢰 주행'": "say: g => sunk(g) ? ['견시', '명중! 불기둥이 하늘까지 — 탄약을 실었나 봅니다!'] : ['청음수', '어뢰 달립니다… 곧게 갑니다…'],",
 "'잠망경 내림'": "say: () => ['통신사', '상선이 조난 신호를 칩니다! 근처에 구축함이 있으면 달려올 겁니다.'],",
 "'깊이 잠항'": "say: () => ['부장', '약층 밑으로 숨겠습니다. 위에서는 물이 거울처럼 소리를 튕겨 냅니다.'],",
 "'조용히 빠진다'": "say: g => ['청음수', g.boat.depth > 45 ? '멀리서 고속 스크루… 구축함입니다. 우리 쪽은 아닙니다.' : '침몰음이 들립니다. 쇠가 꺾이는 소리…'],",
}
for k,v in says.items():
    key="t: "+k+","
    assert s.count(key)==1,(k,s.count(key))
    s=s.replace(key, key+" "+v)
# render the crew line above the instruction
rep("'</span></div><h4>' + st.t + '</h4><p>' + (g ? st.text(g) : '') + '</p>' +",
    "'</span></div><h4>' + st.t + '</h4>' + (st.say && g ? (function () { const q = st.say(g); return q ? '<div class=\"say\"><span>' + q[0] + '</span>' + q[1] + '</div>' : ''; })() : '') + '<p>' + (g ? st.text(g) : '') + '</p>' +")
rep("#btnTrainSortie small{display:block;font-size:10.5px;color:var(--dim);font-weight:400;margin-top:2px}'",
    "#btnTrainSortie small{display:block;font-size:10.5px;color:var(--dim);font-weight:400;margin-top:2px}' +\n        '#epTutCard .say{margin:3px 0 6px;padding:5px 9px;border-left:2px solid #4d6878;background:rgba(120,150,170,.08);border-radius:0 6px 6px 0;color:#d9e3e8;font-size:12.5px;line-height:1.45}' +\n        '#epTutCard .say span{display:block;color:#9fc4d8;font-size:10.5px;letter-spacing:.08em;margin-bottom:1px}'")
# ── homecoming
a=s.index("    await sa.play('in', { boatId: 'TYPE_VIIC', pennants: 1, dur: 15,")
b=s.index("      ] });\n    final();",a)
s=s[:a]+"""    await sa.play('in', { boatId: 'TYPE_VIIC', pennants: 1, dur: 21, wx: { night: 0.42, sea: 1.5, vis: 0.95, id: 'clear' },
      cap: '<div style="font:600 15px system-ui;letter-spacing:.14em;margin-bottom:5px">귀 항</div>로리앙 · 훈련 출항 · 격침 1척 · ' + tons.toLocaleString() + '톤',
      lines: [
        { at: 0.8, who: '부장', text: '잠망경에 깃발 한 장 — ' + tons.toLocaleString() + '톤. 탄약을 실은 보급선이었습니다.' },
        { at: 4.6, who: '기관장', text: '명령을 어긴 함장은 처음 봅니다. ……그래도, 잘하셨습니다.' },
        { at: 8.4, who: '갑판장', text: '부두에 군악대가 나와 있습니다. 수군대던 사람들이 손을 흔듭니다.', snd: 'portbell' },
        { at: 12.2, who: '전대장', text: '「교전은 피하라」 했더니 격침을 들고 왔군. 이번엔 훈장이다. 다음엔 명령도 지키게.' },
        { at: 16.6, who: '', text: '신참 함장이 영웅이 되어 돌아왔다. 그리고 이제, 진짜 전쟁이다.' },
"""+s[b:]
open('ep_training.js','w').write(s); print('ok')
