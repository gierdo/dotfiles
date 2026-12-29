---
description: "Review prompts, skills, agents or workflows for clarity, overlap and portability"
argument-hint: "<file, directory or topic> [-- focus=...]"
---
Load the `skill-creator` and `software-engineering` skills. Review these instructions; do not edit them until the findings are approved.

Target: ${@:-ask which instructions to review}

1. Inventory the target and related prompts, skills, agents and workflows. Map overlaps, dependencies and invocation paths.
2. Check clarity, conciseness, trigger scope, inputs and outputs, contradictions, duplicated sources of truth, absolute paths, harness-specific assumptions, and missing error or confirmation behavior.
3. Prefer native platform features and existing skills over new instructions. Flag nonexistent commands and references to unavailable tools or workflows.
4. Report findings with `file:line`, impact and a minimal rewrite. Include representative test prompts for the reviewed instruction.
5. If approved, apply minimal edits, validate links and command names, and run the representative cases. Do not add an abstraction unless it removes duplication.
