"""PostgreSQL connections and parameter binding for the shared SQL statements."""

import re
from contextlib import contextmanager
from pathlib import Path

import psycopg


def row_factory(cursor):
    # sqlite3.Row supports dict(row), integer indexing and tuple iteration.
    fields = {col.name: i for i, col in enumerate(cursor.description or ())}

    class Row(tuple):
        def keys(self):
            return fields.keys()

        def __getitem__(self, key):
            return super().__getitem__(fields[key] if isinstance(key, str) else key)

    return Row


def bind(statement, params):
    # All SQL templates are application constants. Values stay in driver parameters.
    if isinstance(params, dict):
        return re.sub(r"(?<!:):([a-z_]+)", r"%(\1)s", statement)
    return statement.replace("?", "%s")


class Postgres:
    def __init__(self, conn):
        self.conn = conn

    def execute(self, statement, params=()):
        return self.conn.execute(bind(statement, params), params)

    def executemany(self, statement, rows):
        with self.conn.cursor() as cursor:
            cursor.executemany(bind(statement, ()), rows)

    def init(self):
        self.conn.execute(Path(__file__).with_name("postgres.sql").read_text())


@contextmanager
def postgres(url, write):
    with psycopg.connect(
        url, row_factory=row_factory, connect_timeout=15, prepare_threshold=None
    ) as conn:
        if write:
            # Preserve SQLite's single-writer semantics across overlapping deploys.
            conn.execute("select pg_advisory_xact_lock(1380533061)")
        yield Postgres(conn)
