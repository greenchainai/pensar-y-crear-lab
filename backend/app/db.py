"""SQL paramétrico. PostgreSQL en Compose; SQLite únicamente para pruebas aisladas."""
from contextlib import contextmanager
import os
import sqlite3
from datetime import datetime, timezone
from uuid import uuid4
import json

def now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="microseconds")

def uid() -> str:
    return str(uuid4())

def dump(value) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False)

def parse(value):
    return json.loads(value) if value is not None else None

class DB:
    def __init__(self, conn, sqlite):
        self.conn = conn
        self.sqlite = sqlite
    def execute(self, sql, params=()):
        return self.conn.execute(sql if self.sqlite else sql.replace("?", "%s"), params)
    def one(self, sql, params=()):
        row = self.execute(sql, params).fetchone()
        return dict(row) if row is not None else None
    def all(self, sql, params=()):
        return [dict(row) for row in self.execute(sql, params).fetchall()]

@contextmanager
def tx():
    test_path = os.environ.get("LAB_TEST_SQLITE")
    if test_path:
        conn = sqlite3.connect(test_path, timeout=30)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys=ON")
        conn.execute("PRAGMA busy_timeout=30000")
    else:
        import psycopg
        from psycopg.rows import dict_row
        conn = psycopg.connect(host=os.environ.get("DB_HOST", "db"), port=int(os.environ.get("DB_PORT", "5432")),
            dbname=os.environ.get("DB_NAME", "lab"), user=os.environ.get("DB_USER", "lab"),
            password=os.environ["DB_PASSWORD"], connect_timeout=5, row_factory=dict_row)
    try:
        yield DB(conn, bool(test_path))
        conn.commit()
    except BaseException:
        conn.rollback()
        raise
    finally:
        conn.close()

def audit(db, project_id, actor, event, target_id=None, details=None):
    db.execute("INSERT INTO audit_events VALUES (?,?,?,?,?,?,?)", (uid(),project_id,actor,event,target_id,dump(details or {}),now()))
