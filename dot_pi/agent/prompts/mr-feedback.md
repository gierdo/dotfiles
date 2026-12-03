---
description: "Read review comments on an MR, assess each, and plan or apply the accepted ones"
argument-hint: "[mr iid or url] [-- decisions]"
---
Load the `glab` and `software-engineering` skills. Triage the review feedback.

Arguments: ${@:-the MR of the current branch}

1. Fetch unresolved threads (`glab mr view <iid> --unresolved`). Read the code each comment points to, and put the locations in the nvim quickfix list when `nvim-editor-mcp` is attached.
2. For each thread give: what is asked, whether you agree (with reasons), the smallest change that addresses it, and the cost. Group duplicates. Flag comments that conflict with each other or with the MR's intent.
3. Stop and let the user decide. For accepted items, plan small ones inline and use `/plan` for larger ones, then implement. Where the user gave decisions in the arguments, follow them exactly.
4. Reply on GitLab (comments, resolving threads) only after confirmation.
