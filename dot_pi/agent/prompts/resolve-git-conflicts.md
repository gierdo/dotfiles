---
description: "Resolve in-progress git conflicts (merge, rebase, am, cherry-pick, revert, stash)"
argument-hint: "[instructions]"
---
Load the `software-engineering` skill. Resolve the git conflict that is in progress and finish the operation.

Instructions: ${@:-none}

1. Detect the operation. `git status` usually names it; confirm in the git dir (`git rev-parse --git-dir`), because the finishing command depends on it:
   - `MERGE_HEAD` -> merge (also `git pull`)
   - `rebase-merge/` -> rebase; `rebase-apply/` with `applying` -> `git am`; `rebase-apply/` without it -> rebase
   - `CHERRY_PICK_HEAD` -> cherry-pick; `REVERT_HEAD` -> revert
   - none of these, but "Unmerged paths" -> stash pop/apply (no abort step, and the stash is not dropped on conflict)

2. Understand both sides before editing. Read the commits behind each side (`git log -1 -p <commit>`, blame the conflicting lines) to learn why each change was made. Remember that "ours" and "theirs" depend on the operation:
   - merge, cherry-pick, revert: ours = `HEAD`, theirs = the incoming change.
   - rebase, `git am`: swapped. Ours = the branch you rebase onto, theirs = the commit being replayed (`git am --show-current-patch`).
   - stash: ours = working tree, theirs = the stash (`git stash show -p`).
   - Three-way view of any file: `git show :1:<file>` (base), `:2:` (ours), `:3:` (theirs).
   With `nvim-editor-mcp` attached, put the conflicting files in the quickfix list (see `nvim-bridge`).

3. Resolve every hunk with `edit`; no marker lines may remain (`<<<<<<<`, `|||||||`, `=======`, `>>>>>>>`).
   - Keep both intents where possible. Where they are incompatible, keep the one matching the operation's goal and note the trade-off.
   - Add/add, modify/delete and rename conflicts: decide the final state, then `git add` or `git rm`.
   - Add nothing beyond what reconciling the two sides requires. Resolve, do not abort, unless the user asks.

4. Run the project's checks (format, lint, types, tests). Failures in areas the conflict did not touch are probably unrelated; report them instead of fixing them.

5. Finish. `git add` the resolved files, confirm no unmerged paths remain, then:
   - merge: `git commit`; rebase: `git rebase --continue`; `git am`: `git am --continue`; cherry-pick and revert: `<op> --continue`.
   - For multi-step operations, repeat steps 2-5 until it completes.
   - stash: nothing to continue. Do not drop the stash or commit unless asked.

6. Report in a few lines: the operation, files and commits involved, trade-offs made, and the check results. With nvim attached, `notify`.
