---
description: "Recommend an approach with evidence, options, trade-offs and a reversible next step"
argument-hint: "<decision or question> [-- constraints]"
---
Load the `software-engineering` skill when the question involves code, tooling or agent configuration. Advise on this decision; do not implement it.

Decision: ${@:-ask the user for the decision and constraints}

1. Frame the decision, constraints, success criteria and reversibility. Resolve facts from the code, current environment and documentation before asking questions.
2. Inspect relevant source and configuration, and use authoritative external documentation when needed. Cite `file:line` or URLs. Label assumptions and unknowns explicitly.
3. Give one recommendation first. Compare it with at most three alternatives and the status quo in a table: benefits, costs and risks, effort, and reversibility.
4. Include security, privacy, cost and performance trade-offs when relevant. Do not invent prices, benchmarks or compatibility claims; record "no data available" instead.
5. End with the smallest reversible next step. Ask before changes, purchases, deployments or shared-system actions.
