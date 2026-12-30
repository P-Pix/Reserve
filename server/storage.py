"""Single-installation persistence. PostgreSQL is optional for local demo."""

from contextlib import contextmanager
import json
import os
from pathlib import Path
import sqlite3

SCHEMA = """
CREATE TABLE IF NOT EXISTS reserve_scenario_v1 (
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    payload TEXT NOT NULL,
    created_at TEXT NOT NULL
)
"""


class Store:
    def __init__(self, url=None, sqlite_path=None):
        self.url = url if url is not None else os.environ.get("RESERVE_DATABASE_URL")
        self.sqlite_path = Path(sqlite_path or os.environ.get("RESERVE_SQLITE_PATH", "data/reserve.sqlite3"))
        self.marker = "%s" if self.url else "?"

    @contextmanager
    def connection(self):
        if self.url:
            import psycopg
            conn = psycopg.connect(self.url, connect_timeout=5)
        else:
            self.sqlite_path.parent.mkdir(parents=True, exist_ok=True)
            conn = sqlite3.connect(self.sqlite_path, timeout=5)
        try:
            with conn:
                yield conn
        finally:
            conn.close()

    def initialize(self):
        with self.connection() as conn:
            conn.execute(SCHEMA)

    def save(self, scenario_id, name, payload, created_at):
        placeholders = ", ".join([self.marker] * 4)
        with self.connection() as conn:
            conn.execute(
                f"INSERT INTO reserve_scenario_v1 (id,name,payload,created_at) VALUES ({placeholders})",
                (scenario_id, name, json.dumps(payload, ensure_ascii=False), created_at),
            )

    def list(self):
        with self.connection() as conn:
            rows = conn.execute(
                "SELECT id,name,created_at FROM reserve_scenario_v1 ORDER BY created_at DESC, id LIMIT 100"
            ).fetchall()
        return [dict(id=r[0], name=r[1], created_at=r[2]) for r in rows]

    def get(self, scenario_id):
        with self.connection() as conn:
            row = conn.execute(
                f"SELECT payload FROM reserve_scenario_v1 WHERE id={self.marker}", (scenario_id,)
            ).fetchone()
        return json.loads(row[0]) if row else None

    def delete(self, scenario_id):
        with self.connection() as conn:
            cursor = conn.execute(
                f"DELETE FROM reserve_scenario_v1 WHERE id={self.marker}", (scenario_id,)
            )
            return cursor.rowcount > 0
