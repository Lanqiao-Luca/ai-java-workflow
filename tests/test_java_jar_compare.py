import hashlib
import json
import struct
import subprocess
import sys
import tempfile
import unittest
import warnings
import zipfile
from pathlib import Path


TOOL = Path(__file__).resolve().parents[1] / 'tools' / 'java_jar_compare.py'


def u2(*values):
    return struct.pack('>' + 'H' * len(values), *values)


def class_file(name, fields=(), methods=(), parent='java/lang/Object', throws=None, permits=None,
               components=None, parameters=None):
    constants = []

    def string(value):
        data = value.encode('utf-8')
        constants.append(b'\x01' + u2(len(data)) + data)
        return len(constants)

    def class_ref(value):
        name_index = string(value)
        constants.append(b'\x07' + u2(name_index))
        return len(constants)

    def members(items, flags, exceptions=None, parameter_tables=None):
        result = [u2(len(items))]
        for member_name, descriptor, signature in items:
            attributes = []
            if signature is not None:
                attributes.append(('Signature', u2(string(signature))))
            if exceptions and (member_name, descriptor) in exceptions:
                names = exceptions[member_name, descriptor]
                attributes.append(('Exceptions', u2(len(names), *map(class_ref, names))))
            if parameter_tables and (member_name, descriptor) in parameter_tables:
                table = parameter_tables[member_name, descriptor]
                entries = b''.join(u2(string(label) if label is not None else 0, access)
                                   for label, access in table)
                attributes.append(('MethodParameters', bytes([len(table)]) + entries))
            if flags is not None:
                result.append(u2(flags))
            result.append(u2(string(member_name), string(descriptor), len(attributes)))
            for kind, data in attributes:
                result.append(u2(string(kind)) + struct.pack('>I', len(data)) + data)
        return b''.join(result)

    descriptor = u2(0x0021, class_ref(name), class_ref(parent), 0)
    descriptor += members(fields, 0x0001) + members(methods, 0x0101, throws, parameters)
    if components is not None:
        data = members(components, None)
        descriptor += u2(1, string('Record')) + struct.pack('>I', len(data)) + data
    elif permits is None:
        descriptor += u2(0)
    else:
        data = u2(len(permits), *map(class_ref, permits))
        descriptor += u2(1, string('PermittedSubclasses')) + struct.pack('>I', len(data)) + data
    return bytes.fromhex('cafebabe0000003d') + u2(len(constants) + 1) + b''.join(constants) + descriptor


class JavaJarCompareTest(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.root = Path(scratch.name)

    def jar(self, name, entries):
        path = self.root / name
        with zipfile.ZipFile(path, 'w', compression=zipfile.ZIP_DEFLATED) as archive:
            for member, data in entries:
                archive.writestr(member, data)
        return path

    def compare(self, before, after, *options):
        return subprocess.run(
            [sys.executable, '-B', str(TOOL), '--before-jar', str(before), '--after-jar', str(after), *options],
            capture_output=True, text=True,
        )

    def test_compares_classes_descriptors_signatures_and_layouts(self):
        shared = 'example/catalog/Item'
        before = self.jar('before.jar', [
            (f'{shared}.class', class_file(shared, fields=[
                ('count', 'I', None), ('items', 'Ljava/util/List;', 'Ljava/util/List<Ljava/lang/String;>;'),
            ], methods=[('read', '()I', None), ('read', '(I)I', None)])),
            ('example/catalog/Old.class', class_file('example/catalog/Old')),
            ('example/catalogue/Outside.class', class_file('example/catalogue/Outside')),
        ])
        after = self.jar('after.jar', [
            (f'BOOT-INF/classes/{shared}.class', class_file(shared, fields=[
                ('count', 'J', None), ('items', 'Ljava/util/List;', 'Ljava/util/List<Ljava/lang/Long;>;'),
            ], methods=[('read', '()J', None), ('read', '(I)I', None)], parent='example/catalog/Base')),
            ('BOOT-INF/classes/example/catalog/sub/New.class', class_file('example/catalog/sub/New')),
            ('example/catalog/Launcher.class', class_file('example/catalog/Launcher')),
            ('BOOT-INF/lib/dependency.jar', b'not part of the application classes'),
        ])
        result = self.compare(before, after, '--package', 'example.catalog')
        self.assertEqual(result.returncode, 0, result.stderr)
        output = json.loads(result.stdout)
        self.assertEqual(output['before_sha256'], hashlib.sha256(before.read_bytes()).hexdigest())
        self.assertEqual(output['after_sha256'], hashlib.sha256(after.read_bytes()).hexdigest())
        self.assertEqual(output['before_class_count'], 2)
        self.assertEqual(output['after_class_count'], 2)
        self.assertEqual(output['added_classes'], ['example.catalog.sub.New'])
        self.assertEqual(output['removed_classes'], ['example.catalog.Old'])
        changes = output['changed_classes']['example.catalog.Item']
        self.assertEqual(changes['declaration']['after']['superclass'], 'example.catalog.Base')
        fields = changes['fields']
        self.assertEqual([item['descriptor'] for item in fields['removed']], ['I'])
        self.assertEqual([item['descriptor'] for item in fields['added']], ['J'])
        self.assertEqual(fields['changed'][0]['before']['signature'], 'Ljava/util/List<Ljava/lang/String;>;')
        self.assertEqual(fields['changed'][0]['after']['signature'], 'Ljava/util/List<Ljava/lang/Long;>;')
        methods = changes['methods']
        self.assertEqual([item['descriptor'] for item in methods['removed']], ['()I'])
        self.assertEqual([item['descriptor'] for item in methods['added']], ['()J'])
        self.assertEqual(methods['changed'], [])

    def test_record_component_order_changes_without_member_changes(self):
        name = 'example/Cell'
        labels = ('labels', 'Ljava/util/List;', 'Ljava/util/List<Ljava/lang/String;>;')
        fields = [('row', 'I', None), ('column', 'I', None), labels]
        swapped = [fields[1], fields[0], labels]
        before = class_file(name, fields=fields, parent='java/lang/Record', components=fields)
        after = class_file(name, fields=swapped, parent='java/lang/Record', components=swapped)
        result = self.compare(self.jar('before.jar', [(f'{name}.class', before)]),
                              self.jar('after.jar', [(f'BOOT-INF/classes/{name}.class', after)]))
        self.assertEqual(result.returncode, 0, result.stderr)
        changes = json.loads(result.stdout)['changed_classes']
        self.assertIn('example.Cell', changes)
        change = changes['example.Cell']
        row = dict(name='row', descriptor='I', signature=None)
        column = dict(name='column', descriptor='I', signature=None)
        generic = dict(name='labels', descriptor=labels[1], signature=labels[2])
        self.assertEqual(change['declaration']['before']['record_components'], [row, column, generic])
        self.assertEqual(change['declaration']['after']['record_components'], [column, row, generic])
        for members in ('fields', 'methods'):
            self.assertEqual(change[members], {'added': [], 'removed': [], 'changed': []})

    def test_empty_record_differs_from_absent_attribute(self):
        name = 'example/Blank'
        entry = f'{name}.class'
        plain = self.jar('plain.jar', [(entry, class_file(name))])
        empty = self.jar('empty.jar', [(entry, class_file(name, components=[]))])
        result = self.compare(plain, empty)
        self.assertEqual(result.returncode, 0, result.stderr)
        changes = json.loads(result.stdout)['changed_classes']
        self.assertIn('example.Blank', changes)
        declaration = changes['example.Blank']['declaration']
        self.assertNotIn('record_components', declaration['before'])
        self.assertEqual(declaration['after']['record_components'], [])

    def test_invalid_record_attribute_is_rejected(self):
        name = 'example/Blank'
        entry = f'{name}.class'
        data = class_file(name, components=[])
        good = self.jar('good.jar', [(entry, data)])
        prefix, attribute = data[:-10], data[-8:]
        for reason, invalid in (
            ('invalid Record attribute length', data[:-6] + struct.pack('>I', 4) + u2(0, 0)),
            ('invalid Record attribute', prefix + u2(2) + attribute * 2),
            ('truncated class file', data[:-2] + u2(1)),
        ):
            with self.subTest(reason=reason):
                result = self.compare(good, self.jar('bad.jar', [(entry, invalid)]))
                self.assertEqual(result.returncode, 2)
                self.assertIn(reason, result.stderr)
                self.assertEqual(result.stdout, '')

    def test_permitted_subclasses_change_without_member_changes(self):
        name = 'example/Shape'
        before = class_file(name, permits=['example/Circle', 'example/Square'])
        after = class_file(name, permits=['example/Circle'])
        result = self.compare(self.jar('before.jar', [(f'{name}.class', before)]),
                              self.jar('after.jar', [(f'BOOT-INF/classes/{name}.class', after)]))
        self.assertEqual(result.returncode, 0, result.stderr)
        changes = json.loads(result.stdout)['changed_classes']
        self.assertIn('example.Shape', changes)
        change = changes['example.Shape']
        self.assertEqual(change['declaration']['before']['permitted_subclasses'],
                         ['example.Circle', 'example.Square'])
        self.assertEqual(change['declaration']['after']['permitted_subclasses'], ['example.Circle'])
        for members in ('fields', 'methods'):
            self.assertEqual(change[members], {'added': [], 'removed': [], 'changed': []})

    def test_empty_permitted_subclasses_differs_from_absent_attribute(self):
        name = 'example/Shape'
        entry = f'{name}.class'
        plain = self.jar('plain.jar', [(entry, class_file(name))])
        sealed = self.jar('sealed.jar', [(entry, class_file(name, permits=[]))])
        result = self.compare(plain, sealed)
        self.assertEqual(result.returncode, 0, result.stderr)
        changes = json.loads(result.stdout)['changed_classes']
        self.assertIn('example.Shape', changes)
        declaration = changes['example.Shape']['declaration']
        self.assertNotIn('permitted_subclasses', declaration['before'])
        self.assertEqual(declaration['after']['permitted_subclasses'], [])

    def test_invalid_permitted_subclasses_attribute_is_rejected(self):
        name = 'example/Shape'
        entry = f'{name}.class'
        data = class_file(name, permits=[])
        good = self.jar('good.jar', [(entry, data)])
        # The final class attribute has a two-byte count and no class references.
        prefix, attribute = data[:-10], data[-8:]
        for reason, invalid in (
            ('invalid PermittedSubclasses attribute length', data[:-2] + u2(1)),
            ('invalid class reference', prefix + u2(1) + attribute[:2] + struct.pack('>I', 4) + u2(1, 0)),
            ('invalid PermittedSubclasses attribute', prefix + u2(2) + attribute * 2),
        ):
            with self.subTest(reason=reason):
                result = self.compare(good, self.jar('bad.jar', [(entry, invalid)]))
                self.assertEqual(result.returncode, 2)
                self.assertIn(reason, result.stderr)
                self.assertEqual(result.stdout, '')

    def test_parameter_metadata_changes_only_the_matching_overload(self):
        name = 'example/Grid'
        key = ('read', '(II)I')
        methods = [(*key, None), ('read', '(I)I', None)]

        def grid(table):
            return class_file(name, methods=methods, throws={key: ['java/io/IOException']},
                              parameters={key: table})

        original = [('row', 0), (None, 0x1000)]
        before = self.jar('before.jar', [(f'{name}.class', grid(original))])
        for table in ([('line', 0), (None, 0x1000)], [('row', 0x0010), (None, 0x1000)]):
            with self.subTest(table=table):
                after = self.jar('after.jar', [(f'BOOT-INF/classes/{name}.class', grid(table))])
                result = self.compare(before, after)
                self.assertEqual(result.returncode, 0, result.stderr)
                classes = json.loads(result.stdout)['changed_classes']
                self.assertIn('example.Grid', classes)
                changes = classes['example.Grid']['methods']
                self.assertEqual(changes['added'], [])
                self.assertEqual(changes['removed'], [])
                change, = changes['changed']
                for side, values in (('before', original), ('after', table)):
                    self.assertEqual(change[side]['descriptor'], key[1])
                    self.assertEqual(change[side]['exceptions'], ['java.io.IOException'])
                    self.assertEqual(change[side]['parameters'],
                                     [dict(name=label, flags=flags) for label, flags in values])

    def test_parameter_table_presence_and_constant_pool_indices(self):
        name = 'example/Grid'
        key = ('read', '(I)I')
        methods = [(*key, None), ('size', '()I', None)]
        entry = f'{name}.class'
        tables = {key: [('row', 0)], ('size', '()I'): []}
        plain = self.jar('plain.jar', [(entry, class_file(name, methods=methods))])
        named = self.jar('named.jar', [(entry, class_file(name, methods=methods, parameters=tables))])
        result = self.compare(named, plain)
        self.assertEqual(result.returncode, 0, result.stderr)
        classes = json.loads(result.stdout)['changed_classes']
        self.assertIn('example.Grid', classes)
        changes = classes['example.Grid']['methods']['changed']
        self.assertEqual({item['before']['name']: item['before']['parameters'] for item in changes},
                         {'read': [dict(name='row', flags=0)], 'size': []})
        for item in changes:
            self.assertNotIn('parameters', item['after'])
        reordered = class_file(name, methods=methods[::-1], parameters=tables)
        result = self.compare(named, self.jar('reordered.jar', [(entry, reordered)]))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout)['changed_classes'], {})

    def test_invalid_method_parameters_attribute_is_rejected(self):
        name = 'example/Grid'
        key = ('size', '()I')
        entry = f'{name}.class'
        data = class_file(name, methods=[(*key, None)], parameters={key: []})
        good = self.jar('good.jar', [(entry, data)])
        # Replace the final method's empty parameter table and retain the class attribute count.
        prefix, name_index = data[:-11], data[-9:-7]
        for reason, payloads in (
            ('invalid MethodParameters attribute length', [b'\x01']),
            ('invalid class file string reference', [b'\x01' + u2(65535, 0)]),
            ('invalid MethodParameters attribute', [b'\x00', b'\x00']),
            ('invalid MethodParameters attribute', [b'']),
        ):
            with self.subTest(payloads=payloads):
                attributes = b''.join(name_index + struct.pack('>I', len(p)) + p for p in payloads)
                invalid = prefix + u2(len(payloads)) + attributes + u2(0)
                result = self.compare(good, self.jar('bad.jar', [(entry, invalid)]))
                self.assertEqual(result.returncode, 2)
                self.assertIn('after JAR: ' + reason, result.stderr)
                self.assertEqual(result.stdout, '')

    def test_declared_exceptions_change_only_the_matching_overload(self):
        name = 'example/catalog/Item'
        signature = '()Ljava/util/List<Ljava/lang/String;>;'
        key = ('read', '()Ljava/util/List;')
        methods = [(*key, signature), ('read', '(I)I', None)]
        before = self.jar('before.jar', [(f'{name}.class', class_file(name, methods=methods))])
        data = class_file(name, methods=methods, throws={key: ['java/io/IOException', 'example/InvalidItem']})
        after = self.jar('after.jar', [(f'BOOT-INF/classes/{name}.class', data)])
        for left, right, side in ((before, after, 'after'), (after, before, 'before')):
            with self.subTest(side=side):
                result = self.compare(left, right)
                self.assertEqual(result.returncode, 0, result.stderr)
                classes = json.loads(result.stdout)['changed_classes']
                self.assertIn('example.catalog.Item', classes)
                changes = classes['example.catalog.Item']
                self.assertEqual(changes['methods']['added'], [])
                self.assertEqual(changes['methods']['removed'], [])
                change, = changes['methods']['changed']
                plain = dict(name=key[0], descriptor=key[1], signature=signature, flags=0x0101)
                expected = {'before': plain, 'after': plain}
                expected[side] = dict(plain, exceptions=['java.io.IOException', 'example.InvalidItem'])
                self.assertEqual(change, expected)

    def test_empty_exceptions_table_matches_absent_attribute(self):
        name = 'example/catalog/Item'
        methods = [('read', '()I', None)]
        before = class_file(name, methods=methods)
        after = class_file(name, methods=methods, throws={('read', '()I'): []})
        result = self.compare(self.jar('before.jar', [(f'{name}.class', before)]),
                              self.jar('after.jar', [(f'{name}.class', after)]))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout)['changed_classes'], {})

    def test_invalid_exceptions_attribute_is_rejected(self):
        name = 'example/catalog/Item'
        entry = f'{name}.class'
        data = class_file(name, methods=[('read', '()I', None)], throws={('read', '()I'): []})
        good = self.jar('good.jar', [(entry, data)])
        # Replace the final method's attribute table, keeping the class attribute count at zero.
        prefix, name_index = data[:-12], data[-10:-8]
        for reason, payloads in (
            ('invalid Exceptions attribute length', [u2(1)]),
            ('invalid class reference', [u2(1, 0)]),
            ('invalid Exceptions attribute', [u2(0), u2(0)]),
            ('invalid Exceptions attribute', [b'']),
        ):
            with self.subTest(payloads=payloads):
                attributes = b''.join(name_index + struct.pack('>I', len(p)) + p for p in payloads)
                invalid = prefix + u2(len(payloads)) + attributes + u2(0)
                bad = self.jar('bad.jar', [(entry, invalid)])
                result = self.compare(good, bad)
                self.assertEqual(result.returncode, 2)
                self.assertIn(reason, result.stderr)
                self.assertEqual(result.stdout, '')

    def test_identical_archives_and_nonmatching_package(self):
        name = 'example/catalog/Item'
        archive = self.jar('example.jar', [(f'{name}.class', class_file(name))])
        result = self.compare(archive, archive)
        self.assertEqual(result.returncode, 0, result.stderr)
        output = json.loads(result.stdout)
        self.assertEqual(output['before_sha256'], output['after_sha256'])
        self.assertEqual(output['changed_classes'], {})
        self.assertEqual(output['added_classes'], [])
        self.assertEqual(output['removed_classes'], [])
        result = self.compare(archive, archive, '--package', 'example.missing')
        self.assertEqual(result.returncode, 2)
        self.assertIn('no classes matched', result.stderr)

    def test_invalid_archives_classes_and_versioned_entries_fail_closed(self):
        name = 'example/catalog/Item'
        entry = f'{name}.class'
        content = class_file(name)
        good = self.jar('good.jar', [(entry, content)])
        with warnings.catch_warnings():
            warnings.simplefilter('ignore', UserWarning)
            duplicate = self.jar('duplicate.jar', [(entry, content), (entry, content)])
        bad_zip = self.root / 'bad.zip'
        bad_zip.write_bytes(b'not a zip')
        for archive, reason in (
            (bad_zip, 'ZIP archive'),
            (self.jar('bad.jar', [(entry, content[:-1])]), 'truncated class file'),
            (self.jar('mismatch.jar', [('Wrong.class', content)]), 'match its archive entry'),
            (self.jar('versioned.jar', [(f'META-INF/versions/17/{entry}', content)]), 'versioned class'),
            (duplicate, 'duplicate application class'),
        ):
            with self.subTest(archive=archive.name):
                result = self.compare(good, archive)
                self.assertEqual(result.returncode, 2)
                self.assertIn(reason, result.stderr)
                self.assertEqual(result.stdout, '')
