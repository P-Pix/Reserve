"""PostgreSQL connection configuration; never print connection credentials."""

import os
from pathlib import Path
import hashlib

OWNER_ROLE = "reserve_owner"
RUNTIME_ROLE = "reserve_app"
SCHEMA_LOCK = 74042601
MIGRATION_PATH = Path(__file__).with_name("migrations")


def postgres_settings(url = None):
    if url is not None:
        return {"conninfo": url} if url else None

    url = os.environ.get("RESERVE_DATABASE_URL")
    host = os.environ.get("RESERVE_PG_HOST")

    if url and host:
        raise ValueError("Choose one PostgreSQL configuration method")

    if url:
        return {"conninfo": url}

    if not host:
        if any(os.environ.get("RESERVE_PG_" + key) for key in ("USER", "DATABASE", "PASSWORD", "PORT")):
            raise ValueError("Incomplete PostgreSQL configuration: missing host")
        return None

    settings = {"host": host}

    for env_key, key in [("DATABASE", "dbname"), ("USER", "user"), ("PASSWORD", "password")]:
        value = os.environ.get("RESERVE_PG_" + env_key)

        if not value:
            raise ValueError("Missing PostgreSQL setting: RESERVE_PG_" + env_key)

        settings[key] = value

    port = os.environ.get("RESERVE_PG_PORT", "5432")

    if not port.isdecimal() or not 1 <= int(port) <= 65535:
        raise ValueError("Invalid RESERVE_PG_PORT")

    settings["port"] = int(port)
    return settings


def connect_postgres(settings):
    import psycopg

    return psycopg.connect(
        **settings,
        connect_timeout = 5,
        options = "-c search_path=pg_catalog -c statement_timeout=10000 -c lock_timeout=5000"
    )


def migration_files():
    migrations = []

    for path in sorted(MIGRATION_PATH.glob("*.sql")):
        version = int(path.name.split("_", 1)[0])
        data = path.read_bytes()
        migrations.append((version, hashlib.sha256(data).hexdigest(), data.decode("utf-8")))

    if not migrations or [row[0] for row in migrations] != list(range(1, len(migrations) + 1)):
        raise RuntimeError("Invalid migration sequence")

    return migrations


def expected_history():
    return [(version, digest) for version, digest, _ in migration_files()]


def check_scenario_table(conn):
    columns = conn.execute("""
        SELECT attname::text, format_type(atttypid, atttypmod), attnotnull
        FROM pg_attribute
        WHERE attrelid = to_regclass('reserve.reserve_scenario_v1')
          AND attnum > 0 AND NOT attisdropped
        ORDER BY attnum
    """).fetchall()
    expected = [(name, "text", True) for name in ("id", "name", "payload", "created_at")]
    constraints = conn.execute("""
        SELECT pg_get_constraintdef(oid) FROM pg_constraint
        WHERE conrelid = to_regclass('reserve.reserve_scenario_v1') ORDER BY conname
    """).fetchall()

    if columns != expected or constraints != [("PRIMARY KEY (id)",)]:
        raise RuntimeError("Unexpected scenario table definition")


def check_runtime_schema(conn):
    role, can_create, can_create_public, can_create_db, can_temp, elevated = conn.execute("""
        SELECT current_user,
               has_schema_privilege(current_user, 'reserve', 'CREATE'),
               has_schema_privilege(current_user, 'public', 'CREATE'),
               has_database_privilege(current_user, current_database(), 'CREATE'),
               has_database_privilege(current_user, current_database(), 'TEMP'),
               rolsuper OR rolcreatedb OR rolcreaterole OR rolreplication OR rolbypassrls
        FROM pg_roles WHERE rolname = current_user
    """).fetchone()

    if role != RUNTIME_ROLE or any((can_create, can_create_public, can_create_db, can_temp, elevated)):
        raise RuntimeError("Use the restricted reserve_app database role")

    history = conn.execute(
        "SELECT version, sha256 FROM reserve.schema_migrations ORDER BY version"
    ).fetchall()

    if history != expected_history():
        raise RuntimeError("Database migrations do not match this application version")

    check_scenario_table(conn)
    conn.execute("SELECT id, name, payload, created_at FROM reserve.reserve_scenario_v1 LIMIT 0")

    privileges = conn.execute("""
        SELECT has_table_privilege(current_user, 'reserve.reserve_scenario_v1', 'INSERT'),
               has_table_privilege(current_user, 'reserve.reserve_scenario_v1', 'DELETE'),
               has_table_privilege(current_user, 'reserve.reserve_scenario_v1', 'UPDATE'),
               has_table_privilege(current_user, 'reserve.reserve_scenario_v1', 'TRUNCATE'),
               has_table_privilege(current_user, 'reserve.schema_migrations', 'TRUNCATE'),
               has_table_privilege(current_user, 'reserve.schema_migrations', 'INSERT'),
               has_table_privilege(current_user, 'reserve.schema_migrations', 'UPDATE'),
               has_table_privilege(current_user, 'reserve.schema_migrations', 'DELETE')
    """).fetchone()

    if privileges != (True, True, False, False, False, False, False, False):
        raise RuntimeError("Unexpected runtime privileges")
