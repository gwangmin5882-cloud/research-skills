#!/usr/bin/env python3
"""
check_tables.py - review the tables of a report against the computed summary.

  python check_tables.py report.md --summary experiment_report/d1/summary.json [--summary experiment_report/d2/summary.json ...]
  python check_tables.py report.md --summary-dir experiment_report          # every summary.json below that folder

For every Markdown table in the report it checks:
  NOT_IN_SUMMARY  a number in a table cell that no summary.json value rounds to (typo, value from another group,
                  or a number you computed yourself: explain it or remove it). Counts and seeds (small whole numbers) are skipped.
  DECIMALS        numbers in one column written with different numbers of decimals
  BAD_VALUE       nan / inf / None / #DIV in a cell
  DUPLICATE       two identical rows
  NO_CAPTION      (only with --require-captions) a table with no "Table N" / "표 N" caption line next to it
A threshold such as "< 0.001" is skipped. A cell such as "0.8211 ± 0.0206" or "[0.7955, 0.8467]" is split into its numbers; each is checked.
Percent values (82.1) are matched against fractions (0.821) too.

Standard library only. Exit code 0 = nothing found, 1 = findings, 2 = bad input. It reports; it never edits.
"""
import argparse
import glob
import json
import os
import re
import sys

NUM = re.compile(r"[-+]?\d+(?:\.\d+)?(?:[eE][-+]?\d+)?")


def flatten(obj, out):
    if isinstance(obj, dict):
        for v in obj.values():
            flatten(v, out)
    elif isinstance(obj, list):
        for v in obj:
            flatten(v, out)
    elif isinstance(obj, (int, float)) and not isinstance(obj, bool):
        out.append(float(obj))


def decimals(txt):
    return len(txt.split(".")[1]) if "." in txt and "e" not in txt.lower() else 0


def matches(txt, values):
    d = decimals(txt)
    x = float(txt)
    tol = 0.5 * 10 ** (-d) + 1e-9
    for v in values:
        if abs(v - x) <= tol or abs(v * 100 - x) <= tol or abs(abs(v) - abs(x)) <= tol:
            return True
    return False


def read(path):
    for enc in ("utf-8-sig", "cp949"):
        try:
            with open(path, encoding=enc) as fh:
                return fh.read()
        except UnicodeDecodeError:
            continue
    raise SystemExit("cannot read " + path)


def parse_tables(text):
    lines = text.splitlines()
    tables, i = [], 0
    while i < len(lines):
        if lines[i].lstrip().startswith("|") and i + 1 < len(lines) and re.match(r"^\s*\|?\s*:?-{2,}", lines[i + 1].lstrip().lstrip("|")):
            start = i
            header = [c.strip() for c in lines[i].strip().strip("|").split("|")]
            i += 2
            rows = []
            while i < len(lines) and lines[i].lstrip().startswith("|"):
                rows.append([c.strip() for c in lines[i].strip().strip("|").split("|")])
                i += 1
            tables.append({"start": start + 1, "header": header, "rows": rows, "lines": lines})
        else:
            i += 1
    return tables


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("report")
    ap.add_argument("--summary", action="append", default=[], help="summary.json (repeatable)")
    ap.add_argument("--summary-dir", help="folder; every summary.json below it is used")
    ap.add_argument("--require-captions", action="store_true", help="also require a Table N / 표 N caption next to every table")
    args = ap.parse_args()

    paths = list(args.summary)
    if args.summary_dir:
        paths += glob.glob(os.path.join(args.summary_dir, "**", "summary.json"), recursive=True)
    values = []
    for p in paths:
        try:
            with open(p, encoding="utf-8") as fh:
                flatten(json.load(fh), values)
        except Exception as e:
            print(f"cannot read {p}: {e}", file=sys.stderr)
            sys.exit(2)
    values = sorted(set(values))
    if not paths:
        print("TABLE: no summary.json given: only format checks are done", file=sys.stderr)

    text = read(args.report)
    tables = parse_tables(text)
    findings = 0
    checked = 0

    def report(kind, tnum, msg):
        nonlocal findings
        findings += 1
        print(f"TABLE: {kind} table {tnum}: {msg}")

    for ti, t in enumerate(tables, 1):
        header, rows = t["header"], t["rows"]
        ncol = len(header)
        # caption advice
        lines, start = t["lines"], t["start"] - 1
        above = " ".join(lines[max(0, start - 2): start])
        below_idx = start + 2 + len(rows)
        below = " ".join(lines[below_idx: below_idx + 2])
        if args.require_captions and not re.search(r"(Table|Tab\.|표)\s*\d+", above + " " + below, re.I):
            report("NO_CAPTION", ti, f"no 'Table N' / '표 N' caption next to the table starting with '{header[0]}'")
        # duplicates
        seen = set()
        for r in rows:
            key = tuple(r)
            if key in seen:
                report("DUPLICATE", ti, f"row '{r[0] if r else ''}' appears twice with identical cells")
            seen.add(key)
        # per-column decimals and per-cell checks
        for ci in range(ncol):
            repeated = len({r[0] for r in rows if r}) < len(rows)   # e.g. a comparison table with one row per metric and group
            col_decs = {}
            for r in rows:
                if ci >= len(r):
                    continue
                cell = r[ci].replace("**", "").replace("*", "").replace("\\", "")
                if re.search(r"\b(nan|inf|none|#div)\b", cell, re.I):
                    report("BAD_VALUE", ti, f"'{r[ci]}' in column '{header[ci]}' row '{r[0]}'")
                    continue
                cell = re.sub(r"[<>≤≥]\s*[-+]?\d+(?:\.\d+)?(?:[eE][-+]?\d+)?", "", cell)  # thresholds such as p < 0.001 are not values
                nums = NUM.findall(cell)
                if not nums:
                    continue
                if ci > 0 or len(nums) > 0:
                    first = nums[0]
                    if "." in first:
                        col_decs.setdefault((r[0] if repeated and ci > 0 else None, decimals(first)), []).append(r[0] if r else "")
                for n in nums:
                    checked += 1
                    if "." not in n and abs(float(n)) <= 1000 and "e" not in n.lower():
                        continue  # counts, seeds, row numbers
                    if values and not matches(n, values):
                        report("NOT_IN_SUMMARY", ti, f"{n} (column '{header[ci]}', row '{r[0] if r else ''}') is not a value of the summary files")
            by_scope = {}
            for (scope, d), v in col_decs.items():
                by_scope.setdefault(scope, {})[d] = v
            for scope, dmap in by_scope.items():
                if len(dmap) > 1 and ci > 0:
                    detail = ", ".join(f"{d} decimals in {', '.join(v[:2])}" for d, v in sorted(dmap.items()))
                    report("DECIMALS", ti, f"column '{header[ci]}' mixes decimals" + (f" for '{scope}'" if scope else "") + f": {detail}")

    print(f"TABLE: checked {checked} numbers in {len(tables)} table(s) against {len(values)} summary values from {len(paths)} file(s)")
    if findings == 0:
        print("TABLE: nothing found (this does not prove the table is meaningful; read it)")
    sys.exit(1 if findings else 0)


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    main()
