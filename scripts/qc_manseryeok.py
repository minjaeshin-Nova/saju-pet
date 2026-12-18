"""만세력 교차검증. lunar_python 래퍼(manseryeok)를 sxtwl(寿星天文历)과 대조한다.
사용: qc_manseryeok.py [--n 2000] [--seed 1] [--verbose]
검사: 일진 · 년주·월주(절입 전후 하루는 따로 셈) · 시주 공식 · 절기 시각(±2분) · 표준시·서머타임 보정 · 절입 직전/직후 원국 · 생년 유출."""
from __future__ import annotations
import argparse, datetime as dt, json, random, subprocess, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import sxtwl
from manseryeok import (STEMS, BRANCHES, day_pillar, month_pillar, year_pillar, hour_pillar, solar_terms_kst, JIE,
                        auto_time_correction, natal_chart, twelve_stage, CST_TO_KST)

ROOT = Path(__file__).resolve().parent.parent
GAN = "甲乙丙丁戊己庚辛壬癸"; ZHI = "子丑寅卯辰巳午未申酉戌亥"
JIEQI_IDX = {  # sxtwl getJieQi(): 0 冬至 … 순서는 冬至부터 15도씩
    0: "冬至", 1: "小寒", 2: "大寒", 3: "立春", 4: "雨水", 5: "惊蛰", 6: "春分", 7: "清明", 8: "谷雨", 9: "立夏", 10: "小满", 11: "芒种",
    12: "夏至", 13: "小暑", 14: "大暑", 15: "立秋", 16: "处暑", 17: "白露", 18: "秋分", 19: "寒露", 20: "霜降", 21: "立冬", 22: "小雪", 23: "大雪"}


def gz(g) -> str:
    return GAN[g.tg] + ZHI[g.dz]


def near_jie(date: dt.date) -> bool:
    for y in (date.year,):
        for n, t in solar_terms_kst(y).items():
            if n in JIE and abs((t.date() - date).days) <= 1:
                return True
    return False


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=2000); ap.add_argument("--seed", type=int, default=1); ap.add_argument("--verbose", action="store_true")
    a = ap.parse_args()
    rnd = random.Random(a.seed)
    fails: list[str] = []
    def fail(msg: str):
        fails.append(msg)
        if a.verbose or len(fails) <= 10: print("FAIL", msg)

    # 1) 일진·년주·월주 (1900~2100 무작위)
    start = dt.date(1900, 1, 1); span = (dt.date(2100, 12, 31) - start).days
    n_day = n_year = n_month = n_month_near = 0
    for _ in range(a.n):
        d = start + dt.timedelta(days=rnd.randrange(span))
        s = sxtwl.fromSolar(d.year, d.month, d.day)
        if day_pillar(d) != gz(s.getDayGZ()): fail(f"일진 {d} ours={day_pillar(d)} sxtwl={gz(s.getDayGZ())}")
        n_day += 1
        nj = near_jie(d)
        yp, mp = year_pillar(d), month_pillar(d)
        if not nj:
            if yp != gz(s.getYearGZ()): fail(f"년주 {d} ours={yp} sxtwl={gz(s.getYearGZ())}")
            if mp != gz(s.getMonthGZ()): fail(f"월주 {d} ours={mp} sxtwl={gz(s.getMonthGZ())}")
            n_year += 1; n_month += 1
        else:
            n_month_near += 1  # 절입 전후는 시각 기준(우리)·날짜 기준(sxtwl) 차이가 있어 2)에서 시각으로 검사
    print(f"ok 일진 {n_day}건, 년·월주 {n_month}건 일치 (절입 ±1일 {n_month_near}건은 제외)")

    # 2) 절기 시각: 우리(KST) − 1h 와 sxtwl JD(UTC+8) 비교, ±2분
    n_jq = 0; worst = 0.0
    for y in range(1950, 2051, 7):
        ours = solar_terms_kst(y)
        d = dt.date(y, 1, 1)
        while d.year == y:
            s = sxtwl.fromSolar(d.year, d.month, d.day)
            if s.hasJieQi():
                name = JIEQI_IDX[s.getJieQi()]
                jd = s.getJieQiJD(); t = sxtwl.JD2DD(jd)
                sx = dt.datetime(int(t.Y), int(t.M), int(t.D), int(t.h), int(t.m), int(t.s)) + CST_TO_KST
                if name in ours:
                    diff = abs((ours[name] - sx).total_seconds()) / 60
                    worst = max(worst, diff); n_jq += 1
                    if diff > 2: fail(f"절기 {name} {y} ours={ours[name]} sxtwl={sx} diff={diff:.1f}분")
            d += dt.timedelta(days=1)
    print(f"ok 절기 시각 {n_jq}건, 최대 차이 {worst:.1f}분")

    # 3) 시주 공식 vs sxtwl.getShiGz
    n_h = 0
    for ds in range(10):
        for hb in range(12):
            ours = hour_pillar(STEMS[ds], BRANCHES[hb])
            sx = gz(sxtwl.getShiGz(ds, 0 if hb == 0 else hb * 2 - 1))  # 子時는 00시로(23시는 sxtwl이 다음날 일간으로 봄)
            if ours != sx: fail(f"시주 일간{STEMS[ds]} 시지{BRANCHES[hb]} ours={ours} sxtwl={sx}")
            n_h += 1
    print(f"ok 시주 {n_h}건")

    # 4) 표준시·서머타임 보정(분)
    for s, exp in [("1950-01-01T12:00", -30), ("1955-02-01T12:00", 0), ("1955-06-01T12:00", -60), ("1961-09-01T12:00", -30),
                   ("1988-07-01T12:00", -90), ("1988-11-01T12:00", -30), ("2026-12-18T12:00", -30)]:
        got = auto_time_correction(dt.datetime.fromisoformat(s))
        if got != exp: fail(f"보정 {s} ours={got} expected={exp}")
    print("ok 표준시·서머타임 보정 7건")

    # 5) 절입 직전·직후 원국(년·월은 출생 순간 기준), 서머타임 시주
    lc = solar_terms_kst(2000)["立春"]
    for delta, exp in ((-10, ("己卯", "丁丑")), (+10, ("庚辰", "戊寅"))):
        b = (lc + dt.timedelta(minutes=delta)).strftime("%Y-%m-%dT%H:%M")
        c = natal_chart({"birth_local": b, "timezone": "Asia/Seoul", "time_correction_minutes": None, "late_zi_next_day": True, "gender": "M"})
        got = (c["pillars"]["year"], c["pillars"]["month"])
        if got != exp: fail(f"절입 {delta:+}분 원국 ours={got} expected={exp}")
    c = natal_chart({"birth_local": "1988-07-01T13:30", "timezone": "Asia/Seoul", "time_correction_minutes": None, "late_zi_next_day": True, "gender": "F"})
    if c["pillars"]["hour"][1] != "午" or c["time_correction_minutes"] != -90: fail(f"서머타임 시주 {c['pillars']} corr={c['time_correction_minutes']}")
    c = natal_chart({"birth_local": "2001-03-10T23:40", "timezone": "Asia/Seoul", "time_correction_minutes": -30, "late_zi_next_day": True, "gender": "M"})
    if c["pillars"]["day"] != day_pillar(dt.date(2001, 3, 11)) or c["pillars"]["hour"] != "壬子": fail(f"23시 이후 다음날 일주 {c['pillars']}")
    c2 = natal_chart({"birth_local": "2001-03-10T23:40", "timezone": "Asia/Seoul", "time_correction_minutes": -30, "late_zi_next_day": False, "gender": "M"})
    if c2["pillars"]["day"] != day_pillar(dt.date(2001, 3, 10)) or c2["pillars"]["hour"] != "壬子": fail(f"야자시(일주 당일) {c2['pillars']}")
    c3 = natal_chart({"birth_local": "1990-03-05T12:00", "timezone": "Asia/Seoul", "time_correction_minutes": None, "hour_unknown": True, "late_zi_next_day": True, "gender": "M"})
    if c3["pillars"]["hour"] is not None or c3["pillars"]["day"] != gz(sxtwl.fromSolar(1990, 3, 5).getDayGZ()): fail(f"시간 모름 {c3['pillars']}")
    print("ok 절입 전후·서머타임·야자시·시간 모름 원국 6건")

    # 6) 12운성 표본
    for s, b, exp in (("甲", "亥", "장생"), ("丙", "午", "제왕"), ("丙", "寅", "장생"), ("乙", "午", "장생"), ("庚", "酉", "제왕"), ("壬", "申", "장생"), ("癸", "卯", "장생"), ("丙", "辰", "관대"), ("丙", "戌", "묘")):
        if twelve_stage(s, b) != exp: fail(f"12운성 {s}{b} ours={twelve_stage(s, b)} expected={exp}")
    print("ok 12운성 9건")

    # 7) 생년 유출: 실제 natal로 daily/ask dry-run 이 assert_no_leak 을 통과하는지
    if (ROOT / "data/natal.json").exists():
        py = sys.executable
        for cmd in ([py, "scripts/daily.py", "--dry-run", "--date", "2026-12-18"], [py, "scripts/ask.py", "--question", "오늘 어때", "--dry-run"]):
            r = subprocess.run(cmd, capture_output=True, text=True, cwd=str(ROOT))
            if r.returncode != 0: fail(f"유출검사 {cmd[1]} rc={r.returncode} {r.stderr[-200:]}")
            natal = json.load(open(ROOT / "data/natal.json")); b = natal["birth_local"][:10]
            if b in r.stdout: fail(f"유출검사 {cmd[1]} stdout에 생년월일")
        print("ok 생년 유출 검사 2건")

    print("\n" + ("QC ALL OK" if not fails else f"QC FAILED {len(fails)}건"))
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
