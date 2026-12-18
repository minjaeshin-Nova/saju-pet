"""오늘·내일 일진 → out/today.json, out/tomorrow.json.
사용: daily.py [--date YYYY-MM-DD] [--dry-run] [--force] [--tomorrow-claude] [--print]"""
from __future__ import annotations
import argparse, datetime as dt, fcntl, json, os, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from manseryeok import natal_chart, profile
from daily_rules import evaluate
from writer import build_prompt, call_claude, from_template, assert_no_leak

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "out"; DATA = ROOT / "data"
LOG = OUT / "daily.log"


def log(msg: str) -> None:
    OUT.mkdir(exist_ok=True)
    with open(LOG, "a") as f:
        f.write(dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S ") + msg + "\n")


def atomic_write(path: Path, obj: dict) -> None:
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(obj, ensure_ascii=False, indent=2))
    os.replace(tmp, path)


def make(date: dt.date, chart, rules, periods, natal, use_claude: bool) -> dict:
    j = evaluate(date, chart, rules, periods, natal)
    text, meta = (None, {"model": None})
    if use_claude:
        text, meta = call_claude(build_prompt(j))
    source = "claude" if text else "template"
    if not text:
        text = from_template(j)
    doc = {"schema_version": 1, **j, **text, "source": source, "model": meta.get("model") if source == "claude" else None,
           "claude_error": meta.get("error"), "cost_usd": meta.get("cost_usd"),
           "generated_at": dt.datetime.now().astimezone().isoformat(timespec="seconds")}
    assert_no_leak(json.dumps(doc, ensure_ascii=False), natal)
    return doc


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--date"); ap.add_argument("--dry-run", action="store_true", help="Claude 호출 없이 템플릿")
    ap.add_argument("--force", action="store_true"); ap.add_argument("--tomorrow-claude", action="store_true")
    ap.add_argument("--print", action="store_true")
    a = ap.parse_args()
    date = dt.date.fromisoformat(a.date) if a.date else dt.date.today()
    OUT.mkdir(exist_ok=True)
    lock = open(OUT / ".lock", "w")
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        log("skip: another run holds the lock"); return 0
    today_p = OUT / "today.json"
    if today_p.exists() and not a.force:
        try:
            cur = json.loads(today_p.read_text())
            if cur.get("date") == date.isoformat() and (cur.get("source") == "claude" or a.dry_run):
                log(f"skip: today.json already {date} ({cur.get('source')})"); return 0
        except Exception:
            pass
    natal = json.load(open(DATA / "natal.json"))
    if (os.stat(DATA / "natal.json").st_mode & 0o077):
        log("warn: natal.json permission is not 600")
    chart = natal_chart(natal)
    rules = json.load(open(DATA / "rules.json"))
    periods = json.load(open(DATA / "periods.json")) if (DATA / "periods.json").exists() else None
    atomic_write(OUT / "profile.json", {**profile(chart, natal), "yongshin_summary": chart["yongshin"]["summary"],
                                        "generated_at": dt.datetime.now().astimezone().isoformat(timespec="seconds")})
    t0 = time.time()
    today = make(date, chart, rules, periods, natal, use_claude=not a.dry_run)
    tomorrow = make(date + dt.timedelta(days=1), chart, rules, periods, natal, use_claude=(a.tomorrow_claude and not a.dry_run))
    atomic_write(today_p, today); atomic_write(OUT / "tomorrow.json", tomorrow)
    log(f"ok {date} {today['ganji']} score={today['score']} grade={today['grade']} source={today['source']} "
        f"err={today.get('claude_error')} cost={today.get('cost_usd')} took={time.time()-t0:.1f}s")
    if a.print:
        print(json.dumps(today, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
