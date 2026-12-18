"""호랑이(寅). 둥근 귀, 이마·볼 줄무늬, 흰 입가와 수염, 줄무늬 꼬리."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from sprite_engine import Canvas, eye, nose, mouth, cheeks, frames8, TONES_BELLY


def draw(leg=0, bob=0, mouth_open=False, eyes="open", sit=False, side=False) -> Canvas:
    c = Canvas()
    dy = 2 if sit else 0
    fx = 3 if side else 0
    hy = 13 + dy + bob
    c.shadow(16, 30.5, 8.5, 1.6)
    # 꼬리(옆에서만, 줄무늬)
    if side:
        tail = Canvas.poly([(10, 26 + dy), (4, 24 + dy), (2, 18 + dy), (5, 18 + dy), (6, 23 + dy), (11, 25 + dy)])
        c.flat(tail, fill="R", shade="r")
        for (x, y) in [(4, 22 + dy), (5, 22 + dy), (3, 19 + dy), (4, 19 + dy)]: c.put(x, y, "D")
    # 귀(머리 뒤)
    for s in (-1, 1):
        ex = 16 + s * 7 + (fx // 2)
        c.sphere(ex, hy - 6, 3.2, 3.2)
        c.sphere(ex, hy - 6, 1.5, 1.5, tones=("C", "C", "C", "C", "C"), outline=None)
    # 발
    if sit:
        c.sphere(12, 29.5, 3.5, 1.6); c.sphere(20, 29.5, 3.5, 1.6)
    else:
        c.sphere(12 + (1 if leg > 0 else 0), 29 + (-1 if leg > 0 else 0), 3, 2)
        c.sphere(20 + (-1 if leg < 0 else 0), 29 + (-1 if leg < 0 else 0), 3, 2)
    # 몸 + 배 + 몸 줄무늬
    c.sphere(16, 24 + dy, 7, 5.5)
    c.sphere(16, 25 + dy, 4.5, 3.3, tones=TONES_BELLY, outline=None)
    for s in (-1, 1):
        for (x, y) in [(16 + s * 6, 22 + dy), (16 + s * 6, 24 + dy)]:
            if c.get(x, y) in ("R", "r", "L"): c.put(x, y, "D")
    # 머리
    c.sphere(16, hy, 10, 9)
    # 이마 줄무늬
    for (x0, x1, y) in [(15, 17, hy - 8), (14, 18, hy - 6), (15, 17, hy - 4)]:
        for x in range(x0 + fx // 2, x1 + fx // 2 + 1):
            if c.get(x, y) in ("R", "r", "L", "P"): c.put(x, y, "D")
    # 볼 줄무늬
    for s in (-1, 1):
        for (x, y) in [(16 + s * 8, hy), (16 + s * 8, hy + 2), (16 + s * 7, hy + 2)]:
            if c.get(x + fx // 2, y) in ("R", "r", "L"): c.put(x + fx // 2, y, "D")
    # 흰 입가
    c.sphere(16 + fx, hy + 4, 4.5, 2.8, tones=TONES_BELLY, outline=None)
    # 얼굴
    look = (0, -1) if eyes == "up" else (0, 0)
    eye(c, 11 + fx, hy - 3, closed=(eyes == "closed"), look=look)
    eye(c, 18 + fx, hy - 3, closed=(eyes == "closed"), look=look)
    nose(c, 15 + fx, hy + 3, k="B", w=2)
    mouth(c, 16 + fx, hy + 5, open_=mouth_open)
    for s in (-1, 1):
        c.put(16 + fx + s * 5, hy + 4, "K"); c.put(16 + fx + s * 6, hy + 5, "K")
    cheeks(c, 8 + fx, 22 + fx, hy + 2)
    return c


def build():
    return frames8(lambda **k: draw(**k), lambda **k: draw(**k))
