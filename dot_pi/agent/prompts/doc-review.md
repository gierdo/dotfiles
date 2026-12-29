---
description: "Audit existing documentation for accuracy, completeness, duplication and staleness"
argument-hint: "<document or directory> [-- audience=...]"
---
Load the `technical-writer` and `software-engineering` skills. Audit this documentation; do not edit it until the findings are reviewed.

Target: ${@:-ask which documentation to review}

1. Read the target and establish its audience and purpose. Inspect the current code, configuration and CLI `--help`; follow links and run documented commands when safe.
2. Check accuracy, completeness, clarity, duplication, stale references, broken links, environment-specific paths, missing prerequisites and untested examples.
3. Report each finding with `file:line`, severity, evidence and a concrete fix. Separate verified problems from questions and unverified claims.
4. Recommend the smallest structural or content change. Remove repetition instead of copying implementation details into the docs.
5. After approval, apply the edits, run the documented examples and Markdown linter, and report anything still unverified.
