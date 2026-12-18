"""README·안내 페이지용 그림: docs/animals-strip.png(12종 앞모습 서기), docs/colors-strip.png(용 × 오행 5색), docs/walk-strip.png(용 옆 걷기 3프레임)."""
from __future__ import annotations
import sys
from pathlib import Path
from PIL import Image
sys.path.insert(0, str(Path(__file__).resolve().parent))
from make_sprite import CELL, BRANCH_ANIMAL, ELEMENT_PALETTES, recolor

ROOT = Path(__file__).resolve().parent.parent
S = 3


def cell(sheet: Image.Image, row: int, col: int) -> Image.Image:
    return sheet.crop((col * CELL, row * CELL, col * CELL + CELL, row * CELL + CELL)).resize((CELL * S, CELL * S), Image.NEAREST)


def main() -> int:
    docs = ROOT / "docs"; docs.mkdir(exist_ok=True)
    sheets = {a: Image.open(ROOT / "data/sprites" / f"{a}.png").convert("RGBA") for a in BRANCH_ANIMAL.values() if (ROOT / "data/sprites" / f"{a}.png").exists()}
    order = [a for a in BRANCH_ANIMAL.values() if a in sheets]
    strip = Image.new("RGBA", (CELL * S * len(order), CELL * S), (0, 0, 0, 0))
    for i, a in enumerate(order): strip.alpha_composite(cell(sheets[a], 0, 1), (i * CELL * S, 0))
    strip.save(docs / "animals-strip.png")
    els = list(ELEMENT_PALETTES)
    colors = Image.new("RGBA", (CELL * S * len(els), CELL * S), (0, 0, 0, 0))
    for j, el in enumerate(els): colors.alpha_composite(cell(recolor(sheets["dragon"], el), 0, 1), (j * CELL * S, 0))
    colors.save(docs / "colors-strip.png")
    walk = Image.new("RGBA", (CELL * S * 3, CELL * S), (0, 0, 0, 0))
    for i, col in enumerate((0, 1, 2)): walk.alpha_composite(cell(sheets["dragon"], 2, col), (i * CELL * S, 0))
    walk.save(docs / "walk-strip.png")
    print("wrote", len(order), "animals;", strip.size, colors.size, walk.size)
    return 0


if __name__ == "__main__":
    sys.exit(main())
