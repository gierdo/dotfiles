---
description: "Implement an approved plan phase by phase with the feature-implementation workflow"
argument-hint: "<plan name or path> [-- constraints]"
---

Load the `software-engineering` skill. Implement an approved plan.

Plan and constraints: ${@:-ask which plan}

1. Resolve the plan (OpenSpec change or `.workflow/plans/<slug>/plan.md`). List its phases and which are done, and stop to ask if the plan is missing, unapproved or ambiguous.
2. Start `workflow_start({ workflow: "feature-implementation", task: "<slug>", prompt: "<plan path + constraints>" })` and follow it. Use subagents if it makes sense.
3. Do not guess at gaps. A task the plan cannot answer goes back to planning, not into a silent scope change.
4. Let the harness deliver subagent results automatically. Do not poll status, sleep, or read session logs to detect completion; continue with independent work or end the turn. Pause between phases only if the user asked for confirmation.
5. Verify the whole change (build, tests, lint), then run `/mr-review` against the base branch before reporting. Report phases done and open, verification results and anything deferred. Do not commit or push unless asked.
