"""丑 소: 좌우 뿔(H), 큰 노란 주둥이에 콧구멍 둘, 옆으로 난 귀, 술 달린 꼬리, 발굽."""
import sys; from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common6 import *  # noqa


def front(leg=0, wig=0, mouth_open=False, eyes="open", sit=False) -> Canvas:
    c = Canvas(); dy = 2 if sit else 0
    # 꼬리(오른쪽 아래, 술 M)
    line(c, 33, 38 + dy, 40, 42 + dy + wig, "K", 3); line(c, 33, 38 + dy, 40, 42 + dy + wig, "r", 1)
    c.part(E(41.5, 43.5 + dy + wig, 3, 2.5), fill="M", shade="D", hi="r", shade_w=1)
    legs_front(c, leg, sit, xs=(14, 28), hoof="H")
    body_front(c, dy, rx=11, ry=9, belly=(7, 6.5, 2))
    # 뿔(머리 뒤에서 위로 휘어짐)
    for side in (-1, 1):
        hx = 24 + side * 9
        horn = P([(hx - 3, 10 + dy), (hx + side * 6, 6 + dy), (hx + side * 7, 2 + dy), (hx + side * 4, 4 + dy), (hx + side * 1, 7 + dy), (hx + 3, 10 + dy)])
        c.part(horn, fill="H", shade="h", hi="W", shade_w=1)
    # 귀(옆으로)
    for side in (-1, 1):
        c.part(E(24 + side * 13, 15 + dy + wig * side, 3.5, 2.5), fill="R", shade="r", hi="P", shade_w=1)
        c.part(E(24 + side * 13, 15 + dy + wig * side, 2, 1.2), fill="P", shade="P", hi="P", outline_on=False, shade_on=False, hi_on=False)
    head_front(c, dy, cx=24, cy=17, rx=11.5, ry=10)
    # 주둥이(노랑, 크게) + 콧구멍
    c.part(E(24, 23 + dy, 8, 4.5), fill="Y", shade="y", hi="W", shade_w=1)
    for x in (21, 27):
        c.put(x, 22 + dy, "K"); c.put(x + 1, 22 + dy, "K"); c.put(x, 23 + dy, "K"); c.put(x + 1, 23 + dy, "K")
    eyes_front(c, dy, eyes, lx=17, rx=28, y=12)
    cheeks(c, 14, 32, 18 + dy)
    if mouth_open: mouth(c, 21, 27, 26 + dy, open_=True, depth=2)
    else: line(c, 22, 26 + dy, 26, 26 + dy, "y")
    return c


def side(leg=0, wig=0, mouth_open=False, eyes="open", sit=False) -> Canvas:
    c = Canvas(); dy = 2 if sit else 0
    # 꼬리(뒤로 늘어짐, 술)
    line(c, 12, 32 + dy, 7, 41 + dy + wig, "K", 3); line(c, 12, 32 + dy, 7, 41 + dy + wig, "r", 1)
    c.part(E(6, 43 + dy + wig, 2.5, 3), fill="M", shade="D", hi="r", shade_w=1)
    if not sit: legs_side_back(c, leg, x=14, hoof="H")
    body_side(c, dy, cx=22, cy=34, rx=12.5, ry=9.5, belly=(26, 37, 8, 5.5))
    legs_side_front(c, leg, sit, x=26, hoof="H")
    # 뿔(위로)
    c.part(P([(27, 10 + dy), (31, 2 + dy), (33, 3 + dy), (31, 11 + dy)]), fill="H", shade="h", hi="W", shade_w=1)
    # 귀(뒤쪽)
    c.part(E(25, 13 + dy + wig, 3.5, 2.5), fill="R", shade="r", hi="P", shade_w=1)
    # 머리 + 큰 주둥이
    head_side(c, dy, cx=31, cy=18, rx=9.5, ry=9)
    c.part(E(40, 22 + dy, 6.5, 5), fill="Y", shade="y", hi="W", shade_w=1)
    c.put(44, 20 + dy, "K"); c.put(45, 20 + dy, "K"); c.put(44, 21 + dy, "K")
    eye_side(c, dy, eyes, x=33, y=13)
    cheeks(c, 28, 28, 21 + dy)
    if mouth_open: mouth(c, 38, 44, 25 + dy, open_=True, depth=2)
    else: line(c, 39, 25 + dy, 44, 25 + dy, "y")
    return c


def build():
    return frames(front, side)
