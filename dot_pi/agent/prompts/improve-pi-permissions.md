---
description: "Analyse pi-permission-system review logs and propose minimal allow-rules to cut approval prompts"
argument-hint: "[focus, e.g. a tool or workflow]"
---
Load the `software-engineering` skill. Reduce approval prompts without widening access more than needed.

Focus: ${@:-all recent prompts}

1. Read `~/.pi/agent/extensions/pi-permission-system/config.json` and the review log `~/.pi/agent/extensions/pi-permission-system/logs/pi-permission-system-permission-review.jsonl` (large; use `ctx_execute` and print aggregates only).
2. Take `permission_request.waiting` events that ended in `permission_request.approved` with `decidedBy.kind == "user"`. Group by `surface` and by normalised command or path (collapse ids, hashes and temp names). Rank by frequency, newest entries first.
3. For each group propose the narrowest rule that covers it (exact tool or command prefix, specific path glob), and rate the risk: read-only vs write, inside vs outside the home and project, subagent vs main agent. Say which groups should stay on "ask" (writes, network, destructive git, `rm`, arbitrary code execution) and why.
4. Show the proposed config diff. Apply it only after the user agrees, keep the existing key format and ordering, and validate the JSON. Never allow broad wildcards such as `bash: *`.
