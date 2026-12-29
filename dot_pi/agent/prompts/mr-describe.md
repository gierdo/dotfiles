---
description: "Draft or update an MR description from the branch changes"
argument-hint: "[mr iid or url] [base=main]"
---

Load the `software-engineering` skill. Write the MR description.

Arguments: ${@:-current branch}

1. Gather: `git log <base>..HEAD`, `git diff <base>...HEAD --stat`. Read the changed code where the diff alone does not explain the why.
2. Write: a one-line summary, why (problem and motivation), what changed (grouped by behaviour, not by file), how it was tested, and risks or follow-ups. Mention breaking changes and migration steps. Keep it short enough to read in a minute.
3. Show the draft.
4. If the origin of the repository is a GitLab instance, load the `glab` skill and read the MR (`glab mr view`) if it exists.
5. If there is an MR, ask whether to update it. After confirmation, write the approved draft to `/tmp/desc.md` and update the MR with `glab mr update <iid> --description "$(cat /tmp/desc.md)"`.
6. If there is no MR, ask if the user wants to create one and create it with the given description after confirmation.
