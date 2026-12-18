"""돼지(亥). 큰 들창코(콧구멍 둘), 뾰족 삼각 귀, 통통한 몸, 꼬인 꼬리."""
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
    # 꼬인 꼬리(옆)
    if side:
        c.flat({(8, 23 + dy), (7, 22 + dy), (6, 21 + dy), (6, 20 + dy), (7, 19 + dy), (8, 19 + dy), (8, 20 + dy)}, fill="r", shade="D")
    # 발
    if sit:
        c.sphere(12, 29.5, 3.5, 1.6); c.sphere(20, 29.5, 3.5, 1.6)
    else:
        c.sphere(12 + (1 if leg > 0 else 0), 29 + (-1 if leg > 0 else 0), 3, 2)
        c.sphere(20 + (-1 if leg < 0 else 0), 29 + (-1 if leg < 0 else 0), 3, 2)
    # 통통한 몸·밝은 배
    c.sphere(16, 24 + dy, 7.5, 6)
    c.sphere(16, 25.5 + dy, 5, 3.6, tones=("P", "P", "L", "L", "R"), outline=None)
    # 뾰족 귀(머리 뒤)
    c.flat(Canvas.poly([(8, hy - 4), (5, hy - 10), (13, hy - 7)]), fill="R", shade="r")
    c.flat(Canvas.poly([(8, hy - 5), (6, hy - 8.5), (11, hy - 7)]), fill="C", shade="C", outline=None)
    c.flat(Canvas.poly([(24, hy - 4), (27, hy - 10), (19, hy - 7)]), fill="R", shade="r")
    c.flat(Canvas.poly([(24, hy - 5), (26, hy - 8.5), (21, hy - 7)]), fill="C", shade="C", outline=None)
    # 머리
    c.sphere(16, hy, 10, 9)
    # 들창코
    c.sphere(16 + fx, hy + 3, 4.5, 3, tones=TONES_BELLY)
    c.put(14 + fx, hy + 3, "B"); c.put(17 + fx, hy + 3, "B")
    # 입
    if mouth_open:
        mouth(c, 16 + fx, hy + 7, open_=True)
    # 눈·볼
    look = (0, -1) if eyes == "up" else (0, 0)
    eye(c, 11 + fx, hy - 3, closed=(eyes == "closed"), look=look)
    eye(c, 18 + fx, hy - 3, closed=(eyes == "closed"), look=look)
    cheeks(c, 8 + fx, 22 + fx, hy + 1)
    return c


def build():
    return frames8(lambda **k: draw(**k), lambda **k: draw(**k))
