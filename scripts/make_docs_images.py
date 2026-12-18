"""README·안내 페이지용 그림. 앱(Sprite.swift)과 같은 식으로 그림 한 장에 오행 색을 입히고 자세를 만든다.
docs/animals-strip.png(12종 옆모습) · front-strip.png(12종 정면, 뱀·양은 몸 그림) · colors-strip.png(용 × 오행 5색) · walk-strip.png(용 통통 뛰기 3프레임) · sprite-zoo.png(12종 × 5색)."""
from __future__ import annotations
import colorsys, json, math, sys
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
SPR = ROOT / "data/sprites"
ANIMALS = ["rat", "ox", "tiger", "rabbit", "dragon", "snake", "horse", "goat", "monkey", "rooster", "dog", "pig"]
ELEMENTS = ["wood", "fire", "earth", "metal", "water"]
S = 128          # 칸(pt)


def _wrap(d: float) -> float:
    x = d % 1.0
    return x - 1.0 if x > 0.5 else x


def tint(im: Image.Image, element: str, T: dict) -> Image.Image:
    """Sprite.swift tinted() 와 같은 식: 주조색 → 목표 hue, 나머지는 차이×spread."""
    e = T["elements"][element]; min_sat = T.get("minSat", 0.12); spread = T.get("spread", 0.3)
    im = im.convert("RGBA"); px = im.load(); w, h = im.size
    hls = {}; bins = [0.0] * 24
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a == 0: continue
            hh, l, s = colorsys.rgb_to_hls(r / 255, g / 255, b / 255)
            if s < min_sat: continue
            wgt = s * a / 255; bins[min(23, int(hh * 24))] += wgt; hls[(x, y)] = (hh, l, s, wgt)
    if not hls: return im
    k = max(range(24), key=lambda i: bins[i]); center = (k + 0.5) / 24
    sx = sy = 0.0
    for hh, _, _, wgt in hls.values():
        if abs(_wrap(hh - center)) <= 1 / 24: sx += wgt * math.cos(hh * 2 * math.pi); sy += wgt * math.sin(hh * 2 * math.pi)
    dom = (math.atan2(sy, sx) / (2 * math.pi)) % 1.0
    for (x, y), (hh, l, s, _) in hls.items():
        h2 = (e["hue"] / 360 + _wrap(hh - dom) * spread) % 1.0
        r2, g2, b2 = colorsys.hls_to_rgb(h2, min(1, max(0, l + e.get("light", 0))), min(1, s * e.get("sat", 1)))
        px[x, y] = (int(r2 * 255 + 0.5), int(g2 * 255 + 0.5), int(b2 * 255 + 0.5), px[x, y][3])
    return im


def pose(im: Image.Image, rot: float = 0, sx: float = 1, sy: float = 1, dy: float = 0, flip: bool = False, k: float = 0.78, shadow: float = 1.0) -> Image.Image:
    """앱 fit() + Motion 의 한 칸: 발밑 그림자(배율 shadow) + k 배 그림을 바닥 7% 위에, 기울임·눌림·띄움."""
    cell = max(im.size)
    out = Image.new("RGBA", (cell, cell), (0, 0, 0, 0))
    sh = Image.new("RGBA", (cell, cell), (0, 0, 0, 0))
    sw, shh = cell * 0.6 * shadow, cell * 0.07 * shadow
    ImageDraw.Draw(sh).ellipse((cell / 2 - sw / 2, cell * 0.93 - shh / 2, cell / 2 + sw / 2, cell * 0.93 + shh / 2), fill=(0, 0, 0, int(41 * (0.6 + 0.4 * shadow))))
    out.alpha_composite(sh)
    body = im.resize((round(im.width * k * sx), round(im.height * k * sy)), Image.LANCZOS)
    if rot: body = body.rotate(rot, resample=Image.BICUBIC, expand=True, center=(body.width / 2, body.height))
    layer = Image.new("RGBA", (cell, cell), (0, 0, 0, 0))
    bx = round((cell - body.width) / 2); by = round(cell * (1 - 0.07 - dy) - body.height)
    layer.alpha_composite(body, (bx, by))
    if flip: layer = layer.transpose(Image.FLIP_LEFT_RIGHT)
    out.alpha_composite(layer)
    return out.resize((S, S), Image.LANCZOS)


def main() -> int:
    docs = ROOT / "docs"; docs.mkdir(exist_ok=True)
    T = json.loads((SPR / "tints.json").read_text())
    src = {a: Image.open(SPR / f"{a}.png").convert("RGBA") for a in ANIMALS}
    strip = Image.new("RGBA", (S * len(ANIMALS), S), (0, 0, 0, 0))
    for i, a in enumerate(ANIMALS): strip.alpha_composite(pose(src[a]), (i * S, 0))
    strip.save(docs / "animals-strip.png")
    colors = Image.new("RGBA", (S * len(ELEMENTS), S), (0, 0, 0, 0))
    for j, el in enumerate(ELEMENTS): colors.alpha_composite(pose(tint(src["dragon"].copy(), el, T)), (j * S, 0))
    colors.save(docs / "colors-strip.png")
    walk = Image.new("RGBA", (S * 3, S), (0, 0, 0, 0))
    for i, (sx, sy, dy, sh) in enumerate(((1.05, 0.94, 0, 1.0), (1.0, 1.0, 0.06, 0.75), (0.95, 1.06, 0.085, 0.65))):
        walk.alpha_composite(pose(src["dragon"], rot=-4, sx=sx, sy=sy, dy=dy, flip=True, shadow=sh), (i * S, 0))
    walk.save(docs / "walk-strip.png")
    front = Image.new("RGBA", (S * len(ANIMALS), S), (0, 0, 0, 0))
    for i, a in enumerate(ANIMALS):
        fp = SPR / f"{a}-face.png"
        front.alpha_composite(pose(Image.open(fp).convert("RGBA"), k=0.70) if fp.exists() else pose(src[a]), (i * S, 0))
    front.save(docs / "front-strip.png")
    zoo = Image.new("RGBA", (S * len(ANIMALS), S * len(ELEMENTS)), (250, 250, 250, 255))
    for j, el in enumerate(ELEMENTS):
        for i, a in enumerate(ANIMALS): zoo.alpha_composite(pose(tint(src[a].copy(), el, T)), (i * S, j * S))
    zoo.save(docs / "sprite-zoo.png")
    print("wrote", strip.size, front.size, colors.size, walk.size, zoo.size)
    return 0


if __name__ == "__main__":
    sys.exit(main())
