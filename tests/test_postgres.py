"""Opt-in PostgreSQL 17 integration tests. Dedicated disposable cluster ONLY.

Set RESERVE_TEST_POSTGRES=1 and RESERVE_TEST_ADMIN_URL. For dump/restore,
set RESERVE_TEST_PG_CONTAINER to a local Docker PostgreSQL service ID,
or install matching major-version pg_dump and pg_restore clients.
"""

from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import secrets
import shutil
import sqlite3
import subprocess
import tempfile
import unittest
from uuid import uuid4

from fastapi.testclient import TestClient
from server.app import create_app
from server.bootstrap import bootstrap
from server.database import connect_postgres, expected_history
from server.import_sqlite import import_scenarios
from server.migrate import migrate
from server.storage import Store, StorageUnavailable


@unittest.skipUnless(os.environ.get("RESERVE_TEST_POSTGRES") == "1", "PostgreSQL integration opt-in required")
class PostgreSQLTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import psycopg
        from psycopg import sql
        from psycopg.conninfo import make_conninfo

        cls.psycopg = psycopg
        cls.sql = sql
        cls.make_conninfo = staticmethod(make_conninfo)
        cls.admin_url = os.environ["RESERVE_TEST_ADMIN_URL"]
        cls.owner_password = secrets.token_hex(32)
        cls.runtime_password = secrets.token_hex(32)
        cls.databases = []
        cls.example = json.loads(Path("examples/household.json").read_text())
        cls.created_at = "2026-12-30T12:00:00+00:00"

        with psycopg.connect(cls.admin_url, autocommit = True) as conn:
            if not 170000 <= conn.info.server_version < 180000:
                raise RuntimeError("Tests require PostgreSQL major version 17")

            if conn.execute("SELECT 1 FROM pg_roles WHERE rolname IN ('reserve_owner', 'reserve_app')").fetchone():
                raise RuntimeError("Use a disposable cluster without pre-existing Reserve roles")

        cls.addClassCleanup(cls.cleanup_cluster)

    @classmethod
    def cleanup_cluster(cls):
        with cls.psycopg.connect(cls.admin_url, autocommit = True) as conn:
            for database in cls.databases:
                conn.execute(cls.sql.SQL("DROP DATABASE {} WITH (FORCE)").format(cls.sql.Identifier(database)))

            conn.execute("DROP ROLE IF EXISTS reserve_app")
            conn.execute("DROP ROLE IF EXISTS reserve_owner")

    def new_database(self):
        name = "reserve_test_" + uuid4().hex[:16]

        with self.psycopg.connect(self.admin_url, autocommit = True) as conn:
            conn.execute(self.sql.SQL("CREATE DATABASE {} TEMPLATE template0").format(self.sql.Identifier(name)))

        self.databases.append(name)
        return name

    def settings(self, database, role = None):
        options = {"dbname": database}

        if role:
            options.update(user = role, password = self.owner_password if role == "reserve_owner" else self.runtime_password)

        return {"conninfo": self.make_conninfo(self.admin_url, **options)}

    def provision(self, database, restore = False):
        bootstrap(self.settings(database), self.owner_password, self.runtime_password, restore)

    def store(self, database):
        return Store(url = self.settings(database, "reserve_app")["conninfo"])

    def sample(self):
        return (str(uuid4()), self.example["name"], json.dumps(self.example, ensure_ascii = False), self.created_at)

    def insert_legacy(self, database, row):
        with connect_postgres(self.settings(database)) as conn:
            conn.execute("""
                CREATE TABLE public.reserve_scenario_v1 (
                    id TEXT PRIMARY KEY, name TEXT NOT NULL, payload TEXT NOT NULL, created_at TEXT NOT NULL
                )
            """)
            conn.execute("INSERT INTO public.reserve_scenario_v1 VALUES (%s, %s, %s, %s)", row)

    def test_fresh_migrations_api_concurrency_and_permissions(self):
        database = self.new_database()
        self.provision(database)
        store = self.store(database)
        owner = self.settings(database, "reserve_owner")

        with self.assertRaises(StorageUnavailable):
            store.initialize()

        # Two migrators must serialize on the same ledger.
        with ThreadPoolExecutor(max_workers = 2) as pool:
            self.assertEqual(sorted(pool.map(migrate, [owner, owner])), [0, 2])

        store.initialize()
        self.assertEqual(migrate(owner), 0)

        with TestClient(create_app(store)) as client:
            self.assertEqual(client.get("/api/v1/ready").status_code, 200)
            response = client.post("/api/v1/scenarios", json = self.example)
            self.assertEqual(response.status_code, 201)
            identifier = response.json()["id"]
            self.assertEqual(client.get("/api/v1/scenarios/" + identifier).json(), self.example)
            self.assertEqual(client.post("/api/v1/plan", json = self.example).json()["total_cost_cents"], 1950)
            self.assertEqual(client.delete("/api/v1/scenarios/" + identifier).status_code, 204)
            self.assertEqual(client.get("/api/v1/scenarios/" + identifier).status_code, 404)

        rows = [self.sample() for _ in range(12)]

        def save(row):
            store.save(row[0], row[1], self.example, row[3])

        with ThreadPoolExecutor(max_workers = 4) as pool:
            list(pool.map(save, rows))

        self.assertEqual({row["id"] for row in store.list()}, {row[0] for row in rows})
        runtime = self.settings(database, "reserve_app")

        for statement in (
            "CREATE TABLE reserve.unauthorized (id integer)",
            "CREATE TABLE public.unauthorized (id integer)",
            "CREATE TEMP TABLE unauthorized (id integer)",
            "UPDATE reserve.reserve_scenario_v1 SET name = 'x'",
            "TRUNCATE reserve.reserve_scenario_v1",
            "DELETE FROM reserve.schema_migrations",
            "SET ROLE reserve_owner"
        ):
            with self.subTest(statement = statement), self.assertRaises(self.psycopg.errors.InsufficientPrivilege):
                with connect_postgres(runtime) as conn:
                    conn.execute(statement)

        with self.assertRaises(StorageUnavailable):
            with store.connection() as conn:
                conn.execute("INSERT INTO reserve.reserve_scenario_v1 VALUES (%s, %s, %s, %s)", self.sample())
                conn.execute("INSERT INTO reserve.reserve_scenario_v1 VALUES (%s, %s, %s, %s)", rows[0])

        self.assertEqual(len(store.list()), 12)

    def test_legacy_migration_preserves_exact_payload_and_metadata(self):
        database = self.new_database()
        row = self.sample()
        self.insert_legacy(database, row)
        self.provision(database)
        self.assertEqual(migrate(self.settings(database, "reserve_owner")), 2)

        with connect_postgres(self.settings(database)) as conn:
            self.assertIsNone(conn.execute("SELECT to_regclass('public.reserve_scenario_v1')").fetchone()[0])
            self.assertEqual(conn.execute("SELECT * FROM reserve.reserve_scenario_v1").fetchone(), row)
            self.assertEqual(conn.execute("SELECT version, sha256 FROM reserve.schema_migrations ORDER BY version").fetchall(), expected_history())

        self.assertEqual(self.store(database).get(row[0]), self.example)

    def test_failed_migration_rolls_back_and_history_tamper_is_rejected(self):
        database = self.new_database()
        row = self.sample()
        self.insert_legacy(database, (row[0], row[1], "invalid JSON", row[3]))
        self.provision(database)
        owner = self.settings(database, "reserve_owner")

        with self.assertRaises(self.psycopg.Error):
            migrate(owner)

        with connect_postgres(self.settings(database)) as conn:
            self.assertIsNone(conn.execute("SELECT to_regclass('reserve.schema_migrations')").fetchone()[0])
            self.assertIsNone(conn.execute("SELECT to_regclass('reserve.reserve_scenario_v1')").fetchone()[0])
            self.assertEqual(conn.execute("SELECT payload FROM public.reserve_scenario_v1").fetchone()[0], "invalid JSON")
            conn.execute("UPDATE public.reserve_scenario_v1 SET payload = %s", (row[2],))

        self.assertEqual(migrate(owner), 2)

        with connect_postgres(owner) as conn:
            conn.execute("UPDATE reserve.schema_migrations SET sha256 = repeat('0', 64) WHERE version = 1")

        with self.assertRaises(RuntimeError):
            migrate(owner)

        with self.assertRaises(StorageUnavailable):
            self.store(database).initialize()

    def test_sqlite_import_idempotence_and_conflict_rollback(self):
        database = self.new_database()
        self.provision(database)
        migrate(self.settings(database, "reserve_owner"))
        store = self.store(database)
        runtime = self.settings(database, "reserve_app")

        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "legacy.sqlite3"
            sqlite = Store(url = "", sqlite_path = path)
            sqlite.initialize()
            row = self.sample()
            sqlite.save(row[0], row[1], self.example, row[3])
            source_hash = path.read_bytes()
            self.assertEqual(import_scenarios(path, runtime), (1, 0))
            self.assertEqual(import_scenarios(path, runtime), (0, 1))
            self.assertEqual(path.read_bytes(), source_hash)
            self.assertEqual(store.get(row[0]), self.example)
            self.assertEqual(len(store.list()), 1)

            # Insert before the conflicting UUID in sort order, then prove rollback.
            new_id = "00000000-0000-4000-8000-000000000000"
            with sqlite3.connect(path) as conn:
                conn.execute("INSERT INTO reserve_scenario_v1 VALUES (?, ?, ?, ?)", (new_id, row[1], row[2], row[3]))
                conn.execute("UPDATE reserve_scenario_v1 SET created_at = ? WHERE id = ?", ("2026-12-31T12:00:00+00:00", row[0]))

            with self.assertRaises(RuntimeError):
                import_scenarios(path, runtime)

            self.assertIsNone(store.get(new_id))
            self.assertEqual(len(store.list()), 1)

    def pg_tool(self, name, database, arguments, input_data = None):
        container = os.environ.get("RESERVE_TEST_PG_CONTAINER")

        if container:
            from psycopg.conninfo import conninfo_to_dict
            admin = conninfo_to_dict(self.admin_url)["user"]
            command = ["docker", "exec", "-i", container, name, "-U", admin, "-d", database, *arguments]
        else:
            if not shutil.which(name):
                self.skipTest(f"{name} unavailable")
            command = [name, "--no-password", "--dbname", database, *arguments]

        from psycopg.conninfo import conninfo_to_dict
        env = os.environ.copy()
        options = conninfo_to_dict(self.settings(database)["conninfo"])

        for key in ("host", "port", "user", "password", "sslmode"):
            if key in options:
                env["PG" + key.upper()] = options[key]
        result = subprocess.run(command, input = input_data, capture_output = True, env = env, timeout = 60)

        if result.returncode:
            self.fail(f"{name} failed with code {result.returncode}; inspect test DB locally")

        return result.stdout

    def test_dump_restore_into_distinct_database(self):
        source = self.new_database()
        target = self.new_database()
        self.provision(source)
        migrate(self.settings(source, "reserve_owner"))
        row = self.sample()
        self.store(source).save(row[0], row[1], self.example, row[3])
        self.provision(target, restore = True)
        dump = self.pg_tool("pg_dump", source, ["--format=custom", "--schema=reserve"])
        self.assertTrue(dump.startswith(b"PGDMP"))
        self.pg_tool("pg_restore", target, ["--exit-on-error", "--single-transaction"], dump)
        self.assertEqual(migrate(self.settings(target, "reserve_owner")), 0)
        restored = self.store(target)
        restored.initialize()
        self.assertEqual(restored.get(row[0]), self.example)

        for table in ("reserve_scenario_v1", "schema_migrations"):
            with connect_postgres(self.settings(source)) as left, connect_postgres(self.settings(target)) as right:
                statement = f"SELECT * FROM reserve.{table} ORDER BY 1"
                self.assertEqual(left.execute(statement).fetchall(), right.execute(statement).fetchall())

        self.assertTrue(restored.delete(row[0]))
        self.assertEqual(self.store(source).get(row[0]), self.example)
