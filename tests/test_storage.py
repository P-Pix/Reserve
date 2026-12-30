"""Local configuration, readiness and secret-generation regression checks."""

import json
import os
from pathlib import Path
import sqlite3
import tempfile
import unittest
from unittest.mock import patch
from uuid import uuid4

from fastapi.testclient import TestClient
from scripts.init_env import create_env
from server.app import create_app
from server.bootstrap import check_passwords
from server.database import expected_history, postgres_settings
from server.import_sqlite import validate_row
from server.storage import Store, StorageUnavailable


class StorageTests(unittest.TestCase):
    def test_explicit_sqlite_overrides_environment(self):
        with patch.dict(os.environ, {"RESERVE_DATABASE_URL": "postgresql://invalid"}, clear = True):
            self.assertIsNone(postgres_settings(""))
            self.assertEqual(postgres_settings(), {"conninfo": "postgresql://invalid"})

    def test_split_connection_settings_and_secret_characters(self):
        env = {
            "RESERVE_PG_HOST": "db",
            "RESERVE_PG_PORT": "5433",
            "RESERVE_PG_DATABASE": "reserve",
            "RESERVE_PG_USER": "reserve_app",
            "RESERVE_PG_PASSWORD": "a:@/ # literal"
        }

        with patch.dict(os.environ, env, clear = True):
            self.assertEqual(postgres_settings(), {
                "host": "db", "port": 5433, "dbname": "reserve",
                "user": "reserve_app", "password": "a:@/ # literal"
            })

    def test_incomplete_or_conflicting_settings_fail(self):
        for env in (
            {"RESERVE_PG_HOST": "db"},
            {"RESERVE_PG_USER": "reserve_app"},
            {"RESERVE_PG_HOST": "db", "RESERVE_DATABASE_URL": "postgresql://invalid"},
            {"RESERVE_PG_HOST": "db", "RESERVE_PG_USER": "reserve_app",
             "RESERVE_PG_DATABASE": "reserve", "RESERVE_PG_PASSWORD": "secret", "RESERVE_PG_PORT": "70000"}
        ):
            with self.subTest(env = tuple(env)), patch.dict(os.environ, env, clear = True):
                with self.assertRaises(ValueError):
                    postgres_settings()

    def test_generate_secrets_without_overwrite(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / ".env"
            create_env(path)
            original = path.read_text()
            values = dict(line.split("=", 1) for line in original.splitlines())

            self.assertEqual(len(values), 3)
            self.assertEqual(len(set(values.values())), 3)
            self.assertTrue(all(len(value) == 64 for value in values.values()))
            self.assertEqual(path.stat().st_mode & 0o777, 0o600)

            with self.assertRaises(FileExistsError):
                create_env(path)

            self.assertEqual(path.read_text(), original)
            check_passwords(values["RESERVE_OWNER_PASSWORD"], values["RESERVE_APP_PASSWORD"])

    def test_password_policy(self):
        for pair in ((None, "b" * 32), ("a", "b" * 32), ("a" * 32, "a" * 32),
                     ("REPLACE_" + "a" * 32, "b" * 32)):
            with self.assertRaises(ValueError):
                check_passwords(*pair)

    def test_migrations_are_ordered_and_hashed(self):
        history = expected_history()
        self.assertEqual([version for version, _ in history], [1, 2])
        self.assertTrue(all(len(digest) == 64 for _, digest in history))

    def test_ready_and_database_failure_are_distinct_from_liveness(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "demo.sqlite3"
            store = Store(url = "", sqlite_path = path)

            with TestClient(create_app(store)) as client:
                self.assertEqual(client.get("/api/v1/ready").json(), {"status": "ready"})

                with sqlite3.connect(path) as conn:
                    conn.execute("DROP TABLE reserve_scenario_v1")

                for endpoint in ("/api/v1/ready", "/api/v1/scenarios"):
                    response = client.get(endpoint)
                    self.assertEqual(response.status_code, 503)
                    self.assertEqual(response.json(), {"detail": "Base de données indisponible"})
                    self.assertEqual(response.headers["cache-control"], "no-store")

                self.assertEqual(client.get("/api/v1/health").status_code, 200)
                store.initialize()
                self.assertEqual(client.get("/api/v1/ready").status_code, 200)

    def test_storage_transaction_rollback(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = Store(url = "", sqlite_path = Path(tmp) / "demo.sqlite3")
            store.initialize()

            with self.assertRaises(StorageUnavailable):
                with store.connection() as conn:
                    conn.execute("INSERT INTO reserve_scenario_v1 VALUES ('id', 'test', '{}', 'now')")
                    conn.execute("INSERT INTO reserve_scenario_v1 VALUES ('id', 'test', '{}', 'now')")

            self.assertEqual(store.list(), [])

    def test_validate_sqlite_import_metadata(self):
        example = json.loads(Path("examples/household.json").read_text())
        row = (str(uuid4()), example["name"], json.dumps(example), "2026-12-30T12:00:00+00:00")
        validate_row(row)

        for index, value in ((0, "bad-id"), (1, "bad-name"), (2, "{}"), (3, "2026-12-30T12:00:00")):
            modified = list(row)
            modified[index] = value

            with self.assertRaises(ValueError):
                validate_row(modified)
