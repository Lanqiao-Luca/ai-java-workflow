import json
from pathlib import Path
import subprocess
import sys
import unittest


ENTRY = Path(__file__).resolve().parents[1] / 'workflows/examples/config-effective/run.py'


class ConfigEffectiveTest(unittest.TestCase):
    def test_receipt_application_and_effective_value_have_separate_evidence(self):
        result = subprocess.run([sys.executable, '-B', str(ENTRY)],
                                capture_output=True, text=True, check=True, timeout=10)
        report = json.loads(result.stdout)
        self.assertEqual(report['published'], {'revision': 'rev-2', 'limit': 15})
        before = report['before']
        self.assertEqual(before['alpha'], {
            'received_revision': 'rev-2', 'applied_revision': 'rev-1',
            'effective': {'source': 'published_config', 'value': 30},
        })
        self.assertEqual(before['beta'], {
            'received_revision': 'rev-2', 'applied_revision': 'rev-2',
            'effective': {'source': 'startup_override', 'value': 45},
        })
        self.assertEqual(before['gamma'], {
            'received_revision': 'rev-2', 'applied_revision': None, 'effective': None,
        })
        after = report['after']
        self.assertEqual(after['alpha'], {
            'received_revision': 'rev-2', 'applied_revision': 'rev-2',
            'effective': {'source': 'published_config', 'value': 15},
        })
        self.assertEqual(after['beta'], before['beta'])
        self.assertEqual(after['gamma'], before['gamma'])
