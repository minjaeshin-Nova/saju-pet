"""뱀(巳). 다리 없이 똬리 위에 큰 둥근 머리, 갈라진 혀, 가늘게 뜬 눈."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from sprite_engine import Canvas, eye, mouth, cheeks, frames8, TONES_BELLY


def draw(leg=0, bob=0, mouth_open=False, eyes="open", sit=False, side=False) -> Canvas:
    c = Canvas()
    dy = 2 if sit else 0
    fx = 3 if side else 0
    sx = (1 if leg > 0 else -1 if leg < 0 else 0)   # 걷기: 똬리 좌우
    hy = 12 + dy + bob
    c.shadow(16, 30.5, 9.5, 1.6)
    # 똬리(아래부터 위로 겹침)
    flat = 0.75 if sit else 1.0
    c.sphere(16 - sx, 27, 9.5, 3.6 * flat)
    c.sphere(16 + sx, 23.5 + dy * 0.5, 8, 3.4 * flat)
    c.sphere(16 - sx, 20.5 + dy, 6.5, 3.0 * flat)
    # 배 줄(똬리 앞면)
    for (cy, rx) in ((27, 7), (23.5 + dy * 0.5, 5.5)):
        for x in range(int(16 - rx), int(16 + rx) + 1):
            y = int(cy + 1)
            if c.get(x, y) in ("R", "r", "L"): c.put(x, y, "Y")
    # 머리
    c.sphere(16, hy, 9.5, 8)
    # 얼굴(눈은 가늘게)
    look = (0, -1) if eyes == "up" else (0, 0)
    eye(c, 11 + fx, hy - 2, h=3, closed=(eyes == "closed"), look=look)
    eye(c, 18 + fx, hy - 2, h=3, closed=(eyes == "closed"), look=look)
    c.put(15 + fx, hy + 2, "D"); c.put(17 + fx, hy + 2, "D")
    if mouth_open:
        mouth(c, 16 + fx, hy + 4, open_=True, w=3)
    else:
        for x in range(14 + fx, 19 + fx): c.put(x, hy + 4, "B")
    # 혀(갈라짐)
    c.put(16 + fx, hy + 5, "C"); c.put(16 + fx, hy + 6, "C"); c.put(15 + fx, hy + 7, "C"); c.put(17 + fx, hy + 7, "C")
    cheeks(c, 8 + fx, 22 + fx, hy + 2)
    return c


def build():
    return frames8(lambda **k: draw(**k), lambda **k: draw(**k))
