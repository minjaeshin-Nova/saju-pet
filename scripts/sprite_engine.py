"""도트 엔진 v3: 32×32 칸, 구(球) 조명으로 부드럽게 음영을 넣는 치비 동물. 참고 화풍: 3D 렌더 기반 펫 스프라이트(큰 둥근 머리, 작은 몸, 짧은 발, 5단계 명암, 얇은 색 외곽선, 발밑 그림자).
시트 규격: 8열×3행(행0 앞, 행1 앞, 행2 옆=앞모습에서 눈·주둥이를 진행 방향으로 옮긴 3/4 모습; 왼쪽은 앱이 반전).
열: 0 걷기A · 1 서기 · 2 걷기B · 3 말하기(입 벌림) · 4 말하기(입 닫음) · 5 생각(눈 감음) · 6 생각(위 봄) · 7 앉기
색 키: 몸 P(하이라이트) L(밝음) R(기본) r(그림자) D(진한) · 배/얼굴 Q(밝음) Y(기본) y(그림자) · K 외곽선 · C 분홍(귀 안·볼) · W 흰 · B 눈/코 · H/h 뿔·발굽 · O 주황 · I 입속 · S 발밑 그림자(반투명)"""
from __future__ import annotations
import math
from PIL import Image, ImageDraw

CELL, COLS, ROWS = 32, 8, 3
PAL = {
    "K": (70, 30, 26), "P": (255, 170, 140), "L": (244, 118, 84), "R": (222, 76, 52), "r": (170, 46, 36), "D": (112, 28, 26),
    "Q": (255, 240, 205), "Y": (247, 210, 140), "y": (204, 158, 96),
    "C": (248, 150, 160), "W": (255, 255, 255), "B": (36, 28, 36), "H": (246, 232, 204), "h": (190, 166, 128),
    "O": (246, 160, 56), "I": (120, 36, 40), "S": (0, 0, 0),
}
ALPHA = {"S": 70}
LIGHT = (-0.45, -0.62, 0.65)
_ln = math.sqrt(sum(v * v for v in LIGHT)); LIGHT = tuple(v / _ln for v in LIGHT)
TONES_BODY = ("P", "L", "R", "r", "D")
TONES_BELLY = ("Q", "Q", "Y", "y", "y")
TONES_H = ("W", "H", "H", "h", "h")


class Canvas:
    def __init__(self):
        self.g = [["."] * CELL for _ in range(CELL)]

    def inside(self, x, y): return 0 <= x < CELL and 0 <= y < CELL
    def put(self, x, y, k):
        if self.inside(x, y): self.g[y][x] = k
    def get(self, x, y): return self.g[y][x] if self.inside(x, y) else "."

    # ── 마스크 ─────────────────────────────────────
    @staticmethod
    def ellipse(cx, cy, rx, ry):
        m = set()
        for y in range(int(cy - ry) - 1, int(cy + ry) + 2):
            for x in range(int(cx - rx) - 1, int(cx + rx) + 2):
                if rx > 0 and ry > 0 and ((x + 0.5 - cx) / rx) ** 2 + ((y + 0.5 - cy) / ry) ** 2 <= 1.0:
                    m.add((x, y))
        return m

    @staticmethod
    def poly(pts):
        im = Image.new("1", (CELL, CELL), 0); ImageDraw.Draw(im).polygon(pts, fill=1)
        px = im.load()
        return {(x, y) for y in range(CELL) for x in range(CELL) if px[x, y]}

    @staticmethod
    def rect(x0, y0, x1, y1):
        return {(x, y) for y in range(y0, y1 + 1) for x in range(x0, x1 + 1)}

    # ── 부품 ─────────────────────────────────────
    def outline(self, mask, k="K"):
        for (x, y) in mask:
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                if (x + dx, y + dy) not in mask: self.put(x + dx, y + dy, k)

    def sphere(self, cx, cy, rx, ry, tones=TONES_BODY, outline="K", mask=None, thresholds=(0.86, 0.62, 0.3, 0.02)):
        """타원을 구처럼 조명. mask를 주면 그 안에서만(머리+주둥이 합집합 등)."""
        m = mask if mask is not None else Canvas.ellipse(cx, cy, rx, ry)
        if outline: self.outline(m, outline)
        t0, t1, t2, t3 = thresholds
        for (x, y) in m:
            nx = (x + 0.5 - cx) / rx; ny = (y + 0.5 - cy) / ry
            nz = math.sqrt(max(0.0, 1.0 - nx * nx - ny * ny))
            i = nx * LIGHT[0] + ny * LIGHT[1] + nz * LIGHT[2]
            k = tones[0] if i > t0 else tones[1] if i > t1 else tones[2] if i > t2 else tones[3] if i > t3 else tones[4]
            self.put(x, y, k)

    def flat(self, mask, fill="R", shade="r", outline="K", shade_dir=(1, 1)):
        """납작 부품(귀·날개·꼬리): 채움 + 우하단 1px 그림자."""
        if outline: self.outline(mask, outline)
        for (x, y) in mask: self.put(x, y, fill)
        for (x, y) in mask:
            if (x + shade_dir[0], y + shade_dir[1]) not in mask: self.put(x, y, shade)

    def shadow(self, cx, cy, rx, ry):
        for (x, y) in Canvas.ellipse(cx, cy, rx, ry):
            if self.get(x, y) == ".": self.put(x, y, "S")

    def flip(self):
        c = Canvas(); c.g = [row[::-1] for row in self.g]; return c


# ── 얼굴 도구 ───────────────────────────────────────
def eye(c: Canvas, x, y, w=3, h=4, closed=False, look=(0, 0)):
    """x,y 좌상단. 검은 타원 눈 + 흰 하이라이트 2점."""
    if closed:
        for i in range(w): c.put(x + i, y + h // 2, "B")
        c.put(x - 1, y + h // 2 - 1, "B"); c.put(x + w, y + h // 2 - 1, "B")
        return
    for j in range(h):
        for i in range(w):
            if (j == 0 or j == h - 1) and (i == 0 or i == w - 1) and w >= 3: continue
            c.put(x + i, y + j, "B")
    c.put(x + look[0], y + look[1], "W")
    c.put(x + w - 1 + look[0], y + h - 2 + look[1], "W") if h >= 4 else None


def nose(c: Canvas, x, y, k="B", w=2):
    for i in range(w): c.put(x + i, y, k)


def mouth(c: Canvas, x, y, open_=False, w=3):
    """x,y = 가운데 위. 닫힘: 작은 w자. 열림: 둥근 구멍."""
    if open_:
        for j in range(3):
            for i in range(-w // 2, w // 2 + 1):
                if j == 0 and abs(i) == w // 2: continue
                c.put(x + i, y + j, "I")
        c.put(x, y + 1, "C")
    else:
        c.put(x - 1, y, "B"); c.put(x + 1, y, "B"); c.put(x, y + 1, "B")


def cheeks(c: Canvas, lx, rx, y):
    for x in (lx, lx + 1): c.put(x, y, "C")
    for x in (rx, rx + 1): c.put(x, y, "C")


def frames8(front, sideways):
    """앞모습·옆모습 생성 함수(kw: leg, bob, mouth_open, eyes, sit)로 8프레임씩 만든다."""
    def seq(f, side):
        return [f(leg=2, bob=-1, side=side), f(side=side), f(leg=-2, bob=-1, side=side),
                f(mouth_open=True, side=side), f(side=side), f(eyes="closed", side=side), f(eyes="up", side=side), f(sit=True, side=side)]
    fr = seq(front, False); sd = seq(sideways, True)
    return {0: fr, 1: fr, 2: sd}
