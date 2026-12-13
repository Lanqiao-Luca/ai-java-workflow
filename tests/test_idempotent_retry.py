import json
from pathlib import Path
import subprocess
import sys
import unittest


ENTRY = Path(__file__).resolve().parents[1] / 'workflows/examples/idempotent-retry/run.py'


class IdempotentRetryTest(unittest.TestCase):
    def test_lost_response_replays_and_uncommitted_attempt_can_retry(self):
        result = subprocess.run([sys.executable, '-B', str(ENTRY)],
                                capture_output=True, text=True, check=True, timeout=10)
        report = json.loads(result.stdout)
        self.assertEqual(report['recovered'], {'entry_id': 1, 'replayed': True})
        self.assertEqual(report['rows_after_replay'], 1)
        self.assertEqual(report['different_title'], 'KEY_CONFLICT')
        self.assertEqual(report['rows_after_rollback'], 1)
        self.assertEqual(report['receipts_after_rollback'], 1)
        self.assertEqual(report['retry_after_rollback'], {'entry_id': 2, 'replayed': False})
        self.assertEqual(report['final_entries'], [[1, 'Field Notes'], [2, 'Night Sky']])
