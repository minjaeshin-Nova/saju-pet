"""문장 생성: claude -p(구조화 출력) → 실패 시 templates.json. 프롬프트엔 화이트리스트 필드만 나간다."""
from __future__ import annotations
import json, os, re, shutil, subprocess, time
from pathlib import Path
from manseryeok import ELEM_KO

ROOT = Path(__file__).resolve().parent.parent
def find_claude() -> str:
    """claude 실행 파일. 순서: data/pet.json claudePath → 환경변수 SAJU_CLAUDE → PATH → 흔한 설치 위치.
    launchd 에서 도는 엔진은 PATH 가 최소라 홈브루·npm 위치를 직접 본다. 못 찾으면 ""(템플릿 문장)."""
    cands = []
    try:
        cp = json.loads((ROOT / "data/pet.json").read_text()).get("claudePath")
        if cp: cands.append(os.path.expanduser(cp))
    except Exception:
        pass
    if os.environ.get("SAJU_CLAUDE"): cands.append(os.path.expanduser(os.environ["SAJU_CLAUDE"]))
    w = shutil.which("claude")
    if w: cands.append(w)
    cands += [os.path.expanduser(c) for c in ("~/.local/bin/claude", "~/.claude/local/claude", "/opt/homebrew/bin/claude",
                                               "/usr/local/bin/claude", "~/.npm-global/bin/claude", "~/.volta/bin/claude", "~/.bun/bin/claude")]
    for c in cands:
        if c and os.path.isfile(c) and os.access(c, os.X_OK): return c
    return ""


CLAUDE = find_claude()
NO_CLAUDE = "claude 없음: Claude Code 를 설치·로그인하거나 data/pet.json 의 claudePath 에 경로를 적어 줘"
PROMPT_FIELDS = ["date", "weekday", "ganji", "ganji_ko", "sipsin", "twelve_stage", "score", "grade", "reasons", "hints", "categories",
                 "best_hours", "worst_hours"]
MODEL = os.environ.get("SAJU_MODEL", "claude-sonnet-5-5")


def build_prompt(j: dict) -> dict:
    p = {k: j[k] for k in PROMPT_FIELDS if k in j}
    ctx = j.get("context") or {}
    m, y = ctx.get("month"), ctx.get("year")
    p["favorable_elements"] = [ELEM_KO.get(e, e) for e in (j.get("favorable") or [])]
    p["unfavorable_elements"] = [ELEM_KO.get(e, e) for e in (j.get("unfavorable") or [])]
    p["layers"] = {k: {"ganji": v["ganji"], "grade": v["grade"], "reasons": v["reasons"][:2]} for k, v in (j.get("layers") or {}).items()}
    p["context"] = {
        "month_title": m and m["title"], "month_body": m and m["body"],
        "year_title": y and y["title"], "year_body": y and y["body"],
        "next_jie": ctx.get("next_jie"), "feedback_due": ctx.get("feedback_due"),
    }
    return p


def assert_no_leak(text: str, natal: dict) -> None:
    b = natal.get("birth_local", "")
    if not b: return
    y, m, d = b[:4], b[5:7], b[8:10]
    for pat in (b[:10], f"{y}년", f"{int(m)}월 {int(d)}일", f"{y}-{m}-{d}", f"{y}.{m}.{d}", f"{y}.{int(m)}.{int(d)}"):
        if pat and pat in text:
            raise RuntimeError("natal leak: " + pat)


def call_claude(prompt: dict, timeout: int = 120) -> tuple[dict | None, dict]:
    schema = (ROOT / "data/claude_schema.json").read_text()
    system = (ROOT / "data/system_prompt.txt").read_text()
    user = "다음 입력으로 오늘 일진 메모를 JSON으로 써라.\n" + json.dumps(prompt, ensure_ascii=False)
    cmd = [CLAUDE, "-p", user, "--model", MODEL, "--effort", "low", "--output-format", "json", "--json-schema", schema,
           "--system-prompt", system, "--tools", "", "--strict-mcp-config", "--disable-slash-commands",
           "--setting-sources", "", "--no-session-persistence", "--permission-mode", "dontAsk", "--max-budget-usd", "0.20"]
    t0 = time.time()
    meta = {"model": MODEL}
    if not CLAUDE:
        meta["error"] = NO_CLAUDE; return None, meta
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout, cwd=str(ROOT / "out"))
        meta["duration_s"] = round(time.time() - t0, 1)
        obj = json.loads(r.stdout)
        meta["cost_usd"] = obj.get("total_cost_usd")
        if obj.get("is_error") or obj.get("subtype") != "success" or "structured_output" not in obj:
            meta["error"] = (obj.get("result") or obj.get("api_error") or "no structured_output")[:200]
            return None, meta
        so = obj["structured_output"]
        if not valid_text(so):
            meta["error"] = "length/shape check failed"; return None, meta
        return so, meta
    except subprocess.TimeoutExpired:
        meta["error"] = "timeout"; return None, meta
    except Exception as e:  # 비JSON 등
        meta["error"] = f"{type(e).__name__}: {str(e)[:150]}"; return None, meta


def valid_text(so: dict) -> bool:
    try:
        return (0 < len(so["headline"]) <= 30 and 0 < len(so["one_liner"]) <= 45
                and len(so["good"]) == 2 and len(so["caution"]) == 2
                and all(0 < len(x) <= 70 for x in so["good"] + so["caution"])
                and len(so.get("time_tip") or "") <= 60)
    except Exception:
        return False


def from_template(j: dict) -> dict:
    t = json.loads((ROOT / "data/templates.json").read_text())
    g = j["grade"]; sub = {"ganji": j["ganji"], "ganji_ko": j["ganji_ko"], "sipsin": j["sipsin"]}
    good = (j["hints"]["do"] or t["empty_good"])[:2]
    caution = (j["hints"]["avoid"] or t["empty_caution"])[:2]
    if len(good) < 2: good = good + t["empty_good"][:1]
    if len(caution) < 2: caution = caution + t["empty_caution"][:1]
    tip = None
    if j.get("best_hours"): tip = f"{j['best_hours'][0]['range']}({j['best_hours'][0]['branch_ko']}시)가 가장 좋음"
    if j.get("worst_hours"): tip = (tip + ", " if tip else "") + f"{j['worst_hours'][0]['range']}는 피하기"
    return {"headline": t["headline"][g].format(**sub), "one_liner": t["one_liner"][g].format(**sub),
            "good": good, "caution": caution, "time_tip": tip}
