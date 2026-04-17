# Daily Maintenance Tasks

> **Performance tip:** Routine maintenance tasks (archiving, health checks, graph rebuilds) can run on a local LLM (e.g. Ollama) to save API costs. Configure `LOCAL_LLM_URL` in `.env` to enable. Complex analysis (memory reconciliation, telemetry loop) always uses the primary model.

Run these steps in order. Log to `knowledge/wiki/maintenance/[YYYY-MM-DD].md`.

## Step 1 — Archive old activity logs
Archive `logs/activity.jsonl` entries older than 30 days → `archive/logs/[YYYY-MM]/activity.jsonl`.
Archive `logs/sessions/` folders older than 30 days → `archive/logs/sessions/[YYYY-MM]/`.

## Step 2 — Graphify rebuild
For each project in `INDEX.md` with status "active":
  - Check last rebuild timestamp in `projects/[name]/knowledge/GRAPH_REPORT.md`.
  - If not rebuilt in 24h: run `graphify update [path]`.

## Step 2.5 — Static analysis scan (if semgrep available)
Check if semgrep is installed: `semgrep --version 2>/dev/null`.
If available, for each active project in INDEX.md:
  - Run: `semgrep scan [project_path] --config auto --json --quiet 2>/dev/null`
  - Filter findings with severity HIGH or CRITICAL.
  - If any found: log to `knowledge/wiki/maintenance/[date]-semgrep.md` and send Tier 2 Telegram: "Semgrep found [N] HIGH/CRITICAL issues in [project]. Review: knowledge/wiki/maintenance/[date]-semgrep.md"
If semgrep not installed: skip silently.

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
