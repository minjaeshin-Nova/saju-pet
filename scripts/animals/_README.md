# 동물 모듈

파일 하나 = 동물 하나(`rat.py`, `ox.py` …). 각 파일은 `build() -> dict[int, list[Canvas]]` 를 내보낸다(행 0·1 앞모습 8프레임, 행 2 옆모습 8프레임).
프레임 열: 0 걷기A · 1 서기 · 2 걷기B · 3 말하기(입 벌림) · 4 말하기(입 닫음) · 5 생각(눈 감음) · 6 생각(위 봄) · 7 앉기.
도구는 `sprite_engine.py` 의 `Canvas`(ellipse·poly·rect·sphere·flat·shadow)·`eye`·`nose`·`mouth`·`cheeks`·`frames8` 를 쓴다(32×32, 구 조명). dragon.py·rabbit.py 가 기준:

```python
import sys; from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from sprite_engine import Canvas, eye, nose, mouth, cheeks, frames8, TONES_BELLY, TONES_H
```
빛은 좌상단, 바닥은 y=31 안쪽(발 y=29, 그림자 y=30.5). 몸은 sphere 기본 톤(P L R r D), 배·얼굴판은 TONES_BELLY, 뿔·발굽·털은 TONES_H, 귀 안·코·볼은 C. 오행 색은 palettes.json 이 K·P·L·R·r·D(와 Q·Y·y 일부)를 치환하므로 몸은 반드시 기본 톤으로 그린다.
