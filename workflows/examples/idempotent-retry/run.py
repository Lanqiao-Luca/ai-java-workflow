"""Recover a committed response and distinguish a rolled-back attempt."""

import argparse
from contextlib import closing
import json
import sqlite3
import tempfile
from pathlib import Path


class KeyConflict(Exception):
    pass


class InterruptedWrite(Exception):
    pass


def submit(connection, key, title, *, interrupt=False, lose_response=False):
    with connection:
        connection.execute('BEGIN IMMEDIATE')
        saved = connection.execute(
            'SELECT title, entry_id FROM request_receipt WHERE request_key = ?', (key,),
        ).fetchone()
        if saved is not None:
            if saved[0] != title:
                raise KeyConflict('request key was already used for a different title')
            return {'entry_id': saved[1], 'replayed': True}

        entry_id = connection.execute(
            'INSERT INTO reading_entry (title) VALUES (?)', (title,),
        ).lastrowid
        if interrupt:
            raise InterruptedWrite('fixture failure before saving the receipt')
        connection.execute(
            'INSERT INTO request_receipt VALUES (?, ?, ?)', (key, title, entry_id),
        )

    if lose_response:
        raise TimeoutError('fixture response lost after commit')
    return {'entry_id': entry_id, 'replayed': False}


def initialize(path):
    with closing(sqlite3.connect(path)) as connection:
        connection.executescript(
            'CREATE TABLE reading_entry (id INTEGER PRIMARY KEY, title TEXT NOT NULL);'
            'CREATE TABLE request_receipt (request_key TEXT PRIMARY KEY, '
            'title TEXT NOT NULL, entry_id INTEGER NOT NULL);'
        )
        try:
            submit(connection, 'request-a', 'Field Notes', lose_response=True)
        except TimeoutError:
            return
        raise RuntimeError('fixture failed to lose the first response')


def retry(path):
    with closing(sqlite3.connect(path)) as connection:
        replay = submit(connection, 'request-a', 'Field Notes')
        rows_after_replay = connection.execute('SELECT COUNT(*) FROM reading_entry').fetchone()[0]

        try:
            submit(connection, 'request-a', 'Another Title')
        except KeyConflict:
            different_title = 'KEY_CONFLICT'
        else:
            raise RuntimeError('fixture accepted a changed payload for an existing key')

        try:
            submit(connection, 'request-b', 'Night Sky', interrupt=True)
        except InterruptedWrite:
            rows_after_rollback = connection.execute('SELECT COUNT(*) FROM reading_entry').fetchone()[0]
            receipts_after_rollback = connection.execute('SELECT COUNT(*) FROM request_receipt').fetchone()[0]
        else:
            raise RuntimeError('fixture failed to interrupt the second write')
        retried = submit(connection, 'request-b', 'Night Sky')
        rows = connection.execute('SELECT id, title FROM reading_entry ORDER BY id').fetchall()
        return {
            'recovered': replay, 'rows_after_replay': rows_after_replay,
            'different_title': different_title, 'rows_after_rollback': rows_after_rollback,
            'receipts_after_rollback': receipts_after_rollback, 'retry_after_rollback': retried,
            'final_entries': rows,
        }


def run_example():
    with tempfile.TemporaryDirectory(prefix='idempotent-retry-') as directory:
        path = Path(directory) / 'reading.sqlite3'
        initialize(path)
        return retry(path)


if __name__ == '__main__':
    argparse.ArgumentParser(description=__doc__).parse_args()
    print(json.dumps(run_example(), indent=2))
