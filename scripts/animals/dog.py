"""개(戌). 접힌 귀, 밝은 주둥이에 까만 코와 혀, 눈썹 점, 말린 꼬리."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from sprite_engine import Canvas, eye, cheeks, frames8, TONES_BELLY

EAR = ("R", "r", "r", "D", "D")


def draw(leg=0, bob=0, mouth_open=False, eyes="open", sit=False, side=False) -> Canvas:
    c = Canvas()
    dy = 2 if sit else 0
    fx = 3 if side else 0
    hy = 13 + dy + bob
    c.shadow(16, 30.5, 8, 1.6)
    # 꼬리(옆): 위로 말림
    if side:
        for (x, y) in ((8, 24 + dy), (6, 21 + dy), (6, 18 + dy), (8, 16 + dy)):
            c.sphere(x, y, 1.7, 1.7)
    # 발
    if sit:
        c.sphere(12, 29.5, 3.5, 1.6); c.sphere(20, 29.5, 3.5, 1.6)
    else:
        c.sphere(12 + (1 if leg > 0 else 0), 29 + (-1 if leg > 0 else 0), 3, 2)
        c.sphere(20 + (-1 if leg < 0 else 0), 29 + (-1 if leg < 0 else 0), 3, 2)
    # 몸·배
    c.sphere(16, 24 + dy, 6.5, 5.5)
    c.sphere(16, 25 + dy, 4, 3.3, tones=TONES_BELLY, outline=None)
    # 접힌 귀(머리 뒤에서 옆으로 늘어짐)
    wig = bob if leg else 0
    c.sphere(6.5, hy + 1 + wig, 2.6, 5.5, tones=EAR)
    c.sphere(25.5, hy + 1 + wig, 2.6, 5.5, tones=EAR)
    # 머리
    c.sphere(16, hy, 9.5, 8.5)
    # 주둥이·코
    c.sphere(16 + fx, hy + 3, 5, 3.6, tones=TONES_BELLY, outline=None)
    for (x, y) in ((15 + fx, hy + 1), (16 + fx, hy + 1), (15 + fx, hy + 2), (16 + fx, hy + 2)): c.put(x, y, "B")
    c.put(15 + fx, hy + 1, "W")
    # 입·혀
    if mouth_open:
        for j in range(hy + 4, hy + 7):
            for x in range(14 + fx, 19 + fx): c.put(x, j, "I")
        for j in range(hy + 5, hy + 8):
            for x in range(15 + fx, 18 + fx): c.put(x, j, "C")
    else:
        c.put(14 + fx, hy + 4, "B"); c.put(17 + fx, hy + 4, "B"); c.put(15 + fx, hy + 5, "B"); c.put(16 + fx, hy + 5, "B")
        c.put(15 + fx, hy + 6, "C"); c.put(16 + fx, hy + 6, "C")
    # 눈썹 점·눈·볼
    c.put(11 + fx, hy - 5, "D"); c.put(12 + fx, hy - 5, "D"); c.put(19 + fx, hy - 5, "D"); c.put(20 + fx, hy - 5, "D")
    look = (0, -1) if eyes == "up" else (0, 0)
    eye(c, 11 + fx, hy - 3, closed=(eyes == "closed"), look=look)
    eye(c, 18 + fx, hy - 3, closed=(eyes == "closed"), look=look)
    cheeks(c, 8 + fx, 22 + fx, hy + 1)
    return c


def build():
    return frames8(lambda **k: draw(**k), lambda **k: draw(**k))
