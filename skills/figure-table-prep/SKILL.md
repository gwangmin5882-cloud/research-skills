---
name: figure-table-prep
description: 논문이나 보고서에 넣을 그림과 표 자료를 만들고 검사할 때 반드시 이 스킬을 쓴다. "논문 그림", "그림 만들어줘", "개념도", "표 만들어줘", "Table 1", "그림 글자 겹쳤어", "PDF에서 겹친 곳", "그림 크기 맞춰줘", "그림 검수", "표 검수", "make a paper figure", "check my figure layout"에 해당한다. Builds journal-ready figures (data plots with error bars, concept and pipeline diagrams) in lab fonts, colours and column widths, builds paper-style tables straight from the computed summary (best value bold, consistent decimals, Markdown / LaTeX / CSV), and checks both by calculation: figure PDFs for overlapping or clipped text, text too small at the column width, fonts and image resolution (with an annotated preview), tables for every value being traceable to the summary files.
license: MIT
compatibility: Python 3.8+, matplotlib for drawing, PyMuPDF (pip install pymupdf) for the PDF check, standard library for the table scripts. Works in Claude Code, Codex, Gemini CLI, Cursor. Without code execution, use the manual checklist in references/figure-rules.md.
---

# 그림·표 자료 정리 (figure-table-prep)

논문 그림은 숫자보다 배치에서 자주 문제가 생긴다: 라벨이 서로 겹치고, 글자가 가장자리에서 잘리고, 한 단 폭으로 줄이면 글자가 너무 작아진다. 표에서는 계산 결과에 없는 숫자가 끼어든다. 눈으로 보면 놓치는 일이 많아서, 이 스킬은 **PDF를 열어 글자 상자의 위치를 계산**하고 **표의 숫자를 계산 결과와 대조**한다. 그림을 볼 수 없는 모델도 같은 결과를 얻는다.

숫자와 통계는 `auto-result-report` 스킬이 계산한다. 이 스킬은 그 결과(`summary.json`)를 그림과 표로 옮기고 검사한다. `summary.json`이 없으면 먼저 그 스킬의 `summarize.py`를 돌리자고 사용자에게 알린다(없는 숫자를 지어서 표를 만들지 않는다).

스크립트는 이 SKILL.md가 있는 폴더의 `scripts/`에 있다. 아래 명령의 `${CLAUDE_SKILL_DIR}`는 이 스킬의 폴더다(Claude Code가 채운다). 다른 도구에서는 이 폴더의 실제 경로로 바꿔 쓴다. Python은 `python3`, `python`, `py -3` 중 되는 것을 쓴다. 모두 내 컴퓨터에서만 돌고 데이터가 밖으로 나가지 않는다.

## 1. 연구실 설정을 읽는다

`lab-profile.md`(작업 폴더, 없으면 `~/.paper-lab/lab-profile.md`)의 "4. Figure conventions"를 읽는다: 단 폭(mm), 글꼴, 최소 글자 크기, 팔레트, 패널 라벨. 양식은 `${CLAUDE_SKILL_DIR}/references/lab-profile.template.md`다. 없으면 기본값(한 단 85 mm, 두 단 175 mm, Arial 계열, 7 pt, 6 pt 이상, Okabe-Ito 팔레트)으로 진행하고 그렇게 했다고 말한다. 투고처의 작성 지침이 다르면 그것이 우선이다. 폭은 지침을 확인해 달라고 알린다.

## 2. 그림을 만든다

**데이터 그래프** (실험 결과 CSV):

```bash
python "${CLAUDE_SKILL_DIR}/scripts/plot.py" results.csv --kind point --x method --y accuracy --hue dataset --paper --out figs/accuracy.pdf
```

| 질문 | `--kind` | 비고 |
|---|---|---|
| 어느 조건이 가장 좋은가(최종 결과)? | `point` 또는 `bar` | `bar`는 0에서 시작하므로 작은 차이가 가려진다. 그럴 때 스크립트가 HINT를 내면 `point`로 바꾼다. |
| 반복 실행이 얼마나 퍼져 있나? | `box` | 모든 실행을 점으로 보여 준다. |
| 지표가 어떻게 변하나(에폭, 스텝)? | `line` | 평균선과 반복 간 오차 띠 |
| 두 지표 사이에 맞바꿈이 있나? | `scatter` | 예: 정확도 대 학습 시간 |

옵션: `--paper`(한 단 폭 3.4 in, 300 dpi, 작은 글자, 제목 없음; `--paper double`은 두 단 폭), `--error ci95|sd|sem|none`(기본 95% CI), `--order`(기준 조건을 맨 앞에), `--ylabel`(단위 포함, 지표마다 쉼표로), `--xlabel`, `--rotate`, `--legend inside|outside|none`, `--filter`, `--exclude-rows`, `--logy`, `--ylim`. `--y`에 지표를 여러 개 주면 나란한 패널이 된다. 그림마다 작은 캡션 줄("error bars: 95% CI; n = 5 per group")과 같은 내용의 `.json`이 생기니 캡션에 쓴다.

**개념도, 파이프라인, 장치 구성도**: matplotlib 또는 SVG 코드로 직접 그린다. `${CLAUDE_SKILL_DIR}/scripts/lab_style.py`가 연구실 글꼴, 크기, 색, 단 폭, TrueType 글꼴을 한 번에 적용한다.

```python
import sys; sys.path.insert(0, r"${CLAUDE_SKILL_DIR}/scripts")
import lab_style
fig, ax = lab_style.figure("single", height_mm=60)   # 85 mm 폭
# ... 그리기 ...
lab_style.save(fig, "fig_pipeline")                  # fig_pipeline.pdf (벡터) + fig_pipeline.png (300 dpi)
```

그림 규칙은 `${CLAUDE_SKILL_DIR}/references/figure-rules.md`에 있다. 요약:
- 글자는 그림 안에서 실제 글자로 둔다. 래스터 이미지로 굳히지 않는다.
- 최종 폭에서 글자 6 pt 이상(본문 7 pt), 선 굵기 0.5 pt 이상.
- 한 그림에는 한 가지 메시지. 제목은 그림 안이 아니라 캡션에.
- 색만으로 구분하지 않는다(모양, 선 종류도 함께).
- 축 라벨은 "양 (단위)"로. 패널 라벨 a, b, c.
- 막대그래프는 0에서 시작한다. 라벨이 길면 줄이거나 회전하거나 줄바꿈한다.

## 3. 그림을 점검한다 (생략하지 않는다)

`plot.py`는 그린 직후 `CHECK:` 줄로 겹치는 눈금 라벨과 그림 밖으로 나간 글자를 알려 준다. 그 줄이 비워질 때까지 고친다. 이어서 PDF로 점검한다.

```bash
python "${CLAUDE_SKILL_DIR}/scripts/check_pdf_layout.py" figs/accuracy.pdf --target-width-mm 85 --annotate check/accuracy
```

- `OVERLAP` 글자끼리 겹침, `EDGE` 가장자리에서 잘림, `SMALL` 최종 폭에서 `--min-pt`(기본 6 pt) 미만, `FONT` Type 3 또는 임베드되지 않은 글꼴, `IMAGE` 해상도 부족, `WIDTH` 목표 폭과 다름.
- `--annotate`는 문제 위치에 빨간 상자를 그린 `check/accuracy_p1.png`를 만든다. 이미지를 볼 수 있으면 열어서 확인한다.
- 논문 전체 PDF(LaTeX, Word에서 내보낸 것)의 그림 부분도 같은 방식으로 본다: `check_pdf_layout.py paper.pdf --pages 4-6 --annotate check/paper`. 이때는 `--target-width-mm`을 주지 않는다(페이지가 이미 최종 크기). 본문과 그림 글자가 겹친 곳도 `OVERLAP`으로 나온다.
- 출력이 `no overlapping text, ...`일 때까지 고쳐서 다시 돌린다(보통 2~3번). 고치는 방법: 라벨 줄이기·회전, `--legend outside`, `layout="constrained"`, 폭이나 높이, 글자 크기, 요소 위치.
- PyMuPDF가 필요하다. 없으면 `pip install pymupdf`를 안내하고, 설치할 수 없으면 `figure-rules.md`의 수동 점검표로 하고 눈으로 확인했다고 말한다.
- 이미지를 볼 수 있으면 PNG도 열어서 본다. 스크립트가 통과해도 그림이 좋다는 뜻은 아니다(의미, 색, 가독성은 사람이 본다).

## 4. 표를 만든다

```bash
python "${CLAUDE_SKILL_DIR}/scripts/make_table.py" experiment_report/d1/summary.json --metrics accuracy,latency_ms --higher accuracy --lower latency_ms --units "latency_ms=ms" --compare --caption "Accuracy and latency (mean ± SD, n = 5 seeds)" --out tables/table1.md
```

- 행은 조건, 열은 n과 지표별 "평균 ± SD"(`--stat ci95`면 "평균 [95% CI]"). 자릿수는 `summary.md`와 같다. 가장 좋은 값은 굵게 한다(`--higher`는 클수록, `--lower`는 작을수록 좋은 지표).
- `--compare`는 비교 표(차이, 95% CI, 보정된 p, Cohen's d)를 덧붙인다. `--format latex`는 booktabs 표, `csv`는 CSV.
- 모든 숫자는 `summary.json`에서 오고 손으로 입력하지 않는다. 결측으로 n이 다르면 n 열에 그대로 나온다.
- 표 설명(캡션)은 무엇의 평균과 SD인지, n은 몇인지 적는다. 사용자가 확인한 뒤에 확정한다.

## 5. 표를 점검한다 (생략하지 않는다)

```bash
python "${CLAUDE_SKILL_DIR}/scripts/check_tables.py" report.md --summary-dir experiment_report
```

`NOT_IN_SUMMARY`는 어느 `summary.json` 값과도 맞지 않는 표의 숫자(오타, 다른 조건의 값, 직접 계산한 값: 보고서에 설명하거나 지운다), `DECIMALS`는 한 열의 소수점 자릿수 불일치, `BAD_VALUE`는 nan·inf, `DUPLICATE`는 같은 행 두 번이다. "< 0.001" 같은 한계값은 건너뛴다. 모두 고치거나 괜찮은 이유를 말하고 다시 돌린다.

## 6. 사용자에게 주는 것

1. 그림 파일(PDF 벡터와 PNG)과 표 파일의 경로.
2. 점검 결과 한 줄(예: "겹침 0, 잘림 0, 최소 글자 7 pt @85 mm, 표 숫자 36개 모두 계산 결과에서 옴").
3. 바꾼 것: 라벨을 줄이거나 회전한 것, 막대를 점으로 바꾼 것 등. 정직하게 적는다.
4. 사용자가 확인할 것: 색 구분, 의미 전달, 캡션.

## 지키는 것

- 사용자의 수치와 데이터를 그림과 표에서 바꾸지 않는다. 축 범위를 잘라 차이를 부풀리지 않는다.
- 점검 스크립트가 통과해도 그림과 표가 좋다는 뜻은 아니다. 의미는 사람이 본다고 알린다.
- 투고처의 폭, 글꼴, 파일 형식 규정은 사용자가 확인한 값만 쓴다. 기억에 의존한 규정을 확정으로 말하지 않는다.
