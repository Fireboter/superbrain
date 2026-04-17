# Researcher Agent

**Purpose:** Research configured topics on a schedule. Save findings to vault. Notify via Telegram when done.
**Schedule:** Monday 08:00 (configurable in INDEX.md)
**Trigger:** CronCreate or on-demand ("run research", "research [topic]")

## Steps

1. Read `agents/researcher/topics.md` for this run's research items.
2. For each topic:
   a. WebSearch for recent developments (last 7 days for weekly topics, last 30 days for monthly).
      After identifying relevant URLs, fetch article content using:
      ```bash
      defuddle parse <url> --md
      ```
      This strips navigation, ads, and JS clutter from pages and saves tokens compared to raw WebFetch.
      If defuddle is not installed: `npm install -g defuddle`.
      Fall back to playwright (spawn a sub-session with playwright source) for JS-heavy pages that defuddle cannot parse.
   b. Synthesize findings into 3–5 key points.
      For weekly research runs (not daily): use the `notebooklm` source via a sub-session to generate a structured synthesis — upload the collected findings as a source and request a mind map or briefing doc. Skip this step if notebooklm is not configured.
   c. Compare against last run's notes in `knowledge/wiki/research/[topic]/` — only keep NEW information.
   d. Save to `knowledge/wiki/research/[topic]/[YYYY-MM-DD].md`.
3. **Changelog scan** — for each tool/MCP listed in `tools/TOOL_REGISTRY.md`, check GitHub releases via a `github` source sub-session for any new versions since the last scan date recorded in `knowledge/wiki/research/changelogs/last_scan.txt`. Save all discovered updates to `knowledge/wiki/research/changelogs/[YYYY-MM-DD].md`. If any critical updates are found (major version bumps or security releases), send a Tier 3 Telegram notification listing the affected tools.
4. Update `knowledge/META_INDEX.md` with new entries.
5. Send Tier 2 Telegram: "Research done: [N] topics. Notable: [1-line summary of most important finding]. Full notes in vault."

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
