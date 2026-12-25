import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SKILL_DIR = Path(__file__).resolve().parents[1]
SCRIPT = SKILL_DIR / "scripts" / "summarize_permissions.py"
FIXTURE = SKILL_DIR / "evals" / "fixtures" / "review.jsonl"


class SummarizePermissionsTest(unittest.TestCase):
    def run_summary(self, *args):
        completed = subprocess.run(
            [sys.executable, str(SCRIPT), "--log", str(FIXTURE), *args],
            check=True,
            capture_output=True,
            text=True,
        )
        return json.loads(completed.stdout)

    def test_selects_latest_resolved_requests(self):
        data = self.run_summary("--last", "3")
        self.assertEqual(data["totalResolvedRequests"], 8)
        self.assertEqual(data["selectedRequestCount"], 3)
        self.assertEqual(data["malformedLines"], 1)
        self.assertEqual(
            [request["requestId"] for request in data["requests"]],
            ["req-auto", "req-rm-blocked", "req-rm-denied"],
        )

    def test_separates_session_pattern_from_matched_pattern(self):
        data = self.run_summary()
        request = next(
            item for item in data["requests"]
            if item["requestId"] == "req-git-3"
        )
        self.assertEqual(request["sessionPatterns"], ["git status *"])
        self.assertIn("*", request["matchedPatterns"])
        self.assertIn("git status *", request["matchedPatterns"])
        self.assertTrue(request["manualReview"])

    def test_preserves_user_denial(self):
        data = self.run_summary()
        request = next(
            item for item in data["requests"]
            if item["requestId"] == "req-rm-denied"
        )
        self.assertTrue(request["hasUserDenial"])
        self.assertFalse(request["hasUserApproval"])
        self.assertEqual(request["userDecisions"][0]["event"], "permission_request.denied")

    def test_auto_approval_is_not_manual_review(self):
        data = self.run_summary()
        request = next(
            item for item in data["requests"]
            if item["requestId"] == "req-auto"
        )
        self.assertFalse(request["manualReview"])
        self.assertEqual(request["userDecisions"], [])

    def test_marks_truncated_commands_as_opaque(self):
        with tempfile.TemporaryDirectory() as directory:
            log = Path(directory) / "review.jsonl"
            command = "git status " + ("x" * 600) + " && rm -rf /tmp/example"
            events = [
                {
                    "timestamp": "2026-01-01T00:00:00Z",
                    "event": "permission_request.waiting",
                    "requestId": "req-long",
                    "command": command,
                },
                {
                    "timestamp": "2026-01-01T00:00:01Z",
                    "event": "permission_request.approved",
                    "requestId": "req-long",
                    "resolution": "approved",
                    "decidedBy": {"kind": "user"},
                },
            ]
            log.write_text(
                "".join(json.dumps(event) + "\n" for event in events),
                encoding="utf-8",
            )
            completed = subprocess.run(
                [sys.executable, str(SCRIPT), "--log", str(log)],
                check=True,
                capture_output=True,
                text=True,
            )
            data = json.loads(completed.stdout)
        request = data["requests"][0]
        self.assertEqual(request["truncatedFields"], ["command"])
        self.assertNotIn("rm -rf", request["command"])

    def test_ignores_forwarded_events(self):
        data = self.run_summary()
        ids = {request["requestId"] for request in data["requests"]}
        self.assertNotIn("req-forwarded", ids)


if __name__ == "__main__":
    unittest.main()
