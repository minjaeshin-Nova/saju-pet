"""닭(酉). 빨간 볏(C)·노란 부리(O)·턱볏(C)·꼬리깃(M)·날개(M)·가는 다리(O), 두 발로 섬."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from make_sprite import Canvas, eye, cheeks

E, P, Rc = Canvas.mask_ellipse, Canvas.mask_poly, Canvas.mask_rect


def legs_front(c, leg, sit):
    if sit:
        for x0 in (18, 28):
            c.part(E(x0 + 1, 45, 4, 1.6), fill="O", shade="y", hi="Y", shade_w=1)
        return
    for i, x0 in enumerate((19, 27)):
        off = leg if i == 0 else -leg
        c.part(Rc(x0 + off, 38, x0 + 1 + off, 44), fill="O", shade="y", hi="Y", shade_w=1, hi_on=False)
        # 발가락 셋
        c.part(P([(x0 + off - 3, 46), (x0 + off + 1, 44), (x0 + off + 4, 46)]), fill="O", shade="y", hi="Y", shade_w=1, hi_on=False)


def comb(c, pts_base, dy):
    """톱니 세 개 볏."""
    c.part(P([(x, y + dy) for x, y in pts_base]), fill="C", shade="r", hi="P", shade_w=1)


def front(leg=0, wing=0, beak_open=False, eyes="open", sit=False):
    c = Canvas(); dy = 2 if sit else 0
    # 꼬리깃(뒤, 세 가닥)
    for i, (x0, y0, x1, y1) in enumerate([(32, 30, 40, 16), (34, 31, 44, 20), (30, 30, 36, 14)]):
        c.part(P([(x0, y0 + dy), (x0 + 3, y0 + dy), (x1 + 1, y1 + dy), (x1 - 2, y1 + dy)]), fill="M", shade="D", hi="r", shade_w=1)
    legs_front(c, leg, sit)
    # 몸통(달걀)
    c.part(E(24, 33 + dy, 10, 9), fill="R", shade="r", deep="D", hi="P", shade_w=2)
    c.part(E(24, 36 + dy, 6, 5), fill="Y", shade="y", hi="W", outline_on=False, shade_w=2)
    # 날개(양옆)
    for side in (-1, 1):
        wx = 24 + side * 9
        c.part(P([(wx, 27 + dy + wing), (wx + side * 6, 31 + dy + wing), (wx + side * 4, 38 + dy), (wx - side * 1, 38 + dy)]), fill="M", shade="D", hi="r", shade_w=1)
    # 머리
    c.part(E(24, 17 + dy, 9.5, 9), fill="R", shade="r", deep="D", hi="P", shade_w=2)
    # 볏
    comb(c, [(19, 11), (20, 4), (23, 9), (24, 3), (26, 9), (29, 5), (30, 11)], dy)
    # 턱볏
    c.part(E(24, 27 + dy, 2.2, 3.2), fill="C", shade="r", hi="P", shade_w=1)
    # 부리
    if beak_open:
        c.part(P([(20, 20 + dy), (28, 20 + dy), (24, 23 + dy)]), fill="O", shade="y", hi="Y", shade_w=1)
        c.part(P([(21, 24 + dy), (27, 24 + dy), (24, 27 + dy)]), fill="y", shade="y", hi="O", shade_w=1)
        for x in range(22, 27): c.put(x, 23 + dy, "I")
    else:
        c.part(P([(20, 20 + dy), (28, 20 + dy), (24, 25 + dy)]), fill="O", shade="y", hi="Y", shade_w=1)
    look = (0, 0) if eyes != "up" else (0, -1)
    eye(c, 18, 14 + dy, look=look, closed=(eyes == "closed"))
    eye(c, 27, 14 + dy, look=look, closed=(eyes == "closed"))
    cheeks(c, 16, 30, 20 + dy)
    return c


def side(leg=0, wing=0, beak_open=False, eyes="open", sit=False):
    c = Canvas(); dy = 2 if sit else 0
    # 꼬리깃(왼쪽 위로 세 가닥)
    for (x0, y0, x1, y1) in [(15, 29, 6, 12), (16, 31, 4, 20), (14, 28, 10, 9)]:
        c.part(P([(x0, y0 + dy), (x0 + 3, y0 + 1 + dy), (x1 + 2, y1 + dy), (x1 - 1, y1 + 1 + dy)]), fill="M", shade="D", hi="r", shade_w=1)
    # 다리
    if sit:
        c.part(E(26, 45, 5, 1.6), fill="O", shade="y", hi="Y", shade_w=1)
    else:
        c.part(Rc(21 - leg, 38, 22 - leg, 44), fill="y", shade="y", hi="O", shade_w=1, hi_on=False)
        c.part(P([(18 - leg, 46), (22 - leg, 44), (26 - leg, 46)]), fill="y", shade="y", hi="O", shade_w=1, hi_on=False)
        c.part(Rc(26 + leg, 38, 27 + leg, 44), fill="O", shade="y", hi="Y", shade_w=1, hi_on=False)
        c.part(P([(23 + leg, 46), (27 + leg, 44), (31 + leg, 46)]), fill="O", shade="y", hi="Y", shade_w=1, hi_on=False)
    # 몸통
    c.part(E(24, 33 + dy, 11, 8.5), fill="R", shade="r", deep="D", hi="P", shade_w=2)
    c.part(E(28, 36 + dy, 6.5, 4.8), fill="Y", shade="y", hi="W", outline_on=False, shade_w=2)
    # 날개
    c.part(P([(19, 28 + dy + wing), (31, 29 + dy + wing), (30, 37 + dy), (22, 38 + dy)]), fill="M", shade="D", hi="r", shade_w=1)
    for (x, y) in [(23, 33 + dy), (26, 34 + dy)]: c.put(x, y, "K")
    # 목·머리
    c.part(E(32, 18 + dy, 8.5, 8.5) | E(29, 25 + dy, 6, 5), fill="R", shade="r", deep="D", hi="P", shade_w=2)
    # 볏
    comb(c, [(27, 11), (28, 4), (31, 9), (33, 3), (34, 9), (37, 6), (37, 12)], dy)
    # 턱볏
    c.part(E(37, 27 + dy, 2.0, 3.0), fill="C", shade="r", hi="P", shade_w=1)
    # 부리(오른쪽)
    if beak_open:
        c.part(P([(38, 18 + dy), (45, 19 + dy), (38, 22 + dy)]), fill="O", shade="y", hi="Y", shade_w=1)
        c.part(P([(38, 23 + dy), (44, 24 + dy), (38, 26 + dy)]), fill="y", shade="y", hi="O", shade_w=1)
        for x in range(39, 43): c.put(x, 22 + dy, "I")
    else:
        c.part(P([(38, 18 + dy), (45, 21 + dy), (38, 24 + dy)]), fill="O", shade="y", hi="Y", shade_w=1)
    look = (1, 0) if eyes != "up" else (1, -1)
    eye(c, 33, 14 + dy, look=look, closed=(eyes == "closed"))
    cheeks(c, 29, 29, 21 + dy)
    return c


def build():
    fr = [front(leg=2, wing=-1), front(), front(leg=-2, wing=1), front(beak_open=True), front(), front(eyes="closed"), front(eyes="up"), front(sit=True)]
    sd = [side(leg=3, wing=-1), side(), side(leg=-3, wing=1), side(beak_open=True), side(), side(eyes="closed"), side(eyes="up"), side(sit=True)]
    return {0: fr, 1: fr, 2: sd}
