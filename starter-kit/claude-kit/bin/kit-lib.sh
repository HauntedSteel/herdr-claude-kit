# Shared helpers for the kit-* scripts (sourced, not run). Lead only.
# Every script checks first and refuses with a plain message; it never half-does a step.
cd "$(dirname "$0")/../.." || exit 1          # run from the project root
command -v python3 >/dev/null 2>&1 || python3() { python "$@"; }   # Windows: python, not python3
PROJECT="$(pwd -P)"
die() { echo "kit: $*" >&2; exit 1; }
# term_info <name>  ->  prints "<status> <in-this-project yes|no>", or "gone"
term_info() {
  hc ls --json 2>/dev/null | python3 -c '
import json, os, sys
name, proj = sys.argv[1], sys.argv[2]
try: terms = json.load(sys.stdin).get("terminals", [])
except Exception: terms = []
for t in terms:
    if t.get("name") == name and t.get("state") == "live":
        st = t.get("status"); st = st.get("state") if isinstance(st, dict) else st
        here = os.path.realpath(t.get("cwd", "")) == proj
        print(st or "unknown", "yes" if here else "no"); break
else: print("gone")' "$1" "$PROJECT"
}
roles_ok() {   # roles.json parses and every value is a list
  python3 - <<'PY' || die ".claude/roles.json has a problem (see above). Fix it first, then check it with: python3 -m json.tool .claude/roles.json"
import json, sys
try: d = json.load(open(".claude/roles.json"))
except Exception as e: sys.exit(f"roles.json doesn't read: {e}")
bad = [k for k, v in list(d.get("roles", {}).items()) + [("everyone", d.get("everyone", []))] if not isinstance(v, list)]
if bad: sys.exit(f"roles.json: {', '.join(bad)} must be a list like [\"a/*\"]")
PY
}
status_count() { [ -f claude-kit/STATUS.md ] && wc -l < claude-kit/STATUS.md | tr -d ' ' || echo 0; }
status_since() { tail -n +"$(( $1 + 1 ))" claude-kit/STATUS.md 2>/dev/null; }
