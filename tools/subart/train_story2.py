s=open('ep_training.js').read()
def rep(a,b):
    global s
    assert s.count(a)==1,(a[:70],s.count(a)); s=s.replace(a,b)
# title card
a=s.index("    await sa.play('out', { boatId: 'TYPE_VIIC', pennants: 0, dur: 7, hold: true,")
b=s.index("    await sa.play('out', { boatId: 'TYPE_VIIC', pennants: 0, dur: 31,",a)
s=s[:a]+"""    await sa.play('out', { boatId: 'TYPE_VIIC', pennants: 0, dur: 7, hold: true,
      cap: '<div style="font:600 15px system-ui;letter-spacing:.14em;margin-bottom:5px">훈 련 출 항</div>로리앙 앞바다 · 신참 함장의 첫 훈련 · Type VIIC' });
"""+s[b:]
# voyage: a training run, something real turns up, should we or shouldn't we — "let's try"
a=s.index("    await sa.play('out', { boatId: 'TYPE_VIIC', pennants: 0, dur: 31,")
b=s.index("      ] });\n    startBattle();",a)
s=s[:a]+"""    await sa.play('out', { boatId: 'TYPE_VIIC', pennants: 0, dur: 35, hold: true, wx: { night: 0.3, sea: 2, vis: 0.8, id: 'haze' }, cap: '',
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
"""+s[b:]
rep("\"'발사'\": \"\"","\"'발사'\": \"\"") if False else None
rep("say: () => ['부장', '……함장님 명령입니다.'],","say: () => ['부장', '이번엔 연습탄이 아닙니다. ……함장님 명령입니다.'],")
rep("say: () => ['청음수', '스크루 하나, 느립니다. 무거운 화물선 같습니다. 아직 우리를 못 들었습니다.'],","say: () => ['청음수', '스크루 하나, 느립니다. 무거운 화물선 같습니다. 훈련 표적선 소리하고는 다릅니다.'],")
rep("say: () => ['부장', '서두르지 마십시오. 한 번 더 보면 맞습니다. 처음엔 다들 이걸 못 참습니다.'],","say: () => ['부장', '서두르지 마십시오. 훈련 때처럼 한 번 더 보면 맞습니다. 처음엔 다들 이걸 못 참습니다.'],")
# homecoming
a=s.index("      lines: [\n        { at: 0.8, who: '부장', text: '잠망경에 깃발 한 장")
b=s.index("      ] });\n    final();",a)
s=s[:a]+"""      lines: [
        { at: 0.8, who: '부장', text: '훈련 나갔다가 깃발 한 장 — ' + tons.toLocaleString() + '톤. 탄약을 실은 보급선이었습니다.' },
        { at: 4.6, who: '기관장', text: '연습 어뢰는 쏘지도 않고 그대로 가져왔습니다.' },
        { at: 8.4, who: '갑판장', text: '부두에 군악대가 나와 있습니다. 훈련 나간 배를 마중 나온 건 처음 봅니다.', snd: 'portbell' },
        { at: 12.2, who: '전대장', text: '연습 어뢰 한 발 쏘고 오랬더니 진짜를 쏘고 왔군. 이번엔 훈장이다. 다음엔 보고부터 하게.' },
        { at: 16.6, who: '', text: '훈련 나간 신참 함장이 영웅이 되어 돌아왔다. 그리고 이제, 진짜 전쟁이다.' },
"""+s[b:]
rep("    b.innerHTML = '훈련 출항 — 신참 함장의 첫 초계<small>출항 · 항해 · 우연한 교전 · 귀항 · 최소한의 전투법 · 5분</small>';",
    "    b.innerHTML = '훈련 출항 — 신참 함장, 뜻밖의 적<small>훈련 · 진짜 상선 · 할까 말까 · 공격 · 귀항 · 최소한의 전투법 · 5분</small>';")
s=s.replace("<div style=\"font:600 15px system-ui;letter-spacing:.14em;margin-bottom:5px\">귀 항</div>로리앙 · 훈련 출항 · 격침 1척","<div style=\"font:600 15px system-ui;letter-spacing:.14em;margin-bottom:5px\">귀 항</div>로리앙 · 훈련 출항 · 뜻밖의 격침 1척")
open('ep_training.js','w').write(s); print('ok')
