#!/usr/bin/env python3
"""Read-only facts about every project, for the projects manager's overview.

A project is a folder next to the kit folder that contains claude-kit/WORKFLOW.md.
Prints, for each one: the handoff's lead name and date, the last status line, open
questions, unsaved (uncommitted) files, the outbox, and the handoff sections that say
where things stand, what's next and what is waiting on the user. Changes nothing.

Usage: python3 .claude/skills/overview/overview.py [--full]
  --full  print every line of those handoff sections instead of the first few
"""
import re
import subprocess
import sys
from pathlib import Path

KIT = Path(__file__).resolve().parents[3]
PROJECTS = KIT.parent
FULL = "--full" in sys.argv[1:]
MAX_LINES = None if FULL else 8
MAX_CHARS = 220

DATE = re.compile(r"\d{4}-\d{2}-\d{2}")
OPEN_Q = re.compile(r"^## Q\d+\b.*·\s*open\s*$", re.IGNORECASE)
WANTED = re.compile(r"where|current|stand|paused|next|waiting|open questions", re.IGNORECASE)


def read(path):
    try:
        return path.read_text(encoding="utf-8", errors="replace").splitlines()
    except OSError:
        return []


def first_date(text):
    m = DATE.search(text or "")
    return m.group(0) if m else None


def handoff_facts(lines):
    head = "\n".join(lines[:4])
    name = re.search(r"Lead session name:\*\*\s*`([^`]*)`", head)
    updated = re.search(r"Updated:\*\*\s*(\S+)", head)
    sections, current = [], None
    for line in lines:
        if line.startswith("## "):
            current = [line] if WANTED.search(line) else None
            if current is not None:
                sections.append(current)
        elif current is not None and line.strip():
            current.append(line)
    return (name.group(1) if name else None,
            first_date(updated.group(1)) if updated else None,
            sections)


def open_questions(lines):
    found = []
    for i, line in enumerate(lines):
        if OPEN_Q.match(line.strip()):
            body = next((l.strip() for l in lines[i + 1:i + 4]
                         if l.strip() and not l.startswith("**Answer")), "")
            found.append(f"{line.strip()[3:]}: {body}")
    return found


def git_facts(folder):
    try:
        out = subprocess.run(["git", "-C", str(folder), "status", "--porcelain"],
                             capture_output=True, text=True, timeout=20)
    except (OSError, subprocess.TimeoutExpired):
        return "git: not readable"
    if out.returncode != 0:
        return "git: not a repository"
    n = len([l for l in out.stdout.splitlines() if l.strip()])
    has_commit = subprocess.run(["git", "-C", str(folder), "rev-parse", "-q", "--verify", "HEAD"],
                                capture_output=True, text=True).returncode == 0
    note = "" if has_commit else " (no commits yet)"
    return f"unsaved files: {n}{note}"


def outbox_facts(folder):
    box = folder / "outbox"
    if not box.is_dir():
        return "outbox: missing"
    items = [p for p in box.iterdir() if p.name not in ("README.txt", ".DS_Store")]
    if not items:
        return "outbox: empty"
    newest = max(items, key=lambda p: p.stat().st_mtime)
    return f"outbox: {len(items)} item(s), newest {newest.name}"


def cut(line):
    return line if len(line) <= MAX_CHARS else line[:MAX_CHARS - 1] + "…"


def main():
    projects = sorted(p.parent.parent for p in PROJECTS.glob("*/claude-kit/WORKFLOW.md")
                      if p.parent.parent.resolve() != KIT)
    rows = []
    for folder in projects:
        kit = folder / "claude-kit"
        name, updated, sections = handoff_facts(read(kit / "HANDOFF.md"))
        status = [l for l in read(kit / "STATUS.md") if DATE.search(l)]
        last = status[-1].lstrip("- ").strip() if status else ""
        last_date = first_date(last)
        rows.append((max(filter(None, [updated, last_date]), default=""), folder, name,
                     updated, last, last_date, sections, open_questions(read(kit / "QUESTIONS.md"))))

    rows.sort(key=lambda r: r[0], reverse=True)
    print(f"{len(rows)} projects, newest activity first. Read-only: nothing was changed.\n")
    for _, folder, name, updated, last, last_date, sections, questions in rows:
        print(f"=== {folder.name}")
        if not name or name.startswith("<"):
            print("NOT SET UP: the handoff still has the template's placeholders")
        print(f"lead: {name or '?'} · handoff updated: {updated or '?'}")
        print(f"last status: {cut(last) or 'none'}")
        if last_date and updated and last_date > updated:
            print(f"HANDOFF MAY BE STALE: status moved on {last_date}, handoff dated {updated}")
        print(f"{git_facts(folder)} · {outbox_facts(folder)}")
        print(f"open questions: {len(questions)}")
        for q in questions:
            print(f"  {cut(q)}")
        for sec in sections:
            body = sec[1:] if MAX_LINES is None else sec[1:MAX_LINES + 1]
            print(sec[0])
            for line in body:
                print(f"  {cut(line.strip())}")
            if len(sec) - 1 > len(body):
                print(f"  (+{len(sec) - 1 - len(body)} more lines)")
        print()


if __name__ == "__main__":
    main()
