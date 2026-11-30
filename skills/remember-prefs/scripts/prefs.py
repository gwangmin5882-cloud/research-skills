#!/usr/bin/env python3
"""
prefs.py - keep the user's standing requests in one file that every Claude Code session loads.

Storage
  user scope    : ~/.claude/preferences.md, imported from ~/.claude/CLAUDE.md   (all sessions on this PC)
  project scope : ./.claude/preferences.md, imported from ./CLAUDE.md           (sessions in this folder)
The import is one line, "@<path to preferences.md>", which Claude Code expands when a session starts.

Commands
  python prefs.py add    --scope user|project --category 문체 --rule "..." [--when "..."] [--except "..."]
  python prefs.py update --scope ... --id P003 [--rule ...] [--when ...] [--except ...]
  python prefs.py remove --scope ... --id P003
  python prefs.py list   --scope user|project|all
  python prefs.py link   --scope ...          (make sure CLAUDE.md imports preferences.md; add does this too)

Every write keeps a backup (preferences.md.bak, CLAUDE.md.bak). Standard library only.
PREFS_HOME overrides the home folder (for testing without touching the real ~/.claude).
"""
import argparse
import datetime
import os
import re
import shutil
import sys

HEADER = """# 사용자 선호 (remember-prefs 스킬이 관리)

이 파일의 규칙은 사용자가 대화 중에 "앞으로 계속" 지켜 달라고 한 요구를 정리한 것이다.
모든 응답에서 지킨다. 규칙끼리 부딪치면 더 최근 규칙(아래쪽, 날짜가 늦은 것)을 따른다.
사용자가 지금 대화에서 다르게 요청하면 그 요청이 이 파일보다 우선한다.
"""
ENTRY = re.compile(r"^- \*\*(P\d{3})\*\* \[(.+?)\] (.+?)$")


def home():
    return os.environ.get("PREFS_HOME") or os.path.expanduser("~")


def paths(scope):
    if scope == "user":
        base = os.path.join(home(), ".claude")
        return os.path.join(base, "preferences.md"), os.path.join(base, "CLAUDE.md"), "@~/.claude/preferences.md"
    cwd = os.getcwd()
    return os.path.join(cwd, ".claude", "preferences.md"), os.path.join(cwd, "CLAUDE.md"), "@.claude/preferences.md"


def backup(p):
    if os.path.exists(p):
        shutil.copy2(p, p + ".bak")


def read_entries(pref):
    if not os.path.exists(pref):
        return []
    out = []
    for line in open(pref, encoding="utf-8").read().splitlines():
        m = ENTRY.match(line)
        if m:
            out.append({"id": m.group(1), "category": m.group(2), "body": m.group(3)})
    return out


def write_entries(pref, entries):
    os.makedirs(os.path.dirname(pref), exist_ok=True)
    backup(pref)
    cats = []
    for e in entries:
        if e["category"] not in cats:
            cats.append(e["category"])
    lines = [HEADER]
    for c in cats:
        lines.append(f"\n## {c}\n")
        lines += [f"- **{e['id']}** [{e['category']}] {e['body']}" for e in entries if e["category"] == c]
    with open(pref, "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines).rstrip() + "\n")


def body(rule, when, exc):
    parts = [rule.strip()]
    if when:
        parts.append(f"(적용: {when.strip()})")
    if exc:
        parts.append(f"(예외: {exc.strip()})")
    parts.append(f"<!-- {datetime.date.today().isoformat()} -->")
    return " ".join(parts)


def link(scope):
    pref, claude_md, line = paths(scope)
    text = open(claude_md, encoding="utf-8").read() if os.path.exists(claude_md) else ""
    if line in text:
        return f"already linked: {claude_md}"
    os.makedirs(os.path.dirname(claude_md), exist_ok=True)
    backup(claude_md)
    sep = "" if (not text or text.endswith("\n")) else "\n"
    with open(claude_md, "w", encoding="utf-8") as fh:
        fh.write(text + sep + ("\n" if text else "") + "# 사용자 선호 (remember-prefs)\n" + line + "\n")
    return f"linked: {claude_md} now imports {pref}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["add", "update", "remove", "list", "link"])
    ap.add_argument("--scope", default="user", choices=["user", "project", "all"])
    ap.add_argument("--category", default="일반")
    ap.add_argument("--rule")
    ap.add_argument("--when")
    ap.add_argument("--except", dest="exc")
    ap.add_argument("--id")
    a = ap.parse_args()

    if a.cmd == "list":
        for scope in (["user", "project"] if a.scope == "all" else [a.scope]):
            pref, claude_md, line = paths(scope)
            es = read_entries(pref)
            linked = os.path.exists(claude_md) and line in open(claude_md, encoding="utf-8").read()
            print(f"[{scope}] {pref} ({len(es)} rules, {'loaded by' if linked else 'NOT loaded by'} {claude_md})")
            for e in es:
                print(f"  {e['id']} [{e['category']}] {e['body']}")
        return
    if a.scope == "all":
        sys.exit("--scope must be user or project for writes")
    pref, _, _ = paths(a.scope)
    es = read_entries(pref)
    if a.cmd == "link":
        print(link(a.scope))
    elif a.cmd == "add":
        if not a.rule:
            sys.exit("--rule is required")
        nid = f"P{max([int(e['id'][1:]) for e in es] + [0]) + 1:03d}"
        es.append({"id": nid, "category": a.category, "body": body(a.rule, a.when, a.exc)})
        write_entries(pref, es)
        print(f"added {nid} to {pref}")
        print(link(a.scope))
    elif a.cmd in ("update", "remove"):
        hit = [e for e in es if e["id"] == a.id]
        if not hit:
            sys.exit(f"{a.id} not found in {pref}")
        if a.cmd == "remove":
            es = [e for e in es if e["id"] != a.id]
            print(f"removed {a.id}")
        else:
            old = hit[0]["body"]
            rule = a.rule or re.sub(r"\s*\((적용|예외): .*?\)|\s*<!--.*?-->", "", old).strip()
            hit[0]["body"] = body(rule, a.when, a.exc)
            if a.category != "일반":
                hit[0]["category"] = a.category
            print(f"updated {a.id}")
        write_entries(pref, es)


if __name__ == "__main__":
    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(encoding="utf-8")
        except Exception:
            pass
    main()
