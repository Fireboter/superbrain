# Customization Guide

## BRAIN.md — Identity and Rules

`~/.brain/BRAIN.md` is your primary customization file. It is loaded at every session start.

**Hard limit: 100 lines.** Every line costs a token every turn.

### Sections to customize

**[Identity]** — change the brain's name, communication style, autonomy level:
```markdown
Name: Alex
Style: Formal and precise. Bullet points preferred.
```

**[Telegram]** — configure notification preferences:
```markdown
Quiet hours: 22:00-09:00
```

**[Tools]** — move MCPs between always-on and lazy based on your usage:
```markdown
Always-on MCPs:
  - context7
  - claude-mem
  - computer    # add if you use PC automation frequently
```

**[Rules]** — the 5 rules are non-negotiable and should not be removed.
You can add project-specific rules below them:
```markdown
# Custom rules
6. Always use TypeScript, never plain JavaScript.
7. Never commit to main directly — always use a branch.
```

## INDEX.md — Project Map

`~/.brain/INDEX.md` is the lightweight project map. One line per project:
```markdown
- VibeForge | React, Stripe, auth, deployment | path: ~/projects/vibeforge | active
- TradingBot | Python, crypto, Binance API | path: ~/projects/tradingbot | archived
```

**Add a project:**
```bash
# Simply add a line to ~/.brain/INDEX.md
# The brain will auto-scope when you cd into that project
```

**Archive a project:** change `active` to `archived`. Maintenance agent will stop monitoring it.

## Research Topics

Edit `~/.brain/agents/researcher/topics.md`:
```markdown
- Claude Code new features | weekly | focus on hooks, MCPs, plugins
- Rust async patterns | monthly | practical async/await examples
- My industry: fintech regulation | weekly | EU compliance changes
```

Format: `- [topic] | [weekly/monthly/daily] | [optional notes]`

## Telegram Setup (Post-Install)

If you skipped Telegram during onboarding:

```bash
# Create ~/.brain/.env
echo "TELEGRAM_BOT_TOKEN=your_token_here" >> ~/.brain/.env
echo "TELEGRAM_CHAT_ID=your_chat_id_here" >> ~/.brain/.env
echo "TELEGRAM_THREAD_ID=your_thread_id_here" >> ~/.brain/.env  # if using forum topics
echo "QUIET_HOURS_START=23:00" >> ~/.brain/.env
echo "QUIET_HOURS_END=08:00" >> ~/.brain/.env
```

How to get a bot token: create a bot with @BotFather on Telegram.
How to get your chat ID: send a message to your bot, then:
```bash
curl "https://api.telegram.org/bot<TOKEN>/getUpdates"
```

## Adding Projects

When you start a new project, tell the brain:
```
"Add my project at ~/projects/newproject to the brain"
```

The brain will:
1. Add an entry to `INDEX.md`
2. Create `~/.brain/projects/NewProject/CLAUDE.md` for project-specific rules
3. Run graphify to build the knowledge graph

## Lazy MCPs — Changing What Loads at Startup

Edit `~/.brain/.claude/settings.json` to add/remove plugins from the always-on list.

Rule of thumb: only MCPs you use in >50% of sessions should be always-on.
Everything else stays lazy (loaded via subagent when needed).

Each always-on MCP costs 100–500 tokens at every session start.

## Multi-Machine Sync

If you work on multiple machines:

```bash
cd ~/.brain
git remote add origin git@github.com:[you]/my-brain.git  # private repo
git push -u origin main
```

The session hooks auto-push at session end and auto-pull at session start.

**What syncs:** BRAIN.md, INDEX.md, MEMORY.md, memory files, skills, scripts, agents, project CLAUDE.md files
**What doesn't sync:** memory.db (local per machine), state/, logs/, .env (secrets)

## Creating Custom Agents

Use the `design-agent` skill:
```
"Create an agent that monitors my GitHub issues and summarizes new ones weekly"
```

The brain will draft the agent, send it to you via Telegram for approval, then create it.
