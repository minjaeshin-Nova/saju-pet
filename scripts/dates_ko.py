"""질문 속 한국어 날짜·기간 표현 → [{label, start, end}] (end 포함). 규칙 기반, 외부 라이브러리 없음.
지원: 2027-01-15 · 1/15 · 1월 15일 · 15일 · 오늘·내일·모레·글피·어제 · N일 뒤/후 · 이번/다음/다다음 주(+요일) · 주말 ·
이번/다음 달 · N월 · 연말·올해 말 · N월 중순/초/말 · 설·추석·크리스마스는 미지원(날짜로 물어야 함)."""
from __future__ import annotations
import datetime as dt, re

WEEKDAYS = {"월": 0, "화": 1, "수": 2, "목": 3, "금": 4, "토": 5, "일": 6}
MAX_RANGE_DAYS = 62


def _month_range(y: int, m: int) -> tuple[dt.date, dt.date]:
    start = dt.date(y, m, 1)
    end = (dt.date(y + (m == 12), m % 12 + 1, 1) - dt.timedelta(days=1))
    return start, end


def _week_range(base: dt.date, offset_weeks: int) -> tuple[dt.date, dt.date]:
    mon = base - dt.timedelta(days=base.weekday()) + dt.timedelta(weeks=offset_weeks)
    return mon, mon + dt.timedelta(days=6)


def _upcoming(y: int, m: int, d: int, today: dt.date, explicit_year: bool) -> dt.date | None:
    try:
        date = dt.date(y, m, d)
    except ValueError:
        return None
    if not explicit_year and date < today - dt.timedelta(days=7):
        try: date = dt.date(y + 1, m, d)
        except ValueError: return None
    return date


DATE_TOKEN = r"(?:\d{4}[-./년]\s*\d{1,2}[-./월]\s*\d{1,2}일?|\d{1,2}\s*[/월]\s*\d{1,2}일?|\d{1,2}일|오늘|내일|모레|글피|(?:이번|다음|다다음)\s*주(?:\s*[월화수목금토일]요일)?|[월화수목금토일]요일)"
AFTER_DAYS = 21


def _single(text: str, today: dt.date) -> dt.date | None:
    """날짜 토큰 하나 → 날짜(기간이면 시작일)."""
    r = parse(text, today, _no_connectors=True)
    return dt.date.fromisoformat(r[0]["start"]) if r else None


def parse(text: str, today: dt.date, _no_connectors: bool = False) -> list[dict]:
    out: list[dict] = []
    seen: set[tuple] = set()

    def add(label: str, start: dt.date, end: dt.date | None = None):
        end = end or start
        if (end - start).days > MAX_RANGE_DAYS: end = start + dt.timedelta(days=MAX_RANGE_DAYS)
        key = (start, end)
        if key in seen: return
        seen.add(key); out.append({"label": label, "start": start.isoformat(), "end": end.isoformat()})

    t = text
    # 기간 연결어(먼저 잡고, 잡힌 토큰은 지워서 단일 날짜로 중복 등록되지 않게)
    if not _no_connectors:
        for m in re.finditer(DATE_TOKEN + r"\s*(?:부터|에서)\s*" + DATE_TOKEN + r"\s*까지|" + DATE_TOKEN + r"\s*[~\-–]\s*" + DATE_TOKEN, t):
            toks = re.findall(DATE_TOKEN, m[0])
            if len(toks) >= 2:
                a, b = _single(toks[0], today), _single(toks[1], today)
                if a and b and b >= a: add(m[0].strip(), a, b); t = t.replace(m[0], " ")
        for m in re.finditer(DATE_TOKEN + r"\s*(?:이후|부터|이후로|이후에|이후엔|이후는|넘어서|지나서)", t):
            a = _single(re.findall(DATE_TOKEN, m[0])[0], today)
            if a: add(m[0].strip(), a, a + dt.timedelta(days=AFTER_DAYS)); t = t.replace(m[0], " ")
        for m in re.finditer(DATE_TOKEN + r"\s*까지", t):
            b = _single(re.findall(DATE_TOKEN, m[0])[0], today)
            if b and b >= today: add(m[0].strip(), today, b); t = t.replace(m[0], " ")
        for m in re.finditer(r"앞으로\s*(\d{1,2})\s*(일|주)", t):
            n = int(m[1]) * (7 if m[2] == "주" else 1); add(m[0], today, today + dt.timedelta(days=n))
        if re.search(r"올해\s*남은|남은\s*올해|올해\s*중|올해\s*안|연말|올해\s*말|이번\s*해", t):
            add("올해 남은 기간", today, dt.date(today.year, 12, 31))
    # 절대 날짜
    for m in re.finditer(r"(\d{4})[-./년]\s*(\d{1,2})[-./월]\s*(\d{1,2})일?", t):
        d = _upcoming(int(m[1]), int(m[2]), int(m[3]), today, True)
        if d: add(m[0].strip(), d)
    t2 = re.sub(r"\d{4}[-./년]\s*\d{1,2}[-./월]\s*\d{1,2}일?", " ", t)
    for m in re.finditer(r"(?<!\d)(\d{1,2})\s*[/월]\s*(\d{1,2})일?(?!\d)", t2):
        d = _upcoming(today.year, int(m[1]), int(m[2]), today, False)
        if d: add(m[0].strip(), d)
    t3 = re.sub(r"(?<!\d)\d{1,2}\s*[/월]\s*\d{1,2}일?", " ", t2)
    for m in re.finditer(r"(?<![\d월/])(\d{1,2})일(?!\s*(?:뒤|후|간|째|동안|전))", t3):
        d = _upcoming(today.year, today.month, int(m[1]), today, False)
        if d: add(m[0], d)
    # 상대 날짜
    rel = {"오늘": 0, "내일": 1, "모레": 2, "글피": 3, "어제": -1}
    for k, v in rel.items():
        if k in t: add(k, today + dt.timedelta(days=v))
    for m in re.finditer(r"(\d{1,2})일\s*(뒤|후)", t):
        add(m[0], today + dt.timedelta(days=int(m[1])))
    # 주
    for m in re.finditer(r"(이번|다음|다다음)\s*주(?:\s*(월|화|수|목|금|토|일)요일)?", t):
        off = {"이번": 0, "다음": 1, "다다음": 2}[m[1]]
        mon, sun = _week_range(today, off)
        if m[2]:
            add(m[0], mon + dt.timedelta(days=WEEKDAYS[m[2]]))
        else:
            add(m[0], max(mon, today) if off == 0 else mon, sun)
    if "주말" in t and not re.search(r"(이번|다음|다다음)\s*주", t):
        mon, _ = _week_range(today, 0)
        sat = mon + dt.timedelta(days=5)
        if sat < today: sat += dt.timedelta(days=7)
        add("주말", sat, sat + dt.timedelta(days=1))
    for m in re.finditer(r"(?<![이다번음])(월|화|수|목|금|토|일)요일", t):
        if re.search(r"(이번|다음|다다음)\s*주\s*" + m[1], t): continue
        d = today + dt.timedelta(days=(WEEKDAYS[m[1]] - today.weekday()) % 7)
        add(m[0], d)
    # 달
    for m in re.finditer(r"(이번|다음|다다음)\s*달", t):
        off = {"이번": 0, "다음": 1, "다다음": 2}[m[1]]
        y, mo = today.year, today.month + off
        y += (mo - 1) // 12; mo = (mo - 1) % 12 + 1
        s, e = _month_range(y, mo)
        add(m[0], max(s, today) if off == 0 else s, e)
    if re.search(r"이달|이번\s*달\s*안|월말", t):
        s, e = _month_range(today.year, today.month); add("이달", today, e)
    for m in re.finditer(r"(?<![\d/.-])(\d{1,2})월(?!\s*\d{1,2}\s*일)(?!\s*\d)(\s*(초|중순|말|중))?", t):
        mo = int(m[1])
        if not 1 <= mo <= 12: continue
        y = today.year if mo >= today.month else today.year + 1
        s, e = _month_range(y, mo)
        part = m[3]
        if part == "초": e = s + dt.timedelta(days=9)
        elif part == "중순": s, e = s + dt.timedelta(days=10), s + dt.timedelta(days=19)
        elif part == "말": s = e - dt.timedelta(days=9)
        add(m[0].strip(), max(s, today) if (y, mo) == (today.year, today.month) else s, e)
    pass
    if re.search(r"내년\s*초", t):
        add("내년 초", dt.date(today.year + 1, 1, 1), dt.date(today.year + 1, 1, 31))
    return out


if __name__ == "__main__":
    import sys
    today = dt.date.today()
    for q in sys.argv[1:] or ["1월 15일 어때", "다음 주 수요일 발표", "이번 주 계약", "25일에 이사", "2027-02-03", "1/5 미팅", "다음 달 중 좋은 날", "연말까지 집 계약", "내일 모레", "3일 뒤"]:
        print(q, "→", parse(q, today))
