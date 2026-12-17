#!/bin/bash
# Self-test for check_owner.py. Runs in a throwaway folder with its own roles.json,
# so it never touches the real project. Usage: bash .claude/hooks/test_check_owner.sh
# (On Windows, run it in Git Bash. Set PY=python if python3 isn't found.)
HOOK="$(cd "$(dirname "$0")" && pwd)/check_owner.py"
PY="${PY:-python3}"
P="$(mktemp -d)"; P="$(cd "$P" && pwd -P)"
mkdir -p "$P/.claude" "$P/claude-kit/tasks" "$P/drafts"
cat > "$P/.claude/roles.json" <<'EOF'
{"everyone": ["claude-kit/STATUS.md"],
 "roles": {"lead": ["claude-kit/*", "inbox/*"], "writer": ["drafts/*", "claude-kit/shared.md"], "checker": []},
 "agent_tools": ["mcp__websearch__*", "mcp__forum__get_*"]}
EOF
printf '# t\n**Owner:** writer\n' > "$P/claude-kit/tasks/001-x.md"
touch "$P/claude-kit/PLAN.md" "$P/drafts/a.md"
pass=0; fail=0
# t <agent_type or ""> <AGENT_ROLE env or ""> <json> <expected exit code>
t(){ out=$(echo "$3" | AGENT_ROLE="$2" CLAUDE_PROJECT_DIR="$P" "$PY" "$HOOK" 2>&1); c=$?
  if [ "$c" = "$4" ]; then pass=$((pass+1)); else fail=$((fail+1)); echo "FAIL (want $4 got $c) | agent=$1 env=$2 | $3 | $out"; fi; }
E(){ "$PY" -c 'import json,sys;d={"tool_name":sys.argv[1],"cwd":sys.argv[3],"tool_input":{"file_path":sys.argv[2]}}
if sys.argv[4]: d["agent_type"]=sys.argv[4]
print(json.dumps(d))' "$1" "$2" "$P" "$3"; }
B(){ "$PY" -c 'import json,sys;d={"tool_name":"Bash","cwd":sys.argv[2],"tool_input":{"command":sys.argv[1]}}
if sys.argv[3]: d["agent_type"]=sys.argv[3]
print(json.dumps(d))' "$1" "$P" "$2"; }
F(){ (cd "$P" && { shasum -a 256 "$1" 2>/dev/null || sha256sum "$1"; }); }   # a fingerprint line

# Who is asking
t "" "" "$(E Edit "$P/claude-kit/PLAN.md" "")" 0                 # no role = lead
t writer "" "$(E Edit "$P/drafts/a.md" writer)" 0     # --agent writer
t writer "" "$(E Edit "$P/claude-kit/PLAN.md" writer)" 2
t "" writer "$(E Edit "$P/claude-kit/PLAN.md" "")" 2              # AGENT_ROLE env still works
t Explore "" "$(E Write "$P/drafts/a.md" Explore)" 2   # unknown role (e.g. subagent) can't write
t Explore "" "$(B 'cat claude-kit/PLAN.md' Explore)" 0            # ...but can read
# Files
t checker "" "$(E Write "$P/drafts/a.md" checker)" 2
t checker "" "$(E Edit "$P/claude-kit/STATUS.md" checker)" 0
t writer "" "$(E Write "$P/claude-kit/tasks/001-x.result.md" writer)" 0
t checker "" "$(E Write "$P/claude-kit/tasks/001-x.result.md" checker)" 2
t writer "" "$(E Write "$P/claude-kit/tasks/001-x.md" writer)" 2
t writer "" "$(E Write "$P/drafts/sub/deep.md" writer)" 0
t "" "" "$(E Write "$P/inbox/new.pdf" "")" 0
t checker "" "$(E Write /tmp/notes.txt checker)" 0     # outside the project
# Shell commands
t checker "" "$(B 'echo hi > drafts/a.md' checker)" 2
t checker "" "$(B 'echo x >> claude-kit/STATUS.md' checker)" 0
t checker "" "$(B 'cat drafts/a.md | head' checker)" 0
t writer "" "$(B "sed -i '' 's/a/b/' claude-kit/PLAN.md" writer)" 2
t writer "" "$(B 'rm claude-kit/PLAN.md' writer)" 2
t writer "" "$(B 'cd drafts && touch b.md' writer)" 0
t writer "" "$(B 'mv inbox/x.pdf drafts/' writer)" 2
t writer "" "$(B 'git commit -m x' writer)" 2
t writer "" "$(B 'git status && git diff' writer)" 0
t "" "" "$(B 'git add -A && git commit -m x' "")" 0
t writer "" "$(B $'cat > drafts/a.md <<EOF\nrm claude-kit/PLAN.md\nEOF' writer)" 0
t writer "" "$(B $'echo a\nrm claude-kit/PLAN.md' writer)" 2
t writer "" "$(B 'mkdir notes' writer)" 0
mkdir -p "$P/inbox" "$P/outbox"; touch "$P/inbox/a.pdf"
t "" "" "$(B 'mv inbox/a.pdf claude-kit/tasks/' "")" 0            # into an owned folder, by its name
t "" "" "$(B 'cp inbox/a.pdf claude-kit/tasks' "")" 0
t writer "" "$(B 'cp drafts/a.md drafts/sub/' writer)" 0
t writer "" "$(B 'cp drafts/a.md claude-kit/tasks/' writer)" 2     # into a folder it doesn't own
t writer "" "$(B 'mv drafts/a.md drafts/b.md' writer)" 0
t writer "" "$(B 'mv claude-kit/PLAN.md drafts/' writer)" 2        # moving away a file it doesn't own
t "" "" "$(B 'cp inbox/a.pdf drafts/' "")" 2
t writer "" "$(B 'rm -r drafts' writer)" 0               # a whole folder it owns
t writer "" "$(B 'rm -r claude-kit/tasks' writer)" 2
# Trailing comments, option values and git (from the 2026-11-25 review)
t writer "" "$(B $'echo start  # note\nrm claude-kit/PLAN.md' writer)" 2  # a comment can't hide the next line
t writer "" "$(B $'# tidy up\nrm claude-kit/PLAN.md' writer)" 2
t writer "" "$(B 'chmod +x drafts/a.md' writer)" 0                  # '+x' is a mode, not a file
t writer "" "$(B 'chmod 644 drafts/a.md' writer)" 0
t writer "" "$(B 'truncate -s 0 drafts/a.md' writer)" 0
t writer "" "$(B 'touch -t 202601010000 drafts/a.md' writer)" 0
t writer "" "$(B 'chmod +x claude-kit/PLAN.md' writer)" 2
t writer "" "$(B 'git -C . commit -m x' writer)" 2
t writer "" "$(B 'git -c user.name=x commit -m x' writer)" 2
t writer "" "$(B 'git branch' writer)" 0                             # only lists
t writer "" "$(B 'git stash list' writer)" 0
t writer "" "$(B 'git stash' writer)" 2
t writer "" "$(B 'git branch -d old' writer)" 2
# Paths the guard can't work out, links, -t, git settings, Monitor (from the 2026-12-03 review)
t writer "" "$(B 'echo x > $(pwd)/claude-kit/PLAN.md' writer)" 2
t writer "" "$(B 'cd "$(git rev-parse --show-toplevel)" && rm claude-kit/PLAN.md' writer)" 2
t writer "" "$(B 'for f in drafts/*.md; do echo x > "$f"; done' writer)" 2
t writer "" "$(B 'D=drafts; echo x > $D/a.md' writer)" 0              # a $VAR set earlier is known
t "" "" "$(B 'echo x > $(pwd)/drafts/a.md' "")" 0                    # the lead isn't limited
t writer "" "$(B 'ln -s ../claude-kit/PLAN.md drafts/link.md' writer)" 2
t writer "" "$(B 'ln -s /tmp/x /tmp/y' writer)" 0                       # outside the project
t writer "" "$(B 'cp -t claude-kit/ drafts/a.md' writer)" 2
t writer "" "$(B 'cp --target-directory=claude-kit drafts/a.md' writer)" 2
t writer "" "$(B 'git config core.hooksPath x' writer)" 2
t writer "" "$(B 'git update-ref refs/heads/main HEAD~1' writer)" 2
t writer "" "$(B 'git config --get user.name' writer)" 0
t writer "" "$(B 'git config user.name' writer)" 0
M(){ "$PY" -c 'import json,sys;d={"tool_name":"Monitor","cwd":sys.argv[2],"tool_input":{"command":sys.argv[1]}}
if sys.argv[3]: d["agent_type"]=sys.argv[3]
print(json.dumps(d))' "$1" "$P" "$2"; }
# Shell keywords and wrappers can't hide a command
t writer "" "$(B 'if true; then rm claude-kit/PLAN.md; fi' writer)" 2
t writer "" "$(B 'for f in a b; do rm claude-kit/PLAN.md; done' writer)" 2
t writer "" "$(B 'time git commit -am x' writer)" 2
t writer "" "$(B '! rm claude-kit/PLAN.md' writer)" 2
t writer "" "$(B 'timeout 10 rm claude-kit/PLAN.md' writer)" 2
t writer "" "$(B 'nice -n 5 rm claude-kit/PLAN.md' writer)" 2
t writer "" "$(B 'case x in x) rm claude-kit/PLAN.md;; esac' writer)" 2
t writer "" "$(B 'bash -c "rm claude-kit/PLAN.md"' writer)" 2
t writer "" "$(B 'eval rm claude-kit/PLAN.md' writer)" 2
t writer "" "$(B '(cd claude-kit && rm PLAN.md)' writer)" 2
t writer "" "$(B 'pushd claude-kit && rm PLAN.md' writer)" 2
t writer "" "$(B 'if [ -f drafts/a.md ]; then touch drafts/b.md; fi' writer)" 0
# Ordinary commands that aren't blocked
t writer "" "$(B '(cd drafts && touch b.md)' writer)" 0
t writer "" "$(B 'pushd drafts && touch b.md && popd' writer)" 0
t writer "" "$(B 'grep kit-task claude-kit/WORKFLOW.md' writer)" 0
t writer "" "$(B 'git branch --show-current' writer)" 0
t writer "" "$(B 'git branch -vv' writer)" 0
t writer "" "$(B 'git tag --contains HEAD' writer)" 0
t writer "" "$(B 'git branch new-idea' writer)" 2
t writer "" "$(B 'git tag -a v1 -m x' writer)" 2
t writer "" "$(M 'rm claude-kit/PLAN.md' writer)" 2                     # Monitor runs shell commands too
t writer "" "$(M 'git commit -m x' writer)" 2
t writer "" "$(M 'tail -f drafts/a.md' writer)" 0
t writer "" "{\"tool_name\":\"PowerShell\",\"cwd\":\"$P\",\"agent_type\":\"writer\",\"tool_input\":{\"command\":\"dir\"}}" 2
# Only the lead runs the kit-* scripts
t writer "" "$(B 'claude-kit/bin/kit-task checker 004-x' writer)" 2
t writer "" "$(B 'bash claude-kit/bin/kit-start writer' writer)" 2
t "" "" "$(B 'claude-kit/bin/kit-task writer 001-x' "")" 0
# Helper subagents can't borrow a role (Claude Code sends agent_id only for subagents)
t writer "" "{\"tool_name\":\"Edit\",\"cwd\":\"$P\",\"agent_type\":\"writer\",\"agent_id\":\"a1\",\"tool_input\":{\"file_path\":\"$P/drafts/a.md\"}}" 2
t "" "" "{\"tool_name\":\"Bash\",\"cwd\":\"$P\",\"agent_type\":\"writer\",\"agent_id\":\"a1\",\"tool_input\":{\"command\":\"cat drafts/a.md\"}}" 0
# Connectors: agents only get the team's tools; the lead isn't limited
t writer "" "{\"tool_name\":\"mcp__mail__send_message\",\"cwd\":\"$P\",\"agent_type\":\"writer\",\"tool_input\":{}}" 2
t writer "" "{\"tool_name\":\"mcp__shop__update_product\",\"cwd\":\"$P\",\"agent_type\":\"writer\",\"tool_input\":{}}" 2
t writer "" "{\"tool_name\":\"mcp__forum__create_post\",\"cwd\":\"$P\",\"agent_type\":\"writer\",\"tool_input\":{}}" 2
t writer "" "{\"tool_name\":\"mcp__forum__get_post_comments\",\"cwd\":\"$P\",\"agent_type\":\"writer\",\"tool_input\":{}}" 0
t writer "" "{\"tool_name\":\"mcp__websearch__scrape\",\"cwd\":\"$P\",\"agent_type\":\"writer\",\"tool_input\":{}}" 0
t "" "" "{\"tool_name\":\"mcp__mail__search\",\"cwd\":\"$P\",\"tool_input\":{}}" 0
# outbox/ only takes work a checker passed (lead included); taking things out is fine
mkdir -p "$P/outbox" "$P/working"; echo x > "$P/working/page-v2.html"; echo old > "$P/outbox/page-v1.html"
sed -i '' 's#"inbox/\*"#"inbox/*", "outbox/*", "working/*"#' "$P/.claude/roles.json" 2>/dev/null || sed -i 's#"inbox/\*"#"inbox/*", "outbox/*", "working/*"#' "$P/.claude/roles.json"
t "" "" "$(B 'cp working/page-v2.html outbox/' "")" 2                    # no review yet
printf '**Verdict:** FAIL\n**Reviewed:** `working/page-v2.html`\n' > "$P/claude-kit/tasks/002-review.result.md"
t "" "" "$(B 'cp working/page-v2.html outbox/' "")" 2                    # failed
printf '**Verdict:** FAIL\n**Reviewed:** `working/page-v2.html`\nfixed, round 2\n**Verdict:** PASS\n**Reviewed:** `working/page-v2.html`\n' > "$P/claude-kit/tasks/002-review.result.md"
t "" "" "$(B 'cp working/page-v2.html outbox/' "")" 2                    # PASS, but no fingerprint
printf '**Fingerprint:** %s\n' "$(F working/page-v2.html)" >> "$P/claude-kit/tasks/002-review.result.md"
t "" "" "$(B 'cp working/page-v2.html outbox/' "")" 0                    # latest verdict is PASS
t "" "" "$(E Write "$P/outbox/page-v2.html" "")" 2                       # only a copy of the file goes in
t "" "" "$(E Edit "$P/outbox/page-v2.html" "")" 2                        # no editing inside outbox/
t "" "" "$(B 'echo hi > outbox/page-v2.html' "")" 2
t "" "" "$(B 'cp working/drafts/page-v2.html outbox/' "")" 2             # same name, different file
t "" "" "$(B 'cp working/page-v2.html outbox/other-v2.html' "")" 2       # not the reviewed name
t "" "" "$(B 'ln -s ../working/page-v2.html outbox/' "")" 2              # a link isn't a copy
t "" "" "$(B 'cp working/page-v2.html $(pwd)/outbox/' "")" 2             # guard can't see where
t "" "" "$(E Write "$P/outbox/README.txt" "")" 0
t "" "" "$(E Edit "$P/outbox/links.md" "")" 0                            # the lead keeps the links list
t "" "" "$(B 'echo "- Page: https://example.com" >> outbox/links.md' "")" 0
t writer "" "$(E Edit "$P/outbox/links.md" writer)" 2                    # ...agents can't
t "" "" "$(B 'cp working/page-v2.html outbox/links.md' "")" 2            # not a way to sneak a file in
t "" "" "$(B 'rm outbox/page-v1.html' "")" 0                             # removing is fine
t "" "" "$(B 'mv outbox/page-v1.html working/' "")" 0
# outbox/ names need a version number; a linked file gets a republish reminder
printf '**Verdict:** PASS\n**Reviewed:** `working/page.html`\n' > "$P/claude-kit/tasks/003-review.result.md"; echo x > "$P/working/page.html"
t "" "" "$(B 'cp working/page.html outbox/' "")" 2
echo x > "$P/working/v2.tex"                                              # name is only a version
printf '**Verdict:** PASS\n**Reviewed:** `working/v2.tex`\n**Fingerprint:** %s\n' "$(F working/v2.tex)" > "$P/claude-kit/tasks/004-review.result.md"
out=$(echo "$(B 'cp working/v2.tex outbox/' "")" | CLAUDE_PROJECT_DIR="$P" "$PY" "$HOOK" 2>&1)
case "$out" in *paper-v2.tex*) pass=$((pass+1));; *) fail=$((fail+1)); echo "FAIL: no paper-v2.tex hint: $out";; esac
printf -- '- `outbox/page-v1.html` -> https://claude.ai/artifact/x\n' > "$P/CLAUDE.md"
out=$(echo "$(B 'cp working/page-v2.html outbox/' "")" | CLAUDE_PROJECT_DIR="$P" "$PY" "$HOOK" 2>&1)
case "$out" in *Republish*) pass=$((pass+1));; *) fail=$((fail+1)); echo "FAIL: no republish reminder: $out";; esac
rm "$P/CLAUDE.md"
# A fingerprint ties the PASS to the exact file: changed after the PASS -> blocked
H=$(cd "$P" && { shasum -a 256 working/page-v2.html 2>/dev/null || sha256sum working/page-v2.html; })
printf '**Verdict:** PASS\n**Reviewed:** `working/page-v2.html`\n**Fingerprint:** %s\n' "$H" > "$P/claude-kit/tasks/002-review.result.md"
t "" "" "$(B 'cp working/page-v2.html outbox/' "")" 0
echo changed >> "$P/working/page-v2.html"
t "" "" "$(B 'cp working/page-v2.html outbox/' "")" 2
# ...also with a full path in the fingerprint, a space in the name, or a fingerprint for another file
echo x > "$P/working/page-v2.html"
H=$({ shasum -a 256 "$P/working/page-v2.html" 2>/dev/null || sha256sum "$P/working/page-v2.html"; })
printf '**Verdict:** PASS\n**Reviewed:** `working/page-v2.html`\n**Fingerprint:** %s\n' "$H" > "$P/claude-kit/tasks/002-review.result.md"
t "" "" "$(B 'cp working/page-v2.html outbox/' "")" 0
echo changed >> "$P/working/page-v2.html"
t "" "" "$(B 'cp working/page-v2.html outbox/' "")" 2
echo x > "$P/working/my page-v2.html"
H=$(cd "$P" && { shasum -a 256 "working/my page-v2.html" 2>/dev/null || sha256sum "working/my page-v2.html"; })
printf '**Verdict:** PASS\n**Reviewed:** `working/my page-v2.html`\n**Fingerprint:** `%s`\n' "$H" > "$P/claude-kit/tasks/002-review.result.md"
t "" "" "$(B 'cp "working/my page-v2.html" outbox/' "")" 0
echo changed >> "$P/working/my page-v2.html"
t "" "" "$(B 'cp "working/my page-v2.html" outbox/' "")" 2
printf '**Verdict:** PASS\n**Reviewed:** `working/page-v2.html`\n**Fingerprint:** %064d  working/other-v2.html\n' 0 > "$P/claude-kit/tasks/002-review.result.md"
t "" "" "$(B 'cp working/page-v2.html outbox/' "")" 2                    # fingerprint names another file
# With a "checkers" list, only a checker's PASS counts (a maker can't pass its own work)
echo y > "$P/working/page-v3.html"
"$PY" -c 'import json,sys; p=sys.argv[1]; d=json.load(open(p)); d["checkers"]=["checker"]; json.dump(d,open(p,"w"))' "$P/.claude/roles.json"
printf '# t\n**Owner:** writer\n' > "$P/claude-kit/tasks/005-make.md"
printf '**Verdict:** PASS\n**Reviewed:** `working/page-v3.html`\n' > "$P/claude-kit/tasks/005-make.result.md"
t "" "" "$(B 'cp working/page-v3.html outbox/' "")" 2                    # the writer's own PASS
printf '# t\n**Owner:** checker\n' > "$P/claude-kit/tasks/006-review.md"
printf '**Verdict:** PASS\n**Reviewed:** `working/page-v3.html`\n**Fingerprint:** %s\n' "$(F working/page-v3.html)" > "$P/claude-kit/tasks/006-review.result.md"
t "" "" "$(B 'cp working/page-v3.html outbox/' "")" 0                    # the checker's PASS
# A later FAIL on the same file overrides an earlier PASS (task order, not file order)
printf '# t\n**Owner:** checker\n' > "$P/claude-kit/tasks/010-recheck.md"
printf '**Verdict:** FAIL\n**Reviewed:** `working/page-v3.html`\n' > "$P/claude-kit/tasks/010-recheck.result.md"
t "" "" "$(B 'cp working/page-v3.html outbox/' "")" 2
printf '**Verdict:** **PASS**\n**Reviewed:**\n- `working/page-v3.html`\n**Fingerprint:** %s\n' "$(F working/page-v3.html)" > "$P/claude-kit/tasks/010-recheck.result.md"
t "" "" "$(B 'cp working/page-v3.html outbox/' "")" 0                    # bold PASS, bullet under Reviewed
t "" "" "$(B 'cp drafts/a.md outbox/README.txt' "")" 2                   # no smuggling under the note's name
t "" "" "$(B 'if true; then cp drafts/a.md outbox/a-v2.md; fi' "")" 2
rm "$P/claude-kit/tasks/010-recheck.result.md"
printf '**Verdict:** <PASS or FAIL>\n**Reviewed:** `working/page-v3.html`\n' > "$P/claude-kit/tasks/006-review.result.md"
t "" "" "$(B 'cp working/page-v3.html outbox/' "")" 2                    # an unfilled template isn't a PASS
"$PY" -c 'import json,sys; p=sys.argv[1]; d=json.load(open(p)); d.pop("checkers"); json.dump(d,open(p,"w"))' "$P/.claude/roles.json"
# The block message names every owner, agents first and the lead last
out=$(E Write "$P/claude-kit/shared.md" checker | CLAUDE_PROJECT_DIR="$P" "$PY" "$HOOK" 2>&1)
case "$out" in *"belongs to writer, lead."*) pass=$((pass+1)) ;; *) fail=$((fail+1)); echo "FAIL (owner list) | $out" ;; esac
out=$(E Write "$P/claude-kit/PLAN.md" checker | CLAUDE_PROJECT_DIR="$P" "$PY" "$HOOK" 2>&1)
case "$out" in *"belongs to lead."*) pass=$((pass+1)) ;; *) fail=$((fail+1)); echo "FAIL (single owner) | $out" ;; esac
# A broken roles.json blocks agents (fails closed) but only warns the lead
cp "$P/.claude/roles.json" "$P/roles.bak"
printf '{"roles": {"lead": ["*"], "writer": ["drafts/*"],}}' > "$P/.claude/roles.json"
t writer "" "$(E Edit "$P/drafts/a.md" writer)" 2
t "" "" "$(E Edit "$P/claude-kit/PLAN.md" "")" 1
printf '{"roles": {"lead": ["*"], "writer": "drafts/*"}}' > "$P/.claude/roles.json"
t writer "" "$(E Edit "$P/drafts/a.md" writer)" 2
# No "agent_tools" list: agents get no connectors, the lead still can
printf '{"roles": {"lead": ["*"], "writer": ["drafts/*"]}}' > "$P/.claude/roles.json"
t writer "" "{\"tool_name\":\"mcp__websearch__scrape\",\"cwd\":\"$P\",\"agent_type\":\"writer\",\"tool_input\":{}}" 2
t "" "" "{\"tool_name\":\"mcp__websearch__scrape\",\"cwd\":\"$P\",\"tool_input\":{}}" 0
mv "$P/roles.bak" "$P/.claude/roles.json"
rm -rf "$P"
echo "passed: $pass  failed: $fail"
[ "$fail" = 0 ]
