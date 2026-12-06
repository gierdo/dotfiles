---
name: opencode-go-model-overview
description: Build a current performance-vs-cost overview of OpenCode Go (opencode-go) models, or any provider's models, by joining the live pi.dev catalog with Artificial Analysis benchmark scores. Use this skill whenever the user asks which opencode-go model to use, wants a model comparison, asks about model performance per dollar, asks what models are available in OpenCode Go or Pi, or wants a cost/quality ranking of models. Also use it for questions like "which model is best for coding", "what is the cheapest good model", "compare model prices", or "give me a model overview". Even if the user does not say "opencode-go", use this when they ask for a structured model recommendation from current catalog and benchmark data.
---

# OpenCode Go Model Overview

Generate a current, sourced answer to "which model gives the best performance for what cost" instead of relying on memory. The analysis combines two live sources:

- **Cost and availability**: the pi.dev model catalog (`https://pi.dev/api/models`), which Pi also caches locally.
- **Performance**: Artificial Analysis (`https://artificialanalysis.ai`), which publishes the Intelligence Index and coding benchmarks.

No single catalog contains both, so the skill joins them. The bundled script does the fetching, mapping, and report rendering; the agent adds the conclusion.

## Run the analysis

From this skill directory:

```bash
uv run scripts/model_overview.py
```

The script is self-contained: it uses only the Python standard library and declares its metadata inline (PEP 723), so `uv run` needs no project file or separate dependency install.

Useful options:

```bash
uv run scripts/model_overview.py --provider opencode-go   # default
uv run scripts/model_overview.py --output report.md
uv run scripts/model_overview.py --no-aa                  # cost table only
```

The script prints Markdown to stdout. It is stdlib-only and needs network access. If pi.dev is unreachable it falls back to `~/.cache/opencode-console/pi-models.json` and then `~/.cache/opencode/models.json`. It maps catalog IDs to Artificial Analysis slugs using `models.dev` canonical IDs plus a small alias table, then fills gaps by fetching individual Artificial Analysis model pages. The alias table is tuned for opencode-go; for other providers, expect more unmatched models and check the no-score list.

## Present the result

1. Run the script and read the generated Markdown.
2. Give the user the cost table and the performance-vs-cost table.
3. Add a short conclusion that answers the actual question. Do not just repeat the tables. Use this checklist:
   - **Best overall**: highest Intelligence Index, with its price.
   - **Best value**: best intelligence per dollar, noting if the winner is a free or contributor model with limited availability.
   - **Best for coding**: prefer FrontierCode, Terminal-Bench, or CritPt over the general Intelligence Index when those scores are available. Say so explicitly.
   - **Budget pick**: the cheapest model that still clears a useful quality bar for the task.
   - **Avoid**: models that are expensive for their score, or that have no benchmark data.
4. State the date and that prices and scores are live/periodically refreshed.

## How to interpret the data

- **Intelligence Index (II)** is a general index, not a coding score. A model with a higher II is not automatically better at agentic coding.
- **Effort**: Artificial Analysis usually scores the highest-effort variant (`max`, `xhigh`, or `high`). The catalog model may support lower thinking levels, so the score is an upper-bound signal.
- **Prices** are USD per 1M tokens from the catalog. Some models have tiered pricing above 100k input tokens; the table marks them.
- **Free and contributor models** can be excellent value but may have limited regions, rate limits, or shorter availability windows.
- **No AA score** means the model is not tracked, is deprecated, or the slug mapping failed. Do not invent a score; recommend checking the Artificial Analysis search or the model page directly.
- **Catalog drift**: the opencode-go catalog changes. The Go subscription page (`https://opencode.ai/console/go`) sometimes lists one or two more models than pi.dev. If the user is a Go subscriber, mention that page as the subscription-specific source.

## When sources disagree

- Prefer the live pi.dev catalog for prices and availability.
- Prefer Artificial Analysis for quality and speed.
- If Artificial Analysis prices differ from opencode-go prices, use opencode-go prices for cost and Artificial Analysis only for quality/speed.
- If a model is missing from Artificial Analysis, say so rather than estimating its score from a similar model.

## Local heuristic

`~/.pi/agent/subagent-model-router.json` contains fast/balanced/deep tiers for opencode-go models. It is a useful starting point for subagent routing, but it can be stale; verify IDs against the live catalog before recommending a model.

## Maintenance

If the script fails to map a new model, add its opencode-go ID to the `AA_ALIASES` map in `scripts/model_overview.py`. If Artificial Analysis changes its page structure, update `parse_aa_page` and `decode_next_payload`. Re-run the script after changes and confirm the report still contains both a cost table and a performance table.
