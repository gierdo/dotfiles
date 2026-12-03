---
description: "Write the smallest test that fails if the target logic breaks"
argument-hint: "[file, function or description]"
---

Load the `software-engineering` skill. Write the smallest runnable check that fails if the logic breaks.

Target: ${@:-the function at the cursor in Neovim}

1. Find the target: use the argument; otherwise, with `nvim-editor-mcp` attached, follow the `nvim-bridge` skill to get the buffer path and cursor, then read the enclosing function and its module.
2. Match the project: detect the test runner and layout (`pytest`, `cargo test`, `go test`, `vitest`/`jest`, ...) and copy the naming and assertion style of neighbouring tests. If the language has no runner, write a standalone script with asserts that exits non-zero on failure.
3. Pick cases by risk, not by checklist. Cover the contract's happy path plus the edge cases and error modes that this code actually handles (boundaries, invalid input, failure paths). Skip cases the code does not branch on, and do not test unchanged code.
4. Write the test, run it, and confirm it passes. For a bug fix, also confirm it fails without the fix. Report the command and the result; in Neovim, `notify` it.
