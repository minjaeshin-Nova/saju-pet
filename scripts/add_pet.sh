#!/bin/bash
# 두 번째(세 번째…) 펫: pets/<id>/ 폴더를 만들어 다른 원국으로 띄운다. 코드·venv·빌드는 본체를 공유하고 data/out 만 따로 둔다.
# 사용: scripts/add_pet.sh <id> [처음 x 위치 pt]   → 뜨면 설정 창(또는 pets/<id>/data/natal.json)에 그 사람 생년월일시.
# 제거: scripts/add_pet.sh --remove <id>
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"; AGENTS="$HOME/Library/LaunchAgents"; UID_="$(id -u)"
if [ "${1:-}" = "--remove" ]; then
  id="${2:?id}"; label="com.saju-pet.pet.$id"
  launchctl bootout "gui/$UID_/$label" 2>/dev/null || true; rm -f "$AGENTS/$label.plist"
  echo "해제: $label (폴더 $ROOT/pets/$id 는 남김. 지우려면 rm -rf)"; exit 0
fi
id="${1:?사용: add_pet.sh <id> [x]}"; x="${2:-}"
case "$id" in *[!a-zA-Z0-9_-]*) echo "id 는 영문·숫자·-_ 만"; exit 1;; esac
P="$ROOT/pets/$id"; mkdir -p "$P/data" "$P/out" "$P/pet"
cp -R "$ROOT/scripts" "$P/scripts"                      # ROOT 를 자기 폴더로 잡게 실제 복사
ln -sfn "$ROOT/.venv" "$P/.venv"; ln -sfn "$ROOT/pet/.build" "$P/pet/.build"
for f in "$ROOT"/data/*; do b="$(basename "$f")"
  case "$b" in natal.json|periods.json|feedback.csv|notes.json|pet-state.json) ;; *) [ -e "$P/data/$b" ] || cp -R "$f" "$P/data/$b";; esac
done
chmod 700 "$P/data"
[ -n "$x" ] && [ ! -f "$P/data/pet-state.json" ] && printf '{"x": %s, "y": 0}\n' "$x" > "$P/data/pet-state.json"
label="com.saju-pet.pet.$id"
sed -e "s|@ROOT@|$P|g" -e "s|@HOME@|$HOME|g" -e "s|@LABEL@|$label|g" "$ROOT/launchd/pet.plist.in" > "$AGENTS/$label.plist"
launchctl bootout "gui/$UID_/$label" 2>/dev/null || true
launchctl bootstrap "gui/$UID_" "$AGENTS/$label.plist"
echo "등록: $label → $P (원국은 $P/data/natal.json, 처음 뜰 때 설정 창이 열림)"
