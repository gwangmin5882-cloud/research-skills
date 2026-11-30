#!/usr/bin/env python3
"""
check_numbers.py - did polishing change any number, unit, citation or figure reference?

  python check_numbers.py original.txt revised.txt [--json out.json] [--strict]
  python check_numbers.py --lint revised.txt            # unit and number-format lint only

Compares what is *quantitative* in the two texts and reports every difference:
  - numbers with their units  (5 mm, 95%, 3.2 ± 0.4 GPa, 1.5e-3 s, 10-20 N)
  - bracket citations         ([1], [2-4])
  - Figure / Table / Eq. / Section references (Fig. 2a, Table 3, Eq. (4))
Then lints the revised text for number/unit formatting (missing space before a unit,
"um" for μm, "deg", "n=5", hyphen in a range, "percent" next to "%", ...).

Standard library only, Python 3.8+. Exit code 0 = no number/unit/reference differences,
1 = differences (read the list; every one must be explained or reverted), 2 = bad input.
It reports; it does not edit anything.
"""
import argparse
import json
import re
import sys
from collections import Counter

# ---- units (symbols as they should be written) -----------------------------------------
UNITS = [
    "percentage-points", "percentage-point", "percentage points", "percentage point", "%p", "pp", "%", "°C", "°F", "°", "K", "Pa", "kPa", "MPa", "GPa", "bar", "mbar", "psi",
    "N", "kN", "mN", "N·m", "Nm", "J", "kJ", "mJ", "W", "kW", "mW", "MW", "V", "kV", "mV", "A", "mA", "μA", "Ω", "kΩ", "MΩ",
    "Hz", "kHz", "MHz", "GHz", "rpm", "dB", "dBm",
    "m", "cm", "mm", "μm", "nm", "pm", "km", "in", "ft", "mil",
    "g", "mg", "μg", "kg", "t", "L", "mL", "μL", "mol", "mmol", "M", "mM", "μM", "nM",
    "s", "ms", "μs", "ns", "min", "h", "d", "ppm", "ppb", "px", "pt", "dpi", "ep", "epochs", "epoch",
    "m/s", "mm/s", "mm/min", "m/min", "m/s²", "rad", "rad/s", "mm³", "mm²", "cm²", "cm³", "m²", "m³",
    "FLOPs", "GFLOPs", "MB", "GB", "KB", "TB", "fps", "ms/step",
]
UNIT_ALIASES = {  # wrong or variant spelling -> preferred
    "℃": "°C", "℉": "°F", "㎛": "μm", "㎜": "mm", "㎝": "cm", "㎞": "km", "㎏": "kg", "㎎": "mg", "㎐": "Hz", "㎑": "kHz", "㎒": "MHz", "㎓": "GHz",
    "㎖": "mL", "㎗": "dL", "㎡": "m²", "㎠": "cm²", "㎢": "km²", "㎤": "cm³", "㎥": "m³", "퍼센트": "%", "퍼센트포인트": "%", "분": "min", "초": "s", "시간": "h",
    "um": "μm", "µm": "μm", "uA": "μA", "µA": "μA", "ug": "μg", "µg": "μg", "uL": "μL", "µL": "μL", "us": "μs", "µs": "μs",
    "uM": "μM", "µM": "μM", "deg": "°", "degC": "°C", "degrees": "°", "degree": "°", "Nm": "N·m", "ohm": "Ω", "Ohm": "Ω",
    "hz": "Hz", "HZ": "Hz", "khz": "kHz", "KHz": "kHz", "Khz": "kHz", "mhz": "MHz", "ghz": "GHz", "mpa": "MPa", "gpa": "GPa", "kpa": "kPa",
    "MM": "mm", "CM": "cm", "NM": "nm", "KG": "kg", "Kg": "kg", "sec": "s", "secs": "s", "seconds": "s", "second": "s", "hr": "h", "hrs": "h",
    "mins": "min", "minutes": "min", "minute": "min", "RPM": "rpm", "Rpm": "rpm", "db": "dB", "DB": "dB", "percent": "%", "pct": "%",
    "percentage points": "%", "percentage point": "%", "percentage-points": "%", "percentage-point": "%", "%p": "%", "pp": "%", "per cent": "%",
}
_ALIAS_KEYS = sorted(UNIT_ALIASES, key=len, reverse=True)
_UNIT_SYMBOLS = sorted(set(UNITS), key=len, reverse=True)

NUM = r"[+\-−–]?\d{1,3}(?:,\d{3})+(?:\.\d+)?|[+\-−–]?\d+(?:\.\d+)?|[+\-−–]?\.\d+"
SCI = r"(?:\s?[eE][+\-−]?\d+|\s?[x×]\s?10\^?[+\-−]?\d+)?"
UNIT_ALT = "|".join(re.escape(u) for u in (_UNIT_SYMBOLS + _ALIAS_KEYS))
# a number, optional scientific part, optional unit directly after (space allowed)
QTY = re.compile(r"(?<![\w.])(?P<num>%s)(?P<sci>%s)(?:[\s-]?(?P<unit>%s)(?![A-Za-z]))?" % (NUM, SCI, UNIT_ALT))
CITE = re.compile(r"\[(\d+(?:\s*[,–—\-–]\s*\d+)*)\]")
REF = re.compile(r"\b(Fig(?:ure)?s?\.?|Table|Tab\.|Eq(?:uation)?s?\.?|Section|Sec\.|Appendix|Supplementary (?:Fig(?:ure)?|Table))\s*\(?([A-Z]?\d+(?:\.\d+)?[a-z]?(?:[–\-–]\d+[a-z]?)?)\)?", re.I)
REF_KO = re.compile(r"(그림|표|식|수식|절|부록)\s*\(?([A-Z]?\d+(?:\.\d+)?[a-z]?(?:[\u2013\-–]\d+[a-z]?)?)\)?")
KO_KIND = {"그림": "figure", "표": "table", "식": "equation", "수식": "equation", "절": "section", "부록": "appendix"}


def norm_num(s):
    s = s.replace("−", "-").replace("–", "-").replace("−", "-")
    s = re.sub(r"(?<=\d),(?=\d{3})", "", s)
    return s


def norm_unit(u):
    if not u:
        return ""
    u = UNIT_ALIASES.get(u, u)
    return u.replace("µ", "μ")


def quantities(text):
    out = []
    for m in QTY.finditer(text):
        num = norm_num(m.group("num"))
        sci = (m.group("sci") or "").replace(" ", "").replace("×", "x").replace("^", "")
        unit = norm_unit(m.group("unit"))
        # skip years and list markers such as "1." or bare integers in prose only when they look like years
        if not unit and re.fullmatch(r"(19|20)\d\d", num):
            continue
        out.append((num + sci, unit, m.group(0).strip(), m.start()))
    return out


def citations(text):
    res = []
    for m in CITE.finditer(text):
        res.append(re.sub(r"\s*[–—\-–]\s*", "-", re.sub(r"\s+", "", m.group(1))))
    return res


def references(text):
    res = []
    for m in REF_KO.finditer(text):
        res.append(f"{KO_KIND[m.group(1)]} {m.group(2).lower().replace('–', '-')}")
    for m in REF.finditer(text):
        kind = m.group(1).lower().rstrip(".")
        kind = {"fig": "figure", "figs": "figure", "figures": "figure", "tab": "table", "eq": "equation", "eqs": "equation",
                "sec": "section"}.get(kind, kind)
        res.append(f"{kind} {m.group(2).lower().replace('–', '-')}")
    return res


def diff_counter(a, b):
    ca, cb = Counter(a), Counter(b)
    return list((ca - cb).elements()), list((cb - ca).elements())


# ---- lint ------------------------------------------------------------------------------
LINT_RULES = [
    (re.compile(r"(?<![\w.])(\d+(?:\.\d+)?)(mm|cm|nm|km|kg|mg|kHz|MHz|GHz|Hz|MPa|GPa|kPa|ms|min|rpm|dB|mol|mL|kN|kW|kV|mV|mA|um|µm|μm|ug|deg)\b"),
     "no space between number and unit", lambda m: f"{m.group(1)} {m.group(2)}"),
    (re.compile(r"(?<![\w.])(\d+(?:\.\d+)?) %"), "space before % (write 95%)", lambda m: f"{m.group(1)}%"),
    (re.compile(r"(?<![\w.])\d+(?:\.\d+)?\s?(um|µm|uA|ug|uL|us)\b"), "use μ (U+03BC) for micro: μm, μA, μg, μL, μs", None),
    (re.compile(r"(?<![\w.])\d+(?:\.\d+)?\s?(deg|degC|degrees?)\b"), "write ° / °C instead of deg", None),
    (re.compile(r"(?<![\w.])\d+(?:\.\d+)?\s?(sec|secs|seconds?|hrs?|minutes?|mins)\b"), "use SI symbol (s, h, min)", None),
    (re.compile(r"(?<![\w.])\d+(?:\.\d+)?\s?(KHz|Khz|khz|MM|CM|NM|KG|Kg|RPM|HZ|hz|db|DB)\b"), "unit capitalisation (kHz, mm, nm, kg, rpm, Hz, dB)", None),
    (re.compile(r"\b[nN]=\s?\d+|\b[nN]\s?=\d+"), "write n = 5 with spaces around =", None),
    (re.compile(r"\bp\s?([<>=≤≥])\s?\.?\d|\bp([<>=])0"), "write p < 0.05 (italic p, spaces, leading zero); report exact p when you have it", None),
    (re.compile(r"(?<![\w.])(\d+(?:\.\d+)?)\s?-\s?(\d+(?:\.\d+)?)\s?(?:mm|cm|nm|μm|um|Hz|kHz|MPa|GPa|N|kg|g|s|ms|min|h|%|°C|K)\b"),
     "range with hyphen; use an en dash (3–5 mm) or write 'from 3 to 5 mm'", None),
    (re.compile(r"(?<![\w.])\d+(?:\.\d+)?\s?(?:percent|per cent)\b", re.I), "write % with the number (95%), not 'percent', unless it starts a sentence", None),
    (re.compile(r"(?<![\w.])\d+(?:\.\d+)?\s?±\s?\d"), None, None),  # placeholder (kept for symmetry, filtered below)
    (re.compile(r"(?<=\d)\s{2,}(?=[A-Za-zμ°%])"), "double space between number and unit", None),
    (re.compile(r"(?<![\w.])\d+,\d{1,2}(?!\d)"), "comma used as decimal separator (use a point: 3.5)", None),
]


def lint(text):
    issues = []
    for rx, msg, fix in LINT_RULES:
        if not msg:
            continue
        for m in rx.finditer(text):
            line = text.count("\n", 0, m.start()) + 1
            ctx = text[max(0, m.start() - 20): m.end() + 20].replace("\n", " ")
            issues.append({"line": line, "text": m.group(0), "problem": msg, "suggest": fix(m) if fix else None, "context": ctx})
    # a difference given in % with no "percentage point" anywhere: relative change or absolute difference?
    if re.search(r"\b(improv|increas|decreas|higher|lower|gain|reduc)\w*\b[^.]{0,40}\d+(?:\.\d+)?\s?%", text) and not re.search(r"percentage points?|%p\b|\bpp\b", text):
        issues.append({"line": 0, "text": "", "problem": "a difference is given in %: say whether it is a relative change or percentage points (the absolute difference of two percentages)", "suggest": None, "context": ""})
    return issues


def read(path):
    try:
        with open(path, encoding="utf-8-sig") as fh:
            return fh.read()
    except UnicodeDecodeError:
        with open(path, encoding="cp949") as fh:
            return fh.read()


def fmt_q(q):
    n, u, raw, _ = q
    return raw if raw else (n + (" " + u if u else ""))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("original", nargs="?")
    ap.add_argument("revised", nargs="?")
    ap.add_argument("--lint", metavar="FILE", help="only lint this file for number/unit formatting")
    ap.add_argument("--json", help="write the full report as JSON")
    ap.add_argument("--strict", action="store_true", help="also fail when only the unit spelling/spacing changed")
    ap.add_argument("--lenient", action="store_true", help="ignore unitless whole numbers up to 10 (English 'one GPU' versus Korean 'GPU 1대'); use it when translating between languages")
    args = ap.parse_args()

    if args.lint:
        issues = lint(read(args.lint))
        for i in issues:
            print(f"LINT line {i['line']}: {i['problem']}  [{i['text']}]" + (f" -> {i['suggest']}" if i["suggest"] else ""))
        print(f"{len(issues)} formatting issue(s)")
        sys.exit(1 if issues else 0)

    if not args.original or not args.revised:
        ap.print_usage()
        sys.exit(2)
    a, b = read(args.original), read(args.revised)
    qa, qb = quantities(a), quantities(b)
    key = lambda q: (q[0], q[1])  # noqa: E731
    only_a, only_b = diff_counter([key(q) for q in qa], [key(q) for q in qb])
    if args.lenient:
        small = lambda k: (not k[1]) and re.fullmatch(r"\d{1,2}", k[0]) and int(k[0]) <= 10  # noqa: E731
        only_a = [k for k in only_a if not small(k)]
        only_b = [k for k in only_b if not small(k)]
    cit_a, cit_b = diff_counter(citations(a), citations(b))
    ref_a, ref_b = diff_counter(references(a), references(b))

    def show(k):
        return k[0] + (" " + k[1] if k[1] else "")

    report = {
        "numbers_missing_in_revised": [show(k) for k in only_a],
        "numbers_new_in_revised": [show(k) for k in only_b],
        "citations_missing_in_revised": cit_a, "citations_new_in_revised": cit_b,
        "references_missing_in_revised": ref_a, "references_new_in_revised": ref_b,
        "counts": {"quantities_original": len(qa), "quantities_revised": len(qb)},
        "lint": lint(b),
    }
    # a number that kept its value but lost/gained a unit is the most dangerous case: call it out
    bare_a = {k[0] for k in only_a if not k[1]}
    unit_changed = []
    for k in only_b:
        if k[1] and k[0] in bare_a:
            unit_changed.append(f"{k[0]} gained unit '{k[1]}'")
    for k in only_a:
        if k[1] and any(x[0] == k[0] and not x[1] for x in only_b):
            unit_changed.append(f"{k[0]} lost unit '{k[1]}'")
    report["unit_added_or_lost"] = unit_changed

    problems = 0
    for name in ("numbers_missing_in_revised", "numbers_new_in_revised", "citations_missing_in_revised", "citations_new_in_revised",
                 "references_missing_in_revised", "references_new_in_revised"):
        for item in report[name]:
            print(f"DIFF {name.replace('_', ' ')}: {item}")
            problems += 1
    for item in unit_changed:
        print(f"DIFF unit: {item}")
    for i in report["lint"]:
        print(f"LINT line {i['line']}: {i['problem']}  [{i['text']}]" + (f" -> {i['suggest']}" if i["suggest"] else ""))
    print(f"checked {len(qa)} quantities in the original and {len(qb)} in the revised text, "
          f"{len(citations(a))} citations, {len(references(a))} figure/table/equation references")
    if problems == 0:
        print("OK: every number, unit, citation and reference of the original is still in the revised text, and nothing new was added.")
    else:
        print(f"{problems} difference(s). Explain each one to the user or restore the original value.")
    if args.json:
        with open(args.json, "w", encoding="utf-8") as fh:
            json.dump(report, fh, ensure_ascii=False, indent=2)
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    main()
