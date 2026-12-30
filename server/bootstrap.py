"""Explicit administrator step for a dedicated Reserve PostgreSQL database."""

import argparse
import os

from .database import (
    OWNER_ROLE, RUNTIME_ROLE, SCHEMA_LOCK,
    connect_postgres, postgres_settings
)


def check_passwords(owner_password, runtime_password):
    for value in (owner_password, runtime_password):
        if not value or len(value) < 32 or value.startswith("REPLACE_"):
            raise ValueError("Generate independent role passwords of at least 32 characters")

    if owner_password == runtime_password:
        raise ValueError("Migration and runtime passwords must be different")


def ensure_role(conn, name, password):
    from psycopg import sql

    role = conn.execute("""
        SELECT oid, rolsuper, rolcreaterole, rolcreatedb, rolreplication,
               rolbypassrls, rolcanlogin
        FROM pg_roles WHERE rolname = %s
    """, (name,)).fetchone()

    if role:
        if any(role[1:6]) or not role[6]:
            raise RuntimeError("Existing application role has unexpected attributes")

        membership = conn.execute(
            "SELECT 1 FROM pg_auth_members WHERE member = %s OR roleid = %s LIMIT 1",
            (role[0], role[0])
        ).fetchone()

        if membership:
            raise RuntimeError("Existing application role has unexpected memberships")

        command = sql.SQL("ALTER ROLE {} PASSWORD {}").format(
            sql.Identifier(name), sql.Literal(password)
        )
    else:
        command = sql.SQL("""
            CREATE ROLE {} LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE
            NOREPLICATION NOBYPASSRLS PASSWORD {}
        """).format(sql.Identifier(name), sql.Literal(password))

    conn.execute(command)


def bootstrap(settings, owner_password, runtime_password, prepare_restore = False):
    from psycopg import sql

    check_passwords(owner_password, runtime_password)

    # The operator explicitly confirms that both roles and database are dedicated.
    with connect_postgres(settings) as conn:
        conn.execute("SELECT pg_advisory_xact_lock(%s)", (SCHEMA_LOCK,))
        database, administrator = conn.execute("SELECT current_database(), current_user").fetchone()

        if administrator in (OWNER_ROLE, RUNTIME_ROLE):
            raise RuntimeError("Bootstrap requires a separate administrator")

        schema = conn.execute("""
            SELECT pg_get_userbyid(nspowner) FROM pg_namespace WHERE nspname = 'reserve'
        """).fetchone()
        legacy = conn.execute("SELECT to_regclass('public.reserve_scenario_v1')").fetchone()[0]

        if prepare_restore and (schema is not None or legacy is not None):
            raise RuntimeError("Restore target must not contain Reserve objects")

        if schema is not None and schema[0] != OWNER_ROLE:
            raise RuntimeError("Existing reserve schema has unexpected owner")

        if legacy is not None and schema is not None:
            target = conn.execute("SELECT to_regclass('reserve.reserve_scenario_v1')").fetchone()[0]

            if target is not None:
                raise RuntimeError("Both legacy and migrated tables exist")

        ensure_role(conn, OWNER_ROLE, owner_password)
        ensure_role(conn, RUNTIME_ROLE, runtime_password)

        conn.execute(sql.SQL("REVOKE ALL ON DATABASE {} FROM PUBLIC").format(sql.Identifier(database)))
        conn.execute(sql.SQL("GRANT CONNECT ON DATABASE {} TO reserve_owner, reserve_app").format(sql.Identifier(database)))
        conn.execute("REVOKE ALL ON SCHEMA public FROM PUBLIC")
        conn.execute("REVOKE ALL ON SCHEMA public FROM reserve_app")
        conn.execute("GRANT USAGE ON SCHEMA public TO reserve_owner")

        if prepare_restore:
            return

        if schema is None:
            conn.execute("CREATE SCHEMA reserve AUTHORIZATION reserve_owner")

        conn.execute("REVOKE ALL ON SCHEMA reserve FROM PUBLIC, reserve_app")
        conn.execute("GRANT USAGE ON SCHEMA reserve TO reserve_app")

        if legacy is not None:
            conn.execute("ALTER TABLE public.reserve_scenario_v1 OWNER TO reserve_owner")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prepare-restore", action="store_true", help="Create roles, not schema, for an empty restore target")
    args = parser.parse_args()

    try:
        if os.environ.get("RESERVE_BOOTSTRAP_CONFIRM") != "dedicated-instance":
            raise ValueError("Explicit dedicated-instance confirmation required")

        settings = postgres_settings()

        if not settings:
            raise ValueError("PostgreSQL configuration required")

        owner_password = os.environ.get("RESERVE_OWNER_PASSWORD")
        runtime_password = os.environ.get("RESERVE_APP_PASSWORD")
        admin_password = os.environ.get("RESERVE_PG_PASSWORD")

        if admin_password and admin_password in (owner_password, runtime_password):
            raise ValueError("Administrator password must be independent")

        bootstrap(settings, owner_password, runtime_password, args.prepare_restore)
    except Exception as error:
        print(f"Bootstrap failed ({type(error).__name__}); inspect configuration locally.")
        return 1

    print("Dedicated database roles prepared.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
