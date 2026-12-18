"""펫에게 말 걸기: 질문 → claude -p(구조화 출력) → {answer, mood}.
입력: stdin JSON {"question": str, "history": [{"q": str, "a": str}]} 또는 --question.
프롬프트엔 원국 간지(네 기둥)·대운·희기·일진 평가(오늘부터 8일 + 질문에 나온 날짜·기간)·캘린더 맥락·메모·최근 대화가 들어가고
생년월일시는 들어가지 않는다(assert_no_leak). 질문에 남의 생년월일이 있으면 그 사람 일주를 계산해 궁합 맥락으로 넣고, 기록엔 가린다.
로컬 명령: 「기억해 …」「메모 …」 → data/notes.json 저장, 「메모 지워」「잊어」 → 비움, 「메모 보여줘」."""
from __future__ import annotations
import argparse, datetime as dt, json, re, subprocess, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from manseryeok import (natal_chart, current_dayun, ganji_ko, ELEM_KO, STEMS, BRANCHES, STEM_KO, BRANCH_KO, STEM_ELEM, sipsin, profile,
                        solar_terms_kst, year_pillar, month_pillar, JIE, JIE_KO)
from relations import branch_relations
from daily_rules import evaluate, score_ganji, grade_of
from dates_ko import parse as parse_dates
from writer import assert_no_leak, CLAUDE, MODEL, NO_CLAUDE

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "out"; DATA = ROOT / "data"
LOG = OUT / "ask.log"; NOTES = DATA / "notes.json"
MAX_ANSWER = 300
HISTORY_KEEP = 6
NOTE_KEEP_DAYS = 45
BIRTH_RE = re.compile(r"(\d{4})[-./년]\s*(\d{1,2})[-./월]\s*(\d{1,2})일?(?:\s*(?:생|출생|태어)[가-힣]*)?(?:\s*(?:오전|오후|새벽|저녁|밤)?\s*(\d{1,2})\s*[:시]\s*(\d{0,2})\s*분?)?")
ILJU_RE = re.compile(r"([甲乙丙丁戊己庚辛壬癸][子丑寅卯辰巳午未申酉戌亥])|([갑을병정무기경신임계][자축인묘진사오미신유술해])\s*일주")
KO2STEM = {v: k for k, v in STEM_KO.items()}; KO2BRANCH = {v: k for k, v in BRANCH_KO.items()}


def answer_style() -> str:
    """pet.json answerStyle: plain(기본, 쉬운 말) | saju(용어 사용)."""
    try:
        v = json.loads((DATA / "pet.json").read_text()).get("answerStyle")
        return v if v in ("plain", "saju") else "plain"
    except Exception:
        return "plain"


def log(msg: str) -> None:
    OUT.mkdir(exist_ok=True)
    with open(LOG, "a") as f:
        f.write(dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S ") + msg + "\n")


def rel_label(d: dt.date, today: dt.date) -> str:
    """오늘·내일·모레·글피 / 이번 주·다음 주·다다음 주 N요일 / N월 N일(요일)."""
    diff = (d - today).days
    if 0 <= diff <= 3: return ["오늘", "내일", "모레", "글피"][diff]
    wk = (d - dt.timedelta(days=d.weekday()) - (today - dt.timedelta(days=today.weekday()))).days // 7
    wd = "월화수목금토일"[d.weekday()]
    if wk == 0: return f"이번 주 {wd}요일"
    if wk == 1: return f"다음 주 {wd}요일"
    if wk == 2: return f"다다음 주 {wd}요일"
    if wk == -1: return f"지난주 {wd}요일"
    return f"{d.month}월 {d.day}일({wd})"


def day_brief(j: dict, short: bool = False, today: dt.date | None = None) -> dict:
    b = {"date": j["date"], "wd": j["weekday"], "ganji": j["ganji"], "sipsin": j["sipsin"], "score": j["score"], "grade": j["grade"]}
    if today: b["rel"] = rel_label(dt.date.fromisoformat(j["date"]), today)
    if short:
        b["why"] = j["reasons"][1:3]
    else:
        b["reasons"] = j["reasons"][:4]; b["twelve_stage"] = j["twelve_stage"]
        b["best_hours"] = [h["range"] for h in j["best_hours"]]; b["worst_hours"] = [h["range"] for h in j["worst_hours"]]
    return b


# ── 메모 ─────────────────────────────────────────────────
def load_notes() -> list[dict]:
    try:
        notes = json.loads(NOTES.read_text())
    except Exception:
        return []
    cutoff = (dt.date.today() - dt.timedelta(days=NOTE_KEEP_DAYS)).isoformat()
    return [n for n in notes if n.get("at", "") >= cutoff]


def save_notes(notes: list[dict]) -> None:
    NOTES.write_text(json.dumps(notes, ensure_ascii=False, indent=1))


def local_command(q: str) -> dict | None:
    m = re.match(r"^(기억해|메모)[:：]?\s*(.+)$", q)
    if m and not re.match(r"^메모\s*(보여|뭐|있|지워|삭제)", q):
        notes = load_notes(); notes.append({"at": dt.date.today().isoformat(), "text": m[2].strip()}); save_notes(notes[-10:])
        return {"answer": f"기억했어. ({len(notes[-10:])}개)", "mood": "neutral", "source": "local"}
    if re.search(r"^(메모\s*(지워|삭제)|잊어)", q):
        save_notes([]); return {"answer": "메모를 비웠어.", "mood": "neutral", "source": "local"}
    if re.search(r"^메모\s*(보여|뭐|있)", q):
        notes = load_notes()
        return {"answer": ("메모: " + " / ".join(n["text"] for n in notes)) if notes else "메모가 없어.", "mood": "neutral", "source": "local"}
    return None


# ── 연간(세운·월운) ─────────────────────────────────────
YEAR_RE = re.compile(r"내후년|내년|올해|이번\s*해|금년|새해|신년|신년운세|연간|한\s*해|(\d{4})\s*년(?!생)")


def year_targets(q: str, today: dt.date) -> list[int]:
    ys: list[int] = []
    for m in YEAR_RE.finditer(q):
        w = m[0]
        if m[1]: y = int(m[1])
        elif w == "내후년": y = today.year + 2
        elif w == "내년": y = today.year + 1
        elif w in ("새해", "신년", "신년운세"): y = today.year + 1 if today.month >= 11 else today.year
        else: y = today.year
        if 1900 <= y <= 2100 and y not in ys: ys.append(y)
    return ys[:2]


def year_context(year: int, chart: dict, rules: dict) -> dict:
    """입춘부터 다음 입춘까지. 세운 + 12개 월운(절입일 기준)을 같은 규칙으로 채점."""
    terms, terms_next = solar_terms_kst(year), solar_terms_kst(year + 1)
    ipchun, ipchun_next = terms["立春"], terms_next["立春"]
    yg = year_pillar(ipchun.date() + dt.timedelta(days=1))
    r = score_ganji(yg, chart, rules, with_sinsal=False)
    months = []
    for i, jie in enumerate(JIE):
        start = (terms if i < 11 else terms_next)[jie]
        end = (terms[JIE[i + 1]] if i < 10 else (terms_next[JIE[11]] if i == 10 else ipchun_next)) - dt.timedelta(days=1)
        mg = month_pillar(start.date() + dt.timedelta(days=1))
        mr = score_ganji(mg, chart, rules, with_sinsal=False)
        months.append({"from": start.strftime("%Y-%m-%d"), "to": end.strftime("%Y-%m-%d"), "label": f"{start.month}/{start.day}~{end.month}/{end.day}",
                       "ganji": mg, "ganji_ko": ganji_ko(mg), "score": mr["score"], "grade": grade_of(mr["score"], rules), "why": mr["reasons"][1:3]})
    best = [m["label"] for m in sorted(months, key=lambda m: -m["score"])[:3]]
    worst = [m["label"] for m in sorted(months, key=lambda m: m["score"])[:2]]
    dy = current_dayun(chart, year); dy_next = current_dayun(chart, year + 1)
    return {"year": year, "from": ipchun.strftime("%Y-%m-%d"), "to": (ipchun_next - dt.timedelta(days=1)).strftime("%Y-%m-%d"),
            "note": "사주의 한 해는 입춘부터. 그 전(1/1~입춘 전날)은 전년 세운",
            "ganji": yg, "ganji_ko": ganji_ko(yg), "sipsin": sipsin(chart["day_stem"], yg[0]), "score": r["score"], "grade": grade_of(r["score"], rules),
            "reasons": r["reasons"][:5], "months": months, "best_months": best, "worst_months": worst,
            "dayun": dy and f"{dy['ganji']}({dy['start_year']}~{dy['end_year']})",
            "dayun_change": (dy_next and dy and dy_next["ganji"] != dy["ganji"]) and f"{year + 1}년부터 대운 {dy_next['ganji']}" or None}


# ── 상대(궁합) ───────────────────────────────────────────
PRESENCE = Path.home() / "Library/Application Support/saju-pet/presence"


def neighbors(my_chart: dict, my_name: str) -> list[dict]:
    """같은 맥에서 지금 떠 있는 다른 펫(이름·일주·나와의 관계). 앱이 쓰는 존재 파일을 읽는다. 나 자신(이름·일주 같음)과 5초 넘게 조용한 파일은 뺀다."""
    out = []
    my = my_chart["pillars"]["day"]
    try:
        for f in sorted(PRESENCE.glob("*.json")):
            try: j = json.loads(f.read_text())
            except Exception: continue
            if time.time() - float(j.get("t", 0)) > 5: continue
            if j.get("name") == my_name and j.get("day_pillar") == my: continue
            their = j.get("day_pillar") or ""
            if len(their) != 2: continue
            out.append({"name": j.get("name"), "animal_ko": j.get("animal_ko"), "their_day_pillar": their, "their_day_pillar_ko": ganji_ko(their),
                        "their_stem_from_my_view": sipsin(my[0], their[0]),
                        "day_branch_relations": [r["kind"] for r in branch_relations(their[1], {"day": my})]})
    except Exception:
        pass
    return out[:6]


def partner_from_question(q: str, today: dt.date, my_chart: dict, nbrs: list[dict] | None = None) -> tuple[dict | None, str]:
    """질문에서 남의 생년월일(시) 또는 일주를 찾아 간단 궁합 맥락을 만들고, 가린 질문을 돌려준다."""
    masked = q
    m = BIRTH_RE.search(q)
    pillars = None; label = None
    if m and 1900 <= int(m[1]) <= today.year - 5:
        hh = int(m[4]) if m[4] else 12
        if m[4] and re.search(r"오후|저녁|밤", q[max(0, m.start()):m.end()]) and hh < 12: hh += 12
        mm = int(m[5]) if m[5] else 0
        try:
            natal = {"birth_local": f"{int(m[1]):04d}-{int(m[2]):02d}-{int(m[3]):02d}T{hh:02d}:{mm:02d}", "timezone": "Asia/Seoul",
                     "time_correction_minutes": None, "hour_unknown": not m[4], "late_zi_next_day": True, "gender": "M"}
            pillars = natal_chart(natal)["pillars"]
            label = "질문 속 생년월일"
            masked = q[:m.start()] + "[상대 생년월일]" + q[m.end():]
        except Exception:
            pillars = None
    if pillars is None:
        m2 = ILJU_RE.search(q)
        if m2:
            gj = m2[1] or (KO2STEM[m2[2][0]] + KO2BRANCH[m2[2][1]])
            if gj != my_chart["pillars"]["day"] or "상대" in q or "그 사람" in q:
                pillars = {"day": gj}; label = "질문 속 일주"
    if pillars is None and nbrs:   # 옆 펫 이름으로 물으면 그 펫의 일주
        for n in nbrs:
            nm = (n.get("name") or "").strip()
            if len(nm) >= 2 and nm in q:
                pillars = {"day": n["their_day_pillar"]}; label = f"같은 화면의 펫 {nm}"; break
    if not pillars:
        return None, masked
    my = my_chart["pillars"]["day"]; their = pillars["day"]
    rel = {
        "their_day_pillar": their, "their_day_pillar_ko": ganji_ko(their), "label": label,
        "their_stem_from_my_view": sipsin(my[0], their[0]), "my_stem_from_their_view": sipsin(their[0], my[0]),
        "day_branch_relations": [r["kind"] for r in branch_relations(their[1], {"day": my}) ],
        "same_element": STEM_ELEM[my[0]] == STEM_ELEM[their[0]],
    }
    if len(pillars) > 1:
        rel["their_pillars"] = {k: v for k, v in pillars.items() if v}
    return rel, masked


# ── 맥락 ─────────────────────────────────────────────────
def build_context(today: dt.date, q: str, natal: dict, chart: dict, rules: dict, periods: dict | None) -> tuple[dict, str, set[str]]:
    p = chart["pillars"]
    dy = current_dayun(chart, today.year)
    prof = profile(chart, natal)
    natal_summary = {
        "pillars": {k: v for k, v in p.items() if v},
        "day_stem": chart["day_stem"], "day_element": ELEM_KO[chart["day_element"]] + ("(양)" if chart["day_yang"] else "(음)"),
        "animal_title": prof["title"],
        "dayun": dy and f"{dy['ganji']}({dy['start_year']}~{dy['end_year']})",
        "gongmang_day": chart["gongmang_day"], "gongmang_year": chart["gongmang_year"],
        "strength": chart["yongshin"]["strength"]["level"], "yongshin_summary": chart["yongshin"]["summary"],
        "favorable_elements": [ELEM_KO[e] for e in chart["favorable"]], "unfavorable_elements": [ELEM_KO[e] for e in chart["unfavorable"]],
        "favorable_source": chart["favorable_source"],
    }
    cache: dict[str, dict] = {}
    def ev(d: dt.date) -> dict:
        k = d.isoformat()
        if k not in cache: cache[k] = evaluate(d, chart, rules, periods, natal)
        return cache[k]
    days = [day_brief(ev(today + dt.timedelta(days=i)), today=today) for i in range(0, 8)]
    outlook = [day_brief(ev(today + dt.timedelta(days=i)), short=True, today=today) for i in range(8, 31)]
    for o in outlook: o.pop("why", None)
    allowed = {d["date"] for d in days} | {o["date"] for o in outlook}
    nbrs = neighbors(chart, prof["name"])
    partner, masked_q = partner_from_question(q, today, chart, nbrs)
    ranges = []
    for r in parse_dates(masked_q, today):
        s, e = dt.date.fromisoformat(r["start"]), dt.date.fromisoformat(r["end"])
        if e < today - dt.timedelta(days=1): continue
        items = []
        d = s
        while d <= e:
            items.append(day_brief(ev(d), short=(e - s).days > 3, today=today)); allowed.add(d.isoformat()); d += dt.timedelta(days=1)
        entry = {"label": r["label"], "start": r["start"], "end": r["end"], "days": items}
        if len(items) > 3:
            entry["best"] = [x["date"] for x in sorted(items, key=lambda x: -x["score"])[:3]]
            entry["worst"] = [x["date"] for x in sorted(items, key=lambda x: x["score"])[:2]]
        ranges.append(entry)
    t0 = ev(today); ctx = t0["context"]
    m, y = ctx.get("month"), ctx.get("year")
    text = {}
    try:
        cur = json.loads((OUT / "today.json").read_text())
        if cur.get("date") == today.isoformat():
            text = {k: cur.get(k) for k in ("headline", "one_liner", "good", "caution", "time_tip")}
    except Exception:
        pass
    mon = today - dt.timedelta(days=today.weekday())
    context = {
        "today": today.isoformat(), "today_weekday": "월화수목금토일"[today.weekday()],
        "calendar": {"this_week": f"{mon.isoformat()}~{(mon + dt.timedelta(days=6)).isoformat()}",
                     "next_week": f"{(mon + dt.timedelta(days=7)).isoformat()}~{(mon + dt.timedelta(days=13)).isoformat()}",
                     "outlook_until": (today + dt.timedelta(days=30)).isoformat()},
        "natal": natal_summary,
        "today_text": text, "today_hours": [{"range": f"{h['from']}~{h['to']}", "grade": h["grade"]} for h in t0["hours"] if h["grade"] != "neutral"],
        "layers": {k: {"ganji": v["ganji"], "grade": v["grade"], "reasons": v["reasons"][:2]} for k, v in t0["layers"].items()},
        "days": days, "outlook": outlook, "ranges": ranges,
        "month": m and {"title": m["title"], "pillars": m["pillars"], "body": m["body"]},
        "year": y and {"title": y["title"], "pillars": y["pillars"], "body": y["body"]},
        "next_jie": ctx.get("next_jie"), "feedback_due": ctx.get("feedback_due"),
        "notes": [n["text"] for n in load_notes()],
        "partner": partner,
        "neighbors": nbrs,
        "years": [year_context(y, chart, rules) for y in year_targets(masked_q, today)],
    }
    return context, masked_q, allowed


# ── Claude 호출 ─────────────────────────────────────────
def call(question: str, history: list, context: dict, system: str, allowed: set[str], timeout: int = 90) -> tuple[dict | None, dict]:
    schema = (DATA / "ask_schema.json").read_text()
    payload = {"context": context, "history": history[-HISTORY_KEEP:], "question": question}
    base = "다음 입력을 근거로 질문에 JSON으로 답해라.\n" + json.dumps(payload, ensure_ascii=False)
    t0 = time.time(); meta = {"model": MODEL, "attempts": 0}
    if not CLAUDE:
        meta["error"] = NO_CLAUDE; return None, meta
    extra = ""
    for attempt in range(2):
        meta["attempts"] = attempt + 1
        cmd = [CLAUDE, "-p", base + extra, "--model", MODEL, "--effort", "low", "--output-format", "json", "--json-schema", schema,
               "--system-prompt", system, "--tools", "", "--strict-mcp-config", "--disable-slash-commands",
               "--setting-sources", "", "--no-session-persistence", "--permission-mode", "dontAsk", "--max-budget-usd", "0.30"]
        try:
            r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout, cwd=str(OUT))
            obj = json.loads(r.stdout)
            meta["cost_usd"] = round((meta.get("cost_usd") or 0) + (obj.get("total_cost_usd") or 0), 5)
            if obj.get("is_error") or obj.get("subtype") != "success" or "structured_output" not in obj:
                meta["error"] = str(obj.get("result") or obj.get("api_error") or "no structured_output")[:200]; break
            so = obj["structured_output"]
            if not (0 < len(so.get("answer", "")) <= MAX_ANSWER):
                meta["error"] = "answer length"; extra = "\n(답은 160자 안으로 줄여라.)"; continue
            bad = [d for d in so.get("dates_used", []) if d not in allowed]
            mentioned = {f"{int(m[1]):04d}-{int(m[2]):02d}-{int(m[3]):02d}" for m in re.finditer(r"(\d{4})-(\d{2})-(\d{2})", so["answer"])}
            bad += [d for d in mentioned if d not in allowed]
            if bad:
                meta["error"] = "ungrounded dates " + ",".join(bad[:3])
                extra = f"\n(주의: {', '.join(bad[:3])}는 입력에 없는 날짜다. 입력의 days·ranges에 있는 날짜만 말해라.)"; continue
            meta.pop("error", None); meta["duration_s"] = round(time.time() - t0, 1)
            return so, meta
        except subprocess.TimeoutExpired:
            meta["error"] = "timeout"; break
        except Exception as e:
            meta["error"] = f"{type(e).__name__}: {str(e)[:150]}"; break
    meta["duration_s"] = round(time.time() - t0, 1)
    return None, meta


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--question"); ap.add_argument("--date"); ap.add_argument("--dry-run", action="store_true", help="프롬프트만 출력")
    a = ap.parse_args()
    inp = {"question": a.question, "history": []} if a.question else json.load(sys.stdin)
    q = (inp.get("question") or "").strip()
    history = [h for h in (inp.get("history") or []) if isinstance(h, dict) and h.get("q") and h.get("a")]
    if not q:
        print(json.dumps({"answer": "질문이 비어 있어.", "mood": "neutral", "source": "local"}, ensure_ascii=False)); return 0
    loc = local_command(q)
    if loc:
        log(f"q={q!r} a={loc['answer']!r} source=local"); print(json.dumps(loc, ensure_ascii=False)); return 0
    today = dt.date.fromisoformat(a.date) if a.date else dt.date.today()
    if not (DATA / "natal.json").exists():
        out = {"answer": "아직 원국 설정이 안 돼서 기본 모습(용)이야. 펫을 우클릭해서 「원국 설정…」에 생년월일시를 넣어 주면 내 동물로 바뀌고 제대로 답할 수 있어.",
               "mood": "neutral", "source": "local"}
        log(f"q={q!r} a=(natal 없음) source=local"); print(json.dumps(out, ensure_ascii=False)); return 0
    natal = json.load(open(DATA / "natal.json"))
    chart = natal_chart(natal)
    rules = json.load(open(DATA / "rules.json"))
    periods = json.load(open(DATA / "periods.json")) if (DATA / "periods.json").exists() else None
    ctx, masked_q, allowed = build_context(today, q, natal, chart, rules, periods)
    prof = profile(chart, natal)
    style_name = answer_style()
    style = (DATA / f"ask_style_{style_name}.txt").read_text() if (DATA / f"ask_style_{style_name}.txt").exists() else ""
    system = (DATA / "ask_system_prompt.txt").read_text().format(name=prof["name"], animal_title=prof["title"], day_pillar=prof["day_pillar"], style=style)
    prompt_text = json.dumps({"context": ctx, "history": history, "question": masked_q}, ensure_ascii=False)
    assert_no_leak(prompt_text, natal)
    if a.dry_run:
        print(prompt_text); return 0
    so, meta = call(masked_q, history, ctx, system, allowed)
    if so:
        out = {"answer": so["answer"], "mood": so["mood"], "source": "claude", "model": meta["model"], "cost_usd": meta.get("cost_usd")}
    else:
        t = ctx["days"][0]
        today_line = f"오늘은 {ganji_ko(t['ganji'])}일 {t['sipsin']}, {'좋은' if t['grade']=='good' else '주의할' if t['grade']=='caution' else '보통'} 날이야."
        err = str(meta.get("error") or "")
        if err.startswith("claude 없음"):
            head = "Claude Code 를 못 찾아서 제대로 답을 못 해. 설치하고 로그인하면 돼(설치 위치가 다르면 data/pet.json 의 claudePath 에 경로). "
        elif "login" in err.lower() or "auth" in err.lower() or "api key" in err.lower():
            head = "Claude Code 로그인이 안 돼 있어서 답을 못 해. 터미널에서 claude 를 한 번 실행해 로그인해 줘. "
        else:
            head = f"지금은 답을 못 만들었어({err[:80]}). "
        out = {"answer": head + today_line, "mood": "neutral", "source": "template", "error": err}
    out["question_masked"] = masked_q
    assert_no_leak(json.dumps(out, ensure_ascii=False), natal)
    log(f"q={masked_q!r} a={out['answer']!r} mood={out['mood']} source={out['source']} cost={out.get('cost_usd')} took={meta.get('duration_s')}s "
        f"attempts={meta.get('attempts')} err={meta.get('error')} ranges={[r['label'] for r in ctx['ranges']]} years={[y['year'] for y in ctx['years']]} partner={bool(ctx['partner'])}")
    print(json.dumps(out, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
