#!/usr/bin/env python3
"""Syntax check for JavaScript files (optional extra for code projects).

Claude Code runs this after every Edit/Write. If the edited file is a .js file,
it runs `node --check` on it. A syntax error is reported straight back to
Claude (exit 2) so it can fix it right away.
"""
import json
import subprocess
import sys

try:
    data = json.load(sys.stdin)
    path = (data.get("tool_input") or {}).get("file_path", "")
    if path.endswith(".js"):
        r = subprocess.run(["node", "--check", path], capture_output=True, text=True)
        if r.returncode != 0:
            print(f"Syntax error in {path} (node --check):\n{r.stderr}", file=sys.stderr)
            sys.exit(2)
except FileNotFoundError:
    pass  # node not installed: skip the check quietly
sys.exit(0)
