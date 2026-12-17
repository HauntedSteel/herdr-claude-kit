#!/usr/bin/env python3
"""Which projects have a lead running right now, and is its name known?

Usage (from the kit folder):
  python3 .claude/skills/kit-sync/find-leads.py            # Herdr facts only
  python3 .claude/skills/kit-sync/find-leads.py <<'EOF'    # plus exact name matching:
  <paste the full ListAgents output here>
  EOF

How a lead is found (never by `hc ls` "cwd": it is the shell's start folder and can be
another project's, e.g. the manager session itself showed up under another project):
  1. The project's agents are the terminals named with its prefix (roles.json "prefix").
     kit-start starts them from the lead's terminal, so their "parent" is the lead's terminal.
  2. Any terminal whose Herdr workspace ("where") is named after the project also counts.
  A candidate is a running lead only if Claude Code runs in it now (agent "claude-code").
  If it shows "zsh", the lead's Claude has ended there.
The lead's session name is read from the "**Lead session name:**" line of claude-kit/HANDOFF.md.
With ListAgents on stdin, that name is matched exactly (the whole name) against the listing.
"""
import glob, json, os, re, subprocess, sys

KIT = os.path.realpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
ROOT = os.path.dirname(KIT)  # the projects folder holds the kit folder
try:
    hc = subprocess.run(["hc", "ls", "--json"], capture_output=True, text=True)
    terms = [t for t in json.loads(hc.stdout or "{}").get("terminals", []) if t.get("state") == "live"]
except (OSError, ValueError, AttributeError) as e:
    sys.exit(f"Can't read Herdr's terminals ({e}). Is the Herdr app open, with herdr-core (hc) "
             "installed? Without it, no lead can be confirmed: don't say any lead is closed.")
by_addr = {t["address"]: t for t in terms}
import select
listing = sys.stdin.read() if not sys.stdin.isatty() and select.select([sys.stdin], [], [], 1)[0] else ""
# Each session row is "  <name> [ref]  ·  ...". Names can have spaces and capitals when the
# user renamed the session, so take everything before the " [ref]" or the first " · ".
listed = {n.strip() for n in re.findall(r"^[ \t]+(\S.*?)(?:\s+\[[0-9a-f]+\])?\s+·", listing, re.M)}

def state(t):
    s = t.get("status"); s = s.get("state") if isinstance(s, dict) else s
    return f'{t.get("agent") or "?"}{"/" + s if s else ""}'

rows = []
for wf in sorted(glob.glob(os.path.join(ROOT, "*", "claude-kit", "WORKFLOW.md"))):
    proj_dir = os.path.dirname(os.path.dirname(wf)); proj = os.path.basename(proj_dir)
    if os.path.realpath(proj_dir) == KIT:
        continue
    try:
        prefix = json.load(open(os.path.join(proj_dir, ".claude", "roles.json"))).get("prefix", "")
    except Exception:
        prefix = ""
    m = None
    try:
        m = re.search(r"\*\*Lead session name:\*\*\s*`([^`]+)`", open(os.path.join(proj_dir, "claude-kit", "HANDOFF.md")).read())
    except OSError:
        pass
    name = m.group(1) if m else "?"
    agents = [t for t in terms if prefix and (t.get("name") or "").startswith(prefix + "-")]
    cands = {t.get("parent") for t in agents if t.get("parent")}
    cands |= {t["address"] for t in terms if not t.get("name") and (t.get("where") or "").split(" / ")[0] == proj}
    cands = [by_addr[a] for a in sorted(c for c in cands if c in by_addr)]
    running = [t for t in cands if t.get("agent") == "claude-code"]
    lead = ", ".join(f'{t["address"]} {state(t)}' for t in cands) or "none found"
    verdict = "LEAD RUNNING" if running else "no lead running"
    match = ("" if not listing else
             ("  name listed in ListAgents" if name in listed else "  name NOT in ListAgents"))
    rows.append(f"{proj:18} {verdict:16} handoff name: {name:22} lead terminal(s): {lead}  agents: {len(agents)}{match}")

print("\n".join(rows))
if not listing:
    print("\n(Pipe the ListAgents output in to check the handoff names exactly.)")
