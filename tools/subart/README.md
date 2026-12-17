# 잠수함 그림 (v6.76)

함 상태 측면도와 출항·귀항 장면의 잠수함 그림을 만드는 Blender 스크립트입니다.
세 척(Type VIIC 1943 · Gato급 1943 · I-15/B1형 1942)을 실제 치수와 도면 비례로 직접 모델링했습니다 — 외부 모델을 쓰지 않았습니다.

```
pip install bpy scipy        # Blender를 파이썬 모듈로
python3 boats.py VIIC both out 64     # VIIC | GATO | I15, side | quarter | both, 샘플 수
```

`side` 는 정측면 직교 렌더(1600px), `quarter` 는 물 아래를 잘라 낸 3/4 시점입니다.
게임에는 WebP로 줄여 `ep-v676-subart-data` 블록에 넣습니다.
