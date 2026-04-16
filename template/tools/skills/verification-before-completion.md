---
name: verification-before-completion
description: Mandatory verification before claiming any non-trivial task is complete. Runs environment-appropriate checks. Never skippable.
---

## The Iron Law

No non-trivial task is complete until verified.
**Non-trivial** = modifies 2+ files, calls an external API, installs a tool, changes system configuration, or creates new agents.

Never claim done if any check fails. Fix it. Re-verify. Then claim done.

## Steps

1. **Re-read the original task request** — what exactly was asked?

2. **List acceptance criteria** — what does "done" look like? Write them out.

3. **For each criterion: confirm it is met with evidence** (a file path, a test output, a screenshot).

4. **Run environment-appropriate checks:**

   **Python project:**
   ```bash
   pytest --tb=short
   ruff check .
   python -c "import [main_module]"
   ```

   **Node / TypeScript:**
   ```bash
   npm test
   tsc --noEmit
   eslint . --max-warnings 0
   ```

   **Web UI / Frontend:**
   - Take screenshot via computer MCP
   - Check browser console for errors via Playwright
   - Visual inspection: does it look right?

   **API / Backend change:**
   - Run the relevant test file
   - Make a test API call and verify response shape

   **File operations:**
   - Re-read the modified file, confirm changes are exactly as intended
   - If code structure changed: run `graphify update`

   **Tool installation:**
   - Call a basic function on the newly installed MCP
   - Verify output matches expected format

   **Agent creation:**
   - Run the agent once immediately
   - Confirm output file exists in expected location

5. **If any check fails:**
   - Fix the issue
   - Re-run ALL verification steps from Step 1
   - Do not claim done until all pass

6. **Claim done** only when every acceptance criterion is met and all checks pass.
