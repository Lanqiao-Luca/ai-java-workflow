"""Exercise a version-guarded state transition on a fictional review record."""

import argparse
from contextlib import closing
import json
import sqlite3


TRANSITIONS = {
    ('draft', 'submit'): 'review',
    ('review', 'request_changes'): 'draft',
    ('review', 'approve'): 'approved',
}


def read(connection):
    state, version = connection.execute(
        'SELECT state, version FROM review_item WHERE id = ?', (1,),
    ).fetchone()
    return {'state': state, 'version': version}


def change(connection, expected, action):
    target = TRANSITIONS.get((expected['state'], action))
    if target is None:
        return 'ILLEGAL_TRANSITION'
    with connection:
        changed = connection.execute(
            'UPDATE review_item SET state = ?, version = version + 1 '
            'WHERE id = ? AND state = ? AND version = ?',
            (target, 1, expected['state'], expected['version']),
        ).rowcount
    return 'APPLIED' if changed == 1 else 'STALE_VERSION'


def run_example():
    with closing(sqlite3.connect(':memory:')) as connection:
        with connection:
            connection.execute(
                'CREATE TABLE review_item (id INTEGER PRIMARY KEY, '
                'state TEXT NOT NULL, version INTEGER NOT NULL)',
            )
            connection.execute('INSERT INTO review_item VALUES (?, ?, ?)', (1, 'draft', 0))

        def apply(action):
            outcome = change(connection, read(connection), action)
            if outcome != 'APPLIED':
                raise RuntimeError(f'fixture transition {action} failed: {outcome}')

        apply('submit')
        old_review = read(connection)
        apply('request_changes')
        apply('submit')
        current_review = read(connection)
        rejected = change(connection, old_review, 'approve')
        after_stale = read(connection)
        approved = change(connection, current_review, 'approve')
        illegal = change(connection, read(connection), 'request_changes')
        return {
            'old_review': old_review, 'current_review': current_review,
            'stale_approval': rejected, 'after_stale': after_stale,
            'current_approval': approved, 'terminal_change': illegal,
            'final': read(connection),
        }


if __name__ == '__main__':
    argparse.ArgumentParser(description=__doc__).parse_args()
    print(json.dumps(run_example(), indent=2))
