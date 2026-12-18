"""사주 동물 스프라이트 생성기. ASCII 격자 → data/sprites/<name>.png (8열×3행, 칸 32×32).
행: 0 앞(DOWN) · 1 뒤(UP, 앞과 같음) · 2 옆(RIGHT, LEFT는 앱이 반전)
열: 0 걷기A · 1 서기 · 2 걷기B · 3 말하기(입 벌림) · 4 말하기(입 닫음) · 5 생각(눈 감음) · 6 생각(위 봄) · 7 앉기
사용: make_sprite.py [dragon|rat|…] [--preview] · --all --preview (12종 + palettes.json + out/sprite-zoo.png)"""
from __future__ import annotations
import sys
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
CELL, COLS, ROWS = 32, 8, 3

PAL = {
    "K": (74, 26, 18), "R": (224, 68, 46), "r": (176, 42, 28), "P": (244, 122, 92),
    "Y": (246, 199, 90), "y": (217, 162, 64), "W": (255, 255, 255), "B": (26, 26, 26),
    "H": (243, 227, 195), "h": (201, 176, 138), "M": (142, 31, 22), "O": (242, 140, 40),
    "D": (120, 28, 18),  # 입 속
}

# ── 옆모습(오른쪽 보기) 부품 ───────────────────────────────
SIDE_BODY = """
................................
...................KK..KK.......
..................KHHK.KHhK.....
..................KhHKKKHhK.....
.................KKRRRRRRRKK....
................KRRRRRRRRRRRK...
...............KRRRPPRRRRRRRRK..
...............KRRPRRRRWWBRRRK..
..............KRRRRRRRRWBBRRRRK.
..............KRRRRRRRRRRRRRRRrK
..............KRRRRRRRRRRRRRRRRK
..............KRRRRRRRRRRRRKKKKK
..............KRRRRRRRRRRRRRKWK.
...............KRRRRRRRRRRRRKK..
...........KKKKKKRRRRRRRRRRK....
.........KKRRRRRRKKKRRRRRKKYK...
........KRRRRRRRRRRRKKKKKYYYYK..
........KRRRRRRRRRRRRRRRYYYYYYK.
.......KRRRRRRRRRRRRRRRRYYYYYYK.
.......KRRRRRRRRRRRRRRRRYYYYYYK.
.......KRRRRRRRRRRRRRRRRYYYYYK..
.......KRRRRRRRRRRRRRRRRYYYYYK..
........KRRRRRRRRRRRRRRRYYYYK...
.........KRRRRRRRRRRRRRRYYYK....
..........KKRRRRRRRRRRRKKK......
............KKKKKKKKKKK.........
""".strip("\n").split("\n")

SIDE_LEG = """
KRRRK.
KRRRK.
KRRRK.
KRRRRK
KRRRRK
KKKKKK
""".strip("\n").split("\n")

SIDE_TAIL = """
..KK.....
.KOOK....
.KOOK....
..KrK....
..KrrK...
...KrrK..
....KrrK.
.....KrrK
......Krr
.......Kr
""".strip("\n").split("\n")

SIDE_WING = """
......KK......
.....KMMK.....
....KMMMMK....
...KMMMMMMK...
..KMMMMMMMMK..
.KMMMMMMMMMMK.
.KMMKMMMMKMMK.
..KK.KMMMK.KK.
......KMK.....
.......K......
""".strip("\n").split("\n")

# 머리 변형(옆): (x, y, rows)
SIDE_EYE_CLOSED = (23, 7, ["RRR", "KKK"])
SIDE_EYE_UP = (23, 7, ["WBB", "WWB"])
SIDE_MOUTH_OPEN = (26, 10, ["KKKKKK", "KWWDDK", "KDDDDK", "KKKKK."])

# ── 앞모습 부품 ────────────────────────────────────────────
FRONT_BODY = """
.........KK........KK...........
........KHhK......KhHK..........
........KhHK.KKKK.KHhK..........
.........KKKKRRRRKKKK...........
........KRRRRRRRRRRRRK..........
.......KRRPPRRRRRRRRRRK.........
......KRRPRRRRRRRRRRRRRK........
......KRRRWWBRRRRRWWBRRK........
......KRRRWBBRRRRRWBBRRK........
......KRRRRRRRRRRRRRRRRK........
......KRRRRRRRRRRRRRRRRK........
.......KRRRRKKKKKKRRRRK.........
.......KRRRRKWWWWKRRRRK.........
........KRRRRKKKKRRRRK..........
.........KKRRRRRRRRKK...........
...........KKRRRRKK.............
..........KRRYYYYRRK............
.........KRRYYYYYYRRK...........
........KRRRYYYYYYRRRK..........
........KRRRYYYYYYRRRK..........
........KRRRYYYYYYRRRK..........
........KRRRRYYYYRRRRK..........
.........KRRRRRRRRRRK...........
..........KKRRRRRRKK............
............KKKKKK..............
""".strip("\n").split("\n")

FRONT_FOOT = """
KRRRRK
KRRRRK
KKKKKK
""".strip("\n").split("\n")

FRONT_WING_L = """
....KK...
...KMMK..
..KMMMMK.
.KMMMMMMK
KMMMMMMMK
KMMKMMMMK
.KK.KMMMK
.....KMMK
......KMK
.......KK
""".strip("\n").split("\n")

FRONT_TAIL = """
...KK
..KOOK
..KOOK
...KrK
....Kr
""".strip("\n").split("\n")

FRONT_EYES_CLOSED = (10, 7, ["RRR", "KKK"]), (18, 7, ["RRR", "KKK"])
FRONT_EYES_UP = (10, 7, ["WBB", "WWW"]), (18, 7, ["BBW", "WWW"])
FRONT_MOUTH_OPEN = (12, 11, ["KKKKKK", "KWWWWK", "KDDDDK", ".KKKK."])


def blit(canvas: list[list[str]], part: list[str], x: int, y: int, flip: bool = False) -> None:
    for j, row in enumerate(part):
        r = row[::-1] if flip else row
        for i, ch in enumerate(r):
            if ch == ".":
                continue
            xx, yy = x + i, y + j
            if 0 <= xx < CELL and 0 <= yy < CELL:
                canvas[yy][xx] = ch


def new_canvas() -> list[list[str]]:
    return [["."] * CELL for _ in range(CELL)]


def side_frame(leg_back=(9, 25), leg_front=(18, 25), tail_dy=0, wing_dy=0, eye=None, mouth=None) -> list[list[str]]:
    c = new_canvas()
    blit(c, SIDE_TAIL, 0, 13 + tail_dy)
    blit(c, SIDE_LEG, *leg_back)
    blit(c, SIDE_BODY, 0, 0)
    blit(c, SIDE_WING, 6, 5 + wing_dy)
    blit(c, SIDE_LEG, *leg_front)
    if eye:
        blit(c, eye[2], eye[0], eye[1])
    if mouth:
        blit(c, mouth[2], mouth[0], mouth[1])
    return c


def side_sit() -> list[list[str]]:
    """앉기: 몸을 2px 내리고 다리를 접음."""
    c = new_canvas()
    blit(c, SIDE_TAIL, 0, 15)
    blit(c, SIDE_BODY, 0, 2)
    blit(c, SIDE_WING, 6, 7)
    blit(c, ["KRRRRRK", "KKKKKKK"], 8, 28)
    blit(c, ["KRRRRRK", "KKKKKKK"], 17, 28)
    return c


def front_frame(foot_l=(9, 25), foot_r=(17, 25), wing_dy=0, eyes=None, mouth=None, tail=True) -> list[list[str]]:
    c = new_canvas()
    blit(c, FRONT_WING_L, 1, 12 + wing_dy)
    blit(c, FRONT_WING_L, 22, 12 + wing_dy, flip=True)
    if tail:
        blit(c, FRONT_TAIL, 21, 22)
    blit(c, FRONT_FOOT, *foot_l)
    blit(c, FRONT_FOOT, *foot_r)
    blit(c, FRONT_BODY, 0, 0)
    if eyes:
        for e in eyes:
            blit(c, e[2], e[0], e[1])
    if mouth:
        blit(c, mouth[2], mouth[0], mouth[1])
    return c


def front_sit() -> list[list[str]]:
    c = new_canvas()
    blit(c, FRONT_WING_L, 1, 14)
    blit(c, FRONT_WING_L, 22, 14, flip=True)
    blit(c, FRONT_TAIL, 21, 24)
    blit(c, FRONT_BODY, 0, 2)
    blit(c, ["KRRRRRK", "KKKKKKK"], 7, 27)
    blit(c, ["KRRRRRK", "KKKKKKK"], 18, 27)
    return c


def dragon() -> dict[int, list[list[list[str]]]]:
    side = [
        side_frame(leg_back=(7, 25), leg_front=(20, 25), tail_dy=-1, wing_dy=-1),   # 걷기A
        side_frame(),                                                                # 서기
        side_frame(leg_back=(11, 25), leg_front=(16, 25), tail_dy=1, wing_dy=1),    # 걷기B
        side_frame(mouth=SIDE_MOUTH_OPEN),                                           # 말하기(입 벌림)
        side_frame(),                                                                # 말하기(입 닫음)
        side_frame(eye=SIDE_EYE_CLOSED),                                             # 생각(눈 감음)
        side_frame(eye=SIDE_EYE_UP),                                                 # 생각(위 봄)
        side_sit(),                                                                  # 앉기
    ]
    front = [
        front_frame(foot_l=(8, 25), foot_r=(18, 25), wing_dy=-1),
        front_frame(),
        front_frame(foot_l=(10, 25), foot_r=(16, 25), wing_dy=1),
        front_frame(mouth=FRONT_MOUTH_OPEN),
        front_frame(),
        front_frame(eyes=FRONT_EYES_CLOSED),
        front_frame(eyes=FRONT_EYES_UP),
        front_sit(),
    ]
    return {0: front, 1: front, 2: side}



# ══════════════════════════════════════════════════════════
# 공통 몸통(12지지 동물). 머리 옆 (16,5)·앞 (8,4), 몸 옆 (0,15)·앞 (0,16), 발바닥은 31행.
# ══════════════════════════════════════════════════════════
G_SIDE_BODY = """
...........KKKKKKKKKKKKK........
.........KKRRRRRRRRRRRRRKKK.....
........KRRRRRRRRRRRRRRRYYYK....
........KRRRRRRRRRRRRRRRYYYYK...
.......KRRRRRRRRRRRRRRRRYYYYYK..
.......KRRRRRRRRRRRRRRRRYYYYYK..
.......KRRRRRRRRRRRRRRRRYYYYYK..
.......KRRRRRRRRRRRRRRRRYYYYYK..
........KRRRRRRRRRRRRRRRYYYYK...
.........KRRRRRRRRRRRRRRYYYK....
..........KKRRRRRRRRRRRKKK......
............KKKKKKKKKKK.........
""".strip("\n").split("\n")

G_SIDE_HEAD = """
....KKKKKK....
..KKRRRRRRKK..
.KRRRRRRRRRRK.
.KRRRPPRRRRRK.
KRRRPRRRWWBRRK
KRRRRRRRWBBRRK
KRRRRRRRRRRRRK
KRRRRRRRRRRRKK
KRRRRRRRRRRKWK
.KRRRRRRRRRKK.
.KKRRRRRRRRK..
...KKKKKKKK...
""".strip("\n").split("\n")

G_FRONT_BODY = """
...........KKRRRRKK.............
..........KRRYYYYRRK............
.........KRRYYYYYYRRK...........
........KRRRYYYYYYRRRK..........
........KRRRYYYYYYRRRK..........
........KRRRYYYYYYRRRK..........
........KRRRYYYYYYRRRK..........
........KRRRRYYYYRRRRK..........
........KRRRRRRRRRRRRK..........
.........KRRRRRRRRRRK...........
..........KKRRRRRRKK............
............KKKKKK..............
""".strip("\n").split("\n")

G_FRONT_HEAD = """
.....KKKKKK.....
...KKRRRRRRKK...
..KRRRRRRRRRRK..
.KRRPPRRRRRRRRK.
KRRPWWBRRRWWBRRK
KRRRWBBRRRWBBRRK
KRRRRRRRRRRRRRRK
KRRRRRRKKRRRRRRK
KRRRRRRRRRRRRRRK
.KRRRRKKKKRRRRK.
.KKRRRRRRRRRRKK.
...KKRRRRRRKK...
.....KKKKKK.....
""".strip("\n").split("\n")

G_FRONT_FOOT = ["KRRRRK", "KRRRRK", "KRRRRK", "KKKKKK"]
G_SIDE_FOLD = ["KRRRRRK", "KKKKKKK"]
BIRD_LEG = [".KOK.", ".KOK.", ".KOK.", "KOOOK", "KKKKK"]
BIRD_FOLD = ["KOOOK", "KKKKK"]

SIDE_HEAD_POS, FRONT_HEAD_POS = (16, 5), (8, 4)
SIDE_EYE, FRONT_EYES = (24, 9), [(12, 8), (18, 8)]
DEF_SIDE_MOUTH = (26, 12, ["KKKK", "KWDDK", "KDDDK", "KKKK."])
DEF_FRONT_MOUTH = (13, 12, ["KKKKKK", "KWWWWK", "KDDDDK", ".KKKK."])


def P(part: str) -> list[str]:
    return part.strip("\n").split("\n")


# 동물 사양: 부품 = (격자, x, y[, flip]). before_* 는 머리/몸보다 먼저(뒤에 깔림), after_* 는 나중(위에 얹힘).
ANIMALS: dict[str, dict] = {}

ANIMALS["rat"] = dict(
    side_before=[(P("""
......K..
.....KrK.
....KrK..
...KrK...
..KrK....
..KrK....
..KrK....
...KrK...
....KrKK.
.....KrrK
"""), 0, 14), (P("""
..KKK.
.KRRRK
KRRPRK
KRPPRK
.KRRRK
..KKK.
"""), 15, 2)],
    side_after=[(P("""
RKKK.
RRRRK
RRRBK
KKKK.
"""), 27, 9)],
    side_mouth=(26, 13, ["KKKKK", "KWDDDK", "KKKKK."]),
    front_before=[(P("""
..KKK..
.KRRRK.
KRPPPRK
KRPPPRK
KRPPPRK
.KRRRK.
..KKK..
"""), 4, 0), (P("""
..KKK..
.KRRRK.
KRPPPRK
KRPPPRK
KRPPPRK
.KRRRK.
..KKK..
"""), 21, 0), (P("""
..K.
.KrK
.KrK
KrK.
KK..
"""), 22, 20)],
    front_after=[(["KBBK"], 14, 11), (["KKK"], 5, 10), (["KKK"], 5, 12), (["KKK"], 24, 10), (["KKK"], 24, 12)],
)

ANIMALS["ox"] = dict(
    side_before=[(P("""
....KK
...KrK
...KrK
...KrK
..KrK.
..KrK.
.KrrK.
KrrrK.
KrrK..
KKK...
"""), 2, 15), (P("""
KK....
KHHK..
.KHHKK
..KHHHK
...KKK.
"""), 18, 1), (P("""
.KK.
KRRK
KRRK
.KK.
"""), 16, 6)],
    side_after=[(P("""
.KKKKK.
KYYYYYK
KYYYBYK
KYYYYYK
.KKKKK.
"""), 24, 10)],
    side_mouth=(24, 13, ["KYYYYYK", "KDDDDDK", ".KKKKK."]),
    front_before=[(P("""
KK......
KHHK....
.KHHKK..
..KHHHK.
...KKKKK
"""), 3, 1), (P("""
KK......
KHHK....
.KHHKK..
..KHHHK.
...KKKKK
"""), 21, 1, True), (["KK.", "KRRK", "KRRK", ".KK."], 5, 7), (["KK.", "KRRK", "KRRK", ".KK."], 23, 7, True),
                  (P("""
..K.
.KrK
.KrK
KrK.
KK..
"""), 23, 20)],
    front_after=[(P("""
.KKKKKKKK.
KYYYYYYYYK
KYYBYYBYYK
KYYYYYYYYK
.KKKKKKKK.
"""), 11, 10)],
    front_mouth=(11, 13, ["KYYYYYYYYK", "KYDDDDDDYK", ".KKKKKKKK."]),
)

ANIMALS["tiger"] = dict(
    side_before=[(P("""
..KKK....
.KrMrK...
.KrrrK...
.KMrMK...
..KrrK...
..KrMrK..
...KrrrK.
....KMrrK
.....Krrr
......KKK
"""), 0, 13), (["KKKK", "KRPRK", "KRPRK", ".KKK."], 16, 3)],
    side_after=[(["MM", "MM", "MM"], 10, 16), (["MM", "MM", "MM", "M."], 14, 16), (["MM", "MM", "MM"], 18, 17),
                (["M.M"], 20, 7), (["M.M"], 21, 6), (["YYYK", "YBYK", "YYYK"], 26, 10), (["MM"], 18, 9)],
    front_before=[(["KKKK.", "KRPRK", "KRPRK", ".KKK."], 6, 2), (["KKKK.", "KRPRK", "KRPRK", ".KKK."], 22, 2, True),
                  (P("""
..KKK.
.KrMrK
KrKKrK
KrK.KK
KMK...
.KrK..
..Kr..
"""), 23, 17)],
    front_after=[(["M.M.M"], 13, 5), (["M...M"], 13, 6), (["MM", "MM"], 9, 18), (["MM", "MM"], 21, 18), (["MM", "MM"], 9, 21), (["MM", "MM"], 21, 21), (["M", "M"], 8, 24), (["M", "M"], 23, 24),
                 (P("""
.KYYYYK.
KYYBBYYK
KYYYYYYK
.KKKKKK.
"""), 12, 10)],
    front_mouth=(12, 12, ["KYYYYYYK", "KWDDDDWK", ".KKKKKK."]),
)

ANIMALS["rabbit"] = dict(
    side_before=[(P("""
.KK.
KRPK
KRPK
KRPK
KRPK
KRPK
.KK.
"""), 19, 0), (P("""
.KK.
KRPK
KRPK
KRPK
KRPK
KRPK
.KK.
"""), 24, 0), (["..KK.", ".KHHK", "KHHHK", ".KKK."], 5, 16)],
    side_after=[(["KBK"], 28, 9), (["WW"], 27, 14)],
    front_before=[(P("""
.KK.
KRPK
KRPK
KRPK
KRPK
KRPK
KRRK
.KK.
"""), 9, 0), (P("""
.KK.
KRPK
KRPK
KRPK
KRPK
KRPK
KRRK
.KK.
"""), 19, 0)],
    front_after=[(["KBBK"], 14, 11), (["WW"], 15, 14)],
    front_mouth=(13, 12, ["KKKKKK", "KWWWWK", "KDDDDK", ".KKKK."]),
)

ANIMALS["horse"] = dict(
    side_before=[(P("""
.....KK.
....KMMK
...KMMMK
..KMMMMK
.KMMMMK.
.KMMMK..
.KMMMK..
..KMMK..
..KMMK..
...KK...
"""), 2, 14), ([".K.", "KRK", "KRK", "KRK"], 23, 2)],
    side_after=[(P("""
KKK...
RRRKK.
RRRRRK
RRRBRK
RRRRRK
RKKKK.
"""), 26, 9), (P("""
..KKK.
.KMMMK
KMMMMK
KMMMK.
KMMMK.
KMMK..
KMK...
"""), 14, 2)],
    side_mouth=(26, 13, ["RRRRRK", "KDDDDK", "KKKKK."]),
    front_before=[([".K.", "KRK", "KRK", "KRK"], 8, 1), ([".K.", "KRK", "KRK", "KRK"], 21, 1),
                  (P("""
.....KK
....KMMK
...KMMMK
..KMMMK.
.KMMMK..
.KMMK...
..KK....
"""), 19, 17)],
    front_after=[(P("""
..KKKKKKKK..
.KMMMMMMMMK.
KMMMMMMMMMMK
KMMMKKKKMMMK
.KMK....KMK.
"""), 10, 2), (P("""
.KKKKKKKK.
KRRRRRRRRK
KRBRRRRBRK
KRRRRRRRRK
.KRRKKRRK.
..KKKKKK..
"""), 11, 10)],
    front_mouth=(11, 13, ["KRRRRRRRRK", ".KDDDDDDK.", "..KKKKKK.."]),
)

ANIMALS["goat"] = dict(
    side_before=[([".KK.", "KHHK", "KHHK", ".KK."], 5, 16), (P("""
..KKK.
.KHHHK
KHHKHK
KHHKK.
KHHK..
.KK...
"""), 17, 5), (["KK..", "KRRK", "KRRK", ".KKK", "..KK"], 15, 8)],
    side_after=[(P("""
..KK..KK..KK.
.KHHKKHHKKHHK
KHHHHHHHHHHHK
.KHHHHHHHHHK.
"""), 17, 3), (P("""
..KK..KK..KK..KK.
.KHHKKHHKKHHKKHHK
KHHHHHHHHHHHHHHHK
"""), 8, 13), (["KK", "YBK", "KK"], 28, 10)],
    front_before=[(P("""
..KKK.
.KHHHK
KHHKHK
KHHKK.
KHHK..
.KK...
"""), 3, 3), (P("""
..KKK.
.KHHHK
KHHKHK
KHHKK.
KHHK..
.KK...
"""), 23, 3, True), (["KK.", "KRRK", "KRRK", "KRRK", ".KK."], 4, 8), (["KK.", "KRRK", "KRRK", "KRRK", ".KK."], 24, 8, True)],
    front_after=[(P("""
..KK..KK..KK..
.KHHKKHHKKHHK.
KHHHHHHHHHHHHK
.KHHHHHHHHHHK.
"""), 9, 2), (["KBBK"], 14, 11), (P("""
..KK..KK..KK..KK.
.KHHKKHHKKHHKKHHK
KHHHHHHHHHHHHHHHK
"""), 8, 15)],
)

ANIMALS["monkey"] = dict(
    eye_bg="Y",
    side_before=[(P("""
...KKK...
..KrrrK..
.KrKKKrK.
.KrK.KrK.
.KrK..KrK
..K...KrK
......KrK
......KrK
.....KrK.
.....KrK.
"""), 0, 7), (["KKK.", "KRPRK", "KRPRK", ".KKK"], 16, 7)],
    side_after=[(P("""
..KKKKKK.
.KYYYYYYK
KYYYWWBYK
KYYYWBBYK
KYYYYYYYK
KYYYYYBYK
.KYYYYYYK
..KKYYYKK
....KKKK.
"""), 21, 6)],
    side_mouth=(24, 12, ["KYYYYK", "KDDDDK", "KKKKK."]),
    front_before=[([".KKK.", "KRRRK", "KRPRK", "KRRRK", ".KKK."], 4, 7), ([".KKK.", "KRRRK", "KRPRK", "KRRRK", ".KKK."], 23, 7),
                  (P("""
..KKK.
.KrrrK
KrKKrK
KrK.KK
KrK...
.KrK..
..Kr..
"""), 23, 17)],
    front_after=[(P("""
..KKKKKKKK..
.KYYYYYYYYK.
KYYYYYYYYYYK
KYYYYYYYYYYK
KYYYYYYYYYYK
KYYYYBBYYYYK
.KYYYYYYYYK.
..KYYKKYYK..
...KKKKKK...
"""), 10, 6)],
    front_mouth=(12, 12, ["KYYYYYYK", "KWDDDDWK", ".KKKKKK."]),
)

ANIMALS["rooster"] = dict(
    legs="bird",
    side_before=[(P("""
.....KK...
....KMMK..
...KMMK...
..KMMKKK..
..KMMKMMK.
.KMMKMMK..
.KMMMMKK..
..KMMMMK..
...KKMMK..
.....KMMK.
......KKK.
"""), 2, 9)],
    side_after=[(P("""
.K.K.K.
KOKOKOK
KOOOOOK
.KOOOK.
..KKK..
"""), 19, 0), ([".KK.", "KOOK", ".KOK", "..K."], 28, 8), (["KK", "KrK", "KrK", ".K"], 27, 12),
                (P("""
KKKKKKK..
KMMMMMMK.
.KMMMMMMK
..KMMMMK.
...KKKK..
"""), 11, 17)],
    side_mouth=(27, 8, [".KKK", "KOOOK", "KDDK.", "KOOK.", ".KK."]),
    front_before=[(P("""
..K.K.K..
.KOKOKOK.
KOOOOOOOK
.KOOOOOK.
..KKKKK..
"""), 12, 0), (P("""
KK....
KMMK..
KMMMK.
KMMMMK
.KMMMK
..KKK.
"""), 4, 17), (P("""
KK....
KMMK..
KMMMK.
KMMMMK
.KMMMK
..KKK.
"""), 22, 17, True)],
    front_after=[(["KKKK", "KOOK", ".KK."], 14, 10), (["KrrK", ".KK."], 14, 13)],
    front_mouth=(13, 10, ["KKKKKK", "KOODOK", "KDDDDK", ".KKKK."]),
)

ANIMALS["dog"] = dict(
    side_before=[(P("""
..KKK..
.KrrrK.
KrKKrK.
KrK.KrK
.K..KrK
....KrK
....KrK
...KrK.
"""), 2, 11), (P("""
KKKK.
KRRRK
KRRRK
KRRRK
.KRRK
.KRRK
..KK.
"""), 15, 4)],
    side_after=[(["BBK", "BBK"], 28, 9), (["KPPK", ".KPK", "..K."], 26, 13)],
    front_before=[(P("""
KKKK.
KRRRK
KRRRK
KRRRK
KRRRK
.KRRK
.KRRK
..KK.
"""), 4, 5), (P("""
KKKK.
KRRRK
KRRRK
KRRRK
KRRRK
.KRRK
.KRRK
..KK.
"""), 23, 5, True), (P("""
..KKK.
.KrrrK
KrKKrK
KrK.KK
KrK...
.KrK..
..Kr..
"""), 23, 17)],
    front_after=[(["KBBK"], 14, 11), (["KPPK", ".KK."], 14, 14)],
)

ANIMALS["pig"] = dict(
    side_before=[(P("""
..KKK.
.KrrrK
.KrKrK
..KKrK
...KrK
"""), 3, 14), (["KKK..", "KRRK.", "KRRRK", ".KRRK", "..KK."], 17, 2)],
    side_after=[(P("""
KKKK.
KYYYK
KYBYK
KYYYK
KKKK.
"""), 27, 9)],
    side_mouth=(26, 13, ["KKKKK", "KDDDDK", ".KKKK."]),
    front_before=[(["KKK..", "KRRK.", "KRRRK", ".KRRK", "..KK."], 5, 2), (["KKK..", "KRRK.", "KRRRK", ".KRRK", "..KK."], 22, 2, True),
                  (["..KKK.", ".KrrrK", ".KrKrK", "..KKrK", "...KrK"], 22, 20)],
    front_after=[(P("""
.KKKKKKKK.
KYYYYYYYYK
KYYBYYBYYK
KYYYYYYYYK
.KKKKKKKK.
"""), 11, 9)],
    front_mouth=(13, 13, ["KKKKKK", "KDDDDK", ".KKKK."]),
)


def _parts(c, lst):
    for it in lst:
        g, x, y = it[0], it[1], it[2]
        blit(c, g, x, y, flip=(len(it) > 3 and it[3]))


def g_side(spec: dict, legs=((9, 26), (19, 26)), dy=0, eye=None, mouth=None, sit=False) -> list[list[str]]:
    c = new_canvas()
    bird = spec.get("legs") == "bird"
    leg = BIRD_LEG if bird else SIDE_LEG
    off = [(x, y + dy) for x, y in legs]
    _parts(c, [(g, x, y + dy) + tuple(it[3:]) for it in spec.get("side_before", []) for g, x, y in [it[:3]]])
    if not sit:
        blit(c, leg, *off[0])
    blit(c, G_SIDE_BODY, 0, 15 + dy)
    blit(c, G_SIDE_HEAD, SIDE_HEAD_POS[0], SIDE_HEAD_POS[1] + dy)
    _parts(c, [(g, x, y + dy) + tuple(it[3:]) for it in spec.get("side_after", []) for g, x, y in [it[:3]]])
    if sit:
        fold = BIRD_FOLD if bird else G_SIDE_FOLD
        blit(c, fold, 10, 30); blit(c, fold, 18, 30)
    else:
        blit(c, leg, *off[1])
    bg = spec.get("eye_bg", "R")
    ex, ey = SIDE_EYE[0], SIDE_EYE[1] + dy
    if eye == "closed":
        blit(c, [bg * 3, "KKK"], ex, ey)
    elif eye == "up":
        blit(c, ["WBB", "WWB"], ex, ey)
    if mouth:
        mx, my, g = spec.get("side_mouth", DEF_SIDE_MOUTH)
        blit(c, g, mx, my + dy)
    return c


def g_front(spec: dict, feet=((9, 28), (17, 28)), dy=0, eyes=None, mouth=None, sit=False) -> list[list[str]]:
    c = new_canvas()
    bird = spec.get("legs") == "bird"
    _parts(c, [(g, x, y + dy) + tuple(it[3:]) for it in spec.get("front_before", []) for g, x, y in [it[:3]]])
    if sit:
        fold = BIRD_FOLD if bird else G_SIDE_FOLD
        blit(c, fold, 7, 30); blit(c, fold, 18, 30)
    else:
        foot = [".KOK.", ".KOK.", "KOOOK", "KKKKK"] if bird else G_FRONT_FOOT
        for x, y in feet:
            blit(c, foot, x, y + dy)
    blit(c, G_FRONT_BODY, 0, 16 + dy)
    blit(c, G_FRONT_HEAD, FRONT_HEAD_POS[0], FRONT_HEAD_POS[1] + dy)
    _parts(c, [(g, x, y + dy) + tuple(it[3:]) for it in spec.get("front_after", []) for g, x, y in [it[:3]]])
    bg = spec.get("eye_bg", "R")
    for i, (ex, ey) in enumerate(FRONT_EYES):
        ey += dy
        if eyes == "closed":
            blit(c, [bg * 3, "KKK"], ex, ey)
        elif eyes == "up":
            blit(c, ["WBB", "WWW"] if i == 0 else ["BBW", "WWW"], ex, ey)
        elif bg != "R":
            blit(c, ["WWB", "WBB"], ex, ey)
    if mouth:
        mx, my, g = spec.get("front_mouth", DEF_FRONT_MOUTH)
        blit(c, g, mx, my + dy)
    return c


def generic_animal(name: str) -> dict[int, list[list[list[str]]]]:
    spec = ANIMALS[name]
    bird = spec.get("legs") == "bird"
    if bird:
        stand, wa, wb = ((12, 27), (17, 27)), ((10, 27), (19, 27)), ((14, 27), (15, 27))
    else:
        stand, wa, wb = ((9, 26), (19, 26)), ((7, 26), (21, 26)), ((11, 26), (17, 26))
    side = [g_side(spec, legs=wa), g_side(spec, legs=stand), g_side(spec, legs=wb),
            g_side(spec, legs=stand, mouth=True), g_side(spec, legs=stand),
            g_side(spec, legs=stand, eye="closed"), g_side(spec, legs=stand, eye="up"),
            g_side(spec, legs=stand, dy=2, sit=True)]
    fs, fa, fb = ((9, 28), (17, 28)), ((8, 28), (18, 28)), ((10, 28), (16, 28))
    front = [g_front(spec, feet=fa), g_front(spec, feet=fs), g_front(spec, feet=fb),
             g_front(spec, feet=fs, mouth=True), g_front(spec, feet=fs),
             g_front(spec, feet=fs, eyes="closed"), g_front(spec, feet=fs, eyes="up"),
             g_front(spec, feet=fs, dy=2, sit=True)]
    return {0: front, 1: front, 2: side}


# ── 뱀: 다리 없음, 꿈틀 2프레임, 앉기는 똬리 ─────────────
SNAKE_SIDE = P("""
................................
................................
................................
................................
................................
.......................KKKKK....
......................KRRRRRK...
.....................KRRWBRRRK..
.....................KRRRRRRRRK.
.....................KRRRRRRKKK.
.....................KRRRRRKK.PP
......................KRRRRK..P.
......................KRRRRK....
......................KYYRRK....
......................KYYRRK....
......................KYYRRK....
......................KYYRRK....
......................KYYRRK....
......................KYYRRK....
......................KYYRRK....
......KKKKK...........KYYRRK....
....KKRRRRRKK.........KYYRRK....
...KRRRRRRRRRKK......KKYYRRK....
..KRRRRYYRRRRRKK....KKYYRRRK....
.KRRRRYYYYRRRRRRKKKKKYYRRRK.....
.KRRRYYYYYYRRRRRRRRRRYYRRRK.....
.KRRRYYYYYYYRRRRRRRRYYYRRK......
.KRRRRYYYYYYYYYYYYYYYYRRK.......
..KRRRRRYYYYYYYYYYYYRRRK........
...KKRRRRRRRRRRRRRRRRKK.........
.....KKKKKKKKKKKKKKKK...........
................................
""")
SNAKE_FRONT = P("""
................................
................................
................................
................................
................................
...........KKKKKKK..............
.........KKRRRRRRRKK............
........KRRRRRRRRRRRK...........
.......KRRWWBRRRWWBRRK..........
.......KRRWBBRRRWBBRRK..........
.......KRRRRRRRRRRRRRK..........
........KRRRRKKKKRRRK...........
.........KRRRRRRRRRK............
..........KKRRRRRKK.............
...........KRRRRRK..............
...........KRRRRRK..............
...........KYYRRRK..............
...........KYYRRRK..............
...........KYYRRRK..............
...........KYYRRRK..............
...........KYYRRRK..............
..........KKYYRRRKK.............
......KKKKKRRRRRRRRKKKKK........
....KKRRRRRRRRRRRRRRRRRRKK......
...KRRRRRRRRRYYRRRRRRRRRRRK.....
..KRRRRRRRRKYYYYKRRRRRRRRRRK....
..KRRRYYYYYYYYYYYYYYYYRRRRRK....
..KRRRRYYYYYYYYYYYYYYYRRRRRK....
...KRRRRRRRRRRRRRRRRRRRRRRK.....
....KKRRRRRRRRRRRRRRRRRRKK......
......KKKKKKKKKKKKKKKKKK........
................................
""")
SNAKE_COIL = P("""
................................
................................
................................
................................
................................
................................
................................
................................
................................
................................
................................
...........KKKKKKK..............
.........KKRRRRRRRKK............
........KRRRRRRRRRRRK...........
.......KRRWWBRRRWWBRRK..........
.......KRRWBBRRRWBBRRK..........
.......KRRRRRRRRRRRRRK..........
........KRRRRKKKKRRRK...........
.........KRRRRRRRRRK............
..........KKRRRRRKK.............
.......KKKKKRRRRRKKKKK..........
.....KKRRRRRRRRRRRRRRRKK........
....KRRRRRRRRRRRRRRRRRRRK.......
...KRRRRRRRRRRRRRRRRRRRRRK......
..KRRRRRRKKKKKKKKKKKRRRRRRK.....
..KRRRRRKYYYYYYYYYYYKRRRRRK.....
..KRRRRRRKKKKKKKKKKKRRRRRRK.....
..KRRRYYYYYYYYYYYYYYYYYRRRK.....
...KRRRRRRRRRRRRRRRRRRRRRK......
....KKRRRRRRRRRRRRRRRRRKK.......
......KKKKKKKKKKKKKKKKK.........
................................
""")


def _shift_rows(grid: list[str], y0: int, y1: int, dx: int) -> list[str]:
    out = []
    for i, row in enumerate(grid):
        if y0 <= i <= y1:
            row = ("." * dx + row[:-dx]) if dx > 0 else (row[-dx:] + "." * (-dx))
        out.append(row)
    return out


def snake() -> dict[int, list[list[list[str]]]]:
    def canvas(grid):
        c = new_canvas(); blit(c, grid, 0, 1); return c
    base = SNAKE_SIDE
    wa = _shift_rows(base, 20, 30, -1)
    wb = _shift_rows(base, 20, 30, 1)
    side = [canvas(wa), canvas(base), canvas(wb)]
    m = canvas(base); blit(m, [".KKKK", "KDDDDK", "KKKKK"], 25, 10); side.append(m)
    side.append(canvas(base))
    e = canvas(base); blit(e, ["RRR", "KKK"], 24, 8); side.append(e)
    u = canvas(base); blit(u, ["WBB", "WWB"], 24, 8); side.append(u)
    side.append(canvas(SNAKE_COIL))
    fb = SNAKE_FRONT
    fa = _shift_rows(fb, 22, 30, -1); fc = _shift_rows(fb, 22, 30, 1)
    front = [canvas(fa), canvas(fb), canvas(fc)]
    m = canvas(fb); blit(m, ["KKKKKK", "KWDDWK", ".KKKK."], 12, 12); blit(m, [".P.P.", "..P.."], 13, 15); front.append(m)
    front.append(canvas(fb))
    e = canvas(fb); blit(e, ["RRR", "KKK"], 10, 9); blit(e, ["RRR", "KKK"], 16, 9); front.append(e)
    u = canvas(fb); blit(u, ["WBB", "WWW"], 10, 9); blit(u, ["BBW", "WWW"], 16, 9); front.append(u)
    front.append(canvas(SNAKE_COIL))
    return {0: front, 1: front, 2: side}


BRANCH_ANIMAL = {"子": "rat", "丑": "ox", "寅": "tiger", "卯": "rabbit", "辰": "dragon", "巳": "snake",
                 "午": "horse", "未": "goat", "申": "monkey", "酉": "rooster", "戌": "dog", "亥": "pig"}
ANIMAL_KO = {"rat": "쥐", "ox": "소", "tiger": "호랑이", "rabbit": "토끼", "dragon": "용", "snake": "뱀",
             "horse": "말", "goat": "양", "monkey": "원숭이", "rooster": "닭", "dog": "개", "pig": "돼지"}

CHARACTERS = {"dragon": dragon, "snake": snake}
for _n in ANIMALS:
    CHARACTERS[_n] = (lambda n: (lambda: generic_animal(n)))(_n)
ORDER = [BRANCH_ANIMAL[b] for b in "子丑寅卯辰巳午未申酉戌亥"]

# ── 오행 팔레트(기본 = 火 붉은 계열). 키는 PAL hex ─────────
def _hex(rgb): return "#%02x%02x%02x" % rgb
ELEMENT_PALETTES = {
    "fire": {},
    "wood": {"K": "#163d1f", "R": "#3fa65b", "r": "#2b7d43", "P": "#7fd08a", "Y": "#f2e3a0", "y": "#d6c37a",
             "M": "#1f5f31", "O": "#f2b632", "D": "#1b4a26"},
    "earth": {"K": "#4a2e10", "R": "#e3b341", "r": "#b8862b", "P": "#f3d07a", "Y": "#fbeec9", "y": "#e4d4a6",
              "M": "#8a5a1c", "O": "#e0702a", "H": "#fff4dc", "h": "#d8c39a", "D": "#6b4512"},
    "metal": {"K": "#3a3a40", "R": "#e9e9ec", "r": "#b9b9c2", "P": "#ffffff", "Y": "#c9ccd6", "y": "#a9adb8",
              "M": "#8c8f9a", "O": "#f0b840", "H": "#f6f0dc", "h": "#cfc4a8", "D": "#5a5a66"},
    "water": {"K": "#0d0f1c", "R": "#2b3350", "r": "#1b2238", "P": "#4a5578", "Y": "#8fa3c8", "y": "#6f84a8",
              "M": "#4f5d85", "O": "#f2a93b", "H": "#e8e4d6", "h": "#b8b3a3", "D": "#0a0c18"},
}
STEM_ELEMENT = dict(zip("甲乙丙丁戊己庚辛壬癸", ["wood", "wood", "fire", "fire", "earth", "earth", "metal", "metal", "water", "water"]))


def palettes_json() -> dict:
    out = {}
    for el, ov in ELEMENT_PALETTES.items():
        out[el] = {_hex(rgb): ov.get(ch, _hex(rgb)) for ch, rgb in PAL.items()}
    return out


def recolor(img: Image.Image, table: dict[str, str]) -> Image.Image:
    def rgb(h): return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))
    t = {rgb(k): rgb(v) for k, v in table.items()}
    out = img.copy(); px = out.load()
    for y in range(out.height):
        for x in range(out.width):
            r, g, b, a = px[x, y]
            if a and (r, g, b) in t:
                px[x, y] = t[(r, g, b)] + (a,)
    return out


def zoo(sheets: dict[str, Image.Image], scale: int = 6) -> Image.Image:
    """12동물 × 5오행: 앞모습 서기(위)·옆모습 서기(아래)."""
    pal = palettes_json(); els = ["wood", "fire", "earth", "metal", "water"]
    W, H = CELL * scale, CELL * scale
    img = Image.new("RGBA", (W * len(els), H * 2 * len(ORDER)), (235, 235, 235, 255))
    for i, name in enumerate(ORDER):
        for j, el in enumerate(els):
            sh = recolor(sheets[name], pal[el])
            f = sh.crop((CELL, 0, CELL * 2, CELL)).resize((W, H), Image.NEAREST)
            s = sh.crop((CELL, CELL * 2, CELL * 2, CELL * 3)).resize((W, H), Image.NEAREST)
            img.alpha_composite(f, (j * W, i * 2 * H)); img.alpha_composite(s, (j * W, i * 2 * H + H))
    return img


def render(frames: dict[int, list[list[list[str]]]]) -> Image.Image:
    img = Image.new("RGBA", (CELL * COLS, CELL * ROWS), (0, 0, 0, 0))
    px = img.load()
    for row, lst in frames.items():
        for col, canvas in enumerate(lst):
            for y in range(CELL):
                for x in range(CELL):
                    ch = canvas[y][x]
                    if ch != ".":
                        px[col * CELL + x, row * CELL + y] = PAL[ch] + (255,)
    return img


def preview(img: Image.Image, scale: int = 6) -> Image.Image:
    big = img.resize((img.width * scale, img.height * scale), Image.NEAREST)
    bg = Image.new("RGBA", big.size, (235, 235, 235, 255))
    bg.alpha_composite(big)
    d = ImageDraw.Draw(bg)
    for c in range(1, COLS):
        d.line([(c * CELL * scale, 0), (c * CELL * scale, bg.height)], fill=(200, 200, 200, 255))
    for r in range(1, ROWS):
        d.line([(0, r * CELL * scale), (bg.width, r * CELL * scale)], fill=(200, 200, 200, 255))
    return bg



def main() -> int:
    import json
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    names = ORDER if "--all" in sys.argv else [args[0] if args else "dragon"]
    (ROOT / "data/sprites").mkdir(parents=True, exist_ok=True)
    sheets = {}
    for name in names:
        img = render(CHARACTERS[name]())
        out = ROOT / "data/sprites" / f"{name}.png"
        img.save(out); sheets[name] = img
        print("wrote", out, img.size)
        if "--preview" in sys.argv:
            p = ROOT / "out" / f"sprite-{name}-preview.png"
            preview(img).save(p); print("wrote", p)
    if "--all" in sys.argv:
        pj = ROOT / "data/sprites/palettes.json"
        pj.write_text(json.dumps({"_doc": "천간 오행별 색 치환표. 키는 기본(火) 팔레트 hex, 값은 바꿀 hex. 甲乙 wood·丙丁 fire·戊己 earth·庚辛 metal·壬癸 water.",
                                  "stem_element": STEM_ELEMENT, "branch_animal": BRANCH_ANIMAL, "animal_ko": ANIMAL_KO,
                                  **palettes_json()}, ensure_ascii=False, indent=1) + "\n")
        print("wrote", pj)
        if "--preview" in sys.argv:
            z = ROOT / "out/sprite-zoo.png"; zoo(sheets).save(z); print("wrote", z)
    return 0


if __name__ == "__main__":
    sys.exit(main())
