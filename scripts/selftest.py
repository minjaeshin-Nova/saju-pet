"""엔진 자가 검증. 실패하면 비0 종료."""
import datetime as dt, json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from manseryeok import natal_chart, day_pillar, month_pillar, year_pillar, solar_terms_kst
ROOT = Path(__file__).resolve().parent.parent
natal = json.load(open(ROOT / "data/natal.json")); c = natal_chart(natal)
fails = []
def check(name, got, exp):
    ok = got == exp; print(("ok  " if ok else "FAIL"), name, got, "" if ok else f"(expected {exp})")
    if not ok: fails.append(name)
# 내 원국 기대값은 natal.json에 적어 둔 것만 검사(공유용: 없으면 건너뜀)
if natal.get("expected_pillars"):
    check("원국 네 기둥", c["pillars"], natal["expected_pillars"])
if natal.get("expected_gongmang_year"):
    check("년공망", c["gongmang_year"], natal["expected_gongmang_year"])
if natal.get("expected_dayun"):   # {"2026": "癸酉"}
    for y, g in natal["expected_dayun"].items():
        check(f"대운 {y}", next((d["ganji"] for d in c["dayun"] if d["start_year"] <= int(y) <= d["end_year"]), None), g)
check("일진 2026-12-07", day_pillar(dt.date(2026, 12, 7)), "乙卯")
check("일진 2026-12-17", day_pillar(dt.date(2026, 12, 17)), "乙丑")
check("일진 2000-01-01", day_pillar(dt.date(2000, 1, 1)), "戊午")
check("월주 2026-12-17", month_pillar(dt.date(2026, 12, 17)), "庚子")
check("월주 2027-01-10", month_pillar(dt.date(2027, 1, 10)), "辛丑")
check("년·월주 2027-02-10", (year_pillar(dt.date(2027, 2, 10)), month_pillar(dt.date(2027, 2, 10))), ("丁未", "壬寅"))
check("大雪 2026 KST", solar_terms_kst(2026)["大雪"].strftime("%m-%d %H:%M"), "12-07 11:52")  # 캘린더 「11:52 대설 절입」
check("立春 2027 날짜", solar_terms_kst(2027)["立春"].strftime("%m-%d"), "02-04")
# periods.json 정합
pp = ROOT / "data/periods.json"
per = json.load(open(pp))["periods"] if pp.exists() else []
for p in per:
    for g in p["pillars"]:
        mid = dt.date.fromisoformat(p["start"]) + dt.timedelta(days=3)
        if p["kind"] == "month" and len(p["pillars"]) == 1:
            check(f"periods {p['title'][:12]} 월주", month_pillar(mid), g)
        if p["kind"] == "year":
            check(f"periods {p['title'][:12]} 년주", year_pillar(mid), g)
# 추가: 12운성·시주·용신·시진·층위
from manseryeok import twelve_stage, hour_pillar, profile
check("12운성 丙辰", twelve_stage("丙", "辰"), "관대")
check("시주 丙일 巳시", hour_pillar("丙", "巳"), "癸巳")
check("용신 추정 형태", {"favorable_elements", "strength", "yongshin"} <= set(c["yongshin"].keys()), True)
check("희기 오행 분리", set(c["favorable"]) & set(c["unfavorable"]), set())
import importlib; dr = importlib.import_module("daily_rules")
rules = json.load(open(ROOT / "data/rules.json")); pp = ROOT / "data/periods.json"
r = dr.evaluate(dt.date(2026, 12, 18), c, rules, json.load(open(pp)) if pp.exists() else None, natal)
check("시진 12개", len(r["hours"]), 12)
check("층위 월·세·대운", sorted(r["layers"].keys()), ["dayun", "month", "year"])
check("점수 범위", -5 <= r["score"] <= 5, True)
pr = profile(c, natal)
check("프로필 동물·오행 형태", (pr["animal"] in ["rat","ox","tiger","rabbit","dragon","snake","horse","goat","monkey","rooster","dog","pig"], pr["element"] in ["wood","fire","earth","metal","water"]), (True, True))
check("프로필에 생년 없음", natal["birth_local"][:10] in json.dumps(pr), False)
# 만세력 교차검증(짧게)
import subprocess
qc = subprocess.run([sys.executable, str(ROOT / "scripts/qc_manseryeok.py"), "--n", "300"], capture_output=True, text=True)
check("만세력 QC(sxtwl 300건)", qc.stdout.strip().splitlines()[-1] if qc.stdout else qc.stderr[-100:], "QC ALL OK")
print("\n" + ("ALL OK" if not fails else f"FAILED: {fails}"))
sys.exit(1 if fails else 0)
