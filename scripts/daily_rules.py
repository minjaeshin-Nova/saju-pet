"""오늘 일진 사실 → 점수·등급·근거·힌트. 문장은 만들지 않는다(그건 daily.py).
층위: 일진(핵심) + 월운·세운·대운(같은 규칙으로 따로 채점, 일진엔 작은 가중으로만 더함) + 시진 12개."""
from __future__ import annotations
import datetime as dt, json
from manseryeok import (STEM_ELEM, BRANCH_ELEM, ELEM_KO, BRANCHES, ganji_ko, sipsin, day_pillar, month_pillar, year_pillar,
                        hour_pillar, twelve_stage, next_jie, prev_jie, JIE_KO, current_dayun)
from relations import branch_relations, stem_relations, sinsal, PILLAR_KO, CHUNG, YUKHAP

WEEKDAY_KO = "월화수목금토일"


def topic(word: str) -> str:
    """은/는 조사."""
    code = ord(word[-1])
    return word + ("은" if 0xAC00 <= code <= 0xD7A3 and (code - 0xAC00) % 28 else "는")


def dedupe(xs: list[str]) -> list[str]:
    out = []
    for x in xs:
        if x not in out: out.append(x)
    return out


def grade_of(score: float, rules: dict) -> str:
    th = rules["grade_thresholds"]
    return "good" if score >= th["good"] else "caution" if score <= th["caution"] else "neutral"


def score_ganji(gj: str, chart: dict, rules: dict, *, with_sinsal: bool = True, with_stage: bool = True) -> dict:
    """간지 하나(일진·월운·세운·대운·시주)를 원국에 대고 채점. 반환 {score, reasons, tags}."""
    ds, db = gj[0], gj[1]
    d_stem = chart["day_stem"]
    ss = sipsin(d_stem, ds)
    score = 0.0; reasons: list[str] = []; tags: list[str] = []
    fav = chart.get("favorable") or []; unfav = chart.get("unfavorable") or []

    # 1) 천간 십신
    score += rules["sipsin"].get(ss, 0); tags.append(ss)
    reasons.append(f"{ds}({ELEM_KO[STEM_ELEM[ds]]}) {ss}")
    # 2) 희신·기신 오행(천간·지지 각각)
    for e, where in ((STEM_ELEM[ds], "천간"), (BRANCH_ELEM[db], "지지")):
        if e in fav:
            score += rules["favorable_element_bonus"] * (1.0 if where == "천간" else 0.7); tags.append("희신")
            reasons.append(f"{where} {topic(ELEM_KO[e])} 희신")
        elif e in unfav:
            score += rules["unfavorable_element_penalty"] * (1.0 if where == "천간" else 0.7); tags.append("기신")
            reasons.append(f"{where} {topic(ELEM_KO[e])} 기신")
    # 3) 지지 관계(+합화 오행의 희기)
    natal_p = {k: v for k, v in chart["pillars"].items() if v}
    for r in branch_relations(db, natal_p):
        k = r["kind"]
        key = k + "_day" if (r.get("pillar") == "day" and (k + "_day") in rules["branch"]) else k
        w = rules["branch"].get(key, 0)
        if not key.endswith("_day") and r.get("pillar"):
            w *= rules.get("position_weight", {}).get(r["pillar"], 1.0)
        score += w; tags.append(key)
        if "group" in r:
            reasons.append(f"{db}: {r['group']} {k}")
        else:
            reasons.append(f"{db}: {PILLAR_KO[r['pillar']]} {r['with']}와 {k}")
        if r.get("elem"):
            hw = rules.get("hap_elem_weight", 0.3)
            if r["elem"] in fav: score += hw; reasons.append(f"합해서 {ELEM_KO[r['elem']]}(희신)")
            elif r["elem"] in unfav: score -= hw; reasons.append(f"합해서 {ELEM_KO[r['elem']]}(기신)")
    # 4) 천간 관계
    for r in stem_relations(ds, natal_p):
        key = r["kind"] + ("_day" if r["pillar"] == "day" else "")
        w = rules["stem"].get(key, 0)
        if not key.endswith("_day"):
            w *= rules.get("position_weight", {}).get(r["pillar"], 1.0)
        score += w; tags.append(key)
        reasons.append(f"{ds}: {PILLAR_KO[r['pillar']]} {r['with']}와 {r['kind']}")
    # 5) 신살
    if with_sinsal:
        for s in sinsal(gj, chart):
            score += rules["sinsal"].get(s, 0); tags.append(s); reasons.append(s)
    # 6) 12운성(일간이 그 지지에서 얻는 기세)
    if with_stage:
        st = twelve_stage(d_stem, db)
        w = rules.get("twelve_stage", {}).get(st, 0)
        score += w; tags.append("12운성_" + st)
        if w: reasons.append(f"12운성 {st}")
    return {"score": round(score, 2), "reasons": dedupe(reasons), "tags": tags}


def hints_for(tags: list[str], rules: dict) -> tuple[list[str], list[str], list[str]]:
    do, avoid, cats = [], [], []
    for t in tags:
        h = rules["hints"].get(t) or rules["hints"].get(t.replace("_day", ""))
        if not h: continue
        for x in h.get("do", []):
            if x not in do: do.append(x)
        for x in h.get("avoid", []):
            if x not in avoid: avoid.append(x)
        if h.get("cat") and h["cat"] not in cats: cats.append(h["cat"])
    return do, avoid, cats


def hour_slots(date: dt.date, day_gj: str, chart: dict, rules: dict) -> list[dict]:
    """12시진. 경계는 표준시 기준 시진(子 23~01 …)에 출생 보정(진태양시)을 되돌려 벽시계로 표기."""
    shift = -int(chart.get("time_correction_minutes", -30))  # −30 보정이면 벽시계로 +30분
    th = rules.get("hour_thresholds", {"good": 1.2, "caution": -1.2})
    out = []
    for i, b in enumerate(BRANCHES):
        start_min = (23 * 60 + i * 120 + shift) % (24 * 60)
        end_min = (start_min + 120) % (24 * 60)
        gj = hour_pillar(day_gj[0], b)
        r = score_ganji(gj, chart, rules, with_sinsal=False, with_stage=True)
        sc = max(-3.0, min(3.0, round(r["score"] * rules.get("hour_scale", 0.8), 1)))
        g = "good" if sc >= th["good"] else "caution" if sc <= th["caution"] else "neutral"
        do, avoid, _ = hints_for(r["tags"], rules)
        out.append({"branch": b, "branch_ko": ganji_ko(gj)[1], "ganji": gj, "from": f"{start_min // 60:02d}:{start_min % 60:02d}",
                    "to": f"{end_min // 60:02d}:{end_min % 60:02d}", "score": sc, "grade": g,
                    "note": (do[0] if g == "good" and do else avoid[0] if g == "caution" and avoid else None)})
    return out


def evaluate(date: dt.date, chart: dict, rules: dict, periods: dict | None, natal: dict) -> dict:
    gj = day_pillar(date)
    core = score_ganji(gj, chart, rules)
    score = core["score"]; reasons = list(core["reasons"]); tags = list(core["tags"])

    # 층위: 월운·세운·대운(각각 따로 채점) + 일진과 월운의 직접 관계
    layers = {}
    lw = rules.get("layer_weight", {"month": 0.15, "year": 0.1, "dayun": 0.05})
    mg, yg = month_pillar(date), year_pillar(date)
    dy = (current_dayun(chart, date.year) or {}).get("ganji")
    for name, g in (("month", mg), ("year", yg), ("dayun", dy)):
        if not g: continue
        r = score_ganji(g, chart, rules, with_sinsal=False)
        layers[name] = {"ganji": g, "ganji_ko": ganji_ko(g), "score": r["score"], "grade": grade_of(r["score"], rules), "reasons": r["reasons"][:4]}
        score += lw.get(name, 0) * r["score"]
    pair = frozenset((gj[1], mg[1]))
    if gj[1] != mg[1] and pair in CHUNG:
        score += rules.get("day_month_chung", -0.5); tags.append("일월충"); reasons.append(f"일진 {gj[1]}이 월운 {mg[1]}과 충")
    elif gj[1] != mg[1] and pair in YUKHAP:
        score += rules.get("day_month_hap", 0.3); tags.append("일월합"); reasons.append(f"일진 {gj[1]}이 월운 {mg[1]}과 합")

    score = max(-5.0, min(5.0, round(score, 1)))
    grade = grade_of(score, rules)
    do, avoid, cats = hints_for(tags, rules)

    # 시진
    hours = hour_slots(date, gj, chart, rules)
    best = sorted(hours, key=lambda h: -h["score"])[:2]
    worst = sorted(hours, key=lambda h: h["score"])[:2]

    # 맥락(캘린더 스냅샷은 있을 때만)
    ctx = context_for(date, periods) if periods else {"month": None, "year": None, "day": None}
    ctx["dayun"] = dy
    ctx["layers"] = {k: {"ganji": v["ganji"], "grade": v["grade"], "score": v["score"]} for k, v in layers.items()}
    pj, pt = prev_jie(dt.datetime(date.year, date.month, date.day, 23, 59))
    if pt.date() == date:
        reasons.append(f"절입일({JIE_KO[pj]} {pt.strftime('%H:%M')}부터 {month_pillar(date, 23)}월)")
        tags.append("절입일")
    nj, nt = next_jie(dt.datetime(date.year, date.month, date.day, 12))
    ctx["next_jie"] = {"name": JIE_KO[nj], "at": nt.strftime("%m-%d %H:%M"), "days": (nt.date() - date).days}

    return {
        "date": date.isoformat(), "weekday": WEEKDAY_KO[date.weekday()],
        "ganji": gj, "ganji_ko": ganji_ko(gj), "month_ganji": mg, "year_ganji": yg,
        "day_stem": chart["day_stem"], "sipsin": sipsin(chart["day_stem"], gj[0]), "twelve_stage": twelve_stage(chart["day_stem"], gj[1]),
        "score": score, "grade": grade,
        "reasons": reasons, "tags": tags, "categories": cats, "hints": {"do": do, "avoid": avoid},
        "layers": layers,
        "hours": hours, "best_hours": [{"range": f"{h['from']}~{h['to']}", "branch_ko": h["branch_ko"], "score": h["score"]} for h in best if h["grade"] == "good"],
        "worst_hours": [{"range": f"{h['from']}~{h['to']}", "branch_ko": h["branch_ko"], "score": h["score"]} for h in worst if h["grade"] == "caution"],
        "favorable": chart.get("favorable"), "unfavorable": chart.get("unfavorable"), "favorable_source": chart.get("favorable_source"),
        "context": ctx,
    }


def context_for(date: dt.date, periods: dict) -> dict:
    d = date.isoformat()
    out = {"month": None, "year": None, "day": None}
    for p in periods.get("periods", []):
        if p["start"] <= d < p["end_exclusive"]:
            item = {"title": p["title"], "emoji": p.get("emoji"), "pillars": p.get("pillars"), "scores": p.get("scores"), "body": p.get("body")}
            out[p["kind"]] = item
    for f in periods.get("feedback_checkpoints", []):
        if f["date"] == d:
            out["feedback_due"] = f["range_label"]
    return out


if __name__ == "__main__":
    import sys
    from manseryeok import natal_chart
    from pathlib import Path
    root = Path(__file__).resolve().parent.parent
    natal = json.load(open(root / "data/natal.json")); chart = natal_chart(natal)
    rules = json.load(open(root / "data/rules.json"))
    pp = root / "data/periods.json"; periods = json.load(open(pp)) if pp.exists() else None
    days = sys.argv[1:] or [dt.date.today().isoformat()]
    for d in days:
        r = evaluate(dt.date.fromisoformat(d), chart, rules, periods, natal)
        print(r["date"], r["weekday"], r["ganji"], r["sipsin"], r["twelve_stage"], r["score"], r["grade"], "|", "; ".join(r["reasons"]))
        print("   layers:", {k: (v["ganji"], v["score"], v["grade"]) for k, v in r["layers"].items()})
        print("   best:", r["best_hours"], "worst:", r["worst_hours"])
        print("   do:", r["hints"]["do"][:3]); print("   avoid:", r["hints"]["avoid"][:3])
