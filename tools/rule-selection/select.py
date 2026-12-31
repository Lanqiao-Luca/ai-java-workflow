"""Select mandatory review inputs or match evidence for a registered example."""
import argparse
import json
from pathlib import Path
import sys

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from tools.rule_selection import select_rules, verify


class Parser(argparse.ArgumentParser):
    def error(self, message):
        raise ValueError('invalid arguments; see --help')


class Once(argparse.Action):
    def __call__(self, parser, namespace, values, option_string=None):
        if getattr(namespace, self.dest) is not None:
            raise ValueError('duplicate option: ' + option_string)
        setattr(namespace, self.dest, values)


def run(argv):
    parser = Parser(description=__doc__, allow_abbrev=False)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--generic', action='store_true', help='L1 only, no project verification')
    mode.add_argument('--project', action=Once)
    parser.add_argument('--task', required=True, action=Once)
    parser.add_argument('--stack', action=Once, help='comma-separated, exact match for projects')
    for key in ('company', 'domain', 'environment'):
        parser.add_argument('--' + key, action=Once, help='optional binding assertion')
    parser.add_argument('--verify', action='store_true', help='match pinned candidate and evidence')
    parser.add_argument('--with-catalog', action='store_true', help='use the separate public lab scope')
    args = parser.parse_args(argv)
    if args.with_catalog and not args.verify:
        raise ValueError('--with-catalog requires --verify')
    assertions = {k: v for k, v in vars(args).items()
                  if k in ('company', 'domain', 'environment') and v is not None}
    technologies = None if args.stack is None else args.stack.split(',')
    result = select_rules(ROOT, task=args.task, project=args.project,
                          requested_stack=technologies, **assertions)
    if args.verify:
        result = verify(ROOT, result, with_catalog=args.with_catalog)
    return result


if __name__ == '__main__':
    try:
        report = run(sys.argv[1:])
        code = 0 if report['status'] in ('SELECTED', 'EVIDENCE_MATCHED') else 3
    except (ValueError, OSError, RecursionError) as exc:
        reason = 'unavailable or unsafe file' if isinstance(exc, OSError) else str(exc)
        report, code = dict(status='REJECTED', reason=reason), 2
    print(json.dumps(dict(report, exit_code=code), sort_keys=True, ensure_ascii=False, indent=2))
    sys.exit(code)
