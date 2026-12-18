"""원숭이(申). 노란 얼굴판(Y)·둥근 귀(안쪽 Y)·등 위로 말린 긴 꼬리·두 발로 섬."""
import sys, math
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from make_sprite import Canvas, eye, mouth, cheeks

E, P, Rc = Canvas.mask_ellipse, Canvas.mask_poly, Canvas.mask_rect


def curve_mask(points, w=2.2):
    """점 목록을 잇는 굵은 선(작은 타원 연속) 마스크."""
    m = set()
    for (x0, y0), (x1, y1) in zip(points, points[1:]):
        n = max(abs(x1 - x0), abs(y1 - y0), 1)
        for t in range(int(n) + 1):
            m |= E(x0 + (x1 - x0) * t / n, y0 + (y1 - y0) * t / n, w, w)
    return m


def tail_curl(cx, cy, r, start=0.0, end=1.6 * math.pi, w=1.6):
    pts = [(cx + math.cos(a) * r, cy + math.sin(a) * r) for a in [start + (end - start) * i / 18 for i in range(19)]]
    return curve_mask(pts, w)


def front(leg=0, arm=0, mouth_open=False, eyes="open", sit=False):
    c = Canvas(); dy = 2 if sit else 0
    # 꼬리(등 뒤에서 오른쪽 위로 말림)
    c.part(curve_mask([(30, 36 + dy), (38, 34 + dy), (42, 28 + dy)], 1.7) | tail_curl(41, 24 + dy, 3.2, 0.5 * math.pi, 2.0 * math.pi, 1.5),
           fill="r", shade="D", hi="R", shade_w=1)
    # 다리(두 발)
    if sit:
        c.part(E(18, 44, 5, 2.3), fill="R", shade="r", hi="P", shade_w=1)
        c.part(E(30, 44, 5, 2.3), fill="R", shade="r", hi="P", shade_w=1)
    else:
        for i, x0 in enumerate((17, 26)):
            off = leg if i == 0 else -leg
            c.part(Rc(x0 + off, 38, x0 + 4 + off, 44), fill="R", shade="r", hi="P", shade_w=1)
            c.part(E(x0 + 2.5 + off, 45, 4, 1.8), fill="Y", shade="y", hi="W", shade_w=1)
    # 몸통(세로 타원)
    c.part(E(24, 33 + dy, 9, 9.5), fill="R", shade="r", deep="D", hi="P", shade_w=2)
    c.part(E(24, 35 + dy, 5.5, 6), fill="Y", shade="y", hi="W", outline_on=False, shade_w=2)
    # 팔(양옆, 손은 Y)
    for side in (-1, 1):
        ax = 24 + side * 10
        c.part(Rc(min(ax, ax + side * 2), 29 + dy + arm * side, max(ax, ax + side * 2) + 1, 38 + dy + arm * side), fill="R", shade="r", hi="P", shade_w=1)
        c.part(E(ax + side * 1 + 0.5, 39.5 + dy + arm * side, 2.6, 2.2), fill="Y", shade="y", hi="W", shade_w=1)
    # 귀(머리 뒤에 먼저)
    for side in (-1, 1):
        c.part(E(24 + side * 11.5, 17 + dy, 3.6, 3.8), fill="R", shade="r", hi="P", shade_w=1)
    # 머리
    c.part(E(24, 18 + dy, 10.5, 9.5), fill="R", shade="r", deep="D", hi="P", shade_w=2)
    # 귀 안쪽
    for side in (-1, 1):
        c.part(E(24 + side * 11.8, 17.5 + dy, 1.8, 2.0), fill="Y", shade="y", hi="Y", outline_on=False, shade_w=1, hi_on=False)
    # 얼굴판(하트 모양: 타원 셋)
    face = E(19.5, 17.5 + dy, 5.2, 4.6) | E(28.5, 17.5 + dy, 5.2, 4.6) | E(24, 21.5 + dy, 7.5, 5.2)
    c.part(face, fill="Y", shade="y", hi="W", outline_on=False, shade_w=1)
    # 코·입
    c.put(23, 22 + dy, "B"); c.put(25, 22 + dy, "B")
    look = (0, 0) if eyes != "up" else (0, -1)
    eye(c, 18, 15 + dy, look=look, closed=(eyes == "closed"))
    eye(c, 27, 15 + dy, look=look, closed=(eyes == "closed"))
    cheeks(c, 16, 30, 20 + dy)
    mouth(c, 21, 27, 25 + dy, open_=mouth_open, depth=2)
    return c


def side(leg=0, arm=0, mouth_open=False, eyes="open", sit=False):
    c = Canvas(); dy = 2 if sit else 0
    # 꼬리(등 뒤에서 위로 올라가 말림)
    c.part(curve_mask([(16, 36 + dy), (9, 32 + dy), (7, 24 + dy)], 1.7) | tail_curl(9, 19 + dy, 3.6, 0.5 * math.pi, 2.1 * math.pi, 1.5),
           fill="r", shade="D", hi="R", shade_w=1)
    # 뒷다리(멀리)
    if not sit:
        c.part(Rc(19 - leg, 38, 23 - leg, 44), fill="r", shade="D", hi="R", shade_w=1)
        c.part(E(22 - leg, 45, 4.5, 1.8), fill="y", shade="y", hi="Y", shade_w=1)
    # 몸통
    c.part(E(23, 33 + dy, 9, 9.5), fill="R", shade="r", deep="D", hi="P", shade_w=2)
    c.part(E(26, 35 + dy, 5.5, 6), fill="Y", shade="y", hi="W", outline_on=False, shade_w=2)
    # 앞다리(가까이)
    if sit:
        c.part(E(24, 44, 6.5, 2.3), fill="R", shade="r", hi="P", shade_w=1)
    else:
        c.part(Rc(26 + leg, 38, 30 + leg, 44), fill="R", shade="r", hi="P", shade_w=1)
        c.part(E(29 + leg, 45, 4.5, 1.8), fill="Y", shade="y", hi="W", shade_w=1)
    # 팔(하나 보임)
    c.part(Rc(27, 29 + dy + arm, 30, 38 + dy + arm), fill="R", shade="r", hi="P", shade_w=1)
    c.part(E(29, 39.5 + dy + arm, 2.6, 2.2), fill="Y", shade="y", hi="W", shade_w=1)
    # 귀(뒤쪽 하나)
    c.part(E(22, 17 + dy, 3.6, 3.8), fill="R", shade="r", hi="P", shade_w=1)
    # 머리
    c.part(E(31, 18 + dy, 10, 9.5), fill="R", shade="r", deep="D", hi="P", shade_w=2)
    c.part(E(21.5, 17.5 + dy, 1.8, 2.0), fill="Y", shade="y", hi="Y", outline_on=False, shade_w=1, hi_on=False)
    # 얼굴판(앞쪽)
    face = E(36, 20 + dy, 6.5, 6.2) | E(33, 16 + dy, 4.5, 4)
    c.part(face, fill="Y", shade="y", hi="W", outline_on=False, shade_w=1)
    c.put(39, 21 + dy, "B"); c.put(40, 22 + dy, "B")
    look = (1, 0) if eyes != "up" else (1, -1)
    eye(c, 33, 14 + dy, look=look, closed=(eyes == "closed"))
    cheeks(c, 30, 30, 21 + dy)
    mouth(c, 35, 41, 25 + dy, open_=mouth_open, depth=2)
    return c


def build():
    fr = [front(leg=2, arm=1), front(), front(leg=-2, arm=-1), front(mouth_open=True), front(), front(eyes="closed"), front(eyes="up"), front(sit=True)]
    sd = [side(leg=3, arm=1), side(), side(leg=-3, arm=-1), side(mouth_open=True), side(), side(eyes="closed"), side(eyes="up"), side(sit=True)]
    return {0: fr, 1: fr, 2: sd}
