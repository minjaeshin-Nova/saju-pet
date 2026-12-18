"""말(午). 갈기, 세로로 긴 얼굴과 주둥이, 뾰족 귀, 발굽, 흐르는 꼬리."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from sprite_engine import Canvas, eye, mouth, cheeks, frames8, TONES_BELLY


def draw(leg=0, bob=0, mouth_open=False, eyes="open", sit=False, side=False) -> Canvas:
    c = Canvas()
    dy = 2 if sit else 0
    fx = 3 if side else 0
    hy = 13 + dy + bob
    c.shadow(16, 30.5, 8.5, 1.6)
    # 꼬리(옆에서만, 흐르는 갈기색)
    if side:
        c.flat(Canvas.poly([(10, 23 + dy), (5, 21 + dy), (2, 25 + dy), (3, 29 + dy), (6, 27 + dy), (10, 26 + dy)]), fill="r", shade="D")
    # 발 + 발굽
    if sit:
        c.sphere(12, 29.5, 3.5, 1.6); c.sphere(20, 29.5, 3.5, 1.6)
        for x in range(9, 24):
            if c.get(x, 30) in ("R", "r", "L", "D"): c.put(x, 30, "h")
    else:
        fl = (12 + (1 if leg > 0 else 0), 29 + (-1 if leg > 0 else 0)); fr = (20 + (-1 if leg < 0 else 0), 29 + (-1 if leg < 0 else 0))
        for (x, y) in (fl, fr):
            c.sphere(x, y, 3, 2)
            for i in range(-2, 3):
                if c.get(x + i, y + 1) in ("R", "r", "L", "D"): c.put(x + i, y + 1, "h")
    # 몸
    c.sphere(16, 24 + dy, 6.5, 5.5)
    c.sphere(16, 25 + dy, 4, 3.3, tones=TONES_BELLY, outline=None)
    # 머리(세로로 긴 타원)
    c.sphere(16, hy, 8.5, 10)
    # 갈기(머리 위~뒤)
    mane = Canvas.poly([(9 + fx // 2, hy - 6), (12 + fx // 2, hy - 9), (16 + fx // 2, hy - 10), (20 + fx // 2, hy - 9), (23 + fx // 2, hy - 6), (20 + fx // 2, hy - 8), (16 + fx // 2, hy - 9), (12 + fx // 2, hy - 8)])
    c.flat(mane, fill="r", shade="D")
    # 귀(뾰족, 갈기 바깥)
    for s in (-1, 1):
        ex = 16 + s * 8 + (fx // 2)
        c.flat(Canvas.poly([(ex - 2, hy - 6), (ex + s, hy - 9), (ex + 2, hy - 6)]), fill="R", shade="r")
        c.put(ex, hy - 8, "C")
    # 주둥이
    c.sphere(16 + fx, hy + 5, 4.5, 3.4, tones=TONES_BELLY, outline=None)
    c.put(14 + fx, hy + 5, "B"); c.put(18 + fx, hy + 5, "B")
    # 얼굴
    look = (0, -1) if eyes == "up" else (0, 0)
    eye(c, 11 + fx, hy - 3, closed=(eyes == "closed"), look=look)
    eye(c, 18 + fx, hy - 3, closed=(eyes == "closed"), look=look)
    if mouth_open:
        mouth(c, 16 + fx, hy + 7, open_=True, w=3)
    else:
        c.put(15 + fx, hy + 7, "y"); c.put(16 + fx, hy + 7, "y"); c.put(17 + fx, hy + 7, "y")
    cheeks(c, 8 + fx, 22 + fx, hy + 2)
    return c


def build():
    return frames8(lambda **k: draw(**k), lambda **k: draw(**k))
