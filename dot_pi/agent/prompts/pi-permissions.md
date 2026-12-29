---
description: "Review Pi permission logs and recommend narrow, safe persistent rules"
argument-hint: "[focus, tool name or log path]"
---
Load the `pi-permission-review` and `software-engineering` skills. Review permission history and configuration read-only.

Focus: ${@:-recent grants and denials}

1. Follow the `pi-permission-review` skill. Read its review logs and the relevant global and project configuration, respecting any explicit paths supplied. Cross-check tool names and command effects against the logs and documentation.
2. Recommend narrow persistent rules only for repeated, demonstrably safe operations. Prefer exact commands and path-scoped rules over broad wildcards.
3. Separate read-only and locally reversible actions from destructive, shared-system, secret-access and production actions. Approval history is evidence of convenience, not proof of safety.
4. Report the evidence, proposed rule, blast radius and false-positive risk for each recommendation. Do not edit config, session rules or logs unless the user explicitly requests a specific change after reviewing the report.
