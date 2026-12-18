"""토끼(卯). 긴 귀 둘(안쪽 분홍), 앞니, 솜꼬리."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from sprite_engine import Canvas, eye, nose, mouth, cheeks, frames8, TONES_BELLY, TONES_H


def draw(leg=0, bob=0, mouth_open=False, eyes="open", sit=False, side=False) -> Canvas:
    c = Canvas()
    dy = 2 if sit else 0
    fx = 3 if side else 0
    hy = 14 + dy + bob
    c.shadow(16, 30.5, 8, 1.6)
    # 귀(머리 뒤)
    for s in (-1, 1):
        ex = 16 + s * 4 + (fx // 2)
        wig = bob if leg else 0
        c.sphere(ex, hy - 11 + wig, 2.6, 6.2)
        c.sphere(ex, hy - 10.5 + wig, 1.2, 4.0, tones=("C", "C", "C", "C", "C"), outline=None)
    # 솜꼬리(옆)
    if side: c.sphere(7, 25 + dy, 2.5, 2.5, tones=TONES_H)
    # 발
    if sit:
        c.sphere(12, 29.5, 3.5, 1.6); c.sphere(20, 29.5, 3.5, 1.6)
    else:
        c.sphere(12 + (1 if leg > 0 else 0), 29 + (-1 if leg > 0 else 0), 3, 2)
        c.sphere(20 + (-1 if leg < 0 else 0), 29 + (-1 if leg < 0 else 0), 3, 2)
    # 몸
    c.sphere(16, 24 + dy, 6.5, 5.5)
    c.sphere(16, 25 + dy, 4, 3.3, tones=TONES_BELLY, outline=None)
    # 머리
    c.sphere(16, hy, 9.5, 8.5)
    # 얼굴
    look = (0, -1) if eyes == "up" else (0, 0)
    eye(c, 11 + fx, hy - 2, closed=(eyes == "closed"), look=look)
    eye(c, 18 + fx, hy - 2, closed=(eyes == "closed"), look=look)
    nose(c, 15 + fx, hy + 2, k="C", w=2)
    mouth(c, 16 + fx, hy + 3, open_=mouth_open)
    if not mouth_open:
        c.put(15 + fx, hy + 4, "W"); c.put(16 + fx, hy + 4, "W")
    cheeks(c, 9 + fx, 21 + fx, hy + 2)
    return c


def build():
    return frames8(lambda **k: draw(**k), lambda **k: draw(**k))
