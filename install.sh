#!/bin/bash
# 사주 펫 설치: 의존성 확인 → Python venv → Swift 빌드 → launchd 등록·시작
# 사용: ./install.sh [--no-launchd]   (--no-launchd: 빌드까지만, 상주·스케줄 등록 안 함)
set -euo pipefail
ROOT="$(cd "$(dirname "$0")" && pwd)"
NO_LAUNCHD=0
for a in "$@"; do [ "$a" = "--no-launchd" ] && NO_LAUNCHD=1; done
LABEL_PET="com.saju-pet.pet"; LABEL_DAILY="com.saju-pet.daily"
AGENTS="$HOME/Library/LaunchAgents"
say() { printf '\033[1;36m▸ %s\033[0m\n' "$*"; }
fail() { printf '\033[1;31m✗ %s\033[0m\n' "$*"; exit 1; }

say "1/5 확인"
[ "$(uname)" = "Darwin" ] || fail "macOS 전용입니다."
command -v swift >/dev/null || fail "swift 가 없습니다. Xcode Command Line Tools: xcode-select --install"
PY=""
for c in python3.13 python3.12 python3.11 python3.10 python3; do
  if command -v "$c" >/dev/null && "$c" -c 'import sys; sys.exit(0 if sys.version_info >= (3,10) else 1)'; then PY="$(command -v "$c")"; break; fi
done
[ -n "$PY" ] || fail "Python 3.10 이상이 필요합니다 (brew install python)."
CLAUDE="$HOME/.local/bin/claude"; command -v claude >/dev/null && CLAUDE="$(command -v claude)"
if [ -x "$CLAUDE" ]; then
  say "   Claude Code: $CLAUDE"
  python3 - "$ROOT/data/pet.json" "$CLAUDE" <<'PY'   # 엔진은 launchd(PATH 최소)에서 돌아 경로를 pet.json 에 적어 둔다
import json, sys
p, c = sys.argv[1], sys.argv[2]
try:
    j = json.load(open(p))
    if not j.get("claudePath"):
        j["claudePath"] = c; json.dump(j, open(p, "w"), ensure_ascii=False, indent=2); open(p, "a").write("\n")
except Exception as e:
    print("   pet.json claudePath 기록 실패:", e)
PY
else say "   Claude Code 가 없습니다. 문장은 템플릿으로만 나옵니다(설치·로그인 뒤 ./install.sh 를 다시 실행하면 Claude 문장)."; fi

say "2/5 Python venv ($PY)"
[ -x "$ROOT/.venv/bin/python" ] || "$PY" -m venv "$ROOT/.venv"
"$ROOT/.venv/bin/python" -m pip --version >/dev/null 2>&1 || "$ROOT/.venv/bin/python" -m ensurepip --upgrade >/dev/null
"$ROOT/.venv/bin/python" -m pip install -q -r "$ROOT/requirements.txt"

say "3/5 Swift 빌드"
(cd "$ROOT/pet" && swift build -c release 2>&1 | tail -1)
[ -x "$ROOT/pet/.build/release/SajuPet" ] || fail "빌드 실패"

say "4/5 동물 스프라이트·자가검증"
mkdir -p "$ROOT/out" "$ROOT/data/sprites"
"$ROOT/.venv/bin/python" "$ROOT/scripts/qc_manseryeok.py" --n 300 | tail -1
if [ -f "$ROOT/data/natal.json" ]; then
  chmod 600 "$ROOT/data/natal.json"
  "$ROOT/.venv/bin/python" "$ROOT/scripts/daily.py" --dry-run >/dev/null && say "   오늘 일진(템플릿) 생성"
else
  say "   data/natal.json 이 없습니다. 펫이 처음 뜰 때 설정 창에서 생년월일시를 넣으면 됩니다."
fi

if [ "$NO_LAUNCHD" = "1" ]; then say "5/5 launchd 등록 생략(--no-launchd). 직접 실행: $ROOT/pet/.build/release/SajuPet"; exit 0; fi

say "5/5 launchd 등록 (로그인 시 자동 실행 · 매일 06:00 일진 계산)"
mkdir -p "$AGENTS"
UID_="$(id -u)"
for pair in "pet:$LABEL_PET" "daily:$LABEL_DAILY"; do
  name="${pair%%:*}"; label="${pair##*:}"
  sed -e "s|@ROOT@|$ROOT|g" -e "s|@HOME@|$HOME|g" -e "s|@LABEL@|$label|g" "$ROOT/launchd/$name.plist.in" > "$AGENTS/$label.plist"
  launchctl bootout "gui/$UID_/$label" 2>/dev/null || true
  launchctl bootstrap "gui/$UID_" "$AGENTS/$label.plist"
done
launchctl kickstart -k "gui/$UID_/$LABEL_PET" 2>/dev/null || true
sleep 1
if launchctl print "gui/$UID_/$LABEL_PET" 2>/dev/null | grep -q "state = running"; then
  say "완료. 화면 바닥에 펫이 떠 있습니다. 메뉴바에 일진 표시, 펫 우클릭으로 메뉴."
  say "「로그인 항목 추가됨」 알림이 뜨면 이 등록 때문이며 정상입니다."
else
  say "등록은 됐지만 실행 상태를 확인하지 못했습니다. 로그: $ROOT/out/pet.launchd.log"
fi
