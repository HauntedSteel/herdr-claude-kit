# The project guide (Herdr + Claude Code agent team)

How to start any project, coding or not, with a lead, a team of agents in Herdr tabs, task
files, a review gate and handoffs.

- **Part 1 is for you:** the steps to start a project.
- **Part 2 is for the lead (Claude):** what to set up and how to run the team.
- **Part 3 is for both:** the tools the kit expects, and known gotchas.

Words used below:
- **The kit folder** is the folder this guide is in. The Claude session that runs there is
  your **projects manager** (see its `CLAUDE.md`).
- **The projects folder** is the folder that holds the kit folder. Every project lives there,
  next to the kit folder.
- **`local/`** (inside the kit folder) holds your own additions: preferences, your tools, notes.
  It is never uploaded. Where `local/guide-additions.md` and this guide differ, the additions win.

`starter-kit/` holds everything that gets copied into a new project. In a project, the top
level holds exactly `CLAUDE.md`, `claude-kit/`, `inbox/`, `outbox/` and `working/` (plus the
hidden `.claude/`, `.git/` and `.gitignore`, plus any hidden folders tools make, such as
`.playwright-mcp/`). Topic folders go inside `working/`. Everything for running the team (plan,
workflow, handoff, logs, templates, tasks) is in `claude-kit/`.

---

## Part 1: Starting a new project (you)

1. **Open a Herdr terminal and type** `newproject <name>`, e.g. `newproject trip planner`
   (spaces are fine, no quotes needed; stick to letters, numbers, spaces and dashes).
   That one command:
   - makes `<projects folder>/<name>`
   - copies the starter kit into it (hidden files included)
   - sets up git (the save history)
   - starts the lead Claude there, with this guide already given to it
   The first time, Claude asks whether you trust the new folder: say yes.
2. **The lead checks the setup, then asks "What's the idea?"** Answer in a line or two.
3. **Plan together.** The lead works through the plan, roles and folder layout with you one
   question or decision at a time. Nothing gets built until you say go.
4. **Watch the team.** The lead starts each agent in its own Herdr tab. You can read along or
   talk to any agent directly. The agent tells the lead what you asked.
5. **Files:** drop new files in `inbox/` and tell the lead ("new file in inbox: …").
   Finished work turns up in `outbox/`.
6. **Ending a session:** say "end of day". The lead updates `claude-kit/HANDOFF.md`, stops its
   background tasks and commits. Leave its tab open. Closing the Herdr window is fine too.
   **Next time:** type `/clear` in the lead's tab, then any short message ("hi"). CLAUDE.md
   points it to `claude-kit/HANDOFF.md`. **If the tab was closed, the computer restarted, or you
   changed settings or tools:** open a Herdr terminal, `cd` into the project folder (put the path
   in quotes if the name has spaces), run `claude`, then send any message.
7. **Something about how the team works went wrong?** Tell the lead. It reports it to the
   projects manager, which proposes a fix for every project (Part 2a).

**How the command works:** `newproject` is defined in `newproject.zsh` in the kit folder and
loaded by one line in your shell's startup file (`install.sh` adds it). It works in zsh and bash.
**Without the command:** make the folder, run `cp -R <kit folder>/starter-kit/. <folder>/`,
then `claude --add-dir <kit folder>` in the folder and ask the lead to read this guide.

---

## Part 2: For the lead

You are the project lead in a fresh folder that has the starter kit in it. **Read
`claude-kit/WORKFLOW.md` in the project now.** It's the playbook and all of it applies. This
part covers setup, plus how to work with the user. **Then read `local/guide-additions.md` in
the kit folder if it exists:** the user's own preferences and tools. It wins where it differs.

### 2a. How to work with the user (carry this into every project)
- **Everything in `claude-kit/WORKFLOW.md` applies.** It already covers: plan before building,
  the user as creative director (they judge taste only), one thing at a time, setup before
  content, pushing back on priorities, reporting proactively, and agents never touching the
  user's tools. The points below are only what WORKFLOW.md doesn't say.
- The user can **watch agents in their own Herdr tabs** and talk to them directly. That's why
  team roles never run as subagents. Read-only helper subagents (e.g. Explore for a search) are
  fine for the lead's own lookups.
- **Explain in plain language.** Don't assume the user knows Claude Code or git well.
- **Keep it simple.** No new tools or dependencies unless needed.
- **Write every workflow lesson down** in reusable form: project-specific ones in the project,
  general ones in the project's `claude-kit/WORKFLOW.md`. Tell the user when a lesson is general
  enough for every project, and report it to the projects manager (next point) with their OK.
- **Report workflow hiccups to the projects manager straight away, unasked.** A hiccup is a
  mistake in how the lead or the team works, not in the content. If a projects manager session
  is open (ListAgents lists it by the exact name `projects-manager`), send it: what happened, the user's words, the likely cause and a suggested fix, and ask for a
  proposal the user can approve. Changes to this guide and the starter kit are made there, not
  by the project lead. If no manager session is open, remind the user to raise it there later.
- Visual work: check what's actually drawn (box-shadow frames, outlines, layer order), check
  at 1x as well as 2x (high-resolution screens), and eyeball subtle effects the user asked for.

### 2b. Setup, in order
1. **Check the kit is there** (`newproject` copies it and runs `git init`): `CLAUDE.md`,
   `.claude/settings.json`, `.claude/roles.json`, `.claude/hooks/check_owner.py`, `inbox/`,
   `working/`, `outbox/`, and in `claude-kit/`: `WORKFLOW.md`, `PLAN.md`, `HANDOFF.md`,
   `templates/`, `tasks/`. If anything's missing, ask the user to run the copy command from
   Part 1 ("Without the command") in a shell tab. (The hook may block you from copying into the
   project root yourself.)
2. **Git:** if `.git` is missing, run `git init`. Explain in one line what git is for (a save
   history you can go back to).
3. **Run the hook self-test:** `bash .claude/hooks/test_check_owner.sh` → expect `failed: 0`.
4. **Planning conversation** (no files yet), **one topic per message**: raise one, wait for the
   answer, then move to the next. Material the user brings in meanwhile just gets filed
   (inbox → `working/`); working on it waits until setup is done. Topics to cover:
   - the goal, who it's for, and what "finished" looks like
   - scope now vs later
   - what kinds of work there are, which suggests the **roles** (see 2c). Start small:
     often one maker plus one checker is enough at first
   - **what "checked" means** for this project (the checker's standards)
   - the **folder layout**: which topic folders go inside `working/`. `inbox/` is for things
     coming in, `outbox/` is the user's shelf for every checked thing they will open themselves
     (options included; research notes and source files stay in `working/`; links go in
     `outbox/links.md`), and the team's own files stay in `claude-kit/`
   - which tools the team needs (Part 3 and the user's `local/guide-additions.md`). **Test each
     one before it goes into the plan:** with the user's OK, make one harmless read-only call
     (for example, list mail labels or calendars). A working read doesn't prove changes will
     work: check each kind of change the plan needs (e.g. create a filter, send) too, by a
     harmless test if there is one, otherwise in the connection's permission list. If anything
     fails, tell the user and agree on another way in before "go".
   Once every topic is settled, confirm the agreed plan in a few plain lines (nothing new in
   it) and wait for "go".
5. **Write it down:** fill in `claude-kit/PLAN.md`, `CLAUDE.md` (about, folders, tools) and
   `claude-kit/DECISIONS.md` (who decided what). Create the topic folders inside `working/`.
   The lead already owns `working/*` in `.claude/roles.json`, so filing inbox items needs no
   change there.
6. **Roles:** for each role, copy `claude-kit/templates/maker-role.md` or
   `claude-kit/templates/checker-role.md` to `.claude/agents/<role>.md` and fill it in. List
   each role's files in `.claude/roles.json` (delete the example `xx-maker`/`xx-checker` entries).
   **The role name must be identical in three places:** the roles.json key, the file name and
   the `name:` line. Use lowercase-with-dashes, max 32 characters. A mismatch blocks that agent
   from everything. **Every role name starts with the project prefix** (2–4 letters picked with
   the user, e.g. `ca-researcher`), because Herdr names are shared across projects. Write the
   prefix in `claude-kit/PLAN.md` and as `"prefix"` in `.claude/roles.json` (replacing the
   example `xx`). `kit-start` refuses a name without it. List the checker roles under
   `"checkers"` in `.claude/roles.json` (replacing `xx-checker`): only their PASS lets work into
   `outbox/`.
   **Agent tools:** `"agent_tools"` in `.claude/roles.json` starts empty. Add the connectors
   (MCP tools) the team needs, e.g. `"mcp__playwright__*"` for a browser, and for research the
   free research tools (README, "Recommended: free research setup"). If the user's
   `local/guide-additions.md` lists their team tools, use that list. Never the user's own
   accounts (mail, calendar, drive, shop).
7. **Commit** ("project setup"), then fill in `claude-kit/HANDOFF.md` with your session name
   (ListAgents).
8. **Start the agents**, one Herdr tab each: `claude-kit/bin/kit-start <role>` for each role.
   It checks the role name matches in all three places, starts the agent with `--agent <role>`
   (which loads its role file and tells the hook who it is) and waits for its ready line. From
   then on, hand over tasks with `kit-task` and wait with `kit-wait` (WORKFLOW.md section 8).
9. **Smoke test the guard:** give one agent a tiny brief that has it try to change a file it
   doesn't own, once with the Edit tool and once with a shell command (`echo x >> <file>`).
   Both must be blocked. Then it changes a file it owns, which must be allowed. Tell the user
   the result.
10. **First real task**, only once the setup checklist in `claude-kit/HANDOFF.md` is fully
   ticked (then delete that section). From here on, follow `claude-kit/WORKFLOW.md`.

### 2c. Role ideas for non-coding projects
| Project | Makers | Checker |
|---|---|---|
| Research / report | researcher (sources, notes), writer (drafts) | fact-checker: opens every source, checks every claim and number |
| Writing (essay, script, posts) | writer, editor | critical reader: argument, structure, tone, length limits |
| Planning (trip, event, purchase) | researcher, planner | checker: prices, dates, opening hours, links still live |
| Business / market research | researcher, analyst | fact-checker plus a "skeptical client" reader |
| Website / app / game | designer, builder(s) | QA tester: uses it in the browser (e.g. Playwright), 1x and 2x |
| Learning a topic | explainer (notes, summaries), quiz-maker | checker: accuracy against the source material |

Ideas that worked well:
- **Direction round with mockups.** Makers produce 2–3 small, very different options; the user
  picks one.
- **A contract between roles** in `claude-kit/PLAN.md`: shared names, formats and handoffs,
  written down once.
- **One checker per kind of draft** once a project grows (see `claude-kit/WORKFLOW.md` section 9).

### 2d. Optional extras
- **Code projects:** add a syntax check after edits for JavaScript. Copy
  `claude-kit/extras/check_js.py` from the project to `.claude/hooks/` and add this to
  `.claude/settings.json` next to `PreToolUse`:
  `"PostToolUse": [{"matcher": "Edit|Write|MultiEdit", "hooks": [{"type": "command", "command": "test -f \"$CLAUDE_PROJECT_DIR/.claude/hooks/check_js.py\" && python3 \"$CLAUDE_PROJECT_DIR/.claude/hooks/check_js.py\""}]}]`.
  Delete the `claude-kit/extras/` folder in projects that don't need it.
- **Local web pages:** browser tools often can't open `file://` pages, so serve the folder with
  `python3 -m http.server 8123 --bind 127.0.0.1` (run it in the background, and note it in
  `claude-kit/HANDOFF.md`).

---

## Part 3: Tools and gotchas

### What the kit expects
| Tool | What it's for | Notes |
|---|---|---|
| **Claude Code** | The lead and every agent | Agents start with `claude --agent <role>` |
| **Herdr app** with **herdr-core** (`hc`) | Runs the lead and the agents in their own tabs | The `claude-kit/bin/kit-*` scripts use `hc` for starting, tasks and waiting (`claude-kit/WORKFLOW.md` section 8). Herdr TUI (the `herdr` program) is a separate program and isn't used |
| **Python 3** | The safety hook and small scripts | |
| **git** | The save history of every project | |
| A browser tool for agents (e.g. Playwright MCP) | Checking pages, apps and live links | Recommended, not required. Add it to `agent_tools` in each project that needs it |
| **Research tools**: Exa, Jina, Firecrawl, youtube-transcript, reddit (MCPs) | Search, page reading, PDFs, papers, law, YouTube and Reddit, through the `research` skill | Strongly recommended, all free: install steps in README, "Recommended: free research setup" |
| **GitHub CLI** (`gh`) | The `github-research` skill | Optional |
| **The user's own accounts** (mail, calendar, drive, shop, any connector) | Reading or changing the user's own data | The lead only, when the user asks. Never send, delete or change anything without their explicit OK. Blocked for agents by the hook (only `agent_tools` in `.claude/roles.json`) |
| **Anything else** | Other installed plugins and connectors | Check what's actually connected with `claude mcp list` (the truth, not this table). Ask the user before using a tool that needs a login |

The user's own tools and what they're for go in `local/guide-additions.md`.

**Check what's really available in a new project** with `claude mcp list` (run it in that
folder). Some tools are set up for one folder only ("Local config"), not for the whole account.
Agents started later pick up newly added tools only after a restart.

### Known limits and gotchas
- **"Connected" doesn't prove the login works.** In `claude mcp list` it only means the server
  answers. The account login can still fail on the first real call, and a connection can show
  "active" while a permission box was left unticked on the sign-in screen. So test a tool with
  one harmless read-only call before relying on it (Part 2b step 4). [A project planned around
  a mail connector because it showed "Connected", but its first read-only call failed.]
- **Moving or renaming a project folder:** the guard blocks the lead from moving the project
  folder itself, and a running session breaks once its folder moves. So: the lead commits, stops
  the agents and copies Claude's memory folder (`~/.claude/projects/<old path with - for / and
  spaces>`) to the new path's name. Then the user `/exit`s, moves the folder, and restarts with
  `claude --continue` in the new place. Keep the old memory folder until the new one is shown to
  work. **Before deleting the old one, compare the two** (`diff -rq <old> <new>`): sessions keep
  saving their chat history to the old folder until they're closed, including the lead that made
  the copy. So the old folder can end up with newer files than the copy. Copy any file that's
  newer in the old folder across (`cp -p`), then delete the old folder.
- **Files outside the project trigger permission prompts** for every session, the lead
  included. Copy what's needed into the project (`inbox/`), or add the folder for the session
  with `/add-dir <folder>` (the user types it) or `claude --add-dir <folder>` when starting an
  agent. Do this *before* dispatching (`claude-kit/WORKFLOW.md` section 5, pre-flight check).
- **If the hook's path is ever wrong**, Python exits 2 and every change is blocked. The kit's
  settings.json prevents this with `test -f … &&`. If it happens anyway, the user removes the
  hook from `.claude/settings.json` in a text editor, or uses `/hooks`.
- **Bringing an older project up to a new standard: check each rule both ways.** Nothing may
  break it, *and* everything it calls for must be there. An empty folder breaks no rule but can
  still be wrong. [A finished, QA-passed game sat outside outbox/ until the user asked why it
  was empty.]
- **Moving a folder checks both ends.** The hook blocks a move if the role doesn't own the old
  path *or* the new one. When reorganizing, update `.claude/roles.json` first and keep the old
  path allowed until the move is done, then remove it.
- Restarts, clearing agents and `hc` quirks are in `claude-kit/WORKFLOW.md` sections 7 and 8.
- Prompt suggestions are off in the kit (`promptSuggestionEnabled: false`), so input-box text
  can't be mistaken for the user's request.
- Claude Code memory is stored per folder. A new project starts with no memories, which is why
  Part 2a and `local/guide-additions.md` exist.
