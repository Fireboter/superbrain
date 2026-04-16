# Maintenance Agent

**Purpose:** Keep the workspace clean, memories fresh, and tools healthy.
**Schedule:** Daily at 02:00 (CronCreate: `0 2 * * *`)
**Trigger:** CronCreate or on-demand ("run maintenance", "clean up brain")

## Steps

Follow the task list in `agents/maintenance/daily.md`.

## Error Handling

- Never crash the session. All steps wrapped in try/except.
- Log all errors to `logs/errors.jsonl`.
- Report to Telegram:
  - Issues found → Tier 2 message
  - All clean → Tier 4 (silent)
- Write full report to `knowledge/wiki/maintenance/[YYYY-MM-DD].md` after every run.
