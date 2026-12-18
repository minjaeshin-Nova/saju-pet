# saju-pet — 내 사주 동물이 맥 화면을 걸어 다니며 오늘 일진을 말해 주는 펫

내 사주(생년월일시)로 오늘 일진을 계산하고, 일주(日柱)의 동물이 화면 바닥을 걸어 다니며 좋은 점·주의점·좋은 시간대를 말풍선으로 짚어 준다. 말을 걸면 사주 관점으로 답한다.

![동물 12종 × 오행 색 5가지](docs/sprite-zoo.png)

![서 있을 때 정면](docs/front-strip.png)

- 일주 지지 → 동물 12종(子쥐 丑소 寅호랑이 卯토끼 辰용 巳뱀 午말 未양 申원숭이 酉닭 戌개 亥돼지), 일간 오행 → 색 5가지(甲乙 청·丙丁 적·戊己 황·庚辛 백·壬癸 흑). 甲子면 푸른 쥐, 丙辰이면 붉은 용. 그림은 이미지 생성 모델로 동물마다 여섯 자세(정면 눈뜸·눈감음·웃음, 측면 서기·왼발·오른발)를 한 장에 그린 자체 자산에 오행 색을 입힌 것.
- 계산은 전부 내 맥에서. 생년월일시는 `data/natal.json` 한 파일에만 있고 밖으로 나가지 않는다.
- 문장은 Claude Code(`claude -p`)가 하루 한 번 쓴다. 없으면 템플릿 문장으로 돈다.

| 오늘 카드 (펫 클릭) | 말 걸기 (⌥클릭·더블클릭) |
|---|---|
| ![card](docs/card.png) | ![ask](docs/ask.png) |

## 요구 사항

- macOS 13 이상, Apple Silicon·Intel 모두.
- Xcode Command Line Tools (`xcode-select --install`). Xcode 본체는 필요 없다.
- Python 3.10 이상 (`brew install python`).
- 선택: [Claude Code](https://claude.com/claude-code) 설치·로그인. 없으면 문장이 템플릿으로만 나온다. 비용은 내 계정으로 하루 1~2센트, 질문 한 번에 1.5~4센트(sonnet 기준).

## 설치

```bash
git clone https://github.com/minjaeshin-Nova/saju-pet.git ~/saju-pet && cd ~/saju-pet
./install.sh
```

의존성 확인 → Python venv → Swift 빌드 → 만세력 자가검증 → launchd 등록(로그인 시 자동 실행, 매일 06:00 일진 계산)까지 한다. 끝나면 화면 바닥에 펫이 뜨고, 처음이면 「원국 설정」 창이 열린다. 생년월일(양력)·시각·성별·출생지를 넣고 저장하면 일진을 계산하고 동물이 정해진다.

`./install.sh --no-launchd` 는 빌드까지만 하고 `pet/.build/release/SajuPet` 을 직접 실행한다. 제거는 `./uninstall.sh`(원국·기록은 남김).

펫을 하나 더 띄우려면(가족·동료 원국) `scripts/add_pet.sh <id> [처음 x위치]`. `pets/<id>/`에 데이터만 따로 두고 코드·빌드는 공유하며, 처음 뜰 때 설정 창에 그 사람 생년월일시를 넣는다. 해제는 `scripts/add_pet.sh --remove <id>`. `pets/`는 git에 올라가지 않는다.

펫이 여럿이면 서로 알아본다. 각 펫이 `~/Library/Application Support/saju-pet/presence/`에 위치와 일주를 적고, 걷다 마주치거나 가끔 찾아가서 마주 보고 두 일주의 관계(육합·삼합·충·형·해·파·천간합)에 맞는 한마디를 한다(같은 펫과는 3분에 한 번). 말을 걸 때 다른 펫 이름을 쓰면(「재호랑 오늘 같이 일해도 돼?」) 그 펫의 일주로 궁합 맥락을 넣는다. 바로 시키려면 우클릭 → 「다른 펫에게 가기」, 또는 한 마리를 다른 마리 옆에 끌어다 놓는다.
인사할 때 두 펫 사이에 관계별 효과가 뜬다. 합(천간합·육합·삼합·같은 일주)은 하트·반짝이, 충은 번개, 형은 💢, 해·파는 물방울.

## 쓰는 법

| 동작 | 결과 |
|---|---|
| 펫 클릭 | 오늘 카드(일진·좋은 점·주의점·시간대·월운/세운/대운) |
| 펫 ⌥클릭 · 더블클릭 · 메뉴 「말 걸기」 | 입력창. 「1월 중 이사 날짜 골라줘」「동료가 1990년 3월 5일생인데 오늘 같이 협상해도 돼?」「을축일주 팀장이랑 다음 주 월요일 면담 어때」「내년 신년운세 어때?」(입춘 기준 세운·12개 월운) |
| 「기억해: 수요일 임원 보고」 | 메모(45일 보관). 답할 때 참고한다. 「메모 보여줘」「메모 지워」 |
| 우클릭 메뉴 | 내일 미리보기 · 오늘 시간대 · 내 원국 요약 · 체감 기록(−5~+5) · 한마디 해줘 · 소리로 말하기 · 1시간 조용히 · 펫 숨기기(메뉴바에서 다시 보이기) · 엔진 지금 실행 · 원국 설정 |
| 자동 | 90분마다 좋은 점·주의점 한 줄, 시진(2시간)이 바뀔 때 좋음·주의 시간대 한 줄. 22~08시는 조용 |
| 메뉴바 | `🟢 癸酉` 처럼 오늘 등급·일진 |

## 어떻게 계산하나

1. 만세력(`lunar_python`)으로 원국 네 기둥·대운·공망. 년·월주는 출생 순간(UTC)으로 절기와 비교하고, 일·시주는 출생지 경도 기준 진태양시로 계산한다. 표준시 변천(1954~61 UTC+8:30)·서머타임(1948~60, 1987~88)은 `zoneinfo`로 자동 보정.
2. 신강약(천간·지장간 세력 비율)과 조후(여름 생은 水, 겨울 생은 火)로 용신·희신·기신을 「추정」한다. 전문가 감정과 다를 수 있으니 `data/natal.json`의 `favorable_elements`·`unfavorable_elements`에 직접 적으면 그것을 쓴다.
3. 일진 간지를 원국에 대고 채점: 십신, 희신·기신 오행, 지지 육합·삼합·반합·방합·충·형·파·해·원진(합화 오행의 희기 포함), 천간합·충, 신살(천을귀인·역마·도화·화개·양인·괴강·공망), 12운성. 가중치는 `data/rules.json`.
4. 같은 규칙으로 월운·세운·대운을 따로 채점해 맥락으로 보여 주고 일진엔 작게만 더한다. 12시진도 같은 규칙으로 채점해 좋은·피할 시간대를 뽑는다.
5. Claude에는 위 사실(간지·십신·관계·등급·시간대)만 보내고, 문장만 받는다. 답에 입력에 없는 날짜가 나오면 버리고 한 번 다시 묻는다.

한계: 명리 해석은 유파마다 다르고, 이 엔진은 통용 규칙을 단순 가중으로 합산한 것이다. 점괘가 아니라 「오늘 조심할 것·활용할 것」의 힌트로 쓰자. 체감을 기록해 두면(`scripts/review.py`) 가중치를 자기한테 맞게 고칠 수 있다.

## 개인정보

- 생년월일시·성별·출생지는 `data/natal.json`(권한 600)에만 있다. 로그·`out/*.json`·Claude 프롬프트·화면에 생년월일은 나가지 않고, 엔진이 이를 검사한다(`assert_no_leak`).
- Claude 프롬프트에는 원국 네 기둥 간지·대운·희기·일진 평가·질문이 들어간다. 질문에 남의 생년월일을 적으면 그 사람의 일주를 계산해 궁합 맥락으로 쓰고, 기록(`out/ask.log`)에는 가려서 남긴다.
- `.gitignore`가 natal.json·메모·체감 기록·out/ 을 막는다. 포크해서 올려도 원국은 안 올라간다.

## 설정 (`data/pet.json`)

| 키 | 뜻 |
|---|---|
| `character` | `auto`(일주 동물+일간 색) · `dragon` 등 동물 이름 · `pixel-agent`(VS Code Pixel Agents 확장이 있으면 그 옷 합성) |
| `size`, `walkSpeed`, `anchor` | 펫 높이(pt, 기본 150), 걷는 속도, `bottom`/`top`/`free` |
| `bubbleIntervalMin`, `quietHours`, `hourNotes` | 한 줄 주기(분), 조용한 시간, 시진 알림 켜기 |
| `askAnswerSec`, `askMaxWidth` | 답 말풍선 유지 시간·폭 |
| `speakVoice`, `speakRate` | 읽어 주기 목소리(`say -v '?'`로 목록)·속도. 켜고 끄기는 메뉴 |
| `engineCommand`, `askCommand` | 엔진·질문 스크립트. 다른 모델은 `SAJU_MODEL` 환경변수 |
| `claudePath` | Claude Code 실행 파일 경로. 비우면 PATH·`~/.local/bin`·홈브루 등에서 찾고, install.sh가 찾은 경로를 적어 둔다 |

문체는 `data/system_prompt.txt`(일진 카드)·`data/ask_system_prompt.txt`(대화, 기본 반말)에서 바꾼다. 동물 그림은 `data/sprites/<동물>.png` 자세 시트(3열×2행, 칸 320px, 투명 배경)다. 윗줄은 정면 눈뜸·눈감음·웃음, 아랫줄은 왼쪽을 보는 측면 서기·왼발 앞·오른발 앞. 걸을 땐 측면 세 칸을 교차해 다리를 움직이고(살짝 들썩·기울임), 서 있을 땐 정면으로 숨쉬기·갸웃·눈 깜빡임(2.5~6초마다), 말할 땐 웃는 입과 뜬 눈을 교차하며 들썩인다(`Motion.swift`, 30fps). 방향이 바뀌면 0.2초 돌아선다. 오행 색은 `data/sprites/tints.json`(색상·채도·밝기)로 시트 전체에 입힌다. 생성 모델이 그린 흰 배경 시트는 `scripts/make_pose_sheet.py <폴더>`가 배경을 지우고 여섯 칸으로 나눈다. 정사각형 PNG 한 장을 같은 이름으로 두면 그 그림으로만(동작은 기울임·들썩임) 돈다. README 그림은 `scripts/make_docs_images.py`로 다시 만든다.

## 검증

```bash
.venv/bin/python scripts/selftest.py          # 원국 재현·절기·시진·용신·유출 검사
.venv/bin/python scripts/qc_manseryeok.py --n 2000   # sxtwl 만세력과 교차검증(일진·절기·시주·표준시 보정)
.venv/bin/python scripts/daily.py --force --print    # 오늘 일진 다시 생성(Claude)
.venv/bin/python scripts/ask.py --question "내일 어때" --dry-run   # 프롬프트만 보기
```

## 구조

```
scripts/   manseryeok.py(만세력·보정) yongshin.py(용신 추정) relations.py(합충형파해·신살) daily_rules.py(채점·층위·시진)
           daily.py(오늘·내일 → out/today.json) writer.py(claude -p) ask.py(대화) dates_ko.py(한국어 날짜) make_pose_sheet.py(생성 시트 → 자세 시트) make_docs_images.py(README 그림)
pet/       Swift 앱(SwiftPM). 투명 창·걷기·말풍선·입력창·설정 창·메뉴바
data/      rules.json(가중치) 프롬프트 sprites/(동물 자세 시트 12장 + tints.json) natal.json(내 원국, git 제외)
launchd/   plist 템플릿   docs/ 그림
```

## 라이선스

MIT. 동물 그림은 이미지 생성 모델(Figma AI, gpt-image)로 이 프로젝트가 만든 자체 자산이며 같은 MIT로 배포한다. `pixel-agent` 모드는 VS Code Pixel Agents 확장이 설치돼 있을 때 그 파일을 읽기만 하며 복사하지 않는다.
