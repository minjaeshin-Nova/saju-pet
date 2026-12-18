"""동물 스프라이트 생성기(v3): sprite_engine(32×32 구 조명)으로 scripts/animals/<동물>.py 의 build() 를 렌더한다.
시트 규격: 8열×3행(행0 앞·행1 앞·행2 옆(3/4, 오른쪽 보기; 왼쪽은 앱이 반전)).
열: 0 걷기A · 1 서기 · 2 걷기B · 3 말하기(입 벌림) · 4 말하기(입 닫음) · 5 생각(눈 감음) · 6 생각(위 봄) · 7 앉기
오행 색은 ELEMENT_PALETTES(기본 火색 키 → 오행 색)로 치환하고 palettes.json 으로 내보내 앱이 런타임에 쓴다.
사용: make_sprite.py [dragon rabbit …|--all] [--preview]"""
from __future__ import annotations
import json, sys
from pathlib import Path
from PIL import Image, ImageDraw
sys.path.insert(0, str(Path(__file__).resolve().parent))
from sprite_engine import CELL, COLS, ROWS, PAL, ALPHA, Canvas

ROOT = Path(__file__).resolve().parent.parent

# ── 오행 팔레트(기본 火색 키 → 오행 색) ───────────────────
ELEMENT_PALETTES = {
    "fire": {},
    "wood": {"K": (28, 66, 40), "P": (196, 240, 186), "L": (128, 206, 124), "R": (76, 172, 98), "r": (46, 124, 68), "D": (28, 80, 46)},
    "earth": {"K": (84, 54, 20), "P": (255, 234, 176), "L": (246, 208, 116), "R": (228, 180, 74), "r": (184, 134, 48), "D": (128, 88, 30),
              "Q": (255, 250, 236), "Y": (250, 238, 206), "y": (216, 196, 154)},
    "metal": {"K": (64, 64, 74), "P": (255, 255, 255), "L": (246, 246, 249), "R": (224, 224, 230), "r": (180, 180, 192), "D": (132, 132, 148),
              "Q": (242, 242, 248), "Y": (208, 210, 222), "y": (166, 170, 186)},
    "water": {"K": (14, 16, 30), "P": (126, 142, 196), "L": (78, 92, 142), "R": (48, 58, 96), "r": (31, 39, 68), "D": (18, 22, 44),
              "Q": (194, 208, 238), "Y": (152, 170, 212), "y": (106, 124, 170)},
}
STEM_ELEMENT = {"甲": "wood", "乙": "wood", "丙": "fire", "丁": "fire", "戊": "earth", "己": "earth", "庚": "metal", "辛": "metal", "壬": "water", "癸": "water"}
BRANCH_ANIMAL = dict(zip("子丑寅卯辰巳午未申酉戌亥", ["rat", "ox", "tiger", "rabbit", "dragon", "snake", "horse", "goat", "monkey", "rooster", "dog", "pig"]))
ANIMAL_KO = dict(zip(BRANCH_ANIMAL.values(), ["쥐", "소", "호랑이", "토끼", "용", "뱀", "말", "양", "원숭이", "닭", "개", "돼지"]))

CHARACTERS: dict = {}


def load_animal_modules() -> None:
    """scripts/animals/<name>.py 의 build() 를 CHARACTERS 에 등록."""
    import importlib.util
    d = Path(__file__).resolve().parent / "animals"
    if not d.exists(): return
    for f in sorted(d.glob("*.py")):
        if f.name.startswith("_"): continue
        try:
            spec = importlib.util.spec_from_file_location("animals." + f.stem, f)
            mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
            if hasattr(mod, "build"): CHARACTERS[f.stem] = mod.build
        except Exception as e:  # 작성 중이거나 옛 API 모듈은 건너뜀
            print(f"warn: animals/{f.name} 로드 실패: {type(e).__name__}: {e}", file=sys.stderr)


load_animal_modules()


def hexs(c): return "#%02x%02x%02x" % c


def write_palettes(path: Path) -> None:
    out = {"_doc": "기본(火) 팔레트 hex → 오행별 hex. 앱(Sprite.swift)과 zoo 가 런타임에 치환한다. 키에 없는 색은 그대로.",
           "stem_element": STEM_ELEMENT, "branch_animal": BRANCH_ANIMAL, "animal_ko": ANIMAL_KO}
    for el, table in ELEMENT_PALETTES.items():
        out[el] = {hexs(PAL[k]): hexs(table.get(k, PAL[k])) for k in PAL if k != "S"}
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


def render(frames: dict[int, list[Canvas]]) -> Image.Image:
    img = Image.new("RGBA", (CELL * COLS, CELL * ROWS), (0, 0, 0, 0)); px = img.load()
    for row, lst in frames.items():
        for col, cv in enumerate(lst):
            for y in range(CELL):
                for x in range(CELL):
                    k = cv.g[y][x]
                    if k != ".": px[col * CELL + x, row * CELL + y] = PAL[k] + (ALPHA.get(k, 255),)
    return img


def preview(img: Image.Image, scale: int = 5) -> Image.Image:
    big = img.resize((img.width * scale, img.height * scale), Image.NEAREST)
    bg = Image.new("RGBA", big.size, (236, 236, 232, 255)); bg.alpha_composite(big)
    d = ImageDraw.Draw(bg)
    for cc in range(1, COLS): d.line([(cc * CELL * scale, 0), (cc * CELL * scale, bg.height)], fill=(205, 205, 200, 255))
    for r in range(1, ROWS): d.line([(0, r * CELL * scale), (bg.width, r * CELL * scale)], fill=(205, 205, 200, 255))
    return bg


def zoo(sheets: dict[str, Image.Image], scale: int = 4) -> Image.Image:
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


def main() -> int:
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    names = list(CHARACTERS) if "--all" in sys.argv else (args or ["dragon"])
    out_dir = ROOT / "data/sprites"; out_dir.mkdir(parents=True, exist_ok=True)
    sheets = {}
    for name in names:
        if name not in CHARACTERS: print("없음:", name, file=sys.stderr); continue
        img = render(CHARACTERS[name]()); sheets[name] = img
        out = out_dir / f"{name}.png"; img.save(out); print("wrote", out, img.size)
        if "--preview" in sys.argv:
            p = ROOT / "out" / f"sprite-{name}-preview.png"; preview(img).save(p); print("wrote", p)
    if "--all" in sys.argv:
        write_palettes(out_dir / "palettes.json"); print("wrote", out_dir / "palettes.json")
        z = ROOT / "out" / "sprite-zoo.png"; zoo(sheets).save(z); print("wrote", z, "animals", len(sheets))
    return 0


if __name__ == "__main__":
    sys.exit(main())
