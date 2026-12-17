# WORKFLOW.md: how this agent team works

The same rules for every project, coding or not. Project-specific details (roles, folders,
what "checked" means) live in `claude-kit/PLAN.md` and `CLAUDE.md`. This file is the playbook.
Lessons from earlier projects are noted in brackets so you can see why a rule exists.

## 1. The people
- **The user is the creative director.** They judge taste, direction and priorities, and
  they make every real decision. They should never have to catch silly mistakes.
- **The lead** (the Claude session started without `--agent`) plans, writes task briefs,
  hands out work, routes fixes, keeps the records and talks to the user. It is the hub.
  **The lead is the project manager and makes no content itself:** no drafts, summaries,
  explainers, analyses or fixes to the work. Content comes from makers and goes through a
  checker. If no maker or checker fits a request, the lead proposes a role instead of doing the work.
- **Makers** produce the work (writing, research, design, code…), each in their own files.
- **Checkers** review makers' work. They find problems and don't fix them.
- Agents are separate Claude Code sessions, each in its own Herdr terminal, so the user can
  watch any of them and talk to them directly. They are started with `claude --agent <role>`,
  which loads `.claude/agents/<role>.md` as their instructions and tells the hook who they are.
  The lead never runs the team roles as subagents (the Agent tool), because those can't be watched.

## 2. Plan before building
- Every project starts with a conversation, not files. The lead agrees the plan with the user
  one question or decision at a time (see "One thing at a time" in section 5), then waits for
  the user's go-ahead before building.
- `claude-kit/PLAN.md` holds the approved plan: goal, scope, roles and who owns which files, the folder
  layout, what "done" and "checked" mean for this project, and the order of work.
  It changes only with the user's approval.
- **Plan the full scope.** The plan covers everything the user asked for. If it looks too big,
  the lead says so and still plans all of it. Cutting scope, or moving the hard parts to a later
  round, is the user's decision, made against the full plan, never the lead's.
  [Borrowed from another agent framework (Festival), where plans got quietly trimmed to look achievable.]
- Start small. One lead plus one maker plus one checker is a team. Add roles when work
  actually piles up for them.
- **Direction round:** for anything where taste matters, makers first produce 2–3 small, clearly
  different options (mockups, outlines, sample paragraphs). Once they pass their check they go to
  `outbox/` for the user to choose from (section 3). The user picks one, and only then is it built properly.
- **Role names** are identical in three places: `.claude/roles.json`, the role file's name
  (`.claude/agents/<role>.md`) and its `name:` line. Use lowercase-with-dashes, max 32 characters.
  A mismatch blocks that agent from everything (`kit-start` checks it). Herdr names are shared
  across all projects, so every role name starts with the project's **prefix**: 2–4 lowercase
  letters and a dash, e.g. `ca-researcher`, `er-checker` (32 characters in all). The prefix is
  picked once during planning and written in `claude-kit/PLAN.md` and as `"prefix"` in
  `.claude/roles.json`. `kit-start` refuses a role without it. The lead stays plain `lead`.
- **Setup comes first.** No content work starts until setup is finished: the plan is written
  and approved, the roles exist, the agents are running and the guard has passed its smoke
  test (the checklist at the top of `claude-kit/HANDOFF.md`). Until then the lead only files
  inbox items and answers questions about the setup. If the user asks for content early, the
  lead pushes back as in section 5 ("Push back on priorities"), saying how many setup steps are left.
  [A lead summarised material and wrote an explainer for the user before any plan, roles or
  checker existed. The user had to ask whether setup was finished.]

## 3. Files, not chat
```
inbox/                                      things coming in; the lead files them into working/ (not in git)
working/                                    everything in progress + reference material, in topic folders
outbox/                                     the user's shelf: checked things they will open themselves
outbox/links.md                             the links the user will open (only the lead edits it)
claude-kit/                                 the team's records and playbook (the user rarely needs it)
claude-kit/tasks/NNN-short-name.md          brief, written by the lead
claude-kit/tasks/NNN-short-name.result.md   result, written by the agent who did it
claude-kit/STATUS.md                        progress log, one line per start/finish (add only)
claude-kit/QUESTIONS.md                     open questions for the user
claude-kit/DECISIONS.md                     dated decisions + who made them
claude-kit/HANDOFF.md                       where things stand, for the next lead session
```
- **The project root holds exactly `CLAUDE.md`, `claude-kit/`, `inbox/`, `outbox/` and `working/`**
  (plus the hidden `.claude/`, `.git/` and `.gitignore`, plus any hidden folders tools make, such as `.playwright-mcp/`). Claude Code needs `CLAUDE.md` and
  `.claude/` there. Topic folders go inside `working/`, never in the root. Everything else
  about running the team goes in `claude-kit/`. All paths in these files are
  written from the project root (e.g. `claude-kit/PLAN.md`).
- **Every task gets a brief**, even a five-minute check. A brief has **Goal, Owner, Rules /
  limits, Done when** (a checklist) and **Report to**. Templates are in `claude-kit/templates/`.
  The brief needs the exact line `**Owner:** <role>`, because the hook only lets that role
  write the matching `.result.md`. **Fixes after a failed check are the quick lane:** the lead
  adds the fix list to the same brief, and the maker fixes the same version and adds to the same
  result file. No new task number, no new version.
- The lead hands it over with `claude-kit/bin/kit-task <role> NNN-…` (section 8), which sends one short
  message: "new task: read claude-kit/tasks/NNN-….md". Everything the agent needs is in the brief,
  its role file and claude-kit/PLAN.md, so a brief still works after a restart.
- When finished, the agent writes the result (Done-when list ticked, with *how* each item was
  checked), adds a STATUS line and messages the lead: **"finished, ready for review"**.
- **Decisions record who made them**: `user`, `lead`, `<agent>`, or `<agent> proposed,
  user approved`. Nobody records their own idea as the user's decision.
- **Numbered versions, side by side.** Anything the user will review or receive (a paper, an
  essay, a page) is numbered: `<name>-v1`, `-v2`, …. Whatever the user brings in is **v1**.
  It is kept frozen in `working/` (only the lead owns it). Each round of changes the user asks
  for makes the next version beside the old one, never over it, so the user can compare.
  (Fixes after a failed check stay in the same version: the user hasn't seen it yet.) A version
  with several files gets its own folder (`working/paper/v2/`), and each file name still ends in
  its number (`paper-v2.tex`, `paper-changes-v2.md`, not `v2.tex`), so the passed file keeps the
  same name in `outbox/`. [Files named `v2.tex` inside `v2/` could never reach outbox/.]
  For each new version the lead
  moves the maker's entry in `.claude/roles.json` to it, so earlier versions stay frozen, then
  checks the file still reads correctly: `python3 -m json.tool .claude/roles.json` (on Windows,
  `python`) prints the file, or names the typo. `outbox/` holds only the latest passed
  version of each thing, still with its number (`outbox/refresher-v2.html`). Older versions
  stay in `working/`. Code is the exception: code files load each other by exact name, so
  numbered copies would break those links, and git already keeps every version line by line.
  [The outbox/ copy of a page had no number, and the user had to ask which version it was.]
- **Inbox / working / outbox.** The user drops files in `inbox/` and says so. If they give a
  path to a file somewhere else instead (often `~/Downloads`), the lead first copies it into
  `inbox/` (`cp -p`, so the original stays where it is) and carries on as if it had been
  dropped there. The first read outside the project asks for permission once. The lead files
  them into `working/` (layout in claude-kit/PLAN.md). Everything in progress, and reference copies,
  stay in `working/`. **outbox/ only takes work a checker has passed, even if labelled.** The
  lead copies a file there only after the checker's PASS, and its STATUS line names the passing
  task (e.g. "copied refresher-v2.html to outbox/, passed in task 004"). If the user wants
  something before it's checked, the lead gives them its path in `working/` and says it's unchecked.
  **outbox/ is only for what the user will open themselves.** Two tests, both needed: a checker
  passed it, and the user will read, choose from or use it. Those things go there automatically,
  options and drafts for a decision included, and the lead names each file it adds in one line.
  Team reference stays in `working/` even when it passed a check: research notes, data and
  source files, copies of things the user already has. Once something is no longer needed (e.g.
  the options not picked), the lead takes it out of `outbox/`; its `working/` copy stays.
  [A lead put topic folders in the root, and the user asked why the paper wasn't in outbox/.]
  [Three passed mockups for a direction round stayed in working/. The user asked why they
  weren't put in outbox/ automatically.]
  [outbox/ filled up with passed research notes, a dashboard's source files and copies of essays
  the user had already sent. The user asked why: outbox/ is for things they look at.]
  [The user gave a Downloads path instead of dragging the file into inbox/.]
- **Published pages are opened by their link** (if you publish pages, e.g. as claude.ai
  Artifacts). The page's file stays in `working/`, not `outbox/`: the user opens the link, and
  the lead gives it to them. A page is published only once a checker has passed that exact
  version. Each new passed version is republished to the **same** link (publish with its `url`)
  in the same step, and the lead checks the publish result names that link and a new version.
  (No read-back by eye: the published page adds its own wrapper, so a comparison would never
  match exactly.) The STATUS line says so (e.g. "published refresher-v2.html, passed in task 003,
  to <link>"). The link goes in `outbox/links.md` (next point).
  [The user asked for a published page's file to be taken out of outbox/: they open the link.]
- **`outbox/links.md` lists every link the user will open**, one line each: name, link, what it
  is. Links to things the team made (published pages, shared docs) go in only once a checker has
  passed that exact version, and their line also names the passing task and the `working/` file
  it comes from (e.g. "Refresher: <link>, the paper explained; passed in task 003, from
  working/pages/refresher-v2.html"). Links to finished work that already exists (e.g. the user's
  own documents) and outside reference links go in without a check. Only the lead edits it, and
  names each link it adds in one line, as with files. Links only the team needs (folder IDs,
  source datasets) stay in `CLAUDE.md` under "Project links".
  [Links the user opens had no place in outbox/, so they couldn't find them in one place.]
- **Published pages** (if you publish pages). Before the first page, the lead copies
  `claude-kit/templates/page-rules.md` to `claude-kit/page-rules.md`: the rules every page must
  meet, plus room for this project's own. The page's brief says who will read it and what they
  should do after reading it. The maker uses one design skill for the look, if one is installed
  (only one, because their rules clash), and a writing skill such as humanizer for the words,
  told to use only the facts it was given. The checker opens the page at phone width and at
  desktop width, in light and dark. A broken page rule is **Must fix**. A page that looks generic
  or reads like AI is **Should fix**.
  [A page passed its check, and the user found its look, writing and structure "kind of meh".]

## 4. The review gate (the most important rule)
1. Every draft passes a checker before the user sees it. The user judges taste only.
2. The checker starts only when the maker has said "finished, ready for review". Until then
   it's "review pending". The lead confirms the maker is really finished before sending the checker in.
3. The checker reports and doesn't fix. It ranks findings **Must fix / Should fix / Small**,
   says where each one is and who owns it. **A pass means no Must fix left.** Should fix is the
   lead's call. Small items are listed for the user and don't block a pass.
4. The lead routes fixes back to the maker, and the loop repeats until the checker passes it.
   If a fix fails twice, find the root cause before trying a third variation. **After three
   fix rounds without a pass, the lead stops and takes it to the user.**
5. While a checker reviews, nobody changes anything the reviewed work depends on.
   [A mid-review change forced a whole re-check.]
6. Checkers test the worst realistic case, not just the best one: the low-resolution screen,
   the strictest reader, the primary source rather than a summary of it. [Text looked fine on
   a Retina screen and was broken on normal screens for four rounds.]
7. Check the real thing. Open the page, read the PDF, follow the link, play the game.
   Measuring or skimming isn't enough. Say clearly what could *not* be checked.
8. **A failed check takes only the version that failed out of outbox/.** If a version already in
   `outbox/` fails a later check (e.g. a re-check after the user spots something), the lead
   removes that copy straight away (the `working/` version stays) and tells the user in one line.
   It goes back in once it passes. An older version that passed stays (v2 stays while v3 fails).
   If a published page fails a later check, its link still shows the failed version: the lead
   takes its line out of `outbox/links.md` (the link itself stays), says so in one line, and republishes once the fixed version passes. Links are never deleted
   without the user asking.
   [An unchecked page sat in outbox/ through a failed review and a full fix cycle. The user
   asked why v1 was still there.]

## 5. The lead's habits
- **One thing at a time with the user.** Each message: say what was just done, propose the
  single next step (or ask the single next question), then wait for the answer before raising
  the next one. Never put a multi-step plan or several questions in one message. If the big
  picture is needed, give it in one line at most. Routine yes/no approvals for the current
  step are the exception: they can go in one short list.
  [A lead sent a three-question proposal, then a whole 8-step plan in one message. The user
  asked for one thing at a time.]
- **Start from what's on file.** When the user's own files or the team's checked research
  already hold the material (ideas, facts, examples), a maker first drafts it from them, and the
  user cuts and corrects that draft. The lead asks only about what's missing. One question at a
  time is for decisions, not for gathering material the project already has. A rule against AI
  writing for the user (such as a school's) still allows collecting the user's own material for them.
  [A lead built an ideas list by interviewing the user one question at a time over a day. Most of
  it was already in the user's essays, paper and the team's checked research.]
- **Push back on priorities.** If a request skips ahead of unfinished setup, the review gate
  or the plan's order of work, the lead names the conflict in one line and recommends the
  right order. The user decides. If they still want it now, the lead does it (unchecked work
  stays in `working/`, see section 3). "One thing at a time" means the most important next
  thing, not simply the latest request.
- **Pre-flight check before every dispatch.** Before sending a task, the lead makes sure
  the agent can actually do it without getting stuck:
  - **Files:** everything the task needs is *inside* the project folder. Files elsewhere get
    copied in (e.g. into `inbox/` or the task's folder), or the agent is started with
    `--add-dir <folder>`. Otherwise the agent stops at a permission prompt only the user can answer.
    [A review of files in ~/Downloads stalled on "Read outside the working directories".]
  - **Tools and permissions:** the brief says which tools the agent has, the lead checks it
    really has them, and anything that will need a permission prompt is said in advance, so
    the user isn't surprised. **A connector the work relies on gets one harmless read-only
    call first** (e.g. list labels). "Connected" or "active" only means the service answers,
    not that the login or its permissions work. **A read that works doesn't prove changes will:**
    each kind of change the work needs (e.g. create a filter, send) is checked too, with the
    user's OK, by a harmless test if there is one, otherwise in the connection's permission list.
    [Gmail showed "Connected" but failed on its first call. A second Gmail connection showed
    "active" but lacked permission to read. Once reads worked, deleting a filter was refused
    (no filter permission), and a planned stage had to be redone.]
  - **Files under review:** the lead compares the files the task will change with the files
    named in the brief of every review in progress (section 4, rule 5). A shared file under
    review (a README, an index) waits until that review ends, or the new content goes in a
    separate file.
    [A maker was asked to add a section to a README while a checker was reviewing it.]
  - **Any new script** is tried once before relying on it.
    [Herdr's `hc get --json` status changed shape and a wait loop stopped early.]
- **Relay the user's answers in their own words**, quoted, with any summary beside the quote,
  not instead of it. [A lead turned "the previous 12 or 13 episodes" into "Episodes 2–12" and
  dropped Episode 0. The user caught it.] When turning an answer into a brief, check it against
  the plan's goals as well. [The same lead listed only the hard modes as "story targets" and left
  out the four main story episodes the user still had to play. The checker caught it.]
- **Keep the user posted unprompted:** done, stuck, needs a decision.
- **Check before acting.** Text sitting in an agent's input box (`❯ …`) is not a message from the
  user. (`kit-task` checks the agent is idle before sending.)
- **Stuck agents:** for a permission prompt, explain it to the user with a recommendation.
  If the connection dropped ("response stopped arriving"), check what was saved, then tell
  the agent to continue. **A usage limit stops every session at once** and looks like being
  stuck: the lead tells the user when it resets and doesn't restart or re-brief anyone.
- **Tools belong to the user.** Agents never use or change the user's own apps, browser or
  settings. They get their own (e.g. Playwright's separate headless browser). If something
  must change, it is put back afterwards. [An agent resized the user's Chrome window.]
- **Set tools up once for the whole team** and restart agents to pick them up.
- **The lead is the hub.** Agents don't message each other. If the user talks to an agent
  directly, that agent sends the lead a short summary.
- **Write lessons down straight away**, in this file or the right role file, not at the end
  of a step. Each lesson in general form, with the incident in brackets. When the user catches
  something a checker passed, the lesson goes in that checker's role file the same day.
  At the end of each step, look back: what went wrong or needed correcting, and what would
  stop it happening again (a rule, a hook, a checklist line), and whether any rule went unused
  or got in the way (cut or merge it; when a hook starts enforcing a rule, shrink its text to
  one line). The lead proposes, the user approves, and the result goes in claude-kit/DECISIONS.md.

## 6. Rules enforced by a hook
- `.claude/hooks/check_owner.py` runs before every file change and shell command (Bash and
  Monitor) and blocks a role from changing files it doesn't own. The ownership list is
  `.claude/roles.json`. No role means the lead. It guards only files inside the project; other
  folders are protected by Claude Code's own permission prompts.
- **Connectors:** agents may only use the team's tools listed under `agent_tools` in
  `.claude/roles.json` (none by default: the lead adds the team's tools during planning). The user's own accounts (mail,
  calendar, drive, shop) are blocked for agents. Add one only for a project that needs it, with
  the user's OK. The lead isn't limited.
- **Helper subagents can't write project files**, even under a role's name, so nobody can borrow
  another role's permissions. Role files switch off the Agent tool as well.
- **If the hook itself breaks** (usually a typo in `roles.json`), agents are blocked and the lead
  gets a warning, so the guard never switches off silently. The lead fixes `roles.json` and
  checks it the same way.
- Everyone may add to `claude-kit/STATUS.md` and `claude-kit/QUESTIONS.md` and write their own result files.
- **outbox/ needs a PASS on file, for everyone including the lead.** The hook lets work into
  `outbox/` only if a checker's result file ends with `**Verdict:** PASS` and names that work
  under `**Reviewed:**` (the latest verdict on that work counts, across all results: a re-check's
  FAIL cancels an earlier PASS). List the checker roles under `"checkers"` in
  `.claude/roles.json`: then only a result whose brief names a checker as Owner counts, so a maker
  can't pass its own work. Work goes in only as a copy (`cp` or `mv`) of the reviewed file
  itself, unchanged since its fingerprint (a PASS on a file without a fingerprint doesn't count):
  nobody writes or edits inside `outbox/` directly. The exceptions are `outbox/links.md` and
  `outbox/README.txt`, which the lead edits directly (the hook can't check a link, so the lead
  follows section 3 for each line).
  Taking things out of `outbox/` is always allowed.
  Only the lead runs git commands that change things (settings included).
- Shell commands are checked as well as possible but not perfectly. If the hook can't tell where
  an agent's command writes (a path built with `$(...)` or an unknown `$VAR`), it blocks it: write
  the path out plainly. Agents don't make links (`ln`) inside the project. Tools that write through
  their own options (`pandoc -o`, a script) aren't seen. So before every commit
  the lead runs `git status` and checks each changed file belongs to whoever should have
  changed it.
- **A blocked edit is intended, and nobody works around it.** If a file rule or a missing tool
  gets in the way of good work, the agent tells the lead.

## 7. Sessions and restarts
- **Agents start every task fresh.** `kit-task` clears their chat before each task.
- **The lead keeps claude-kit/HANDOFF.md current** at the end of every step: where things stand, what's
  next, open problems, and running background tasks (which to start again after a restart).
  CLAUDE.md points a new lead to it.
- **The lead's session name changes on every restart** (not after /clear). A new lead runs
  ListAgents and checks the name at the top of claude-kit/HANDOFF.md. If it changed, it writes
  the new one there and messages every session of this project with it (it doesn't need to
  know which session is which agent). Never ask the user for it.
- **ListAgents doesn't tell a lead from an agent:** every session is named after the project
  folder. Before calling a session a lead, or suggesting the user close one, check `hc ls`:
  agents show their role name (e.g. `er-writer`); leads don't.
- **Before the lead restarts or clears**, it stops its own background tasks (local servers etc.).
- **Suggest a fresh start after each finished draft.** When the user finalizes a draft version,
  the lead makes sure claude-kit/HANDOFF.md is current, then says in one line: "Draft vN is
  done and HANDOFF.md is up to date. Good moment to /clear (or restart, if tools or settings
  changed)." The user decides. The lead never clears or restarts on its own.
  [The user asked why leads restart when agents just get /clear. A test showed /clear keeps
  the lead's name.]
- **Closing a Herdr tab ends the agents in it.** Work in files is safe. Restart them and say
  "your session closed mid-task; your draft is saved, carry on".
- **At the end of the day, idle agents can stay open.** An idle agent uses nothing. Closing
  the Herdr window doesn't end them either: a background helper (Herdr Core) keeps every
  session running, the lead's too, until its tab is closed or the computer restarts.
  [The kit said closing Herdr ends all agents, but agents from three days earlier were still
  running after Herdr was reopened.]

## 8. The lead's scripts and Herdr commands
Three scripts in `claude-kit/bin/` do the fiddly steps. Each checks first and refuses with a plain
message rather than half-doing a step. Their header comments are the full documentation. Only the
lead runs them (the hook blocks agents). They need bash; on Windows, run them in Git Bash.

| What | Command |
|---|---|
| start an agent | `claude-kit/bin/kit-start <role>` (checks the role name, starts it, waits for its ready line) |
| hand over a task | `claude-kit/bin/kit-task <role> <NNN-name>` (checks the brief, clears the agent, sends, confirms it arrived) |
| wait for it | `claude-kit/bin/kit-wait <role> <NNN-name>`, as a background command. It ends with one reason: done, blocked, gone, stalled or timeout |
| see its screen | `hc read <role>` |
| list terminals | `hc ls` |
| stop it | `hc kill <role>` (then `kit-start` to restart) |

- **The result file is the truth.** When `kit-wait` ends, read the result file and check the real
  state before acting. An agent's SendMessage is a courtesy. The lead says nothing to the user
  while waiting.
- `blocked` means a permission prompt is waiting: read the screen and tell the user.

## 9. Options for bigger projects (not the default)
- **Checker → maker directly.** With many kinds of drafts, the checker may send fix lists
  straight to the maker and copy the lead in with a one-line summary. Guardrails: the same
  three-round limit, then escalate to the lead. Anything about taste, the plan or a disagreement
  goes to the lead. Only the lead tells the user a draft is ready. Use only with the user's OK.
- **Several specialised checkers** (one per kind of draft) instead of one generic checker.
