"""용(辰). 큰 둥근 머리 + 작은 몸, 뿔 둘, 작은 박쥐 날개, 화살촉 꼬리."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from sprite_engine import Canvas, eye, nose, mouth, cheeks, frames8, TONES_BELLY, TONES_H


def draw(leg=0, bob=0, mouth_open=False, eyes="open", sit=False, side=False) -> Canvas:
    c = Canvas()
    dy = 2 if sit else 0          # 앉기: 전체 2px 내려앉음
    fx = 3 if side else 0         # 옆(3/4): 얼굴 요소를 오른쪽으로
    hy = 12 + dy + bob            # 머리 중심 y
    c.shadow(16, 30.5, 8.5, 1.6)
    # 꼬리(뒤, 오른쪽 아래)
    tail = Canvas.poly([(20, 26 + dy), (27, 23 + dy), (30, 19 + dy), (29, 24 + dy), (24, 28 + dy)])
    c.flat(tail, fill="r", shade="D")
    c.flat(Canvas.poly([(28, 20 + dy), (31, 16 + dy), (31, 21 + dy)]), fill="O", shade="y", outline="K")
    # 날개(뒤, 양옆)
    for s in (-1, 1):
        if side and s == 1: continue
        bx = 16 + s * 7
        w = Canvas.poly([(bx, 21 + dy), (bx + s * 6, 15 + dy + (bob if leg else 0)), (bx + s * 8, 20 + dy), (bx + s * 6, 21 + dy), (bx + s * 7, 25 + dy), (bx + s * 2, 25 + dy)])
        c.flat(w, fill="r", shade="D")
    # 발
    if sit:
        c.sphere(12, 29.5, 3.5, 1.6); c.sphere(20, 29.5, 3.5, 1.6)
    else:
        c.sphere(12 + (1 if leg > 0 else 0), 29 + (-1 if leg > 0 else 0), 3, 2)
        c.sphere(20 + (-1 if leg < 0 else 0), 29 + (-1 if leg < 0 else 0), 3, 2)
    # 몸
    c.sphere(16, 23 + dy, 7, 6)
    c.sphere(16, 24.5 + dy, 4.5, 3.8, tones=TONES_BELLY, outline=None)
    # 머리
    c.sphere(16, hy, 10.5, 9.5)
    # 뿔
    for s in (-1, 1):
        hx = 16 + s * 6 + (fx // 2)
        c.flat(Canvas.poly([(hx - 2, hy - 7), (hx + s * 1, hy - 12), (hx + 2, hy - 7)]), fill="H", shade="h")
    # 얼굴
    look = (0, -1) if eyes == "up" else (0, 0)
    eye(c, 11 + fx, hy - 2, closed=(eyes == "closed"), look=look)
    eye(c, 18 + fx, hy - 2, closed=(eyes == "closed"), look=look)
    nose(c, 15 + fx, hy + 3, k="D", w=1); nose(c, 17 + fx, hy + 3, k="D", w=1)
    mouth(c, 16 + fx, hy + 5, open_=mouth_open)
    cheeks(c, 8 + fx, 22 + fx, hy + 2)
    return c


def build():
    return frames8(lambda **k: draw(**k), lambda **k: draw(**k))
