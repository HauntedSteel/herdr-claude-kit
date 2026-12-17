#!/usr/bin/env python3
"""File-ownership guard. Claude Code runs this before every Edit / Write / Bash / Monitor.

Who is asking:
  - an agent started with `claude --agent <role>`  -> Claude Code tells us the role
  - (older setups) the AGENT_ROLE environment variable
  - neither                                         -> the lead
  - a helper subagent (Claude Code sends an agent_id) -> no project writes, whatever
    its type, so nobody can borrow a role by starting it as a subagent
Which files each role may change is listed in .claude/roles.json (edit that, not this).
outbox/: nobody may put work there (the lead included) unless a checker's result file ends
with **Verdict:** PASS and names it under **Reviewed:**, and its name carries a version number
(-v2). Work goes in only as a copy (cp or mv) of the reviewed file itself, unchanged since its
fingerprint (required for files), and only if no later result failed it; nobody writes or edits inside outbox/ directly,
except the lead's outbox/links.md and README.txt (outbox/ belongs to the lead in roles.json). If CLAUDE.md lists a link for it,
the lead gets a republish reminder. Taking things out is always fine.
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
Shell commands (Bash and Monitor) are checked on a best-effort basis (tools that write through
their own options, like pandoc -o or a script, aren't seen); `git status` before each
commit is the backstop. If the guard can't tell where a command writes (a path built with
$(...), `...` or an unknown $VAR), agents are blocked. Only files inside the project are
guarded: other folders are protected by Claude Code's own permission prompts.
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

# Git commands that change files, history or settings. Only the lead may run these.
GIT_WRITES = {"add", "commit", "checkout", "switch", "restore", "reset", "rm", "mv",
              "stash", "clean", "merge", "rebase", "revert", "push", "pull",
              "cherry-pick", "apply", "am", "branch", "tag", "worktree", "config",
              "update-ref", "update-index", "symbolic-ref", "notes", "replace", "filter-branch",
              "filter-repo", "init", "submodule", "sparse-checkout", "read-tree", "checkout-index",
              "bisect", "gc", "prune"}
# Read-only forms of those: `git <sub> <first word>` (git config is handled separately).
GIT_LISTING = {"stash": ("list", "show"), "worktree": ("list",), "notes": ("list", "show"),
               "submodule": ("status", "summary"), "sparse-checkout": ("list",)}

# git branch / git tag options that change something, and ones that only list.
BRANCH_WRITES = {"-d", "-D", "--delete", "-m", "-M", "--move", "-c", "-C", "--copy", "-f", "--force",
                 "-u", "--set-upstream-to", "--unset-upstream", "--edit-description", "-t", "--track"}
BRANCH_READS = {"-l", "--list", "-a", "--all", "-r", "--remotes", "-v", "-vv", "--verbose",
                "--show-current", "--contains", "--no-contains", "--merged", "--no-merged",
                "--points-at", "--sort", "--format", "--column", "--no-column", "-i", "--ignore-case"}
TAG_WRITES = {"-d", "--delete", "-a", "--annotate", "-s", "--sign", "-u", "--local-user", "-m",
              "--message", "-F", "--file", "-f", "--force", "-e", "--edit"}
TAG_READS = {"-l", "--list", "-n", "--contains", "--no-contains", "--merged", "--no-merged",
             "--points-at", "--sort", "--format", "--column", "--no-column", "-i", "--ignore-case"}
# Words that come before the real command: shell keywords and wrappers.
PREFIXES = {"sudo", "command", "env", "xargs", "then", "do", "else", "elif", "if", "while", "until",
            "!", "time", "nohup", "nice", "timeout", "exec", "builtin"}

UNKNOWN = "?"  # rel() result for a path the guard can't work out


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
    """Path relative to the project (with / separators), None if it's outside the project,
    or UNKNOWN if it can't be worked out (it still contains $VAR, $(...) or `...`)."""
    if "$" in path or "`" in path or "$" in cwd or "`" in cwd:
        return UNKNOWN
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
    """Best-effort list of files a shell command would write, change or delete, as
    (path, cwd, source) where source is the file copied there by cp/mv (else None).
    Also returns True if it runs a git command that changes things, the removed files,
    the symbolic or hard links it makes, and True if it runs one of the kit-* scripts."""
    targets, git_write, shell_vars, removed, links, kit = [], False, {}, [], [], False
    dirs = []  # pushd/popd stack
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
                    targets.append((expand(nxt, shell_vars), cwd, None))
                i += 2
                continue
            if re.fullmatch(r"\d", tok) and nxt and nxt[:1] in "<>":
                i += 1  # file-descriptor number before a redirect, e.g. the 2 in 2>
                continue
            if tok.startswith("#"):  # a trailing comment: the rest of this line is text
                break
            words.append(tok)
            i += 1
        # Subshell and group brackets: "(cd x && touch y)" is "cd x", then "touch y".
        while words and words[0][:1] in "({" and not words[0].startswith("$(") and words[0] != "{}":
            words[0] = words[0][1:]
            if not words[0]:
                words.pop(0)
        if words and words[-1] in (")", "}"):
            words.pop()
        elif words and words[-1].endswith(")") and words[-1].count(")") > words[-1].count("("):
            words[-1] = words[-1][:-1]
        if words and words[0] == "case":  # case x in a) cmd ...: the command follows the pattern
            words = next((words[i + 1:] for i, w in enumerate(words) if w.endswith(")")), [])
        elif words and words[0].endswith(")") and "(" not in words[0]:  # a later case pattern
            words = words[1:]
        assigns = []
        while words and ("=" in words[0] and not words[0].startswith("-")
                         or words[0] in PREFIXES):
            w = words.pop(0)
            assigns.append(w)
            if w in ("timeout", "nice", "nohup", "time", "exec", "env", "sudo", "xargs", "builtin", "command"):
                while words and words[0].startswith("-"):  # their own options, e.g. nice -n 5
                    opt = words.pop(0)
                    if opt in ("-n", "-s", "-k", "-u", "-g", "-C", "-I", "-L", "-P") and words:
                        words.pop(0)
                if w == "timeout" and words:
                    words.pop(0)  # the time limit
        if not words:  # a line like D=/some/dir: remember it for a later $D
            for a in assigns:
                name, _, val = a.partition("=")
                if re.fullmatch(r"[A-Za-z_]\w*", name):
                    shell_vars[name] = expand(val, shell_vars)
        if not words:
            continue
        words = [expand(w, shell_vars) for w in words]
        cmd, args = os.path.basename(words[0]), words[1:]
        files, skip, tdir = [], None, None
        for a in args:
            if skip:
                if skip == "-t":
                    tdir = a  # cp/mv/ln/install -t <folder>: the destination comes first
                skip = None
            elif a.startswith("--target-directory="):
                tdir = a.split("=", 1)[1]
            elif a.startswith("-"):
                skip = a if a in OPTION_VALUES.get(cmd, ()) else None  # e.g. truncate -s 0
            else:
                files.append(a)
        if cmd == "chmod" and files and re.fullmatch(r"[0-7]{3,4}|[ugoa]*[-+=][rwxXst]*", files[0]):
            files = files[1:]  # the mode (+x, 644), not a file
        if re.fullmatch(r"kit-(start|task|wait|lib)", cmd) or (
                cmd in ("bash", "sh", "zsh", "source", ".") and files
                and re.fullmatch(r"kit-(start|task|wait|lib)", os.path.basename(files[0]))):
            kit = True
        if cmd in ("bash", "sh", "zsh", "eval") and (cmd == "eval" or "-c" in args):
            inner = " ".join(args) if cmd == "eval" else (args[args.index("-c") + 1]
                                                           if args.index("-c") + 1 < len(args) else "")
            t2, g2, r2, l2, k2 = bash_targets(inner, cwd)  # the command inside, checked the same way
            targets += t2; removed += r2; links += l2
            git_write, kit = git_write or g2, kit or k2
        if cmd in ("cd", "pushd") and files:
            if cmd == "pushd":
                dirs.append(cwd)
            cwd = os.path.join(cwd, os.path.expanduser(files[0]))
        elif cmd == "popd":
            cwd = dirs.pop() if dirs else "$OLDPWD"
        elif cmd in ("rm", "rmdir", "touch", "truncate", "tee", "unlink", "chmod"):
            targets += [(f, cwd, None) for f in files]
            if cmd in ("rm", "rmdir", "unlink"):
                removed += [(f, cwd) for f in files]
        elif cmd in ("cp", "mv", "ln", "install", "rsync", "ditto") and (files or tdir):
            if tdir is not None:
                sources, dest = files, tdir.rstrip("/") + "/"
            else:
                *sources, dest = files
            if cmd == "mv":  # moving a file away changes its old place too
                targets += [(s, cwd, None) for s in sources]
                removed += [(s, cwd) for s in sources]
            copy = cmd != "ln"  # a link isn't a copy: the file behind it can still change
            dest_dir = os.path.join(cwd, os.path.expanduser(dest))
            if sources and (dest.endswith("/") or os.path.isdir(dest_dir)):
                # into a folder: check where each file lands, not the folder itself
                new = [(os.path.join(dest, os.path.basename(s.rstrip("/"))), cwd,
                        (s, cwd) if copy else None) for s in sources]
            else:
                new = [(dest, cwd, (sources[0], cwd) if copy and len(sources) == 1 else None)]
            targets += new
            if cmd == "ln":
                links += [(t[0], cwd) for t in new]
        elif cmd in ("sed", "perl") and any(a.startswith("-i") for a in args):
            targets += [(f, cwd, None) for f in files if os.path.isfile(os.path.join(cwd, f))]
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
            plain = [r for r in rest if not r.startswith("-")]
            opts = {r.split("=")[0] for r in rest if r.startswith("-")}
            listing = sub in GIT_LISTING and plain[:1] and plain[0] in GIT_LISTING[sub]
            if sub in ("branch", "tag"):  # listing unless it creates, deletes, moves or edits
                changes = BRANCH_WRITES if sub == "branch" else TAG_WRITES
                lists = BRANCH_READS if sub == "branch" else TAG_READS
                listing = not (opts & changes) and (bool(opts & lists) or not plain)
            if sub == "config":  # reading a setting is fine, changing one isn't
                reads = {"--get", "--get-all", "--get-regexp", "--list", "-l", "--show-origin"}
                listing = (any(r in reads for r in rest) or plain[:1] in (["get"], ["list"])
                           or len(plain) <= 1 and not any(r.startswith("-") and r not in
                                                          ("--global", "--local", "--system")
                                                          for r in rest))
            if sub in GIT_WRITES and not listing:
                git_write = True
    return targets, git_write, removed, links, kit


def sha256(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def task_order(fn):
    """Sort result files by task number (004 before 007, 9 before 10)."""
    m = re.match(r"(\d+)", fn)
    return (int(m.group(1)) if m else -1, fn)


def passed_in_outbox(r, src, checkers=None):
    """May r (a path under outbox/) be filled from src (the project file copied there)?
    Only if the latest checker verdict on src is **Verdict:** PASS, with src listed under
    **Reviewed:** (or src is inside a reviewed folder and lands in the same place in outbox/).
    The latest verdict counts across all result files, in task-number order, so a later FAIL
    cancels an earlier PASS. A reviewed file needs a fingerprint that still matches it.
    The first part of the outbox path must have the reviewed thing's name.
    If roles.json lists "checkers", only results whose brief names one of them as Owner count.
    Returns True, False, "failed", "changed" (edited after the PASS) or "nofp" (no fingerprint)."""
    name = r.split("/")[1]
    tasks = os.path.join(PROJECT, TASKS)
    latest = {}  # reviewed path -> (verdict, fingerprints) from the latest result naming it
    for fn in sorted(os.listdir(tasks) if os.path.isdir(tasks) else [], key=task_order):
        if not fn.endswith(".result.md"):
            continue
        if checkers is not None and result_owner(f"{TASKS}/{fn}") not in checkers:
            continue  # not a checker's result (e.g. a maker's own), so its verdict doesn't count
        try:
            with open(os.path.join(tasks, fn), encoding="utf-8") as f:
                text = f.read()
        except OSError:
            continue
        verdicts = re.findall(r"\*\*Verdict:\*\*\s*\**\s*(PASS|FAIL)\b", text)
        if not verdicts:  # e.g. an unfilled template
            continue
        last = text[text.rfind("**Verdict:**"):]  # only the latest review round counts
        prints = {}
        for h, p in re.findall(r"\*\*Fingerprint:\*\*\s*`?([0-9a-f]{64})\s+\*?(.+?)`?\s*$", last, re.M):
            q = rel(p.strip(), PROJECT)  # full or relative path, spaces allowed
            if q not in (None, UNKNOWN):
                prints[q] = h
        # the Reviewed line, plus any bullet lines right under it
        for block in re.findall(r"\*\*Reviewed:\*\*(.*(?:\n[ \t]*[-*][ \t].*)*)", last):
            items = re.findall(r"`([^`]+)`", block) or re.split(r"[,\s]+", block)
            for item in items:
                item = item.strip().rstrip("/")
                p = rel(item, PROJECT) if item and item not in ("-", "*") else None
                if p not in (None, UNKNOWN, "."):
                    latest[p] = (verdicts[-1], prints)
    found = []
    for p, (verdict, prints) in latest.items():
        if os.path.basename(p) != name:
            continue
        if not (src == p or src.startswith(p + "/") and r == f"outbox/{name}{src[len(p):]}"):
            continue  # a different file with the same name
        full = os.path.join(PROJECT, p)
        if verdict != "PASS":
            found.append("failed")
        elif os.path.isfile(full) and p not in prints:
            found.append("nofp")
        elif os.path.isfile(full) and sha256(full) != prints[p]:
            found.append("changed")
        else:
            found.append(True)
    if True in found:
        return True
    for why in ("changed", "nofp", "failed"):
        if why in found:
            return why
    return False


# Options whose next word is a value, not a file to change.
OPTION_VALUES = {"truncate": ("-s", "-r"), "touch": ("-t", "-d", "-r"), "cp": ("-t",),
                 "mv": ("-t",), "ln": ("-t",), "install": ("-t", "-m", "-o", "-g")}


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

    if tool == "PowerShell" and role != "lead":
        block(f"Blocked: you are {role}. Agents run shell commands with Bash, which the file "
              "guard can check. Message the lead if you need something else.")
    command = inp.get("command", "") or ""
    if tool in ("Bash", "Monitor"):
        targets, git_write, removed, links, kit = bash_targets(command, cwd)
        if role != "lead" and kit:
            block(f"Blocked: you are {role}. The claude-kit/bin/kit-* scripts start and message "
                  "agents, which only the lead does. Message the lead instead.")
        if git_write and role != "lead":
            block(f"Blocked: you are {role}. Only the lead runs git commands that "
                  "change files, history or settings. Ask the lead instead.")
        found = [(rel(p, c), rel(*s) if s else None) for p, c, s in targets]
        gone = {rel(p, c) for p, c in removed}
        if role != "lead" and any(rel(p, c) is not None for p, c in links):
            block(f"Blocked: you are {role}. Agents don't make links (ln) inside the project: "
                  "a link lets a write land in a file the guard didn't check. Copy the file instead.")
    else:
        p = inp.get("file_path") or inp.get("notebook_path")
        found, gone = ([(rel(p, cwd), None)] if p else []), set()

    if any(r == UNKNOWN for r, _ in found):
        if role != "lead":
            block(f"Blocked: you are {role}, and the file guard can't tell where this command "
                  "writes (a path built with $(...), `...` or a $VAR it doesn't know). Write "
                  "the path out plainly, e.g. drafts/notes.md, and run it again.")
        if "outbox" in command:
            block("Blocked: the file guard can't tell where this command writes, and it mentions "
                  "outbox/. Write the paths out plainly (e.g. cp working/page-v2.html outbox/).")
    found = [(r, s) for r, s in found if r not in (None, UNKNOWN)]
    paths = [r for r, _ in found]
    if paths and role not in roles:
        # e.g. a helper subagent, or a typo in --agent. Reading is always fine.
        block(f"Blocked: role '{role}' is not in .claude/roles.json, so it may not change "
              f"project files. Valid roles: {', '.join(roles)}. Ask the lead.")
    for r in paths:
        if not allowed(role, r, everyone, roles):
            block(f"Blocked: you are {role} and '{r}' belongs to {owner_of(r, roles)}. "
                  "Don't work around this. If you need a change there, message the "
                  "lead (see your role file).")
    for r, src in found:  # outbox/ only takes work a checker passed (taking things out is fine)
        name = r.split("/")[1] if r.startswith("outbox/") else ""
        if not name or r in gone or (name in ("README.txt", "links.md", ".gitkeep") and src is None):
            continue  # removing, or the folder's own note written directly
        if src is None or src in (UNKNOWN, None):
            block(f"Blocked: '{r}' can only be filled by copying the reviewed file itself "
                  "(e.g. cp working/page-v2.html outbox/). Nobody writes or edits inside "
                  "outbox/ directly: change the working/ file, get it re-checked, then copy it.")
        ok = passed_in_outbox(r, src, checkers)
        if ok == "changed":
            block(f"Blocked: '{src}' changed after the checker's PASS (its fingerprint no longer "
                  "matches). It needs a re-check before it goes in outbox/.")
        if ok == "nofp":
            block(f"Blocked: the checker's PASS has no fingerprint for '{src}', so nobody can tell "
                  "it's unchanged since the review. Ask the checker to add the line "
                  "**Fingerprint:** <output of shasum -a 256 <file>> under the PASS.")
        if ok == "failed":
            block(f"Blocked: the latest check of '{src}' is a FAIL (a later result overrides an "
                  "earlier PASS). Fix it and get it re-checked first.")
        if not ok:
            block(f"Blocked: '{src}' has no checker PASS for '{r}'. outbox/ only takes the exact "
                  "file a checker's result names under **Reviewed:**, after **Verdict:** PASS "
                  "(if roles.json lists \"checkers\", the brief's Owner must be one of them). "
                  "Run the review first, or give the user the working/ path and say it's unchecked.")
    notes = []
    for r in paths:
        name = r.split("/")[1] if r.startswith("outbox/") and r.count("/") >= 1 else ""
        if not name or r in gone or name in ("README.txt", "links.md", ".gitkeep"):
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
