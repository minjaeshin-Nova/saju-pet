"""원숭이(申). 하트형 노란 얼굴판, 양옆 둥근 귀, 두 팔, 위로 말린 긴 꼬리."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from sprite_engine import Canvas, eye, nose, mouth, cheeks, frames8, TONES_BELLY


def draw(leg=0, bob=0, mouth_open=False, eyes="open", sit=False, side=False) -> Canvas:
    c = Canvas()
    dy = 2 if sit else 0
    fx = 3 if side else 0
    hy = 13 + dy + bob
    c.shadow(16, 30.5, 8, 1.6)
    # 꼬리(옆): 등 뒤에서 위로 말림
    if side:
        for (x, y) in ((8, 25 + dy), (6, 22 + dy), (5, 19 + dy), (6, 16 + dy), (8, 14 + dy), (10, 14 + dy)):
            c.sphere(x, y, 1.6, 1.6)
    # 발
    if sit:
        c.sphere(12, 29.5, 3.5, 1.6); c.sphere(20, 29.5, 3.5, 1.6)
    else:
        c.sphere(12 + (1 if leg > 0 else 0), 29 + (-1 if leg > 0 else 0), 3, 2)
        c.sphere(20 + (-1 if leg < 0 else 0), 29 + (-1 if leg < 0 else 0), 3, 2)
    # 몸·배
    c.sphere(16, 24 + dy, 6.5, 5.5)
    c.sphere(16, 25 + dy, 4, 3.3, tones=TONES_BELLY, outline=None)
    # 팔(내림) + 손
    c.sphere(9.5, 24 + dy, 2, 3.6); c.sphere(22.5, 24 + dy, 2, 3.6)
    c.sphere(9.5, 27.5 + dy, 1.8, 1.4, tones=TONES_BELLY); c.sphere(22.5, 27.5 + dy, 1.8, 1.4, tones=TONES_BELLY)
    # 귀(머리 뒤)
    c.sphere(6, hy - 1, 3, 3); c.sphere(26, hy - 1, 3, 3)
    c.sphere(6, hy - 1, 1.5, 1.5, tones=TONES_BELLY, outline=None); c.sphere(26, hy - 1, 1.5, 1.5, tones=TONES_BELLY, outline=None)
    # 머리
    c.sphere(16, hy, 9.5, 8.5)
    # 하트형 얼굴판
    c.sphere(13 + fx, hy - 1, 4.4, 4.2, tones=TONES_BELLY, outline=None)
    c.sphere(19 + fx, hy - 1, 4.4, 4.2, tones=TONES_BELLY, outline=None)
    c.sphere(16 + fx, hy + 3, 5.2, 4.2, tones=TONES_BELLY, outline=None)
    # 얼굴
    look = (0, -1) if eyes == "up" else (0, 0)
    eye(c, 11 + fx, hy - 2, closed=(eyes == "closed"), look=look)
    eye(c, 18 + fx, hy - 2, closed=(eyes == "closed"), look=look)
    nose(c, 15 + fx, hy + 3, k="B", w=2)
    mouth(c, 16 + fx, hy + 5, open_=mouth_open)
    cheeks(c, 8 + fx, 22 + fx, hy + 2)
    return c


def build():
    return frames8(lambda **k: draw(**k), lambda **k: draw(**k))
