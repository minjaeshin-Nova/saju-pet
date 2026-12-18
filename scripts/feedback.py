"""체감 기록. feedback.py --felt N [--date YYYY-MM-DD] [--note "..."] → data/feedback.csv (같은 날은 덮어씀)."""
import argparse, csv, datetime as dt, json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
CSV = ROOT / "data/feedback.csv"
FIELDS = ["date", "felt", "predicted_score", "predicted_grade", "ganji", "source", "note"]

ap = argparse.ArgumentParser()
ap.add_argument("--felt", type=int, required=True); ap.add_argument("--date"); ap.add_argument("--note", default="")
a = ap.parse_args()
if not -5 <= a.felt <= 5: sys.exit("felt는 -5~+5")
date = a.date or dt.date.today().isoformat()
pred = {}
for name in ("today.json", "tomorrow.json"):
    p = ROOT / "out" / name
    if p.exists():
        d = json.loads(p.read_text())
        if d.get("date") == date: pred = d; break
if not pred:
    sys.path.insert(0, str(ROOT / "scripts"))
    from manseryeok import natal_chart; from daily_rules import evaluate
    natal = json.load(open(ROOT / "data/natal.json"))
    pred = evaluate(dt.date.fromisoformat(date), natal_chart(natal), json.load(open(ROOT / "data/rules.json")),
                    json.load(open(ROOT / "data/periods.json")), natal); pred["source"] = "recalc"
rows = []
if CSV.exists():
    rows = [r for r in csv.DictReader(open(CSV)) if r["date"] != date]
rows.append({"date": date, "felt": a.felt, "predicted_score": pred.get("score"), "predicted_grade": pred.get("grade"),
             "ganji": pred.get("ganji"), "source": pred.get("source"), "note": a.note})
rows.sort(key=lambda r: r["date"])
with open(CSV, "w", newline="") as f:
    w = csv.DictWriter(f, FIELDS); w.writeheader(); w.writerows(rows)
print(f"saved {date} felt={a.felt} predicted={pred.get('score')} ({pred.get('grade')})")
