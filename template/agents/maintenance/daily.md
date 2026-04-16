# Daily Maintenance Tasks

Run these steps in order. Log to `knowledge/wiki/maintenance/[YYYY-MM-DD].md`.

## Step 1 — Archive old activity logs
Archive `logs/activity.jsonl` entries older than 30 days → `archive/logs/[YYYY-MM]/activity.jsonl`.
Archive `logs/sessions/` folders older than 30 days → `archive/logs/sessions/[YYYY-MM]/`.

## Step 2 — Graphify rebuild
For each project in `INDEX.md` with status "active":
  - Check last rebuild timestamp in `projects/[name]/knowledge/GRAPH_REPORT.md`.
  - If not rebuilt in 24h: run `graphify update [path]`.

## Step 3 — MCP health check
For each MCP in `tools/TOOL_REGISTRY.md` (Always-On and Lazy sections):
  - Attempt a no-op call (list tools or ping).
  - Log result: `{ "mcp": "[name]", "status": "ok|fail", "timestamp": "..." }`.
  - If fail AND was working yesterday: send **Tier 1 Telegram** immediately.
  - Save health report to `knowledge/wiki/maintenance/[date].md`.

## Step 4 — Stale project check
For each project in `INDEX.md`:
  - If no activity in 90 days: change status to "archived".
  - Send **Tier 3 Telegram batch** if any were archived.

## Step 5 — Memory reconciliation
Run `smart_search("contradicted OR stale OR outdated")` in claude-mem.
Cross-check with MEMORY.md files in `memory/`.
Auto-resolve: same fact, different dates → keep the newer one.
If unresolvable conflict found: send **Tier 2 Telegram**: "Memory conflict found: [description]. Needs manual review."

## Step 6 — Weekly telemetry loop (Thursdays only)
Read `logs/activity.jsonl` for task success/failure patterns from the past 7 days.
Identify rules in `BRAIN.md` frequently violated or redundant.
If improvement found: send **Tier 2 Telegram**: "Proposed BRAIN.md update: [change]. Apply? y/n"
On user y-reply: apply change + git commit "brain: update BRAIN.md — [change] (user-approved)".

## Step 7 — Lock cleanup
Remove any lock files in `state/locks/` older than 6 hours (dead sessions).

## Step 8 — BRAIN.md size check
Count lines in BRAIN.md + MEMORY.md combined.
If > 150 lines: send **Tier 1 Telegram**: "BRAIN.md + MEMORY.md exceeded 150 lines ([N] lines). Needs trimming."

## Step 9 — Write report + notify
Write full report to `knowledge/wiki/maintenance/[YYYY-MM-DD].md`.
If any issues were found: send **Tier 2 Telegram** summary.
If all clean: **Tier 4** (silent — log only).
