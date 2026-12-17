---
name: overview
description: A short read-only summary of every project - where each stands, what's next, what's waiting on the user, and when it last moved. Use in the projects manager session when the user asks "where is everything?", "what's waiting on me?", for a status of all projects, or what to work on next.
---

# Overview of all projects

Read-only. You report; each project's lead runs its own work.

## 1. Gather the facts
Run `python3 .claude/skills/overview/overview.py` from the kit folder. For each project it prints
the handoff's lead name and date, the last `STATUS.md` line, open questions, unsaved files, the
outbox, and the handoff sections on where things stand, what's next and what's waiting on the user
(first lines only; `--full` prints them whole). It also flags projects that aren't set up and
handoffs that may be out of date. Don't read whole handoffs unless a project needs a closer look.

Only if the user asks which leads are open: run ListAgents and the lead finder, as in kit-sync
step 3. Never decide who is open by eye.

## 2. Write the summary
- **Waiting on the user first:** open questions and anything a handoff lists as waiting on them,
  with any due dates. Then projects with recent work, then quiet or paused ones, in one line each.
- **A few plain lines per project:** where it stands, the next step, what it needs from the user.
  Not the script's output, and no file paths unless asked.
- **Say how fresh it is:** each project is only as current as its own notes. Give the handoff date
  when it's old, and say when the script flags a handoff that may be out of date.
- **Mention, briefly:** a project that isn't set up, and a large pile of unsaved work (the lead
  commits it when the user says so).
- If the user wants something done in a project, say which lead to ask. Offer to message that lead
  for them, and send only after a yes.

## 3. Never
- Edit, commit or delete anything in a project, or move work between projects.
- Run a project's tasks or message its agents. The lead does that.
