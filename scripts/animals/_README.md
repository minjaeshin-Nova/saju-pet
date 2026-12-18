# 동물 모듈

파일 하나 = 동물 하나(`rat.py`, `ox.py` …). 각 파일은 `build() -> dict[int, list[Canvas]]` 를 내보낸다(행 0·1 앞모습 8프레임, 행 2 옆모습 8프레임).
프레임 열: 0 걷기A · 1 서기 · 2 걷기B · 3 말하기(입 벌림) · 4 말하기(입 닫음) · 5 생각(눈 감음) · 6 생각(위 봄) · 7 앉기.
도구는 `make_sprite.py` 의 `Canvas`(mask_ellipse·mask_poly·mask_rect·part)·`eye`·`mouth`·`cheeks` 를 쓴다:

```python
import sys; from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from make_sprite import Canvas, eye, mouth, cheeks
```
빛은 좌상단, 바닥은 y=46(발바닥 아래 외곽선이 47). 색 키는 R(몸)·r·D·P, 배 Y·y, 포인트 M, 뿔/발굽 H·h, O 주황, W·B, I 입속, C 볼. 오행 색은 palettes.json 이 R·r·D·P·M·K 를 치환하므로 몸은 반드시 R 계열로 그린다.
