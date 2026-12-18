"""예측 vs 체감 대조. review.py [--month YYYY-MM]"""
import argparse, csv, statistics as st
from pathlib import Path
CSV = Path(__file__).resolve().parent.parent / "data/feedback.csv"
ap = argparse.ArgumentParser(); ap.add_argument("--month"); a = ap.parse_args()
rows = [r for r in csv.DictReader(open(CSV))] if CSV.exists() else []
if a.month: rows = [r for r in rows if r["date"].startswith(a.month)]
if not rows: print("기록 없음"); raise SystemExit
print("날짜        일진  예측   체감  차이  등급     메모")
diffs, signs = [], []
for r in rows:
    p = float(r["predicted_score"] or 0); f = int(r["felt"])
    diffs.append(abs(p - f)); signs.append((p > 0) == (f > 0) if p and f else None)
    print(f"{r['date']}  {r['ganji']}  {p:+.1f}  {f:+d}   {abs(p-f):.1f}  {r['predicted_grade']:<8} {r['note']}")
s = [x for x in signs if x is not None]
print(f"\n건수 {len(rows)} · 평균 절대 오차 {st.mean(diffs):.2f} · 부호 일치 {sum(s)}/{len(s)}" if s else f"\n건수 {len(rows)} · 평균 절대 오차 {st.mean(diffs):.2f}")
for g in ("good", "neutral", "caution"):
    fs = [int(r["felt"]) for r in rows if r["predicted_grade"] == g]
    if fs: print(f"  {g}: 평균 체감 {st.mean(fs):+.1f} ({len(fs)}건)")
