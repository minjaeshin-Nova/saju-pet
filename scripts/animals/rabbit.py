"""卯 토끼: 긴 귀 둘(안쪽 P), 앞니 W, 솜꼬리(H)."""
import sys; from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common6 import *  # noqa


def front(leg=0, wig=0, mouth_open=False, eyes="open", sit=False) -> Canvas:
    c = Canvas(); dy = 2 if sit else 0
    # 솜꼬리(오른쪽 뒤)
    c.part(E(35, 39 + dy, 3.5, 3), fill="H", shade="h", hi="W", shade_w=1)
    legs_front(c, leg, sit, xs=(16, 26))
    body_front(c, dy, rx=9.5, ry=8.5, belly=(6, 6, 2))
    # 긴 귀(머리 뒤에서 위로)
    for side in (-1, 1):
        ex = 24 + side * 6
        ear = E(ex + side * 1, 9.5 + dy + wig * side, 3.5, 8)
        c.part(ear, fill="R", shade="r", deep="D", hi="P", shade_w=1)
        c.part(E(ex + side * 1, 9.5 + dy + wig * side, 1.6, 6), fill="P", shade="C", hi="P", outline_on=False, shade_w=1, hi_on=False)
    head_front(c, dy, cx=24, cy=20, rx=11, ry=9)
    # 코·입·앞니
    c.put(23, 23 + dy, "C"); c.put(24, 23 + dy, "C"); c.put(23, 24 + dy, "C"); c.put(24, 24 + dy, "C")
    line(c, 24, 25 + dy, 24, 26 + dy, "K")
    if mouth_open:
        mouth(c, 21, 27, 27 + dy, open_=True, depth=1)
    else:
        line(c, 21, 27 + dy, 23, 27 + dy, "K"); line(c, 25, 27 + dy, 27, 27 + dy, "K")
        c.put(23, 28 + dy, "W"); c.put(24, 28 + dy, "W"); c.put(23, 29 + dy, "W"); c.put(24, 29 + dy, "W")
        c.put(22, 28 + dy, "K"); c.put(25, 28 + dy, "K"); c.put(23, 30 + dy, "K"); c.put(24, 30 + dy, "K")
    eyes_front(c, dy, eyes, lx=17, rx=28, y=16)
    cheeks(c, 15, 31, 22 + dy)
    return c


def side(leg=0, wig=0, mouth_open=False, eyes="open", sit=False) -> Canvas:
    c = Canvas(); dy = 2 if sit else 0
    c.part(E(11, 36 + dy, 3.5, 3), fill="H", shade="h", hi="W", shade_w=1)  # 솜꼬리
    if not sit: legs_side_back(c, leg, x=15)
    body_side(c, dy, cx=22, cy=35, rx=11, ry=8.5, belly=(26, 38, 7, 5))
    legs_side_front(c, leg, sit, x=26)
    # 귀 둘(뒤로 눕힘)
    for i, (ox, oy) in enumerate(((0, 0), (3, 2))):
        ear = P([(29 + ox, 12 + dy + oy), (14 + ox, 5 + dy + oy + wig), (13 + ox, 8 + dy + oy + wig), (27 + ox, 16 + dy + oy)])
        c.part(ear, fill="R" if i else "r", shade="r" if i else "D", deep="D", hi="P", shade_w=1)
        inner = P([(27 + ox, 12 + dy + oy), (16 + ox, 6 + dy + oy + wig), (16 + ox, 8 + dy + oy + wig), (26 + ox, 14 + dy + oy)])
        c.part(inner, fill="P", shade="C", hi="P", outline_on=False, shade_w=1, hi_on=False)
    head_side(c, dy, cx=31, cy=19, rx=10, ry=9, extra=E(38, 22 + dy, 5.5, 4))
    c.put(43, 21 + dy, "C"); c.put(42, 21 + dy, "C"); c.put(43, 22 + dy, "C")
    eye_side(c, dy, eyes, x=33, y=14)
    cheeks(c, 29, 29, 22 + dy)
    if mouth_open: mouth(c, 37, 43, 25 + dy, open_=True, depth=2)
    else:
        line(c, 39, 25 + dy, 43, 25 + dy, "K")
        c.put(41, 26 + dy, "W"); c.put(42, 26 + dy, "W"); c.put(41, 27 + dy, "W"); c.put(42, 27 + dy, "W")
        c.put(40, 26 + dy, "K"); c.put(43, 26 + dy, "K"); c.put(41, 28 + dy, "K"); c.put(42, 28 + dy, "K")
    return c


def build():
    return frames(front, side)
