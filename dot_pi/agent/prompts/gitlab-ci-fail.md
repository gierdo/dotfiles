---
description: "Diagnose a failed CI job or pipeline, propose a fix, and apply small local fixes"
argument-hint: "<job url, pipeline url or MR>"
---
Load the `glab` and `software-engineering` skills. Find out why this CI run failed.

Target: ${@:-the latest pipeline of the current branch}

1. Fetch the failed jobs and their logs with `glab`. Read from the first error upward, not just the tail.
2. Classify: a real failure caused by this change, a pre-existing failure on the base branch, a flaky or infrastructure problem, or a config/environment difference between CI and local (image, shallow clone, missing tool, env vars). Compare with the base branch pipeline before blaming the change.
3. Reproduce locally with the same command the job runs where possible. Report the cause with the evidence line from the log and a proposed fix. If the fix is small and local, apply it and rerun the check; do not push or retrigger the pipeline without confirmation.
