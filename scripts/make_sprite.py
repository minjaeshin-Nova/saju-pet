"""동물 스프라이트 생성기: 48×48 칸, 부품(타원·다각형)을 겹쳐 그리고 외곽선·그림자·하이라이트를 자동으로 입힌다.
시트 규격은 v1과 같다(8열×3행: 행0 앞·행1 앞·행2 옆(오른쪽), 열 0 걷기A·1 서기·2 걷기B·3 말하기(입 벌림)·4 말하기(입 닫음)·5 생각(눈 감음)·6 생각(위 봄)·7 앉기).
색은 의미 키(K 외곽, R 몸, r 그림자, D 진한 그림자, P 하이라이트, Y 배, y 배 그림자, M 포인트, W 흰, B 검정, H 뿔, h 뿔 그림자, O 주황, I 입속, C 볼)로 그리고 palettes.json 으로 오행 색을 치환한다.
사용: make_sprite.py [dragon|--all] [--preview]"""
from __future__ import annotations
import json, sys
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
CELL, COLS, ROWS = 48, 8, 3

PAL = {
    "K": (58, 22, 18), "R": (224, 68, 46), "r": (176, 42, 28), "D": (122, 26, 20), "P": (246, 128, 96),
    "Y": (247, 203, 108), "y": (214, 160, 70), "M": (142, 31, 22), "W": (255, 255, 255), "B": (28, 24, 30),
    "H": (244, 229, 198), "h": (198, 174, 132), "O": (242, 140, 40), "I": (110, 24, 20), "C": (240, 120, 120),
}


# ── 캔버스: 키 문자 격자 ───────────────────────────────────
class Canvas:
    def __init__(self):
        self.g = [["."] * CELL for _ in range(CELL)]
        self.light = (-1, -1)  # 빛: 좌상

    def inside(self, x, y): return 0 <= x < CELL and 0 <= y < CELL

    def put(self, x, y, k):
        if self.inside(x, y): self.g[y][x] = k

    def get(self, x, y): return self.g[y][x] if self.inside(x, y) else "."

    @staticmethod
    def mask_ellipse(cx, cy, rx, ry):
        m = set()
        for y in range(int(cy - ry) - 1, int(cy + ry) + 2):
            for x in range(int(cx - rx) - 1, int(cx + rx) + 2):
                if rx > 0 and ry > 0 and ((x + 0.5 - cx) / rx) ** 2 + ((y + 0.5 - cy) / ry) ** 2 <= 1.0:
                    m.add((x, y))
        return m

    @staticmethod
    def mask_poly(pts):
        im = Image.new("1", (CELL, CELL), 0); ImageDraw.Draw(im).polygon(pts, fill=1)
        px = im.load()
        return {(x, y) for y in range(CELL) for x in range(CELL) if px[x, y]}

    @staticmethod
    def mask_rect(x0, y0, x1, y1):
        return {(x, y) for y in range(y0, y1 + 1) for x in range(x0, x1 + 1)}

    def part(self, mask, fill="R", shade="r", deep=None, hi="P", outline="K", shade_w=2, hi_w=1, outline_on=True, hi_on=True, shade_on=True):
        """부품 하나: 외곽선(바깥 1px) → 채움 → 그림자(우하단 안쪽 띠) → 하이라이트(좌상단 안쪽 1px). 빛은 좌상단."""
        if not mask: return
        xs = [p[0] for p in mask]; ys = [p[1] for p in mask]
        cx = (min(xs) + max(xs)) / 2; cy = (min(ys) + max(ys)) / 2
        if outline_on:
            for (x, y) in mask:
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    if (x + dx, y + dy) not in mask: self.put(x + dx, y + dy, outline)
        for (x, y) in mask: self.put(x, y, fill)
        if shade_on:
            for (x, y) in mask:
                below = (x, y + shade_w) not in mask
                right = (x + shade_w, y) not in mask and x > cx
                diag = (x + shade_w, y + shade_w) not in mask and (x > cx or y > cy)
                if below or right or diag:
                    self.put(x, y, shade)
            if deep:
                for (x, y) in mask:
                    if ((x, y + 1) not in mask and y > cy) or ((x + 1, y + 1) not in mask and x > cx and y > cy):
                        self.put(x, y, deep)
        if hi_on:
            for (x, y) in mask:
                if y < cy and (x - hi_w, y - hi_w) not in mask and self.get(x, y) == fill:
                    self.put(x, y, hi)

    def pixels(self, items):
        for x, y, k in items: self.put(x, y, k)

    def flip(self):
        c = Canvas(); c.g = [row[::-1] for row in self.g]; return c

    def shifted(self, dx, dy):
        c = Canvas()
        for y in range(CELL):
            for x in range(CELL):
                k = self.g[y][x]
                if k != ".": c.put(x + dx, y + dy, k)
        return c


# ── 공통 그리기 도구 ─────────────────────────────────────
def eye(c: Canvas, x, y, look=(0, 0), closed=False, size=3):
    """x,y = 눈 좌상단. size 3: 흰자 3×4, 동공 2×2, 하이라이트 1px."""
    if closed:
        for i in range(size): c.put(x + i, y + 2, "K")
        return
    for j in range(size + 1):
        for i in range(size):
            c.put(x + i, y + j, "W")
    px, py = x + 1 + look[0], y + 1 + look[1]
    for j in range(2):
        for i in range(2):
            c.put(px + i, py + j, "B")
    c.put(px, py, "W")
    # 눈 외곽선(위·옆 1px)
    for i in range(-1, size + 1):
        if c.get(x + i, y - 1) in ("R", "r", "P"): c.put(x + i, y - 1, "K")


def mouth(c: Canvas, x0, x1, y, open_=False, depth=3):
    for x in range(x0, x1 + 1): c.put(x, y, "K")
    if open_:
        for j in range(1, depth + 1):
            for x in range(x0 + 1, x1):
                c.put(x, y + j, "I")
        for x in range(x0, x1 + 1): c.put(x, y + depth + 1, "K")
        c.put(x0, y + 1, "K"); c.put(x1, y + 1, "K")
        c.put(x0 + 1, y + 1, "W"); c.put(x1 - 1, y + 1, "W")  # 이빨


def cheeks(c: Canvas, lx, rx, y):
    for x in (lx, lx + 1): c.put(x, y, "C")
    for x in (rx, rx + 1): c.put(x, y, "C")


# ── 용 ───────────────────────────────────────────────────
def dragon_front(leg=0, wing=0, mouth_open=False, eyes="open", sit=False) -> Canvas:
    c = Canvas()
    dy = 2 if sit else 0
    # 날개(뒤): 양쪽 박쥐 날개
    for side in (-1, 1):
        base_x = 24 + side * 9
        pts = [(base_x, 26 + dy + wing), (base_x + side * 12, 14 + dy + wing), (base_x + side * 14, 22 + dy + wing), (base_x + side * 11, 24 + dy + wing),
               (base_x + side * 13, 30 + dy + wing), (base_x + side * 7, 29 + dy + wing), (base_x + side * 3, 33 + dy + wing)]
        c.part(Canvas.mask_poly(pts), fill="M", shade="D", hi="r", outline="K", shade_w=1)
        # 날개 뼈대
        for (x, y) in [(base_x + side * 4, 23 + dy + wing), (base_x + side * 8, 19 + dy + wing), (base_x + side * 6, 27 + dy + wing)]:
            c.put(x, y, "K")
    # 꼬리(옆으로 삐죽)
    tail = Canvas.mask_poly([(29, 40 + dy), (38, 37 + dy), (41, 33 + dy), (40, 38 + dy), (34, 42 + dy)])
    c.part(tail, fill="r", shade="D", hi="R", shade_w=1)
    c.part(Canvas.mask_ellipse(41.5, 33.5 + dy, 2.5, 2.5), fill="O", shade="y", hi="Y", shade_w=1)
    # 다리(앞발 두 개)
    if sit:
        for x0 in (14, 27):
            c.part(Canvas.mask_ellipse(x0 + 3.5, 43.5, 4.5, 2.0), fill="R", shade="r", hi="P", shade_w=1)
    else:
        for i, x0 in enumerate((15, 27)):
            off = (leg if i == 0 else -leg)
            c.part(Canvas.mask_rect(x0 + off, 36, x0 + 5 + off, 44), fill="R", shade="r", hi="P", shade_w=1)
            c.part(Canvas.mask_ellipse(x0 + 3 + off, 44.5, 4.0, 1.8), fill="R", shade="r", hi="P", shade_w=1)
            for t in range(3): c.put(x0 + off + 1 + t * 2, 46, "K")  # 발톱
    # 몸통
    body = Canvas.mask_ellipse(24, 33 + dy, 10, 9)
    c.part(body, fill="R", shade="r", deep="D", hi="P", shade_w=2)
    # 배
    belly = Canvas.mask_ellipse(24, 35 + dy, 6.5, 6.5)
    c.part(belly, fill="Y", shade="y", hi="W", outline_on=False, shade_w=2)
    for y in range(31 + dy, 41 + dy, 3):  # 배 줄
        for x in range(20, 29):
            if (x, y) in belly and (x, y + 1) in belly: c.put(x, y, "y")
    # 머리
    head = Canvas.mask_ellipse(24, 18 + dy, 12, 10.5)
    c.part(head, fill="R", shade="r", deep="D", hi="P", shade_w=2)
    # 뿔
    for side in (-1, 1):
        hx = 24 + side * 7
        horn = Canvas.mask_poly([(hx - 2, 10 + dy), (hx + side * 1, 3 + dy), (hx + 2, 10 + dy)])
        c.part(horn, fill="H", shade="h", hi="W", shade_w=1)
    # 콧구멍·주둥이
    snout = Canvas.mask_ellipse(24, 23 + dy, 6, 3.5)
    c.part(snout, fill="P", shade="R", hi="P", outline_on=False, shade_w=1, hi_on=False)
    c.put(22, 22 + dy, "K"); c.put(26, 22 + dy, "K")
    # 눈
    look = (0, 0) if eyes != "up" else (0, -1)
    eye(c, 17, 14 + dy, look=look, closed=(eyes == "closed"))
    eye(c, 28, 14 + dy, look=look, closed=(eyes == "closed"))
    cheeks(c, 15, 31, 20 + dy)
    mouth(c, 20, 28, 26 + dy, open_=mouth_open, depth=3)
    return c


def dragon_side(leg=0, wing=0, tail=0, mouth_open=False, eyes="open", sit=False) -> Canvas:
    """오른쪽 보기."""
    c = Canvas()
    dy = 2 if sit else 0
    # 꼬리(왼쪽으로 길게, 끝 화살촉)
    tail_pts = [(14, 34 + dy), (8, 30 + dy + tail), (3, 22 + dy + tail), (5, 21 + dy + tail), (10, 28 + dy + tail), (15, 31 + dy)]
    c.part(Canvas.mask_poly(tail_pts), fill="r", shade="D", hi="R", shade_w=1)
    c.part(Canvas.mask_poly([(1, 23 + dy + tail), (5, 17 + dy + tail), (8, 23 + dy + tail), (5, 21 + dy + tail)]), fill="O", shade="y", hi="Y", shade_w=1)
    # 뒷다리(멀리, 어둡게)
    if not sit:
        c.part(Canvas.mask_rect(15 - leg, 37, 20 - leg, 44), fill="r", shade="D", hi="R", shade_w=1)
        c.part(Canvas.mask_ellipse(18 - leg, 44.5, 4.0, 1.8), fill="r", shade="D", hi="R", shade_w=1)
    # 몸통
    body = Canvas.mask_ellipse(23, 34 + dy, 12, 9)
    c.part(body, fill="R", shade="r", deep="D", hi="P", shade_w=2)
    belly = Canvas.mask_ellipse(27, 37 + dy, 8, 5.5)
    c.part(belly, fill="Y", shade="y", hi="W", outline_on=False, shade_w=2)
    for y in range(33 + dy, 43 + dy, 3):
        for x in range(19, 36):
            if (x, y) in belly and (x, y + 1) in belly: c.put(x, y, "y")
    # 날개(몸 위)
    wp = [(18, 29 + dy), (8, 15 + dy + wing), (12, 13 + dy + wing), (17, 20 + dy + wing), (19, 11 + dy + wing), (22, 21 + dy + wing), (27, 16 + dy + wing), (27, 28 + dy)]
    c.part(Canvas.mask_poly(wp), fill="M", shade="D", hi="r", shade_w=1)
    for (x0, y0, x1, y1) in [(18, 28 + dy, 11, 16 + dy + wing), (18, 28 + dy, 19, 13 + dy + wing), (18, 28 + dy, 26, 18 + dy + wing)]:  # 날개 뼈
        n = max(abs(x1 - x0), abs(y1 - y0))
        for t in range(n + 1):
            x = round(x0 + (x1 - x0) * t / n); y = round(y0 + (y1 - y0) * t / n)
            if c.get(x, y) in ("M", "D", "r"): c.put(x, y, "K")
    # 앞다리(가까이)
    if sit:
        c.part(Canvas.mask_ellipse(24, 43.5, 6, 2.2), fill="R", shade="r", hi="P", shade_w=1)
        c.part(Canvas.mask_ellipse(33, 43.5, 5, 2.0), fill="R", shade="r", hi="P", shade_w=1)
    else:
        c.part(Canvas.mask_rect(27 + leg, 37, 32 + leg, 44), fill="R", shade="r", hi="P", shade_w=1)
        c.part(Canvas.mask_ellipse(30 + leg, 44.5, 4.2, 1.8), fill="R", shade="r", hi="P", shade_w=1)
        for t in range(3): c.put(28 + leg + t * 2, 46, "K")
    # 머리(오른쪽 위) + 앞으로 튀어나온 주둥이
    head = Canvas.mask_ellipse(30, 18 + dy, 10.5, 9.5) | Canvas.mask_ellipse(39.5, 22 + dy, 6.5, 4.5)
    c.part(head, fill="R", shade="r", deep="D", hi="P", shade_w=2)
    c.put(44, 20 + dy, "K")  # 콧구멍
    # 뿔 두 개(뒤로 눕힘)
    for hx, hy in ((25, 10 + dy), (30, 9 + dy)):
        c.part(Canvas.mask_poly([(hx, hy + 2), (hx - 5, hy - 4), (hx + 2, hy + 1)]), fill="H", shade="h", hi="W", shade_w=1)
    # 눈(하나, 오른쪽 봄) — 머리 앞쪽 위
    look = (1, 0) if eyes != "up" else (1, -1)
    eye(c, 33, 14 + dy, look=look, closed=(eyes == "closed"))
    cheeks(c, 28, 28, 22 + dy)
    mouth(c, 37, 44, 25 + dy, open_=mouth_open, depth=2)
    return c


def dragon() -> dict[int, list[Canvas]]:
    front = [dragon_front(leg=2, wing=-1), dragon_front(), dragon_front(leg=-2, wing=1),
             dragon_front(mouth_open=True), dragon_front(), dragon_front(eyes="closed"), dragon_front(eyes="up"), dragon_front(sit=True)]
    side = [dragon_side(leg=3, wing=-2, tail=-1), dragon_side(), dragon_side(leg=-3, wing=2, tail=1),
            dragon_side(mouth_open=True), dragon_side(), dragon_side(eyes="closed"), dragon_side(eyes="up"), dragon_side(sit=True)]
    return {0: front, 1: front, 2: side}


CHARACTERS = {"dragon": dragon}


def load_animal_modules() -> None:
    """scripts/animals/<name>.py 의 build() 를 CHARACTERS 에 등록. 여러 사람이 동물을 나눠 그릴 때 파일 충돌을 피한다."""
    import importlib.util
    d = Path(__file__).resolve().parent / "animals"
    if not d.exists(): return
    for f in sorted(d.glob("*.py")):
        if f.name.startswith("_"): continue
        try:
            spec = importlib.util.spec_from_file_location("animals." + f.stem, f)
            mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
            if hasattr(mod, "build"): CHARACTERS[f.stem] = mod.build
        except Exception as e:  # 작성 중인 모듈은 건너뜀
            print(f"warn: animals/{f.name} 로드 실패: {type(e).__name__}: {e}", file=sys.stderr)


load_animal_modules()


# ── 오행 팔레트(기본 火색 키 → 오행 색) ───────────────────
ELEMENT_PALETTES = {
    "fire": {},
    "wood": {"K": (22, 61, 31), "R": (63, 166, 91), "r": (43, 125, 67), "D": (29, 90, 47), "P": (124, 207, 138), "M": (31, 90, 51)},
    "earth": {"K": (74, 46, 16), "R": (227, 179, 65), "r": (184, 134, 43), "D": (138, 95, 26), "P": (243, 212, 122), "M": (168, 115, 31), "Y": (251, 238, 201), "y": (214, 190, 140)},
    "metal": {"K": (58, 58, 64), "R": (233, 233, 236), "r": (185, 185, 194), "D": (142, 142, 154), "P": (255, 255, 255), "M": (169, 169, 180), "Y": (201, 204, 214), "y": (160, 164, 176)},
    "water": {"K": (13, 15, 28), "R": (43, 51, 80), "r": (27, 34, 56), "D": (16, 21, 42), "P": (76, 90, 132), "M": (58, 70, 104), "Y": (143, 163, 200), "y": (108, 127, 163)},
}
STEM_ELEMENT = {"甲": "wood", "乙": "wood", "丙": "fire", "丁": "fire", "戊": "earth", "己": "earth", "庚": "metal", "辛": "metal", "壬": "water", "癸": "water"}
BRANCH_ANIMAL = dict(zip("子丑寅卯辰巳午未申酉戌亥", ["rat", "ox", "tiger", "rabbit", "dragon", "snake", "horse", "goat", "monkey", "rooster", "dog", "pig"]))
ANIMAL_KO = dict(zip(["rat", "ox", "tiger", "rabbit", "dragon", "snake", "horse", "goat", "monkey", "rooster", "dog", "pig"],
                     ["쥐", "소", "호랑이", "토끼", "용", "뱀", "말", "양", "원숭이", "닭", "개", "돼지"]))


def hexs(c): return "#%02x%02x%02x" % c


def write_palettes(path: Path) -> None:
    out = {"_doc": "기본(火) 팔레트 hex → 오행별 hex. 앱(Sprite.swift)과 zoo 가 런타임에 치환한다. 키에 없는 색은 그대로.",
           "stem_element": STEM_ELEMENT, "branch_animal": BRANCH_ANIMAL, "animal_ko": ANIMAL_KO}
    for el, table in ELEMENT_PALETTES.items():
        out[el] = {hexs(PAL[k]): hexs(table.get(k, PAL[k])) for k in PAL}
    path.write_text(json.dumps(out, ensure_ascii=False, indent=1))


def recolor(img: Image.Image, element: str) -> Image.Image:
    table = {PAL[k] + (255,): v + (255,) for k, v in ELEMENT_PALETTES.get(element, {}).items()}
    if not table: return img.copy()
    out = img.copy(); px = out.load()
    for y in range(out.height):
        for x in range(out.width):
            p = px[x, y]
            if p in table: px[x, y] = table[p]
    return out


def zoo(sheets: dict[str, Image.Image], scale: int = 3) -> Image.Image:
    """동물 × 오행: 앞모습 서기·옆모습 서기 두 줄씩."""
    order = [a for a in BRANCH_ANIMAL.values() if a in sheets]
    els = list(ELEMENT_PALETTES)
    W = CELL * scale * len(els); H = CELL * scale * 2 * len(order)
    out = Image.new("RGBA", (W, H), (236, 236, 232, 255))
    for i, a in enumerate(order):
        for j, el in enumerate(els):
            sh = recolor(sheets[a], el)
            for k, (row, col) in enumerate(((0, 1), (2, 1))):
                cell = sh.crop((col * CELL, row * CELL, col * CELL + CELL, row * CELL + CELL)).resize((CELL * scale, CELL * scale), Image.NEAREST)
                out.alpha_composite(cell, (j * CELL * scale, (i * 2 + k) * CELL * scale))
    return out


# ── 출력 ─────────────────────────────────────────────────
def render(frames: dict[int, list[Canvas]]) -> Image.Image:
    img = Image.new("RGBA", (CELL * COLS, CELL * ROWS), (0, 0, 0, 0)); px = img.load()
    for row, lst in frames.items():
        for col, cv in enumerate(lst):
            for y in range(CELL):
                for x in range(CELL):
                    k = cv.g[y][x]
                    if k != ".": px[col * CELL + x, row * CELL + y] = PAL[k] + (255,)
    return img


def preview(img: Image.Image, scale: int = 4) -> Image.Image:
    big = img.resize((img.width * scale, img.height * scale), Image.NEAREST)
    bg = Image.new("RGBA", big.size, (236, 236, 232, 255)); bg.alpha_composite(big)
    d = ImageDraw.Draw(bg)
    for cc in range(1, COLS): d.line([(cc * CELL * scale, 0), (cc * CELL * scale, bg.height)], fill=(205, 205, 200, 255))
    for r in range(1, ROWS): d.line([(0, r * CELL * scale), (bg.width, r * CELL * scale)], fill=(205, 205, 200, 255))
    return bg


def main() -> int:
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    names = list(CHARACTERS) if "--all" in sys.argv else (args or ["dragon"])
    out_dir = ROOT / "data/sprites"; out_dir.mkdir(parents=True, exist_ok=True)
    sheets = {}
    for name in names:
        img = render(CHARACTERS[name]()); sheets[name] = img
        out = out_dir / f"{name}.png"; img.save(out); print("wrote", out, img.size)
        if "--preview" in sys.argv:
            p = ROOT / "out" / f"sprite2-{name}-preview.png"; preview(img).save(p); print("wrote", p)
    if "--all" in sys.argv:
        write_palettes(out_dir / "palettes.json"); print("wrote", out_dir / "palettes.json")
        z = ROOT / "out" / "sprite-zoo.png"; zoo(sheets).save(z); print("wrote", z, "animals", len(sheets))
    return 0


if __name__ == "__main__":
    sys.exit(main())
