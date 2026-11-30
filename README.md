# research-skills

연구할 때 바로 쓰는 AI 에이전트 스킬 6개입니다. Claude Code를 비롯해 Agent Skills를 지원하는 에이전트에서 쓸 수 있습니다.

| 스킬 | 하는 일 | 이렇게 말하면 작동 |
|---|---|---|
| **fake-paper-detector** | 참고문헌이 실제로 있는 논문인지 무료 공개 DB(Crossref·OpenAlex·arXiv·DataCite, 학회 논문은 DBLP·Semantic Scholar)에서 확인합니다. 날조, 저자·연도 변조, 다른 논문을 가리키는 DOI를 유형별로 찾고, 인용한 문장을 초록이 뒷받침하는지도 판정합니다. | "이 참고문헌 진짜 있는 논문인지 확인해줘", "제출 전에 .bib 검사해줘" |
| **auto-result-report** (결과 정리·검수) | 실험 결과 CSV/엑셀을 요약 통계(평균, SD, 95% CI, Welch t-검정, Holm 보정, 효과크기)와 짧은 보고서로 정리하고, 보고서의 숫자와 문장을 계산 결과와 대조해 고칩니다. | "실험 결과 정리해줘", "baseline이랑 비교해줘", "보고서 숫자 검수해줘" |
| **figure-table-prep** (그림·표 자료 정리) | 논문·보고서에 넣을 그림(그래프, 개념도)과 표를 연구실 글꼴·색·단 폭으로 만들고, 그림 PDF의 글자 겹침·잘림과 표 숫자가 계산 결과에서 온 것인지 계산으로 검사합니다. | "논문 그림 만들어줘", "표 만들어줘", "PDF에서 겹친 곳 검사해줘" |
| **remember-rules** | 대화 중에 한 지속적인 요구("앞으로 개조식으로 써줘")와 **금지**("이모지는 쓰지 마")를 번호·분류·적용 범위·예외가 붙은 규칙으로 정리해 저장합니다. 이 폴더에서만 또는 모든 세션에, Claude Code·Codex·Gemini CLI·Cursor 중 쓰는 도구의 파일에 기록해 다음 세션부터 자동으로 적용됩니다. | "앞으로 …해줘, 기억해", "…는 하지 마", "내 설정 보여줘", "P002 지워" |
| **ai-work-review** (AI 결과 검수) | AI에게 분석·논문 문장·요약을 맡길 때, 맡기기 전에 내 해석과 비교하고, 결과 뒤에 틀릴 수 있는 경우·원문 위치·AI가 정한 것·교수님 질문을 붙입니다. 거절한 결과는 규칙 한 줄로 남깁니다. | "검수해줘", "믿어도 돼?", "교수님이라면 뭐라고 할까?" |
| **paper-polish** (논문 번역·다듬기) | 논문 문단을 번역하고(영어 논문을 한국어로 읽기, 한국어 초안을 영어로) 영어 초안을 다듬되, 숫자·단위·인용·그림 번호가 안 바뀐 것을 스크립트로 대조합니다(영어와 한국어 사이에서도). 원문과 번역을 나란히 보여 주고 연구실 용어집을 점검합니다. | "이 논문 문단 번역해줘", "영어 다듬어줘", "원문과 나란히" |

모두 **무료**입니다. 유료 API를 쓰지 않고, 스크립트는 Python 표준 라이브러리로 돌아갑니다(그래프는 matplotlib, 그림 PDF 점검은 PyMuPDF가 필요).

## 설치

**Claude Code (플러그인 마켓플레이스)**

```
/plugin marketplace add gwangmin5882-cloud/research-skills
/plugin install research-skills@research-skills
```

**다른 에이전트 (Agent Skills CLI)**

```
npx skills add gwangmin5882-cloud/research-skills
```

**직접 복사**: `skills/` 안의 폴더를 `~/.claude/skills/`(개인용) 또는 프로젝트의 `.claude/skills/`에 복사합니다.

**필요한 것**: Python 3.8 이상. 그래프를 그리려면 `pip install matplotlib`, 그림 PDF를 점검하려면 `pip install pymupdf`, 엑셀 파일을 읽으려면 `pip install openpyxl`.

### Claude 말고 다른 AI에서 쓰기

스킬 폴더(`SKILL.md` + `scripts/`)는 여러 도구가 읽는 공개 형식입니다. 스크립트는 Python만 있으면 어느 도구에서든 돕니다. 각 `SKILL.md`의 `${CLAUDE_SKILL_DIR}`는 Claude Code가 채워 주는 값이고, 다른 도구에서는 그 폴더의 실제 경로로 읽으면 됩니다.

| 도구 | 설치 | 비고 |
|---|---|---|
| Claude Code | 위의 플러그인 설치 | Opus 5, Sonnet, Haiku에서 시험함 (Haiku는 remember-rules·auto-result-report를 자동으로 고르지 못해 스킬 이름을 말해야 함) |
| Cursor | `skills/` 안의 폴더를 `.cursor/skills/`, `.agents/skills/` 또는 `~/.cursor/skills/`에 복사 (`.claude/skills/`도 읽음, 공식 문서) | `remember-rules`는 `--targets cursor`로 `.cursor/rules/`에 기록 |
| Codex | `npx skills add` 또는 `.codex/skills/`에 복사 | `remember-rules`는 `--targets agents`로 `AGENTS.md`에 기록 |
| Gemini CLI | `npx skills add` | `remember-rules`는 `--targets gemini`로 `GEMINI.md`에 기록 |
| ChatGPT, Grok 앱 | 스킬 업로드 (코드 실행이 안 되면 `SKILL.md`의 "스크립트를 실행할 수 없을 때" 절차를 따름) | `remember-rules`는 `export`로 뽑은 문장을 맞춤 설정에 붙여 넣기 |

Claude 말고는 OpenAI Codex(GPT)에서 돌려 봤습니다. `remember-rules`(규칙 저장 후 새 세션·다른 폴더에서 적용), `auto-result-report`(실험 결과 정리 3회), `figure-table-prep`(한 단 폭 파이프라인 그림 2회: 모두 점검 통과), `paper-polish`(영어 논문 문단 번역 2회: 숫자·단위 차이 0, 문장별 나란히 표), `ai-work-review`(검수 노트 2회: 모두 붙음)입니다. Gemini CLI, Cursor, ChatGPT·Grok 앱에서는 돌려 보지 못했습니다. 위 파일 위치는 각 도구의 문서를 따른 것이니, 처음 쓸 때 한 번 확인해 주세요.

---

## 가짜 논문 판독기 (fake-paper-detector)

AI가 만든 참고문헌에는 실제로 없는 논문이 섞입니다. 2025년 NeurIPS에서는 심사를 통과한 논문에서도 가짜 인용 100개가 발견됐습니다. 이 스킬은 두 단계로 확인합니다.

1. **존재 확인 (스크립트)**: 제목, 저자, 연도, DOI/arXiv 번호를 공개 DB와 대조합니다.
2. **주장 확인 (AI 판정)**: 인용한 문장을 해당 논문의 초록이 뒷받침하는지 봅니다. 판정은 초록에 적힌 내용만 근거로 하고, 근거 문구를 함께 보여 줍니다.

| 판정 | 뜻 |
|---|---|
| 확인됨 | 논문이 존재하고 서지 정보가 맞음 |
| 정보 일부 틀림 | 논문은 있지만 저자, 연도, 제목, DOI 중 일부가 틀림 |
| 식별자 불일치 | DOI나 arXiv 번호는 진짜지만 **다른 논문**을 가리킴 |
| 비슷한 논문만 있음 | 제목이 비슷한 다른 논문만 있음. 날조 가능성이 높음 |
| 찾을 수 없음 | DB에 없음. 날조 가능성이 높지만 책이나 학위논문일 수도 있음 |
| 확인 불가 | 비영문(국내) 문헌 등이라 해외 DB로는 확인할 수 없음 |
| 자리표시 문구 | "Firstname Lastname" 같은 템플릿 문구가 남아 있음 |

문제는 **유형**으로도 나뉩니다(보고서의 "유형" 열).

| 유형 | 뜻 | 예 |
|---|---|---|
| 날조 의심 | 어느 DB에도 없는 논문 (진짜 DOI를 붙인 경우 포함) | 지어낸 제목 |
| 속성 변조 | 진짜 논문인데 연도·학술지·저자가 틀림 | 연도 2011을 2021로 |
| 식별자 바꿔치기 | 진짜 논문인데 DOI가 다른 논문을 가리킴 | 올바른 논문은 `correct_paper`로 알려 줌 |
| 자리표시자 | 템플릿 문구가 남아 있음 | "Title to be updated" |
| 의미 오류 | 논문은 진짜지만 인용한 문장과 맞지 않음 | 2단계(주장 확인)에서 판정 |

**어디서 찾나**: 먼저 Crossref·OpenAlex·arXiv·DataCite에서 찾고, 못 찾았을 때만 DBLP(컴퓨터과학 학회 논문)와 arXiv 제목 검색, Semantic Scholar를 이어서 조회합니다. DOI가 없는 NeurIPS·ICLR 논문이 "찾을 수 없음"으로 잘못 나오던 문제를 줄이려는 것입니다. 참고로 Haiku가 만든 참고문헌 200개 중 경고가 났던 52건을 다시 돌리면, 진짜 논문인데 잘못 경고한 건이 36건에서 11건으로 줄고(그중 '찾을 수 없음'·'식별자 불일치' 같은 강한 경고는 2건), 진짜 문제 16건 중 15건은 계속 경고에 올랐습니다. 같은 자료로 고친 결과라, 새 자료로 다시 확인이 필요합니다.

**Haiku가 참고문헌을 쓸 때 쓰면**: 같은 요청(참고문헌 10개가 달린 서론, 주제 5개 × 3회)으로 Haiku에게 쓰게 했더니 스킬 없이는 50개당 틀린 참고문헌이 18.2개, `fake-paper-detector`를 써서 확인·수정하게 하면 2.5개였습니다. 대신 시간은 0.7분에서 4.6분으로, 토큰은 2만에서 51만으로 늘었습니다. Haiku는 스킬 이름을 말하지 않으면 15번 중 5번만 스킬을 호출했습니다(그때 틀린 것은 12.5개). 틀린 것의 판정은 검사기가 의심한 항목을 조건을 가리고 웹 검색으로 다시 확인한 것이고, 의심하지 않은 항목은 맞다고 보았습니다.

예제(`examples/fake-paper-detector/refs_sample.bib`, 일부러 틀리게 만든 항목 포함)를 넣으면 이렇게 판정됩니다.

| 항목 | 넣은 문제 | 판정 |
|---|---|---|
| Vaswani 2017, Walters 2023, He 2016, Rao 2026 | 없음 (진짜) | 확인됨 |
| BERT (첫 저자·연도 틀림) | 정보 오류 | 정보 일부 틀림 |
| LeCun "Deep learning"의 DOI에 다른 제목을 붙임 | 식별자 도용 | 식별자 불일치 |
| 지어낸 논문 2개 | 날조 | 찾을 수 없음 |
| "Title to be updated" | 템플릿 | 자리표시 문구 |
| 가상의 국내 논문 | 비영문 | 확인 불가 |

**직접 실행**

```bash
python skills/fake-paper-detector/scripts/check_refs.py refs.bib --abstracts --out citation_check
```

`.bib`, 한 줄에 하나씩 쓴 텍스트(APA·IEEE 등 어떤 양식이든), JSON을 읽습니다. 결과는 `citation_report.md`와 `citation_report.json`으로 저장됩니다.

**개인정보**: 외부로 보내는 것은 참고문헌의 제목, 저자, 연도, 식별자뿐입니다. 원고 본문은 보내지 않습니다.

## 결과 정리·검수 (auto-result-report)

- **숫자는 전부 스크립트가 계산합니다.** 보고서에 들어가는 모든 숫자는 `summary.json`에서 가져옵니다. 손으로 옮기다 생기는 오류를 막기 위해서입니다.
- 보고서에 넣을 **그림과 표는 `figure-table-prep` 스킬이 만들고 검사합니다**(아래).
- **보고서 문장도 확인합니다.** 보고서를 쓴 뒤 숫자와 "모든"·범위 같은 표현이 든 문장을 계산 결과와 대조하고 틀린 것은 고칩니다(기록은 `number_check.md`). 시간이 더 들기 때문에 기본은 켜짐이고, 빠른 초안만 원하면 생략할 수 있습니다. Opus 5로 3번 돌렸을 때 세 번 모두 수행했고 틀린 문장을 4~10건씩 고쳤습니다. 시간은 평균 344초(검증 없을 때 199초)였고, 별도 AI가 다시 확인해 보니 보고서마다 0~3건이 남아 있었습니다.
- **정직한 통계**를 씁니다. 다중비교에는 Holm 보정을 하고, 효과크기(Cohen's d)와 n이 작을 때의 경고를 함께 적습니다. 이상치(Grubbs 검정)는 조용히 지우지 않고 보고합니다.
- 한국어 엑셀 CSV(CP949)를 읽습니다.

**직접 실행**

```bash
python skills/auto-result-report/scripts/summarize.py results.csv --group method --compare baseline
```

## 그림·표 자료 정리 (figure-table-prep)

![point plot 예시](docs/images/accuracy_point.png)

논문 그림은 숫자보다 배치에서 자주 문제가 생깁니다. 라벨이 겹치고, 글자가 가장자리에서 잘리고, 한 단 폭으로 줄이면 글자가 너무 작아집니다. 표에는 계산 결과에 없는 숫자가 끼어듭니다. 이 스킬은 그림과 표를 만들고, **계산으로** 검사합니다. 이미지를 볼 수 없는 모델도 같은 결과를 얻습니다. 숫자는 `auto-result-report`가 계산한 `summary.json`에서 가져옵니다.

| 하는 일 | 스크립트 | 내용 |
|---|---|---|
| 그래프 만들기 | `plot.py` | 점·막대·상자·선·산점도, 오차막대(기본 95% CI), 한글 글꼴. `--paper`는 한 단 폭 3.4 in, 300 dpi, 제목 없음 |
| 개념도·파이프라인 | `lab_style.py` | 연구실 글꼴·크기·색(색각 이상에도 구분되는 팔레트)·단 폭, TrueType 글꼴 |
| 그림 점검 (PDF) | `check_pdf_layout.py` (PyMuPDF 필요: `pip install pymupdf`) | `OVERLAP` 글자 겹침, `EDGE` 가장자리 잘림, `SMALL` 한 단 폭에서 6 pt 미만, `FONT` Type 3·미임베드 글꼴, `IMAGE` 해상도 부족, `WIDTH` 폭 불일치. `--annotate`를 주면 문제 위치에 빨간 상자를 그린 PNG를 만듭니다. 논문 전체 PDF의 그림 쪽도 같은 방식으로 봅니다. |
| 표 만들기 | `make_table.py` | `summary.json`에서 논문 표(평균 ± SD 또는 95% CI, 가장 좋은 값 굵게, 지표별 같은 자릿수, 비교 표)를 Markdown·LaTeX·CSV로. 손으로 입력하는 숫자가 없습니다. |
| 표 점검 | `check_tables.py` | `NOT_IN_SUMMARY` 어느 `summary.json` 값과도 맞지 않는 숫자, `DECIMALS` 한 열의 자릿수 불일치, `BAD_VALUE` nan·inf, `DUPLICATE` 같은 행 |

연구실 설정(분야, 단 폭, 글꼴, 색, 용어집)은 `lab-profile.md` 한 파일에 적어 두면 읽습니다(양식: `skills/figure-table-prep/references/lab-profile.template.md`).

```bash
python skills/figure-table-prep/scripts/plot.py results.csv --kind point --x method --y accuracy --hue dataset --paper --out figs/accuracy.pdf
python skills/figure-table-prep/scripts/check_pdf_layout.py figs/accuracy.pdf --target-width-mm 85 --annotate check/accuracy
python skills/figure-table-prep/scripts/make_table.py experiment_report/all/summary.json --metrics accuracy --higher accuracy --compare --out tables/table1.md
python skills/figure-table-prep/scripts/check_tables.py report.md --summary-dir experiment_report
```

예제: `examples/figure-table-prep/make_samples.py`가 일부러 망가뜨린 그림(`bad_figure.pdf`: 긴 라벨 겹침, 겹친 직접 라벨, 3.5 pt 글자, 잘린 글자)과 깨끗한 그림을 만듭니다. 검사기는 앞 그림에서 17개를 짚고 뒤 그림은 통과시킵니다.

![line plot 예시](docs/images/val_loss.png)

영상으로 본 오픈소스 `nature-skills`(영어 문장 다듬기·숫자와 단위 확인·연구 그림 배치와 PDF 겹침 검사)의 기능을 참고해 연구실용으로 새로 만들었고, 그 저장소의 코드나 문구는 쓰지 않았습니다.

## 규칙 기억 (remember-rules)

대화 중에 "앞으로", "항상", "기억해"라고 하거나 **"하지 마", "쓰지 마", "금지"**라고 말하거나 같은 지적을 두 번 받으면, 그 요구를 한 가지씩 규칙으로 정리해 저장합니다.

- **금지는 따로 맨 위에**: `--never`로 저장한 금지 규칙은 파일 맨 위 "절대 하지 않는다" 구역에 적히고, 사용자가 이번 대화에서 직접 해제하기 전에는 어기지 않게 합니다.
- **범위를 고릅니다**: "이 폴더에서만"이면 프로젝트 범위(`./.claude/preferences.md`), "앞으로 모든 세션"이면 사용자 범위(`~/.claude/preferences.md`)입니다. 말하지 않으면 한 번 묻습니다. 같은 내용이 둘 다 있으면 프로젝트 규칙이 앞섭니다.
- **도구를 고릅니다**(`--targets`): `claude`(CLAUDE.md에 불러오기 한 줄), `agents`(AGENTS.md, Codex), `gemini`(GEMINI.md), `cursor`(.cursor/rules). ChatGPT·Grok 같은 앱은 `export`로 뽑은 문장을 맞춤 설정에 붙여 넣습니다.
- 규칙에는 번호(P001), 분류, 적용 범위, 예외, 날짜가 붙습니다. 저장 전에 기존 규칙과 겹치면 고치고, 부딪치면 사용자에게 묻습니다.
- 보기·고치기·지우기: `python scripts/prefs.py list|update|remove|sync|export`. 쓰기 전에 항상 `.bak` 백업을 남깁니다.

**시험 (Claude Code)**
- 폴더 범위: 스킬을 켠 세션에서 저장한 규칙을 **스킬 없이 연 새 세션**이 따랐고, 다른 폴더의 새 세션은 따르지 않았습니다.
- 모든 세션 범위: 사용자 범위에 규칙(굵은 글씨 금지, 끝에 표식)을 저장한 뒤 서로 다른 두 폴더에서 새 세션을 열었더니 Opus 5·Sonnet·Haiku 모두 두 폴더에서 규칙을 지켰습니다(금지한 굵은 글씨는 0개, 규칙 없이 같은 질문을 하면 6개). 해당 조건이 없는 질문에는 적용되지 않았습니다.
- 비슷한 스킬로 [claude-reflect](https://github.com/BayramAnnakov/claude-reflect)가 있습니다. 훅으로 수정 말투를 자동 포착하는 점과 검증 규모가 앞서고, remember-rules는 금지 규칙·범위 선택·충돌 확인·수정/삭제 명령에 초점을 둡니다.

## AI 결과 검수 (ai-work-review)

AI가 쓴 분석과 논문 문장은 그럴듯해서 놓치기 쉽습니다. 이 스킬은 연구자가 매번 직접 치던 점검 질문 7개를 AI가 스스로 하게 합니다.

| 시점 | 점검 | 하는 일 |
|---|---|---|
| 맡기기 전 | 내 생각과 비교 | 내 해석을 먼저 적게 하고, 결과와 같은 점·다른 점을 비교 |
| 맡기기 전 | 나를 인터뷰 | 잘 쓰려면 더 알아야 할 것을 최대 3개 묻기 |
| 결과 뒤 | 틀릴 수 있는 경우 | 이 결론이 틀릴 수 있는 구체적 조건 2~3개 |
| 결과 뒤 | 원문 위치 | 주장마다 출처(파일·열·행, 논문·쪽). 못 찾으면 "확인 필요" |
| 결과 뒤 | 마음대로 정한 것 | 사용자가 정해 주지 않았는데 AI가 정한 것(이상치 제외, 검정 선택 등) 목록 |
| 결과 뒤 | 교수님 리허설 | 까다로운 지도교수가 물을 질문 3개 |
| 거절한 뒤 | 규칙 한 줄 | 마음에 안 들었던 이유를 규칙 한 줄로 만들어 저장 제안 (`remember-rules`와 연결) |

무엇을 연구할지, 왜 하는지는 AI가 정하지 않고, 내가 준 수치와 데이터는 바꾸지 않는다는 원칙이 깔려 있습니다. 이 점검 아이디어는 SNS에서 공유된 대학원생용 프롬프트 모음(예: 인스타그램의 @woorim_log, @phd.saebyeok 게시물)에서 영감을 얻었고, 문장과 구현은 새로 썼습니다.

**시험 (Sonnet, 3회씩)**: "제안A가 두 데이터셋 모두에서 낫다"는 내 해석을 주고 논문 문단을 쓰게 했습니다. 스킬을 쓴 3회는 모두 검수 노트(틀릴 수 있는 경우, 원문 위치, 정한 것, 교수님 질문)를 붙였고, 데이터2에서는 제안A가 낫지 않다는 점을 짚어 문단에 반영했습니다. 스킬 없이는 검수 노트가 0회였습니다(데이터 불일치는 스킬 없이도 짚었습니다).

## 논문 번역·다듬기 (paper-polish)

논문 문단을 번역하거나(영어 논문을 한국어로 읽기, 한국어 초안을 영어로) 영어 초안을 다듬습니다. 숫자, 단위, 인용, 그림·표 번호, 주장의 세기는 바꾸지 않습니다. AI가 번역하거나 다듬다가 5 mm를 5 cm로 바꾸는 일을 막으려고, 끝난 뒤 스크립트로 원문과 대조합니다. 대조는 영어와 한국어 사이에서도 됩니다(`--lenient`).

- `check_numbers.py`: 숫자(단위 포함), 인용 번호, 그림·표·식 번호가 원문과 같은지 비교하고, 단위·숫자 표기(5mm, um, n=5, 25-30 °C, % 대 percentage points 등)를 점검합니다. 차이가 있으면 종료 코드 1.
- `check_terms.py`: 연구실 용어집에서 피하라고 한 표현이 남았는지 점검합니다.
- `lab-profile.md`: 연구실 설정(분야, 철자, 단위, 용어집, 그림 규칙)을 한 번 적어 두면 두 스킬이 읽습니다. 양식은 `skills/paper-polish/references/lab-profile.template.md`입니다.
- 번역할 때는 문장별 `원문 | 번역 | 바꾼 이유` 표로 나란히 보여 줘서 원문과 맞춰 읽을 수 있습니다. ℃ = °C, ㎛ = μm, 그림 4 = Fig. 4, %p = percentage points는 같은 값으로 봅니다.

예제: `examples/paper-polish/`의 `draft.txt`(영어)와 `draft_ko.txt`(한국어 번역)는 `--lenient`로 대조하면 통과하고, `draft.txt`를 `revised_bad.txt`(0.5 mm를 0.5 cm로, 91.3%를 93.1%로, [3]을 [4]로, Fig. 4b를 4a로 일부러 바꿈)와 비교하면 10개 차이를 모두 짚고, `revised_good.txt`와 비교하면 통과합니다.

**시험 (Sonnet, 3회씩)**: 같은 문단을 다듬게 했을 때 스킬을 쓴 3회는 모두 대조 스크립트를 돌렸습니다. 숫자는 스킬 없이도 안 바뀌었습니다(차이 0). 차이는 표기였습니다. 단위·숫자 표기 지적이 스킬 없이는 남은 글에 평균 1.3개, 스킬을 쓰면 0.3개였습니다. 숫자 보존 자체는 Sonnet이 원래 잘하는 편이라, 이 스킬의 가치는 "바뀌지 않았다는 증거"와 표기·용어 점검에 있습니다.

## 스킬이 있을 때와 없을 때 비교

같은 모델(Claude Opus 5)과 같은 Python 가상환경에서 같은 과제를 조건마다 3번씩 돌렸습니다. 두 조건의 차이는 스킬을 불러왔는지 하나뿐입니다. 자세한 방법과 결과는 [`benchmark/`](benchmark/README.md)에 있습니다.

| 과제 | 스킬 없음 | 스킬 있음 |
|---|---|---|
| 인용 검증 (10개 참고문헌 중 가짜·오류 찾기) | 3회 모두 만점, 107초 | 3회 모두 만점, 120초 |
| 실험 결과 정리 (14개 항목 블라인드 채점) | 12·12·13점, 402초 | 14·13·14점, 199초 |

- 인용 검증은 웹 검색이 되는 최신 모델이라면 스킬 없이도 다 맞혔습니다.
- 실험 정리에서 생긴 차이는 대부분 그림이었습니다. 스킬 없이 만든 보고서 3건은 모두 라벨이 데이터나 다른 라벨과 겹쳤고, 스킬을 쓴 3건은 하나도 겹치지 않았습니다. 시간과 출력 토큰도 절반 수준이었습니다.
- 조건당 3회, 모델 1개, AI 채점자 1명으로 한 작은 실험이라, 정밀한 측정이라기보다 시연에 가깝습니다.

## 한계

- fake-paper-detector: 책, 학위논문, 국내 학술지, 나온 지 얼마 안 된 논문은 DB에 없을 수 있어서 "찾을 수 없음"이 곧 가짜라는 뜻은 아닙니다. 주장 판정은 초록만 보기 때문에, 확신이 없으면 "판단 불가"로 둡니다. OpenAlex 키워드 검색은 API 키가 없으면 제한되므로 `OPENALEX_API_KEY` 환경변수를 설정하면 더 많이 찾습니다.
- auto-result-report: 독립 표본 비교(Welch t-검정)만 제공합니다. 대응 표본, 비모수 검정, 혼합모형 등이 필요하면 별도 분석이 필요합니다.
- figure-table-prep: 점검은 글자 상자의 위치로 겹침과 잘림을 계산하는 것이라, 그림이 좋은지(의미, 색, 가독성)는 말해 주지 않습니다. 단 폭과 글꼴 같은 규정은 예시 값이니 투고처의 작성 지침으로 확인하세요. `check_tables.py`의 `NOT_IN_SUMMARY`는 직접 계산한 값에도 나오므로 설명하거나 지워야 합니다.
- paper-polish: 숫자와 번호가 같다는 것을 확인할 뿐, 번역이 정확한지는 사람이 읽어야 합니다. %와 percentage points의 차이는 잡지 못합니다.
- ai-work-review: 점검 질문을 붙이는 것이지 결과가 맞다고 보증하지 않습니다. 원문 위치도 AI가 적은 것이라 직접 열어 확인해야 합니다.
- remember-rules: 실제로 새 세션에서 적용되는 것은 Claude Code(Opus 5, Sonnet, Haiku)에서만 확인했습니다. `AGENTS.md`, `GEMINI.md`, `.cursor/rules`에 쓰는 위치는 각 도구의 문서를 따랐고 해당 도구에서는 아직 돌려 보지 못했습니다. 이미 열려 있는 세션에는 적용되지 않고, 새로 여는 세션부터 적용됩니다.

## 근거 자료

- Ansari (2026), [Failure mode taxonomy of 100 fabricated citations at NeurIPS 2025](https://arxiv.org/abs/2602.05930)
- Russinovich et al. (2026), [Phantom References](https://arxiv.org/abs/2607.00738)
- Rao et al. (2026), [Reference hallucinations in commercial LLMs and deep research agents](https://arxiv.org/abs/2604.03173)
- Walters & Wilder (2023), [Fabrication and errors in the bibliographic citations generated by ChatGPT](https://doi.org/10.1038/s41598-023-41032-5)
- Badalova & Mayr (2026), [Detecting hallucinated and suspicious citations: what current tools can and cannot do](https://arxiv.org/abs/2607.22693)

## English

Six free agent skills for research:

- **fake-paper-detector** verifies that references exist via Crossref, OpenAlex, arXiv, DataCite, DBLP and Semantic Scholar. It flags fabricated entries, wrong metadata, DOIs that point to a different paper, and placeholders, then judges from abstracts whether each source supports the sentence citing it. Use `--lang en` for English reports.
- **auto-result-report** turns result CSV/XLSX files into descriptive statistics (Welch's t-tests with Holm correction, effect sizes) and a short report where every number comes from the computed summary and every sentence is checked against it. Figures and tables come from the next skill.
- **figure-table-prep** makes journal-ready figures (lab fonts, colours, column width) and paper tables straight from the computed summary, and checks them by calculation: overlapping or clipped text, text too small at the column width, fonts and image resolution in the PDF (with an annotated preview), and every table value traced to the summary files.
- **remember-rules** turns standing requests made in conversation ("always answer tersely") and prohibitions ("never use emoji") into numbered rules with scope and exceptions, saves them for new sessions, and writes them to the file your tool reads (CLAUDE.md, AGENTS.md, GEMINI.md, Cursor rules).
- **ai-work-review** makes the agent add a review note to analysis and writing it produced: where the conclusion could be wrong, where each claim comes from, what it decided on its own, what a skeptical advisor would ask.
- **paper-polish** translates a paper passage (English to Korean for reading, Korean draft to English) or polishes academic English without changing any number, unit, citation or figure reference, shows original and translation side by side, and proves it with a script that works across Korean and English.

Install with `/plugin marketplace add gwangmin5882-cloud/research-skills` (Claude Code) or `npx skills add gwangmin5882-cloud/research-skills`. Requires Python 3.8+, plus matplotlib for figures and PyMuPDF for the PDF check. Tested on Claude Code with Claude models, and on OpenAI Codex with GPT; small samples (3 runs per condition), see the Korean sections for the numbers.

[`benchmark/`](benchmark/README.md) compares the same agent with and without the skills in one shared Python environment (3 runs each). Citation checking: no difference, since all runs scored 1.00. Experiment reports: 0.98 with the skill vs 0.88 without, mostly because of figure readability, in half the time.

## License

MIT
