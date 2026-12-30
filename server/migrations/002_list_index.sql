-- Stable ordering for the 100 most recent saved scenarios.
CREATE INDEX reserve_scenario_created_id_idx
ON reserve.reserve_scenario_v1 (created_at DESC, id);
