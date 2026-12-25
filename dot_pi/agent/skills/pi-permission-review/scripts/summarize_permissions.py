#!/usr/bin/env python3
"""Summarize recent pi-permission-system request decisions as JSON."""

import argparse
from collections import Counter
import json
from pathlib import Path

FINAL_EVENTS = frozenset({
    "permission_request.approved",
    "permission_request.denied",
    "permission_request.blocked",
    "permission_request.session_approved",
    "permission_request.auto_approved",
    "permission_request.infrastructure_auto_allowed",
})
USER_EVENTS = frozenset({
    "permission_request.approved",
    "permission_request.denied",
})
MAX_FIELD_CHARS = 500


def clean_field(value):
    if value is None or isinstance(value, (bool, int, float)):
        return value, False
    if isinstance(value, (dict, list)):
        text = json.dumps(value, ensure_ascii=False)
    else:
        text = str(value)
    text = text.replace(chr(10), " ").replace(chr(13), " ")
    return text[:MAX_FIELD_CHARS], len(text) > MAX_FIELD_CHARS


def decided_by_kind(event):
    decided = event.get("decidedBy")
    if isinstance(decided, dict):
        return decided.get("kind")
    return None


def session_pattern(event):
    decided = event.get("decidedBy")
    if isinstance(decided, dict) and isinstance(decided.get("pattern"), str):
        return decided["pattern"]
    return None


def new_request(request_id):
    return {
        "requestId": request_id,
        "firstTimestamp": None,
        "lastTimestamp": None,
        "surface": None,
        "toolName": None,
        "invokedToolName": None,
        "command": None,
        "path": None,
        "target": None,
        "toolInputPreview": None,
        "origin": None,
        "events": Counter(),
        "resolutions": set(),
        "matchedPatterns": set(),
        "sessionPatterns": set(),
        "truncatedFields": set(),
        "userDecisions": [],
        "lastEvent": None,
        "lastResolution": None,
        "lastDecidedBy": None,
        "hasOtherAskingUnits": False,
    }


def update_request(summary, event):
    timestamp = event.get("timestamp")
    if timestamp:
        if summary["firstTimestamp"] is None:
            summary["firstTimestamp"] = timestamp
        summary["lastTimestamp"] = timestamp

    for field in ("surface", "toolName", "invokedToolName", "origin"):
        if event.get(field) is not None:
            summary[field] = event[field]
    for field in ("command", "path", "target", "toolInputPreview"):
        if event.get(field) is not None:
            cleaned, was_truncated = clean_field(event[field])
            summary[field] = cleaned
            if was_truncated:
                summary["truncatedFields"].add(field)

    event_name = event.get("event")
    if event_name:
        summary["events"][event_name] += 1
    if event.get("resolution") is not None:
        summary["resolutions"].add(str(event["resolution"]))
    if event.get("matchedPattern") is not None:
        summary["matchedPatterns"].add(str(event["matchedPattern"]))

    pattern = session_pattern(event)
    if pattern:
        summary["sessionPatterns"].add(pattern)
    if event.get("otherAskingUnits"):
        summary["hasOtherAskingUnits"] = True

    if event_name in FINAL_EVENTS:
        summary["lastEvent"] = event_name
        summary["lastResolution"] = event.get("resolution")
        summary["lastDecidedBy"] = event.get("decidedBy")

    if event_name in USER_EVENTS and decided_by_kind(event) == "user":
        denial_reason, denial_truncated = clean_field(event.get("denialReason"))
        if denial_truncated:
            summary["truncatedFields"].add("denialReason")
        summary["userDecisions"].append({
            "timestamp": timestamp,
            "event": event_name,
            "resolution": event.get("resolution"),
            "decidedBy": event.get("decidedBy"),
            "denialReason": denial_reason,
        })


def finalize_request(summary):
    result = {
        key: value
        for key, value in summary.items()
        if key not in {"events", "resolutions", "matchedPatterns", "sessionPatterns", "truncatedFields"}
    }
    result["events"] = dict(sorted(summary["events"].items()))
    result["resolutions"] = sorted(summary["resolutions"])
    result["matchedPatterns"] = sorted(summary["matchedPatterns"])
    result["sessionPatterns"] = sorted(summary["sessionPatterns"])
    result["truncatedFields"] = sorted(summary["truncatedFields"])
    result["hasUserApproval"] = any(
        decision["event"] == "permission_request.approved"
        for decision in summary["userDecisions"]
    )
    result["hasUserDenial"] = any(
        decision["event"] == "permission_request.denied"
        for decision in summary["userDecisions"]
    )
    result["manualReview"] = (
        bool(summary["userDecisions"])
        or bool(summary["sessionPatterns"])
        or summary["lastEvent"] == "permission_request.blocked"
    )
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--log", required=True, type=Path)
    parser.add_argument("--last", type=int, default=30)
    args = parser.parse_args()
    if args.last < 1:
        parser.error("--last must be at least 1")

    requests = {}
    malformed_lines = 0
    with args.log.open(encoding="utf-8") as handle:
        for line in handle:
            if not line.strip():
                continue
            try:
                event = json.loads(line)
            except json.JSONDecodeError:
                malformed_lines += 1
                continue
            if not isinstance(event, dict):
                malformed_lines += 1
                continue

            request_id = event.get("requestId")
            event_name = event.get("event")
            if not isinstance(request_id, str) or not request_id:
                continue
            if not isinstance(event_name, str) or not event_name.startswith("permission_request."):
                continue

            summary = requests.setdefault(request_id, new_request(request_id))
            update_request(summary, event)

    resolved = [
        summary for summary in requests.values()
        if summary["lastEvent"] is not None
    ]
    resolved.sort(
        key=lambda summary: summary["lastTimestamp"] or "",
        reverse=True,
    )
    selected = resolved[:args.last]

    output = {
        "sensitivity": "Commands and tool inputs may contain secrets; treat this output as sensitive.",
        "log": str(args.log),
        "totalResolvedRequests": len(resolved),
        "selectedRequestCount": len(selected),
        "malformedLines": malformed_lines,
        "latestEventCounts": dict(Counter(
            summary["lastEvent"] for summary in selected
        ).most_common()),
        "latestResolutionCounts": dict(Counter(
            str(summary["lastResolution"]) for summary in selected
        ).most_common()),
        "requests": [finalize_request(summary) for summary in selected],
    }
    print(json.dumps(output, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
