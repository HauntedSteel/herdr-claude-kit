---
name: kit-sync
description: Apply an approved change to the kit (WORKFLOW.md rules, the safety hook, the lead's scripts) and keep every copy identical across the starter kit and each project. Use whenever a kit or WORKFLOW rule is added, changed or removed in the projects manager session.
---

# Kit sync

Paths below are relative to the kit folder (where this skill lives). The projects are the
folders next to it that contain `claude-kit/WORKFLOW.md`.

## 0. Before editing
- The user must have approved the exact wording (approval may be relayed by a project lead).
  No approval yet: propose the wording and stop.
- Check the copies match **before** the change (step 2). If they already differ, tell the
  user and fix that first, one thing at a time.

## 1. The copies
List the projects: `ls -d ../*/claude-kit/WORKFLOW.md`. In each project, these files are
**byte-identical** to the starter kit's (the master):
- `claude-kit/WORKFLOW.md`
- `.claude/hooks/check_owner.py` and `.claude/hooks/test_check_owner.sh`
- `claude-kit/bin/kit-lib.sh`, `kit-start`, `kit-task`, `kit-wait`
- `claude-kit/templates/*` (projects copy them into role files and briefs, but don't edit the
  templates themselves). Older projects may still have earlier versions: bring them up to date in
  a sync, with the user's OK.

Not synced: `claude-kit/extras/` (optional; projects that don't need it delete it).

Role files, `CLAUDE.md`, `settings.json` and `roles.json` in projects are customized: edit them,
never overwrite. The user's personal rules go in `local/guide-additions.md`, never in the kit.
After a hook change, run `bash starter-kit/.claude/hooks/test_check_owner.sh`, then the same
self-test in each project.

## 2. Edit, then diff
- Make the same edit in every copy (anchor on a unique line; stop if it isn't unique).
- Before copying a file into a project, check `git status` there: if that file has uncommitted
  changes, skip the project and tell the user.
- Diff each project copy against the master: `diff -q <master> <copy>`.
- Report "all copies match" only after every diff is clean.

## 3. After
**First find the leads, with the script, never by eye.** Run ListAgents, then
`python3 .claude/skills/kit-sync/find-leads.py <<'EOF'` with the full ListAgents output pasted in
(heredoc, then `EOF`). It finds each project's lead terminal through its agents' Herdr "parent"
and its workspace, checks whether Claude runs there, and matches the handoff name exactly.
- **LEAD RUNNING, name listed:** message that session.
- **LEAD RUNNING, name not listed:** the lead restarted without updating HANDOFF.md. Message every
  session of that project, first line "For the lead of <project>:" (the workflow's own method), and
  tell the user the name is stale.
- **no lead running:** only then say so, and show the user the script's line for it.
- Don't use the `cwd` in `hc ls`: it is the shell's start folder and can name another project.
  [Two names were compared by eye and the user was told no lead was open while one was; a
  cwd-based recount then wrongly called two other leads open, one of them the manager itself.]

Then:
- **A project with a lead running:** the lead commits its own files. Message it: what changed,
  which files, that they match the starter kit, and to commit when the user says so.
- **A project with no lead running:** ask the user whether to commit from here, only the synced
  files, after checking `git status` in that project. Ask each time.
- **The kit folder itself:** commit only when the user says so, each time.
- Tell the user in a few lines: what changed, where, that copies match, who was told.
