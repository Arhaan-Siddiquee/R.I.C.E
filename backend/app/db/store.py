import hashlib
import json
import os
import sqlite3
from contextlib import contextmanager
from datetime import UTC, datetime
from pathlib import Path

from .postgres import postgres


def now():
    return datetime.now(UTC).isoformat(timespec="seconds")


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


@contextmanager
def db(write=False):
    if url := os.getenv("DATABASE_URL"):
        with postgres(url, write) as conn:
            yield conn
        return
    if os.getenv("RENDER") == "true":
        raise RuntimeError("DATABASE_URL is required on ephemeral Render hosts")
    path = Path(os.getenv("RICE_DB", "data/rice.sqlite"))
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path, timeout=15)
    conn.row_factory = sqlite3.Row
    try:
        conn.execute("pragma foreign_keys=on")
        if write:
            conn.execute("begin immediate")
        yield conn
        conn.commit()
    finally:
        conn.close()


def allrows(c, sql, *args):
    return [dict(r) for r in c.execute(sql, args)]


def audit(c, actor, event, target, details=None):
    last = c.execute("select hash from audit order by id desc limit 1").fetchone()
    prev = last[0] if last else ""
    fields = [
        now(),
        actor,
        event,
        str(target),
        json.dumps(details, sort_keys=True, ensure_ascii=False),
        prev,
    ]
    c.execute(
        "insert into audit(at,actor,event,target,details,previous,hash) values(?,?,?,?,?,?,?)",
        [*fields, digest(json.dumps(fields).encode())],
    )


def init():
    if url := os.getenv("DATABASE_URL"):
        with postgres(url, True) as c:
            c.init()
        return
    with db() as c:
        c.execute("pragma journal_mode=wal")
        c.executescript(Path(__file__).with_name("schema.sql").read_text())
