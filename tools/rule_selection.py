"""Offline selection over a trusted checkout. No request-controlled file names."""
import hashlib
import json
import os
import re
import stat

from tools.local_evidence import _open_relative, collect_bound


TASKS = ('code-review', 'implementation')
STACK = {'java-17', 'spring-boot', 'mybatis'}
NA = 'not-applicable'
LIMIT = 128 * 1024


def require(ok, message):
    if not ok:
        raise ValueError(message)


def fields(obj, keys, label):
    require(isinstance(obj, dict) and set(obj) == set(keys.split()), 'invalid fields: ' + label)


def name(value):
    require(isinstance(value, str) and re.fullmatch('[a-z][a-z0-9-]{0,62}', value)
            and value not in ('unknown', NA), 'invalid or unknown identity')
    return value


def stack(items, *, allow_empty=False):
    require(isinstance(items, list) and (items or allow_empty)
            and all(isinstance(x, str) and x in STACK for x in items), 'unknown stack')
    require(len(set(items)) == len(items), 'duplicate stack')
    return sorted(items)


def unique(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, 'duplicate JSON key')
        result[key] = value
    return result


def sha(data):
    return hashlib.sha256(data).hexdigest()


def read(root, path):
    # All paths are constants or assembled from validated, registered identifiers.
    require(not path.startswith('/') and not any(p in ('', '.', '..') for p in path.split('/')),
            'invalid relative path')
    fd = os.open(root, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        with os.fdopen(_open_relative(fd, path), 'rb') as file:
            info = os.fstat(file.fileno())
            require(stat.S_ISREG(info.st_mode) and info.st_nlink == 1, 'expected single-link regular file')
            data = file.read(LIMIT + 1)
            require(len(data) <= LIMIT, 'file too large')
            return data
    finally:
        os.close(fd)


def load(root, path, expected=None):
    data = read(root, path)
    if expected is not None:
        require(sha(data) == expected, 'digest drift: ' + path)
    return json.loads(data.decode('utf-8'), object_pairs_hook=unique)


def packages(root, lock, project, assertions, requested_stack):
    sources = [('L1', 'general', 'standards/rules.json')]
    if project is None:
        require(not assertions, 'generic mode has no project bindings')
        return sources, dict(stack=requested_stack)
    name(project)
    registry = load(root, 'projects/registry.json', lock['registry'])
    require(isinstance(registry, dict) and project in registry, 'unknown project')
    binding = registry[project]
    fields(binding, 'company domain environment stack candidate', 'project')
    name(binding['environment'])
    actual = stack(binding['stack'])
    require(requested_stack is None or requested_stack == actual, 'stack conflict')
    require(isinstance(binding['candidate'], str) and
            re.fullmatch('unknown|[0-9a-f]{64}', binding['candidate']), 'invalid candidate')
    for key, value in assertions.items():
        require(key in ('company', 'domain', 'environment') and value == binding[key],
                key + ' conflict')
    for level, key, folder in [('L2', 'company', 'companies'), ('L3', 'domain', 'domains')]:
        owner = binding[key]
        if owner != NA:
            sources.append((level, name(owner), f'{folder}/{owner}/rules.json'))
    sources.append(('L4', project, f'projects/{project}/rules.json'))
    return sources, dict(binding, project=project, stack=actual)


def rules(root, lock, level, owner, path):
    pin = lock['packages'].get(path)
    fields(pin, 'version sha256', path)
    require(isinstance(pin['sha256'], str) and re.fullmatch('[a-f0-9]{64}', pin['sha256']),
            'invalid digest')
    package = load(root, path, pin['sha256'])
    fields(package, 'level owner version rules', path)
    require((package['level'], package['owner']) == (level, owner), 'scope conflict: ' + path)
    version = pin['version']
    require(isinstance(version, str) and re.fullmatch(r'[0-9]+\.[0-9]+\.[0-9]+', version)
            and version == package['version'], 'version drift: ' + path)
    require(isinstance(package['rules'], list) and package['rules'], 'empty package')
    for row in package['rules']:
        require(isinstance(row, dict), 'invalid rule')
        rule = {'conflicts': [], 'proof': 'line', **row}
        fields(rule, 'id task stack require proof conflicts', 'rule')
        name(rule['id'])
        require(rule['task'] in TASKS, 'invalid rule task')
        rule['stack'] = stack(rule['stack'], allow_empty=True)
        require(isinstance(rule['require'], str) and rule['require'].strip(), 'missing requirement')
        require(rule['proof'] == 'line' or (rule['proof'] == 'catalog' and level == 'L4'
                                          and owner == 'shelf-service'), 'unknown proof')
        require(isinstance(rule['conflicts'], list), 'invalid conflicts')
        conflicts = [name(x) for x in rule['conflicts']]
        require(len(set(conflicts)) == len(conflicts), 'duplicate conflicts')
        yield dict(rule, level=level, owner=owner, source=path, **pin)


def select_rules(root, *, task, project=None, requested_stack=None, **assertions):
    require(task in TASKS, 'unknown task')
    lock = load(root, 'tools/rule-selection/lock.json')
    fields(lock, 'registry packages', 'lock')
    require(isinstance(lock['packages'], dict) and isinstance(lock['registry'], str)
            and re.fullmatch('[a-f0-9]{64}', lock['registry']), 'invalid lock')
    if requested_stack is not None:
        requested_stack = stack(requested_stack)
    sources, binding = packages(root, lock, project, assertions, requested_stack)
    selected, skipped, unknown, seen = [], [], [], set()
    for level, owner, path in sources:
        for rule in sorted(rules(root, lock, level, owner, path), key=lambda r: r['id']):
            rid = rule['id']
            require(rid not in seen, 'duplicate rule: ' + rid)
            seen.add(rid)
            if rule['task'] != task:
                skipped.append(dict(id=rid, reason='task'))
            elif rule['stack'] and binding['stack'] is None:
                unknown.append(rid)
            elif not set(rule['stack']).issubset(binding['stack'] or []):
                skipped.append(dict(id=rid, reason='stack'))
            else:
                condition = ','.join(rule['stack']) or 'any stack'
                rule['reason'] = f'{level}/{owner}: {task}, {condition}'
                selected.append(rule)
    ids = {rule['id'] for rule in selected}
    require(any(r['level'] == 'L1' and not r['stack'] for r in selected), 'missing L1 baseline')
    for rule in selected:
        require(ids.isdisjoint(rule['conflicts']), 'rule conflict: ' + rule['id'])
    result = dict(binding=binding, task=task, selected=selected, not_applicable=skipped, unknown=unknown)
    identity = sha(json.dumps(result, sort_keys=True, separators=(',', ':')).encode())
    return dict(result, selection=identity, missing=sorted(ids), verification='NOT_RUN',
                status='UNKNOWN' if unknown else 'SELECTED')


def catalog(root, binding):
    # Independent approval only for the public example and its fixed snapshot.
    require((binding['project'], binding['environment']) == ('shelf-service', 'lab'),
            'catalog context conflict')
    base = 'workflows/examples/local-evidence'
    request = dict(project='shelf', environment=binding['environment'], resource='catalog')
    approved = dict(project='shelf', environment='lab', resource='catalog',
                    root=root / base / 'fixtures', spec=load(root, base + '/scope.json'))
    result = collect_bound(load(root, 'datas/shelf.json'), request, approved=approved, at=150)
    coverage = result['coverage']
    require(coverage['status'] == 'COMPLETE_MATCH', 'catalog not verified: ' + coverage['status'])
    return dict(binding=result['binding'], hits=coverage['match_ids'], originals=result['originals'])


def verify(root, report, *, with_catalog=False):
    # Rebind before opening evidence, including when a prior report is supplied.
    project = report['binding'].get('project')
    require(project is not None, 'verification requires project binding')
    current = select_rules(root, project=project, task=report['task'])
    require(current['selection'] == report['selection'] and current['binding'] == report['binding']
            and current['selected'] == report['selected'], 'selection drift')
    report = current
    binding = current['binding']
    lines = {r['id'] for r in report['selected'] if r['proof'] == 'line'}
    catalogs = [r['id'] for r in report['selected'] if r['proof'] == 'catalog']
    require(not with_catalog or catalogs, 'catalog not applicable')
    evidence = {}
    if binding['candidate'] != 'unknown':
        base = 'projects/' + binding['project'] + '/'
        candidate = read(root, base + 'candidate.diff')
        require(sha(candidate) == binding['candidate'], 'candidate drift')
        content = candidate.decode('utf-8').splitlines()
        try:
            receipt = load(root, base + report['task'] + '.json')
        except FileNotFoundError:
            pass  # A missing receipt leaves every line requirement open.
        else:
            fields(receipt, 'selection lines', 'receipt')
            require(receipt['selection'] == report['selection'], 'selection drift')
            require(isinstance(receipt['lines'], dict), 'invalid evidence')
            for rid, ref in receipt['lines'].items():
                require(rid in lines, 'unexpected evidence')
                fields(ref, 'line text', 'line reference')
                n, text = ref['line'], ref['text']
                require(type(n) is int and 1 <= n <= len(content) and isinstance(text, str)
                        and text.strip() and content[n - 1] == text, 'line mismatch: ' + rid)
                evidence[rid] = ref
    if with_catalog:
        observation = catalog(root, binding)
        for rid in catalogs:
            evidence[rid] = observation
    missing = sorted({r['id'] for r in report['selected']} - evidence.keys())
    status = 'MISSING_EVIDENCE' if missing else 'EVIDENCE_MATCHED'
    return dict(report, missing=missing, evidence=evidence, status=status, verification=status)
