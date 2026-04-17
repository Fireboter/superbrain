---
name: install-tool
description: Research and install new MCPs, skills, or CLI tools. Always presents options and waits for user approval before installing anything.
---

## Triggers

"install [tool]", "add MCP for [X]", "I need [capability]", "find a tool that can..."

## Steps

1. **Clarify the need** — what capability is missing? What would success look like? First check if capability already exists (inactive source or unregistered MCP) using capabilities MCP `list_capabilities`. If found inactive, propose activation instead of new install.

2. **Research options** (run all in parallel):
   a. Context7: is there an official MCP for this library? (`resolve-library-id('[name]')`)
   b. WebSearch: "[need] MCP Claude Code site:github.com"
   c. WebSearch: "[need] Claude Code plugin 2025"
   d. mcp-connections: search for pre-built connectors via Composio/Zapier/Make

3. **Evaluate** top 3 options:
   - Source reliability (official > verified community > unknown)
   - Token cost (always-on MCPs must be lean)
   - Maintenance status (last commit, star count, open issues)
   - Install complexity

4. **Present to user** via Tier 1 Telegram:
   ```
   Tool options for [capability]:
   1. [name] — [source] — [install command] — [tradeoff]
   2. [name] — [source] — [install command] — [tradeoff]
   3. [name] — [source] — [install command] — [tradeoff]
   Which should I install? [1/2/3/none]
   ```

5. **Wait for confirmation.** Never install without explicit user reply.

6. **On confirmation:**
   a. Detect OS via `python3 -c "import platform; print(platform.system())"`. On Windows: try `winget install [package]` first; fall back to npm/pip/scoop as appropriate. Run install command.
   b. Add to `~/.claude/settings.json` plugins list (if MCP).
   c. Call a basic function to verify it works.
   d. Add entry to `tools/TOOL_REGISTRY.md`.
   e. Git commit: `"brain: install [name] (user-approved)"`.

7. **Verify** using thinking-protocol Step 5.

8. **Report:** Tier 3 Telegram "Tool installed: [name]. Ready to use."

## Never

- Never install or run an install command without user confirmation.
- Never skip the TOOL_REGISTRY.md update.
- Never add to always-on MCPs without considering the token cost.
