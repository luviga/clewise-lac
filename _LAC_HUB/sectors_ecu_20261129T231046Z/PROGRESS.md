# PROGRESS LAC_SECTORS_ECU 20261129T231046Z

Branch `job/sectors-ecu` from `origin/main` (tree eb8cfc6200557b651274a5600b65740e39ff9d96, as the brief states).
Baseline snapshot: a copy of the four sector model folders outside the clone, made before any edit.

| time (UTC) | step | state | note |
|---|---|---|---|
| 2026-11-29T23:11Z | setup | done | clone, sparse cone, branch, job folder, scripts, machine.json excluded, base snapshot |
| 2026-11-29T23:50Z | step 0 | partly done | tests pass (33, 5, 4); base compile and runner solve of the 4 models done; per-file solves running |
| 2026-11-29T23:50Z | step 1 | readings done | NDC (ECU-01) has no sector figure, sector action lines only; PLANMICC (ECU-03) CC 2070 sector figures and IPPU measures read 3 times |
| 2026-11-29T23:50Z | step 2 | workbooks written | B1_Scenario_Config and A-Xtra_Scenarios of the 4 models (names, LTS rows, history cells); compilers patched |
| 2026-11-29T23:50Z | step 3 | AGR penalty written | A-Xtra_Emissions Externalities D2 1 to 0; USCUSS NDC takes NDCCON rows (NDC differs from NDCCON by values) |
| 2026-11-29T23:50Z | step 4 | written | cost_cells.csv: IPPU 150, WASTE 50 BAU cells take the policy value |
| 2026-11-30T00:45Z | step 0 | done | sector_baseline.csv, emissions_baseline.csv; suite on the baseline equals the #20 counts (work/gates_base) |
| 2026-11-30T00:45Z | step 1 | done | sector_targets.csv, third_readings.csv, sources.csv (model units: IPPU, WASTE Mt; USCUSS, AGR kt) |
| 2026-11-30T00:45Z | step 2-4 | done | compiled and explained; USCUSS history rows of the TRANE6NOMOT output take the declared default 0 |
| 2026-11-30T00:45Z | step 5 | done | no NDC sector figure: no scaling; NDC measures stay (ASSUMPTION) |
| 2026-11-30T00:45Z | step 6 | partly done | IPPU measures loaded; IPPU LTS f 1.1494 reached; WASTE LTS f 8.489 (limit of the physical bounds) unreachable |
| 2026-11-30T00:45Z | AGR question | done | unused workbook policy tables change no emission (scratch solve) |
| 2026-11-30T01:20Z | step 6 | done | USCUSS LTS f 1.0714 (limit of the physical bounds) unreachable; AGR LTS 2025-2035 set to NDC (143 cells) |
| 2026-11-30T01:34Z | step 7, 8 | done | register (418 rows added); compile_diff 2,514 differences, 0 unexplained; history 0; LTS vs NDC to 2035 0; names left 0; suite 0 FAIL; all 12 scenarios OPTIMAL; tests pass; no em dash |
| 2026-11-30T01:34Z | step 9 | next | commit 1, push, draft pull request, commit 2 |
