# herdr-claude-kit

Run any project, coding or not, with a small team of Claude Code agents: a **lead** you talk
to, and **makers** and **checkers** that each work in their own [Herdr](https://herdr.dev) tab,
where you can watch them and talk to them. Plus a **projects manager** that keeps every
project's rules in step and fixes how the teams work when something goes wrong.

```
your projects folder/
├── herdr-claude-kit/     ← this repo: the projects manager runs here
├── trip planner/         ← a project: its lead and team run here
└── essay/                ← another project
```

## How a project works
- **You plan with the lead first,** one question at a time. Nothing gets built until you say go.
- **Every piece of work is a written brief** to one agent, and comes back as a result file.
- **Nothing reaches you unchecked.** A checker reviews every draft. Only work with a passing
  review, and only things you'll open yourself, go to `outbox/`, your shelf (team notes stay in
  `working/`). Links you open, such as published pages, are listed in `outbox/links.md`. The safety hook enforces this against most slips: tools
  that write through their own options (such as `pandoc -o` or a script) aren't seen, and it can't
  stop a lead that deliberately fakes a review.
- **A safety hook** stops agents from changing files that aren't theirs, and blocks their
  connectors (MCP tools) except the ones you allow, so your mail, calendar or drive connectors are
  off limits to them. Shell commands are checked on a best-effort basis: an agent could still use
  a command-line tool you're logged into (such as `gh`). It guards only the project's own folder:
  other folders on your computer are protected by Claude Code's own permission prompts. Only the
  lead acts on your accounts, and only when you ask.
- **Handoffs:** the lead keeps a handoff note, so any session can be closed and picked up later.

The full playbook is [`starter-kit/claude-kit/WORKFLOW.md`](starter-kit/claude-kit/WORKFLOW.md);
the lead's setup steps are in [`GUIDE.md`](GUIDE.md).

## The projects manager
Type `pm` in any terminal: it starts Claude in this folder with the name `projects-manager`
(the same as `cd` here, then `claude -n projects-manager`), and it becomes the projects manager. The leads find it by that name, so keep it: without one, Claude
names the session itself and can rename it mid-session. When a lead notices a mistake
in how its team works, it reports it here. The manager proposes a fix, and once you say yes it
applies it to the starter kit and to every project at once. It's also where you make changes
across all projects, like giving every team a new tool or rule. Ask it "where is everything?"
for a short overview of every project: where each stands, what's next and what's waiting on you.

**For anything across all your projects, start Claude in `herdr-claude-kit`,** not in the
projects folder above it. A session there has none of the manager's instructions, and a
`CLAUDE.md` put there would be read by every project's lead as well.

## What you need
- [Claude Code](https://claude.com/claude-code), signed in.
- The [Herdr](https://herdr.dev) app. It runs your terminals and agents in tabs ("Herdr
  terminals") and comes with herdr-core, whose `hc` command the kit uses. Not Herdr TUI, which is
  a separate program. Check that `hc --version` works in a new terminal; if it doesn't, see
  Herdr's docs for putting `hc` on your PATH.
- Python 3 and git.
- macOS or Linux, with zsh or bash. Built and tested on macOS. (On Windows, the scripts may work
  in Git Bash, but that's untested.)
- Optional: the GitHub CLI (`gh`) for the `github-research` skill, and a browser tool for agents
  such as the Playwright MCP.

**Before you start:**
- **Several agents use your Claude plan several times as fast.** A team of three working at once
  uses roughly three times the usage of one session. Start small (one maker, one checker).
- **Leads report to the projects manager** with Claude Code's cross-session tools (ListAgents and
  SendMessage). If your Claude Code doesn't have them, pass the lead's report on to the manager
  yourself.

The kit is built for **Claude Code**. Herdr runs other agents too, but the kit's hook, agent
launching and handoffs use Claude Code features.

## Recommended: free research setup
Claude's built-in web search and page reading are thin for real research. These five free tools
give your leads and agents far better search, page reading, PDFs, papers, YouTube and Reddit, and
the kit's `research` skill tells them which to use when, cheapest first. **Strongly recommended.**
Run each line once in a terminal; `-s user` makes the tool work in every project.

| Tool | What it adds | Install |
|---|---|---|
| **Exa** | The main web search | `claude mcp add -s user --transport http exa https://mcp.exa.ai/mcp` |
| **Jina** | Reads any web page or PDF as clean text | `claude mcp add -s user --transport http jina https://mcp.jina.ai/v1` |
| **Firecrawl** | Hard pages, papers, US law, code search and data records | `claude mcp add -s user --transport http firecrawl https://mcp.firecrawl.dev/v2/mcp-oauth` |
| **youtube-transcript** | What's said in a YouTube video | `claude mcp add -s user youtube-transcript -- uvx --from git+https://github.com/jkawamoto/mcp-youtube-transcript mcp-youtube-transcript` |
| **reddit** | Reddit posts and comments | `claude mcp add -s user reddit -- npx -y reddit-mcp-server` |

- **Free, no cards:** Exa and Jina work with no account at a free rate limit. Firecrawl asks you
  to sign in once in the browser; its free plan gives 1,000 credits a month, and the `research`
  skill keeps use low. Optional: a free Exa or Jina account raises their limits.
- **youtube-transcript** needs [`uv`](https://docs.astral.sh/uv); **reddit** needs Node (`npx`).
  Without a Reddit login, reddit reads from a public archive of Reddit (most read tools work;
  "hot" and "top" lists are limited).
- **Check:** open a new terminal, run `claude mcp list`, and look for ✔ Connected next to each.
- **For agents:** add them to `agent_tools` in each project's `.claude/roles.json` (GUIDE.md
  Part 2b step 6). For reddit, add only its read tools: `mcp__reddit__get_*`,
  `mcp__reddit__search_reddit`, `mcp__reddit__browse_subreddit`.

**For projects that publish pages,** two free skills help pages look designed and read like a
person wrote them. The playbook tells page makers to use them when they're installed. Type these
lines in Claude (not the terminal), then restart Claude:

| Skill | What it adds | Install |
|---|---|---|
| **frontend-design** (Anthropic) | The look: type, color, layout | `/plugin install frontend-design@claude-plugins-official` |
| **humanizer** ([blader/humanizer](https://github.com/blader/humanizer)) | The writing: removes signs of AI text | `/plugin marketplace add blader/humanizer`, then `/plugin install humanizer@humanizer` |

## Install
```sh
mkdir -p ~/Projects && cd ~/Projects   # your projects folder: new projects are made next to the kit
git clone https://github.com/HauntedSteel/herdr-claude-kit
cd herdr-claude-kit && bash install.sh
```
`install.sh` checks the programs above (it installs nothing), adds the `newproject` command to
your shell, links the shared skills into `~/.claude/skills`, makes your private `local/` folder
and turns on the upload guard. Running it again is safe.

## Start a project
Open a new Herdr terminal and type:
```sh
newproject trip planner
```
It makes the folder, copies the starter kit in, sets up git and starts the lead, which asks what
the idea is. [`GUIDE.md`](GUIDE.md) Part 1 has the rest (files, ending a session, picking up again).

To start the projects manager: type `pm` in any terminal.
Already open without that name? Type `/rename projects-manager`.

## Your own preferences: `local/`
`local/guide-additions.md` is where your own preferences go: how you like to work, which tools
your teams may use, what's installed on your computer. Every new lead reads it after the guide,
and the projects manager reads it too. `local/` is git-ignored, so it never leaves your computer.
Ask the projects manager to fill it in with you.

If you push your copy of the kit to GitHub (for example, to share your own changes), list your
name, email, project names and so on in `local/private-words.txt`: the upload guard then stops any
push that contains one of them. It doesn't look inside images or PDFs, so check those yourself
before adding them. Words match inside longer words too, so avoid very short ones.
- **Your time zone** (as git writes it, e.g. `+0100`) is worth listing, because every commit
  records it. Then make your commits with `TZ=UTC0 git commit …` so they're written in UTC.
- **Before making a repo public,** run `bash scripts/check-public.sh --all`: it checks every commit
  on your branch, including ones already uploaded (a normal push only checks new ones).
- The guard runs as git's pre-push hook. If you've set a global `core.hooksPath` (some tools do),
  git won't run it: add `bash "<kit folder>/scripts/check-public.sh" "$@"` to that hook yourself.
- If your zsh uses `ZDOTDIR`, move the `newproject` line `install.sh` added to `~/.zshrc` into your
  own `.zshrc`.

Leads can read and change the kit folder (they're started with access to it, to read the guide).
That changes go through the projects manager is a rule they follow, not something the hook enforces.

## Updating
`git pull` in this folder updates the kit. Then ask the projects manager to bring the change
into your existing projects: it shows you what changes first. What's new in each update is in
[`CHANGELOG.md`](CHANGELOG.md).

## What's in here
| | |
|---|---|
| `CHANGELOG.md` | What's new in each update |
| `GUIDE.md` | What every new lead reads: setup and how to run the team |
| `starter-kit/` | Copied into each new project: rules, safety hook, scripts, templates |
| `newproject.zsh` | The `newproject` command |
| `install.sh` | Setup |
| `skills/` | `research`, `github-research`, `handoff`, `save-work`, `proofread` |
| `.claude/skills/kit-sync/` | How the manager applies a change to every project |
| `.claude/skills/overview/` | The manager's read-only overview of all projects |
| `scripts/check-public.sh` | Upload guard for your copy: stops pushes containing `local/` or your private words |
| `CLAUDE.md` | The projects manager's instructions |

## License
MIT. See [`LICENSE`](LICENSE).
