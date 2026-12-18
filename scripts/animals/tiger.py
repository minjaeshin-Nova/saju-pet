"""寅 호랑이: 둥근 귀, 이마·몸·꼬리 줄무늬(M), 흰 입가(Y), 수염."""
import sys; from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common6 import *  # noqa


def stripes(c: Canvas, bars, k="M"):
    for (x0, y0, x1, y1, w) in bars:
        line(c, x0, y0, x1, y1, k, w)


def front(leg=0, wig=0, mouth_open=False, eyes="open", sit=False) -> Canvas:
    c = Canvas(); dy = 2 if sit else 0
    # 꼬리(오른쪽으로 휘어 올라감) + 고리무늬
    tail = P([(31, 38 + dy), (39, 40 + dy), (44, 34 + dy + wig), (46, 29 + dy + wig), (44, 30 + dy + wig), (42, 35 + dy + wig), (37, 37 + dy), (31, 35 + dy)])
    c.part(tail, fill="R", shade="r", deep="D", hi="P", shade_w=1)
    for (x, y) in ((36, 38 + dy), (41, 37 + dy + wig), (44, 32 + dy + wig)):
        for (dx, dyy) in ((0, 0), (1, 0), (0, 1), (1, 1)):
            if c.get(x + dx, y + dyy) in ("R", "r", "P"): c.put(x + dx, y + dyy, "M")
    legs_front(c, leg, sit, xs=(14, 28), claws=True)
    body_front(c, dy, rx=11, ry=9, belly=(7, 6.5, 2), stripes=False)
    # 몸 옆 줄무늬
    for s in (-1, 1):
        for (y, l) in ((27 + dy, 5), (31 + dy, 6), (35 + dy, 5)):
            for i in range(l):
                x = 24 + s * (11 - i)
                for yy in (y, y + 1, y + 2):
                    if c.get(x, yy) in ("R", "r", "P", "D"): c.put(x, yy, "M")
    # 귀(둥글게, 머리 뒤)
    for side in (-1, 1):
        ex = 24 + side * 9
        c.part(E(ex, 9 + dy + wig * side, 4.5, 4.5), fill="R", shade="r", deep="D", hi="P", shade_w=2)
        c.part(E(ex, 9.5 + dy + wig * side, 2.2, 2.2), fill="P", shade="C", hi="P", outline_on=False, shade_w=1, hi_on=False)
    head_front(c, dy, cx=24, cy=17, rx=12, ry=10)
    # 이마 줄무늬(가운데 긴 것 + 양옆 짧은 것)
    for (x, y0, y1) in ((24, 8, 12), (20, 9, 11), (28, 9, 11)):
        for y in range(y0 + dy, y1 + dy + 1):
            for xx in (x - 1, x):
                if c.get(xx, y) in ("R", "r", "P", "D"): c.put(xx, y, "M")
    # 흰 입가·코
    c.part(E(24, 23 + dy, 7, 4), fill="Y", shade="y", hi="W", outline_on=False, shade_w=1)
    c.put(23, 21 + dy, "B"); c.put(24, 21 + dy, "B"); c.put(23, 22 + dy, "B"); c.put(24, 22 + dy, "B")
    line(c, 24, 23 + dy, 24, 24 + dy, "K")
    for s in (-1, 1):
        line(c, 24 + s * 5, 22 + dy, 24 + s * 10, 21 + dy, "K"); line(c, 24 + s * 5, 24 + dy, 24 + s * 10, 25 + dy, "K")
    eyes_front(c, dy, eyes, lx=17, rx=28, y=13)
    if mouth_open: mouth(c, 21, 27, 25 + dy, open_=True, depth=2)
    else: line(c, 21, 25 + dy, 23, 25 + dy, "K"); line(c, 25, 25 + dy, 27, 25 + dy, "K")
    return c


def side(leg=0, wig=0, mouth_open=False, eyes="open", sit=False) -> Canvas:
    c = Canvas(); dy = 2 if sit else 0
    # 꼬리(왼쪽 위로 휘어짐) + 고리무늬
    tail = P([(12, 31 + dy), (6, 26 + dy + wig), (3, 19 + dy + wig), (5, 18 + dy + wig), (9, 25 + dy + wig), (14, 29 + dy)])
    c.part(tail, fill="R", shade="r", deep="D", hi="P", shade_w=1)
    for (x, y) in ((8, 27 + dy + wig), (5, 22 + dy + wig)):
        for (dx, dyy) in ((0, 0), (1, 0), (0, 1), (1, 1), (-1, 0), (-1, 1)):
            if c.get(x + dx, y + dyy) in ("R", "r", "P"): c.put(x + dx, y + dyy, "M")
    if not sit: legs_side_back(c, leg, x=14)
    body_side(c, dy, cx=22, cy=34, rx=12.5, ry=9, belly=(27, 38, 7, 4.5), stripes=False)
    for (x, y0, y1) in ((14, 28, 36), (19, 26, 38), (24, 26, 37)):  # 몸 줄무늬
        for y in range(y0 + dy, y1 + dy + 1):
            for xx in (x, x + 1):
                if c.get(xx, y) in ("R", "r", "P", "D"): c.put(xx, y, "M")
    legs_side_front(c, leg, sit, x=26, claws=True)
    # 귀
    c.part(E(26, 10 + dy + wig, 4.5, 4.5), fill="R", shade="r", deep="D", hi="P", shade_w=2)
    c.part(E(26, 10.5 + dy + wig, 2.2, 2.2), fill="P", shade="C", hi="P", outline_on=False, shade_w=1, hi_on=False)
    head_side(c, dy, cx=31, cy=18, rx=10, ry=9.5, extra=E(39, 22 + dy, 6, 4.5))
    for (x, y0, y1) in ((27, 10, 13), (31, 9, 12), (35, 10, 13)):  # 이마 줄무늬
        for y in range(y0 + dy, y1 + dy + 1):
            for xx in (x, x + 1):
                if c.get(xx, y) in ("R", "r", "P", "D"): c.put(xx, y, "M")
    c.part(E(40, 23 + dy, 5, 3.5), fill="Y", shade="y", hi="W", outline_on=False, shade_w=1)  # 흰 입가
    c.put(44, 20 + dy, "B"); c.put(45, 20 + dy, "B"); c.put(44, 21 + dy, "B"); c.put(45, 21 + dy, "B")
    line(c, 38, 22 + dy, 42, 19 + dy, "K"); line(c, 37, 25 + dy, 42, 26 + dy, "K")
    eye_side(c, dy, eyes, x=34, y=14)
    if mouth_open: mouth(c, 38, 44, 25 + dy, open_=True, depth=2)
    else: line(c, 39, 25 + dy, 44, 25 + dy, "K")
    return c


def build():
    return frames(front, side)
