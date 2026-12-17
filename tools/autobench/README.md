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

v6.85.1 (p5_wake.py) — 항적 발견을 시정·밤·바다에 따라(맑은 낮 2km), 반응 5~12초, 실제 선회율로 항적과 나란히 빗기기. 발사관은 좋은 어뢰부터 장전.
216판: 승/무/패 155 / 23 / 38, 격침 152척, 명중률 42%. Mark 14 통제 실험(중앙 조준, 낮): 1km 100% · 1.8km 83% · 2.6km 23%, 밤 2.6km 100%.
