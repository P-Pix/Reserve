"""Local SQLite demonstration and migrated, restricted PostgreSQL storage."""

from contextlib import contextmanager
import json
import os
from pathlib import Path
import sqlite3

from .database import check_runtime_schema, connect_postgres, postgres_settings

SQLITE_SCHEMA = """
CREATE TABLE IF NOT EXISTS reserve_scenario_v1 (
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    payload TEXT NOT NULL,
    created_at TEXT NOT NULL
)
"""


class StorageUnavailable(RuntimeError):
    """A database error safe to report without a DSN or SQL payload."""


class Store:
    def __init__(self, url = None, sqlite_path = None):
        self.settings = postgres_settings(url)
        self.sqlite_path = Path(
            sqlite_path or os.environ.get("RESERVE_SQLITE_PATH", "data/reserve.sqlite3")
        )
        self.marker = "%s" if self.settings else "?"
        self.table = "reserve.reserve_scenario_v1" if self.settings else "reserve_scenario_v1"

    @contextmanager
    def connection(self):
        if self.settings:
            try:
                import psycopg
            except ImportError:
                raise StorageUnavailable("PostgreSQL driver unavailable") from None

            try:
                with connect_postgres(self.settings) as conn:
                    yield conn
            except psycopg.Error:
                raise StorageUnavailable("Database operation failed") from None
        else:
            try:
                self.sqlite_path.parent.mkdir(parents = True, exist_ok = True)
                conn = sqlite3.connect(self.sqlite_path, timeout = 5)

                try:
                    with conn:
                        yield conn
                finally:
                    conn.close()
            except (sqlite3.Error, OSError):
                raise StorageUnavailable("Database operation failed") from None

    def initialize(self):
        if self.settings:
            # Runtime credentials must never create or migrate database objects.
            self.check_ready()
            return

        with self.connection() as conn:
            conn.execute(SQLITE_SCHEMA)

    def check_ready(self):
        with self.connection() as conn:
            if self.settings:
                try:
                    check_runtime_schema(conn)
                except RuntimeError:
                    raise StorageUnavailable("Database schema or role not ready") from None
            else:
                conn.execute(f"SELECT id, name, payload, created_at FROM {self.table} LIMIT 0")

    def save(self, scenario_id, name, payload, created_at):
        placeholders = ", ".join([self.marker] * 4)

        with self.connection() as conn:
            conn.execute(
                f"INSERT INTO {self.table} (id, name, payload, created_at) VALUES ({placeholders})",
                (scenario_id, name, json.dumps(payload, ensure_ascii = False), created_at)
            )

    def list(self):
        with self.connection() as conn:
            rows = conn.execute(
                f"SELECT id, name, created_at FROM {self.table} ORDER BY created_at DESC, id LIMIT 100"
            ).fetchall()

        return [dict(id = row[0], name = row[1], created_at = row[2]) for row in rows]

    def get(self, scenario_id):
        with self.connection() as conn:
            row = conn.execute(
                f"SELECT payload FROM {self.table} WHERE id = {self.marker}",
                (scenario_id,)
            ).fetchone()

        if row is None:
            return None

        try:
            return json.loads(row[0])
        except (ValueError, TypeError):
            raise StorageUnavailable("Invalid stored scenario") from None

    def delete(self, scenario_id):
        with self.connection() as conn:
            cursor = conn.execute(
                f"DELETE FROM {self.table} WHERE id = {self.marker}",
                (scenario_id,)
            )

            return cursor.rowcount > 0
