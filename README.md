# research-skills

연구할 때 바로 쓰는 AI 에이전트 스킬 3개입니다. Claude Code를 비롯해 Agent Skills를 지원하는 에이전트에서 쓸 수 있습니다.

| 스킬 | 하는 일 | 이렇게 말하면 작동 |
|---|---|---|
| **citation-check** | 참고문헌이 실제로 있는 논문인지 무료 공개 DB(Crossref·OpenAlex·arXiv·DataCite, 학회 논문은 DBLP·Semantic Scholar)에서 확인합니다. 날조, 저자·연도 변조, 다른 논문을 가리키는 DOI를 유형별로 찾고, 인용한 문장을 초록이 뒷받침하는지도 판정합니다. | "이 참고문헌 진짜 있는 논문인지 확인해줘", "제출 전에 .bib 검사해줘" |
| **experiment-report** | 실험 결과 CSV/엑셀을 요약 통계(평균, SD, 95% CI, Welch t-검정, Holm 보정, 효과크기), 그래프, 짧은 보고서로 정리합니다. 그래프는 AI가 직접 열어 보고 고친 뒤에 넘기고, 이미지를 못 보는 모델을 위해 겹침·잘림을 스크립트도 검사합니다. | "실험 결과 정리해서 표랑 그래프 만들어줘", "baseline이랑 비교해줘" |
| **remember-prefs** | 대화 중에 한 지속적인 요구("앞으로 개조식으로 써줘")와 **금지**("이모지는 쓰지 마")를 번호·분류·적용 범위·예외가 붙은 규칙으로 정리해 저장합니다. 이 폴더에서만 또는 모든 세션에, Claude Code·Codex·Gemini CLI·Cursor 중 쓰는 도구의 파일에 기록해 다음 세션부터 자동으로 적용됩니다. | "앞으로 …해줘, 기억해", "…는 하지 마", "내 설정 보여줘", "P002 지워" |

셋 다 **무료**입니다. 유료 API를 쓰지 않고, 스크립트는 Python 표준 라이브러리로 돌아갑니다(그래프만 matplotlib 필요).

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

**필요한 것**: Python 3.8 이상. 그래프를 그리려면 `pip install matplotlib`, 엑셀 파일을 읽으려면 `pip install openpyxl`.

### Claude 말고 다른 AI에서 쓰기

스킬 폴더(`SKILL.md` + `scripts/`)는 여러 도구가 읽는 공개 형식입니다. 스크립트는 Python만 있으면 어느 도구에서든 돕니다. 각 `SKILL.md`의 `${CLAUDE_SKILL_DIR}`는 Claude Code가 채워 주는 값이고, 다른 도구에서는 그 폴더의 실제 경로로 읽으면 됩니다.

| 도구 | 설치 | 비고 |
|---|---|---|
| Claude Code | 위의 플러그인 설치 | Opus 5, Sonnet, Haiku에서 시험함 (Haiku는 remember-prefs·experiment-report를 자동으로 고르지 못해 스킬 이름을 말해야 함) |
| Cursor | `skills/` 안의 폴더를 `.cursor/skills/`, `.agents/skills/` 또는 `~/.cursor/skills/`에 복사 (`.claude/skills/`도 읽음, 공식 문서) | `remember-prefs`는 `--targets cursor`로 `.cursor/rules/`에 기록 |
| Codex | `npx skills add` 또는 `.codex/skills/`에 복사 | `remember-prefs`는 `--targets agents`로 `AGENTS.md`에 기록 |
| Gemini CLI | `npx skills add` | `remember-prefs`는 `--targets gemini`로 `GEMINI.md`에 기록 |
| ChatGPT, Grok 앱 | 스킬 업로드 (코드 실행이 안 되면 `SKILL.md`의 "스크립트를 실행할 수 없을 때" 절차를 따름) | `remember-prefs`는 `export`로 뽑은 문장을 맞춤 설정에 붙여 넣기 |

Claude 계열 모델 말고 실제로 돌려 본 도구는 아직 없습니다. 위 파일 위치는 각 도구의 문서를 따른 것이니, 처음 쓸 때 한 번 확인해 주세요.

---

## citation-check: 인용 검증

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

**Haiku가 참고문헌을 쓸 때 쓰면**: 같은 요청(참고문헌 10개가 달린 서론, 주제 5개 × 3회)으로 Haiku에게 쓰게 했더니 스킬 없이는 50개당 틀린 참고문헌이 18.2개, `citation-check`를 써서 확인·수정하게 하면 2.5개였습니다. 대신 시간은 0.7분에서 4.6분으로, 토큰은 2만에서 51만으로 늘었습니다. Haiku는 스킬 이름을 말하지 않으면 15번 중 5번만 스킬을 호출했습니다(그때 틀린 것은 12.5개). 틀린 것의 판정은 검사기가 의심한 항목을 조건을 가리고 웹 검색으로 다시 확인한 것이고, 의심하지 않은 항목은 맞다고 보았습니다.

예제(`examples/citation-check/refs_sample.bib`, 일부러 틀리게 만든 항목 포함)를 넣으면 이렇게 판정됩니다.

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
python skills/citation-check/scripts/check_refs.py refs.bib --abstracts --out citation_check
```

`.bib`, 한 줄에 하나씩 쓴 텍스트(APA·IEEE 등 어떤 양식이든), JSON을 읽습니다. 결과는 `citation_report.md`와 `citation_report.json`으로 저장됩니다.

**개인정보**: 외부로 보내는 것은 참고문헌의 제목, 저자, 연도, 식별자뿐입니다. 원고 본문은 보내지 않습니다.

## experiment-report: 실험 결과 정리

![point plot 예시](docs/images/accuracy_point.png)

- **숫자는 전부 스크립트가 계산합니다.** 보고서에 들어가는 모든 숫자는 `summary.json`에서 가져옵니다. 손으로 옮기다 생기는 오류를 막기 위해서입니다.
- **그래프는 AI가 직접 보고 고칩니다.** 한글 깨짐, 라벨 겹침, 범례 가림, 차이를 숨기는 막대그래프 등을 확인한 뒤에 넘깁니다.
- **보고서 문장도 확인합니다.** 보고서를 쓴 뒤 숫자와 "모든"·범위 같은 표현이 든 문장을 계산 결과와 대조하고 틀린 것은 고칩니다(기록은 `number_check.md`). 시간이 더 들기 때문에 기본은 켜짐이고, 빠른 초안만 원하면 생략할 수 있습니다. Opus 5로 3번 돌렸을 때 세 번 모두 수행했고 틀린 문장을 4~10건씩 고쳤습니다. 시간은 평균 344초(검증 없을 때 199초)였고, 별도 AI가 다시 확인해 보니 보고서마다 0~3건이 남아 있었습니다.
- **정직한 통계**를 씁니다. 다중비교에는 Holm 보정을 하고, 효과크기(Cohen's d)와 n이 작을 때의 경고를 함께 적습니다. 이상치(Grubbs 검정)는 조용히 지우지 않고 보고합니다.
- 한국어 엑셀 CSV(CP949)와 한글 라벨(맑은 고딕, 애플고딕, 나눔고딕, Noto Sans KR 자동 선택)을 지원합니다.

**직접 실행**

```bash
python skills/experiment-report/scripts/summarize.py results.csv --group method --compare baseline
python skills/experiment-report/scripts/plot.py results.csv --kind point --x method --y accuracy --hue dataset --out figs/accuracy.png
python skills/experiment-report/scripts/plot.py log.csv --kind line --x epoch --y val_loss --hue method
```

![line plot 예시](docs/images/val_loss.png)

---

## remember-prefs: 요구를 기억해 다른 세션에도 적용

대화 중에 "앞으로", "항상", "기억해"라고 하거나 **"하지 마", "쓰지 마", "금지"**라고 말하거나 같은 지적을 두 번 받으면, 그 요구를 한 가지씩 규칙으로 정리해 저장합니다.

- **금지는 따로 맨 위에**: `--never`로 저장한 금지 규칙은 파일 맨 위 "절대 하지 않는다" 구역에 적히고, 사용자가 이번 대화에서 직접 해제하기 전에는 어기지 않게 합니다.
- **범위를 고릅니다**: "이 폴더에서만"이면 프로젝트 범위(`./.claude/preferences.md`), "앞으로 모든 세션"이면 사용자 범위(`~/.claude/preferences.md`)입니다. 말하지 않으면 한 번 묻습니다. 같은 내용이 둘 다 있으면 프로젝트 규칙이 앞섭니다.
- **도구를 고릅니다**(`--targets`): `claude`(CLAUDE.md에 불러오기 한 줄), `agents`(AGENTS.md, Codex), `gemini`(GEMINI.md), `cursor`(.cursor/rules). ChatGPT·Grok 같은 앱은 `export`로 뽑은 문장을 맞춤 설정에 붙여 넣습니다.
- 규칙에는 번호(P001), 분류, 적용 범위, 예외, 날짜가 붙습니다. 저장 전에 기존 규칙과 겹치면 고치고, 부딪치면 사용자에게 묻습니다.
- 보기·고치기·지우기: `python scripts/prefs.py list|update|remove|sync|export`. 쓰기 전에 항상 `.bak` 백업을 남깁니다.

**시험 (Claude Code)**
- 폴더 범위: 스킬을 켠 세션에서 저장한 규칙을 **스킬 없이 연 새 세션**이 따랐고, 다른 폴더의 새 세션은 따르지 않았습니다.
- 모든 세션 범위: 사용자 범위에 규칙(굵은 글씨 금지, 끝에 표식)을 저장한 뒤 서로 다른 두 폴더에서 새 세션을 열었더니 Opus 5·Sonnet·Haiku 모두 두 폴더에서 규칙을 지켰습니다(금지한 굵은 글씨는 0개, 규칙 없이 같은 질문을 하면 6개). 해당 조건이 없는 질문에는 적용되지 않았습니다.
- 비슷한 스킬로 [claude-reflect](https://github.com/BayramAnnakov/claude-reflect)가 있습니다. 훅으로 수정 말투를 자동 포착하는 점과 검증 규모가 앞서고, remember-prefs는 금지 규칙·범위 선택·충돌 확인·수정/삭제 명령에 초점을 둡니다.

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

- citation-check: 책, 학위논문, 국내 학술지, 나온 지 얼마 안 된 논문은 DB에 없을 수 있어서 "찾을 수 없음"이 곧 가짜라는 뜻은 아닙니다. 주장 판정은 초록만 보기 때문에, 확신이 없으면 "판단 불가"로 둡니다. OpenAlex 키워드 검색은 API 키가 없으면 제한되므로 `OPENALEX_API_KEY` 환경변수를 설정하면 더 많이 찾습니다.
- experiment-report: 독립 표본 비교(Welch t-검정)만 제공합니다. 대응 표본, 비모수 검정, 혼합모형 등이 필요하면 별도 분석이 필요합니다.
- remember-prefs: 실제로 새 세션에서 적용되는 것은 Claude Code(Opus 5, Sonnet, Haiku)에서만 확인했습니다. `AGENTS.md`, `GEMINI.md`, `.cursor/rules`에 쓰는 위치는 각 도구의 문서를 따랐고 해당 도구에서는 아직 돌려 보지 못했습니다. 이미 열려 있는 세션에는 적용되지 않고, 새로 여는 세션부터 적용됩니다.

## 근거 자료

- Ansari (2026), [Failure mode taxonomy of 100 fabricated citations at NeurIPS 2025](https://arxiv.org/abs/2602.05930)
- Russinovich et al. (2026), [Phantom References](https://arxiv.org/abs/2607.00738)
- Rao et al. (2026), [Reference hallucinations in commercial LLMs and deep research agents](https://arxiv.org/abs/2604.03173)
- Walters & Wilder (2023), [Fabrication and errors in the bibliographic citations generated by ChatGPT](https://doi.org/10.1038/s41598-023-41032-5)
- Badalova & Mayr (2026), [Detecting hallucinated and suspicious citations: what current tools can and cannot do](https://arxiv.org/abs/2607.22693)

## English

Three free agent skills for research:

- **citation-check** verifies that references exist via Crossref, OpenAlex, arXiv and DataCite. It flags fabricated entries, wrong metadata, DOIs that point to a different paper, and placeholders, then judges from abstracts whether each source supports the sentence citing it. Use `--lang en` for English reports.
- **experiment-report** turns result CSV/XLSX files into descriptive statistics, Welch's t-tests with Holm correction and effect sizes, publication-style figures that the agent visually checks and fixes, and a short report where every number comes from the computed summary.
- **remember-prefs** turns standing requests made in conversation ("always answer tersely") into numbered rules with scope and exceptions, saves them to `preferences.md`, and has `CLAUDE.md` import that file so new sessions follow them. It can list, update and remove rules, and backs up before every write. Tested on Claude Code only.

Install with `/plugin marketplace add gwangmin5882-cloud/research-skills` (Claude Code) or `npx skills add gwangmin5882-cloud/research-skills`. Requires Python 3.8+, plus matplotlib for figures.

[`benchmark/`](benchmark/README.md) compares the same agent with and without the skills in one shared Python environment (3 runs each). Citation checking: no difference, since all runs scored 1.00. Experiment reports: 0.98 with the skill vs 0.88 without, mostly because of figure readability, in half the time.

## License

MIT
