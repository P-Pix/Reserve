"""Import validated local SQLite scenarios into a migrated PostgreSQL instance."""

import argparse
from datetime import datetime
import json
from pathlib import Path
import sqlite3
from uuid import UUID

from .database import check_runtime_schema, connect_postgres, postgres_settings
from .models import Scenario


def validate_row(row):
    identifier, name, payload, created_at = row

    if str(UUID(identifier)) != identifier:
        raise ValueError("Invalid scenario identifier")

    scenario = Scenario.model_validate(json.loads(payload))

    if scenario.name != name or datetime.fromisoformat(created_at).utcoffset() is None:
        raise ValueError("Invalid scenario metadata")


def import_scenarios(source, settings):
    uri = Path(source).resolve().as_uri() + "?mode=ro"
    sqlite = sqlite3.connect(uri, uri = True)
    imported = 0
    identical = 0

    try:
        # Read from one consistent snapshot; no modifications to the source file.
        sqlite.execute("BEGIN")
        rows = sqlite.execute("SELECT id, name, payload, created_at FROM reserve_scenario_v1 ORDER BY id")

        with connect_postgres(settings) as conn:
            check_runtime_schema(conn)

            for row in rows:
                validate_row(row)
                cursor = conn.execute("""
                    INSERT INTO reserve.reserve_scenario_v1 (id, name, payload, created_at)
                    VALUES (%s, %s, %s, %s)
                    ON CONFLICT (id) DO NOTHING
                """, row)

                if cursor.rowcount == 1:
                    imported += 1
                    continue

                existing = conn.execute("""
                    SELECT id, name, payload, created_at FROM reserve.reserve_scenario_v1 WHERE id = %s
                """, (row[0],)).fetchone()

                if existing != row:
                    raise RuntimeError("Conflicting scenario; import rolled back")

                identical += 1
    finally:
        sqlite.close()

    return imported, identical


def main():
    parser = argparse.ArgumentParser(description = __doc__)
    parser.add_argument("source", type = Path)
    args = parser.parse_args()

    try:
        settings = postgres_settings()

        if not settings:
            raise ValueError("Target PostgreSQL instance required")

        imported, identical = import_scenarios(args.source, settings)
    except Exception as error:
        print(f"Import failed ({type(error).__name__}); inspect target locally; a retry checks identical rows.")
        return 1

    print(f"Import complete: {imported} inserted; {identical} already identical.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
