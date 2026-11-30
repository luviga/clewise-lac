# PROGRESS LAC_SECTORS_DR (stamp 20261129T231051Z)

| step | state | note |
|---|---|---|
| Setup | done | sparse clone, branch job/sectors-dr, tree eb8cfc62 matched; base snapshot |
| 0 | done | tests pass; sector_baseline.csv; emissions_baseline.csv; gate_counts.csv equal to the #20 counts |
| 1 | done | sector_targets.csv, third_readings.csv, sources.csv, lts_search.csv |
| 2 | done | names; history rule in the runners; history_identity.csv |
| 3 | done | B5 floor rule (afolu_repair.csv); R1 cause removed; RD_AFOLU OPTIMAL |
| 4 | done | cost_cells.csv |
| 5 | done | factors RD_AFOLU 0.4947, RD_IPPU 1, RD_WASTE 0.9458 (inputs/scenarios/sector_scaling_dr.csv, scaling_cells.csv) |
| 6 | done | LTS continuation after 2035 (waste on route shares; RD_AFOLU lower limits capped) |
| 7 | done | scenario_difference_register.csv |
| 8 | done | suite 0 FAIL (scripts/dr_gates.py); compile_diff_unexplained.csv, history_identity_check.csv, lts_ndc_check.csv, names_left.csv empty; all OPTIMAL |
| 9 | done | commit 1 pushed, draft PR #24 opened, commit 2 (inputs and this folder) |
