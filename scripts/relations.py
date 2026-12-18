"""지지·천간 관계표와 판정 함수. 표는 통용되는 명리 기본 규칙이며 가중치는 rules.json이 가진다."""
from __future__ import annotations
from manseryeok import STEMS, BRANCHES, STEM_ELEM, BRANCH_ELEM, HIDDEN

# ── 지지 관계 ─────────────────────────────────────────────
YUKHAP = {frozenset(p): e for p, e in [("子丑", "土"), ("寅亥", "木"), ("卯戌", "火"), ("辰酉", "金"), ("巳申", "水"), ("午未", "火")]}
SAMHAP = {"申子辰": "水", "亥卯未": "木", "寅午戌": "火", "巳酉丑": "金"}
BANGHAP = {"寅卯辰": "木", "巳午未": "火", "申酉戌": "金", "亥子丑": "水"}
CHUNG = {frozenset(p) for p in ["子午", "丑未", "寅申", "卯酉", "辰戌", "巳亥"]}
PA = {frozenset(p) for p in ["子酉", "丑辰", "寅亥", "卯午", "巳申", "未戌"]}
HAE = {frozenset(p) for p in ["子未", "丑午", "寅巳", "卯辰", "申亥", "酉戌"]}
WONJIN = {frozenset(p) for p in ["子未", "丑午", "寅酉", "卯申", "辰亥", "巳戌"]}
# 형: 삼형(寅巳申·丑戌未)은 두 글자만 만나도 형, 子卯 상형, 辰午酉亥 자형
HYEONG_PAIRS = {frozenset(p) for p in ["寅巳", "巳申", "寅申", "丑戌", "戌未", "丑未", "子卯"]}
JAHYEONG = set("辰午酉亥")
SAMHYEONG = ["寅巳申", "丑戌未"]

# ── 천간 관계 ─────────────────────────────────────────────
GANHAP = {frozenset(p): e for p, e in [("甲己", "土"), ("乙庚", "金"), ("丙辛", "水"), ("丁壬", "木"), ("戊癸", "火")]}
GANCHUNG = {frozenset(p) for p in ["甲庚", "乙辛", "丙壬", "丁癸"]}  # 戊己는 충 없음

# ── 신살(최소 집합) ─────────────────────────────────────
# 천을귀인: 일간 기준
CHEONEUL = {"甲": "丑未", "戊": "丑未", "庚": "丑未", "乙": "子申", "己": "子申", "丙": "亥酉", "丁": "亥酉",
            "壬": "巳卯", "癸": "巳卯", "辛": "午寅"}
# 역마·도화·화개: 일지(또는 년지) 삼합국 기준
def _samhap_group(b: str) -> str:
    for g in SAMHAP:
        if b in g:
            return g
    raise ValueError(b)

YEOKMA = {"申子辰": "寅", "寅午戌": "申", "巳酉丑": "亥", "亥卯未": "巳"}
DOHWA = {"申子辰": "酉", "寅午戌": "卯", "巳酉丑": "午", "亥卯未": "子"}
HWAGAE = {"申子辰": "辰", "寅午戌": "戌", "巳酉丑": "丑", "亥卯未": "未"}
# 양인: 양간 일간 기준(겁재 제왕지)
YANGIN = {"甲": "卯", "丙": "午", "戊": "午", "庚": "酉", "壬": "子"}
GWAEGANG = {"庚辰", "庚戌", "壬辰", "壬戌", "戊戌", "戊辰"}

PILLAR_KO = {"year": "년지", "month": "월지", "day": "일지", "hour": "시지"}


def branch_relations(day_branch: str, natal_pillars: dict) -> list[dict]:
    """오늘 일진 지지 vs 원국 네 지지. 각 관계를 {kind, with, pillar, note} 로."""
    out = []
    nb = {k: v[1] for k, v in natal_pillars.items()}
    for k, b in nb.items():
        pair = frozenset((day_branch, b))
        if day_branch == b:
            if day_branch in JAHYEONG:
                out.append({"kind": "자형", "with": b, "pillar": k})
            else:
                out.append({"kind": "복음", "with": b, "pillar": k})
            continue
        if pair in YUKHAP: out.append({"kind": "육합", "with": b, "pillar": k, "elem": YUKHAP[pair]})
        if pair in CHUNG: out.append({"kind": "충", "with": b, "pillar": k})
        if pair in HYEONG_PAIRS: out.append({"kind": "형", "with": b, "pillar": k})
        if pair in PA: out.append({"kind": "파", "with": b, "pillar": k})
        if pair in HAE: out.append({"kind": "해", "with": b, "pillar": k})
        if pair in WONJIN: out.append({"kind": "원진", "with": b, "pillar": k})
        for g, e in SAMHAP.items():
            if day_branch in g and b in g:
                out.append({"kind": "반합", "with": b, "pillar": k, "elem": e, "group": g})
    # 삼합·삼형·방합 완성(원국 두 글자 + 오늘)
    bs = set(nb.values())
    for g, e in SAMHAP.items():
        need = set(g) - {day_branch}
        if day_branch in g and need <= bs:
            out.append({"kind": "삼합완성", "group": g, "elem": e})
    for g in SAMHYEONG:
        need = set(g) - {day_branch}
        if day_branch in g and need <= bs:
            out.append({"kind": "삼형완성", "group": g})
    for g, e in BANGHAP.items():
        need = set(g) - {day_branch}
        if day_branch in g and need <= bs:
            out.append({"kind": "방합완성", "group": g, "elem": e})
    return out


def stem_relations(day_stem_today: str, natal_pillars: dict) -> list[dict]:
    out = []
    for k, v in natal_pillars.items():
        s = v[0]
        pair = frozenset((day_stem_today, s))
        if pair in GANHAP: out.append({"kind": "천간합", "with": s, "pillar": k, "elem": GANHAP[pair]})
        if pair in GANCHUNG: out.append({"kind": "천간충", "with": s, "pillar": k})
    return out


def sinsal(day_ganji: str, chart: dict) -> list[str]:
    """오늘 간지가 원국 기준으로 해당하는 신살 이름 목록."""
    ds, db = day_ganji[0], day_ganji[1]
    p = chart["pillars"]; d_stem = chart["day_stem"]; d_br = p["day"][1]; y_br = p["year"][1]
    out = []
    if db in CHEONEUL[d_stem]: out.append("천을귀인")
    for base, label in ((d_br, "일지"), (y_br, "년지")):
        g = _samhap_group(base)
        if db == YEOKMA[g] and "역마" not in out: out.append("역마")
        if db == DOHWA[g] and "도화" not in out: out.append("도화")
        if db == HWAGAE[g] and "화개" not in out: out.append("화개")
    if YANGIN.get(d_stem) == db: out.append("양인")
    if day_ganji in GWAEGANG: out.append("괴강")
    if db in chart["gongmang_day"]: out.append("일공망")
    if db in chart["gongmang_year"]: out.append("년공망")
    return out


if __name__ == "__main__":
    import json
    from manseryeok import natal_chart, day_pillar, sipsin
    import datetime as dt
    c = natal_chart(json.load(open("data/natal.json")))
    for d in ["2026-12-17", "2026-12-18", "2026-12-20", "2026-12-22", "2026-12-25", "2027-01-01"]:
        date = dt.date.fromisoformat(d); gj = day_pillar(date)
        print(d, gj, sipsin(c["day_stem"], gj[0]), branch_relations(gj[1], c["pillars"]), stem_relations(gj[0], c["pillars"]), sinsal(gj, c))
