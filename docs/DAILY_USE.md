# Daily Use Guide

## Getting Started

Open any project in Claude Code. The brain activates automatically.

```bash
cd ~/projects/myproject
claude  # or use the Claude Code app
```

The brain will:
1. Detect your project from INDEX.md
2. Load the project scope (CLAUDE.md + knowledge graph)
3. Be ready to help

## Memory

The brain remembers across sessions automatically. You don't have to do anything.

**Check what it remembers:**
```
"What do you know about the auth system?"
"What did we work on last week?"
"Show me recent decisions about the database schema"
```

**Tell it to remember something:**
```
"Remember that we decided to use JWT over sessions because of the mobile app requirement"
```

**Forget something:**
```
"Forget the old Redis setup notes, we switched to Postgres"
```

## Project Knowledge

After making significant code changes, the brain rebuilds its knowledge graph automatically at session end.

**Ask about code structure:**
```
"How does the payment flow work?"
"What calls the authenticate() function?"
"Which modules depend on the database?"
```

**Rebuild now (if stale):**
```
"Rebuild the knowledge graph for this project"
```

## Research

The brain runs scheduled research and saves findings to `~/.brain/knowledge/wiki/research/`.

**Request research:**
```
"Research the latest Claude Code MCP patterns"
"Find the best Python async patterns for our use case"
```

**Add a recurring topic:**
```
"Add 'Next.js App Router updates' as a weekly research topic"
```

**Check research vault:**
```
"What have you found about React Server Components?"
"Show me the research from last week"
```

## Telegram (if configured)

The brain messages you proactively when it has something worth saying.

**What you'll get:**
- 🔴 **CRITICAL** — brain needs input, tool creation request, serious error
- 🔵 **HIGH** — research done, plan ready, maintenance found issues
- Session wrap batches — minor updates at session end

**What you won't get:**
- Spam — max 10 messages/hour hard cap
- Messages during quiet hours (configurable)
- Routine ops — cache cleanup, log rotation, etc.

**Reply to Telegram prompts:**
```
"y"      → approve
"n"      → deny
"edit"   → send back a modified version
```

## Tools

**Install a new tool:**
```
"I need a tool to work with Figma designs"
"Install an MCP for GitHub"
"Find me a CLI for managing database migrations"
```

The brain will research options, present the top 3, and wait for your approval.

**Check what's installed:**
```
"What tools do you have installed?"
"Show me the tool registry"
```

## Agents

**Create a custom agent:**
```
"Create an agent that checks my pull requests daily and summarizes what needs review"
"Schedule a weekly agent to digest my emails and surface action items"
```

**Run an agent manually:**
```
"Run the researcher agent now"
"Run maintenance"
```

**Check agent status:**
```
superbrain status
```

## Brain Management

**Check status:**
```bash
python3 ~/.brain/../superbrain.py status
# Or if installed globally:
superbrain status
```

**View modification history:**
```bash
superbrain log
# or: git -C ~/.brain log --oneline
```

**Undo last brain change:**
```bash
superbrain rollback
# or tell the brain: "undo the last brain change"
```

**Update SuperBrain:**
```bash
superbrain update
```

## Maintenance

The maintenance agent runs automatically every day at 2am. You don't need to do anything.

What it does:
- Archives old logs (>30 days)
- Rebuilds stale knowledge graphs
- Checks all MCPs are healthy
- Reconciles memory conflicts
- Sends a Telegram summary if anything needs attention

**Run maintenance manually:**
```
"Run maintenance now"
```

## Tips

- The brain gets smarter the more you use it — it remembers patterns, preferences, and decisions
- BRAIN.md is loaded every session — keep it under 100 lines or it wastes tokens
- Use "no-context7" when you don't need live docs (offline work, known APIs)
- For complex tasks, the brain will brainstorm before acting — let it think
- All self-modifications are committed to git — nothing is permanent, rollback is always one command away
