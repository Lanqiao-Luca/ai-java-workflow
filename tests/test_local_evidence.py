"""Use real temporary files to check allowlist, byte identity and stop behavior."""
from copy import deepcopy
from pathlib import Path
from unittest.mock import patch
import hashlib
import json
import os
import runpy
import sys
import tempfile
import unittest
from tools.local_evidence import collect, collect_bound, LocalEvidenceError


@unittest.skipUnless(os.name == 'posix', 'POSIX source adapter')
class LocalEvidenceTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name).resolve()
        for n, v in (('one.txt', 'CONTROL\nALPHA\n'), ('two.txt', 'BETA\n')):
            (self.root / n).write_text(v)
        self.spec = {'source_id': 'fictional', 'needle': 'ALPHA', 'mode': 'complete',
                     'probe_id': 'one.txt:1', 'max_pages': 2, 'max_bytes': 100, 'max_total_bytes': 200,
                     'files': [{'path': n, 'sha256': hashlib.sha256((self.root / n).read_bytes()).hexdigest()}
                               for n in ('one.txt', 'two.txt')]}

    def collect(self):
        return collect(self.root, self.spec)

    def test_reads_exact_files_with_raw_identity(self):
        (self.root / 'unlisted.txt').write_text('ALPHA private-like-unlisted')
        result = self.collect()
        self.assertEqual(result['coverage']['match_ids'], ['one.txt:2'])
        self.assertEqual({o['path'] for o in result['originals']}, {'one.txt', 'two.txt'})
        self.assertTrue(result['coverage']['coverage_complete'])

    def test_sample_stops_before_second_file(self):
        self.spec['mode'] = 'sample'
        (self.root / 'two.txt').unlink()
        result = self.collect()
        self.assertEqual(result['coverage']['status'], 'SAMPLE_FOUND')
        self.assertEqual(len(result['originals']), 1)

    def test_changed_bytes_cannot_become_valid_zero(self):
        (self.root / 'two.txt').write_text('modified')
        result = self.collect()
        self.assertEqual(result['coverage']['status'], 'STALE')
        self.assertEqual(result['coverage']['absence'], 'unknown')

    def test_missing_file_preserves_unknown(self):
        (self.root / 'two.txt').unlink()
        self.assertEqual(self.collect()['coverage']['status'], 'UNKNOWN')

    def test_denied_read_is_not_zero(self):
        with patch('tools.local_evidence._open_relative', side_effect=PermissionError):
            self.assertEqual(self.collect()['coverage']['status'], 'DENIED')

    def test_path_traversal_absolute_hidden_and_glob_rejected_before_open(self):
        for name in ('../outside', '/etc/passwd', '.hidden', 'dir/../one', 'dir//one', './one'):
            with self.subTest(name=name):
                self.spec['files'][0]['path'] = name
                with self.assertRaises(LocalEvidenceError):
                    self.collect()

    def test_file_and_directory_symlinks_rejected(self):
        (self.root / 'link').symlink_to(self.root / 'one.txt')
        (self.root / 'dir').symlink_to(self.root, target_is_directory=True)
        for name in ('link', 'dir/one.txt'):
            self.spec['files'][0]['path'] = name
            self.assertEqual(self.collect()['coverage']['status'], 'REJECTED')

    def test_fifo_and_directory_do_not_hang_or_count_as_text(self):
        os.mkfifo(self.root / 'fifo')
        for name in ('fifo', 'folder'):
            if name == 'folder':
                (self.root / name).mkdir()
            self.spec['files'][0]['path'] = name
            self.assertEqual(self.collect()['coverage']['status'], 'REJECTED')

    def test_byte_and_page_limits_preserve_partial(self):
        self.spec['max_bytes'] = 2
        self.assertEqual(self.collect()['coverage']['status'], 'PARTIAL')
        self.spec['max_bytes'] = 100
        self.spec['max_pages'] = 1
        self.assertEqual(self.collect()['coverage']['status'], 'PARTIAL')

    def test_zero_requires_visible_control(self):
        self.spec['needle'] = 'MISSING'
        self.assertEqual(self.collect()['coverage']['status'], 'COMPLETE_EMPTY')
        self.spec['probe_id'] = 'not-a-row'
        self.assertEqual(self.collect()['coverage']['status'], 'UNRESOLVED_EMPTY')

    def test_duplicate_allowlist_and_invalid_budget_rejected(self):
        self.spec['files'][1] = deepcopy(self.spec['files'][0])
        with self.assertRaises(LocalEvidenceError):
            self.collect()
        self.spec['max_pages'] = True
        with self.assertRaises(LocalEvidenceError):
            self.collect()

    def test_invalid_utf8_is_not_accepted_observation(self):
        raw = b'\xff'
        (self.root / 'one.txt').write_bytes(raw)
        self.spec['files'][0]['sha256'] = hashlib.sha256(raw).hexdigest()
        self.assertEqual(self.collect()['coverage']['status'], 'REJECTED')

    def bound(self, records=None, at=10, change=None):
        selector = dict(project='shelf', environment='lab', resource='tags')
        approved = dict(selector, spec=deepcopy(self.spec), root=self.root)
        if change:
            change(approved)
        if records is None:
            records = self.records()
        return collect_bound(records, selector, approved=approved, at=at)

    def records(self):
        return [dict(project='shelf', environment='lab', resource='tags', start=10, end=20,
                     spec=deepcopy(self.spec))]

    def test_selects_only_current_environment_and_version(self):
        records = self.records()
        row = records[0]
        records.extend([dict(row, environment='other'), dict(row, start=0, end=10)])
        before = deepcopy(records)
        actual = self.bound(records)
        meta = actual.pop('binding')
        self.assertEqual(meta, dict(project='shelf', environment='lab', resource='tags',
                                    source_id='fictional', start=10, end=20,
                                    checked_at=10, kind='local_file'))
        self.assertEqual(actual, self.collect())
        self.assertEqual(records, before)

    def test_binding_errors_never_read(self):
        row = self.records()[0]
        variants = [[], [row, row], [dict(row, environment='other')],
                    [dict(row, project='other')], [dict(row, resource='other')],
                    [dict(row, start=True)], [dict(row, start=20)],
                    [dict(row, root=self.root)], [dict(row, spec=dict(self.spec, needle='BETA'))]]
        with patch('tools.local_evidence.collect') as read:
            for records in variants:
                with self.subTest(records=records), self.assertRaises(LocalEvidenceError):
                    self.bound(records)
            for t in (9, 20, 21, True):
                with self.subTest(at=t), self.assertRaises(LocalEvidenceError):
                    self.bound(at=t)
            with self.assertRaises(LocalEvidenceError):
                self.bound(change=lambda a: a.update(environment='other'))
            with self.assertRaises(LocalEvidenceError):
                self.bound(change=lambda a: a['spec'].update(max_pages=1))
            read.assert_not_called()

    def test_expired_lab_does_not_use_live_preview(self):
        lab = self.records()[0]
        preview = dict(lab, environment='preview', end=30)
        with patch('tools.local_evidence.collect') as read:
            with self.assertRaises(LocalEvidenceError):
                self.bound([lab, preview], at=20)
            read.assert_not_called()

    def test_adjacent_versions_switch_at_the_boundary(self):
        current = self.records()[0]
        previous = dict(current, start=0, end=10, spec=dict(self.spec, source_id='previous'))
        actual = self.bound([previous, current], at=10)
        self.assertEqual(actual['binding']['source_id'], 'fictional')
        with patch('tools.local_evidence.collect') as read:
            with self.assertRaisesRegex(LocalEvidenceError, 'unapproved'):
                self.bound([previous, current], at=9)
            read.assert_not_called()

    def test_registry_limit_and_exact_selector(self):
        row = self.records()[0]
        others = [dict(row, resource=str(n)) for n in range(100)]
        self.assertEqual(self.bound(others[:99] + [row])['binding']['resource'], 'tags')
        with patch('tools.local_evidence.collect') as read:
            for records in (others + [row], [dict(row, project=' shelf')],
                            [dict(row, environment='LAB')], [dict(row, resource='')]):
                with self.assertRaises(LocalEvidenceError):
                    self.bound(records)
            read.assert_not_called()

    def test_example_registry_cannot_change_approved_digest(self):
        repo = Path(__file__).resolve().parents[1]
        example = Path('workflows/examples/local-evidence')
        (self.root / example).mkdir(parents=True)
        for name in ('run.py', 'scope.json'):
            (self.root / example / name).write_bytes((repo / example / name).read_bytes())
        records = json.loads((repo / 'datas/shelf.json').read_text())
        lab = next(row for row in records if row['environment'] == 'lab')
        lab['spec']['files'][0]['sha256'] = '0' * 64
        registry = self.root / 'datas/shelf.json'
        registry.parent.mkdir()
        registry.write_text(json.dumps(records))
        with patch('tools.local_evidence.collect') as read, patch.object(sys, 'path', sys.path[:]):
            case = runpy.run_path(str(self.root / example / 'run.py'))
            with self.assertRaisesRegex(LocalEvidenceError, 'unapproved'):
                case['run_bound_example']()
            read.assert_not_called()

    def test_bound_cli_summary(self):
        import subprocess
        case = Path(__file__).resolve().parents[1] / 'workflows/examples/local-evidence/run.py'
        result = subprocess.run([sys.executable, '-B', str(case), '--bound'], cwd=self.root,
                                capture_output=True, check=True, timeout=10)
        self.assertFalse(result.stderr)
        data = json.loads(result.stdout)
        self.assertEqual(set(data), {'binding', 'outcome', 'files', 'hits'})
        self.assertEqual(data['binding'], dict(project='shelf', environment='lab', resource='catalog',
                                               start=100, end=200, checked_at=150,
                                               source_id='public-local-fixture', kind='local_file'))
        self.assertEqual(data['outcome'], 'COMPLETE_MATCH')
        self.assertEqual(data['files'], 2)
        self.assertEqual(data['hits'], ['source.txt:2'])

    def test_bound_preserves_partial_and_stale(self):
        self.spec['max_pages'] = 1
        self.assertEqual(self.bound()['coverage']['status'], 'PARTIAL')
        (self.root / 'one.txt').write_text('changed')
        self.assertEqual(self.bound()['coverage']['status'], 'STALE')

    def test_real_example_executes_all_four_outcomes(self):
        case = Path(__file__).resolve().parents[1] / 'workflows/examples/local-evidence/run.py'
        result = runpy.run_path(str(case))['run_examples']()
        self.assertEqual(len(result), 4)
        self.assertTrue(all(r['source_requests'] == 0 for r in result.values()))


if __name__ == '__main__':
    unittest.main()
