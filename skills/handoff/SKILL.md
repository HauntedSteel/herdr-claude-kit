---
name: handoff
description: Write a short handoff note before the user restarts a session, so the next session picks up exactly where this one stopped. Use when the user says they're restarting, the session is getting long, "write a handoff", "wrap up for now", or at the start of a session to read the last handoff.
---

# Handoff

## Where the note goes
- If the project has `claude-kit/HANDOFF.md`, use that file and its format. That project's
  rules come first.
- Otherwise use `HANDOFF.md` in the project folder. Replace the old note; don't stack them.

## Writing it (before a restart)
Keep it under a page. Plain words. Sections:
1. **Where things stand:** what's finished, what's half-done (with file paths).
2. **Next step:** the single next thing to do.
3. **Open questions:** anything waiting on the user.
4. **Decisions made this session** and why, if they aren't written down elsewhere.
5. **Still running:** servers or background tasks, and whether to restart them. Stop
   anything this session started before the restart, unless the user says otherwise.

Then read the note back, check every path in it exists, and tell the user in one line:
"Handoff written to <path>. Safe to restart."

## Reading it (start of a session)
- If a handoff note exists, read it first and say in two or three lines where things stand
  and what the next step is. Ask before starting that step.
