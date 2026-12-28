# 원본과 배포본

- `src/ETERNAL_PATROL.src.html` — **고치는 곳.** 주석(설계 이유·실측 기록)이 전부 들어 있는 원본.
- `ETERNAL_PATROL.html` (저장소 맨 위) — **배포본.** 원본의 각 `<script>` 에서 주석과 공백만 걷어 낸 사본.
  앱 내장(`app/src/main/assets/`), 앱 안 업데이트(`update.json`), 웹판이 모두 이것을 쓴다. 손으로 고치지 않는다.

만드는 법: `node tools/build_dist.js src/ETERNAL_PATROL.src.html ETERNAL_PATROL.html`
(terser 를 전역 설치: `npm i -g terser`. 이름·구조는 바꾸지 않으므로 같은 씨앗의 판이 똑같이 흘러간다.)

왜: v6.92.0 에서 파일이 16MB 를 넘어 예전 앱의 업데이트 한도(16MB)에 걸려 「업데이트 설치 실패」가 났다.
주석을 걷으면 약 1.2MB 가 줄어든다.
지금 한도는 30MB(`tools/build_dist.js` 의 `LIMIT`)다. v7.21.1 부터의 앱은 64MB 까지 연다.
