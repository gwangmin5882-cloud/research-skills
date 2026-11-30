---
name: auto-result-report
description: 실험 결과 CSV/TSV/엑셀(여러 seed, 조건, 지표, 학습 로그)을 통계 요약, 그래프, 보고서로 정리하고, 결과의 그림과 표를 검수할 때 반드시 이 스킬을 쓴다. "실험 결과 정리", "표랑 그래프", "seed별 평균", "baseline 비교", "학습 곡선", "그림 검수", "표 검수", "그림 글자 겹쳤어", "PDF에서 겹친 곳", "논문 그림", "summarize my results.csv"에 해당한다. Turns raw experiment results into computed statistics (mean, SD, 95% CI, Welch t-test with Holm correction), figures and a report whose every number comes from the computed summary and is checked sentence by sentence, then reviews the figures (overlapping or clipped text, too-small text, fonts, resolution, in the PDF) and the tables (every value traced to the summary files, consistent decimals) before delivery.
license: MIT
compatibility: Python 3.8+; matplotlib for figures; openpyxl only for .xlsx input.
---

# Experiment report

Researchers lose hours turning result logs into tables and figures, and that hand work is where errors creep in: a mistyped mean, a figure whose error bars mean nothing stated, a bar chart that hides a real difference, a crashed run silently averaged in. This skill does the mechanical part with scripts, so every number is computed rather than typed. You handle the parts that need judgment: which comparison matters, which figure answers it, whether the figure actually reads well, and what can honestly be claimed.

Scripts live in the `scripts/` folder next to this SKILL.md. In the commands below, `${CLAUDE_SKILL_DIR}` stands for this skill's folder (Claude Code fills it in). In any other agent (Codex, Gemini CLI, Cursor, ...) replace it with the real path of the folder that holds this SKILL.md. Use whichever Python is installed (`python3`, `python`, or `py -3`). Everything runs locally, and no data leaves the machine.

If you cannot run scripts at all (a chat app without code execution), do not invent statistics. Ask the user to run the three scripts and paste the printed output, or compute the numbers only if you have a code tool, and say which it was.

## Step 1: Look at the data first

```bash
python "${CLAUDE_SKILL_DIR}/scripts/summarize.py" results.csv --out experiment_report/profile
```

Without `--group` or `--metrics` this only profiles the table: columns, types, missing values, examples. It computes no statistics. CSV encodings common in Korean Excel exports (UTF-8 with BOM, CP949) are handled. Use `--sheet` to pick an Excel sheet.

From the profile, work out:
- **Condition columns**: what was varied, e.g. `method`, `model`, `dataset`.
- **Repeat columns**: what was repeated, e.g. `seed`, `fold`, `run`. These are not metrics. The script skips columns with ID-like names automatically and says so.
- **Metrics**: what was measured, and for each, whether higher or lower is better.
- **The baseline**, if there is one.

Ask the user only what you cannot infer, for example which metric is primary, or which group is the baseline when none is named "baseline". One short question beats a wrong report.

## Step 2: Compute the statistics

```bash
python "${CLAUDE_SKILL_DIR}/scripts/summarize.py" results.csv --group method --compare baseline --out experiment_report/all
```

- `--group` takes one or more comma-separated condition columns. Every combination becomes a group.
- `--compare REF` runs Welch's t-test of each group against REF, with a 95% CI of the difference and Cohen's d. `--pair "A:B"` (repeatable) adds other comparisons, e.g. between two proposed variants. All comparisons of one metric in one run are Holm-corrected together.
- `--filter dataset=A` restricts rows. Run once per dataset when results should not be pooled across datasets.
- `--exclude-rows 15` drops specific runs by their spreadsheet row number (header = row 1), for a with/without-outlier comparison.
- `--metrics a,b` picks metrics explicitly.
- **Learning curves:** to compare the end of training, filter to the last epoch (`--filter epoch=20 --metrics val_loss`). If the user cares about the best epoch instead, say which one you used.
- **Use a separate `--out` folder for every run** (`experiment_report/A`, `experiment_report/B`, `experiment_report/A_no_outlier`). The same folder would overwrite the previous `summary.json`.

Each run writes `summary.json` (every number, at full precision) and `summary.md` (the same as tables, one consistent rounding per metric). **The `summary.json` files are the only source for numbers in the report.** Copying beats recomputing: mental arithmetic and re-rounding are exactly how errors enter a hand-written report. Use the rounding shown in `summary.md`. If you need a number the script did not produce, compute it with code and say how.

Read the `notes` in the output and take each one seriously:
- *Missing values* were excluded. The note gives the row numbers; say how many, and where.
- *n < 3* means the CI and test are unreliable. Say so instead of reporting a p-value as if it meant something.
- *Possible outlier (Grubbs test)* is often a crashed or mis-logged run. Do not delete it silently. Report it, look at that row, and if excluding it is justified, re-run with `--exclude-rows` and show results both with and without it.
- *Very large Cohen's d* usually means a tiny SD. Lead with the raw difference and its CI.
- Tests from separate runs (e.g. per dataset) are not corrected together. If you make many tests overall, say so, or Holm-correct them all with `tableio.holm`.

## Step 3: Make the figures

```bash
python "${CLAUDE_SKILL_DIR}/scripts/plot.py" results.csv --kind point --x method --y accuracy --hue dataset --out experiment_report/figs/accuracy.png
```

Pick the kind that answers the question:

| Question | Kind | Notes |
|---|---|---|
| Which condition is best (final results)? | `point` or `bar` | `bar` must start at 0, so it hides small differences. The script prints a HINT when that happens; switch to `point`. |
| How spread out are the runs? | `box` | Shows every run as a dot. Good for timing and latency. |
| How does a metric evolve (epochs, steps, data size)? | `line` | Mean line with an error band across repeats. |
| Is there a trade-off between two metrics? | `scatter` | e.g. accuracy vs training time, coloured by method |

Other options: `--error ci95|sd|sem|none` (default 95% CI), `--order` to control group order (put the baseline first), `--ylabel` to add units (comma-separated, one per metric), `--xlabel`, `--rotate`, `--legend inside|outside|none`, `--filter`, `--exclude-rows`, `--logy`, `--ylim`. Several metrics in `--y` become side-by-side panels.

Each figure gets a small caption line ("error bars: 95% CI; n = 5 per group") and a sidecar `.json` with the same facts. Use them in the report caption.

## Step 4: Look at every figure before you show it

Open each PNG with your image-viewing ability and actually look. A script that runs without errors can still produce a figure that misleads or is unreadable, and only looking catches it. Check:

- Text renders properly. Korean labels shown as □□□ mean a missing font; the script picks Malgun Gothic, AppleGothic, NanumGothic or Noto Sans KR when installed.
- Tick labels do not overlap or get cut off. If they do, use `--rotate 30`, shorter group names, or `--width`.
- The legend does not cover data. If it does, use `--legend outside`.
- Axis labels say what is plotted, with units.
- The y axis does not exaggerate or hide differences. Bars must start at 0; if that hides everything, switch to `point`.
- Group order makes sense, with the baseline first.
- The figure matches the numbers in `summary.json`, for example which group is highest.

Fix with flags and re-render. Two or three rounds is normal. In the report, mention anything you changed for honesty reasons, such as switching from bars to points.

**The script also checks the layout itself.** After drawing, `plot.py` prints `CHECK:` lines: overlapping tick labels (with the two names that collide) and text that falls outside the figure. Treat every `CHECK:` finding like something you saw: fix it and re-render until the line says nothing was found. This works for any model, including ones that cannot look at images.

**If you cannot look at images** (a text-only model, or a chat app that cannot open the PNG): rely on the `CHECK:` lines and the `HINT:` lines, keep group names short (about 12 characters), use `--legend outside` when there is a `--hue`, and prefer `point` over `bar` when differences are small. Then tell the user plainly that you did not see the figures, and ask them to open the PNGs and report anything that looks wrong. Do not claim a figure "looks fine".

## Step 5: Write the report

Write `experiment_report/report.md` following `references/report-template.md`. Write in the user's language. Principles:

- **Every number comes from a `summary.json`**, with the same rounding as its `summary.md`. When there are several runs, make clear which subset each number is from (e.g. dataset A, without row 15).
- **Separate what the data shows from what it might mean.** "Method B's mean accuracy was 0.0287 higher (95% CI 0.0152–0.0421)" is a result. "B's augmentation probably helps generalization" is an interpretation; label it as such.
- **Significance claims need the corrected p-value and an effect size.** With several comparisons, use `p_holm`. With n of 3 to 5 seeds, prefer CIs and effect sizes over p-values, and say that n is small.
- **Report what didn't work and what's odd** (outliers, missing runs, a condition that got worse). That is where the user learns something.
- Keep it short. A results section, not a paper.

## Paper-ready output (when the user says the result goes into a paper)

If the user wants something to paste into a paper or thesis ("논문에 넣을", "paper figure", "Results 문장"), deliver exactly these three things on top of the normal files, and keep each short:

1. **The test and why, in one line.** Take it from `test_rationale` in `summary.json` (also in `summary.md` under "Why this test"). Say it in the user's language and in one sentence, for example: which test, why that one fits these data, and what its limit is. Do not name a test the script did not run.
2. **One figure.** Pick the single figure that answers the main question and render it with `--paper` (journal single-column width, 300 dpi, small text, no title; use `--paper double` for a two-column-wide figure). Put the explanation in the caption, not in the figure: what the error bars are, n per group. Look at it like any other figure (Step 4) and run Step 7 on it.
3. **Two result sentences in paper style.** Past tense, the difference with its 95% CI and the corrected p or effect size, no "significantly" without a corrected p. Every number copied from `summary.json` with the rounding of `summary.md`. Then run Step 6 on these two sentences before handing them over.

Do not write the discussion or claim a mechanism; say what the data show, and leave the interpretation to the user.

## Step 6: Check every number and claim in the report, then fix it

Do this after writing `report.md` and before telling the user it is done. It costs extra time and tokens (about 1.7 times the time in our test), so it is on by default but optional: if the user says they only want a quick draft or do not want the check, skip it and say in the hand-over that the sentences were not verified. A table copied from `summary.md` is usually right. The sentences you wrote around it are where errors enter: a value taken from another group or dataset, a rounding that differs from the table, "all methods are 3-4 points lower" when one of them is 6 points lower. A script cannot judge these, so you read and check them yourself.

Go through `report.md` sentence by sentence. For every sentence that contains a number, or a word that stands for numbers ("all", "every", "both", "always", "mostly", "higher", "lower", "no difference", "about N times", a range such as "3-4 points", an ordering such as "A > B > C"), find where it comes from in a `summary.json` and check:

1. **Same subject.** The value belongs to the group, dataset, metric and subset (for example "without row 15") that the sentence names. Taking the right number from the wrong group is the most common error.
2. **Same rounding and unit.** It matches `summary.md`. Absolute difference (0.03) versus percentage points versus relative percent is stated correctly.
3. **Generalizations hold in every case.** For "all", "both", "every" or a range, write out the value for each case it covers and confirm all of them fit. If one does not, name it or narrow the claim.
4. **Direction and order are right,** and a difference whose 95% CI includes 0 is not described as an improvement.
5. **Significance wording matches** the corrected p-value, CI and n you report.
6. **Text, table and figure caption agree** with each other.

Write the result to `experiment_report/number_check.md`: one line per checked sentence with the source (file and key) and `ok` or `fixed`. Correct every wrong sentence in `report.md` and re-check the lines you changed. If a number has no source, compute it with code and say how, or remove it. Do not report a claim as checked unless you opened the source value.

In the hand-over, say how many sentences you checked and how many you fixed.

## Step 7: Review the figures and the tables

Run this on everything that goes to the user, and always when the result goes into a paper. A figure that looks fine on screen can have text on top of text, labels cut off at the edge, or text that becomes unreadable at the column width of the paper. A table can carry a value that is not in the computed summary. Both are found by calculation, so this works for models that cannot look at images too.

**Figures.** Save the figure as a vector PDF (`--out fig.pdf`; add `--paper` for a single-column paper figure), then:

```bash
python "${CLAUDE_SKILL_DIR}/scripts/check_pdf_layout.py" fig.pdf --target-width-mm 85 --annotate check/fig
```

It prints `CHECK:` lines: `OVERLAP` (text on text), `EDGE` (clipped at the page edge), `SMALL` (below `--min-pt`, default 6 pt, after scaling to the target width), `FONT` (Type 3 or not embedded), `IMAGE` (low resolution), `WIDTH`. `--annotate` writes a PNG with each finding boxed in red. Fix (shorter or rotated labels, `layout="constrained"`, size, position) and run again until it says nothing was found. Use `--pages` and no `--target-width-mm` for a finished paper PDF: text of the body that runs into a figure label is reported as `OVERLAP` too. It needs PyMuPDF (`pip install pymupdf`); if it cannot be installed, use the manual checklist in `references/figure-rules.md` and say that the check was done by eye.

For a figure that is not a plot of the data (pipeline, set-up, concept diagram) draw it with `scripts/lab_style.py` (`lab_style.figure("single")`, then `lab_style.save(fig, "name")`): lab font, size at the final width, colour-blind safe palette, TrueType fonts, and it saves a PDF plus a 300 dpi PNG. The rules are in `references/figure-rules.md`. If the lab has a `lab-profile.md` (template: `references/lab-profile.template.md`), read its figure section first: column widths, fonts, palette.

**Tables.** Check the report's tables against the computed summaries:

```bash
python "${CLAUDE_SKILL_DIR}/scripts/check_tables.py experiment_report/report.md --summary-dir experiment_report
```

`NOT_IN_SUMMARY` is a number in a table that no `summary.json` value rounds to (a typo, a value from another group, or something you computed yourself: explain it in the report or remove it), `DECIMALS` is a column with mixed decimals, `BAD_VALUE` is nan or inf, `DUPLICATE` is an identical row twice. Fix every finding, or say why it is fine, and run it again.

Report in the hand-over: how many figure and table problems were found and fixed, and that the figures were checked by calculation (and, if you could see them, by eye).

## Step 8: Hand over

In chat, give the 2–4 key findings in plain sentences and the paths to `report.md`, `summary.md` and the figures. Mention any judgment calls (outliers, which dataset was pooled) so the user can disagree.
