"""생성 모델이 그린 자세 시트(흰 배경, 3열×2행: 정면 눈뜸·눈감음·웃음 / 측면 서기·왼발 앞·오른발 앞)를
앱용 시트(data/sprites/<동물>.png, 3열×2행, 칸 CELL×CELL, 투명 배경)로 만든다.
흰 배경을 키잉하고, 행·열의 빈 줄로 여섯 덩어리를 찾아, 여섯 개를 같은 배율로 줄여 칸 바닥에 맞춰 놓는다.
사용: make_pose_sheet.py <원본 폴더> [--only dragon,rat] [--cell 320]"""
from __future__ import annotations
import argparse, sys
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data/sprites"
ANIMALS = ["rat", "ox", "tiger", "rabbit", "dragon", "snake", "horse", "goat", "monkey", "rooster", "dog", "pig"]
WHITE = 236


def key_white(im: Image.Image) -> Image.Image:
    """흰 배경 → 투명. 가장자리는 흰 기운만큼 반투명으로."""
    im = im.convert("RGBA"); px = im.load(); w, h = im.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            m = min(r, g, b)
            if m >= WHITE: px[x, y] = (r, g, b, 0)
            elif m >= WHITE - 24: px[x, y] = (r, g, b, int(a * (WHITE - m) / 24))
    return im


def runs(profile: list[int], min_gap: int) -> list[tuple[int, int]]:
    """0이 아닌 구간들(빈 줄 min_gap 이상이면 끊음)."""
    out = []; start = None; gap = 0
    for i, v in enumerate(profile):
        if v > 0:
            if start is None: start = i
            gap = 0; end = i
        elif start is not None:
            gap += 1
            if gap >= min_gap: out.append((start, end)); start = None
    if start is not None: out.append((start, end))
    return out


def segments(im: Image.Image, rows=2, cols=3) -> list[Image.Image] | None:
    a = im.getchannel("A"); w, h = im.size; px = a.load()
    rowp = [sum(1 for x in range(w) if px[x, y] > 8) for y in range(h)]
    rr = [r for r in runs(rowp, 12) if r[1] - r[0] > h * 0.12]
    if len(rr) != rows: print("  행", len(rr), rr); return None
    cells = []
    for (y0, y1) in rr:
        band = im.crop((0, y0, w, y1 + 1)); bp = band.getchannel("A").load(); bw, bh = band.size
        colp = [sum(1 for y in range(bh) if bp[x, y] > 8) for x in range(bw)]
        cc = [c for c in runs(colp, 12) if c[1] - c[0] > w * 0.06]
        if len(cc) != cols: print("  열", len(cc), cc); return None
        for (x0, x1) in cc: cells.append(band.crop((x0, 0, x1 + 1, bh)).crop(band.crop((x0, 0, x1 + 1, bh)).getbbox()))
    return cells


def build(src: Path, cell: int) -> Image.Image | None:
    im = key_white(Image.open(src))
    parts = segments(im)
    if parts is None: return None
    k = (cell * 0.90) / max(max(p.size) for p in parts)   # 여섯 개 같은 배율, 가장 큰 것이 칸의 90%
    sheet = Image.new("RGBA", (cell * 3, cell * 2), (0, 0, 0, 0))
    for i, p in enumerate(parts):
        q = p.resize((max(1, round(p.width * k)), max(1, round(p.height * k))), Image.LANCZOS)
        x = (i % 3) * cell + (cell - q.width) // 2; y = (i // 3) * cell + int(cell * 0.95) - q.height   # 바닥 5% 위
        sheet.alpha_composite(q, (x, y))
    return sheet


def main() -> int:
    ap = argparse.ArgumentParser(); ap.add_argument("src"); ap.add_argument("--only", default=""); ap.add_argument("--cell", type=int, default=320)
    a = ap.parse_args(); src = Path(a.src)
    names = a.only.split(",") if a.only else ANIMALS
    bad = []
    for n in names:
        f = src / f"{n}.png"
        if not f.exists(): print(n, "원본 없음"); bad.append(n); continue
        s = build(f, a.cell)
        if s is None: print(n, "분할 실패"); bad.append(n); continue
        s.save(OUT / f"{n}.png"); print(n, "ok", s.size)
    if bad: print("실패:", ", ".join(bad)); return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
