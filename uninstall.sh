#!/bin/bash
# 사주 펫 제거: launchd 등록 해제 + 펫 종료. 폴더(원국·기록)는 지우지 않는다.
set -uo pipefail
ROOT="$(cd "$(dirname "$0")" && pwd)"
UID_="$(id -u)"; AGENTS="$HOME/Library/LaunchAgents"
for label in com.saju-pet.pet com.saju-pet.daily kr.pluglink.nova.saju-pet kr.pluglink.nova.saju-pet-daily; do
  if [ -f "$AGENTS/$label.plist" ]; then
    launchctl bootout "gui/$UID_/$label" 2>/dev/null || true
    rm -f "$AGENTS/$label.plist"; echo "해제: $label"
  fi
done
pkill -x SajuPet 2>/dev/null || true
echo "완료. 원국·기록은 그대로 둡니다: $ROOT/data (natal.json·feedback.csv·notes.json), $ROOT/out"
echo "완전히 지우려면: rm -rf \"$ROOT\""
