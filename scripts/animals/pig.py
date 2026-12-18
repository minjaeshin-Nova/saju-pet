"""돼지(亥). 큰 들창코(Y, 콧구멍 둘)·뾰족 귀·통통한 몸·꼬인 꼬리."""
import sys, math
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from make_sprite import Canvas, eye, mouth, cheeks

E, P, Rc = Canvas.mask_ellipse, Canvas.mask_poly, Canvas.mask_rect


def curly_tail(c, x, y, dir_=1):
    """작은 S자 꼬임(픽셀 직접)."""
    pts = [(0, 0), (1, -1), (2, -2), (3, -2), (4, -1), (4, 0), (3, 1), (2, 1), (2, 0)]
    for i, (dx, dyy) in enumerate(pts):
        c.put(x + dx * dir_, y + dyy, "K" if i in (0, 4, 8) else "r")
    for dx, dyy in [(1, 0), (3, -1), (3, 0)]:
        c.put(x + dx * dir_, y + dyy, "R")


def snout_front(c, cx, cy):
    c.part(E(cx, cy, 6.5, 4.2), fill="Y", shade="y", hi="W", shade_w=1)
    for nx in (cx - 3, cx + 2):
        for j in range(2):
            for i in range(2): c.put(int(nx) + i, int(cy) - 1 + j, "B")


def front(leg=0, ear=0, mouth_open=False, eyes="open", sit=False):
    c = Canvas(); dy = 2 if sit else 0
    # 다리(짧고 통통, 발굽 h)
    if sit:
        for x0 in (14, 27):
            c.part(E(x0 + 3.5, 44, 4.5, 2.2), fill="R", shade="r", hi="P", shade_w=1)
    else:
        for i, x0 in enumerate((15, 28)):
            off = leg if i == 0 else -leg
            c.part(Rc(x0 + off, 38, x0 + 4 + off, 44), fill="R", shade="r", hi="P", shade_w=1)
            c.part(Rc(x0 + off - 1, 44, x0 + 5 + off, 46), fill="h", shade="h", hi="H", shade_w=1)
    # 몸통(통통)·배
    c.part(E(24, 34 + dy, 11.5, 9), fill="R", shade="r", deep="D", hi="P", shade_w=2)
    c.part(E(24, 36 + dy, 7, 5.8), fill="P", shade="R", hi="P", outline_on=False, shade_w=2, hi_on=False)
    # 꼬리(오른쪽 옆)
    curly_tail(c, 36, 33 + dy, 1)
    # 귀(삼각, 머리 뒤)
    c.part(P([(13, 14 + dy), (11, 5 + dy + ear), (21, 10 + dy)]), fill="R", shade="r", hi="P", shade_w=1)
    c.part(P([(35, 14 + dy), (37, 5 + dy - ear), (27, 10 + dy)]), fill="R", shade="r", hi="P", shade_w=1)
    # 머리
    c.part(E(24, 19 + dy, 11.5, 10), fill="R", shade="r", deep="D", hi="P", shade_w=2)
    # 귀 안쪽
    c.part(P([(14, 12 + dy), (12, 6 + dy + ear), (19, 10 + dy)]), fill="P", shade="P", hi="P", outline_on=False, shade_on=False, hi_on=False)
    c.part(P([(34, 12 + dy), (36, 6 + dy - ear), (29, 10 + dy)]), fill="P", shade="P", hi="P", outline_on=False, shade_on=False, hi_on=False)
    # 코
    snout_front(c, 24, 23 + dy)
    look = (0, 0) if eyes != "up" else (0, -1)
    eye(c, 17, 15 + dy, look=look, closed=(eyes == "closed"))
    eye(c, 28, 15 + dy, look=look, closed=(eyes == "closed"))
    cheeks(c, 14, 32, 21 + dy)
    mouth(c, 21, 27, 28 + dy, open_=mouth_open, depth=2)
    return c


def side(leg=0, ear=0, mouth_open=False, eyes="open", sit=False):
    c = Canvas(); dy = 2 if sit else 0
    # 뒷다리(멀리)
    if not sit:
        c.part(Rc(14 - leg, 38, 18 - leg, 44), fill="r", shade="D", hi="R", shade_w=1)
        c.part(Rc(13 - leg, 44, 19 - leg, 46), fill="h", shade="h", hi="H", shade_w=1)
        c.part(Rc(29 - leg, 38, 33 - leg, 44), fill="r", shade="D", hi="R", shade_w=1)
        c.part(Rc(28 - leg, 44, 34 - leg, 46), fill="h", shade="h", hi="H", shade_w=1)
    # 몸통(통통)
    c.part(E(22, 33 + dy, 13, 9.5), fill="R", shade="r", deep="D", hi="P", shade_w=2)
    c.part(E(25, 37 + dy, 8, 5), fill="P", shade="R", hi="P", outline_on=False, shade_w=2, hi_on=False)
    # 꼬리(뒤)
    curly_tail(c, 9, 29 + dy, -1)
    # 앞다리(가까이)
    if sit:
        c.part(E(22, 44, 6, 2.2), fill="R", shade="r", hi="P", shade_w=1)
        c.part(E(32, 44, 5, 2.0), fill="R", shade="r", hi="P", shade_w=1)
    else:
        c.part(Rc(18 + leg, 38, 22 + leg, 44), fill="R", shade="r", hi="P", shade_w=1)
        c.part(Rc(17 + leg, 44, 23 + leg, 46), fill="h", shade="h", hi="H", shade_w=1)
        c.part(Rc(31 + leg, 38, 35 + leg, 44), fill="R", shade="r", hi="P", shade_w=1)
        c.part(Rc(30 + leg, 44, 36 + leg, 46), fill="h", shade="h", hi="H", shade_w=1)
    # 귀(삼각, 머리 뒤)
    c.part(P([(24, 14 + dy), (22, 5 + dy + ear), (31, 10 + dy)]), fill="R", shade="r", hi="P", shade_w=1)
    # 머리 + 코
    c.part(E(31, 19 + dy, 10.5, 9.5), fill="R", shade="r", deep="D", hi="P", shade_w=2)
    c.part(P([(25, 12 + dy), (24, 7 + dy + ear), (29, 10 + dy)]), fill="P", shade="P", hi="P", outline_on=False, shade_on=False, hi_on=False)
    c.part(E(41, 22 + dy, 4.8, 4.2), fill="Y", shade="y", hi="W", shade_w=1)
    for j in range(2):
        c.put(42, 21 + dy + j, "B"); c.put(44, 21 + dy + j, "B")
    look = (1, 0) if eyes != "up" else (1, -1)
    eye(c, 34, 14 + dy, look=look, closed=(eyes == "closed"))
    cheeks(c, 29, 29, 22 + dy)
    mouth(c, 35, 40, 27 + dy, open_=mouth_open, depth=2)
    return c


def build():
    fr = [front(leg=2, ear=1), front(), front(leg=-2, ear=-1), front(mouth_open=True), front(), front(eyes="closed"), front(eyes="up"), front(sit=True)]
    sd = [side(leg=3, ear=1), side(), side(leg=-3, ear=-1), side(mouth_open=True), side(), side(eyes="closed"), side(eyes="up"), side(sit=True)]
    return {0: fr, 1: fr, 2: sd}
