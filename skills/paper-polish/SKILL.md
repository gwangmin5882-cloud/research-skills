---
name: paper-polish
description: 논문을 번역하거나 논문 영어를 다듬을 때 반드시 이 스킬을 쓴다. "논문 번역", "영어 논문 한국어로", "한국어 초안 영어로", "영어 다듬어줘", "교정", "abstract 고쳐줘", "원문과 나란히", "translate this paper", "polish my English"에 해당한다. Translates a paper passage (English to Korean for reading, or a Korean draft to English) or polishes academic English without changing any number, unit, citation or claim, shows original and translation side by side on request, then proves nothing changed with a script that compares the numbers, units, citations and figure/table references of both texts (it works across Korean and English), lints unit formatting and checks the lab glossary. Lab conventions come from a one-time lab profile.
license: MIT
compatibility: Python 3.8+ for the check scripts (standard library only). Works in Claude Code, Codex, Gemini CLI, Cursor, and chat apps (without scripts, use the manual checklist in step 4).
---

# 논문 번역·다듬기 (paper-polish)

논문 문단을 **번역**하거나(영어 논문을 한국어로 읽기, 한국어 초안을 영어로) 영어 초안을 **다듬는다**. 문장은 매끄럽게 바꾸되, **숫자, 단위, 인용, 그림·표 번호, 주장의 세기는 한 글자도 바꾸지 않는다**. AI가 번역하거나 다듬다가 5 mm를 5 cm로, 91.3%를 93.1%로 바꾸는 일이 실제로 생기기 때문에, 마지막에 스크립트로 원문과 결과를 대조한다. 대조는 영어와 한국어 사이에서도 된다.

스크립트는 이 SKILL.md가 있는 폴더의 `scripts/`에 있다. 아래 명령의 `${CLAUDE_SKILL_DIR}`는 이 스킬의 폴더다(Claude Code가 채운다). 다른 도구에서는 이 폴더의 실제 경로로 바꿔 쓴다. Python 3.8 이상(`python3`, `python`, `py -3` 중 되는 것)만 있으면 된다. 모두 내 컴퓨터에서만 돌고 글이 밖으로 나가지 않는다.

## 1. 연구실 설정을 읽는다

먼저 `lab-profile.md`를 찾는다: 작업 폴더, 그다음 `~/.paper-lab/lab-profile.md`. 있으면 읽고 따른다(철자 US/UK, 허용 단위, 용어집, 투고처).

없으면 **한 번만** 짧게 묻는다: 분야(AI·데이터 / 공학·제조 / 둘 다), 투고처, 철자(US/UK), 꼭 쓰는 용어 몇 개. 답을 받으면 `${CLAUDE_SKILL_DIR}/references/lab-profile.template.md`를 바탕으로 `lab-profile.md`를 만들어 저장할지 묻고, 허락하면 저장한다. 묻기 싫어하는 사용자에게는 기본값(US 철자, SI 단위, 일반 용어)으로 진행하고 그렇게 했다고 말한다.

## 2. 무엇을 하는 일인지 구분한다

- **영어 논문 → 한국어 (읽기용 번역)**: 가져온 논문 문단을 한국어로 옮긴다. 용어는 용어집(한국어 열)을 따르고, 처음 나오는 약어는 "한국어(English, 약어)"로 적는다. 원문이 말하지 않은 해석을 덧붙이지 않는다.
- **한국어 초안 → 영어 (번역 + 논문화)**: 문장 단위로 의미를 옮긴다. 생략된 주어를 살리고, 긴 문장은 나눈다.
- **영어 → 영어 (교정)**: 문법, 어순, 명료성, 논문 투. 의미는 그대로.
- **나란히 보기**: 사용자가 "원문과 나란히", "비교해서 보여줘"라고 하거나 읽기용 번역일 때는 문장마다 `원문 | 번역(수정문) | 바꾼 이유(짧게)` 표로 준다. 번역을 읽으면서 원문과 맞춰 볼 수 있게 하는 것이 목적이다.
- **초록**: 배경, 공백, 한 일, 핵심 수치 결과, 의미 순으로 정리한다.

작성 규칙은 `${CLAUDE_SKILL_DIR}/references/style-guide.md`에 있다. 문장을 고치기 전에 한 번 읽는다. 핵심은 다음과 같다.

- 한 문장에 한 생각, 보통 15~25단어.
- 연구에서 한 일과 결과는 과거형, 그림이 보여 주는 것과 확립된 사실은 현재형.
- "significantly", "clearly", "proves"는 근거(보정된 p, 효과크기)가 있을 때만. 한 데이터셋에서만 맞는 결과를 "모든 데이터셋에서"로 쓰지 않는다.
- 숫자와 단위 사이에는 공백(5 mm), %와 ° 앞에는 공백 없음(95%), 범위는 en dash(25–30 °C).
- 퍼센트의 차이는 "percentage points"인지 상대 변화인지 밝힌다.

## 3. 고쳐 쓴다

원문을 `original.txt`, 번역문 또는 수정문을 `revised.txt`로 저장한다(작업 폴더, 예: `polish/`). 문단이 길면 문단별로 한다. 다음은 **바꾸지 않는다**.

- 숫자, 단위, 기호, 수식과 번호
- 인용 번호와 저자-연도 인용
- Figure/Table/Eq. 번호
- 데이터셋·제품·방법의 이름
- 원문이 말하는 주장의 세기

뜻이 불분명한 문장은 추측해서 고치지 말고 `[check]`를 붙여 사용자에게 묻는다.

## 4. 반드시 대조한다 (생략하지 않는다)

```bash
python "${CLAUDE_SKILL_DIR}/scripts/check_numbers.py" polish/original.txt polish/revised.txt            # 같은 언어 교정
python "${CLAUDE_SKILL_DIR}/scripts/check_numbers.py" polish/original.txt polish/revised.txt --lenient  # 번역(영어와 한국어 사이)
python "${CLAUDE_SKILL_DIR}/scripts/check_terms.py" polish/revised.txt --glossary lab-profile.md   # 용어집이 있을 때
```

- `check_numbers.py`는 숫자(단위 포함), 인용 번호, 그림·표·식 번호(Fig. 4 = 그림 4, ℃ = °C, ㎛ = μm, %p = percentage points까지 같게 봄)가 원문과 번역·수정문에서 같은지 비교하고, 단위·숫자 표기(공백, μ, °, n = 5, 범위 하이픈 등)를 점검한다. **`DIFF` 줄은 하나도 남기지 않는다**: 원문 값으로 되돌리거나, 의도한 변경이면(예: "2.4%"를 "2.4 percentage points"로) 사용자에게 이유를 말한다. `LINT` 줄은 고친다.
- `check_terms.py`는 용어집에서 피하라고 한 표현이 남았는지 본다.
- `--lenient`는 "one GPU"와 "GPU 1대"처럼 10 이하의 단위 없는 정수 차이를 무시한다(번역에서만 쓴다). 두 스크립트를 돌릴 수 없는 곳(채팅 앱 등)에서는 같은 일을 눈으로 한다: 원문의 숫자·단위를 하나씩 목록으로 뽑아 수정문과 짝을 맞추고, 못 찾은 것을 사용자에게 보고한다. 그렇게 했다고 분명히 말한다.

고친 뒤 스크립트를 다시 돌려 `OK`가 나올 때까지 반복한다.

## 5. 사용자에게 주는 것

1. 수정문 (필요하면 나란히 표).
2. **바꾼 것 요약** 3~5줄: 무엇을 왜 바꿨는지(예: 수동태를 능동태로, "very small than"을 "much smaller than"으로).
3. **확인 필요**: `[check]`로 남긴 문장, 원문이 모호해서 가정한 것, 의도적으로 바뀐 수치 표기.
4. 대조 결과 한 줄: "숫자·단위·인용·그림 번호 N개 모두 같음" 또는 남은 차이.

## 지키는 것

- 숫자를 계산하거나 반올림하지 않는다. 필요하면 사용자에게 묻는다.
- 없는 문헌, 없는 수치를 지어서 문장을 보강하지 않는다. 근거가 부족한 문장은 "근거 필요"로 표시만 한다.
- 사용자가 "그냥 문법만"이라고 하면 문장 구조를 바꾸지 않고 문법과 표기만 고친다.
- 대조 스크립트의 `OK`는 숫자와 번호가 같다는 뜻이지 문장이 정확하다는 뜻이 아니다. 의미가 맞는지는 사용자가 읽고 확인해야 한다고 알린다.
