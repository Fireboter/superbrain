# 🧠 SuperBrain

> A single-directory, installable workspace that turns Claude Code into a persistent,
> self-maintaining, self-equipping brain. Works for any person, any use case.

## Install in 2 commands

**macOS / Linux:**
```bash
git clone https://github.com/[author]/claude-superbrain
cd claude-superbrain && ./install.sh
```

**Windows:**
```powershell
git clone https://github.com/[author]/claude-superbrain
cd claude-superbrain; .\install.ps1
```

**One-liner (macOS/Linux):**
```bash
curl -fsSL https://raw.githubusercontent.com/[author]/claude-superbrain/main/install.sh | bash
```

The installer runs a 7-question onboarding wizard. It takes under 5 minutes.

---

## What you get

| Property | What It Means |
|---|---|
| **Memory** | Remembers across every session without hallucinating. 4-layer system: identity rules, episodic memory, structural knowledge, live docs. |
| **Maintenance** | Cleans itself, archives stale content, rebuilds indexes, monitors tool health. Runs automatically every day at 2am. |
| **Tools** | Knows how to research and install new MCPs, skills, and CLIs. Always asks before building. |
| **Thinking** | Brainstorms before acting on complex tasks. Plans before executing. Verifies before claiming done. |
| **Communication** | Proactively messages via Telegram when it has something worth saying. Never spams. |
| **Adaptability** | Personalizes to any use case at install. Can design and deploy specialized sub-agents. |

---

## Token cost: 3,900 tokens at session start

```
BRAIN.md (identity + rules)   ~2,000 tokens  always loaded
INDEX.md (project map)          ~600 tokens  always loaded
MEMORY.md (memory index)      ~1,000 tokens  always loaded
context7 tool                   ~100 tokens  always loaded
claude-mem tool                 ~200 tokens  always loaded
─────────────────────────────────────────────────────────
TOTAL                         ~3,900 tokens  ✓

vs old approach (6 flat tools)  ~20,000–50,000 tokens
```

Everything else (project graphs, library docs, episodic memory) loads lazily, only when needed.

---

## Directory structure

```
~/.brain/
├── BRAIN.md          ← your identity and rules (<100 lines)
├── INDEX.md          ← lightweight project map (<30 lines)
├── MEMORY.md         ← memory index (<50 lines)
├── memory.db         ← episodic memory SQLite [local only, not in git]
├── tools/
│   ├── skills/       ← thinking, install-tool, design-agent, verification
│   └── scripts/      ← maintenance hooks (post-tool, session-close, injector)
├── agents/
│   ├── researcher/   ← weekly research agent
│   └── maintenance/  ← daily cleanup agent
├── knowledge/
│   └── wiki/         ← research findings, decisions, maintenance reports
└── projects/         ← per-project CLAUDE.md + knowledge graphs
```

---

## The 5 Rules

These live in BRAIN.md and govern every session:

1. BRAIN.md + MEMORY.md combined never exceed 150 lines.
2. Never claim a task is done without running verification.
3. Always run Context7 before writing code with any external library.
4. Every self-modification committed to git immediately.
5. Tool and agent creation always requires user approval.

---

## Telegram (optional)

Configure during onboarding. The brain messages proactively — but only when it has something worth saying:

- **CRITICAL** — blocked, tool request, serious error (always, bypass quiet hours)
- **HIGH** — research done, plan ready, maintenance found issues
- **MEDIUM** — batched at session end
- **SILENT** — routine ops, never messaged

Max 10 proactive messages/hour. Configurable quiet hours.

---

## Update

```bash
cd claude-superbrain && git pull && ./install.sh --update-only
```

User customizations in `~/.brain/` are never overwritten.

---

## Architecture

Full architecture: [SUPERBRAIN_ARCHITECTURE.md](docs/SUPERBRAIN_ARCHITECTURE.md)

![Memory layers](docs/architecture/memory_layers.png)

---

## License

MIT
