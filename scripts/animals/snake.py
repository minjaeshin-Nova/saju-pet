"""巳 뱀: 다리 없음. 똬리 몸통 + 치켜든 머리, 갈라진 혀(C). 걷기는 몸통 물결, 앉기는 낮은 똬리."""
import sys; from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common6 import *  # noqa


def tongue(c: Canvas, x, y, dirx=1):
    line(c, x, y, x + dirx * 3, y, "C")
    c.put(x + dirx * 4, y - 1, "C"); c.put(x + dirx * 4, y + 1, "C")


def front(leg=0, wig=0, mouth_open=False, eyes="open", sit=False) -> Canvas:
    c = Canvas()
    w = leg // 2  # 물결 ±1
    if sit:
        c.part(E(24, 42, 15, 5), fill="R", shade="r", deep="D", hi="P", shade_w=2)
        c.part(E(24, 42, 9, 2.5), fill="Y", shade="y", hi="W", outline_on=False, shade_w=1)
        c.part(E(24 + w, 36, 11, 4.5), fill="R", shade="r", deep="D", hi="P", shade_w=2)
        hy = 24
    else:
        c.part(E(24, 42, 14, 5), fill="R", shade="r", deep="D", hi="P", shade_w=2)
        c.part(E(24, 43, 9, 2.5), fill="Y", shade="y", hi="W", outline_on=False, shade_w=1)
        c.part(E(24 - w, 35, 11, 4.5), fill="R", shade="r", deep="D", hi="P", shade_w=2)
        c.part(E(24 - w, 36, 6, 2), fill="Y", shade="y", hi="W", outline_on=False, shade_w=1)
        c.part(E(24 + w, 29, 8, 4), fill="R", shade="r", deep="D", hi="P", shade_w=2)
        hy = 17
    # 목(위로) + 머리
    c.part(R(21 + w, hy + 4, 27 + w, hy + 12), fill="R", shade="r", deep="D", hi="P", shade_w=2)
    c.part(E(24 + w, hy + 8, 2, 4), fill="Y", shade="y", hi="W", outline_on=False, shade_w=1, hi_on=False)
    head = E(24 + w, hy, 10.5, 8.5) | E(24 + w, hy + 3, 8, 5.5)
    c.part(head, fill="R", shade="r", deep="D", hi="P", shade_w=2)
    c.part(E(24 + w, hy + 3, 4, 2), fill="P", shade="P", hi="P", outline_on=False, shade_on=False, hi_on=False)
    c.put(22 + w, hy + 3, "K"); c.put(26 + w, hy + 3, "K")  # 콧구멍
    eyes_front(c, 0, eyes, lx=18 + w, rx=28 + w, y=hy - 5)
    if mouth_open:
        mouth(c, 20 + w, 28 + w, hy + 6, open_=True, depth=2); tongue(c, 24 + w, hy + 10, 0)
        c.put(24 + w, hy + 10, "C"); c.put(23 + w, hy + 11, "C"); c.put(25 + w, hy + 11, "C")
    else:
        line(c, 20 + w, hy + 6, 28 + w, hy + 6, "K")
        if eyes == "open": c.put(24 + w, hy + 7, "C"); c.put(23 + w, hy + 8, "C"); c.put(25 + w, hy + 8, "C")
    return c


def side(leg=0, wig=0, mouth_open=False, eyes="open", sit=False) -> Canvas:
    c = Canvas()
    w = leg // 2
    # 똬리(왼쪽~가운데), 꼬리 끝 왼쪽
    c.part(P([(2, 44), (6, 40 + w), (12, 42)]), fill="R", shade="r", deep="D", hi="P", shade_w=1)
    c.part(E(20, 42, 15, 4.5), fill="R", shade="r", deep="D", hi="P", shade_w=2)
    c.part(E(20, 43, 11, 2.2), fill="Y", shade="y", hi="W", outline_on=False, shade_w=1)
    if sit:
        c.part(E(21 + w, 36, 11, 4), fill="R", shade="r", deep="D", hi="P", shade_w=2)
        neck = P([(24, 38), (30, 38), (34, 28), (29, 26)]); hy = 23; hx = 32
    else:
        c.part(E(18 - w, 35, 11, 4.5), fill="R", shade="r", deep="D", hi="P", shade_w=2)
        c.part(E(18 - w, 36, 6, 2), fill="Y", shade="y", hi="W", outline_on=False, shade_w=1)
        c.part(E(22 + w, 29, 8, 3.5), fill="R", shade="r", deep="D", hi="P", shade_w=2)
        neck = P([(24, 31), (30, 31), (33, 20), (28, 18)]); hy = 16; hx = 32
    c.part(neck, fill="R", shade="r", deep="D", hi="P", shade_w=2)
    line(c, 27, 30, 31, 22, "Y", 2)
    head = E(hx, hy, 8.5, 6.5) | E(hx + 5, hy + 2, 6.5, 4.5)
    c.part(head, fill="R", shade="r", deep="D", hi="P", shade_w=2)
    c.put(hx + 10, hy + 1, "K")  # 콧구멍
    eye_side(c, 0, eyes, x=hx, y=hy - 4)
    if mouth_open:
        mouth(c, hx + 3, hx + 10, hy + 4, open_=True, depth=2); tongue(c, hx + 10, hy + 5, 1)
    else:
        line(c, hx + 3, hx + 10, hy + 4, hy + 4, "K") if False else line(c, hx + 3, hy + 4, hx + 10, hy + 4, "K")
        if eyes == "open": tongue(c, hx + 10, hy + 4, 1)
    return c


def build():
    return frames(front, side)
