---
description: "Implement an approved plan phase by phase with the feature-implementation workflow"
argument-hint: "<plan name or path> [-- constraints]"
---
Load the `software-engineering` skill. Implement an approved plan.

Plan and constraints: ${@:-ask which plan}

1. Resolve the plan (OpenSpec change or `.workflow/plans/<slug>/plan.md`). List its phases and which are done, and stop to ask if the plan is missing, unapproved or ambiguous.
2. Start `workflow_start({ workflow: "feature-implementation", task: "<slug>", prompt: "<plan path + constraints>" })` and follow it. Delegate each phase to a `worker` subagent, with its own worktree where phases are independent, and give every subagent the instruction to load `software-engineering`.
3. Do not guess at gaps. A task the plan cannot answer goes back to planning, not into a silent scope change.
4. Check subagent progress yourself instead of asking the user whether it is done. Pause for the user's confirmation between phases only if they asked for it.
5. Verify the whole change (build, tests, lint), then run `/review` against the base branch before reporting. Report phases done and open, verification results and anything deferred. Do not commit or push unless asked.
