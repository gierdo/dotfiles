---
description: "Challenge whether code is needed and how to make it smaller; deletion first"
argument-hint: "<symbol, file or question>"
---

Load the `software-engineering` skill. Question whether this should exist in its current form.

Target: ${@:-the code at the cursor in Neovim}

1. Understand it: find all callers with `serena` (references, not grep), including tests, and read the history (`git log -S`, blame) for why it was added.
2. Walk the ladder and answer each with evidence: is it needed at all? is it only used by a test or a single configured call site? does the standard library, a platform feature or an installed dependency already do it? can it be one line?
3. Recommend one of: delete, replace, shrink or keep. Say what would change, the blast radius, and what must be re-tested. Note comments that only make sense with the history, and propose rewording so they stand alone.
4. Make no change until the user agrees; then do it, spawning worker subagents if it makes sense. Delete the dead tests and helpers with it, and run the checks.
