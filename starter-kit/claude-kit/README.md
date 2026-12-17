# Starter kit

The `newproject <name>` command copies the starter kit into a new project folder for you, next
to the kit folder. By hand: `cp -R <kit folder>/starter-kit/. <new project folder>/` (the `/.`
also copies the hidden `.claude` folder). Then follow `GUIDE.md` in the kit folder. The lead
fills in the placeholders during planning and can delete this README.

**Layout.** The project root holds exactly `CLAUDE.md`, `claude-kit/`, `inbox/`, `outbox/` and
`working/`, plus the hidden `.claude/`, `.git/` and `.gitignore`, plus any hidden folders tools make, such as `.playwright-mcp/` (Claude Code only finds
`CLAUDE.md` and `.claude/` in the root). Topic folders go inside `working/`. Everything for
running the team is in `claude-kit/`.

| File | What it is |
|---|---|
| `CLAUDE.md` | Read by every session at start. The lead fills in the about, folders and tools |
| `.claude/settings.json` | Turns on the guard hook and turns off prompt suggestions |
| `.claude/roles.json` | Who may change which files (edit per project) |
| `.claude/hooks/check_owner.py` | The guard. Blocks a role from editing files it doesn't own |
| `.claude/hooks/test_check_owner.sh` | Self-test: `bash .claude/hooks/test_check_owner.sh` |
| `.claude/agents/` | Role files go here (`<role>.md`); start agents with `claude --agent <role>` |
| `inbox/` | Things coming in from you. The lead files them into `working/` |
| `working/` | Everything in progress, plus reference material, in topic folders |
| `outbox/` | Your shelf: everything checked that you will open yourself (read, choose from or use). It goes there automatically. Team notes stay in `working/`. Links you open are in `outbox/links.md` |
| `claude-kit/WORKFLOW.md` | The playbook: review gate, briefs, handoffs, Herdr commands |
| `claude-kit/PLAN.md` | Template for the approved plan (goal, roles, folders, what "checked" means) |
| `claude-kit/HANDOFF.md` | Where things stand, for the next lead session |
| `claude-kit/STATUS.md`, `claude-kit/QUESTIONS.md`, `claude-kit/DECISIONS.md` | Progress log, questions for you, who decided what |
| `claude-kit/templates/` | Role (maker / checker), brief and result templates |
| `claude-kit/extras/` | Optional add-ons, e.g. `check_js.py` (syntax check for code projects). Delete if not needed |
| `claude-kit/tasks/` | Briefs and results |
