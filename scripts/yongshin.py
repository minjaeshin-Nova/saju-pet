"""신강약·용신 추정(억부 + 조후). 결과는 「추정」이며 natal.json의 favorable_elements 가 있으면 그것이 우선한다.
세력 계산: 천간(일간 제외)과 지지 지장간을 자리 가중으로 합산 → 일간을 돕는 쪽(비겁·인성) 대 빼는 쪽(식상·재·관) 비율."""
from __future__ import annotations
from manseryeok import STEMS, BRANCHES, STEM_ELEM, HIDDEN, GEN, CTRL, ELEM_KO, sipsin_group

POS_STEM = {"year": 0.8, "month": 1.0, "hour": 0.8}
POS_BRANCH = {"year": 0.8, "month": 2.5, "day": 1.0, "hour": 0.8}
SEASON = {"寅": "봄", "卯": "봄", "辰": "봄", "巳": "여름", "午": "여름", "未": "여름",
          "申": "가을", "酉": "가을", "戌": "가을", "亥": "겨울", "子": "겨울", "丑": "겨울"}
# 조후: 더운 달은 水, 추운 달은 火. 환절기(辰·戌)는 완만.
JOHU_NEED = {"巳": "水", "午": "水", "未": "水", "亥": "火", "子": "火", "丑": "火"}


def hidden_weights(branch: str) -> list[tuple[str, float]]:
    h = HIDDEN[branch]  # [여기, 중기, 정기]
    if branch == "午": return [("丁", 0.6), ("己", 0.3), ("丙", 0.1)]
    if len(h) == 2: return [(h[1], 0.9), (h[0], 0.1)]
    if branch in "寅申巳亥": return [(h[2], 0.6), (h[1], 0.3), (h[0], 0.1)]
    return [(h[2], 0.5), (h[1], 0.3), (h[0], 0.2)]  # 辰戌丑未


def element_strength(pillars: dict) -> dict[str, float]:
    E = {e: 0.0 for e in "木火土金水"}
    for pos, gj in pillars.items():
        if not gj: continue
        if pos != "day":
            E[STEM_ELEM[gj[0]]] += POS_STEM[pos]
        for stem, w in hidden_weights(gj[1]):
            E[STEM_ELEM[stem]] += w * POS_BRANCH[pos]
    return {k: round(v, 2) for k, v in E.items()}


def analyze(chart: dict) -> dict:
    p = chart["pillars"]; ds = chart["day_stem"]; de = STEM_ELEM[ds]
    E = element_strength(p)
    grp = {g: 0.0 for g in ("비겁", "식상", "재성", "관성", "인성")}
    elem_of = {}
    for e, v in E.items():
        g = sipsin_group(ds, e); grp[g] += v; elem_of[g] = e
    support = grp["비겁"] + grp["인성"]; drain = grp["식상"] + grp["재성"] + grp["관성"]
    ratio = support / (support + drain) if support + drain else 0.5
    level = "극강" if ratio >= 0.72 else "신강" if ratio >= 0.56 else "중화" if ratio >= 0.44 else "신약" if ratio >= 0.28 else "극약"
    mb = p["month"][1]
    deukryeong = sipsin_group(ds, STEM_ELEM[HIDDEN[mb][-1]]) in ("비겁", "인성")
    season = SEASON[mb]; need = JOHU_NEED.get(mb)
    if need == de:  # 예: 火 일간 겨울 — 조후가 곧 비겁이면 생해 주는 인성을 쓴다
        need = {"木": "水", "火": "木", "土": "火", "金": "土", "水": "金"}[de]

    # 억부 후보(십신 묶음)
    if level in ("신강", "극강"):
        cands = ["관성", "식상", "재성"] if grp["비겁"] >= grp["인성"] else ["재성", "식상", "관성"]
        reason = "비겁이 강해 관성으로 누르고 식상으로 흘림" if grp["비겁"] >= grp["인성"] else "인성이 강해 재성으로 덜어냄"
    elif level in ("신약", "극약"):
        dom = max(("식상", "재성", "관성"), key=lambda g: grp[g])
        cands = ["비겁", "인성"] if dom == "재성" else ["인성", "비겁"]
        reason = {"관성": "관성이 많아 인성으로 돌림(살인상생)", "식상": "식상이 많아 인성으로 누름", "재성": "재성이 많아 비겁으로 나눔"}[dom]
    else:
        cands = ["식상", "재성", "관성"]; reason = "중화에 가까워 흐름을 트는 쪽"
    cand_elems = [elem_of[g] for g in cands]

    # 조후 우선(극단 아닐 때)
    if need and level not in ("극약", "극강"):
        yong = need; method = "조후"
        hui = cand_elems[0] if cand_elems[0] != yong else (cand_elems[1] if len(cand_elems) > 1 else GEN_INV(yong))
    else:
        yong = cand_elems[0]; method = "억부"
        hui = cand_elems[1] if len(cand_elems) > 1 else GEN_INV(yong)
    gi = CTRL_INV(yong)  # 용신을 극하는 오행
    unfav = [gi]
    if level in ("신강", "극강"):
        strong = "비겁" if grp["비겁"] >= grp["인성"] else "인성"
        if elem_of[strong] not in unfav and elem_of[strong] not in (yong, hui): unfav.append(elem_of[strong])
    unfav = [u for u in unfav if u not in (yong, hui)]
    fav = [yong] + ([hui] if hui and hui != yong else [])
    ko = lambda e: f"{ELEM_KO[e]}({sipsin_group(ds, e)})"
    summary = (f"{level}(돕는 힘 {ratio:.0%}, {'득령' if deukryeong else '실령'}), {season} 생"
               + (f"이라 {ELEM_KO[need]} 조후" if need else "") + f" → 용신 {ko(yong)}, 희신 {ko(hui)}, 기신 {'·'.join(ko(u) for u in unfav)}. {reason}.")
    return {
        "strength": {"ratio": round(ratio, 2), "level": level, "support": round(support, 2), "drain": round(drain, 2),
                     "elements": E, "groups": {k: round(v, 2) for k, v in grp.items()}, "deukryeong": deukryeong},
        "johu": {"season": season, "need": need},
        "yongshin": yong, "huishin": hui, "gishin": unfav, "method": method,
        "favorable_elements": fav, "unfavorable_elements": unfav,
        "summary": summary, "note": "억부+조후 단순 추정. 전문가 감정과 다를 수 있어 natal.json favorable_elements 로 덮어쓸 수 있음",
    }


def GEN_INV(e: str) -> str:
    """e를 생하는 오행."""
    return next(k for k, v in GEN.items() if v == e)


def CTRL_INV(e: str) -> str:
    """e를 극하는 오행."""
    return next(k for k, v in CTRL.items() if v == e)


if __name__ == "__main__":
    import json, sys
    from manseryeok import natal_chart
    c = natal_chart(json.load(open(sys.argv[1] if len(sys.argv) > 1 else "data/natal.json")))
    print(json.dumps(c["yongshin"], ensure_ascii=False, indent=1))
