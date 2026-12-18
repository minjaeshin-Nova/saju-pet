"""쥐(子). 큰 둥근 귀(안쪽 분홍), 아래로 뾰족한 주둥이와 분홍 코, 수염, 가늘고 긴 꼬리."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from sprite_engine import Canvas, eye, nose, mouth, cheeks, frames8, TONES_BELLY


def draw(leg=0, bob=0, mouth_open=False, eyes="open", sit=False, side=False) -> Canvas:
    c = Canvas()
    dy = 2 if sit else 0
    fx = 3 if side else 0
    hy = 13 + dy + bob
    c.shadow(16, 30.5, 8, 1.6)
    # 꼬리
    if side:
        c.flat(Canvas.poly([(10, 27 + dy), (5, 25 + dy), (2, 20 + dy), (4, 20 + dy), (6, 24 + dy), (11, 26 + dy)]), fill="C", shade="r")
    else:
        c.flat(Canvas.poly([(21, 28 + dy), (26, 27 + dy), (28, 23 + dy), (27, 27 + dy), (23, 29 + dy)]), fill="C", shade="r")
    # 귀(머리 뒤)
    for s in (-1, 1):
        ex = 16 + s * 7 + (fx // 2)
        wig = bob if leg else 0
        c.sphere(ex, hy - 5 + wig, 4.2, 4.2)
        c.sphere(ex, hy - 5 + wig, 2.2, 2.2, tones=("C", "C", "C", "C", "C"), outline=None)
    # 발
    if sit:
        c.sphere(12, 29.5, 3.5, 1.6); c.sphere(20, 29.5, 3.5, 1.6)
    else:
        c.sphere(12 + (1 if leg > 0 else 0), 29 + (-1 if leg > 0 else 0), 3, 2)
        c.sphere(20 + (-1 if leg < 0 else 0), 29 + (-1 if leg < 0 else 0), 3, 2)
    # 몸
    c.sphere(16, 24 + dy, 6.5, 5.5)
    c.sphere(16, 25 + dy, 4, 3.3, tones=TONES_BELLY, outline=None)
    # 머리
    c.sphere(16, hy, 9.5, 8.5)
    # 주둥이(작고 밝게) + 분홍 코
    c.sphere(16 + fx, hy + 4, 3.5, 2.6, tones=TONES_BELLY, outline=None)
    # 얼굴
    look = (0, -1) if eyes == "up" else (0, 0)
    eye(c, 11 + fx, hy - 3, closed=(eyes == "closed"), look=look)
    eye(c, 18 + fx, hy - 3, closed=(eyes == "closed"), look=look)
    nose(c, 15 + fx, hy + 3, k="C", w=2)
    if mouth_open:
        mouth(c, 16 + fx, hy + 5, open_=True, w=3)
    else:
        c.put(15 + fx, hy + 5, "B"); c.put(17 + fx, hy + 5, "B")
    # 수염
    for s in (-1, 1):
        for i in range(3):
            c.put(16 + fx + s * (4 + i), hy + 3 + (i // 2), "K")
            c.put(16 + fx + s * (4 + i), hy + 5 + (i // 2), "K")
    cheeks(c, 8 + fx, 22 + fx, hy + 1)
    return c


def build():
    return frames8(lambda **k: draw(**k), lambda **k: draw(**k))
