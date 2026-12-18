"""양(未). 머리·몸을 덮는 뭉게 털(크림), 작은 얼굴, 뒤로 말린 뿔, 처진 귀."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from sprite_engine import Canvas, eye, nose, mouth, cheeks, frames8, TONES_BELLY, TONES_H

HORN = ("h", "h", "h", "h", "h")


def draw(leg=0, bob=0, mouth_open=False, eyes="open", sit=False, side=False) -> Canvas:
    c = Canvas()
    dy = 2 if sit else 0
    fx = 3 if side else 0
    hy = 13 + dy + bob
    c.shadow(16, 30.5, 8, 1.6)
    # 꼬리(옆): 작은 털 뭉치
    if side: c.sphere(7, 23 + dy, 2.2, 2.2, tones=TONES_H)
    # 발(발굽)
    if sit:
        c.sphere(12, 29.5, 3.5, 1.6, tones=TONES_H); c.sphere(20, 29.5, 3.5, 1.6, tones=TONES_H)
    else:
        c.sphere(12 + (1 if leg > 0 else 0), 29 + (-1 if leg > 0 else 0), 3, 2, tones=TONES_H)
        c.sphere(20 + (-1 if leg < 0 else 0), 29 + (-1 if leg < 0 else 0), 3, 2, tones=TONES_H)
    # 몸 + 뭉게 털
    c.sphere(16, 24 + dy, 6.5, 5.5)
    for (x, y, r) in ((11, 23 + dy, 3.4), (16, 21.5 + dy, 3.6), (21, 23 + dy, 3.4), (12.5, 26.5 + dy, 3.2), (19.5, 26.5 + dy, 3.2), (16, 26 + dy, 3.4)):
        c.sphere(x, y, r, r, tones=TONES_H)
    # 처진 귀(머리 뒤)
    c.sphere(6, hy + 2, 2.2, 3.6)
    c.sphere(26, hy + 2, 2.2, 3.6)
    # 머리(얼굴은 몸 톤)
    c.sphere(16, hy, 9, 8)
    # 머리 위 털 모자
    for (x, y, r) in ((11, hy - 5.5, 3.0), (14.5, hy - 7, 3.0), (17.5, hy - 7, 3.0), (21, hy - 5.5, 3.0), (16, hy - 6, 3.0)):
        c.sphere(x, y, r, r, tones=TONES_H)
    # 뿔(털 옆으로 뒤로 말린 덩어리, 안쪽 말림 점)
    c.sphere(6.5, hy - 5, 2.8, 2.6, tones=HORN); c.sphere(25.5, hy - 5, 2.8, 2.6, tones=HORN)
    c.put(6, hy - 5, "D"); c.put(26, hy - 5, "D")
    # 얼굴
    look = (0, -1) if eyes == "up" else (0, 0)
    eye(c, 11 + fx, hy - 1, closed=(eyes == "closed"), look=look)
    eye(c, 18 + fx, hy - 1, closed=(eyes == "closed"), look=look)
    nose(c, 15 + fx, hy + 3, k="C", w=2)
    mouth(c, 16 + fx, hy + 4, open_=mouth_open)
    cheeks(c, 9 + fx, 21 + fx, hy + 3)
    return c


def build():
    return frames8(lambda **k: draw(**k), lambda **k: draw(**k))
