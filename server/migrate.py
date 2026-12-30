"""Apply immutable PostgreSQL migrations as reserve_owner, not the web role."""

from .database import (
    OWNER_ROLE, RUNTIME_ROLE, SCHEMA_LOCK,
    check_scenario_table, connect_postgres, migration_files, postgres_settings
)


def migrate(settings):
    with connect_postgres(settings) as conn:
        role = conn.execute("SELECT current_user").fetchone()[0]

        if role != OWNER_ROLE:
            raise RuntimeError("Migrations require reserve_owner")

        conn.execute("SET LOCAL statement_timeout = '60s'")
        conn.execute("SELECT pg_advisory_xact_lock(%s)", (SCHEMA_LOCK,))

        ledger = conn.execute("SELECT to_regclass('reserve.schema_migrations')").fetchone()[0]

        if ledger is None:
            conn.execute("""
                CREATE TABLE reserve.schema_migrations (
                    version integer PRIMARY KEY CHECK (version > 0),
                    sha256 text NOT NULL CHECK (length(sha256) = 64),
                    applied_at timestamptz NOT NULL DEFAULT now()
                )
            """)

        history = conn.execute(
            "SELECT version, sha256 FROM reserve.schema_migrations ORDER BY version"
        ).fetchall()
        migrations = migration_files()
        expected = [(version, digest) for version, digest, _ in migrations]

        if history != expected[:len(history)]:
            raise RuntimeError("Unknown, modified or non-contiguous migration history")

        for version, digest, statement in migrations[len(history):]:
            conn.execute(statement)
            conn.execute(
                "INSERT INTO reserve.schema_migrations (version, sha256) VALUES (%s, %s)",
                (version, digest)
            )

        check_scenario_table(conn)

        # Explicit grants: future tables do not automatically become writable.
        conn.execute("REVOKE ALL ON reserve.schema_migrations FROM PUBLIC, reserve_app")
        conn.execute("REVOKE ALL ON reserve.reserve_scenario_v1 FROM PUBLIC, reserve_app")
        conn.execute("GRANT SELECT ON reserve.schema_migrations TO reserve_app")
        conn.execute("GRANT SELECT, INSERT, DELETE ON reserve.reserve_scenario_v1 TO reserve_app")
        return len(migrations) - len(history)


def main():
    try:
        settings = postgres_settings()

        if not settings:
            raise RuntimeError("PostgreSQL configuration required")

        count = migrate(settings)
    except Exception as error:
        # Do not log DSNs, statements or potentially sensitive payloads.
        print(f"Migration failed ({type(error).__name__}); inspect the database locally.")
        return 1

    print(f"Migration complete: {count} new version(s).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
