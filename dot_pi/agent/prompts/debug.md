---
description: "Reproduce a bug and prove its root cause with the debug workflow; stops before fixing"
argument-hint: "<symptom, error text or job URL>"
---
Load the `software-engineering` skill. Take this bug to a proven root cause and stop there.

Symptom: ${@:-ask the user for the symptom}

1. Collect evidence first. If the symptom contains a CI job or MR URL, load the `glab` skill and read the job log (`glab ci trace` / `glab api`) before anything else. Quote the failing assertion or error verbatim in the prompt you pass on.
2. Start `workflow_start({ workflow: "debug", task: "<bug-slug>", prompt: "<symptom + evidence>" })` and follow the definition it returns. It writes `bugs/<slug>/diagnosis.md` and must not leave product-code changes behind (a failing reproduction test is fine).
3. Report: root cause in two sentences, the evidence that proves it (command and output), where else the same cause can occur, and the options for a fix with your recommendation. Ask which option to take; do not fix.
