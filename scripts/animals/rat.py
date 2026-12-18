"""子 쥐: 큰 둥근 귀(안쪽 P), 뾰족 주둥이, 수염, 가늘고 긴 꼬리."""
import sys; from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common6 import *  # noqa


def front(leg=0, wig=0, mouth_open=False, eyes="open", sit=False) -> Canvas:
    c = Canvas(); dy = 2 if sit else 0
    # 꼬리: 몸 오른쪽 아래에서 길게 나와 위로 말림
    line(c, 31, 41 + dy, 40, 42 + dy, "K", 3); line(c, 31, 41 + dy, 40, 42 + dy, "r", 1)
    line(c, 40, 42 + dy, 45, 36 + dy + wig, "K", 3); line(c, 40, 42 + dy, 45, 36 + dy + wig, "r", 1)
    c.put(46, 33 + dy + wig, "K"); c.put(45, 34 + dy + wig, "r"); c.put(46, 34 + dy + wig, "K")
    legs_front(c, leg, sit, xs=(16, 26), claws=True)
    body_front(c, dy, rx=9, ry=8.5, belly=(6, 6, 2))
    # 귀(머리 뒤)
    for side in (-1, 1):
        ex = 24 + side * 10
        c.part(E(ex, 9 + dy + wig * side, 5.5, 5.5), fill="R", shade="r", deep="D", hi="P", shade_w=2)
        c.part(E(ex, 9.5 + dy + wig * side, 3, 3), fill="P", shade="C", hi="P", outline_on=False, shade_w=1, hi_on=False)
    # 머리: 둥근 머리 + 아래로 뾰족한 주둥이
    snout = P([(17, 20 + dy), (31, 20 + dy), (24, 28 + dy)])
    head_front(c, dy, cx=24, cy=17, rx=10.5, ry=9, extra=snout)
    c.put(23, 26 + dy, "B"); c.put(24, 26 + dy, "B"); c.put(24, 25 + dy, "B"); c.put(23, 25 + dy, "C")  # 코
    for s in (-1, 1):  # 수염
        line(c, 24 + s * 4, 24 + dy, 24 + s * 9, 23 + dy, "K"); line(c, 24 + s * 4, 25 + dy, 24 + s * 9, 26 + dy, "K")
    eyes_front(c, dy, eyes, lx=18, rx=27, y=13)
    cheeks(c, 16, 30, 19 + dy)
    if mouth_open: mouth(c, 21, 27, 24 + dy, open_=True, depth=1)
    return c


def side(leg=0, wig=0, mouth_open=False, eyes="open", sit=False) -> Canvas:
    c = Canvas(); dy = 2 if sit else 0
    # 꼬리: 왼쪽으로 길게, 끝 위로
    line(c, 13, 38 + dy, 5, 40 + dy, "K", 3); line(c, 13, 38 + dy, 5, 40 + dy, "r", 1)
    line(c, 5, 40 + dy, 1, 31 + dy + wig, "K", 3); line(c, 5, 40 + dy, 1, 31 + dy + wig, "r", 1)
    c.put(1, 29 + dy + wig, "K"); c.put(2, 30 + dy + wig, "K"); c.put(1, 30 + dy + wig, "r")
    if not sit: legs_side_back(c, leg, x=15)
    body_side(c, dy, cx=22, cy=35, rx=11, ry=8.5, belly=(26, 38, 7, 5))
    legs_side_front(c, leg, sit, x=26, claws=True)
    # 귀(머리 위 뒤쪽)
    c.part(E(25, 9 + dy + wig, 5.5, 5.5), fill="R", shade="r", deep="D", hi="P", shade_w=2)
    c.part(E(25, 9.5 + dy + wig, 3, 3), fill="P", shade="C", hi="P", outline_on=False, shade_w=1, hi_on=False)
    # 머리 + 오른쪽으로 뾰족한 주둥이
    snout = P([(33, 14 + dy), (46, 22 + dy), (33, 27 + dy)])
    head_side(c, dy, cx=30, cy=19, rx=9.5, ry=8.5, extra=snout)
    c.put(45, 21 + dy, "B"); c.put(45, 22 + dy, "B"); c.put(44, 22 + dy, "C")
    line(c, 38, 22 + dy, 43, 19 + dy, "K"); line(c, 38, 24 + dy, 43, 26 + dy, "K")  # 수염
    eye_side(c, dy, eyes, x=33, y=14)
    cheeks(c, 29, 29, 22 + dy)
    if mouth_open: mouth(c, 38, 44, 24 + dy, open_=True, depth=2)
    return c


def build():
    return frames(front, side)
