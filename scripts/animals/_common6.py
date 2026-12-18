"""rat·ox·tiger·rabbit·snake·horse 공용 부품(네발 동물 틀). 로더는 '_' 파일을 건너뛴다."""
from __future__ import annotations
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from make_sprite import Canvas, eye, mouth, cheeks  # noqa: F401

E = Canvas.mask_ellipse
P = Canvas.mask_poly
R = Canvas.mask_rect


def line(c: Canvas, x0, y0, x1, y1, k="K", width=1):
    n = max(abs(x1 - x0), abs(y1 - y0), 1)
    for t in range(n + 1):
        x = round(x0 + (x1 - x0) * t / n); y = round(y0 + (y1 - y0) * t / n)
        for w in range(width):
            c.put(x, y + w, k)


def legs_front(c: Canvas, leg=0, sit=False, xs=(15, 27), fill="R", shade="r", hi="P", hoof=None, claws=False, top=36):
    """앞모습 다리 둘. hoof='H' 이면 발 아래 2px 발굽."""
    if sit:
        for x0 in (xs[0] - 1, xs[1]):
            c.part(E(x0 + 3.5, 43.5, 4.5, 2.0), fill=fill, shade=shade, hi=hi, shade_w=1)
        return
    for i, x0 in enumerate(xs):
        off = leg if i == 0 else -leg
        c.part(R(x0 + off, top, x0 + 5 + off, 44), fill=fill, shade=shade, hi=hi, shade_w=1)
        if hoof:
            c.part(R(x0 + off - 1, 43, x0 + 6 + off, 45), fill=hoof, shade="h", hi="W", shade_w=1)
        else:
            c.part(E(x0 + 3 + off, 44.5, 4.0, 1.8), fill=fill, shade=shade, hi=hi, shade_w=1)
            if claws:
                for t in range(3): c.put(x0 + off + 1 + t * 2, 46, "K")


def legs_side_back(c: Canvas, leg=0, x=15, top=37, hoof=None):
    c.part(R(x - leg, top, x + 5 - leg, 44), fill="r", shade="D", hi="R", shade_w=1)
    if hoof:
        c.part(R(x - leg - 1, 43, x + 6 - leg, 45), fill="h", shade="h", hi="H", shade_w=1)
    else:
        c.part(E(x + 3 - leg, 44.5, 4.0, 1.8), fill="r", shade="D", hi="R", shade_w=1)


def legs_side_front(c: Canvas, leg=0, sit=False, x=27, top=37, hoof=None, claws=False):
    if sit:
        c.part(E(24, 43.5, 6, 2.2), fill="R", shade="r", hi="P", shade_w=1)
        c.part(E(33, 43.5, 5, 2.0), fill="R", shade="r", hi="P", shade_w=1)
        return
    c.part(R(x + leg, top, x + 5 + leg, 44), fill="R", shade="r", hi="P", shade_w=1)
    if hoof:
        c.part(R(x + leg - 1, 43, x + 6 + leg, 45), fill=hoof, shade="h", hi="W", shade_w=1)
    else:
        c.part(E(x + 3 + leg, 44.5, 4.2, 1.8), fill="R", shade="r", hi="P", shade_w=1)
        if claws:
            for t in range(3): c.put(x + leg + 1 + t * 2, 46, "K")


def body_front(c: Canvas, dy=0, cx=24, cy=33, rx=10, ry=9, belly=(6.5, 6.5, 2), stripes=True):
    c.part(E(cx, cy + dy, rx, ry), fill="R", shade="r", deep="D", hi="P", shade_w=2)
    if belly:
        bm = E(cx, cy + dy + belly[2], belly[0], belly[1])
        c.part(bm, fill="Y", shade="y", hi="W", outline_on=False, shade_w=2)
        if stripes:
            for y in range(cy + dy - 2, cy + dy + 9, 3):
                for x in range(cx - 8, cx + 9):
                    if (x, y) in bm and (x, y + 1) in bm: c.put(x, y, "y")


def body_side(c: Canvas, dy=0, cx=23, cy=34, rx=12, ry=9, belly=(27, 37, 8, 5.5), stripes=True):
    c.part(E(cx, cy + dy, rx, ry), fill="R", shade="r", deep="D", hi="P", shade_w=2)
    if belly:
        bm = E(belly[0], belly[1] + dy, belly[2], belly[3])
        c.part(bm, fill="Y", shade="y", hi="W", outline_on=False, shade_w=2)
        if stripes:
            for y in range(cy + dy - 1, cy + dy + 9, 3):
                for x in range(cx - 12, cx + 14):
                    if (x, y) in bm and (x, y + 1) in bm: c.put(x, y, "y")


def head_front(c: Canvas, dy=0, cx=24, cy=18, rx=12, ry=10.5, extra=None):
    m = E(cx, cy + dy, rx, ry)
    if extra: m = m | extra
    c.part(m, fill="R", shade="r", deep="D", hi="P", shade_w=2)
    return m


def head_side(c: Canvas, dy=0, cx=30, cy=18, rx=10.5, ry=9.5, extra=None):
    m = E(cx, cy + dy, rx, ry)
    if extra: m = m | extra
    c.part(m, fill="R", shade="r", deep="D", hi="P", shade_w=2)
    return m


def eyes_front(c: Canvas, dy=0, eyes="open", lx=17, rx=28, y=14):
    look = (0, 0) if eyes != "up" else (0, -1)
    eye(c, lx, y + dy, look=look, closed=(eyes == "closed"))
    eye(c, rx, y + dy, look=look, closed=(eyes == "closed"))


def eye_side(c: Canvas, dy=0, eyes="open", x=33, y=14):
    look = (1, 0) if eyes != "up" else (1, -1)
    eye(c, x, y + dy, look=look, closed=(eyes == "closed"))


def frames(front_fn, side_fn):
    """표준 8프레임 × (앞, 옆). front_fn/side_fn(leg, wig, mouth_open, eyes, sit)."""
    front = [front_fn(leg=2, wig=-1), front_fn(), front_fn(leg=-2, wig=1),
             front_fn(mouth_open=True), front_fn(), front_fn(eyes="closed"), front_fn(eyes="up"), front_fn(sit=True)]
    side = [side_fn(leg=3, wig=-1), side_fn(), side_fn(leg=-3, wig=1),
            side_fn(mouth_open=True), side_fn(), side_fn(eyes="closed"), side_fn(eyes="up"), side_fn(sit=True)]
    return {0: front, 1: front, 2: side}
