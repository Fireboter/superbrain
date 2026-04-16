# Installation Guide

## Requirements

- Claude Code CLI installed (`npm install -g @anthropic-ai/claude-code`)
- Python 3.8+
- Git

## Install (5 minutes)

### macOS / Linux

```bash
git clone https://github.com/[author]/claude-superbrain
cd claude-superbrain && ./install.sh
```

Or one-liner:
```bash
curl -fsSL https://raw.githubusercontent.com/[author]/claude-superbrain/main/install.sh | bash
```

### Windows (PowerShell)

```powershell
git clone https://github.com/[author]/claude-superbrain
cd claude-superbrain; .\install.ps1
```

## What the Installer Does

The installer is **non-destructive** — it never overwrites your existing files.

1. **Creates `~/.brain/`** from the template directory
2. **Appends a `## SuperBrain` section** to `~/.claude/CLAUDE.md` (doesn't overwrite)
3. **Installs 3 plugins**: `claude-mem@thedotmack`, `context7@claude-plugins-official`, `superpowers@claude-plugins-official`
4. **Merges hooks** into `~/.claude/settings.json` (additive — preserves your existing hooks)
5. **Runs graphify** to build the initial knowledge graph (if graphify is installed)
6. **Initializes git** in `~/.brain/` for self-modification tracking
7. **Runs onboarding** — 7 quick questions to personalize your brain
8. **Prints success** with next steps

## Onboarding Questions

The onboarding wizard asks 7 questions. All are optional (press Enter to skip):

1. **Use case** — sets which MCPs to suggest and research topics to pre-configure
2. **Languages/frameworks** — pre-registers these in Context7 for faster doc fetching
3. **Telegram bot** — paste your bot token and chat ID for notifications
4. **Quiet hours** — time range for suppressing non-critical notifications
5. **Verification style** — screenshots, tests, or both
6. **Multi-machine sync** — optional private git remote for cross-machine sync
7. **Research topics** — recurring topics for the researcher agent

## Manual Plugin Install

If the installer can't run `claude plugin install`, do it manually:

```bash
claude plugin install claude-mem@thedotmack
claude plugin install context7@claude-plugins-official
claude plugin install superpowers@claude-plugins-official
```

## Optional: Graphify

Graphify builds structural knowledge graphs for your projects (71.5x token savings vs reading raw files):

```bash
pip install graphify
graphify ~/.brain --obsidian
```

## Optional: Multi-Machine Sync

Create a private GitHub repo, then run:

```bash
cd ~/.brain
git remote add origin git@github.com:[you]/my-brain.git
git push -u origin main
```

The session hooks will auto-push/pull at each session end/start.
Never put your `.env` file in a public repo — it's gitignored by default.

## Update

```bash
cd claude-superbrain && git pull && ./install.sh --update-only
```

Or using the CLI:
```bash
python3 superbrain.py update
```

## Uninstall

```bash
rm -rf ~/.brain
# Remove the "## SuperBrain" section from ~/.claude/CLAUDE.md
# Remove hooks from ~/.claude/settings.json
```
