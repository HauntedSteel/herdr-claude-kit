#!/usr/bin/env bash
# Sets up herdr-claude-kit on this computer. Safe to run again: it only adds what's missing.
#   bash install.sh
# What it does:
#   1. Checks the programs the kit needs (it installs nothing itself).
#   2. Adds one line to your shell's startup file so the `newproject` command works.
#   3. Links the kit's skills, and your private ones in local/skills/, into ~/.claude/skills
#      (an existing skill with the same name is left alone).
#   4. Makes local/guide-additions.md and local/private-words.txt, your private files (never uploaded).
#   5. Turns on a check that stops `git push` if anything private is about to be uploaded.
set -u
KIT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)"
ok(){ printf '  ok    %s\n' "$*"; }
note(){ printf '  note  %s\n' "$*"; }
miss(){ printf '  MISSING  %s\n' "$*"; missing=1; }
missing=0

echo "1. Programs"
command -v claude >/dev/null && ok "Claude Code" || miss "Claude Code: https://claude.com/claude-code"
command -v hc >/dev/null && ok "Herdr (hc)" || miss "Herdr app with herdr-core (hc): https://herdr.dev"
command -v python3 >/dev/null && ok "Python 3" || miss "Python 3 (the safety hook needs it)"
command -v git >/dev/null && ok "git" || miss "git"
command -v gh >/dev/null && ok "GitHub CLI (optional)" || note "GitHub CLI (gh) not found: optional, only the github-research skill needs it"

echo "2. The newproject command"
case "$(basename "${SHELL:-}")" in
  zsh) rc=("$HOME/.zshrc") ;;
  bash) rc=("$HOME/.bashrc")   # terminals that start bash as a login shell (macOS) read .bash_profile
        if [ "$(uname)" = Darwin ] || [ -f "$HOME/.bash_profile" ]; then rc+=("$HOME/.bash_profile"); fi ;;
  *) rc=() ;;
esac
line="source \"$KIT/newproject.zsh\""
if [ "${#rc[@]}" = 0 ]; then
  note "Unknown shell (${SHELL:-none}). Add this line to its startup file yourself: $line"
fi
for f in ${rc[@]+"${rc[@]}"}; do
  if grep -qF "$KIT/newproject.zsh" "$f" 2>/dev/null || grep -qF "\$HOME${KIT#"$HOME"}/newproject.zsh" "$f" 2>/dev/null; then
    ok "already in $f"
  else
    printf '\n# newproject <name>: new project from herdr-claude-kit\n%s\n' "$line" >> "$f"
    ok "added to $f (open a new terminal to use it)"
  fi
done

echo "3. Skills"
mkdir -p "$HOME/.claude/skills"
for s in "$KIT"/skills/*/ "$KIT"/local/skills/*/; do
  [ -d "$s" ] || continue
  s="${s%/}"; name="$(basename "$s")"; dest="$HOME/.claude/skills/$name"
  if [ -L "$dest" ] && [ "$(cd "$dest" && pwd -P)" = "$(cd "$s" && pwd -P)" ]; then ok "$name (linked)"
  elif [ -e "$dest" ] || [ -L "$dest" ]; then note "$name: you already have a skill with this name, left it alone"
  else ln -s "$s" "$dest" && ok "$name (linked)"; fi
done

echo "4. Your private additions"
mkdir -p "$KIT/local"
if [ -f "$KIT/local/guide-additions.md" ]; then
  ok "local/guide-additions.md exists"
else
  cat > "$KIT/local/guide-additions.md" <<'EOF'
# Guide additions for this user (private: local/ is never uploaded)

Read after GUIDE.md. Where they differ, this file wins. Fill in what applies, delete the rest.

## How I work
- (e.g. "I'm new to git, explain in plain words", "British spelling", "one question at a time")

## Agent tools for every project (GUIDE.md Part 2b step 6)
- (the connectors agents may use, e.g. "mcp__playwright__*")

## Tools set up on this computer
- (what each is for, and any rules, e.g. "Gmail: lead only, never send without asking")
EOF
  ok "made local/guide-additions.md: fill it in, or ask the projects manager to"
fi
if [ -f "$KIT/local/private-words.txt" ]; then
  ok "local/private-words.txt exists"
else
  cat > "$KIT/local/private-words.txt" <<'EOF'
# Your private words, one per line (case doesn't matter). If you ever push this kit to GitHub,
# the upload guard stops any push that has one of them in a file, a file name, a commit message,
# a tag, or a commit's name, email or time zone. Lines starting with # are notes.
# Add e.g. your real name, your email, your computer's name, your project names, and your
# time zone as git writes it (+HHMM or -HHMM; see `git log -1 --format=%ad`). If you add it,
# commit with: TZ=UTC0 git commit ...  (so your commits are written in UTC instead).
EOF
  ok "made local/private-words.txt: add your private words to it"
fi

echo "5. Upload guard"
if [ -d "$KIT/.git" ]; then
  hook="$KIT/.git/hooks/pre-push"
  if [ -e "$hook" ] && ! grep -q "scripts/check-public.sh" "$hook"; then
    note "you already have a pre-push hook, left it alone. Add this line to it: bash \"$KIT/scripts/check-public.sh\" \"\$@\""
  else
    printf '#!/bin/sh\nexec bash "%s/scripts/check-public.sh" "$@"\n' "$KIT" > "$hook" && chmod +x "$hook" \
      && ok "git push now runs scripts/check-public.sh first"
  fi
else
  note "not a git folder, skipped"
fi

echo
if [ "$missing" = 1 ]; then echo "Install the missing programs above, then run this again."
else echo "Done. Open a new terminal, then: newproject <name>. Start the projects manager with: cd \"$KIT\" && claude"; fi
