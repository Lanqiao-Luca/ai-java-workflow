"""Public shelf fixtures. Mutations use a temporary checkout of just the inputs."""
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools.rule_selection import select_rules, verify

CLI = ROOT / 'tools/rule-selection/select.py'
SERVICE = ('--project', 'shelf-service', '--task', 'code-review')
LOCK = 'tools/rule-selection/lock.json'
REGISTRY = 'projects/registry.json'
LOCAL = 'projects/shelf-service/'
ACME = 'companies/acme/rules.json'


def ids(report):
    return [r['id'] for r in report['selected']]


class Command(unittest.TestCase):
    def cli(self, *args, code=0):
        proc = subprocess.run([sys.executable, '-B', str(CLI), *args], cwd=ROOT.parent,
                              capture_output=True, text=True, timeout=10)
        self.assertEqual(proc.returncode, code, proc.stderr + proc.stdout)
        result = json.loads(proc.stdout)
        self.assertEqual(result['exit_code'], code)
        if code == 2:
            self.assertEqual(result['status'], 'REJECTED')
        return result

    def test_complete_example(self):
        selected = self.cli(*SERVICE, '--stack', 'java-17,spring-boot,mybatis')
        self.assertEqual(selected['status'], 'SELECTED')
        self.assertEqual(selected['verification'], 'NOT_RUN')
        self.assertEqual(len(selected['missing']), 7)
        missing = self.cli(*SERVICE, '--verify', code=3)
        self.assertEqual(missing['status'], 'MISSING_EVIDENCE')
        self.assertEqual(missing['missing'], ['catalog-marker'])
        matched = self.cli(*SERVICE, '--verify', '--with-catalog')
        self.assertEqual(matched['status'], 'EVIDENCE_MATCHED')
        self.assertEqual(matched['missing'], [])
        self.assertEqual(selected['selection'], matched['selection'])
        self.assertEqual(matched['evidence']['catalog-marker']['hits'], ['source.txt:2'])
        self.assertEqual(matched['evidence']['review-change']['line'], 8)

    def test_deterministic_and_attributed(self):
        report = self.cli(*SERVICE)
        self.assertEqual(self.cli(*SERVICE, '--stack', 'mybatis,spring-boot,java-17'), report)
        self.assertEqual(self.cli(*SERVICE, '--company', 'acme', '--domain', 'library',
                                  '--environment', 'lab'), report)
        for rule in report['selected']:
            source = (ROOT / rule['source']).read_bytes()
            self.assertEqual(rule['sha256'], hashlib.sha256(source).hexdigest())
            self.assertEqual(rule['version'], json.loads(source)['version'])
            self.assertTrue(rule['require'])
            self.assertIn(rule['owner'], rule['reason'])

    def test_no_override(self):
        for args in [('--stack', 'java-17'), ('--stack', 'java-17,java-17'),
                     ('--stack', 'unknown'), ('--company', 'folio'), ('--domain', 'not-applicable'),
                     ('--environment', 'preview'), ('--project', 'shelf-index'), ('--generic',),
                     ('--task', 'implementation'), ('--with-catalog',), ('--root', '..')]:
            with self.subTest(args=args):
                self.cli(*SERVICE, *args, code=2)
        for project in ['shelf', 'missing', '../shelf-service', '/etc', 'SHELF-SERVICE']:
            self.cli('--project', project, '--task', 'code-review', code=2)
        self.cli('--generic', '--task', 'code-review', '--verify', code=2)
        self.cli('--generic', '--task', 'code-review', '--company', 'acme', code=2)
        self.cli('--project', 'shelf-reader', '--task', 'code-review',
                 '--verify', '--with-catalog', code=2)

    def test_conditions(self):
        generic = ('--generic', '--task', 'code-review')
        unknown = self.cli(*generic, code=3)
        self.assertEqual(unknown['status'], 'UNKNOWN')
        self.assertEqual(unknown['unknown'], ['mapper-input', 'spring-wiring'])
        known = self.cli(*generic, '--stack', 'java-17')
        self.assertEqual(ids(known), ['review-change'])
        self.assertIn(dict(id='mapper-input', reason='stack'), known['not_applicable'])
        self.assertEqual(ids(self.cli('--project', 'shelf-service', '--task', 'implementation')),
                         ['implementation-entry'])
        self.cli('--project', 'shelf-service', '--task', 'other', code=2)

    def test_scope_isolation(self):
        reader = self.cli('--project', 'shelf-reader', '--task', 'code-review')
        index = self.cli('--project', 'shelf-index', '--task', 'code-review', '--verify', code=3)
        self.assertEqual(ids(reader), ['review-change', 'spring-wiring', 'folio-name',
                                       'book-key', 'reader-display'])
        self.assertEqual(ids(index), ['review-change', 'acme-type', 'index-entry'])
        self.assertEqual(index['missing'], sorted(ids(index)))
        self.assertIn('book-key', ids(self.cli(*SERVICE)))


class Boundaries(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        for path in [LOCK, REGISTRY, 'standards/rules.json', ACME, 'domains/library/rules.json',
                     'datas/shelf.json']:
            (self.root / path).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT / path, self.root / path)
        for path in (LOCAL, 'workflows/examples/local-evidence'):
            shutil.copytree(ROOT / path, self.root / path)

    def data(self, path):
        return json.loads((self.root / path).read_text())

    def change(self, path, value, *, pin=False):
        file = self.root / path
        file.write_text(json.dumps(value))
        if pin:
            lock = self.data(LOCK)
            digest = hashlib.sha256(file.read_bytes()).hexdigest()
            if path == REGISTRY:
                lock['registry'] = digest
            else:
                lock['packages'][path]['sha256'] = digest
            self.change(LOCK, lock)

    def select(self):
        return select_rules(self.root, project='shelf-service', task='code-review')

    def test_generic_alone(self):
        (self.root / REGISTRY).unlink()
        (self.root / ACME).unlink()
        report = select_rules(self.root, task='code-review', requested_stack=['mybatis'])
        self.assertEqual(ids(report), ['mapper-input', 'review-change'])
        with self.assertRaises(FileNotFoundError):
            self.select()

    def test_domain_without_company(self):
        registry = self.data(REGISTRY)
        registry['shelf-service']['company'] = 'not-applicable'
        self.change(REGISTRY, registry, pin=True)
        (self.root / ACME).unlink()
        report = self.select()
        self.assertIn('book-key', ids(report))
        self.assertNotIn('acme-type', ids(report))
        with self.assertRaisesRegex(ValueError, 'selection drift'):
            verify(self.root, report)

    def test_missing_binding_or_unknown(self):
        original = self.data(REGISTRY)
        for key in original['shelf-service']:
            registry = json.loads(json.dumps(original))
            del registry['shelf-service'][key]
            self.change(REGISTRY, registry, pin=True)
            with self.subTest(key=key), self.assertRaises(ValueError):
                self.select()
        for invalid in ('unknown', None, '../folio', '', 'acme/other'):
            original['shelf-service']['company'] = invalid
            self.change(REGISTRY, original, pin=True)
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                self.select()

    def test_no_duplicate_or_override_even_when_inactive(self):
        package = self.data(ACME)
        package['rules'][0].update(id='review-change', task='implementation')
        self.change(ACME, package, pin=True)
        with self.assertRaisesRegex(ValueError, 'duplicate rule'):
            self.select()
        package['rules'][0].update(id='extra', task='code-review', conflicts=['review-change'])
        self.change(ACME, package, pin=True)
        with self.assertRaisesRegex(ValueError, 'rule conflict'):
            self.select()
        package['rules'][0].update(override=True)
        self.change(ACME, package, pin=True)
        with self.assertRaisesRegex(ValueError, 'invalid fields'):
            self.select()

    def test_duplicate_json_key(self):
        (self.root / LOCK).write_text('{"packages": {}, "packages": {}}')
        with self.assertRaisesRegex(ValueError, 'duplicate JSON'):
            self.select()

    def test_version_and_source(self):
        package = self.data(ACME)
        package['version'] = '2.0.0'
        self.change(ACME, package)
        with self.assertRaisesRegex(ValueError, 'digest drift'):
            self.select()
        self.change(ACME, package, pin=True)
        with self.assertRaisesRegex(ValueError, 'version drift'):
            self.select()
        package['owner'] = 'folio'
        self.change(ACME, package, pin=True)
        with self.assertRaisesRegex(ValueError, 'scope conflict'):
            self.select()
        self.change(LOCAL + 'rules.json', dict(package, owner='shelf-reader'), pin=True)
        self.change(ACME, json.loads((ROOT / ACME).read_text()), pin=True)
        with self.assertRaisesRegex(ValueError, 'scope conflict'):
            self.select()

    def test_no_symlink_or_extra_source(self):
        file = self.root / ACME
        file.unlink()
        file.symlink_to(ROOT / ACME)
        with self.assertRaises(OSError):
            self.select()
        file.unlink()
        file.parent.rmdir()
        file.parent.symlink_to((ROOT / ACME).parent)
        with self.assertRaises(OSError):
            self.select()

    def test_candidate_and_line_identity(self):
        report = self.select()
        path = LOCAL + 'code-review.json'
        receipt = self.data(path)
        del receipt['lines']['mapper-input']
        self.change(path, receipt)
        self.assertEqual(verify(self.root, report, with_catalog=True)['missing'], ['mapper-input'])
        receipt['lines']['review-change']['text'] = 'another candidate'
        self.change(path, receipt)
        with self.assertRaisesRegex(ValueError, 'line mismatch'):
            verify(self.root, report)
        (self.root / path).unlink()
        self.assertEqual(len(verify(self.root, report)['missing']), 7)
        (self.root / LOCAL / 'candidate.diff').write_text('changed')
        with self.assertRaisesRegex(ValueError, 'candidate drift'):
            verify(self.root, report)

    def test_untrusted_report_cannot_remove_required_rules(self):
        report = self.select()
        report['selected'] = []
        with self.assertRaisesRegex(ValueError, 'selection drift'):
            verify(self.root, report)
        report = self.select()
        report['binding']['environment'] = 'preview'
        with self.assertRaisesRegex(ValueError, 'selection drift'):
            verify(self.root, report, with_catalog=True)

    def test_scope_is_independent_and_never_replayed(self):
        report = self.select()
        matched = verify(self.root, report, with_catalog=True)
        self.assertEqual(verify(self.root, matched)['missing'], ['catalog-marker'])
        path = 'workflows/examples/local-evidence/scope.json'
        self.change(path, dict(self.data(path), needle='BETA'))
        with patch('tools.local_evidence.collect') as collect:
            with self.assertRaisesRegex(ValueError, 'unapproved'):
                verify(self.root, report, with_catalog=True)
            collect.assert_not_called()

    def test_drift_rejected_before_reading_project_files(self):
        self.change(REGISTRY, self.data(REGISTRY))
        (self.root / ACME).unlink()
        with self.assertRaisesRegex(ValueError, 'digest drift'):
            self.select()
