---
description: "Review a repository, module, design, infrastructure or other subject against chosen lenses"
argument-hint: "<subject> [-- lenses=security,maintainability] [-- depth=standard]"
---
Load the `software-engineering` skill. Review this subject without modifying it.

Subject and focus: ${@:-ask the user for the subject and review lenses}

1. Start `workflow_start({ workflow: "topic-review", task: "<slug>", prompt: "<subject, lenses, goals, depth and output>" })` and follow the returned definition.
2. Ensure the scope records the subject, boundaries and non-goals, intents, chosen lenses, depth, evidence sources and output channel. Available lenses include security, architecture, maintainability, cost-saving, performance and a custom lens. Propose sensible defaults when arguments omit them, but confirm them during clarification.
3. Require every finding to contain evidence and location, severity (blocker/major/minor/nit/question), reason and impact, and a suggested direction. Record areas checked and found sound and "no data available" where evidence is missing. Make recommendation trade-offs explicit.
4. Use reviewer subagents for independent areas when useful. Integrate their findings, merge duplicates and resolve contradictions yourself.
5. Report the verdict, counts by severity, top findings and findings artifact path. Do not edit the subject or post findings externally without confirmation.
