# V0.4.0 — dedicated PostgreSQL deployment (partial)

- Separate bootstrap, migration owner and restricted runtime credentials; local-only Compose topology.
- Transactional migrations 001/002, migration checksums, preservation of legacy PostgreSQL payloads; explicit SQLite import.
- Readiness probe and sanitized storage failures; generate local secrets without overwriting existing .env.
- Backup script, upgrade and isolated restore instructions; PostgreSQL 17 and Compose CI jobs.
- 33 local tests passed, 5 real PostgreSQL integration methods skipped (environment lacks driver/server/Docker). No public deployment.
- Complete release archive with project files at the ZIP root.

# V0.3.0 — extended planning model

- Optional per-period pack prices and unavailability, minimum final stock and calendar dates.
- Native R2 protocol with R1 compatibility; additive v1 JSON inputs, preserved SQLite payloads.
- Quantity dynamic programming per item/period, avoiding repeated pack enumeration.
- Reworked readable web editor, dated results, comparison safeguards and promotion example.
- 24 automated tests; 150 exhaustive oracle cases; five independent MILP benchmark comparisons.
- Native CMake and UBSan checks completed; browser navigation blocked and Qt6 unavailable.
- PostgreSQL/Compose migrations and restore remain the next increment; local demo only.

# V0.2.0 — partial increment

- Shared immutable trajectory backpointers in C++.
- 40 extra exhaustive oracle cases (3–4 products).
- Session reference comparison with explicit final stock differences; JSON export.
- Responsive visual adjustments and code style guide.
- 14 tests passed; Chromium navigation blocked by administrator policy. No visual qualification claimed.

# Changelog
## 0.1.0 — 2026-12-30
- Initial exact bounded C++20 planning engine, versioned integer protocol.
- Python API with validated scenarios and SQLite persistence; optional PostgreSQL adapter.
- Responsive web shell and PWA assets; Qt6 desktop wrapper sources.
- Docker/Compose and CI sources; initial requirements, qualification, cost scenarios, roadmap, publication documentation.
- Local tests executed; public SaaS, multi-tenancy, Docker/PostgreSQL and desktop qualification pending.
