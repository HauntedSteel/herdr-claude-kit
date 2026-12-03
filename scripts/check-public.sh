#!/usr/bin/env bash
# Upload guard: run by `git push` (install.sh turns it on) or by hand: bash scripts/check-public.sh
# Stops the push if anything private would go to GitHub:
#   - any file under local/ in the commits being pushed
#   - any word from local/private-words.txt (one per line: your name, email, paths, project names...)
#     in the files or the author/committer lines of those commits
# The word list itself lives in local/, so it is never uploaded either.
set -u
KIT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd -P)"
cd "$KIT" || exit 1
words="$KIT/local/private-words.txt"
z=0000000000000000000000000000000000000000

# Which commits? From git push: the refs arrive on stdin. By hand: everything not yet on a remote.
commits=""
if [ ! -t 0 ]; then
  while read -r -t 5 _lref lsha _rref rsha; do
    [ "$lsha" = "$z" ] && continue                         # deleting a remote branch
    if [ "$rsha" = "$z" ]; then commits="$commits $(git rev-list "$lsha" --not --remotes)"
    else commits="$commits $(git rev-list "$rsha..$lsha")"; fi
  done
fi
# Run by hand (or no refs given): check everything not yet on a remote.
[ -n "${commits// /}" ] || commits="$(git rev-list HEAD --not --remotes)"
[ -n "${commits// /}" ] || { echo "check-public: nothing new to check."; exit 0; }

bad=0
for c in $commits; do
  if git ls-tree -r --name-only "$c" | grep -q '^local/'; then
    echo "check-public: commit ${c:0:7} contains local/ files"; bad=1
  fi
  if [ -s "$words" ]; then
    hits=$(git grep -I -i -n -F -f <(grep -v '^\s*$' "$words") "$c" 2>/dev/null | head -20)
    [ -n "$hits" ] && { echo "check-public: private words in commit ${c:0:7}:"; echo "$hits"; bad=1; }
    who=$(git log -1 --format='%an <%ae> / %cn <%ce>' "$c")
    if printf '%s\n' "$who" | grep -q -i -F -f <(grep -v '^\s*$' "$words"); then
      echo "check-public: commit ${c:0:7} is signed with a private name or email: $who"; bad=1
    fi
  fi
done
[ -s "$words" ] || echo "check-public: note: no local/private-words.txt, so only local/ was checked."
if [ "$bad" = 1 ]; then echo "check-public: push stopped. Nothing was uploaded."; exit 1; fi
echo "check-public: $(echo $commits | wc -w | tr -d ' ') commit(s) checked, nothing private found."
