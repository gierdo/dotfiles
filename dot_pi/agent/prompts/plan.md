---
description: "Interactively plan a feature or change with the planning workflow; no production code"
argument-hint: "<what to build or change>"
---

Load the `software-engineering` skill. Plan this change with the user.

Request: ${@:-ask the user what to plan}

1. Recon before questions. Read the relevant code, existing docs and the documentation of any system the plan integrates with, so questions are about decisions and not about facts you could look up. For a large unfamiliar area, delegate to the `scout` agent.
2. Start `workflow_start({ workflow: "planning", task: "<slug>", prompt: "<request>" })` and follow it.
3. Record decisions, non-goals and known defects in the plan as they are made. Get an explicit approval before declaring it final. Do not write production code.
