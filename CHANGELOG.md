# What's new

Newest first. To get an update: `git pull` in the kit folder, then ask the projects manager to
bring the changes into your existing projects (README, "Updating"). The full detail is in the
[commit history](https://github.com/HauntedSteel/herdr-claude-kit/commits/main).

## 2026-12-17
- **Leads start from what's on file.** When your files or the team's checked research already
  hold the material, a maker drafts it from them for you to cut and correct, and the lead asks
  only about what's missing, instead of interviewing you one question at a time.
- **Your links are in `outbox/links.md`.** Published pages, shared documents and useful outside
  links, one line each. Links to the team's own work are added only after they pass a check.
  Links only the team needs stay in the project's `CLAUDE.md`.
- **outbox/ only holds what you'll open yourself.** Checked research notes, data and source files
  and copies of things you already have now stay in `working/`. Published pages are opened by
  their link, so their files stay in `working/` too. The lead names each file it adds to outbox/.
- **`pm` starts the projects manager.** Type `pm` in any terminal instead of going to the kit
  folder and typing `claude -n projects-manager`. Open a new terminal (or run `source ~/.zshrc`) after updating.
- **Plans cover the full scope.** A lead plans everything you asked for, even if it looks too
  big, and says so. Cutting scope is your decision, never the lead's.
- **Better-looking, better-written pages.** For projects that publish pages: a new page-rules
  template (`claude-kit/templates/page-rules.md`); page makers use a design skill and a writing
  skill if one is installed (README lists two free ones); checkers flag pages that look generic
  or read like AI.
- **Overview of all your projects.** Ask the projects manager "where is everything?" for a short
  summary of every project: where it stands, what's next and what's waiting on you. It only reads.
- **New `research` skill.** Teaches every lead and agent how to research: pick a depth, use the
  cheapest tool that can do the job, check sources are current and original, keep notes, and split
  big research between researchers. Your own tools and lessons can go in a private
  `research-local` skill in `local/skills/`.
- **Free research setup, strongly recommended.** README has a new section with one-line installs
  for Exa, Jina, Firecrawl, youtube-transcript and reddit: much better search, page reading, PDFs,
  papers, YouTube and Reddit than Claude's built-in tools, all free.
- **Where to start the manager.** For anything across all your projects, start Claude in the kit
  folder, not the projects folder above it.
- `install.sh` also links your private skills from `local/skills/`. Run it again after updating.
- **Start the projects manager with a fixed name:** `claude -n projects-manager` (or type
  `/rename projects-manager` in an open one). Leads now look for that name. Before, they looked
  for the folder's name, which Claude can change mid-session, and then couldn't reach the manager.
- **Leads relay your answers in your own words,** quoted, and check a brief against the plan's
  goals. Twice a lead's paraphrase changed what you meant or left out a goal.
- **Fix:** the projects manager now finds a lead you renamed (a session name with spaces, like
  "Arknights project setup and planning"). Before, it wrongly said the name wasn't listed.

## 2026-12-03: first release
- The starter kit: a lead and a team of makers and checkers for each project, each in its own
  Herdr tab, with task briefs, a review gate and handoff notes.
- The projects manager, which keeps every project's rules in step.
- A safety hook that keeps each agent to its own files, and only lets checked work into `outbox/`
  (only a listed checker's PASS counts, and a later FAIL cancels it).
- An upload guard that stops a push containing your private files or words.
- Shared skills: `handoff`, `save-work`, `proofread`, `github-research`.
- MIT license.
