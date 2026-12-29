---
description: "Delegate one bounded task with file ownership, acceptance criteria and verification"
argument-hint: "<task> [-- files=...] [-- verify=...]"
---
Load the `software-engineering` skill. Delegate this task and verify the result.

Task and constraints: ${@:-ask the user for the task}

1. Resolve the context first. Read the plan and relevant code, then define the goal, cwd or branch, target files and ownership, out-of-scope work, constraints, acceptance criteria and exact verification commands.
2. Spawn a `worker` subagent with a self-contained prompt containing those details and the relevant plan or artifact paths. Do not hand over unrelated session history.
3. Default to no re-planning or scope expansion, no touching other owners' files, and no commit, push, deploy or external post unless explicitly requested. If the plan is infeasible, the worker must stop and report the blocker instead of improvising.
4. Require the worker to run the checks and return files changed, exact commands and results, acceptance criteria met, deviations and anything unverified.
5. Let the harness deliver the result; do not poll. Review the work and run integrated verification yourself before reporting success.
