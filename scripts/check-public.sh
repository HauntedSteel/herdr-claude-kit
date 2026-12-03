#!/usr/bin/env bash
# Upload guard: run by `git push` (install.sh turns it on) or by hand: bash scripts/check-public.sh
# By hand with --all: checks every commit on the current branch, even ones already uploaded
# (do this before making a repo public).
# git push passes the remote's name: commits already on THAT remote are skipped, nothing else.
# Stops the push if anything private would go to GitHub, in the commits (and tags) being pushed:
#   - any file under local/
#   - any word from local/private-words.txt (one per line; lines starting with # are notes) in:
#     file contents, file names, commit messages, author/committer names, emails and time zones
#     (e.g. your time zone, +HHMM), and tag messages
# The word list itself lives in local/, so it is never uploaded either.
# Words are matched without case; spaces around them are ignored. Binary files (images, PDFs)
# aren't searched for words, so check their metadata yourself before adding them.
set -u
KIT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd -P)"
cd "$KIT" || exit 1
z=0000000000000000000000000000000000000000
patterns="$(mktemp)"; trap 'rm -f "$patterns"' EXIT
sed -e 's/\r$//' -e 's/^[[:space:]]*//' -e 's/[[:space:]]*$//' "$KIT/local/private-words.txt" 2>/dev/null \
  | grep -v -e '^$' -e '^#' > "$patterns"
has_words() { [ -s "$patterns" ]; }
private() { grep -i -F -f "$patterns"; }        # reads text, prints the lines with a private word

# Which commits? From git push: the refs arrive on stdin, and $1 is the remote's name.
# By hand: everything not yet on a remote.
remote="${1:-}"; all=0
[ "$remote" = --all ] && { all=1; remote=""; }
if [ -n "$remote" ]; then known="--remotes=$remote"; else known="--remotes"; fi
commits=""; tags=""
if [ ! -t 0 ]; then
  while read -r -t 5 _lref lsha _rref rsha; do
    [ "$lsha" = "$z" ] && continue                         # deleting a remote branch
    [ "$(git cat-file -t "$lsha" 2>/dev/null)" = tag ] && tags="$tags $lsha"
    # Skip what that remote already has: its old tip (if we have it) and its branches we know of.
    if [ "$rsha" != "$z" ] && git cat-file -e "$rsha^{commit}" 2>/dev/null; then
      commits="$commits $(git rev-list "$lsha" --not "$rsha" "$known")"
    else commits="$commits $(git rev-list "$lsha" --not "$known")"; fi
  done
fi
# Run by hand (or no refs given): check everything not yet on a remote (--all: everything).
[ "$all" = 1 ] && commits="$(git rev-list HEAD)"
[ -n "${commits// /}${tags// /}" ] || commits="$(git rev-list HEAD --not --remotes)"
[ -n "${commits// /}${tags// /}" ] || { echo "check-public: nothing new to check."; exit 0; }

bad=0
flag() { echo "check-public: $1"; [ -n "${2:-}" ] && printf '%s\n' "$2" | head -10 | sed 's/^/    /'; bad=1; }
for c in $commits; do
  id="commit ${c:0:7}"
  names="$(git ls-tree -r --name-only "$c")"
  printf '%s\n' "$names" | grep -q '^local/' && flag "$id contains local/ files"
  has_words || continue
  hits="$(git grep -I -i -n -F -f "$patterns" "$c" 2>/dev/null)"
  [ -n "$hits" ] && flag "private words in the files of $id:" "$hits"
  hits="$(printf '%s\n' "$names" | private)"
  [ -n "$hits" ] && flag "private words in file names of $id:" "$hits"
  hits="$(git log -1 --format=%B "$c" | private)"
  [ -n "$hits" ] && flag "private words in the message of $id:" "$hits"
  who="$(git log -1 --format='%an <%ae> %ad / %cn <%ce> %cd' --date=iso "$c")"
  printf '%s\n' "$who" | private >/dev/null && flag "$id is signed with a private name, email or time zone: $who
    (time zone? commit with TZ=UTC0 git commit ...; fix the last commit with:
     TZ=UTC0 git commit --amend --no-edit --reset-author)"
done
for t in $tags; do
  has_words || break
  hits="$(git cat-file -p "$t" | private)"
  [ -n "$hits" ] && flag "private words in tag ${t:0:7}:" "$hits"
done
has_words || echo "check-public: note: local/private-words.txt is empty or missing, so only local/ was checked."
if [ "$bad" = 1 ]; then echo "check-public: push stopped. Nothing was uploaded."; exit 1; fi
n=$(echo $commits $tags | wc -w | tr -d ' ')
echo "check-public: $n commit(s)/tag(s) checked, nothing private found."
