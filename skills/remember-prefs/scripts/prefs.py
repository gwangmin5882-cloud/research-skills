#!/usr/bin/env python3
"""
prefs.py - keep the user's standing requests ("do this", "never do that") in one file and
make every AI coding agent load it in new sessions.

Source of truth: preferences.md
  user scope    : ~/.claude/preferences.md      (all sessions on this PC)
  project scope : ./.claude/preferences.md      (sessions started in this folder)

Targets (which tool reads it; default: claude). Set with --targets on add/sync; remembered afterwards.
  claude  CLAUDE.md gets one import line  @.../preferences.md            (Claude Code)
  agents  AGENTS.md gets the rules inline: user ~/.codex/AGENTS.md, project ./AGENTS.md   (Codex, and tools that read AGENTS.md)
  gemini  GEMINI.md gets the rules inline: user ~/.gemini/GEMINI.md, project ./GEMINI.md  (Gemini CLI)
  cursor  project ./.cursor/rules/remember-prefs.mdc (always applied). Cursor's user-level rules live in its settings
          screen, so for those use `export` and paste the text.
Chat apps without files (ChatGPT, Grok, Gemini app): `export` prints a block to paste into their custom instructions.

Commands
  prefs.py add    --scope user|project --rule "..." [--never] [--category 문체] [--when "..."] [--except "..."] [--targets claude,agents]
  prefs.py update --scope ... --id P003 [--rule ...] [--when ...] [--except ...]
  prefs.py remove --scope ... --id P003
  prefs.py list   --scope user|project|all
  prefs.py sync   --scope ... [--targets ...]      (rewrite every target from preferences.md)
  prefs.py export --scope user|project|all         (plain text to paste into a chat app)

--never stores a prohibition (category 금지). Prohibitions are listed first and written as hard rules.
Every write keeps a .bak backup of each file it changes. Standard library only.
PREFS_HOME overrides the home folder (to test without touching the real ~/.claude, ~/.codex, ~/.gemini).
"""
import argparse
import datetime
import os
import re
import shutil
import sys

NEVER = "금지"
ALL_TARGETS = ["claude", "agents", "gemini", "cursor"]
BEGIN = "<!-- remember-prefs:begin (자동 생성. 고치려면 prefs.py를 쓴다) -->"
END = "<!-- remember-prefs:end -->"

PREAMBLE = """이 규칙은 사용자가 지속적으로 지켜 달라고 말한 것을 정리한 것이다. 모든 응답에서 지킨다.
- **금지** 규칙은 어떤 경우에도 어기지 않는다. 사용자가 이번 대화에서 직접 해제하겠다고 말한 경우만 예외다.
- 규칙끼리 부딪치면 프로젝트 규칙이 사용자 전체 규칙보다, 더 최근 규칙(날짜가 늦은 것)이 이전 규칙보다 앞선다.
- 사용자가 이번 대화에서 그때만 다르게 요청한 것은 그 요청을 따른다(금지 규칙 제외)."""

HEADER = "# 사용자 선호 (remember-prefs 스킬이 관리)\n\n" + PREAMBLE + "\n"
ENTRY = re.compile(r"^- \*\*(P\d{3})\*\* \[(.+?)\] (.+?)$")
TARGETS_RE = re.compile(r"<!-- targets: (.*?) -->")


def home():
    return os.environ.get("PREFS_HOME") or os.path.expanduser("~")


def pref_path(scope):
    if scope == "user":
        return os.path.join(home(), ".claude", "preferences.md")
    return os.path.join(os.getcwd(), ".claude", "preferences.md")


def target_file(scope, target):
    h, cwd = home(), os.getcwd()
    if scope == "user":
        return {"claude": os.path.join(h, ".claude", "CLAUDE.md"),
                "agents": os.path.join(h, ".codex", "AGENTS.md"),
                "gemini": os.path.join(h, ".gemini", "GEMINI.md"),
                "cursor": None}[target]
    return {"claude": os.path.join(cwd, "CLAUDE.md"),
            "agents": os.path.join(cwd, "AGENTS.md"),
            "gemini": os.path.join(cwd, "GEMINI.md"),
            "cursor": os.path.join(cwd, ".cursor", "rules", "remember-prefs.mdc")}[target]


def import_line(scope):
    return "@~/.claude/preferences.md" if scope == "user" else "@.claude/preferences.md"


def backup(p):
    if os.path.exists(p):
        shutil.copy2(p, p + ".bak")


def read_text(p):
    return open(p, encoding="utf-8").read() if os.path.exists(p) else ""


def write_text(p, text):
    os.makedirs(os.path.dirname(p) or ".", exist_ok=True)
    backup(p)
    with open(p, "w", encoding="utf-8") as fh:
        fh.write(text)


# ---------------------------------------------------------------- preferences.md
def read_all(scope):
    text = read_text(pref_path(scope))
    m = TARGETS_RE.search(text)
    targets = [t for t in (m.group(1).split(",") if m else ["claude"]) if t.strip() in ALL_TARGETS]
    entries = []
    for line in text.splitlines():
        e = ENTRY.match(line)
        if e:
            entries.append({"id": e.group(1), "category": e.group(2), "body": e.group(3)})
    return entries, [t.strip() for t in targets]


def render_rules(entries):
    """Rules grouped by category, prohibitions first."""
    cats = [NEVER] if any(e["category"] == NEVER for e in entries) else []
    for e in entries:
        if e["category"] not in cats:
            cats.append(e["category"])
    lines = []
    for c in cats:
        lines.append(f"\n## {c} (절대 하지 않는다)\n" if c == NEVER else f"\n## {c}\n")
        lines += [f"- **{e['id']}** [{e['category']}] {e['body']}" for e in entries if e["category"] == c]
    return "\n".join(lines)


def write_prefs(scope, entries, targets):
    body = HEADER + f"<!-- targets: {','.join(targets)} -->\n" + render_rules(entries)
    write_text(pref_path(scope), body.rstrip() + "\n")


def rules_block(entries):
    return PREAMBLE + "\n" + render_rules(entries) + "\n"


def make_body(rule, when, exc):
    parts = [rule.strip()]
    if when:
        parts.append(f"(적용: {when.strip()})")
    if exc:
        parts.append(f"(예외: {exc.strip()})")
    parts.append(f"<!-- {datetime.date.today().isoformat()} -->")
    return " ".join(parts)


# ---------------------------------------------------------------- targets
def put_block(path, block):
    text = read_text(path)
    new = f"{BEGIN}\n{block}{END}\n"
    if BEGIN in text and END in text:
        a, b = text.index(BEGIN), text.index(END) + len(END)
        out = text[:a] + new.rstrip("\n") + text[b:]
    else:
        sep = "" if (not text or text.endswith("\n\n")) else ("\n" if text.endswith("\n") else "\n\n")
        out = text + sep + new
    write_text(path, out)


def link_claude(scope):
    path = target_file(scope, "claude")
    line = import_line(scope)
    text = read_text(path)
    if line in text:
        return f"claude: {path} already imports preferences.md"
    sep = "" if (not text or text.endswith("\n")) else "\n"
    write_text(path, text + sep + ("\n" if text else "") + "# 사용자 선호 (remember-prefs)\n" + line + "\n")
    return f"claude: {path} now imports {pref_path(scope)}"


def sync(scope, targets):
    entries, _ = read_all(scope)
    msgs = []
    for t in targets:
        if t == "claude":
            msgs.append(link_claude(scope))
        elif t in ("agents", "gemini"):
            path = target_file(scope, t)
            put_block(path, rules_block(entries))
            msgs.append(f"{t}: wrote {len(entries)} rules into {path}")
        elif t == "cursor":
            path = target_file(scope, "cursor")
            if path is None:
                msgs.append("cursor: user-level rules are set in Cursor's settings screen; run `prefs.py export --scope user` and paste the text")
            else:
                head = "---\ndescription: 사용자가 정한 지속적인 선호와 금지 규칙\nalwaysApply: true\n---\n\n"
                write_text(path, head + rules_block(entries))
                msgs.append(f"cursor: wrote {len(entries)} rules into {path}")
    return msgs


def parse_targets(arg, current):
    if not arg:
        return current
    if arg == "all":
        return list(ALL_TARGETS)
    ts = [t.strip() for t in arg.split(",") if t.strip()]
    bad = [t for t in ts if t not in ALL_TARGETS]
    if bad:
        sys.exit(f"unknown target(s): {', '.join(bad)} (choose from {', '.join(ALL_TARGETS)} or all)")
    return ts


def export_text(scopes):
    parts = []
    for sc in scopes:
        entries, _ = read_all(sc)
        if entries:
            parts.append(("[사용자 전체 규칙]\n" if sc == "user" else "[이 프로젝트 규칙]\n") + rules_block(entries))
    return "\n".join(parts) if parts else "(저장된 규칙이 없습니다)"


# ---------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["add", "update", "remove", "list", "sync", "export"])
    ap.add_argument("--scope", default="user", choices=["user", "project", "all"])
    ap.add_argument("--category", default="일반")
    ap.add_argument("--never", action="store_true", help="store a prohibition (category 금지)")
    ap.add_argument("--rule")
    ap.add_argument("--when")
    ap.add_argument("--except", dest="exc")
    ap.add_argument("--id")
    ap.add_argument("--targets", help="comma list of: claude, agents, gemini, cursor (or all)")
    a = ap.parse_args()

    scopes = ["user", "project"] if a.scope == "all" else [a.scope]
    if a.cmd == "list":
        for sc in scopes:
            entries, targets = read_all(sc)
            print(f"[{sc}] {pref_path(sc)} ({len(entries)} rules; targets: {', '.join(targets)})")
            for e in entries:
                print(f"  {e['id']} [{e['category']}] {e['body']}")
        return
    if a.cmd == "export":
        print(export_text(scopes))
        return
    if a.scope == "all":
        sys.exit("--scope must be user or project for this command")
    sc = a.scope
    entries, targets = read_all(sc)
    targets = parse_targets(a.targets, targets)

    if a.cmd == "add":
        if not a.rule:
            sys.exit("--rule is required")
        nid = f"P{max([int(e['id'][1:]) for e in entries] + [0]) + 1:03d}"
        entries.append({"id": nid, "category": NEVER if a.never else a.category, "body": make_body(a.rule, a.when, a.exc)})
        print(f"added {nid}")
    elif a.cmd in ("update", "remove"):
        hit = [e for e in entries if e["id"] == a.id]
        if not hit:
            sys.exit(f"{a.id} not found in {pref_path(sc)}")
        if a.cmd == "remove":
            entries = [e for e in entries if e["id"] != a.id]
            print(f"removed {a.id}")
        else:
            rule = a.rule or re.sub(r"\s*\((적용|예외): .*?\)|\s*<!--.*?-->", "", hit[0]["body"]).strip()
            hit[0]["body"] = make_body(rule, a.when, a.exc)
            if a.never:
                hit[0]["category"] = NEVER
            elif a.category != "일반":
                hit[0]["category"] = a.category
            print(f"updated {a.id}")
    write_prefs(sc, entries, targets)
    for m in sync(sc, targets):
        print(m)


if __name__ == "__main__":
    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(encoding="utf-8")
        except Exception:
            pass
    main()
