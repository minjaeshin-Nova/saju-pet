"""午 말: 갈기(M), 긴 얼굴, 콧구멍, 흐르는 꼬리(M), 발굽."""
import sys; from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common6 import *  # noqa


def front(leg=0, wig=0, mouth_open=False, eyes="open", sit=False) -> Canvas:
    c = Canvas(); dy = 2 if sit else 0
    # 꼬리(오른쪽, 흐르는 M)
    c.part(P([(33, 35 + dy), (40, 36 + dy + wig), (44, 44 + dy + wig), (41, 46 + dy), (36, 42 + dy)]), fill="M", shade="D", hi="r", shade_w=1)
    legs_front(c, leg, sit, xs=(15, 27), hoof="H", top=35)
    body_front(c, dy, rx=10, ry=9, belly=(6.5, 6, 2))
    # 귀(뾰족)
    for side in (-1, 1):
        ex = 24 + side * 7
        c.part(P([(ex - 2, 9 + dy), (ex + side * 1, 2 + dy + wig * side), (ex + 2, 9 + dy)]), fill="R", shade="r", deep="D", hi="P", shade_w=1)
    # 갈기(머리 위 ~ 이마)
    c.part(E(24, 8 + dy, 7, 4.5), fill="M", shade="D", hi="r", shade_w=1)
    # 긴 얼굴(세로로 긴 타원)
    head_front(c, dy, cx=24, cy=18, rx=9.5, ry=12)
    c.part(P([(19, 6 + dy), (24, 4 + dy), (29, 6 + dy), (27, 12 + dy), (21, 12 + dy)]), fill="M", shade="D", hi="r", shade_w=1)  # 앞머리
    # 주둥이(노랑) + 콧구멍
    c.part(E(24, 25 + dy, 6.5, 4.5), fill="Y", shade="y", hi="W", shade_w=1)
    for x in (21, 26): c.put(x, 25 + dy, "K"); c.put(x + 1, 25 + dy, "K")
    eyes_front(c, dy, eyes, lx=18, rx=27, y=13)
    cheeks(c, 16, 30, 20 + dy)
    if mouth_open: mouth(c, 21, 27, 28 + dy, open_=True, depth=1)
    else: line(c, 22, 28 + dy, 26, 28 + dy, "y")
    return c


def side(leg=0, wig=0, mouth_open=False, eyes="open", sit=False) -> Canvas:
    c = Canvas(); dy = 2 if sit else 0
    # 꼬리(뒤로 흐름)
    c.part(P([(12, 30 + dy), (6, 33 + dy + wig), (2, 43 + dy + wig), (6, 44 + dy), (10, 36 + dy), (13, 33 + dy)]), fill="M", shade="D", hi="r", shade_w=1)
    if not sit: legs_side_back(c, leg, x=14, top=36, hoof="H")
    body_side(c, dy, cx=22, cy=34, rx=12, ry=9, belly=(26, 37, 7.5, 5))
    legs_side_front(c, leg, sit, x=27, top=36, hoof="H")
    # 목(위로 비스듬) + 갈기
    neck = P([(22, 28 + dy), (31, 28 + dy), (36, 14 + dy), (29, 10 + dy)])
    c.part(neck, fill="R", shade="r", deep="D", hi="P", shade_w=2)
    mane = P([(27, 10 + dy), (24, 14 + dy + wig), (21, 26 + dy), (25, 27 + dy), (28, 16 + dy), (31, 11 + dy)])
    c.part(mane, fill="M", shade="D", hi="r", shade_w=1)
    # 귀
    c.part(P([(31, 11 + dy), (34, 3 + dy + wig), (36, 11 + dy)]), fill="R", shade="r", deep="D", hi="P", shade_w=1)
    # 긴 얼굴(오른쪽 아래로)
    head = E(35, 15 + dy, 8, 7) | P([(31, 15 + dy), (42, 13 + dy), (46, 24 + dy), (41, 27 + dy), (34, 22 + dy)])
    c.part(head, fill="R", shade="r", deep="D", hi="P", shade_w=2)
    c.part(P([(29, 10 + dy), (36, 7 + dy), (38, 11 + dy), (33, 13 + dy)]), fill="M", shade="D", hi="r", shade_w=1)  # 앞머리
    c.part(E(42, 22 + dy, 4.5, 4), fill="Y", shade="y", hi="W", shade_w=1)  # 주둥이
    c.put(44, 20 + dy, "K"); c.put(45, 21 + dy, "K")
    eye_side(c, dy, eyes, x=36, y=12)
    cheeks(c, 33, 33, 19 + dy)
    if mouth_open: mouth(c, 39, 45, 25 + dy, open_=True, depth=1)
    else: line(c, 40, 25 + dy, 44, 25 + dy, "y")
    return c


def build():
    return frames(front, side)
