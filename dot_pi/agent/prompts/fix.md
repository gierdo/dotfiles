---
description: "Fix a bug or code issue at the Neovim cursor or in a named target"
argument-hint: "[symptom, error text or target]"
---
Load the `software-engineering` skill. Fix the issue below at its root cause.

Target: ${@:-the issue at the cursor/selection in Neovim, or the current diagnostics}

1. Locate: when no target is given and `nvim-editor-mcp` is attached, follow the `nvim-bridge` skill to get the buffer, cursor and `get_diagnostics`.

2. Triage. Guessing at fixes for unclear bugs wastes time, so choose the route first:
   - Trivial and local (typo, wrong argument, a diagnostic, an obvious off-by-one): fix directly.
   - Otherwise (unclear cause, several components, needs a regression test, or the user said bugfix): start `workflow_start({ workflow: "bug-fix", task: "<bug-slug>", prompt: "<symptom verbatim>" })` and follow it. For diagnosis only, the user will use `/debug`.

3. Fix the cause, not the symptom, with the smallest diff. Leave behind one runnable check when the logic is non-trivial.

4. Verify: reproduce before and after, then run the relevant tests, linter and type checker. In Neovim, re-check `get_diagnostics` and `notify` the result.

5. Report in a few lines: root cause, what changed, what was verified and what could not be. Do not commit.
