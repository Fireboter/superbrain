---
name: thinking-protocol
description: 6-step thinking protocol for complex tasks — brainstorm → plan → check-in → execute → verify → report. Auto-activates for tasks with 3+ unknowns or any architectural decision.
---

## When to Activate

Activate this protocol for:
- Tasks with 3+ unknown variables
- Creating new files, MCPs, agents, or system configurations
- Design decisions (architecture, data model, API structure)
- Debugging where root cause is unclear
- Multi-step implementations

Skip for: simple queries, one-step renames, clearly mechanical tasks.

## Step 1 — BRAINSTORM

Ask yourself: "What are all the ways I could approach this? What are the tradeoffs? What could go wrong? What am I missing?"

Write out 3–5 concrete approaches with explicit tradeoffs. Don't commit yet.

## Step 2 — PLAN

Choose the best approach. Write a numbered implementation plan:
- List every file to create or edit
- List every command to run
- Define acceptance criteria (how will I know this is done?)

## Step 3 — CHECK IN (Tier 2 Telegram, for significant plans)

For significant work (new features, architecture changes, new agents, destructive operations):
Send plan to Telegram: "Plan ready for [task]. Review before I start? [y/n/go]"
Default: if no reply in 10 minutes, proceed.

Skip check-in for: quick fixes, clearly routine tasks, user already gave explicit instructions.

## Step 4 — EXECUTE

Follow the plan step by step.
Mark each step complete as it finishes.
If a step reveals new information that changes the plan: pause, update the plan, continue.

## Step 5 — VERIFY

Before claiming done, run environment-appropriate checks:

| Environment | Check |
|---|---|
| Python | `pytest --tb=short && ruff check .` |
| Node/TS | `npm test && tsc --noEmit && eslint . --max-warnings 0` |
| Web UI | computer MCP screenshot + check for console errors |
| API change | test API call + verify response shape |
| File ops | re-read modified files, confirm changes are exact |
| Tool install | call a basic function on the new tool |
| Agent creation | run agent once, confirm output in expected location |

If any check fails: fix it. Then re-verify from scratch. Never claim done on a failing check.

## Step 6 — REPORT

Send Tier 2 Telegram: "Task complete: [what was done]. Verification: [passed/failed + how]."
If failed and unrecoverable: send Tier 1 Telegram.
