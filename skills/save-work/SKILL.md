---
name: save-work
description: Save the user's work with git in plain language - explain what changed, suggest a commit message, commit only after a yes. Use when the user says "save my work", "commit this", "back this up", or asks what changed since the last save.
---

# Save work (git in plain words)

Assume the user may be new to git. Explain everything in everyday words, one step at a time.

## 1. Look first
- Is this a git repository? (`git rev-parse --is-inside-work-tree`). If not, say so and ask
  whether to set one up (`git init`). Don't set it up without a yes.
- Run `git status` and `git diff --stat` (plus `git diff` on anything small enough to read).
- If this project has its own rules about who commits (e.g. a lead commits its own files,
  or "commit only when the user says so"), follow them.

## 2. Explain in plain words
- List what changed as "added / changed / deleted" with a few words each on *what* is
  different, not the raw diff.
- Flag anything that shouldn't be saved: passwords, keys, `.env` files, big downloads,
  temporary files. Suggest leaving them out (or adding them to `.gitignore`).

## 3. Propose, then wait
- Suggest which files to include and a short commit message that says what and why.
- Ask one yes/no question: "Save these with this message?" Commit only after a yes.

## 4. Never without asking (each time)
- Push, pull, or anything that talks to GitHub.
- Delete, undo or overwrite work: `reset --hard`, `checkout --`, `clean`, `rebase`,
  `commit --amend`, force-push, deleting branches.
- Working on the main branch is fine for a solo project. Branch only if the user wants to.

## 5. After
- Confirm in one line: what was saved, and that it's only on this computer (not on GitHub)
  unless it was pushed.
