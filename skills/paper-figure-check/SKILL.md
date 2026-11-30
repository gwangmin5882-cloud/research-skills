---
name: paper-figure-check
description: 논문에 넣을 그림(데이터 그래프, 개념도, 파이프라인 그림)을 만들거나 고칠 때, 그리고 최종 PDF에서 글자가 겹치거나 잘렸는지 검사할 때 반드시 이 스킬을 쓴다. "논문 그림", "개념도 그려줘", "figure 배치", "글자 겹쳤어", "PDF에서 겹친 곳", "그림 크기 맞춰줘", "check my figure layout"에 해당한다. Builds journal-ready vector figures with lab fonts, colours and column widths, then runs a PDF checker that finds overlapping text, text cut off at the page edge, text that becomes too small at the final column width, non-embedded or Type 3 fonts and low-resolution images, and writes an annotated preview with every finding boxed.
license: MIT
compatibility: Python 3.8+, matplotlib for drawing, PyMuPDF (pip install pymupdf) for the PDF check. Works in Claude Code, Codex, Gemini CLI, Cursor. Without code execution, use the manual checklist in references/figure-rules.md.
---

# 논문 그림 점검 (paper-figure-check)

논문 그림에서 흔한 문제는 숫자가 아니라 배치다: 라벨이 서로 겹치고, 글자가 가장자리에서 잘리고, 한 단 폭으로 줄이면 글자가 너무 작아진다. 눈으로 보면 놓치는 일이 많아서, 이 스킬은 그림을 만든 뒤 **PDF를 열어 글자 상자의 위치를 계산**해서 겹침과 잘림을 찾는다. 그림을 볼 수 없는 모델도 같은 결과를 얻는다.

스크립트는 이 SKILL.md가 있는 폴더의 `scripts/`에 있다. 아래 명령의 `${CLAUDE_SKILL_DIR}`는 이 스킬의 폴더다(Claude Code가 채운다). 다른 도구에서는 이 폴더의 실제 경로로 바꿔 쓴다. Python은 `python3`, `python`, `py -3` 중 되는 것을 쓴다.

## 1. 연구실 설정을 읽는다

`lab-profile.md`(작업 폴더, 없으면 `~/.paper-lab/lab-profile.md`)의 "4. Figure conventions"를 읽는다: 단 폭(mm), 글꼴, 최소 글자 크기, 팔레트, 패널 라벨. 없으면 기본값(한 단 85 mm, 두 단 175 mm, Arial 계열, 7 pt, 6 pt 이상, Okabe-Ito 팔레트)으로 진행하고 그렇게 했다고 말한다. 투고처의 작성 지침이 다르면 그것이 우선이다. 폭은 지침을 확인해 달라고 알린다.

## 2. 그림을 만든다

- **데이터 그래프**: 실험 결과 CSV라면 `auto-result-report` 스킬의 `plot.py --paper`로 한 단 폭 그림을 만든다. 그 결과 PDF도 아래 3단계로 점검한다.
- **개념도, 파이프라인, 장치 구성도**: matplotlib 또는 SVG 코드로 직접 그린다. 도우미 `${CLAUDE_SKILL_DIR}/scripts/lab_style.py`가 연구실 글꼴·크기·팔레트와 단 폭을 한 번에 적용한다.

```python
import sys; sys.path.insert(0, r"${CLAUDE_SKILL_DIR}/scripts")
import lab_style
fig, ax = lab_style.figure("single", height_mm=60)   # 85 mm 폭, TrueType 글꼴, 7 pt
# ... 그리기 ...
lab_style.save(fig, "fig_pipeline")                  # fig_pipeline.pdf (벡터) + fig_pipeline.png (300 dpi)
```

그림 규칙은 `${CLAUDE_SKILL_DIR}/references/figure-rules.md`에 있다. 요약:
- 글자는 그림 안에서 실제 글자(텍스트)로 둔다. 래스터 이미지로 굳히지 않는다.
- 최종 폭에서 글자 6 pt 이상(본문 7 pt), 선 굵기 0.5 pt 이상.
- 한 그림에는 한 가지 메시지. 제목은 그림 안이 아니라 캡션에.
- 색만으로 구분하지 않는다(모양, 선 종류도 함께). 팔레트는 색각 이상에도 구분되는 것.
- 축 라벨은 "양 (단위)"로. 패널 라벨 a, b, c.
- 라벨이 길면 줄이거나 회전하거나 줄바꿈한다. 겹쳐서 읽을 수 없는 라벨을 남기지 않는다.

## 3. PDF를 점검한다 (생략하지 않는다)

```bash
python "${CLAUDE_SKILL_DIR}/scripts/check_pdf_layout.py" fig_pipeline.pdf --target-width-mm 85 --annotate check/fig_pipeline
```

- `OVERLAP` 글자끼리 겹침, `EDGE` 페이지 가장자리에서 잘림, `SMALL` 최종 폭에서 `--min-pt`(기본 6 pt) 미만, `FONT` Type 3 또는 임베드되지 않은 글꼴, `IMAGE` 해상도 부족, `WIDTH` 목표 폭과 다름.
- `--annotate`는 문제 위치에 빨간 상자를 그린 `check/fig_pipeline_p1.png`를 만든다. 이미지를 볼 수 있으면 열어서 확인한다.
- 논문 전체 PDF(LaTeX, Word에서 내보낸 것)의 그림 부분도 같은 방식으로 본다: `check_pdf_layout.py paper.pdf --pages 4-6 --annotate check/paper`. 본문과 그림 글자가 겹치는 곳도 `OVERLAP`으로 나온다. 이때는 `--target-width-mm`을 주지 않는다(페이지가 이미 최종 크기).
- 출력이 `no overlapping text, ...`일 때까지 고쳐서 다시 돌린다. 보통 2~3번이면 된다. 고치는 방법: 라벨을 줄이거나 회전, `layout="constrained"`, 폭이나 높이 조정, 글자 크기 조정, 요소 위치 이동.
- `check_pdf_layout.py`는 PyMuPDF가 필요하다. 없으면 `pip install pymupdf`를 안내하고, 설치를 허락받지 못하면 `figure-rules.md`의 수동 점검표로 한다.

## 4. 사용자에게 주는 것

1. 그림 파일(PDF 벡터와 PNG)의 경로.
2. 점검 결과 한 줄(예: "겹침 0, 잘림 0, 최소 글자 7 pt @85 mm, 글꼴 TrueType").
3. 바꾼 것: 라벨을 줄이거나 회전한 것, 글자 크기를 바꾼 것 등. 정직하게 적는다.
4. 사용자가 확인할 것: 색 구분, 의미 전달, 캡션(캡션은 사용자가 확인한 뒤에만 확정).

## 지키는 것

- 사용자의 수치와 데이터를 그림에서 바꾸지 않는다. 축 범위를 잘라 차이를 부풀리지 않는다(막대그래프는 0에서 시작).
- 점검 스크립트가 통과해도 그림이 좋다는 뜻은 아니다. 의미와 가독성은 사람이 본다고 알린다.
- 투고처의 폭, 글꼴, 파일 형식 규정은 사용자가 확인한 값만 쓴다. 기억에 의존한 규정을 확정으로 말하지 않는다.
