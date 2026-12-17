# Page rules for published pages

Copy this file to `claude-kit/page-rules.md` before the project's first page (WORKFLOW.md
section 3). The maker builds to these rules and the checker checks them. The lead owns the copy.

## Must (or the page breaks or is refused)
These are claude.ai's rules for published pages (Artifacts), from its publishing guide, checked
2026-12-17. If you publish somewhere else, replace them with that site's rules.
- One complete HTML file starting with `<!DOCTYPE html>`. All CSS and scripts inside it.
- **Nothing remote loads except fonts and libraries:** Google Fonts (fonts.googleapis.com,
  fonts.gstatic.com) and libraries from cdnjs.cloudflare.com, cdn.jsdelivr.net or unpkg.com.
  **Remote images don't load** (a picture linked from another site shows as broken). Images only
  as inline SVG or a few `data:` images in PNG, JPEG, GIF or WebP. Avoid images unless they do real work.
- No `fetch()` to other sites. Links to other sites are plain `<a href>`.
- No pop-ups (`alert`, `confirm`, `prompt`), printing or downloads: they're blocked. Offer a
  Copy button instead of a download.
- `<title>`: the page's own name, or two to four words in sentence case.
- Right after the title: `<meta name="claude:search" content="...">`, two to four plain
  sentences under 600 characters on what the page is and how it looks. No personal details
  beyond what the page itself shows.
- `<meta name="viewport" content="width=device-width, initial-scale=1">`.
- Works at 360–400 px wide and at about 700 px with **no sideways page scroll**: body margin 0,
  side margins at least 16 px, `min-width:0` on grid and flex children, every wide table in its
  own `overflow-x:auto` wrapper (or stacked rows on phones).
- **Light and dark:** the viewer sets `data-theme="dark"`, `"light"` or nothing on `<html>`.
  All three must read well, with an explicit page background
  (`:root{color-scheme:light dark;--bg:light-dark(...)}` plus `[data-theme]` overrides).
- Everything readable when the page loads: nothing waits for scrolling or clicking to appear
  (a collapsible `<details>` for long optional detail is fine).
- If there's a script: last in `<body>`, wrapped in `{ }`, so a script error can't blank the page.

## Look and writing
The design skill decides the look and the writing skill decides the words (WORKFLOW.md
section 3). Rules the user gives for this project go in the next section and win over both.

## This project's own rules
- <none yet>
