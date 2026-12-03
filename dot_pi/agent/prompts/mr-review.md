---
description: "Review a branch or MR against a base with the merge-review workflow; re-reviews prior findings"
argument-hint: "[base=main] [target=HEAD] [-- focus areas]"
---
Load the `software-engineering` skill. Review a change with the `merge-review` workflow. Do not modify the code under review.

Arguments: ${@:-none}
- First argument: base branch (default `main`). Second: target (default `HEAD`; may be a branch, commit range, `!123` or MR URL). Text after `--`: extra focus areas. If the first argument is `--`, use the defaults.

1. Check for earlier work: `workflow_list`, and `reviews/<slug>/` for the same target. If a review exists, this is a re-review: resume it and first mark each earlier finding as fixed, still open or regressed against the new changes, then look for new issues.

2. Scope. Review against the change's stated intent (MR description, commits). Always include, plus any user focus areas:
   - architectural fit: existing patterns reused, no new duplication;
   - maintainability and simplicity: could this be smaller, or use something already present?
   Record scope and focus in `reviews/<slug>/scope.md` (slug: `review-<branch>`), and make `assess` report on every focus area explicitly.

3. Run: `workflow_start({ workflow: "merge-review", task: "<slug>", prompt: "<target, base, focus>" })` and follow the definition it returns. If the user asks for a subagent, delegate the whole run to the `reviewer` agent, passing these steps and the instruction to load `software-engineering`.

4. With `nvim-editor-mcp` attached (see the `nvim-bridge` skill), put every finding in the quickfix list as `{ path, line, col, text }` and `notify` when done. If nvim was closed, offer to repopulate it from `findings.md`.

5. Report: counts by priority, the top findings in one line each, and the path to `findings.md`. Post nothing to GitLab without confirmation.
