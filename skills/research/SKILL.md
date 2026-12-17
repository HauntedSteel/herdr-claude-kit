---
name: research
description: How to research well - pick a depth, use the cheapest tool that can do the job (web pages, PDFs, papers, law, Reddit, YouTube), keep paid credits low, check sources are current and primary, and split big research between researchers. Use whenever a task needs looking something up, finding sources, checking facts, comparing options, or reading a web page, paper, Reddit thread or video.
---

# Research

**If a `research-local` skill is installed, load it too.** It holds this computer's own tools,
budgets and lessons, and wins where the two differ.

## 1. Before searching
- **Get today's date first** (`date`). Search for "now", not for the year you assume.
  [A question about a game's "current" meta needed this season's sources, not older ones.]
- **Pick a depth** and say which:
  - *Quick* (a fact, a definition): 1–2 sources, a few minutes.
  - *Standard* (most questions): 3–5 sources, two that agree on each key point.
  - *Deep* (a decision, a report): plan first, 3+ sources per main claim, notes saved to a file,
    and the result goes to a checker. Big topics are split between researchers (section 5).
- **For standard and deep: write the sub-questions down first**, and when you'll stop
  (e.g. "two independent sources agree" or "no new information in the last three searches").

## 2. Pick the cheapest tool that can do the job
The recommended setup is five free tools: **Exa, Jina, Firecrawl, youtube-transcript and reddit**
(install steps in the kit's README, "Free research setup"). Use the first tool in the row that is
installed. **Claude's built-in web search and fetch are the last resort:** they return less than
these tools. If you have to fall back to them, say so.

| Need | Use first | Then, if that fails |
|---|---|---|
| Web search | Exa `web_search_exa` (free tier) | `firecrawl_search` |
| Read one page | Jina `read_url` (free, works without a key) | Exa `web_fetch_exa`, then `firecrawl_scrape` (hard pages: JavaScript, bot blocks, screenshots, structured fields) |
| Check a key fact | Search with **two different engines** (e.g. Exa and `firecrawl_search`) | Two engines agreeing counts as two sources; one engine twice counts as one |
| Read a PDF | Download it (`curl -L -o`) into its own new folder and read it locally (Read tool, `pages`) | `firecrawl_scrape` only if the download fails (login, blocked) |
| YouTube: what's said in a video | `youtube-transcript` MCP (free, local) | Firecrawl library: `youtube-com`, `videos/video_transcript` (paid) |
| Reddit posts or comments | `reddit` MCP (free) | None: normal fetches of reddit.com are blocked |
| Research papers (biomedical, arXiv) | `firecrawl_research_search_papers`, then `firecrawl_research_read_paper` | `firecrawl_search` with `categories: ["research"]` |
| US law and regulation | `firecrawl_gov_search` | Check issuer, jurisdiction and version before citing |
| Code, repos, GitHub issues | The `github-research` skill (`gh` CLI, free) | `firecrawl_developer_search` when keywords fail (semantic, paid) |
| The user's own apps (mail, calendar, drive…) | Their connector, **lead only and only when the user asks**. Agents never touch the user's accounts | None |
| Many records of one kind (companies, prices, filings…) | Firecrawl library: `alexandria_library_search`, then `alexandria_library_read` | `firecrawl_search` + scrape |

- **Look properly before you improvise.** In Firecrawl's library, list the folders for the site
  (`find /library -path "*<site>*"`) rather than grepping a narrow phrase. Don't download raw files
  from signed or expiring links yourself: use the tool built for the job.
  [A transcript provider was missed by a narrow search, then a raw caption download was blocked.]
- **A list that loads by JavaScript comes back empty** ("Loading…"). Find where the list comes from and
  query that instead.
  [herdr.dev's plugin page showed nothing; it indexes the GitHub topic `herdr-plugin`, which `gh` searched in one call.]
- **`firecrawl_scrape` can fail with "Structured content does not match the tool's output schema".** That's a
  tool bug, not the page: read it with Jina instead.
- Videos often hold the newest information (game metas, launches, talks). Search results only show
  their titles, so read the transcript when it matters.
- **Paid tools (like Firecrawl) are for what only they do** (code, law, papers, data records, crawling or
  mapping a site) and for pages the free tools can't get.
- **A tool that says it's rate-limited or out of credit:** move to the next tool in the row and tell the user once.
- **Jina without a key:** `read_url`'s `question` option does nothing, so you always get the whole page.
  For many pages at once, `curl -s https://r.jina.ai/<url>` in a shell loop saves space; keep to
  **20 pages a minute** (`sleep 3` between pages), the limit without a key.
- **Exa's page reader is a good second choice** when Jina's page is cluttered.
- **Don't quote numbers from search snippets**, since they can be out of date. Open the page and take the
  number from there. [A snippet showed a lower count than the page itself.]

## 3. Paid credits
- Paid tools share **one budget across every session** on the computer. Each Firecrawl result shows
  `creditsUsed`; `firecrawl_credit_usage` shows the balance (the dashboard lags).
- **If a free way gives the same result, use it.**
  [Reading one PDF through Firecrawl cost 38 credits. Downloading and reading it locally was free.]
- Before anything big (crawls, many pages, `firecrawl_agent`), say roughly how many credits it will
  take and get the user's OK.

## 4. Check what you found
- **Current?** Look for a date on the page itself. A current-sounding title can be years old.
  [A "Season 10 tier list" ranked high but described a meta from years earlier.]
- **Right product and version?** Check the source is about what the user actually runs. Similar names hide
  different products.
  [A "Herdr plugins" link was for Herdr TUI; the Herdr app's add-ons are "mods" tagged `herdr-mod`.]
- **Original?** Prefer the primary source (the paper, the law, the official notes, the creator's own
  video) over a summary of it. Summaries are leads, not evidence.
- **Independent agreement?** Two sources copying each other count as one. If good sources disagree,
  say so instead of picking one silently.
- **Do the links work?** Open every link you cite and check it says what you claim.
- **What couldn't you check?** Say so plainly.

## 5. Keep it in files (standard and deep)
- In a project, save notes and the source list in `working/research/<topic>/` as you go
  (`sources.md`: title, site, date, link, what it supports). A long session or a restart then loses nothing.
- **Notes layout:** one section per key question, each with:
  - *Takeaway:* 1–2 sentences.
  - *Findings:* one fact per line, each with its link. Sources that disagree go on the same line
    ("…; contradicted by [B](link)").
  - *Inferences:* what you conclude from the findings, kept apart from them.
  - *Gaps:* what you couldn't find or check, and why. A fact with no source goes here, never in Findings.
- Deep research is a draft like any other: it goes to the checker before the user sees it.

### Splitting deep research
When a deep topic has separate parts (several options, regions, or angles), split it:
- **Write the parts down first,** so they don't overlap and nothing is missed. Usually 3; one if
  the topic doesn't split. Give each researcher its part, its key questions, any limits (dates,
  place) and the notes file to fill in.
- **In a project:** the researchers are the team's own agents, one brief each, so the user can
  watch them in Herdr. Team agents can't start helpers. Helper subagents are only for the lead's
  own lookups, and can't write project files, so the lead saves what they report.
- **Outside a project:** send read-only helper subagents (Agent tool) at the same time, one per part.
  Tell each to read this skill first and to send its notes back in the layout above; you save them.
- **Paid credits are shared:** say up front roughly how many the whole split will use.
- **At most one extra round** for a real gap, then write it up from the notes.

## 6. Report
- Lead with the answer, then the sources (title, site, date, link).
- Mark anything uncertain, stale or single-source. Say which depth you used.
