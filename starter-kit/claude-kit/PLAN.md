# Plan: <project name>

*(Written by the lead with the user during planning. Changes only with the user's approval.)*

## 1. Goal
<What we're making or doing, for whom, and what "finished" looks like.>

## 2. Scope
- In: <…>
- Out (for now): <…>
- Future ideas: <…>

## 3. The team
Project prefix: `<xx>` (2–4 lowercase letters; every role but the lead starts with `<xx>-`, also `"prefix"` in .claude/roles.json)

| Role | Does | May change (also in .claude/roles.json) |
|------|------|------------------------------------------|
| lead | plans, briefs, routes fixes, records, talks to the user | CLAUDE.md, .gitignore, .claude/, claude-kit/, inbox/, outbox/, working/ (all of each) |
| <xx-maker> | <…> | <its folders in working/> |
| <xx-checker> | reviews drafts, reports, doesn't fix | nothing but its result files |
| everyone | | claude-kit/STATUS.md, claude-kit/QUESTIONS.md, own claude-kit/tasks/*.result.md |

## 4. Folder layout
```
<project>/
├── CLAUDE.md, .claude/, .gitignore
├── inbox/          ← things coming in; the lead files them into working/
├── working/        ← everything in progress, plus reference material
│   └── <folder>/   ← <what goes here>
├── outbox/         ← the user's shelf: checked things they will open themselves
└── claude-kit/            ← plan, workflow, records, templates, tasks/
```

## 5. What "checked" means here
<The checker's standards for this project, e.g. every source opened and confirmed; every
claim traceable; the page opened in a real browser at 1x and 2x; length and format limits.>

## 6. Order of work
1. <step> · done when: <…>
2. <…>

Workflow: see claude-kit/WORKFLOW.md.
