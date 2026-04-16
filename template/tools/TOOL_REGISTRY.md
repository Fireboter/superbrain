# Tool Registry

## Always-On MCPs (loaded at every session start)

| Name | Purpose | Source | Token cost |
|------|---------|--------|-----------|
| context7 | Live library docs — fetch current API docs before coding | claude-plugins-official | ~200 tokens |
| claude-mem | Episodic memory — auto-captures all sessions, cross-project search | thedotmack | ~500 tokens |

## Lazy MCPs (loaded via subagent, not at session start)

| Name | Purpose | Source | Trigger |
|------|---------|--------|---------|
| computer | PC control, screenshots, desktop UI | built-in | UI tasks, verification |
| playwright | Browser automation, web testing | claude-plugins-official | web testing, web scraping |
| diagram-mcp | Architecture diagrams via Graphviz | local | architecture work |
| sequential-thinking | Structured multi-step reasoning | local | complex planning |

## Skills (loaded only when triggered)

| Name | Trigger keywords | Purpose |
|------|-----------------|---------|
| context-before-action | [auto on library use] | Always fetch live docs before coding with external libs |
| brainstorming | creative/design/plan | Explore design space before acting |
| systematic-debugging | bug/error/fails/broken | Root cause analysis before fixing |
| verification-before-completion | done/complete/finished/ready | Mandatory check before claiming done |
| test-driven-development | implement/build/write tests | TDD workflow |
| install-tool | install/add/need MCP/need tool | Research and install new tools |
| design-agent | create agent/schedule task/automate | Design and deploy new specialized agents |
| thinking-protocol | [auto on complex tasks] | 6-step brainstorm→plan→execute→verify |

## CLIs

| Name | Install | Purpose |
|------|---------|---------|
| graphify | `pip install graphify` | Knowledge graph builder — 71.5x token savings vs raw reads |
| gh | `brew install gh` / `winget install gh` | GitHub CLI |
| claude | `npm install -g @anthropic-ai/claude-code` | Claude Code CLI |

---
*Update this file when adding or removing tools.*
*Install date and version tracked by session_close.py.*
