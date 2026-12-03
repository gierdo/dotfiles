---
description: "Write or update documentation (README, ADR, how-to, API doc, runbook) with the technical-writer skill"
argument-hint: "<what to document, and where it lives>"
---
Load the `technical-writer` and `software-engineering` skills. Document this.

Subject: ${@:-ask what to document}

1. Read the code, the CLI `--help` output and existing docs. Run the commands you document; docs must not contain steps you did not verify.
2. Pick the one doc type that serves the reader (tutorial, how-to, reference, explanation, ADR) and say which. State prerequisites and system requirements, and the exact invocation.
3. Respect where it belongs: honour exclusions the user names (for example, not part of the developer portal) and follow the repo's docs layout and lint rules (`rumdl`/markdownlint). Run the linter on the result.
4. Keep it short and avoid describing history. Comments and docs must be understandable without knowing what the code used to do.
