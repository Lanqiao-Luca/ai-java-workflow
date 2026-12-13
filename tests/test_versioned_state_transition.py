import json
from pathlib import Path
import subprocess
import sys
import unittest


ENTRY = Path(__file__).resolve().parents[1] / 'workflows/examples/versioned-state-transition/run.py'


class VersionedStateTransitionTest(unittest.TestCase):
    def test_old_action_cannot_approve_a_new_occurrence_of_the_same_state(self):
        result = subprocess.run([sys.executable, '-B', str(ENTRY)],
                                capture_output=True, text=True, check=True, timeout=10)
        report = json.loads(result.stdout)
        self.assertEqual(report['old_review'], {'state': 'review', 'version': 1})
        self.assertEqual(report['current_review'], {'state': 'review', 'version': 3})
        self.assertEqual(report['stale_approval'], 'STALE_VERSION')
        self.assertEqual(report['after_stale'], report['current_review'])
        self.assertEqual(report['current_approval'], 'APPLIED')
        self.assertEqual(report['terminal_change'], 'ILLEGAL_TRANSITION')
        self.assertEqual(report['final'], {'state': 'approved', 'version': 4})
