import json
from pathlib import Path
import subprocess
import sys
import unittest

COMMAND = [sys.executable, str(Path(__file__).with_name("summarize_prs.py"))]


class SummarizePullRequestsTest(unittest.TestCase):
    def run_cli(self, rows):
        return subprocess.run(COMMAND, input=json.dumps(rows), text=True, capture_output=True)

    def test_counts_a_duplicate_once_and_distinguishes_closed_from_merged(self):
        merged = {"url": "https://example.com/repo/pull/1", "state": "MERGED"}
        closed = {"url": "https://example.com/repo/pull/2", "state": "CLOSED"}
        result = self.run_cli([merged, closed, merged])
        self.assertEqual(result.returncode, 0)
        self.assertEqual(json.loads(result.stdout), {"total": 2, "open": 0, "merged": 1, "closed": 1})

    def test_conflicting_snapshots_are_rejected(self):
        url = "https://example.com/repo/pull/1"
        result = self.run_cli([{"url": url, "state": "OPEN"}, {"url": url, "state": "MERGED"}])
        self.assertEqual(result.returncode, 2)
        self.assertIn("conflicting states", result.stderr)

    def test_empty_export(self):
        result = self.run_cli([])
        self.assertEqual(result.returncode, 0)
        self.assertEqual(json.loads(result.stdout), {"total": 0, "open": 0, "merged": 0, "closed": 0})
