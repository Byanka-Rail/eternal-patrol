# 자동전투 벤치 (v6.85)

화면 없이 빠른 전투 216판을 자동임무로 끝까지 돌려 승패·격침·명중률·사망 원인을 잰다.

    NODE_PATH=$(npm root -g) node bench.js /절대경로/ETERNAL_PATROL.html out.json base_cases.json
    node sum.js out.json        # 시나리오×난이도 표
    node bytype.js out.json     # 어뢰 종류별 명중
    node trace.js <html> '{"scn":"CONVOY","diff":"NORMAL","seed":3470}' 15   # 한 판 추적
    node asw.js   <html> '{"scn":"CONVOY","diff":"HARD","seed":3200}'        # 폭뢰·헤지호그 한 발씩
    node wake_exp.js <html> 2037 cfg.json                                    # 증기어뢰 통제 실험

p1~p4_*.py 는 v6.84.6 → v6.85.0 에 들어간 수정(재현용).

| | v6.84.6 | v6.85.0 |
|---|---|---|
| 승/무/패 (216판) | 86 / 35 / 95 | 135 / 41 / 40 |
| 격침 | 93척 | 126척 |
| 어뢰 명중률 | 24% | 35% |
| 물 위에서 포격에 격침 | 51 | 0 |
