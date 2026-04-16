#!/usr/bin/env bash
# SuperBrain Installer — macOS / Linux
# Usage: curl -fsSL https://raw.githubusercontent.com/[author]/claude-superbrain/main/install.sh | bash
# Or:    ./install.sh
# Or:    ./install.sh --update-only  (preserves user customizations)

set -e

# Handle both direct execution and curl | bash piping
if [ -n "${BASH_SOURCE[0]}" ] && [ "${BASH_SOURCE[0]}" != "bash" ]; then
  REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
else
  # Piped via curl — clone the repo to a temp dir
  REPO_DIR="$(mktemp -d)/claude-superbrain"
  git clone --depth=1 https://github.com/[author]/claude-superbrain "$REPO_DIR" 2>/dev/null
fi

BRAIN_DIR="$HOME/.brain"
UPDATE_ONLY=false

for arg in "$@"; do
  [[ "$arg" == "--update-only" ]] && UPDATE_ONLY=true
done

echo ""
echo "🧠 SuperBrain Installer"
echo "────────────────────────────────"

# Step 1 — Create ~/.brain/ from template
echo "→ [1/8] Setting up ~/.brain/ directory..."

if [ "$UPDATE_ONLY" = true ]; then
  echo "  Update mode: preserving user customizations..."
  # Only copy template files not modified by the user
  rsync -av --ignore-existing "$REPO_DIR/template/" "$BRAIN_DIR/" 2>/dev/null || \
    cp -rn "$REPO_DIR/template/." "$BRAIN_DIR/"
else
  if [ -d "$BRAIN_DIR" ]; then
    echo "  ~/.brain/ already exists — merging (your files are safe)..."
    cp -rn "$REPO_DIR/template/." "$BRAIN_DIR/"
  else
    cp -r "$REPO_DIR/template" "$BRAIN_DIR"
  fi
fi

# Step 2 — Merge BRAIN.md rules into ~/.claude/CLAUDE.md
echo "→ [2/8] Adding SuperBrain to Claude Code config..."
CLAUDE_DIR="$HOME/.claude"
CLAUDE_MD="$CLAUDE_DIR/CLAUDE.md"
mkdir -p "$CLAUDE_DIR"

if [ -f "$CLAUDE_MD" ]; then
  if ! grep -q "## SuperBrain" "$CLAUDE_MD"; then
    echo "" >> "$CLAUDE_MD"
    echo "## SuperBrain" >> "$CLAUDE_MD"
    echo "" >> "$CLAUDE_MD"
    echo "BRAIN.md is loaded at \`~/.brain/BRAIN.md\`. It defines your global identity, rules, and routing." >> "$CLAUDE_MD"
    echo "INDEX.md is at \`~/.brain/INDEX.md\`. It is the lightweight project map loaded every session." >> "$CLAUDE_MD"
    echo "MEMORY.md index is at \`~/.brain/MEMORY.md\`." >> "$CLAUDE_MD"
    echo "" >> "$CLAUDE_MD"
    cat "$BRAIN_DIR/BRAIN.md" >> "$CLAUDE_MD"
    echo "" >> "$CLAUDE_MD"
    echo "---" >> "$CLAUDE_MD"
    echo "  Appended SuperBrain section to $CLAUDE_MD"
  else
    echo "  SuperBrain section already present in CLAUDE.md — skipping"
  fi
else
  cat > "$CLAUDE_MD" << 'CLAUDE_EOF'
# Claude Code — Global Configuration

## SuperBrain

BRAIN.md is loaded at `~/.brain/BRAIN.md`. It defines your global identity, rules, and routing.
INDEX.md is at `~/.brain/INDEX.md`. It is the lightweight project map loaded every session.
MEMORY.md index is at `~/.brain/MEMORY.md`.

CLAUDE_EOF
  cat "$BRAIN_DIR/BRAIN.md" >> "$CLAUDE_MD"
fi

# Step 3 — Install required plugins
echo "→ [3/8] Installing required plugins..."
if command -v claude &>/dev/null; then
  claude plugin install claude-mem@thedotmack 2>/dev/null || echo "  claude-mem: install manually if this failed"
  claude plugin install context7@claude-plugins-official 2>/dev/null || echo "  context7: install manually if this failed"
  claude plugin install superpowers@claude-plugins-official 2>/dev/null || echo "  superpowers: install manually if this failed"
else
  echo "  claude CLI not found — install plugins manually:"
  echo "  claude plugin install claude-mem@thedotmack"
  echo "  claude plugin install context7@claude-plugins-official"
fi

# Step 4 — Merge hooks into ~/.claude/settings.json
echo "→ [4/8] Configuring hooks..."
SETTINGS="$CLAUDE_DIR/settings.json"
TEMPLATE_SETTINGS="$BRAIN_DIR/.claude/settings.json"

if [ ! -f "$SETTINGS" ]; then
  cp "$TEMPLATE_SETTINGS" "$SETTINGS"
  echo "  Created $SETTINGS with SuperBrain hooks"
else
  echo "  $SETTINGS already exists — merging hooks manually:"
  echo "  Add the hooks from $TEMPLATE_SETTINGS to $SETTINGS"
  echo "  (Manual merge required to preserve your existing settings)"
fi

# Step 5 — Run graphify if available
echo "→ [5/8] Building initial knowledge graph..."
if command -v graphify &>/dev/null; then
  graphify "$BRAIN_DIR" --obsidian 2>/dev/null || echo "  graphify not available — run: graphify ~/.brain --obsidian"
else
  echo "  graphify not found — install with: pip install graphify"
  echo "  Then run: graphify ~/.brain --obsidian"
fi

# Step 6 — Initialize git in ~/.brain/
echo "→ [6/8] Initializing git in ~/.brain/ for self-modification tracking..."
if [ ! -d "$BRAIN_DIR/.git" ]; then
  git -C "$BRAIN_DIR" init -q
  git -C "$BRAIN_DIR" add -A
  git -C "$BRAIN_DIR" commit -q -m "brain: initial SuperBrain install"
  echo "  Initialized git repo at ~/.brain/"
else
  echo "  Git repo already exists at ~/.brain/"
fi

# Step 7 — Run onboarding
echo "→ [7/8] Running onboarding..."
if [ "$UPDATE_ONLY" = false ]; then
  python3 "$REPO_DIR/onboarding/onboard.py" --brain-dir "$BRAIN_DIR"
else
  echo "  Skipping onboarding (update mode)"
fi

# Step 8 — Print success
echo ""
echo "────────────────────────────────"
echo "✅ SuperBrain installed successfully!"
echo ""
echo "Next steps:"
echo "  1. Open any project in Claude Code"
echo "  2. The brain will activate automatically"
echo "  3. Send a message to get started"
echo ""
echo "Your brain lives at: ~/.brain/"
echo "Edit ~/.brain/BRAIN.md to customize identity and rules."
echo ""
