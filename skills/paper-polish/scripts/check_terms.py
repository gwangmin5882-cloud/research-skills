#!/usr/bin/env python3
"""
check_terms.py - does the revised text follow the lab glossary?

  python check_terms.py revised.txt --glossary lab-profile.md        # reads the glossary table of the lab profile
  python check_terms.py revised.txt --glossary lab-glossary.csv      # columns: use,avoid,korean

Flags every "avoid" wording that appears in the text and names the preferred term. Case-insensitive, whole words.
Standard library only. Exit code 1 if anything is found, 2 if the glossary has no rows. It reports; it does not edit.
"""
import argparse
import csv
import re
import sys


def read(path):
    for enc in ("utf-8-sig", "cp949"):
        try:
            with open(path, encoding=enc) as fh:
                return fh.read()
        except UnicodeDecodeError:
            continue
    raise SystemExit("cannot read " + path)


def load_glossary(path):
    text = read(path)
    rows = []
    if path.lower().endswith(".csv"):
        for r in csv.DictReader(text.splitlines()):
            rows.append(((r.get("use") or "").strip(), (r.get("avoid") or "").strip(), (r.get("korean") or "").strip()))
    else:
        in_table = False
        for line in text.splitlines():
            if not line.startswith("|"):
                in_table = False
                continue
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if re.match(r"^:?-{2,}", cells[0]):
                in_table = True
                continue
            if in_table and len(cells) >= 2:
                rows.append((cells[0], cells[1], cells[2] if len(cells) > 2 else ""))
    out = []
    for use, avoid, ko in rows:
        if not use or not avoid:
            continue
        for a in re.split(r"\s*[,;]\s*", avoid):
            a = a.strip()
            if a:
                out.append((use, a, ko))
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("text")
    ap.add_argument("--glossary", required=True)
    args = ap.parse_args()
    terms = load_glossary(args.glossary)
    if not terms:
        print("no glossary rows found; check the file format", file=sys.stderr)
        sys.exit(2)
    text = read(args.text)
    n = 0
    for use, avoid, ko in terms:
        for m in re.finditer(r"(?<![\w-])" + re.escape(avoid) + r"(?![\w-])", text, flags=re.I):
            line = text.count("\n", 0, m.start()) + 1
            n += 1
            print("TERM line %d: '%s' -> use '%s'%s" % (line, m.group(0), use, " (" + ko + ")" if ko else ""))
    print("%d glossary issue(s) in %d watched wording(s)" % (n, len(terms)))
    sys.exit(1 if n else 0)


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    main()
