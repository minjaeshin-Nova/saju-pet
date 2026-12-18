"""닭(酉). 빨간 볏·턱볏, 주황 부리, 날개, 뒤로 솟은 꼬리깃, 가는 다리와 발가락."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from sprite_engine import Canvas, eye, cheeks, frames8, TONES_BELLY

COMB = ("C", "C", "C", "C", "C")
TAIL = ("L", "R", "r", "D", "D")


def draw(leg=0, bob=0, mouth_open=False, eyes="open", sit=False, side=False) -> Canvas:
    c = Canvas()
    dy = 2 if sit else 0
    fx = 3 if side else 0
    hy = 13 + dy + bob
    c.shadow(16, 30.5, 8, 1.6)
    # 꼬리깃(뒤)
    if side:
        for (x, y) in ((7, 21 + dy), (5, 18 + dy), (8, 16 + dy)):
            c.sphere(x, y, 2.4, 2.4, tones=TAIL)
    else:
        c.sphere(8, 19 + dy, 2.4, 2.4, tones=TAIL); c.sphere(24, 19 + dy, 2.4, 2.4, tones=TAIL)
    # 다리·발가락
    if not sit:
        for (x, d) in ((12, 1 if leg > 0 else 0), (19, 1 if leg < 0 else 0)):
            c.flat(Canvas.rect(x, 26 - d, x + 1, 29 - d), fill="O", shade="y")
            c.flat(Canvas.rect(x - 2, 30 - d, x + 3, 30 - d), fill="O", shade="y", outline=None)
    # 몸·배
    c.sphere(16, 23 + dy, 7, 6)
    c.sphere(16, 24.5 + dy, 4.5, 3.8, tones=TONES_BELLY, outline=None)
    # 날개
    c.flat(Canvas.poly([(9, 20 + dy), (12, 20 + dy), (13, 27 + dy), (9, 26 + dy)]), fill="r", shade="D")
    if not side:
        c.flat(Canvas.poly([(20, 20 + dy), (23, 20 + dy), (23, 26 + dy), (19, 27 + dy)]), fill="r", shade="D")
    # 머리
    c.sphere(16, hy, 9.5, 8.5)
    # 볏
    c.sphere(13 + fx // 2, hy - 7, 2, 2.2, tones=COMB); c.sphere(16 + fx // 2, hy - 8, 2.2, 2.4, tones=COMB); c.sphere(19 + fx // 2, hy - 7, 2, 2.2, tones=COMB)
    # 턱볏
    c.sphere(16 + fx, hy + 7, 1.6, 2, tones=COMB)
    # 부리
    if mouth_open:
        c.flat(Canvas.poly([(14 + fx, hy + 1), (20 + fx, hy + 1), (17 + fx, hy + 3)]), fill="O", shade="y")
        c.flat(Canvas.poly([(15 + fx, hy + 4), (19 + fx, hy + 4), (17 + fx, hy + 6)]), fill="O", shade="y")
        c.put(16 + fx, hy + 3, "I"); c.put(17 + fx, hy + 3, "I"); c.put(18 + fx, hy + 3, "I")
    else:
        c.flat(Canvas.poly([(14 + fx, hy + 2), (20 + fx, hy + 2), (17 + fx, hy + 5)]), fill="O", shade="y")
    # 눈·볼
    look = (0, -1) if eyes == "up" else (0, 0)
    eye(c, 11 + fx, hy - 3, closed=(eyes == "closed"), look=look)
    eye(c, 18 + fx, hy - 3, closed=(eyes == "closed"), look=look)
    cheeks(c, 8 + fx, 22 + fx, hy + 1)
    return c


def build():
    return frames8(lambda **k: draw(**k), lambda **k: draw(**k))
