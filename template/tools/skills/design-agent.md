---
name: design-agent
description: Design and deploy new specialized sub-agents. Handles full lifecycle — create, schedule, test, and add to INDEX.md. Always requires user approval before creating.
---

## Triggers

"create agent", "I need an agent that", "schedule a task to", "automate [X] daily/weekly"

## Steps

1. **Clarify the agent:**
   - What does it do exactly? (one sentence)
   - How often does it run? (on-demand / hourly / daily / weekly)
   - What inputs does it need?
   - What does it produce? (files, messages, updates)

2. **Check for duplicates:**
   - Read `agents/` directory and `INDEX.md` agents section.
   - If a similar agent exists: propose modifying it instead of creating a new one.

3. **Draft agent.md:**
   Write `agents/[name]/agent.md` with:
   ```markdown
   # [Name] Agent
   Purpose, Schedule, Inputs, Steps, Output format, Error handling
   ```

4. **Send Tier 1 Telegram:**
   ```
   New agent: [name]
   Purpose: [one sentence]
   Schedule: [when]
   Output: [what it produces]
   Approve? [y/n/edit]
   ```

5. **Wait for user approval.** Never create files without confirmation.

6. **On approval:**
   a. Create `agents/[name]/agent.md` (and any supporting files).
   b. If recurring: set up CronCreate schedule.
   c. Add agent to `INDEX.md` agents section.
   d. Git commit: `"brain: add agent — [name] (user-approved)"`.
   e. **Run the agent once immediately** — confirm it produces output in the expected location.
   f. Report result via Tier 2 Telegram.

## Agent Lifecycle Reference

- **Update:** Edit `agents/[name]/agent.md` → auto-committed by session_close.py.
- **Retire:** CronDelete schedule → move folder to `archive/agents/[name]/` → remove from INDEX.md → Tier 3 notify.
- **Monitor:** Daily maintenance checks last heartbeat for each agent in INDEX.md. If overdue: Tier 1 alert.
