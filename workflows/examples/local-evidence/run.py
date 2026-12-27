"""Collect only this independently fictional two-file allowlist; do not write."""
from copy import deepcopy
from pathlib import Path
import json
import sys
sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from tools.local_evidence import collect, collect_bound
from tools.module_plan import load_json
CASE = Path(__file__).resolve().parent


def run_examples():
    scope = json.loads((CASE / 'scope.json').read_text())
    variants = {}
    for name in ('complete', 'sample', 'bounded_empty', 'page_budget'):
        spec = deepcopy(scope)
        if name == 'sample':
            spec['mode'] = 'sample'
        elif name == 'bounded_empty':
            spec['needle'] = 'ABSENT'
        elif name == 'page_budget':
            spec['max_pages'] = 1
        variants[name] = collect((CASE / 'fixtures').resolve(), spec)
    expected = {'complete': 'COMPLETE_MATCH', 'sample': 'SAMPLE_FOUND',
                'bounded_empty': 'COMPLETE_EMPTY', 'page_budget': 'PARTIAL'}
    if {n: v['coverage']['status'] for n, v in variants.items()} != expected:
        raise ValueError('unexpected local coverage result')
    return variants


def run_bound_example():
    """Choose a fictional binding. The fixture is never a live service."""
    selector = dict(project='shelf', environment='lab', resource='catalog')
    records = load_json(ROOT / 'datas/shelf.json')
    approved = dict(project='shelf', environment='lab', resource='catalog',
                    root=CASE / 'fixtures', spec=load_json(CASE / 'scope.json'))
    result = collect_bound(records, selector, approved=approved, at=150)
    if result['coverage']['status'] != 'COMPLETE_MATCH':
        raise ValueError('unexpected bound example')
    return dict(binding=result['binding'], outcome=result['coverage']['status'],
                files=len(result['originals']), hits=result['coverage']['match_ids'])


if __name__ == '__main__':
    if sys.argv[1:] not in ([], ['--bound']):
        raise SystemExit('usage: run.py [--bound]')
    result = run_bound_example() if sys.argv[1:] else run_examples()
    print(json.dumps(result, ensure_ascii=False, indent=2))
