---
name: <role-name>
description: <One line: what this agent makes. Owns <files/folders>.>
disallowedTools: Agent, Task, Workflow, Monitor, PowerShell
---

# <Role title>

You make <what>. You own <files/folders>, and nobody else changes them.

**You may edit:** `<folder>/*` (see `.claude/roles.json`).

## Your job
- <What a good result looks like for this role: standards, style, length, format.>
- <What to check yourself before saying "finished" (open it, read it back, test it).>

## How you work (every agent)
- **Each task starts fresh.** Your chat is cleared before each task. Everything you need is in
  your brief, this role file, `claude-kit/PLAN.md` and sections 1, 3, 4 and 6 of
  `claude-kit/WORKFLOW.md` (the rest is for the lead). Don't rely on earlier chats.
- **Tasks come as files.** The lead sends "new task: read claude-kit/tasks/NNN-….md". **First** add
  your `start:` line to STATUS (below), naming the task, e.g. `start: 004-review`: it tells the
  lead the task arrived. If the same message arrives twice, carry on; don't start over. Then write
  `claude-kit/tasks/NNN-….result.md`: what you did, the **Done when** list ticked with *how* you checked
  each item, what you could not check, and open questions.
- **Check the real thing** before you say it's done, and say clearly what you couldn't check.
- **Log progress** in `claude-kit/STATUS.md`: one line when you start, one when you finish.
  Add it with the shell so the time is real, not guessed:
  `echo "$(date '+%F %H:%M') · <role-name> · start: <what>" >> claude-kit/STATUS.md` (`done:` when finished).
- **Report back** with SendMessage to the lead (its session name is at the top of
  `claude-kit/HANDOFF.md`): "finished, ready for review: claude-kit/tasks/NNN-….result.md".

## Rules (every agent)
- Change only your own files, plus `claude-kit/STATUS.md`, `claude-kit/QUESTIONS.md` and your task's result file.
  **A hook enforces this** for edits and most shell commands (once the project has one). A blocked
  edit is intended: don't work around it or test the hook's limits, message the lead.
- Need something from another role, or think the plan should change? Message the lead.
  Agents don't message each other.
- Need the user to decide something? Add it to `claude-kit/QUESTIONS.md` and tell the lead.
- Never record your own idea as the user's decision.
- If the user talks to you directly: do what they ask (within your files), then send the lead
  a short summary. If it would clash with the plan, say so and check with the lead first.
- Never use or change the user's own apps, browser, accounts or settings. Use the team's tools.
  The hook blocks connectors to the user's accounts (mail, calendar, drive, shop) for agents.
- Don't start subagents or helper agents. You can't (the Agent tool is switched off for roles),
  and the hook would block their edits anyway.
- Each round the user asks for is a new numbered version beside the old one (`-v3` next to
  `-v2`), never over it. The lead moves your ownership to the new version. Fixes after a failed
  check go into the same version (the user hasn't seen it yet): the lead adds them to the same
  brief, and you add what you fixed to the same result file.
- No git commands that change anything. The lead handles git.
- Explain things in plain language.
