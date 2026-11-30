#!/usr/bin/env python3
"""
make_table.py - a paper-style results table straight from summary.json (no number is typed by hand).

  python make_table.py experiment_report/d1/summary.json --metrics accuracy,f1 --higher accuracy,f1 --format md
  python make_table.py summary.json --metrics latency_ms --lower latency_ms --stat ci95 --format latex --out table1.tex
  python make_table.py summary.json --metrics accuracy --compare            # adds the comparison table (difference, 95% CI, p_holm, d)

Rows = groups, columns = n and one column per metric, each cell "mean ± SD" (or "mean [95% CI]" with --stat ci95)
rounded as in summary.md (one consistent number of decimals per metric). The best group of a metric is bold:
name the metrics where higher is better with --higher and where lower is better with --lower (no bold otherwise).
Formats: md (Markdown), latex (booktabs), csv. --caption adds a "Table N." line (md) or \\caption (latex).
Standard library only. It reads summary.json files written by auto-result-report/summarize.py.
"""
import argparse
import csv
import io
import json
import sys


def fmt(x, d):
    return f"{x:.{d}f}" if isinstance(x, (int, float)) else "-"


def fmt_p(p):
    if p is None:
        return "-"
    return "< 0.001" if p < 0.001 else f"{p:.3f}"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("summary")
    ap.add_argument("--metrics", help="comma-separated metrics (default: all in the summary)")
    ap.add_argument("--higher", default="", help="metrics where higher is better (best is bold)")
    ap.add_argument("--lower", default="", help="metrics where lower is better (best is bold)")
    ap.add_argument("--stat", choices=["sd", "ci95"], default="sd", help="spread shown after the mean (default sd)")
    ap.add_argument("--format", choices=["md", "latex", "csv"], default="md")
    ap.add_argument("--compare", action="store_true", help="also write the comparison table")
    ap.add_argument("--caption", default="")
    ap.add_argument("--units", default="", help='unit per metric, e.g. "latency_ms=ms,accuracy=%%"; shown in the column header')
    ap.add_argument("--out")
    args = ap.parse_args()

    with open(args.summary, encoding="utf-8") as fh:
        S = json.load(fh)
    metrics = [m.strip() for m in args.metrics.split(",")] if args.metrics else S["metrics"]
    for m in metrics:
        if m not in S["stats"]:
            sys.exit(f"metric '{m}' not in the summary. Available: {', '.join(S['metrics'])}")
    higher = {m.strip() for m in args.higher.split(",") if m.strip()}
    lower = {m.strip() for m in args.lower.split(",") if m.strip()}
    units = dict(u.split("=", 1) for u in args.units.split(",") if "=" in u)
    groups = S["groups"]
    dec = S["decimals"]

    # best group per metric
    best = {}
    for m in metrics:
        vals = {g: S["stats"][m][g].get("mean") for g in groups if S["stats"][m][g].get("n", 0) > 0 and S["stats"][m][g].get("mean") is not None}
        if vals and (m in higher or m in lower):
            best[m] = (max if m in higher else min)(vals, key=vals.get)

    def cell(m, g):
        d = S["stats"][m][g]
        if d.get("n", 0) == 0:
            return "-"
        k = dec[m]
        if args.stat == "ci95" and "ci95" in d:
            return f"{fmt(d['mean'], k)} [{fmt(d['ci95'][0], k)}, {fmt(d['ci95'][1], k)}]"
        return f"{fmt(d['mean'], k)} ± {fmt(d.get('sd'), k)}"

    header = ["Group", "n"] + [m + (f" ({units[m]})" if m in units else "") + (" ↑" if m in higher else " ↓" if m in lower else "") for m in metrics]
    rows = []
    for g in groups:
        n = max(S["stats"][m][g].get("n", 0) for m in metrics)
        ns = {S["stats"][m][g].get("n", 0) for m in metrics}
        rows.append([g, str(n) if len(ns) == 1 else "/".join(str(x) for x in sorted(ns))] + [(m, g) for m in metrics])

    comp_rows = []
    if args.compare:
        for m in metrics:
            for c in S.get("comparisons", {}).get(m, []):
                if c.get("t") is None:
                    continue
                k = dec[m]
                comp_rows.append([m, f"{c['group']} − {c['reference']}", f"{fmt(c['mean_diff'], k)} [{fmt(c['ci95_diff'][0], k)}, {fmt(c['ci95_diff'][1], k)}]",
                                  fmt_p(c.get("p_holm")), "-" if c.get("cohen_d") is None else f"{c['cohen_d']:.2f}"])
    comp_header = ["Metric", "Comparison", "Difference [95% CI]", "p (Holm)", "Cohen's d"]

    out = io.StringIO()

    def bold(text, fmtname):
        return f"**{text}**" if fmtname == "md" else (f"\\textbf{{{text}}}" if fmtname == "latex" else text)

    def render(hdr, body, fmtname, label):
        text_rows = []
        for r in body:
            cells = []
            for x in r:
                if isinstance(x, tuple):
                    m, g = x
                    t = cell(m, g)
                    cells.append(bold(t, fmtname) if best.get(m) == g else t)
                else:
                    cells.append(x)
            text_rows.append(cells)
        if fmtname == "csv":
            w = csv.writer(out, lineterminator="\n")
            w.writerow(hdr)
            w.writerows(text_rows)
        elif fmtname == "md":
            if args.caption and label == 1:
                out.write(f"Table 1. {args.caption}\n\n")
            out.write("| " + " | ".join(hdr) + " |\n|" + "|".join(["---"] * len(hdr)) + "|\n")
            for r in text_rows:
                out.write("| " + " | ".join(r) + " |\n")
        else:
            esc = lambda t: t.replace("%", "\\%").replace("_", "\\_").replace("±", "$\\pm$").replace("−", "$-$").replace("↑", "$\\uparrow$").replace("↓", "$\\downarrow$")  # noqa: E731
            out.write("\\begin{table}[t]\n\\centering\n")
            if args.caption and label == 1:
                out.write(f"\\caption{{{esc(args.caption)}}}\n")
            out.write("\\begin{tabular}{l" + "c" * (len(hdr) - 1) + "}\n\\toprule\n")
            out.write(" & ".join(esc(h) for h in hdr) + " \\\\\n\\midrule\n")
            for r in text_rows:
                out.write(" & ".join(esc(c) if not c.startswith("\\textbf") else "\\textbf{" + esc(c[8:-1]) + "}" for c in r) + " \\\\\n")
            out.write("\\bottomrule\n\\end{tabular}\n\\end{table}\n")
        out.write("\n")

    render(header, rows, args.format, 1)
    if comp_rows:
        render(comp_header, comp_rows, args.format, 2)
    text = out.getvalue().rstrip("\n") + "\n"
    if args.out:
        with open(args.out, "w", encoding="utf-8") as fh:
            fh.write(text)
        print(f"Wrote {args.out}")
    else:
        sys.stdout.write(text)
    if len({S['stats'][m][g].get('n', 0) for m in metrics for g in groups}) > 1:
        print("NOTE: groups have different n (missing values); the n column shows them", file=sys.stderr)


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    main()
