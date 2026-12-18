"""만세력 래퍼. lunar_python(6tail)을 쓰되 절기 시각은 UTC+8이므로 KST=+1h 보정한다.
외부로 나가는 값은 간지 문자열과 파생값뿐이다. 생년월일은 natal.json 안에서만 읽는다.

시간 보정(원국):
- 년·월주는 출생 「순간」(UTC)으로 절기와 비교한다.
- 일·시주는 진태양시(출생지 경도 기준, 기본 127.5°E)로 계산한다. 보정량은 그 시점의 한국 표준시 오프셋에서
  자동 계산한다(zoneinfo Asia/Seoul: 1954~61 UTC+8:30, 1948~60·1987~88 서머타임 포함).
  natal.json 에 time_correction_minutes 가 숫자로 있으면 그 값을 그대로 쓴다(null이면 자동)."""
from __future__ import annotations
import datetime as dt
from zoneinfo import ZoneInfo
from lunar_python import Solar

CST_TO_KST = dt.timedelta(hours=1)
CST = dt.timezone(dt.timedelta(hours=8))
SEOUL = ZoneInfo("Asia/Seoul")
DEFAULT_LONGITUDE = 127.5

STEMS = "甲乙丙丁戊己庚辛壬癸"
BRANCHES = "子丑寅卯辰巳午未申酉戌亥"
STEM_KO = dict(zip(STEMS, "갑을병정무기경신임계"))
BRANCH_KO = dict(zip(BRANCHES, "자축인묘진사오미신유술해"))
STEM_ELEM = dict(zip(STEMS, "木木火火土土金金水水"))
BRANCH_ELEM = dict(zip(BRANCHES, "水土木木土火火土金金土水"))
STEM_YANG = {s: i % 2 == 0 for i, s in enumerate(STEMS)}
BRANCH_YANG = {b: i % 2 == 0 for i, b in enumerate(BRANCHES)}
# 지장간 [여기, 중기, 정기]. 마지막이 본기.
HIDDEN = {"子": "壬癸", "丑": "癸辛己", "寅": "戊丙甲", "卯": "甲乙", "辰": "乙癸戊", "巳": "戊庚丙",
          "午": "丙己丁", "未": "丁乙己", "申": "戊壬庚", "酉": "庚辛", "戌": "辛丁戊", "亥": "戊甲壬"}
ELEM_KO = {"木": "목", "火": "화", "土": "토", "金": "금", "水": "수"}
ELEM_EN = {"木": "wood", "火": "fire", "土": "earth", "金": "metal", "水": "water"}
ELEM_COLOR_KO = {"木": "푸른", "火": "붉은", "土": "노란", "金": "흰", "水": "검은"}
GEN = {"木": "火", "火": "土", "土": "金", "金": "水", "水": "木"}      # 생
CTRL = {"木": "土", "土": "水", "水": "火", "火": "金", "金": "木"}     # 극
BRANCH_ANIMAL_KO = dict(zip(BRANCHES, ["쥐", "소", "호랑이", "토끼", "용", "뱀", "말", "양", "원숭이", "닭", "개", "돼지"]))
BRANCH_ANIMAL_EN = dict(zip(BRANCHES, ["rat", "ox", "tiger", "rabbit", "dragon", "snake", "horse", "goat", "monkey", "rooster", "dog", "pig"]))

# 12운성: 양간은 장생지에서 순행, 음간은 역행
STAGES = ["장생", "목욕", "관대", "건록", "제왕", "쇠", "병", "사", "묘", "절", "태", "양"]
JANGSAENG = {"甲": "亥", "乙": "午", "丙": "寅", "丁": "酉", "戊": "寅", "己": "酉", "庚": "巳", "辛": "子", "壬": "申", "癸": "卯"}


def ganji_ko(gj: str) -> str:
    return STEM_KO[gj[0]] + BRANCH_KO[gj[1]]


def kst_to_lib(d: dt.datetime) -> Solar:
    """KST 벽시계 → lunar_python 입력(UTC+8). 절기 비교가 맞으려면 1시간 빼서 넣는다."""
    c = d - CST_TO_KST
    return Solar.fromYmdHms(c.year, c.month, c.day, c.hour, c.minute, c.second)


def sect_of(late_zi_next_day: bool) -> int:
    """lunar_python sect: 1 = 23시 이후 출생은 다음 날 일주(子時에 날이 바뀜), 2 = 야자시(일주는 당일, 시주 천간만 다음 날 기준)."""
    return 1 if late_zi_next_day else 2


def pillars_at(d_kst: dt.datetime, late_zi_next_day: bool = True) -> dict:
    """어느 순간(KST)의 년·월·일·시주. 23시 이후 처리는 sect_of 참고."""
    ec = kst_to_lib(d_kst).getLunar().getEightChar()
    ec.setSect(sect_of(late_zi_next_day))
    return {"year": ec.getYear(), "month": ec.getMonth(), "day": ec.getDay(), "hour": ec.getTime()}


def day_pillar(date: dt.date) -> str:
    """날짜의 일진. 자정 경계는 KST 00시 기준(정오로 조회)."""
    return pillars_at(dt.datetime(date.year, date.month, date.day, 12, 0))["day"]


def month_pillar(date: dt.date, at_hour: int = 12) -> str:
    return pillars_at(dt.datetime(date.year, date.month, date.day, at_hour, 0))["month"]


def year_pillar(date: dt.date) -> str:
    return pillars_at(dt.datetime(date.year, date.month, date.day, 12, 0))["year"]


def hour_pillar(day_stem: str, branch: str) -> str:
    """일간과 시지로 시주. 甲己일 子時=甲子, 乙庚일 丙子, 丙辛일 戊子, 丁壬일 庚子, 戊癸일 壬子."""
    s = ((STEMS.index(day_stem) % 5) * 2 + BRANCHES.index(branch)) % 10
    return STEMS[s] + branch


def twelve_stage(stem: str, branch: str) -> str:
    """12운성(일간 기준 어느 지지의 단계)."""
    start = BRANCHES.index(JANGSAENG[stem]); b = BRANCHES.index(branch)
    i = (b - start) % 12 if STEM_YANG[stem] else (start - b) % 12
    return STAGES[i]


def solar_terms_kst(year: int) -> dict[str, dt.datetime]:
    """그 해(양력) 절기 24개 KST 시각. 키는 한자 절기명(大雪·小寒·立春…)."""
    jq = Solar.fromYmd(year, 6, 1).getLunar().getJieQiTable()
    out = {}
    for name, s in jq.items():
        t = dt.datetime(s.getYear(), s.getMonth(), s.getDay(), s.getHour(), s.getMinute(), s.getSecond()) + CST_TO_KST
        if t.year == year:
            out[name.replace("DONG_ZHI", "冬至")] = t
    return out


JIE = ["立春", "惊蛰", "清明", "立夏", "芒种", "小暑", "立秋", "白露", "寒露", "立冬", "大雪", "小寒"]
JIE_KO = dict(zip(JIE, ["입춘", "경칩", "청명", "입하", "망종", "소서", "입추", "백로", "한로", "입동", "대설", "소한"]))


def next_jie(after: dt.datetime) -> tuple[str, dt.datetime]:
    """after(KST) 이후 가장 가까운 절입(12절)."""
    cands = []
    for y in (after.year, after.year + 1):
        for n, t in solar_terms_kst(y).items():
            if n in JIE and t > after:
                cands.append((t, n))
    t, n = min(cands)
    return n, t


def prev_jie(before: dt.datetime) -> tuple[str, dt.datetime]:
    cands = []
    for y in (before.year - 1, before.year):
        for n, t in solar_terms_kst(y).items():
            if n in JIE and t <= before:
                cands.append((t, n))
    t, n = max(cands)
    return n, t


# ── 출생 시각 보정 ───────────────────────────────────────
def auto_time_correction(birth_local: dt.datetime, longitude: float = DEFAULT_LONGITUDE, tz: str = "Asia/Seoul") -> int:
    """벽시계 → 진태양시 보정(분). 경도 127.5°E·표준시 UTC+9면 −30, UTC+8:30 시절이면 0, 서머타임이면 −90."""
    off = birth_local.replace(tzinfo=ZoneInfo(tz)).utcoffset() or dt.timedelta(0)
    return round(longitude * 4 - off.total_seconds() / 60)


def birth_frames(natal: dict) -> tuple[dt.datetime, dt.datetime, int]:
    """(출생 순간을 UTC+8 벽시계로, 진태양시 벽시계, 보정 분)."""
    tz = natal.get("timezone") or "Asia/Seoul"
    local = dt.datetime.fromisoformat(natal["birth_local"])
    corr = natal.get("time_correction_minutes")
    if corr is None:
        corr = auto_time_correction(local, float(natal.get("longitude") or DEFAULT_LONGITUDE), tz)
    aware = local.replace(tzinfo=ZoneInfo(tz))
    instant_cst = aware.astimezone(CST).replace(tzinfo=None)
    solar = local + dt.timedelta(minutes=int(corr))
    return instant_cst, solar, int(corr)


def natal_chart(natal: dict) -> dict:
    """natal.json → 원국. 생년월일은 반환값에 넣지 않는다."""
    instant_cst, solar, corr = birth_frames(natal)
    sect = sect_of(natal.get("late_zi_next_day", True))
    # 년·월: 절기 비교는 출생 순간(UTC+8 프레임)으로
    ec_i = Solar.fromYmdHms(instant_cst.year, instant_cst.month, instant_cst.day, instant_cst.hour, instant_cst.minute, instant_cst.second).getLunar().getEightChar()
    ec_i.setSect(sect)
    # 일·시: 진태양시 벽시계로(시간대 프레임과 무관한 날짜·시진)
    ec_s = Solar.fromYmdHms(solar.year, solar.month, solar.day, solar.hour, solar.minute, solar.second).getLunar().getEightChar()
    ec_s.setSect(sect)
    p = {"year": ec_i.getYear(), "month": ec_i.getMonth(), "day": ec_s.getDay(), "hour": None if natal.get("hour_unknown") else ec_s.getTime()}
    gender = 1 if natal.get("gender", "M") == "M" else 0
    yun = ec_s.getYun(gender)   # 대운 기점은 절기 거리(일 단위)라 프레임 차이가 실질적으로 없다
    dayun = [{"start_year": d.getStartYear(), "end_year": d.getEndYear(), "ganji": d.getGanZhi()}
             for d in yun.getDaYun() if d.getGanZhi()]
    day_stem = p["day"][0]
    chart = {
        "pillars": p,
        "day_stem": day_stem,
        "day_element": STEM_ELEM[day_stem],
        "day_yang": STEM_YANG[day_stem],
        "dayun": dayun,
        "dayun_forward": yun.isForward(),
        "dayun_start_age": [yun.getStartYear(), yun.getStartMonth(), yun.getStartDay()],
        "gongmang_day": gongmang(p["day"]),
        "gongmang_year": gongmang(p["year"]),
        "time_correction_minutes": corr,
        "hour_unknown": bool(natal.get("hour_unknown")),
    }
    from yongshin import analyze  # 순환 import 회피
    chart["yongshin"] = analyze(chart)
    fav = natal.get("favorable_elements"); unfav = natal.get("unfavorable_elements")
    chart["favorable"] = list(fav) if fav else chart["yongshin"]["favorable_elements"]
    chart["unfavorable"] = list(unfav) if unfav else chart["yongshin"]["unfavorable_elements"]
    chart["favorable_source"] = "natal.json" if fav else "추정(억부+조후)"
    return chart


def profile(chart: dict, natal: dict) -> dict:
    """펫·프롬프트가 쓰는 공개 가능한 요약(생년월일 없음)."""
    d = chart["pillars"]["day"]; s, b = d[0], d[1]
    return {
        "name": natal.get("name") or "노바", "day_pillar": d, "day_pillar_ko": ganji_ko(d),
        "day_stem": s, "element": ELEM_EN[STEM_ELEM[s]], "element_ko": ELEM_KO[STEM_ELEM[s]], "color_ko": ELEM_COLOR_KO[STEM_ELEM[s]],
        "animal": BRANCH_ANIMAL_EN[b], "animal_ko": BRANCH_ANIMAL_KO[b],
        "title": f"{ELEM_COLOR_KO[STEM_ELEM[s]]} {BRANCH_ANIMAL_KO[b]}",
        "favorable": chart["favorable"], "unfavorable": chart["unfavorable"], "favorable_source": chart["favorable_source"],
        "strength": chart["yongshin"]["strength"]["level"],
    }


def gongmang(gj: str) -> str:
    """순공(旬空): 60갑자에서 그 순의 빈 지지 둘."""
    si, bi = STEMS.index(gj[0]), BRANCHES.index(gj[1])
    start = (bi - si) % 12  # 순의 첫 지지(甲X)의 index
    return BRANCHES[(start + 10) % 12] + BRANCHES[(start + 11) % 12]


def sipsin(day_stem: str, other: str) -> str:
    """일간 기준 십신. other는 천간."""
    de, oe = STEM_ELEM[day_stem], STEM_ELEM[other]
    same_pol = STEM_YANG[day_stem] == STEM_YANG[other]
    if oe == de:
        return "비견" if same_pol else "겁재"
    if GEN[de] == oe:
        return "식신" if same_pol else "상관"
    if CTRL[de] == oe:
        return "편재" if same_pol else "정재"
    if CTRL[oe] == de:
        return "편관" if same_pol else "정관"
    if GEN[oe] == de:
        return "편인" if same_pol else "정인"
    raise ValueError(day_stem + other)


def sipsin_group(day_stem: str, elem: str) -> str:
    """일간 기준 오행의 십신 묶음: 비겁·식상·재성·관성·인성."""
    de = STEM_ELEM[day_stem]
    if elem == de: return "비겁"
    if GEN[de] == elem: return "식상"
    if CTRL[de] == elem: return "재성"
    if CTRL[elem] == de: return "관성"
    return "인성"


def current_dayun(chart: dict, year: int) -> dict | None:
    for d in chart["dayun"]:
        if d["start_year"] <= year <= d["end_year"]:
            return d
    return None


if __name__ == "__main__":
    import json, sys
    natal = json.load(open(sys.argv[1] if len(sys.argv) > 1 else "data/natal.json"))
    c = natal_chart(natal)
    exp = natal.get("expected_pillars")
    print("pillars", c["pillars"], "expected", exp, "MATCH" if exp == c["pillars"] else "MISMATCH", "corr", c["time_correction_minutes"])
    print("day_stem", c["day_stem"], "gongmang day/year", c["gongmang_day"], c["gongmang_year"])
    print("dayun", c["dayun_forward"], c["dayun_start_age"], c["dayun"][:5])
    print("yongshin", json.dumps(c["yongshin"], ensure_ascii=False))
    print("profile", profile(c, natal))
    t = dt.date.today()
    print("today", t, day_pillar(t), month_pillar(t), year_pillar(t), "12운성", twelve_stage(c["day_stem"], day_pillar(t)[1]))
