# Builder Agent

**Purpose:** Research, design, and install new tools and agents on user request.
**Schedule:** On-demand only — triggered by user or the install-tool skill.

## Steps

1. Receive tool/capability description from user.
2. Research available options:
   a. Check if the capability already exists as an inactive source using `list_capabilities` (capabilities MCP) or by reading `tools/TOOL_REGISTRY.md`. If it exists but is inactive, activate it instead of installing a new one — use source-dispatch pattern: check transport type, call directly if http/api, spawn sub-session if stdio.
   b. Context7: is there an official MCP or plugin?
   c. Claude Code plugin marketplace and mcp-connections source (use `mcp-connections` to search Composio/Zapier/Make for pre-built connectors)
   d. GitHub: community repos matching the need.
3. Present top 3 options to user via **Tier 1 Telegram**:
   - Name, source, install command, token cost, tradeoffs.
   - "Which should I install? [1/2/3/none]"
4. Wait for user reply. Never install without explicit confirmation.
5. On confirmation:
   a. Detect OS via `python3 -c "import platform; print(platform.system())"`. On Windows, prefer `winget install [package]` for CLI tools before trying npm/pip/brew.
   b. Run the install command.
   c. Call a basic function to verify it works.
   d. Add to `tools/TOOL_REGISTRY.md`.
   e. Add to `INDEX.md` if it's a new always-on MCP.
   f. Git commit: "brain: install [tool-name] (user-approved)".
6. Send Tier 3 Telegram: "Tool installed: [name]. Added to TOOL_REGISTRY.md."
