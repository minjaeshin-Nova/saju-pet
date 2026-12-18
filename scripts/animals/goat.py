"""양(未). 울퉁불퉁 털(H)·뒤로 말린 뿔(h)·처진 귀·짧은 꼬리."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from make_sprite import Canvas, eye, mouth, cheeks

E, P, Rc = Canvas.mask_ellipse, Canvas.mask_poly, Canvas.mask_rect


def wool(c, cx, cy, rx, ry, bumps=8, br=3.2, fill="H", shade="h", hi="W"):
    """타원 둘레에 작은 타원을 둘러 울퉁불퉁한 털 덩어리 하나로 그린다(한 부품 → 외곽선 한 번)."""
    import math
    m = set(E(cx, cy, rx, ry))
    for i in range(bumps):
        a = 2 * math.pi * i / bumps + 0.3
        m |= E(cx + math.cos(a) * rx * 0.92, cy + math.sin(a) * ry * 0.92, br, br)
    c.part(m, fill=fill, shade=shade, deep=None, hi=hi, shade_w=2)
    # 털 결: 안쪽에 작은 h 점
    for i in range(bumps):
        a = 2 * math.pi * i / bumps + 0.7
        x, y = round(cx + math.cos(a) * rx * 0.55), round(cy + math.sin(a) * ry * 0.55)
        if c.get(x, y) == fill: c.put(x, y, shade)


def horn_curl(c, cx, cy, r, side):
    """뒤로 말린 뿔: 초승달(바깥 타원 − 안쪽 타원)."""
    outer = E(cx, cy, r, r)
    inner = E(cx + side * 1.2, cy + 1.2, r - 1.6, r - 1.6)
    c.part(outer - inner, fill="h", shade="h", hi="H", shade_w=1)


def front(leg=0, ear=0, mouth_open=False, eyes="open", sit=False):
    c = Canvas(); dy = 2 if sit else 0
    # 다리
    if sit:
        for x0 in (15, 27):
            c.part(E(x0 + 3, 44, 4.5, 2.2), fill="R", shade="r", hi="P", shade_w=1)
    else:
        for i, x0 in enumerate((16, 27)):
            off = leg if i == 0 else -leg
            c.part(Rc(x0 + off, 37, x0 + 4 + off, 44), fill="R", shade="r", hi="P", shade_w=1)
            c.part(Rc(x0 + off - 1, 44, x0 + 5 + off, 46), fill="h", shade="h", hi="H", shade_w=1)  # 발굽
    # 몸통(털)
    wool(c, 24, 34 + dy, 11, 8.5, bumps=10, br=3.0)
    # 꼬리(짧은 털 뭉치, 오른쪽 아래)
    c.part(E(36.5, 36 + dy, 2.5, 2.5), fill="H", shade="h", hi="W", shade_w=1)
    # 머리(얼굴)
    head = E(24, 20 + dy, 9, 8)
    c.part(head, fill="R", shade="r", deep="D", hi="P", shade_w=2)
    # 처진 귀
    c.part(E(13.5, 21 + dy + ear, 2.6, 5), fill="R", shade="r", hi="P", shade_w=1)
    c.part(E(34.5, 21 + dy - ear, 2.6, 5), fill="R", shade="r", hi="P", shade_w=1)
    c.part(E(13.5, 21 + dy + ear, 1.0, 2.8), fill="P", shade="P", hi="P", outline_on=False, shade_on=False, hi_on=False)
    c.part(E(34.5, 21 + dy - ear, 1.0, 2.8), fill="P", shade="P", hi="P", outline_on=False, shade_on=False, hi_on=False)
    # 머리 위 털 모자(이마까지 덮게)
    wool(c, 24, 12 + dy, 9.5, 4.5, bumps=7, br=3.0)
    # 뿔(말림)
    horn_curl(c, 13, 13 + dy, 4, -1)
    horn_curl(c, 35, 13 + dy, 4, 1)
    # 주둥이
    c.part(E(24, 25 + dy, 4.5, 3), fill="P", shade="R", hi="P", outline_on=False, shade_w=1, hi_on=False)
    c.put(23, 24 + dy, "K"); c.put(25, 24 + dy, "K")
    look = (0, 0) if eyes != "up" else (0, -1)
    eye(c, 18, 17 + dy, look=look, closed=(eyes == "closed"))
    eye(c, 27, 17 + dy, look=look, closed=(eyes == "closed"))
    cheeks(c, 16, 30, 23 + dy)
    mouth(c, 22, 26, 27 + dy, open_=mouth_open, depth=1)
    return c


def side(leg=0, ear=0, mouth_open=False, eyes="open", sit=False):
    c = Canvas(); dy = 2 if sit else 0
    # 꼬리
    c.part(E(10.5, 30 + dy, 2.8, 2.8), fill="H", shade="h", hi="W", shade_w=1)
    # 뒷다리(멀리)
    if not sit:
        c.part(Rc(14 - leg, 38, 18 - leg, 44), fill="r", shade="D", hi="R", shade_w=1)
        c.part(Rc(13 - leg, 44, 19 - leg, 46), fill="h", shade="h", hi="H", shade_w=1)
        c.part(Rc(29 - leg, 38, 33 - leg, 44), fill="r", shade="D", hi="R", shade_w=1)
        c.part(Rc(28 - leg, 44, 34 - leg, 46), fill="h", shade="h", hi="H", shade_w=1)
    # 몸통(털)
    wool(c, 22, 33 + dy, 12, 8.5, bumps=11, br=3.0)
    # 앞다리(가까이)
    if sit:
        c.part(E(22, 44, 6, 2.2), fill="R", shade="r", hi="P", shade_w=1)
        c.part(E(32, 44, 5, 2.0), fill="R", shade="r", hi="P", shade_w=1)
    else:
        c.part(Rc(18 + leg, 38, 22 + leg, 44), fill="R", shade="r", hi="P", shade_w=1)
        c.part(Rc(17 + leg, 44, 23 + leg, 46), fill="h", shade="h", hi="H", shade_w=1)
        c.part(Rc(31 + leg, 38, 35 + leg, 44), fill="R", shade="r", hi="P", shade_w=1)
        c.part(Rc(30 + leg, 44, 36 + leg, 46), fill="h", shade="h", hi="H", shade_w=1)
    # 머리 + 주둥이
    head = E(31, 19 + dy, 9, 8.5) | E(38.5, 23 + dy, 5.5, 4)
    c.part(head, fill="R", shade="r", deep="D", hi="P", shade_w=2)
    c.put(43, 22 + dy, "K")
    # 처진 귀(뒤쪽)
    c.part(E(24, 22 + dy + ear, 3, 5.5), fill="R", shade="r", hi="P", shade_w=1)
    # 머리 털 모자
    wool(c, 30, 11 + dy, 8.5, 4, bumps=6, br=2.8)
    # 뿔(뒤로 말림)
    horn_curl(c, 25, 12 + dy, 4.2, -1)
    look = (1, 0) if eyes != "up" else (1, -1)
    eye(c, 33, 15 + dy, look=look, closed=(eyes == "closed"))
    cheeks(c, 29, 29, 22 + dy)
    mouth(c, 37, 43, 26 + dy, open_=mouth_open, depth=2)
    return c


def build():
    fr = [front(leg=2, ear=1), front(), front(leg=-2, ear=-1), front(mouth_open=True), front(), front(eyes="closed"), front(eyes="up"), front(sit=True)]
    sd = [side(leg=3, ear=1), side(), side(leg=-3, ear=-1), side(mouth_open=True), side(), side(eyes="closed"), side(eyes="up"), side(sit=True)]
    return {0: fr, 1: fr, 2: sd}
