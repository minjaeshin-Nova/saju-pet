"""README·안내 페이지용 그림. 자세 시트(data/sprites/<동물>.png, 3열×2행)에서 칸을 꺼내고, 앱(Sprite.swift)과 같은 식으로 오행 색을 입힌다.
docs/animals-strip.png(12종 측면 서기) · front-strip.png(12종 정면) · colors-strip.png(용 × 오행 5색) · walk-strip.png(용 왼발·서기·오른발) · sprite-zoo.png(12종 정면 × 5색)."""
from __future__ import annotations
import colorsys, json, math, sys
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
SPR = ROOT / "data/sprites"
ANIMALS = ["rat", "ox", "tiger", "rabbit", "dragon", "snake", "horse", "goat", "monkey", "rooster", "dog", "pig"]
ELEMENTS = ["wood", "fire", "earth", "metal", "water"]
S = 128          # 칸(pt)
FRONT_OPEN, FRONT_CLOSED, FRONT_HAPPY, SIDE_STAND, SIDE_A, SIDE_B = range(6)


def _wrap(d: float) -> float:
    x = d % 1.0
    return x - 1.0 if x > 0.5 else x


def tint(im: Image.Image, element: str, T: dict) -> Image.Image:
    """Sprite.swift tinted() 와 같은 식: 주조색 → 목표 hue, 나머지는 차이×spread. 시트 전체에 한 번 적용해 여섯 칸이 같은 색이 되게."""
    e = T["elements"][element]; min_sat = T.get("minSat", 0.12); spread = T.get("spread", 0.3); grey_sat = T.get("greySat", 0.35)
    im = im.convert("RGBA"); px = im.load(); w, h = im.size
    hls = {}; bins = [0.0] * 24
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a == 0: continue
            hh, l, s = colorsys.rgb_to_hls(r / 255, g / 255, b / 255)
            if s < min_sat:
                if 0.25 < l < 0.86: hls[(x, y)] = (hh, l, s, -1)   # 회색 몸 → 옅게
                continue
            wgt = a / 255; bins[min(23, int(hh * 24))] += wgt; hls[(x, y)] = (hh, l, s, wgt)
    if not any(w > 0 for *_, w in hls.values()): dom = 0.0
    else:
      k = max(range(24), key=lambda i: bins[i]); center = (k + 0.5) / 24
      sx = sy = 0.0
      for hh, _, _, wgt in hls.values():
          if wgt > 0 and abs(_wrap(hh - center)) <= 1 / 24: sx += wgt * math.cos(hh * 2 * math.pi); sy += wgt * math.sin(hh * 2 * math.pi)
      dom = (math.atan2(sy, sx) / (2 * math.pi)) % 1.0
    for (x, y), (hh, l, s, wgt) in hls.items():
        h2 = (e["hue"] / 360 + _wrap(hh - dom) * spread) % 1.0 if wgt > 0 else e["hue"] / 360
        s2 = min(1, s * e.get("sat", 1)) if wgt > 0 else grey_sat * e.get("sat", 1)
        r2, g2, b2 = colorsys.hls_to_rgb(h2, min(1, max(0, l + e.get("light", 0))), s2)
        px[x, y] = (int(r2 * 255 + 0.5), int(g2 * 255 + 0.5), int(b2 * 255 + 0.5), px[x, y][3])
    return im


def cell(sheet: Image.Image, i: int) -> Image.Image:
    c = sheet.width // 3
    return sheet.crop(((i % 3) * c, (i // 3) * c, (i % 3 + 1) * c, (i // 3 + 1) * c))


def fit(im: Image.Image, flip: bool = False, shadow: float = 1.0) -> Image.Image:
    """앱 PetView 처럼 발밑 그림자 + 칸 그림을 S 크기로."""
    out = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    sw, shh = S * 0.6 * shadow, S * 0.07 * shadow
    ImageDraw.Draw(out).ellipse((S / 2 - sw / 2, S * 0.93 - shh / 2, S / 2 + sw / 2, S * 0.93 + shh / 2), fill=(0, 0, 0, int(41 * (0.6 + 0.4 * shadow))))
    q = im.resize((S, S), Image.LANCZOS)
    if flip: q = q.transpose(Image.FLIP_LEFT_RIGHT)
    out.alpha_composite(q)
    return out


def main() -> int:
    docs = ROOT / "docs"; docs.mkdir(exist_ok=True)
    T = json.loads((SPR / "tints.json").read_text())
    src = {a: Image.open(SPR / f"{a}.png").convert("RGBA") for a in ANIMALS}
    def strip(idx: int, name: str) -> Image.Image:
        im = Image.new("RGBA", (S * len(ANIMALS), S), (0, 0, 0, 0))
        for i, a in enumerate(ANIMALS): im.alpha_composite(fit(cell(src[a], idx)), (i * S, 0))
        im.save(docs / name); return im
    animals = strip(SIDE_STAND, "animals-strip.png"); front = strip(FRONT_OPEN, "front-strip.png")
    tinted = {el: tint(src["dragon"].copy(), el, T) for el in ELEMENTS}
    colors = Image.new("RGBA", (S * len(ELEMENTS), S), (0, 0, 0, 0))
    for j, el in enumerate(ELEMENTS): colors.alpha_composite(fit(cell(tinted[el], FRONT_OPEN)), (j * S, 0))
    colors.save(docs / "colors-strip.png")
    walk = Image.new("RGBA", (S * 3, S), (0, 0, 0, 0))
    for i, idx in enumerate((SIDE_A, SIDE_STAND, SIDE_B)): walk.alpha_composite(fit(cell(src["dragon"], idx)), (i * S, 0))
    walk.save(docs / "walk-strip.png")
    zoo = Image.new("RGBA", (S * len(ANIMALS), S * len(ELEMENTS)), (250, 250, 250, 255))
    for j, el in enumerate(ELEMENTS):
        for i, a in enumerate(ANIMALS): zoo.alpha_composite(fit(cell(tint(src[a].copy(), el, T), FRONT_OPEN)), (i * S, j * S))
    zoo.save(docs / "sprite-zoo.png")
    print("wrote", animals.size, front.size, colors.size, walk.size, zoo.size)
    return 0


if __name__ == "__main__":
    sys.exit(main())
