---
description: "Read-only investigation of code, history or behaviour with a scout; answers with evidence"
argument-hint: "<question or area>"
---
Load the `software-engineering` skill. Investigate and answer; change nothing.

Question: ${@:-ask what to investigate}

1. For anything wider than a couple of files, spawn a `scout` subagent (or `workflow_start` with `code-reconnaissance`) so the main context stays free. Tell it to load `software-engineering`. Use `serena` tools for symbol-level search.
2. Every claim must be grounded in code or output you actually read, with `file:line`. State what you could not verify.
3. Answer the question first, then give: relevant files and conventions, gotchas, and options with a recommendation if a decision follows. Keep it short; offer `/plan` as the next step when the answer implies a change.
