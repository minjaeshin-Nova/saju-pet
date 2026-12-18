"""개(戌). 접힌 귀(M)·까만 코(B)·내민 혀(C)·둥글게 말린 꼬리."""
import sys, math
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from make_sprite import Canvas, eye, cheeks

E, P, Rc = Canvas.mask_ellipse, Canvas.mask_poly, Canvas.mask_rect


def ring(cx, cy, r, w=1.8, start=0.0, end=1.75 * math.pi):
    m = set()
    for i in range(22):
        a = start + (end - start) * i / 21
        m |= E(cx + math.cos(a) * r, cy + math.sin(a) * r, w, w)
    return m


def nose(c, x, y):
    for j in range(2):
        for i in range(3): c.put(x + i, y + j, "B")
    c.put(x, y, "W")


def dog_mouth(c, x0, x1, y, open_, dy):
    for x in range(x0, x1 + 1): c.put(x, y, "K")
    c.put(x0 - 1, y - 1, "K"); c.put(x1 + 1, y - 1, "K")
    if open_:
        for j in range(1, 3):
            for x in range(x0 + 1, x1): c.put(x, y + j, "I")
        for x in range(x0, x1 + 1): c.put(x, y + 3, "K")
        c.part(E((x0 + x1) / 2 + 0.5, y + 4, 2.2, 2.4), fill="C", shade="r", hi="P", shade_w=1)   # 혀
    else:
        c.part(E((x0 + x1) / 2 + 0.5, y + 2.5, 1.8, 1.6), fill="C", shade="r", hi="P", shade_w=1, hi_on=False)  # 살짝 내민 혀


def front(leg=0, ear=0, mouth_open=False, eyes="open", sit=False):
    c = Canvas(); dy = 2 if sit else 0
    # 꼬리(오른쪽 위로 말림)
    c.part(ring(37, 31 + dy, 3.4, 1.6, 0.6 * math.pi, 2.2 * math.pi), fill="r", shade="D", hi="R", shade_w=1)
    # 다리
    if sit:
        for x0 in (15, 27):
            c.part(E(x0 + 3, 44, 4.5, 2.2), fill="R", shade="r", hi="P", shade_w=1)
    else:
        for i, x0 in enumerate((15, 27)):
            off = leg if i == 0 else -leg
            c.part(Rc(x0 + off, 37, x0 + 5 + off, 44), fill="R", shade="r", hi="P", shade_w=1)
            c.part(E(x0 + 3 + off, 44.5, 4.0, 1.8), fill="R", shade="r", hi="P", shade_w=1)
            for t in range(3): c.put(x0 + off + 1 + t * 2, 46, "K")
    # 몸통·배
    c.part(E(24, 34 + dy, 10, 8.5), fill="R", shade="r", deep="D", hi="P", shade_w=2)
    c.part(E(24, 36 + dy, 6, 5.5), fill="Y", shade="y", hi="W", outline_on=False, shade_w=2)
    # 접힌 귀(머리 뒤에, 아래로 늘어짐)
    c.part(E(13, 18 + dy + ear, 3.6, 7.5), fill="M", shade="D", hi="r", shade_w=1)
    c.part(E(35, 18 + dy - ear, 3.6, 7.5), fill="M", shade="D", hi="r", shade_w=1)
    # 머리
    c.part(E(24, 18 + dy, 11, 10), fill="R", shade="r", deep="D", hi="P", shade_w=2)
    # 귀 윗부분이 머리 위를 덮게 한 번 더
    c.part(E(14.5, 12 + dy + ear, 4, 3.2), fill="M", shade="D", hi="r", shade_w=1)
    c.part(E(33.5, 12 + dy - ear, 4, 3.2), fill="M", shade="D", hi="r", shade_w=1)
    # 주둥이(Y)
    c.part(E(24, 23.5 + dy, 6.5, 4.2), fill="Y", shade="y", hi="W", outline_on=False, shade_w=1)
    nose(c, 23, 20 + dy)
    look = (0, 0) if eyes != "up" else (0, -1)
    eye(c, 17, 14 + dy, look=look, closed=(eyes == "closed"))
    eye(c, 28, 14 + dy, look=look, closed=(eyes == "closed"))
    # 눈썹 점
    c.put(18, 12 + dy, "D"); c.put(29, 12 + dy, "D")
    cheeks(c, 15, 31, 20 + dy)
    dog_mouth(c, 22, 26, 25 + dy, mouth_open, dy)
    return c


def side(leg=0, ear=0, mouth_open=False, eyes="open", sit=False):
    c = Canvas(); dy = 2 if sit else 0
    # 꼬리(뒤에서 위로 말림)
    c.part(ring(11, 27 + dy, 3.8, 1.7, 0.4 * math.pi, 2.1 * math.pi), fill="r", shade="D", hi="R", shade_w=1)
    # 뒷다리(멀리)
    if not sit:
        c.part(Rc(15 - leg, 37, 20 - leg, 44), fill="r", shade="D", hi="R", shade_w=1)
        c.part(E(18 - leg, 44.5, 4.0, 1.8), fill="r", shade="D", hi="R", shade_w=1)
    # 몸통·배
    c.part(E(23, 34 + dy, 12, 8.5), fill="R", shade="r", deep="D", hi="P", shade_w=2)
    c.part(E(27, 37 + dy, 8, 5), fill="Y", shade="y", hi="W", outline_on=False, shade_w=2)
    # 앞다리(가까이)
    if sit:
        c.part(E(24, 43.5, 6, 2.2), fill="R", shade="r", hi="P", shade_w=1)
        c.part(E(33, 43.5, 5, 2.0), fill="R", shade="r", hi="P", shade_w=1)
    else:
        c.part(Rc(27 + leg, 37, 32 + leg, 44), fill="R", shade="r", hi="P", shade_w=1)
        c.part(E(30 + leg, 44.5, 4.2, 1.8), fill="R", shade="r", hi="P", shade_w=1)
        for t in range(3): c.put(28 + leg + t * 2, 46, "K")
    # 머리 + 주둥이
    c.part(E(30, 18 + dy, 10, 9.5) | E(38.5, 22 + dy, 6, 4.5), fill="R", shade="r", deep="D", hi="P", shade_w=2)
    c.part(E(39, 23 + dy, 5, 3.2), fill="Y", shade="y", hi="W", outline_on=False, shade_w=1)
    nose(c, 41, 19 + dy)
    # 접힌 귀(뒤쪽 위에서 늘어짐)
    c.part(E(24.5, 16 + dy + ear, 3.6, 7.5), fill="M", shade="D", hi="r", shade_w=1)
    look = (1, 0) if eyes != "up" else (1, -1)
    eye(c, 33, 13 + dy, look=look, closed=(eyes == "closed"))
    c.put(34, 11 + dy, "D")
    cheeks(c, 30, 30, 21 + dy)
    dog_mouth(c, 38, 43, 25 + dy, mouth_open, dy)
    return c


def build():
    fr = [front(leg=2, ear=1), front(), front(leg=-2, ear=-1), front(mouth_open=True), front(), front(eyes="closed"), front(eyes="up"), front(sit=True)]
    sd = [side(leg=3, ear=1), side(), side(leg=-3, ear=-1), side(mouth_open=True), side(), side(eyes="closed"), side(eyes="up"), side(sit=True)]
    return {0: fr, 1: fr, 2: sd}
