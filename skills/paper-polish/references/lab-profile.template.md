# Lab profile (연구실 설정)

Copy this file to `lab-profile.md` in the project root (or `~/.paper-lab/lab-profile.md` for all projects) and fill it in once.
The paper-polish and auto-result-report skills read it before they edit anything. Lines you leave empty fall back to the defaults.

## 1. Field and venues
- Field: <!-- ai-data | engineering-manufacturing | both -->
- Target venues (the next paper): <!-- e.g. a conference, an Elsevier / IEEE / ASME / Nature-family journal -->
- Author guide checked on: <!-- date; the widths and limits below come from it -->

## 2. English conventions
- Spelling: US <!-- or UK -->
- First person: "we" is fine <!-- or: avoid "we" in Methods -->
- Tense: Methods and Results in the past tense; established facts in the present tense
- Number format: decimal point, thousands separator "," from 10,000 up, space before a unit (5 mm), no space before % (95%)
- Units: SI; allowed non-SI units: min, h, rpm, °C, % <!-- add: bar, psi, GFLOPs ... -->
- Statistics: report n, 95% CI or SD, exact p when available, effect size; write "percentage points" for differences of percentages

## 3. Abbreviations and terms (glossary)
Preferred term first, wording to avoid second, Korean third. Keep to one term per concept. Separate several "avoid" wordings with commas.

| Use | Avoid | 한국어 |
|---|---|---|
| tool path | toolpath, cutter path | 공구 경로 |
| surface roughness (Ra) | roughness value, surface rough | 표면 거칠기 |
| standard deviation (SD) | stdev, std. | 표준편차 |
| baseline | base model, previous model | 기준모델 |
| proposed method | our algorithm, new method | 제안 기법 |
| random seed | seed number | 시드 |

(The same table can live in `lab-glossary.csv` with the columns `use,avoid,korean`; `check_terms.py` reads either.)

## 4. Figure conventions
- Column widths (check the author guide): single column 85 mm, double column 175 mm
- Font: Arial / Helvetica (fallback DejaVu Sans); size at final width: 7 pt text, 6 pt minimum, panel labels 8 pt bold
- Palette: Okabe-Ito (colour-blind safe): #000000 #E69F00 #56B4E9 #009E73 #F0E442 #0072B2 #D55E00 #CC79A7
- Panel labels: a, b, c in bold lowercase at the top left
- Axis labels: quantity (unit), e.g. "Force (N)"; no title inside the figure, the caption carries it
- Output: vector PDF (fonts embedded, TrueType) plus a 300 dpi PNG for the draft

## 5. Our recurring weak points (add what the advisor keeps correcting)
- <!-- e.g. "uses 'significantly' without a p-value" -->
- <!-- e.g. "writes 3~5 mm instead of 3–5 mm" -->
