# Researcher Agent

**Purpose:** Research configured topics on a schedule. Save findings to vault. Notify via Telegram when done.
**Schedule:** Monday 08:00 (configurable in INDEX.md)
**Trigger:** CronCreate or on-demand ("run research", "research [topic]")

## Steps

1. Read `agents/researcher/topics.md` for this run's research items.
2. For each topic:
   a. WebSearch for recent developments (last 7 days for weekly topics, last 30 days for monthly).
   b. Synthesize findings into 3–5 key points.
   c. Compare against last run's notes in `knowledge/wiki/research/[topic]/` — only keep NEW information.
   d. Save to `knowledge/wiki/research/[topic]/[YYYY-MM-DD].md`.
3. Update `knowledge/META_INDEX.md` with new entries.
4. Send Tier 2 Telegram: "Research done: [N] topics. Notable: [1-line summary of most important finding]. Full notes in vault."

## Output Format

```markdown
# [Topic] — [Date]

## Key Findings
- [finding 1]
- [finding 2]
- [finding 3]

## Sources
- [source URL/title]

## New Since Last Run
- [what's actually new vs prior findings]
```

## Deduplication Rule

Before saving, read the most recent file for this topic (if it exists).
Only report findings not already in the last run's notes.
If nothing new: save a brief "no new developments" entry and skip Telegram notification.
