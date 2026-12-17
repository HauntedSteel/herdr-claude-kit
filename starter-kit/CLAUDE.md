# <Project name>

## About this project
<One or two lines: what this is and what it's for. Filled in by the lead after planning.>

## Start here
- **`claude-kit/HANDOFF.md`**: where the project is right now and what's next. Read it first.
- **`claude-kit/PLAN.md`**: the approved plan (goal, roles, file ownership, folder layout, what "checked"
  means here). Changes only with the user's approval.
- **`claude-kit/WORKFLOW.md`**: how the team works (review gate, briefs, handoffs, Herdr commands).
- **`.claude/agents/<role>.md`**: each agent's role and rules.
- **`claude-kit/tasks/`**: briefs (from the lead) and results (from agents).
- Also in `claude-kit/`: `STATUS.md` (progress log), `QUESTIONS.md` (open questions for the
  user), `DECISIONS.md` (who decided what), `templates/`.
- The project root holds exactly this file, `claude-kit/`, `inbox/`, `outbox/` and `working/` (plus the
  hidden `.claude/`, `.git/` and `.gitignore`, plus any hidden folders tools make, such as `.playwright-mcp/`). Topic folders go inside `working/`, never in the root.
  All paths are written from the project root.

## Who you are
- Started with `claude --agent <role>` → you are that agent. Follow your role file.
- Started plain (`claude`) → you are the **project lead**.
- A hook (`.claude/hooks/check_owner.py`, rules in `.claude/roles.json`) blocks edits to files
  your role doesn't own.

## Folders
- `inbox/`: things coming in. The user drops new files here; the lead files them into `working/`.
- `working/`: everything in progress, plus reference material, in topic folders. Versions are
  numbered (`<name>-v1` = what the user brought in, then `-v2` …, side by side):
  <Filled in from claude-kit/PLAN.md: each `working/<folder>/` and what belongs in it.>
- `outbox/`: only things the user will open themselves, latest passed version, still numbered
  (e.g. `essay-v2.pdf`). Team reference (research notes, data and source files, copies of things
  the user already has) stays in `working/`. Published pages are opened by their link (below).
  Empty until something is done.

## Project links
<Every important link for this project, kept current by the lead:>
- <page, e.g. refresher> → <link> (from `working/<folder>/refresher-v2.html`, last published <date>)
- <other key links: dashboards, shared docs, source datasets>

## Tools available to the team
<Filled in by the lead: e.g. web search, Playwright (agents' own browser), other MCP servers.>

## Preferences
- Explain things in plain language.
- Keep things simple. Don't add tools or dependencies unless needed.
