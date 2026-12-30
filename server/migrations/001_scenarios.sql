-- Adopt the V0.1-V0.3 public table without rewriting its payloads.
-- bootstrap must transfer the legacy table to reserve_owner first.
DO $$
DECLARE
    legacy regclass := to_regclass('public.reserve_scenario_v1');
    actual_columns text[];
    actual_constraints text[];
BEGIN
    IF to_regclass('reserve.reserve_scenario_v1') IS NOT NULL THEN
        RAISE EXCEPTION 'Unversioned target table exists; investigate before migration';
    END IF;

    IF legacy IS NULL THEN
        CREATE TABLE reserve.reserve_scenario_v1 (
            id text PRIMARY KEY,
            name text NOT NULL,
            payload text NOT NULL,
            created_at text NOT NULL
        );
    ELSE
        -- The old application must be stopped before migration.
        LOCK TABLE public.reserve_scenario_v1 IN ACCESS EXCLUSIVE MODE;

        IF NOT EXISTS (
            SELECT 1 FROM pg_class
            WHERE oid = legacy AND relkind = 'r'
              AND relowner = (SELECT oid FROM pg_roles WHERE rolname = current_user)
        ) THEN
            RAISE EXCEPTION 'Legacy relation is not an owned ordinary table';
        END IF;

        SELECT array_agg(attname::text || ':' || format_type(atttypid, atttypmod)
                         || ':' || attnotnull::text ORDER BY attnum)
        INTO actual_columns
        FROM pg_attribute
        WHERE attrelid = legacy AND attnum > 0 AND NOT attisdropped;

        IF actual_columns IS DISTINCT FROM ARRAY[
            'id:text:true', 'name:text:true', 'payload:text:true', 'created_at:text:true'
        ] THEN
            RAISE EXCEPTION 'Unexpected legacy column definitions';
        END IF;

        SELECT array_agg(pg_get_constraintdef(oid) ORDER BY conname)
        INTO actual_constraints
        FROM pg_constraint WHERE conrelid = legacy;

        IF actual_constraints IS DISTINCT FROM ARRAY['PRIMARY KEY (id)'] THEN
            RAISE EXCEPTION 'Unexpected legacy constraints';
        END IF;

        IF EXISTS (
            SELECT 1 FROM public.reserve_scenario_v1
            WHERE json_typeof(payload::json) IS DISTINCT FROM 'object'
        ) THEN
            RAISE EXCEPTION 'Legacy payload must be a JSON object';
        END IF;

        ALTER TABLE public.reserve_scenario_v1 SET SCHEMA reserve;
    END IF;
END $$;
