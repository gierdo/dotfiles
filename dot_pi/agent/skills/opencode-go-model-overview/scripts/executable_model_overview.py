#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = []
# ///
"""Build a performance-vs-cost overview for an OpenCode Go model catalog.

Sources:
  - https://pi.dev/api/models          live cost / context / capability catalog
  - https://artificialanalysis.ai     independent Intelligence Index and coding scores
  - https://models.dev/api.json       canonical model IDs used to map to AA slugs

Stdlib only. Network access is required for fresh data. If pi.dev is
unreachable, the script falls back to the local Pi catalog caches.
"""

from __future__ import annotations

import argparse
import html as html_module
import json
import re
import sys
import time
import urllib.error
import urllib.request
from datetime import date
from pathlib import Path

UA = {
    "User-Agent": (
        "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/120.0 Safari/537.36"
    )
}
TIMEOUT = 30

# opencode-go id -> Artificial Analysis slug. Normalization handles most
# models; this covers the known mismatches between catalog and AA names.
AA_ALIASES = {
    "beam-contributor": "reflection-beam",
    "deepseek-v4.1-flash": "deepseek-v4-1-flash-1017",
    "glm-5.3": "glm-5-3",
    "glm-5.3-flash": "glm-5-3-flash",
    "glm-5.4": "glm-5-4",
    "gpt-5.6-luna": "gpt-5-6-luna",
    "grok-4.7": "grok-4-7",
    "hy4": "tencent-hy4",
    "hy4-flash": "tencent-hy4-flash",
    "kimi-k3.1-pro": "kimi-k3-1-pro",
    "minimax-m3.1-flash": "minimax-m3-1-flash",
    "mimo-v2.6-flash": "mimo-v2-6-flash",
    "mimo-v2.6-pro": "mimo-v2-6-pro",
    "muse-spark-1.2-contributor": "muse-spark-1-2",
    "muse-spark-1.3-contributor": "muse-spark-1-3",
    "qwen3.7-plus": "qwen3-7-plus",
    "qwen3.8-flash": "qwen3-8-flash-next",
    "qwen3.8-max": "qwen3-8-max-0803",
}


def fetch(url: str) -> str:
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=TIMEOUT) as resp:
        return resp.read().decode("utf-8", "ignore")


def fetch_json(url: str):
    return json.loads(fetch(url))


def warn(msg: str) -> None:
    print(f"warning: {msg}", file=sys.stderr)


# ---------------------------------------------------------------------------
# Catalog loading and normalization
# ---------------------------------------------------------------------------

def _norm_pidev_model(mid: str, m: dict) -> dict:
    cost = m.get("cost", {})
    return {
        "id": mid,
        "name": m.get("name", mid),
        "input": float(cost.get("input", 0) or 0),
        "output": float(cost.get("output", 0) or 0),
        "cache_read": float(cost.get("cacheRead", 0) or 0),
        "cache_write": float(cost.get("cacheWrite", 0) or 0),
        "context": int(m.get("contextWindow", 0) or 0),
        "max_tokens": int(m.get("maxTokens", 0) or 0),
        "modalities": list(m.get("input", [])),
        "tiered": bool(cost.get("tiers")),
        "reasoning": bool(m.get("reasoning")),
        "canonical": None,
    }


def _norm_modelsdev_model(mid: str, m: dict) -> dict:
    cost = m.get("cost", {})
    limit = m.get("limit", {})
    modalities = m.get("modalities", {})
    return {
        "id": mid,
        "name": m.get("name", mid),
        "input": float(cost.get("input", 0) or 0),
        "output": float(cost.get("output", 0) or 0),
        "cache_read": float(cost.get("cache_read", 0) or 0),
        "cache_write": float(cost.get("cache_write", 0) or 0),
        "context": int(limit.get("context", 0) or 0),
        "max_tokens": int(limit.get("output", 0) or 0),
        "modalities": list(modalities.get("input", [])),
        "tiered": False,
        "reasoning": bool(m.get("reasoning")),
        "canonical": m.get("canonical_model_id"),
    }


def load_catalog(provider: str) -> tuple[dict, str]:
    """Return (models dict, source description)."""
    try:
        data = fetch_json("https://pi.dev/api/models")
        if provider in data:
            models = {mid: _norm_pidev_model(mid, m) for mid, m in data[provider].items()}
            return models, "pi.dev live catalog"
    except Exception as exc:  # network or schema failure
        warn(f"pi.dev fetch failed: {exc}")

    # Fallback 1: Pi's cached pi.dev-shaped catalog.
    cache = Path.home() / ".cache/opencode-console/pi-models.json"
    if cache.exists():
        try:
            doc = json.loads(cache.read_text()).get("document", {})
            if provider in doc:
                models = {
                    mid: _norm_pidev_model(mid, m)
                    for mid, m in doc[provider]["models"].items()
                }
                return models, f"local cache {cache}"
        except Exception as exc:
            warn(f"local pi-models cache unreadable: {exc}")

    # Fallback 2: OpenCode's models.dev-shaped cache.
    cache = Path.home() / ".cache/opencode/models.json"
    if cache.exists():
        try:
            doc = json.loads(cache.read_text())
            if provider in doc:
                models = {
                    mid: _norm_modelsdev_model(mid, m)
                    for mid, m in doc[provider]["models"].items()
                }
                return models, f"local cache {cache}"
        except Exception as exc:
            warn(f"local models.dev cache unreadable: {exc}")

    raise SystemExit(f"error: could not load a catalog for provider '{provider}'")


def load_canonical_ids(provider: str) -> dict:
    try:
        data = fetch_json("https://models.dev/api.json")
        if provider in data:
            return {
                mid: m.get("canonical_model_id")
                for mid, m in data[provider].get("models", {}).items()
            }
    except Exception as exc:
        warn(f"models.dev fetch failed: {exc}")
    return {}


# ---------------------------------------------------------------------------
# Artificial Analysis loading
# ---------------------------------------------------------------------------

def decode_next_payload(html: str) -> str:
    parts = re.findall(r'self\.__next_f\.push\(\[1,"((?:[^"\\]|\\.)*)"\]\)', html)
    return "".join(json.loads('"' + p + '"') for p in parts)


def find_array(payload: str, marker: str, key: str):
    decoder = json.JSONDecoder()
    for match in re.finditer(re.escape(marker), payload):
        try:
            arr, _ = decoder.raw_decode(payload[match.start():])
        except Exception:
            continue
        if arr and isinstance(arr[0], dict) and key in arr[0]:
            return arr
    return None


def strip_html(html: str) -> str:
    html = re.sub(r"<script[\s\S]*?</script>", " ", html, flags=re.I)
    html = re.sub(r"<style[\s\S]*?</style>", " ", html, flags=re.I)
    text = re.sub(r"<[^>]+>", " ", html)
    return re.sub(r"\s+", " ", html_module.unescape(text))


def parse_aa_page(html: str) -> dict | None:
    text = strip_html(html)
    if "Model summary" not in text:
        return None

    def find(pattern):
        match = re.search(pattern, text)
        if not match:
            return None
        return match.group(1) if match.groups() else match.group(0)

    title_match = re.search(r"<title>(.*?)</title>", html, re.S)
    title = ""
    if title_match:
        title = html_module.unescape(title_match.group(1)).split(" - Intelligence")[0].strip()
        title = re.sub(r"\s+Models$", "", title)

    ii = find(r"#\s*\d+\s*/\s*\d+\s+([\d.]+)\s+Artificial Analysis Intelligence Index")
    ii_unknown = bool(find(r"N/A\s+Artificial Analysis Intelligence Index"))
    time_match = find(r"([\d.]+)\s+Time per Intelligence Index task \(minutes\)")
    speed_match = find(r"Output speed\s*([\d.]+)\s*tok/s")
    in_match = find(r"In \$([\d.]+)")
    out_match = find(r"Out \$([\d.]+)")
    cpt_match = find(r"\$([\d.]+)\s+Cost per Intelligence Index task")

    return {
        "ii": float(ii) if ii else None,
        "ii_unknown": ii_unknown,
        "rank": find(r"#\s*(\d+)\s*/\s*(\d+)"),
        "time_per_task_min": float(time_match) if time_match else None,
        "output_speed": float(speed_match) if speed_match else None,
        "aa_in": float(in_match) if in_match else None,
        "aa_out": float(out_match) if out_match else None,
        "cost_per_task": float(cpt_match) if cpt_match else None,
        "name": title,
        "source": "aa_page",
    }


def load_aa_defaults() -> tuple[dict, dict]:
    """Return (variants by slug, release-name -> slug)."""
    variants = {}
    releases = {}
    try:
        payload = decode_next_payload(fetch("https://artificialanalysis.ai/models"))
        var_arr = find_array(payload, '[{"id":"', "intelligenceIndex") or []
        rel_arr = find_array(payload, '[{"slug":"', "modelNames") or []
        if not rel_arr:
            home = decode_next_payload(fetch("https://artificialanalysis.ai/"))
            rel_arr = find_array(home, '[{"slug":"', "modelNames") or []
    except Exception as exc:
        warn(f"Artificial Analysis fetch failed: {exc}")
        return variants, releases

    for v in var_arr:
        rec = {
            "ii": v.get("intelligenceIndex"),
            "ii_unknown": v.get("intelligenceIndex") is None,
            "time_per_task_min": (v.get("intelligenceIndexTimePerTask") or 0) / 60 or None,
            "output_speed": None,
            "effort": (v.get("effort") or {}).get("label"),
            "name": v.get("name"),
            "frontier_code": v.get("frontierCode"),
            "terminal_bench": v.get("terminalBench41"),
            "source": "aa_default",
        }
        variants[v.get("slug")] = rec

    for r in rel_arr:
        slug = r.get("slug")
        releases[_norm(r.get("name", ""))] = slug
        for mn in r.get("modelNames", []):
            releases[_norm(mn)] = slug
    return variants, releases


def _norm(value: str) -> str:
    return re.sub(r"[^a-z0-9]", "", (value or "").lower())


def _slug(value: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", (value or "").lower())
    return re.sub(r"-{2,}", "-", slug).strip("-")


def _candidates(model: dict, canonical: str | None) -> list[str]:
    out = []

    def add(value):
        if value and value not in out:
            out.append(value)

    mid = model["id"]
    add(AA_ALIASES.get(mid))
    add(_slug(model["name"]))
    add(mid)
    add(mid.replace(".", "-"))
    if canonical:
        tail = canonical.split("/")[-1]
        add(tail)
        add(tail.replace(".", "-"))
    return out


def attach_aa_scores(models: dict, canonical: dict) -> dict:
    variants, releases = load_aa_defaults()
    scores = {mid: None for mid in models}
    pending = []

    for mid, model in models.items():
        rec = None
        for cand in _candidates(model, canonical.get(mid)):
            if cand in variants:
                rec = variants[cand]
                break
        if rec:
            scores[mid] = rec
        else:
            pending.append((mid, _candidates(model, canonical.get(mid))))

    # Models not covered by the default chart: fetch their AA page directly.
    for mid, candidates in pending:
        for cand in candidates[:3]:
            if not cand:
                continue
            try:
                rec = parse_aa_page(fetch(f"https://artificialanalysis.ai/models/{cand}"))
            except Exception as exc:
                warn(f"AA page {cand} failed: {exc}")
                rec = None
            if rec:
                rec["slug"] = cand
                scores[mid] = rec
                break
            time.sleep(0.2)

    return scores


# ---------------------------------------------------------------------------
# Report rendering
# ---------------------------------------------------------------------------

def _fmt_context(tokens: int) -> str:
    if tokens >= 1_000_000:
        if tokens == 1_048_576:
            return "1M"
        value = tokens / 1_000_000
        text = f"{value:.2f}".rstrip("0").rstrip(".")
        return f"{text}M"
    if tokens >= 1_000:
        return f"{tokens // 1_000}K"
    return str(tokens)


def _notes(model: dict) -> str:
    notes = []
    if model["input"] == 0 and model["output"] == 0:
        notes.append("free")
    if model["tiered"]:
        notes.append("tiered >100k in")
    if "image" in model["modalities"]:
        notes.append("image")
    return ", ".join(notes)


def _money(value: float) -> str:
    if value == 0:
        return "0"
    return f"{value:.6g}"


def render(provider: str, models: dict, scores: dict, source: str) -> str:
    today = date.today().isoformat()
    lines = [
        f"# {provider} model overview",
        "",
        f"Generated {today}. Catalog: {source}. "
        "Performance: Artificial Analysis Intelligence Index (II), higher is better. "
        "Prices are USD per 1M tokens, from the catalog.",
        "",
        "## Cost and availability",
        "",
        "| Model | In $/M | Out $/M | Cache read | Context | Max out | Notes |",
        "|---|---:|---:|---:|---:|---:|---|",
    ]
    for model in sorted(models.values(), key=lambda m: (m["output"], m["input"])):
        lines.append(
            f"| {model['name']} (`{model['id']}`) | {_money(model['input'])} | "
            f"{_money(model['output'])} | {_money(model['cache_read'])} | "
            f"{_fmt_context(model['context'])} | {_fmt_context(model['max_tokens'])} | "
            f"{_notes(model)} |"
        )

    scored = [(mid, rec) for mid, rec in scores.items() if rec and rec.get("ii")]
    scored.sort(key=lambda item: item[1]["ii"], reverse=True)

    lines += [
        "",
        "## Performance vs cost",
        "",
        "| II | Model | AA variant | Effort | In $/M | Out $/M | Context | Min/task | FrontierCode |",
        "|---:|---|---|---|---:|---:|---:|---:|---:|",
    ]
    for mid, rec in scored:
        model = models[mid]
        fc = rec.get("frontier_code")
        fc_text = f"{fc:.3f}" if isinstance(fc, (int, float)) else "-"
        lines.append(
            f"| {rec['ii']:.0f} | {model['name']} (`{mid}`) | {rec.get('name') or '-'} | "
            f"{rec.get('effort') or '-'} | {_money(model['input'])} | {_money(model['output'])} | "
            f"{_fmt_context(model['context'])} | "
            f"{rec.get('time_per_task_min') or 0:.1f} | {fc_text} |"
        )

    unscored = [
        models[mid]
        for mid, rec in scores.items()
        if not rec or not rec.get("ii")
    ]
    if unscored:
        lines += [
            "",
            "### No Artificial Analysis score",
            "",
        ]
        for model in sorted(unscored, key=lambda m: (m["output"], m["input"])):
            rec = scores.get(model["id"])
            reason = "not benchmarked" if rec else "no AA match"
            lines.append(
                f"- {model['name']} (`{model['id']}`): "
                f"{_money(model['input'])}/{_money(model['output'])} - {reason}"
            )

    lines += ["", "## Highlights", ""]
    if scored:
        top_mid, top_rec = scored[0]
        top = models[top_mid]
        lines.append(
            f"- Highest intelligence: {top['name']} ({top_rec['ii']:.0f}) at "
            f"{_money(top['input'])}/{_money(top['output'])}."
        )

        # Value heuristic: intelligence per dollar of output. Output dominates
        # agent cost, and the floor avoids free models winning by division by 0.
        value = [
            (rec["ii"] / max(model["output"], 0.1), mid, rec)
            for mid, rec in scored
            for model in [models[mid]]
        ]
        value.sort(reverse=True)
        best_value = value[0]
        bv = models[best_value[1]]
        lines.append(
            f"- Best output-price value: {bv['name']} ({best_value[2]['ii']:.0f} II at "
            f"{_money(bv['output'])} $/M out)."
        )

        cheap = [(models[mid], rec) for mid, rec in scored if rec["ii"] >= 30]
        if cheap:
            cheap.sort(key=lambda item: (item[0]["output"], item[0]["input"]))
            model, rec = cheap[0]
            lines.append(
                f"- Cheapest model with II >= 30: {model['name']} ({rec['ii']:.0f} II at "
                f"{_money(model['input'])}/{_money(model['output'])})."
            )

        fast = [item for item in scored if item[1].get("time_per_task_min")]
        if fast:
            fast.sort(key=lambda item: item[1]["time_per_task_min"])
            mid, rec = fast[0]
            lines.append(
                f"- Fastest per AA task: {models[mid]['name']} "
                f"({rec['time_per_task_min']:.1f} min)."
            )
    else:
        lines.append("- No Artificial Analysis scores were retrieved.")

    lines += [
        "",
        "## Caveats",
        "",
        "- II is a general intelligence index, not a coding benchmark. For coding, check FrontierCode, Terminal-Bench, and CritPt on the Artificial Analysis model page.",
        "- AA scores are usually for the highest-effort variant; the catalog model may support lower thinking levels.",
        "- Some catalog prices are tiered above 100k input tokens.",
        "- Free and contributor models may have limited regions or availability.",
        "- The catalog is live; Artificial Analysis scores are refreshed periodically.",
        "",
    ]
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--provider", default="opencode-go")
    parser.add_argument("--output", default="-", help="output path, or - for stdout")
    parser.add_argument("--no-aa", action="store_true", help="skip Artificial Analysis scores")
    args = parser.parse_args()

    models, source = load_catalog(args.provider)
    canonical = load_canonical_ids(args.provider) if not args.no_aa else {}
    for mid, canon in canonical.items():
        if mid in models:
            models[mid]["canonical"] = canon

    if args.no_aa:
        scores = {mid: None for mid in models}
    else:
        scores = attach_aa_scores(models, canonical)

    report = render(args.provider, models, scores, source)
    if args.output == "-":
        print(report)
    else:
        Path(args.output).write_text(report)
        print(f"wrote {args.output}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
