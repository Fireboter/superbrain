# 🧠 SuperBrain — Claude Code Agent Architecture

> A single-directory, installable workspace that turns Claude Code into a persistent,
> self-maintaining, self-equipping brain. Works for any person, any use case.
>
> **Version:** 2.0 | **Date:** 2026-04-17
> **Status:** Architecture complete. Ready for Phase 1 implementation.
> **Distribution:** Public GitHub repo + Claude Code marketplace plugin

---

## 0. Design Principles

Before any architecture decision, these principles are non-negotiable:

| Principle | Rule |
|---|---|
| **Tokens are budget** | Every token in always-loaded content is a token unavailable for work. Load only what is needed. |
| **Index, don't dump** | Never load full content when an index pointer achieves the same navigation. |
| **Lazy everything** | MCPs, project memories, documentation — activated on demand, not at startup. |
| **Silent by default, vocal when it matters** | Routine operations are silent. The brain speaks when it has something worth saying. |
| **Always reversible** | Every self-modification commits to git. Every destructive operation asks first. Tool creation always requires approval. |
| **Structure over chaos** | One home for everything. No orphaned files. No duplicate tools. No ambiguous ownership. |
| **Portable** | Works on any machine, any OS, any Claude Code setup. Five-minute install. |

---

## 1. The Six Brain Properties

SuperBrain gives Claude Code six properties from first install:

| Property | What It Means |
|---|---|
| **Memory** | Remembers across every session without hallucinating. 4-layer system, global scope, lazy-loaded. |
| **Maintenance** | Cleans itself, archives stale content, rebuilds indexes, and monitors tool health automatically. |
| **Tools** | Knows how to research and install new MCPs, Skills, and CLIs. Always asks before building. |
| **Thinking** | Brainstorms with itself before acting on complex tasks. Plans before executing. Verifies before claiming done. |
| **Communication** | Proactively messages via Telegram when it has something worth saying. Responds to queries on demand. |
| **Adaptability** | Personalizes to any use case at install time. Can spawn and manage specialized sub-agents. |

---

## 2. Memory Architecture — 4 Layers + Global Index

### The Core Problem

Flat global memory = load everything at session start = 20–50k tokens wasted before typing a word.
Six overlapping tools (CLAUDE.md, MEMORY.md, claude-mem, Graphify, Obsidian, RAG) = unclear ownership, redundancy, stale conflicts, and hallucination.

### The Solution: Hierarchical Index + 4 Clean Layers

```
TOKEN COST COMPARISON
─────────────────────────────────────────────
Old approach (6 tools, flat):     20,000–50,000 tokens at session start
SuperBrain (hierarchical index):      3,500 tokens at session start
SuperBrain (scoped to 1 project):     6,500 tokens total
─────────────────────────────────────────────
```

```
┌─────────────────────────────────────────────────────────────────────────┐
│  LAYER 0 — GLOBAL INDEX (always loaded, <1,500 tokens)                 │
│  ~/.brain/INDEX.md                                                      │
│  A lightweight map of all projects + scopes. Never full content.       │
│  "VibeForge: React, Stripe, auth | RechtecheckSEO: SEO, crawler, NLP"  │
├─────────────────────────────────────────────────────────────────────────┤
│  LAYER 1 — IDENTITY + RULES (always loaded, <2,000 tokens)             │
│  ~/.brain/BRAIN.md + ~/.brain/MEMORY.md                                │
│  WHO the brain is · HOW it behaves · WHAT global rules apply          │
│  Hard limit: 150 lines combined                                        │
├─────────────────────────────────────────────────────────────────────────┤
│  LAYER 2 — EPISODIC MEMORY (on demand, ~1–5k tokens/query)             │
│  ~/.brain/memory.db (ONE global SQLite, tagged by project)             │
│  WHAT happened in past sessions across ALL projects                    │
│  Plugin: claude-mem@thedotmack · auto-captures every session           │
├─────────────────────────────────────────────────────────────────────────┤
│  LAYER 3 — STRUCTURAL KNOWLEDGE (on demand, ~1,700 tokens/query)       │
│  ~/.brain/projects/[name]/knowledge/                                   │
│  HOW each project is structured (AST graph, relationships, calls)     │
│  Tool: Graphify · 71.5x cheaper than raw file reads                   │
├─────────────────────────────────────────────────────────────────────────┤
│  LAYER 4 — LIVE DOCUMENTATION (on demand, fetched from web)            │
│  Context7 MCP                                                          │
│  WHAT any library/API/CLI currently does · version-specific           │
│  Auto-triggers when brain works with a known external library          │
└─────────────────────────────────────────────────────────────────────────┘
```

### Why Not RAG, Obsidian, or a Vector DB?

- **Obsidian** is absorbed: `graphify --obsidian` auto-generates an Obsidian-compatible vault. You get the human wiki as a byproduct — no separate tool to maintain.
- **RAG / Vector DB** is replaced by Graphify (code structure, 71.5x cheaper) + Context7 (library docs, live). A ChromaDB server for a personal workspace is infrastructure overkill.
- **Optional:** If the user hand-curates notes (journals, decisions), they can add `smart-connections-mcp` to their Obsidian vault. This is Layer 2.5, fully optional, and configured during onboarding.

### Layer 0: Global Index

```
~/.brain/INDEX.md  (always loaded, never more than 30 lines)

Format:
## Projects
- VibeForge | React, Stripe, auth, deployment | path: ~/projects/vibeforge | active
- RechtecheckSEO | SEO, crawler, NLP, legal-DE | path: ~/projects/rechtecheck | active
- TradingBot | Python, crypto, Binance API | path: ~/projects/tradingbot | archived

## Agents
- researcher | weekly tech updates | schedule: Mon 08:00 | status: running
- maintenance | daily cleanup | schedule: 02:00 daily | status: running

## Telegram
- configured: yes | thread: YOUR_THREAD_ID | quiet_hours: none
```

The brain reads INDEX.md at every session start (~500 tokens). It knows what exists without loading any of it.

### Layer 1: BRAIN.md (Identity + Rules)

```
~/.brain/BRAIN.md

Sections:
  [Identity]     — who the brain is, communication style, autonomy level
  [Rules]        — the 5 non-negotiable rules (see Section 10)
  [Routing]      — which project gets which scope
  [Telegram]     — when to message proactively (significance tiers)
  [Tools]        — which MCPs are always-on vs lazy

Hard limit: 100 lines. Every line loaded every session.
```

### Layer 2: claude-mem Global SQLite

```
Storage:   ~/.brain/memory.db
Plugin:    claude-mem@thedotmack
Indexing:  SQLite full-text + optional ChromaDB embeddings

Every memory entry carries a `project` tag.

Cross-project search:  smart_search("auth patterns")
                       → returns matches from ALL projects
Project-scoped search: smart_search("auth", project="VibeForge")
                       → returns VibeForge memories only
Timeline:              timeline("last 30 days")
                       → chronological view across all projects

Captures automatically (PostToolUse hook):
  file writes/edits, bash commands, errors, decisions, session summaries

Store:    decisions, failed attempts, preferences, cross-project patterns
Do NOT:   store code snippets or file paths (use Graphify for structure)
```

### Layer 3: Graphify Per-Project

```
Each project has its own graph, loaded only when that project is active.

~/.brain/projects/[name]/
  knowledge/
    GRAPH_REPORT.md      ← navigation entry point (~500 tokens)
    wiki/index.md        ← Obsidian-compatible vault
    graph.json           ← raw graph data

Trigger rebuild:
  - git post-commit hook: graphify update (automatic)
  - daily maintenance agent: graphify update --all (if not run in 24h)
  - explicit: graphify rebuild [project]

Context injection rule (in BRAIN.md):
  "Before answering architecture questions about a project,
   read its GRAPH_REPORT.md. Navigate wiki/index.md for details."
```

### Layer 4: Context7

```
Plugin: context7@claude-plugins-official (always installed)
Trigger: automatic when brain works with any known library/API/CLI

Examples:
  "Let me write React code" → Context7 fetches current React docs
  "Use Stripe API" → Context7 fetches current Stripe API reference
  "Run docker compose" → Context7 fetches current Docker Compose syntax

Toggle off: add "no-context7" anywhere in your message
```

### Context Scoping at Session Start

When a session opens, the context_injector.py hook:
1. Detects current working directory
2. Matches CWD against INDEX.md project paths
3. If match: auto-loads that project's CLAUDE.md + graph summary
4. If no match: runs in global scope (INDEX + BRAIN.md only)
5. Logs scope decision to activity.jsonl

---

## 3. Directory Structure

```
~/.brain/                               ← GLOBAL BRAIN ROOT
│
├── BRAIN.md                            ← global identity + rules (<100 lines)
├── INDEX.md                            ← lightweight project map (<30 lines)
├── MEMORY.md                           ← global memory index (<50 lines)
├── memory.db                           ← claude-mem global SQLite [not in git]
│
├── .claude/
│   ├── settings.json                   ← MCPs, hooks, permissions, plugins
│   └── settings.local.json             ← personal overrides [not in git]
│
├── memory/                             ← Layer 1 memory files
│   ├── user_*.md                       ← user preference memories
│   ├── feedback_*.md                   ← correction / validation memories
│   ├── project_*.md                    ← active project context
│   └── reference_*.md                  ← external resource pointers
│
├── knowledge/                          ← Global knowledge vault
│   ├── META_INDEX.md                   ← cross-project concept index
│   └── wiki/
│       ├── research/                   ← research agent findings
│       │   └── [topic]/[date].md
│       ├── maintenance/                ← maintenance reports
│       │   └── [date].md
│       └── decisions/                  ← major architectural decisions
│           └── [topic].md
│
├── projects/                           ← Per-project workspaces
│   └── [ProjectName]/
│       ├── CLAUDE.md                   ← project-specific rules (imported on demand)
│       ├── knowledge/
│       │   ├── GRAPH_REPORT.md
│       │   └── wiki/
│       └── memory/
│           └── MEMORY.md               ← project memory pointers
│
├── tools/                              ← Installed tools
│   ├── mcps/                           ← custom MCP servers
│   ├── skills/                         ← custom Claude Code skills
│   │   ├── install-tool.md
│   │   ├── context-before-action.md
│   │   ├── design-agent.md
│   │   └── thinking-protocol.md
│   ├── scripts/                        ← automation scripts
│   │   ├── post_tool_cleanup.py
│   │   ├── session_close.py
│   │   ├── context_injector.py
│   │   ├── maintenance_daily.py
│   │   └── tg_notify.py               ← Telegram notification helper
│   └── TOOL_REGISTRY.md               ← index of all installed tools
│
├── agents/                             ← Specialized sub-agents
│   ├── researcher/
│   │   ├── agent.md                    ← agent prompt
│   │   └── topics.md                   ← research topics (user-configured)
│   ├── maintenance/
│   │   ├── agent.md
│   │   └── daily.md                    ← daily task list
│   └── builder/
│       └── agent.md
│
├── state/                              ← Runtime state [not in git]
│   ├── heartbeats/                     ← agent health files
│   ├── locks/                          ← session lock files
│   ├── cache/                          ← temporary computation cache
│   └── tg_throttle.json                ← Telegram rate limit state
│
├── logs/                               ← Active logs [not in git]
│   ├── sessions/YYYY/MM/               ← session logs
│   ├── activity.jsonl                  ← last 30 days activity
│   └── errors.jsonl                    ← error log
│
├── archive/                            ← Cold storage [not in git]
│   ├── logs/YYYY/MM/
│   └── state/
│
└── docs/                               ← Documentation
    ├── architecture/                   ← diagrams (PNG)
    └── guides/
        ├── INSTALL.md
        ├── DAILY_USE.md
        └── CUSTOMIZE.md
```

**Git strategy:**
```
Tracked (committed):   BRAIN.md, INDEX.md, MEMORY.md, memory/*.md,
                       tools/skills/*, tools/scripts/*, agents/*/agent.md,
                       projects/*/CLAUDE.md, docs/
Not tracked:           memory.db, state/, logs/, archive/, *.local.*, secrets
```

---

## 4. Communication — Telegram (Bidirectional, Proactive)

### Philosophy

The brain is a proactive assistant. It speaks when it has something worth saying — not just when asked. It does not spam. It uses good judgement about significance.

```
Pull (user → brain):  Ask anything. Query vault. Request research. Get status.
Push (brain → user):  Report completions. Request input. Alert on issues. Share plans.
```

### Significance Tiers

```
TIER 1 — CRITICAL (message immediately, always)
  → Brain is blocked and needs user input
  → Tool creation request (always ask before building)
  → Detects a serious error (broken tool, corrupted memory, failed maintenance)
  → About to make a significant self-modification (new BRAIN.md section, rule removal)
  Example: "I need to create a new MCP for X. Should I proceed? [y/n]"

TIER 2 — HIGH (message within current session or task completion)
  → Scheduled research agent completed — findings ready
  → Maintenance agent found something worth knowing (orphaned files, MCP health issue)
  → Brain completed a plan and it's ready for review
  → BRAIN.md or INDEX.md was auto-updated
  Example: "Research complete: 3 new Claude Code features worth adopting. Full notes in vault."

TIER 3 — MEDIUM (message at end of session, batch if multiple)
  → Minor MEMORY.md updates (new feedback entry, preference saved)
  → Routine maintenance completed with nothing unusual
  → Graphify rebuild completed after code changes
  Example: "Session wrap: 2 memories saved, graph rebuilt for VibeForge. No issues."

TIER 4 — SILENT (never message, log only)
  → Temp file cleanup
  → Cache invalidation
  → Log archiving
  → Lock file creation/deletion
  → Any routine PostToolUse activity
```

### Rate Limiting

```
Max proactive messages:  10 per hour (hard cap)
Quiet hours:             user-configured at install (e.g. 23:00–08:00)
Batching:               Tier 3 messages accumulate and send as one message at session end
Emergency override:     TIER 1 messages always send, ignore quiet hours and rate limits
```

### Message Format

```
Every proactive Telegram message includes:
  1. What happened (1 sentence)
  2. Why it matters (1 sentence, skip for obvious cases)
  3. What action is needed, if any ("reply y/n", "review the plan", "no action needed")
  4. Where to find full details ("Full report: ~/.brain/knowledge/wiki/maintenance/2026-04-17.md")
```

### Configuration

```
Configured at install time (onboarding question 6):
  - Bot token
  - Chat/topic thread ID
  - Quiet hours (optional)
  - Which tiers to enable (default: all)

Stored in: ~/.brain/BRAIN.md [Telegram] section
Not in git: actual bot token stored in ~/.brain/.env [gitignored]
```

---

## 5. Maintenance System

### Architecture Overview

```
Three tiers of maintenance run automatically without user involvement.
The brain notifies via Telegram only for Tier 2+ findings.

TIER 1 — Real-time (every tool call)
  Trigger:  PostToolUse hook
  Script:   tools/scripts/post_tool_cleanup.py
  Actions:  cleanup cache, log activity, validate state files
  Silent:   always

TIER 2 — End-of-session
  Trigger:  Stop hook
  Script:   tools/scripts/session_close.py
  Actions:  archive session log, graphify update (if code changed),
            compress claude-mem session, update MEMORY.md
  Message:  Tier 3 (batch summary at end)

TIER 3 — Daily (2am)
  Trigger:  CronCreate("0 2 * * *")
  Script:   agents/maintenance/daily.md
  Actions:  archive logs, memory reconciliation, MCP health check,
            graphify update --all, INDEX.md freshness check,
            telemetry report → propose BRAIN.md rule updates
  Message:  Tier 2 if issues found, Tier 4 if clean
```

### Hook Configuration

```json
{
  "hooks": {
    "PostToolUse": [{
      "matcher": ".*",
      "hooks": [{"type": "command",
        "command": "python3 ~/.brain/tools/scripts/post_tool_cleanup.py"}]
    }],
    "Stop": [{
      "matcher": "*",
      "hooks": [{"type": "command",
        "command": "python3 ~/.brain/tools/scripts/session_close.py"}]
    }],
    "UserPromptSubmit": [{
      "matcher": "*",
      "hooks": [{"type": "command",
        "command": "python3 ~/.brain/tools/scripts/context_injector.py"}]
    }]
  }
}
```

### post_tool_cleanup.py

```
Runs after every tool call:
  - Delete cache files older than 1 hour
  - Append tool event to logs/activity.jsonl
  - If tool call modified a file: mark project as "needs-graph-rebuild" in state/
  - If error detected in tool output: log to errors.jsonl
  - Validate state/locks/ (remove locks older than 6h — dead sessions)
  - SILENT: never messages Telegram
```

### session_close.py

```
Runs when agent finishes:
  - Move current session log to logs/sessions/YYYY/MM/
  - If "needs-graph-rebuild" flag set: run graphify update
  - Trigger claude-mem to compress and store current session
  - Check if any new memories were written → update MEMORY.md index
  - Clear state/cache/
  - Prepare Tier 3 batch summary for Telegram (send if Telegram configured)
```

### context_injector.py

```
Runs before every user message:
  - Detect CWD → match against INDEX.md → set project scope
  - If GRAPH_REPORT.md is stale (>7 days): schedule rebuild
  - If BRAIN.md + MEMORY.md exceed 150 lines: send Tier 2 Telegram alert
  - Check state/locks/ for conflicting sessions
  - Inject project scope silently into context
```

### Daily Maintenance Agent

```
agents/maintenance/daily.md defines these steps:

1. Archive logs/activity.jsonl entries >30 days → logs/archive/
2. Archive logs/sessions/ older than 30 days → archive/logs/
3. Run graphify update --all (all projects not rebuilt in 24h)
4. Check all entries in tools/TOOL_REGISTRY.md:
   → ping each MCP (call a no-op function)
   → log health to knowledge/wiki/maintenance/[date].md
   → if any MCP fails: send Tier 1 Telegram alert
5. Check INDEX.md for stale projects (no activity in 90 days):
   → mark as archived in INDEX.md
6. Memory reconciliation:
   → call claude-mem smart_search("contradicted OR stale OR outdated")
   → identify conflicts between claude-mem and MEMORY.md files
   → auto-resolve obvious conflicts (same fact, different dates → keep newer)
   → flag unresolvable conflicts → send Tier 2 Telegram: "Memory conflict found: X"
7. Telemetry loop (weekly only, not daily):
   → read logs/activity.jsonl for task success/failure patterns
   → identify rules in BRAIN.md that are frequently violated or redundant
   → propose changes: send Tier 2 Telegram: "Proposed BRAIN.md update: [change]. Apply? y/n"
   → if user replies y: apply change + git commit
8. Write report to knowledge/wiki/maintenance/[date].md
9. Send Tier 2 message if issues found, else Tier 4 (silent)
```

### Memory Hygiene Rules

```
BRAIN.md:   max 100 lines. Anything beyond is never read. Review monthly.
INDEX.md:   max 30 lines. One line per project/agent. Auto-updated by scripts.
MEMORY.md:  max 50 lines. Index only — each line is a pointer to a memory file.
memory.db:  auto-managed by claude-mem. Archive sessions >60 days monthly.
Vault:      knowledge/wiki/research/ auto-archived after 90 days if not referenced.
```

---

## 6. Tool System

### Tool Registry

Every installed tool is documented in `tools/TOOL_REGISTRY.md`:

```markdown
## Always-On MCPs (loaded at every session start)
| Name | Purpose | Source | Token cost |
|------|---------|--------|-----------|
| context7 | Live library docs | claude-plugins-official | ~200 tokens |
| claude-mem | Episodic memory | thedotmack | ~500 tokens |

## Lazy MCPs (loaded via subagent, not at session start)
| Name | Purpose | Source | Trigger |
|------|---------|--------|---------|
| computer | PC control, screenshots | built-in | UI tasks, verification |
| playwright | Browser automation | claude-plugins-official | web testing, web scraping |
| diagram-mcp | Architecture diagrams | local | architecture work |
| sequential-thinking | Complex reasoning | local | planning tasks |

## Skills (loaded only when triggered)
| Name | Trigger keywords | Purpose |
|------|-----------------|---------|
| brainstorming | creative/design/plan | Explore design space before acting |
| systematic-debugging | bug/error/fails | Root cause before fix |
| verification-before-completion | done/complete/finished | Mandatory check |
| test-driven-development | implement/build | TDD workflow |
| install-tool | install/add/need MCP | Research + install new tools |
| design-agent | create agent/schedule | Design new specialized agents |
| thinking-protocol | [auto] | Activate for any complex task |

## CLIs
| Name | Command | Purpose |
|------|---------|---------|
| graphify | graphify . | Knowledge graph builder |
| gh | gh pr create | GitHub CLI |
| claude | claude | Claude Code CLI |
```

### Lazy MCP Loading — The Subagent Pattern

```
Problem:   Loading 15+ MCPs at session start costs 2,000–30,000 tokens per MCP.
           That's the entire context budget before any work starts.

Solution:  Only 2 MCPs always-on (context7, claude-mem — ~700 tokens).
           Everything else: spawned via subagent with its own context window.

Pattern:
  Main agent needs playwright →
  Agent(subagent_type="general-purpose",
        tools=["mcp__playwright__*"],
        prompt="Use playwright to [specific task]") →
  Subagent runs with playwright in its context →
  Returns result to main agent →
  Main agent context stays clean

Future:    MCP Tool Search (rolling out) will handle this natively.
           When available, it deactivates unused tools and saves ~95% context.
           Update subagent pattern to native lazy loading when released.
```

### install-tool Skill

```
tools/skills/install-tool.md

Trigger: "install [tool]", "add MCP for [X]", "I need [capability]"

Workflow:
  1. Search context7: is there an official MCP for this library?
  2. Search claude.com/plugins: is there a Claude Code plugin?
  3. Search mcpclaudecode.com: community MCP?
  4. Search GitHub: repos matching the need
  5. Present top 3 options with install commands and tradeoffs
  6. Wait for user confirmation (always — tool creation is never auto)
  7. On confirm: run install command, update TOOL_REGISTRY.md
  8. Test: call a basic function to verify it works
  9. Run verification-before-completion
  10. If Telegram configured: send Tier 3 notification "Tool installed: [name]"
```

### design-agent Skill

```
tools/skills/design-agent.md

Trigger: "create agent", "I need an agent that", "schedule a task to"

Workflow:
  1. Clarify: what does the agent do? how often? what inputs/outputs?
  2. Research: does this agent type already exist in agents/?
  3. Draft: write agents/[name]/agent.md (purpose, inputs, steps, outputs)
  4. Send Tier 1 Telegram: "New agent designed: [name]. Review + approve? [y/n]"
  5. On approval: create files, set up CronCreate schedule
  6. Add agent to INDEX.md agents section
  7. First test run: execute once immediately, report result
```

### Context-Before-Action Rule

```
Add to BRAIN.md:
  "Before writing code using any external library, framework, API, or CLI:
   1. Call context7 resolve-library-id('[name]')
   2. If found: fetch relevant docs section before writing
   3. Skip with: add 'no-context7' to your message"

This prevents hallucination on API syntax, deprecated methods, and wrong versions.
```

---

## 7. The Thinking Protocol

The brain does not act immediately on complex tasks. It thinks first.

### When to Activate

```
Activate thinking protocol for:
  - Tasks with 3+ unknown variables
  - Any task that requires creating new files, MCPs, or agents
  - Design decisions (architecture, data model, API structure)
  - Debugging where root cause is unclear
  - Planning multi-step implementations

Skip for:
  - Simple queries ("what is X?")
  - One-step operations ("rename this file")
  - Clearly defined mechanical tasks
```

### The Protocol Steps

```
STEP 1 — BRAINSTORM (Skill: brainstorming)
  Goal: explore the design space before committing to an approach
  The brain talks to itself: "What are all the ways I could approach X?
  What are the tradeoffs? What am I missing? What could go wrong?"
  Output: 3–5 concrete approaches with clear tradeoffs

STEP 2 — PLAN (Skill: writing-plans)
  Goal: formalize the chosen approach into a step-by-step plan
  Output: numbered implementation steps, files to create/edit,
          acceptance criteria

STEP 3 — CHECK IN (Telegram Tier 2 if significant)
  For significant plans (new features, architecture changes, new agents):
  Send plan to Telegram: "Plan ready for [task]. Review before I start? [y/n/go]"
  Default timeout: if no reply in 10 min, proceed (configurable)

STEP 4 — EXECUTE (Skill: executing-plans)
  Follow the plan step by step
  Mark each step complete as it finishes

STEP 5 — VERIFY (Skill: verification-before-completion)
  Run environment-specific checks before claiming done:
    Python:     pytest && ruff check .
    Node/TS:    npm test && tsc --noEmit && eslint .
    UI task:    screenshot via computer MCP
    Web task:   Playwright screenshot + DOM inspection
    General:    re-read the acceptance criteria, confirm each is met
  If verification fails: fix and re-verify. Never claim done on a failing check.

STEP 6 — REPORT
  Send Tier 2 Telegram: "Task complete: [what was done]. [Verification result]."
```

---

## 8. Specialized Agents

### Researcher Agent

```
agents/researcher/agent.md

Purpose:   Research configured topics on a schedule. Save findings to vault.
           Notify via Telegram when done (Tier 2).
Schedule:  Configurable at install (default: Monday 08:00)
           Additional: runs on-demand when user asks

Topics file (agents/researcher/topics.md):
  - Claude Code new features and releases (weekly)
  - [user-defined at install]

Workflow:
  1. Read topics.md for this week's research items
  2. For each topic: WebSearch → synthesize → check against past findings
  3. Save findings to knowledge/wiki/research/[topic]/[date].md
  4. Update META_INDEX.md with new entries
  5. Send Tier 2 Telegram: "Research done: [N] topics. Notable: [1-line summary]"
     Full report in vault at: knowledge/wiki/research/[topic]/[date].md

Deduplication:   Compare with last run's findings. Only report NEW information.
```

### Maintenance Agent

```
agents/maintenance/agent.md

Purpose:   Keep the workspace clean, memories fresh, tools healthy.
Schedule:  Daily at 02:00 (CronCreate)
           Also runs on-demand: "run maintenance"

Follows the daily maintenance task list defined in Section 5.
Reports via Telegram:
  - Issues found: Tier 2 message
  - All clean: Tier 4 (silent)
```

### Builder Agent

```
agents/builder/agent.md

Purpose:   Research, design, and install new tools and agents.
Schedule:  On-demand only (triggered by user or install-tool skill)

Workflow:
  - Receives tool/capability description
  - Researches available options (context7, GitHub, MCP marketplaces)
  - Presents top 3 options to user via Telegram (Tier 1)
  - On approval: installs and tests the tool
  - Updates TOOL_REGISTRY.md and INDEX.md
```

### Agent Lifecycle

```
Creating an agent:
  1. Run design-agent skill
  2. Brain drafts agent.md → sends plan via Telegram (Tier 1)
  3. User approves → agent created in agents/[name]/
  4. Agent added to INDEX.md
  5. CronCreate schedule set (if recurring)
  6. First test run executed immediately

Updating an agent:
  1. Edit agents/[name]/agent.md
  2. Git commit (auto by session_close.py)
  3. Next scheduled run uses updated prompt

Retiring an agent:
  1. CronDelete existing schedule
  2. Move agents/[name]/ to archive/agents/[name]/
  3. Remove from INDEX.md
  4. Notify via Telegram Tier 3

Monitoring:
  - Daily maintenance checks each agent listed in INDEX.md
  - Verifies last run timestamp (stored in state/heartbeats/agent_[name].json)
  - If agent hasn't run in 2× its schedule interval: Tier 1 Telegram alert
```

---

## 9. Verification System

### The Iron Law

```
No non-trivial task is complete until it is verified.
"Non-trivial" = any task that modifies 2+ files, calls an external API,
               installs a tool, or changes system configuration.

The brain NEVER claims a task is done if any verification check fails.
```

### Verification Strategies by Environment

```
Python project:
  pytest --tb=short && ruff check . && python -c "import [main_module]"

Node/TypeScript:
  npm test && tsc --noEmit && eslint . --max-warnings 0

Web UI (frontend):
  computer MCP: take screenshot of the page
  playwright: navigate to the page, check for console errors
  visual inspection: does it look right?

API / backend change:
  Run the relevant test file
  Make a test API call and check response shape

File operations:
  Re-read the modified file, confirm changes are exactly as intended
  Run graphify update if code structure changed

Tool installation:
  Call a basic function on the newly installed MCP
  Verify output matches expected format

Agent creation:
  Run the agent once immediately
  Confirm it produces output in the expected location
```

### verification-before-completion Skill

```
tools/skills/verification-before-completion.md

Activates automatically before any completion claim.
Steps:
  1. Re-read the original task requirements
  2. List every acceptance criterion
  3. For each criterion: confirm it is met (with evidence)
  4. Run environment-appropriate verification commands
  5. If any failure: fix it, then re-run verification from scratch
  6. Only when ALL criteria pass: proceed to reporting completion
```

---

## 10. Token Strategy & Multi-Instance

### The Token Budget

```
Session start budget (target: <5,000 tokens):
  BRAIN.md (100 lines)      ~  2,000 tokens  always
  INDEX.md (30 lines)       ~    600 tokens  always
  MEMORY.md (50 lines)      ~  1,000 tokens  always
  context7 tool desc        ~    100 tokens  always
  claude-mem tool desc      ~    200 tokens  always
  ──────────────────────────────────────────────
  TOTAL always-loaded       ~  3,900 tokens  ✓

On project scope (additional ~2,000 tokens):
  Project CLAUDE.md         ~  1,500 tokens  on demand
  GRAPH_REPORT.md summary   ~    500 tokens  on demand
  ──────────────────────────────────────────────
  TOTAL with project scope  ~  5,900 tokens  ✓
```

### Multi-Instance (Multiple Claude Code Sessions)

```
Problem:  Two sessions running concurrently on the same ~/.brain/

Solution (agent teams pattern):
  - All shared state lives in files and memory.db, not in any session's context
  - state/locks/[session_id].json prevents concurrent writes to the same file
  - activity.jsonl is append-only (safe for concurrent writes on most OS)
  - memory.db uses SQLite WAL mode (safe for concurrent reads/writes)
  - Each session reads what it needs at start; does not assume others are idle

Coordination rule (in BRAIN.md):
  "Before writing to any shared state file, check state/locks/ for existing locks.
   Create a lock before writing, remove it after. Max lock lifetime: 30 seconds."
```

### Prompt Cache Awareness

```
Claude Code caches the system prompt (CLAUDE.md + BRAIN.md + MEMORY.md) for 5 minutes.
A cache hit costs 10% of normal token price (90% savings on system prompt).

Rules:
  1. Never shuffle or reorder BRAIN.md between turns — breaks the cache
  2. Active sessions (messages every <5 min) keep cache warm indefinitely
  3. For idle loops: sleep max 270 seconds (stays in cache window)
  4. If session is idle >5 min: accept the cache miss, sleep 1200–1800s instead
  5. Stable BRAIN.md + MEMORY.md = high cache hit rate = significantly lower cost
```

---

## 11. Multi-Machine Sync (Optional)

```
If the user works on multiple machines, ~/.brain/ can be synced via a private git repo.

Setup (configured at install):
  git init ~/.brain
  git remote add origin git@github.com:[user]/my-brain.git  (private repo)

~/.brain/.gitignore:
  memory.db           ← SQLite has binary conflicts; don't sync
  *.local.*           ← machine-specific overrides
  state/              ← runtime state is per-machine
  logs/               ← logs are local
  archive/            ← cold storage is local
  .env                ← secrets never in git

What syncs:
  BRAIN.md, INDEX.md, MEMORY.md, memory/*.md
  tools/skills/*, tools/scripts/*, agents/*/agent.md
  projects/*/CLAUDE.md, knowledge/wiki/
  docs/

Sync strategy:
  Push:  session_close.py runs git commit + git push at session end
  Pull:  context_injector.py runs git pull at session start
  Conflicts: handled by git merge; if conflict in BRAIN.md → Tier 1 Telegram alert

Note: memory.db is NOT synced. Each machine has its own episodic memory.
      Cross-machine episodic search is not supported (by design — complexity vs value).
```

---

## 12. Self-Modification System

```
The brain can modify its own configuration files:
  BRAIN.md, INDEX.md, MEMORY.md, memory/*.md, projects/*/CLAUDE.md

Rules:
  - Every modification is immediately committed to git with a descriptive message
  - For MINOR changes (new memory entry, date update, adding a pointer):
    → Apply silently + commit + Tier 3 notification batch
  - For SIGNIFICANT changes (new rule in BRAIN.md, rule removed, agent added):
    → Send Tier 1 Telegram: "Proposed change: [description]. Apply? [y/n/edit]"
    → Wait for user response before applying
    → On y: apply + commit "brain: [description] (user-approved)"
    → On edit: user sends new version via Telegram, brain applies + commits
    → On n: discard, log to knowledge/wiki/decisions/[date].md

Git commit format for self-modifications:
  "brain: add memory — [topic] (auto)"
  "brain: update INDEX — added VibeForge project (auto)"
  "brain: update BRAIN.md — [rule change] (user-approved)"

Emergency rollback:
  "undo last brain change" → git revert HEAD~1 (the last self-modification commit)
```

---

## 13. Error Recovery & Privacy

### Error Recovery

```
Graphify fails to rebuild:
  → Log error to logs/errors.jsonl
  → Send Tier 1 Telegram if it's the second consecutive failure
  → Continue session using stale graph (mark as stale in INDEX.md)

claude-mem SQLite corruption:
  → Detected by session_close.py (SQLite integrity check)
  → Backup: cp memory.db memory.db.backup.[timestamp]
  → Attempt repair: sqlite3 memory.db ".recover"
  → Send Tier 1 Telegram: "Memory database error. Backup created. Check needed."

MCP fails to respond:
  → Log to errors.jsonl
  → Remove from available tools for this session
  → If it's an always-on MCP: send Tier 1 Telegram
  → Daily maintenance will attempt to ping again

Scheduled agent fails:
  → Log full error to knowledge/wiki/maintenance/errors/[agent]_[date].md
  → Send Tier 2 Telegram: "Agent [name] failed. Error logged."
  → Next scheduled run will retry from scratch

Script crash (hooks fail):
  → Hooks failing should never block the user's session
  → All hook scripts wrap in try/except; errors go to logs/errors.jsonl only
  → Hook scripts never exit with non-zero code (would block Claude Code)
```

### Privacy

```
Never tracked (always in .gitignore):
  ~/.brain/.env           ← Telegram token, API keys
  ~/.brain/memory.db      ← all session memories, potentially sensitive
  ~/.brain/state/         ← runtime state
  ~/.brain/logs/          ← session contents

Note in BRAIN.md:
  "The memory.db contains all captured tool actions from all sessions.
   It is local-only. It is never transmitted anywhere."

Optional: encrypt memory.db at rest using SQLCipher (advanced, opt-in at install)
```

---

## 14. GitHub Distribution & Packaging

### Repository Structure

```
github.com/[author]/claude-superbrain/
│
├── README.md                   ← "Install SuperBrain in 2 commands"
├── install.sh                  ← macOS / Linux installer
├── install.ps1                 ← Windows installer
├── superbrain.py               ← CLI: `superbrain update`, `superbrain status`
│
├── template/                   ← Brain/ template (copied to ~/.brain/)
│   ├── BRAIN.md                ← pre-written global identity template
│   ├── INDEX.md                ← empty index template
│   ├── MEMORY.md               ← memory index template
│   ├── .claude/
│   │   └── settings.json       ← pre-configured hooks + 2 always-on MCPs
│   ├── tools/
│   │   ├── skills/             ← all pre-built skills
│   │   └── scripts/            ← all maintenance scripts
│   └── agents/
│       ├── researcher/
│       └── maintenance/
│
├── onboarding/
│   └── onboard.py              ← interactive 6-question setup
│
├── plugin/
│   └── plugin.json             ← Claude Code plugin manifest
│
└── docs/
    ├── INSTALL.md
    ├── CUSTOMIZE.md
    └── architecture/           ← diagrams
```

### Installation

```bash
# Option 1: One-command (recommended)
curl -fsSL https://raw.githubusercontent.com/[author]/claude-superbrain/main/install.sh | bash

# Option 2: Windows PowerShell
irm https://raw.githubusercontent.com/[author]/claude-superbrain/main/install.ps1 | iex

# Option 3: Claude Code plugin (after marketplace publish)
claude plugin install superbrain

# Option 4: Manual
git clone https://github.com/[author]/claude-superbrain
cd claude-superbrain && ./install.sh
```

### What the Installer Does (Non-Destructive)

```
1. Create ~/.brain/ from template/
2. Merge BRAIN.md rules as a clearly-marked section in ~/.claude/CLAUDE.md
   (never overwrites existing content — appends under "## SuperBrain" header)
3. Install required plugins: claude-mem@thedotmack, context7@claude-plugins-official,
   superpowers@claude-plugins-official
4. Merge hooks into ~/.claude/settings.json (additive — preserves existing hooks)
5. Run: graphify ~/.brain --obsidian (initial knowledge graph)
6. Set up git in ~/.brain/ (for self-modification tracking)
7. Run onboarding: python3 onboarding/onboard.py
8. Set up daily maintenance CronCreate: 0 2 * * *
9. Print: "✅ SuperBrain installed. Open any project in Claude Code to begin."
```

### Onboarding Questionnaire

```
Question 1: What is your main use case?
  [1] Software development  [2] Research  [3] Business / productivity
  [4] Creative work         [5] Mixed / everything
  → Sets which MCPs to suggest, which research topics to start with

Question 2: What languages or frameworks do you use? (comma-separated, or skip)
  → Pre-registers these in context7 for faster doc fetching

Question 3: Telegram notification bot? (optional)
  → y: paste bot token, then chat/topic thread ID
  → n: skip (can add later in BRAIN.md)

Question 4: Quiet hours? (no Tier 1-2 Telegram messages during these hours)
  → e.g. "23:00-08:00" or skip

Question 5: Verification style?
  [1] Screenshots (computer MCP)  [2] Tests  [3] Both  [4] Minimal
  → Configures verification-before-completion default strategy

Question 6: Sync brain across machines? (optional)
  → y: create or connect a private git remote (walked through step by step)
  → n: local only

Question 7: Any recurring research topics? (optional, one per line, blank to finish)
  → Added to agents/researcher/topics.md
  → Examples: "Claude Code new features weekly", "AI agent papers monthly"
```

### Update Mechanism

```
Updating SuperBrain itself (not user config):
  superbrain update
  → git pull in the superbrain repo
  → re-run install.sh --update-only (preserves ~/.brain/ user customizations)
  → migrates any changed template files (diffed, not overwritten)
  → sends Tier 3 notification: "SuperBrain updated to v[X.Y]"

Migration safety:
  - User-modified files in ~/.brain/ are NEVER overwritten
  - Only template files not modified by user are updated
  - Changes are shown as a diff before applying
  - Full git history in ~/.brain/ means any change is rollback-able
```

---

## 15. Implementation Plan

### Phase 1 — Foundation (Day 1)
- [ ] Create `~/.brain/` template directory structure
- [ ] Write BRAIN.md template (global identity, communication rules, all 5 non-negotiable rules)
- [ ] Write INDEX.md template
- [ ] Write MEMORY.md template
- [ ] Write `.claude/settings.json` with hooks + 2 always-on MCPs
- [ ] Write `install.sh` and `install.ps1` (steps 1–8 of installer, without onboarding)
- [ ] Initialize GitHub repo with README

### Phase 2 — Memory Layer (Day 2)
- [ ] Configure claude-mem to use `~/.brain/memory.db` as global DB
- [ ] Verify PostToolUse hook fires and writes to memory.db correctly
- [ ] Run graphify on ~/.brain/ — verify GRAPH_REPORT.md generated
- [ ] Test INDEX.md context injection: open a project, verify scope is set correctly
- [ ] Test cross-project search: `smart_search("topic")` returns from all projects

### Phase 3 — Maintenance & Hooks (Day 3)
- [ ] Write `post_tool_cleanup.py` (cache cleanup, activity log, lock validation)
- [ ] Write `session_close.py` (archive, graphify update, claude-mem compress)
- [ ] Write `context_injector.py` (scope detection, freshness check, BRAIN.md size check)
- [ ] Write `maintenance_daily.py` (archive logs, memory reconcile, MCP health)
- [ ] Write `agents/maintenance/daily.md` agent prompt
- [ ] Write `tg_notify.py` (significance-tier-aware Telegram sender with rate limiting)
- [ ] Configure CronCreate: `0 2 * * *`
- [ ] Test: verify all hooks fire, scripts run cleanly, Telegram receives test notification

### Phase 4 — Tool System & Skills (Day 4)
- [ ] Write `install-tool.md` skill
- [ ] Write `design-agent.md` skill
- [ ] Write `thinking-protocol.md` skill (wraps brainstorming → writing-plans → executing-plans → verification)
- [ ] Write `context-before-action.md` skill
- [ ] Write `TOOL_REGISTRY.md` template with initial tool list
- [ ] Test lazy MCP loading: spawn subagent with playwright, verify main context stays clean
- [ ] Test design-agent: create a test agent, verify it runs and reports via Telegram

### Phase 5 — Verification & Communication (Day 5)
- [ ] Write `verification-before-completion.md` skill with all environment strategies
- [ ] Test Telegram bidirectional:
  - Trigger a Tier 1 (block + ask) → verify message sent
  - Trigger a Tier 2 (task complete) → verify message sent
  - Trigger a Tier 4 (silent) → verify NO message sent
  - Send a query → verify brain responds
- [ ] Test self-modification:
  - Minor: add a memory entry → verify silent git commit
  - Significant: propose BRAIN.md change → verify Tier 1 Telegram + user approval flow
- [ ] Test error recovery: corrupt a lock file, verify cleanup script handles it

### Phase 6 — Onboarding & Packaging (Day 6–7)
- [ ] Write `onboarding/onboard.py` (7 questions, writes results to BRAIN.md + config)
- [ ] Integrate onboarding into `install.sh` (step 7)
- [ ] Test full fresh install on a machine with no prior Claude Code setup:
  - Run install.sh → answer onboarding → open Claude Code → verify brain is active
- [ ] Generate updated architecture diagrams (memory_layers, directory, maintenance, telegram_flow)
- [ ] Write `docs/INSTALL.md`, `docs/CUSTOMIZE.md`, `docs/DAILY_USE.md`
- [ ] Write `plugin/plugin.json` for Claude Code marketplace
- [ ] Submit to Claude Code marketplace
- [ ] Tag v1.0.0 on GitHub, write release notes

---

## 16. The 5 Non-Negotiable Rules

These live in BRAIN.md and govern every session:

```
1. CLAUDE.md + BRAIN.md + MEMORY.md combined never exceed 150 lines.
   Every line costs a token every turn. If this limit is exceeded,
   send Tier 1 Telegram immediately.

2. Never claim a task is done without running verification.
   Run the appropriate check (test/screenshot/re-read) and confirm it passes.
   If it fails, fix it. Then re-verify. Never skip this.

3. Always run Context7 before writing code with any external library.
   This takes 5 seconds and prevents hours of debugging wrong APIs.
   Toggle: add "no-context7" to skip.

4. Every self-modification is committed to git immediately.
   Minor changes: silent auto-commit. Significant changes: ask first.
   Rollback: "undo last brain change" → git revert HEAD~1.

5. Tool and agent creation always requires user approval.
   Research options, propose the best one, wait for confirmation.
   Never install or build anything autonomously.
```

---

## 17. Gap Verification Checklist

Every previously identified gap is now resolved:

| Gap | Resolution | Section |
|-----|-----------|---------|
| Cross-workspace memory portability | Global SQLite at ~/.brain/memory.db, tagged by project | §2, Layer 2 |
| Memory conflict resolution | Daily maintenance agent reconciles claude-mem vs MEMORY.md | §5, daily maintenance |
| Telemetry / learning loop | Weekly: read activity log → propose BRAIN.md updates → user approves | §5, daily maintenance |
| MCP health monitoring | Daily maintenance pings each MCP in TOOL_REGISTRY.md | §5, daily maintenance |
| Research agent delivery | Saved to knowledge/wiki/research/; Telegram summary on completion (Tier 2) | §8, researcher agent |
| Native MCP lazy loading | Subagent pattern now; update to native Tool Search when released | §6, lazy loading |
| Multi-machine sync | Optional git private repo sync via session hooks; sensitive files gitignored | §11 |
| Agent lifecycle management | Full create/update/retire/monitor cycle via design-agent skill | §8, agent lifecycle |
| Proactive Telegram philosophy | 4-tier significance system; brain messages when it has something worth saying | §4 |
| Rate limiting for notifications | Max 10/hour, quiet hours, Tier 3 batching | §4, rate limiting |
| Update mechanism for SuperBrain | `superbrain update` CLI, migration-safe, diff before apply | §14 |
| Error recovery | Explicit recovery paths for all failure modes; hooks never crash sessions | §13 |
| Privacy & git strategy | memory.db + secrets + state + logs all gitignored; explicit rules | §13 |
| Context scoping at session start | context_injector.py detects CWD → matches INDEX.md → auto-scopes | §5, context_injector |
| Self-modification safety | Tiered: minor auto-commit, significant requires Telegram approval | §12 |
| Version control for memory | MEMORY.md files tracked; memory.db gitignored (by design) | §13 |
| Non-technical user onboarding | 7-question interactive onboard.py, no JSON editing required | §14, onboarding |
| Index freshness | context_injector.py checks GRAPH_REPORT.md staleness daily | §5 |
| Thinking protocol | Explicit 6-step protocol: brainstorm → plan → check-in → execute → verify → report | §7 |
| MCP for creating agents | design-agent skill handles full lifecycle | §6, §8 |

---

*SuperBrain Architecture v2.0 — 2026-04-17*
*Next architecture review: 2026-07-17 (quarterly)*
*Implementation start: pending Phase 1 go-ahead*
