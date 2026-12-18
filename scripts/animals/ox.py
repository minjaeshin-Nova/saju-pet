"""소(丑). 좌우로 휜 뿔, 옆으로 처진 귀, 큰 주둥이에 콧구멍 둘, 발굽, 술 꼬리."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from sprite_engine import Canvas, eye, nose, mouth, cheeks, frames8, TONES_BELLY, TONES_H


def draw(leg=0, bob=0, mouth_open=False, eyes="open", sit=False, side=False) -> Canvas:
    c = Canvas()
    dy = 2 if sit else 0
    fx = 3 if side else 0
    hy = 13 + dy + bob
    c.shadow(16, 30.5, 8.5, 1.6)
    # 꼬리(옆에서만, 끝에 술)
    if side:
        c.flat(Canvas.poly([(10, 24 + dy), (6, 22 + dy), (4, 18 + dy), (6, 18 + dy), (8, 22 + dy), (11, 23 + dy)]), fill="R", shade="r")
        c.sphere(4.5, 17.5 + dy, 2, 2, tones=("r", "r", "D", "D", "D"))
    # 뿔(머리 뒤)
    for s in (-1, 1):
        hx = 16 + s * 7 + (fx // 2)
        c.flat(Canvas.poly([(hx, hy - 5), (hx + s * 4, hy - 9), (hx + s * 5, hy - 7), (hx + s * 2, hy - 3)]), fill="H", shade="h")
    # 귀(옆으로 처짐, 머리 뒤)
    for s in (-1, 1):
        c.sphere(16 + s * 9 + (fx // 2), hy - 1, 3, 1.8)
    # 발 + 발굽
    if sit:
        c.sphere(12, 29.5, 3.5, 1.6); c.sphere(20, 29.5, 3.5, 1.6)
        for x in range(9, 24): c.put(x, 30, "h") if c.get(x, 30) in ("R", "r", "L", "D") else None
    else:
        fl = (12 + (1 if leg > 0 else 0), 29 + (-1 if leg > 0 else 0)); fr = (20 + (-1 if leg < 0 else 0), 29 + (-1 if leg < 0 else 0))
        for (x, y) in (fl, fr):
            c.sphere(x, y, 3, 2)
            for i in range(-2, 3):
                if c.get(x + i, y + 1) in ("R", "r", "L", "D"): c.put(x + i, y + 1, "h")
    # 몸
    c.sphere(16, 24 + dy, 7, 5.5)
    c.sphere(16, 25 + dy, 4.5, 3.3, tones=TONES_BELLY, outline=None)
    # 머리
    c.sphere(16, hy, 9.5, 8.5)
    # 큰 주둥이
    c.sphere(16 + fx, hy + 4, 5.5, 3.3, tones=TONES_BELLY, outline=None)
    c.put(14 + fx, hy + 4, "B"); c.put(18 + fx, hy + 4, "B")
    # 얼굴
    look = (0, -1) if eyes == "up" else (0, 0)
    eye(c, 11 + fx, hy - 4, closed=(eyes == "closed"), look=look)
    eye(c, 18 + fx, hy - 4, closed=(eyes == "closed"), look=look)
    if mouth_open:
        mouth(c, 16 + fx, hy + 6, open_=True, w=3)
    else:
        c.put(15 + fx, hy + 6, "y"); c.put(16 + fx, hy + 6, "y"); c.put(17 + fx, hy + 6, "y")
    cheeks(c, 8 + fx, 22 + fx, hy + 1)
    return c


def build():
    return frames8(lambda **k: draw(**k), lambda **k: draw(**k))
