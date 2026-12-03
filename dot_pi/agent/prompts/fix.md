---
description: Fix code issues at cursor/selection in Neovim or specified target
argument-hint: "[instructions or target]"
---

Analyze and fix code issues, applying the `software-engineering` skill mindset.

1. **Skills & Mindset**:
   - Activate the `software-engineering` skill (`skills/sw-engineer/SKILL.md`).
   - For complex bugs requiring structured reproduction, root-cause analysis, and regression testing, start the `bug-fix` workflow with `workflow_start({ workflow: "bug-fix", task: "<bug-slug>" })` and follow the definition path the tool returns.

2. **Verify**:
   - Run relevant tests, linters, or typecheckers via bash.
   - If attached to Neovim via MCP, re-check diagnostics with `get_diagnostics` and notify via `notify`.
