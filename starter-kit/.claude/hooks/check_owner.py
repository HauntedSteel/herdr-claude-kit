#!/usr/bin/env python3
"""File-ownership guard. Claude Code runs this before every Edit / Write / Bash.

Who is asking:
  - an agent started with `claude --agent <role>`  -> Claude Code tells us the role
  - (older setups) the AGENT_ROLE environment variable
  - neither                                         -> the lead
  - a helper subagent (Claude Code sends an agent_id) -> no project writes, whatever
    its type, so nobody can borrow a role by starting it as a subagent
Which files each role may change is listed in .claude/roles.json (edit that, not this).
outbox/: nobody may put work there (the lead included) unless a checker's result file ends
with **Verdict:** PASS and names it under **Reviewed:**, and its name carries a version number
(-v2). If CLAUDE.md lists a link for it, the lead gets a republish reminder. Taking things out
is always fine.
Connectors (MCP tools): agents and helpers may use only the ones in roles.json
"agent_tools" (default: none; the lead adds the team's tools during planning). The user's own
accounts (mail, calendar, drive, shop...) are blocked for them. The lead is not limited.

Exit 0 = allowed. Exit 2 = blocked (the message on stderr is shown to Claude).
If this script crashes, it blocks agents and helpers (so a typo in roles.json can't
switch the guard off) but only warns for the lead, so the lead can still fix
roles.json. BUT if Python can't find this file at all
(wrong path in settings.json), Python itself exits 2 and EVERYTHING is blocked.
The kit's settings.json guards against that with `test -f ... && python3 ...`.
Way out if it happens anyway: edit .claude/settings.json by hand (TextEdit /
Notepad) and remove the hook, or use /hooks in Claude Code.
Shell commands are checked on a best-effort basis; `git status` before each
commit is the backstop.
"""
import fnmatch
import hashlib
import json
import os
import re
import shlex
import sys

PROJECT = os.path.realpath(os.environ.get("CLAUDE_PROJECT_DIR") or os.getcwd())
CONFIG = os.path.join(PROJECT, ".claude", "roles.json")
TASKS = "claude-kit/tasks"  # where briefs and results live, relative to the project

# Connectors agents may use when roles.json has no "agent_tools" list.
DEFAULT_AGENT_TOOLS = []

# Git commands that change files or history. Only the lead may run these.
GIT_WRITES = {"add", "commit", "checkout", "switch", "restore", "reset", "rm", "mv",
              "stash", "clean", "merge", "rebase", "revert", "push", "pull",
              "cherry-pick", "apply", "am", "branch", "tag", "worktree"}


def load_config():
    with open(CONFIG, encoding="utf-8") as f:
        cfg = json.load(f)
    everyone, roles = cfg.get("everyone", []), cfg["roles"]
    tools = cfg.get("agent_tools", DEFAULT_AGENT_TOOLS)
    checkers = cfg.get("checkers")  # optional: only these roles' results can pass work into outbox/
    lists = [("everyone", everyone), ("agent_tools", tools)] + list(roles.items())
    for name, pats in lists + ([("checkers", checkers)] if checkers is not None else []):
        if not isinstance(pats, list):
            raise ValueError(f"'{name}' in roles.json must be a list like [\"a/*\"]")
    return everyone, roles, tools, checkers


def expand(text, shell_vars):
    """Fill in $VAR / ${VAR} from variables set earlier in the command, or the environment."""
    def sub(m):
        name = m.group(1) or m.group(2)
        return shell_vars.get(name, os.environ.get(name, m.group(0)))
    return re.sub(r"\$\{(\w+)\}|\$(\w+)", sub, text)


def rel(path, cwd):
    """Path relative to the project (with / separators), or None if it's outside
    the project or can't be worked out (e.g. it still contains $VAR or `...`)."""
    if "$" in path or "`" in path or "$" in cwd:
        return None
    path = os.path.expanduser(path)
    if not os.path.isabs(path):
        path = os.path.join(cwd, path)
    path = os.path.realpath(path)
    if os.path.normcase(path) == os.path.normcase(PROJECT):
        return "."
    if not os.path.normcase(path).startswith(os.path.normcase(PROJECT + os.sep)):
        return None
    return os.path.relpath(path, PROJECT).replace(os.sep, "/")


def result_owner(r):
    """claude-kit/tasks/X.result.md belongs to whoever the brief claude-kit/tasks/X.md names as Owner."""
    m = re.fullmatch(re.escape(TASKS) + r"/(.+)\.result\.md", r)
    if not m:
        return None
    try:
        with open(os.path.join(PROJECT, TASKS, m.group(1) + ".md"), encoding="utf-8") as f:
            hit = re.search(r"\*\*Owner:\*\*\s*([A-Za-z0-9_-]+)", f.read())
            return hit.group(1) if hit else None
    except OSError:
        return None


def allowed(role, r, everyone, roles):
    if r is None:  # outside the project (e.g. scratch files): not our business
        return True
    pats = roles[role] + everyone
    if any(fnmatch.fnmatch(r, p) for p in pats):
        return True
    if os.path.isdir(os.path.join(PROJECT, r)) and any(fnmatch.fnmatch(r + "/", p) for p in pats):
        return True  # a whole folder the role owns, e.g. `rm -r drafts` when it owns drafts/*
    return result_owner(r) == role


def owner_of(r, roles):
    """Every role that may change r, agents first and the lead last (the lead owns broad folders)."""
    owners = [role for role, pats in roles.items() if any(fnmatch.fnmatch(r, p) for p in pats)]
    owners.sort(key=lambda role: role == "lead")
    if owners:
        return ", ".join(owners)
    return result_owner(r) or "nobody (ask the lead)"


def bash_targets(command, cwd):
    """Best-effort list of files a shell command would write, change or delete.
    Also returns True if it runs a git command that changes things."""
    targets, git_write, shell_vars, removed = [], False, {}, []
    # Drop heredoc bodies (the text between <<EOF and EOF is data, not commands).
    command = re.sub(r"<<-?\s*['\"]?(\w+)['\"]?([^\n]*)\n.*?\n\s*\1\s*(?=\n|$)",
                     r"\2", command, flags=re.S)
    # Split like the shell does: quoted text stays one word, and
    # operators (; & | < > newline) become their own tokens.
    lex = shlex.shlex(command, posix=True, punctuation_chars=";&|<>\n")
    lex.whitespace = " \t\r"
    lex.whitespace_split = True
    lex.commenters = ""  # comments are cut per segment below; shlex would eat the newline
    try:
        tokens = list(lex)
    except ValueError:  # unbalanced quotes: fall back to a rough split
        tokens = re.findall(r"[;&|<>\n]+|[^\s;&|<>]+", command)
    segments, seg = [], []
    for tok in tokens:
        if tok.startswith("#") and not seg:  # a whole-line comment: skip it
            tok = ""
        if tok and set(tok) <= set(";&|\n"):
            segments.append(seg)
            seg = []
        else:
            seg.append(tok)
    segments.append(seg)

    for seg in segments:
        words, i = [], 0
        while i < len(seg):
            tok = seg[i]
            nxt = seg[i + 1] if i + 1 < len(seg) else None
            if tok and set(tok) <= set("<>&|"):  # a redirect operator
                writes = ">" in tok and not tok.endswith("&")  # '>&' / '2>&1' just copy a stream
                if writes and nxt and nxt != "/dev/null":
                    targets.append((expand(nxt, shell_vars), cwd))
                i += 2
                continue
            if re.fullmatch(r"\d", tok) and nxt and nxt[:1] in "<>":
                i += 1  # file-descriptor number before a redirect, e.g. the 2 in 2>
                continue
            if tok.startswith("#"):  # a trailing comment: the rest of this line is text
                break
            words.append(tok)
            i += 1
        assigns = []
        while words and ("=" in words[0] and not words[0].startswith("-")
                         or words[0] in ("sudo", "command", "env", "xargs")):
            assigns.append(words.pop(0))
        if not words:  # a line like D=/some/dir: remember it for a later $D
            for a in assigns:
                name, _, val = a.partition("=")
                if re.fullmatch(r"[A-Za-z_]\w*", name):
                    shell_vars[name] = expand(val, shell_vars)
        if not words:
            continue
        words = [expand(w, shell_vars) for w in words]
        cmd, args = os.path.basename(words[0]), words[1:]
        files, skip = [], False
        for a in args:
            if skip:
                skip = False
            elif a.startswith("-"):
                skip = a in OPTION_VALUES.get(cmd, ())  # e.g. truncate -s 0: '0' isn't a file
            else:
                files.append(a)
        if cmd == "chmod" and files and re.fullmatch(r"[0-7]{3,4}|[ugoa]*[-+=][rwxXst]*", files[0]):
            files = files[1:]  # the mode (+x, 644), not a file
        if cmd == "cd" and files:
            cwd = os.path.join(cwd, os.path.expanduser(files[0]))
        elif cmd in ("rm", "rmdir", "touch", "truncate", "tee", "unlink", "chmod"):
            targets += [(f, cwd) for f in files]
            if cmd in ("rm", "rmdir", "unlink"):
                removed += [(f, cwd) for f in files]
        elif cmd in ("cp", "mv", "ln", "install", "rsync") and files:
            *sources, dest = files
            if cmd == "mv":  # moving a file away changes its old place too
                targets += [(s, cwd) for s in sources]
                removed += [(s, cwd) for s in sources]
            dest_dir = os.path.join(cwd, os.path.expanduser(dest))
            if sources and (dest.endswith("/") or os.path.isdir(dest_dir)):
                # into a folder: check where each file lands, not the folder itself
                targets += [(os.path.join(dest, os.path.basename(s.rstrip("/"))), cwd)
                            for s in sources]
            else:
                targets.append((dest, cwd))
        elif cmd in ("sed", "perl") and any(a.startswith("-i") for a in args):
            targets += [(f, cwd) for f in files if os.path.isfile(os.path.join(cwd, f))]
        elif cmd == "git":
            sub, i = None, 0
            while i < len(args):
                if args[i] in ("-C", "-c", "--git-dir", "--work-tree"):
                    i += 2
                elif args[i].startswith("-"):
                    i += 1
                else:
                    sub = args[i]
                    break
            rest = args[i + 1:]
            listing = (sub in ("branch", "tag") and all(r in ("-l", "--list", "-a", "-v") for r in rest)
                       or sub in ("stash", "worktree") and rest[:1] in (["list"], ["show"]))
            if sub in GIT_WRITES and not listing:
                git_write = True
    return targets, git_write, removed


def passed_in_outbox(r, checkers=None):
    """May the lead put r (a path under outbox/) there? Only if a checker's result file
    ends with **Verdict:** PASS and lists the work under **Reviewed:**. The first part of
    the outbox path (a file or a folder) must match the name of something reviewed.
    If roles.json lists "checkers", only results whose brief names one of them as Owner count."""
    name = r.split("/")[1] if r.count("/") >= 1 else ""
    if not name or name in ("README.txt", ".gitkeep"):
        return True
    tasks = os.path.join(PROJECT, TASKS)
    for fn in os.listdir(tasks) if os.path.isdir(tasks) else []:
        if not fn.endswith(".result.md"):
            continue
        if checkers is not None and result_owner(f"{TASKS}/{fn}") not in checkers:
            continue  # not a checker's result (e.g. a maker's own), so its verdict doesn't count
        try:
            with open(os.path.join(tasks, fn), encoding="utf-8") as f:
                text = f.read()
        except OSError:
            continue
        verdicts = re.findall(r"\*\*Verdict:\*\*\s*(PASS|FAIL)", text)
        if not verdicts or verdicts[-1] != "PASS":  # the latest verdict counts
            continue
        last = text[text.rfind("**Verdict:**"):]  # only the latest review round counts
        prints = dict((os.path.normpath(p), h) for h, p in
                      re.findall(r"\*\*Fingerprint:\*\*\s*`?([0-9a-f]{64})\s+(\S+?)`?\s*$", last, re.M))
        for line in re.findall(r"\*\*Reviewed:\*\*(.*)", last):
            for p in re.split(r"[,`\s]+", line):
                if not p or os.path.basename(p.rstrip("/")) != name:
                    continue
                h = prints.get(os.path.normpath(p))
                full = os.path.join(PROJECT, p)
                if h and os.path.isfile(full):
                    with open(full, "rb") as f:
                        if hashlib.sha256(f.read()).hexdigest() != h:
                            return "changed"  # edited after the PASS
                return True
    return False


# Options whose next word is a value, not a file to change.
OPTION_VALUES = {"truncate": ("-s", "-r"), "touch": ("-t", "-d", "-r")}


def block(msg):
    print(msg, file=sys.stderr)
    sys.exit(2)


def who(data):
    role = (data.get("agent_type") or os.environ.get("AGENT_ROLE", "")).strip() or "lead"
    if data.get("agent_id"):  # a helper subagent, even if it was given a role's name
        role = f"helper subagent ({role})"
    return role


def main(data):
    everyone, roles, agent_tools, checkers = load_config()
    role = who(data)
    tool, inp = data.get("tool_name", ""), data.get("tool_input", {}) or {}
    cwd = data.get("cwd") or PROJECT

    if tool.startswith("mcp__"):
        if role == "lead" or any(fnmatch.fnmatch(tool, p) for p in agent_tools):
            sys.exit(0)
        block(f"Blocked: you are {role}, and {tool} isn't one of the team's tools "
              "(roles.json \"agent_tools\"). The user's own accounts are off limits to "
              "agents. If a task needs it, message the lead.")

    if tool == "Bash":
        targets, git_write, removed = bash_targets(inp.get("command", ""), cwd)
        if role != "lead" and re.search(r"(^|[\s/;&|])kit-(start|task|wait|lib)\b", inp.get("command", "")):
            block(f"Blocked: you are {role}. The claude-kit/bin/kit-* scripts start and message "
                  "agents, which only the lead does. Message the lead instead.")
        if git_write and role != "lead":
            block(f"Blocked: you are {role}. Only the lead runs git commands that "
                  "change files or history. Ask the lead instead.")
        paths = [rel(p, c) for p, c in targets]
        gone = {rel(p, c) for p, c in removed}
    else:
        p = inp.get("file_path") or inp.get("notebook_path")
        paths, gone = ([rel(p, cwd)] if p else []), set()

    paths = [r for r in paths if r is not None]
    if paths and role not in roles:
        # e.g. a helper subagent, or a typo in --agent. Reading is always fine.
        block(f"Blocked: role '{role}' is not in .claude/roles.json, so it may not change "
              f"project files. Valid roles: {', '.join(roles)}. Ask the lead.")
    for r in paths:
        if not allowed(role, r, everyone, roles):
            block(f"Blocked: you are {role} and '{r}' belongs to {owner_of(r, roles)}. "
                  "Don't work around this. If you need a change there, message the "
                  "lead (see your role file).")
    for r in paths:  # outbox/ only takes work a checker passed (taking things out is fine)
        ok = r.startswith("outbox/") and r not in gone and passed_in_outbox(r, checkers)
        if ok == "changed":
            block(f"Blocked: the work behind '{r}' changed after the checker's PASS (its "
                  "fingerprint no longer matches). It needs a re-check before it goes in outbox/.")
        if r.startswith("outbox/") and r not in gone and not ok:
            block(f"Blocked: '{r}' has no checker PASS. outbox/ only takes work whose checker "
                  "result ends with **Verdict:** PASS and names it under **Reviewed:** (if "
                  "roles.json lists \"checkers\", the brief's Owner must be one of them). "
                  "Run the review first, or give the user the working/ path and say it's unchecked.")
    notes = []
    for r in paths:
        name = r.split("/")[1] if r.startswith("outbox/") and r.count("/") >= 1 else ""
        if not name or r in gone or name in ("README.txt", ".gitkeep"):
            continue
        if not re.search(r"-v\d+(\.[^/]*)?$", name):
            stem, ext = os.path.splitext(name)
            if re.fullmatch(r"v\d+", stem):  # e.g. v2.tex inside a v2/ folder
                hint = f"paper-{stem}{ext}, named after the work, not just {name}"
            else:
                hint = f"{stem}-v2{ext}"
            block(f"Blocked: '{name}' in outbox/ needs its version number (e.g. {hint}). "
                  "Rename the working/ file too, so both have the same name. See WORKFLOW.md section 3.")
        base = re.sub(r"-v\d+(\.[^/]*)?$", "", name)
        try:
            with open(os.path.join(PROJECT, "CLAUDE.md"), encoding="utf-8") as f:
                linked = f"outbox/{base}-v" in f.read()
        except OSError:
            linked = False
        if linked and base not in notes:
            notes.append(base)
    if notes:  # allowed, with a reminder only the lead sees
        print(json.dumps({"hookSpecificOutput": {"hookEventName": "PreToolUse",
              "additionalContext": "Reminder from the file guard: " + ", ".join(notes) +
              " has a published link in CLAUDE.md. Republish it to the same link in this step "
              "(WORKFLOW.md section 3) and update the Project links entry."}}))
    sys.exit(0)


if __name__ == "__main__":
    data = {}
    try:
        data = json.load(sys.stdin)
        main(data)
    except SystemExit:
        raise
    except Exception as e:
        if who(data) != "lead":  # fail closed for agents: a broken guard must not switch off
            block(f"Blocked: the file guard hit an error ({e}). Usually .claude/roles.json "
                  "has a typo. Stop and message the lead; don't work around it.")
        # the lead only gets a warning, so it can still repair roles.json
        print(f"check_owner.py hook error (action allowed for the lead): {e}", file=sys.stderr)
        sys.exit(1)
