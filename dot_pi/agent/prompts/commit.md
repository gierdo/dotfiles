---
description: "Commit staged changes with a self-contained conventional commit message"
argument-hint: "[instructions, e.g. 'message only' or 'leave the docs dir']"
---
Load the `software-engineering` skill. Commit the staged changes.

Instructions: ${@:-none}

1. Inspect: run `git status --short`, `git diff --staged` and `git log -15 --format=%s`.
   - Nothing staged and the instructions say what to include or leave out: stage exactly those paths by name.
   - Nothing staged and no such instructions: stop, list the unstaged and untracked changes, and ask what to stage.
   - Never use `git add -A`; unrelated files (notes, untracked dirs) must stay out of the commit.

2. Write the message:
   - Match the repo's convention from the log. Default: conventional commits (`feat`, `fix`, `docs`, `refactor`, `perf`, `test`, `build`, `ci`, `chore`), optional scope only when obvious.
   - Subject: 50 characters or fewer, imperative, lowercase, no trailing period.
   - Add a body (wrapped at 72) only for the why. Add `BREAKING CHANGE:` in the footer when applicable.
   - Make it self-contained. A reader of `git log` has no session context, so do not refer to review finding numbers, plan phases or "as discussed".

3. Commit with `git commit`; keep hooks on. If a hook fails, fix the cause and create a new commit instead of amending.
   - If the instructions say "message only", print the message in a single code block and do not commit.

4. Report the short hash and subject, nothing else.
