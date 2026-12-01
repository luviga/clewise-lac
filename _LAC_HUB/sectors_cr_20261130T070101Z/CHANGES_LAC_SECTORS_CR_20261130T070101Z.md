# CHANGES LAC_SECTORS_CR (stamp 20261130T070101Z)

Costa Rica sector models CR_AFOLU, CR_IPPU and CR_WASTE now carry three scenarios, BAU, NDC and LTS, on the
published NDC 3.0 (2025) and the National Decarbonization Plan 2018-2050, with history identical in every scenario,
the same cost in every scenario and no FAIL of the check suite at b1. Energy models are not touched. File by file:

## Commit 1: models

- `CostaRica/CR_AFOLU/t1_confection/B1_Scenario_Config.xlsx`, `CostaRica/CR_IPPU/B1_Scenario_Config.xlsx`,
  `CostaRica/CR_WASTE/B1_Scenario_Config.xlsx`: sheet Scenarios lists BAU, NDC (the old NDCcond, the full NDC with its
  conditional part) and LTS; the rows of NDCincond and DCC (and the stray LTS and LTSNZ rows of the CR_AFOLU
  Electrical sheet) are removed; every NDC row has an LTS copy. LTS after 2035 runs from the NDC to the 2050 values
  of the old DCC scenario (a straight line on the difference from the NDC); CR_IPPU LTS is then scaled by 3.633859
  to the 2050 IPPU level of the plan, with the clinker limit kept at the clinker ratio times the cement demand.
- `CostaRica/CR_IPPU/B1_Scenario_Config.xlsx` (also): the clinker ratio of cement takes the published 0.66 in 2030
  and 0.62 in 2035 on a straight line from 0.70 in 2024 (2025 to 2029 changed), raw materials 1 minus the ratio; BAU
  gets the HFC equipment capital cost rows of the NDC, so every scenario carries the same cost (198 cells).
- `CostaRica/*/A2_Compiler*.py`: one A2 output folder per activated policy scenario of the workbook, in place of the
  fixed folders NDCincond, NDCcond and DCC; header-only tables a policy folder lacks are copied from the Default
  folder (or the BAU folder of CR_AFOLU, which has no Default folder).
- `CostaRica/*/B1_Base_Scenarios_Adj_Parallel*.py`: history rule before printing: every policy value of a year up
  to `history_end_year` (read through `lac_tables.py`) takes the BAU value of the same key, or the parameter default
  where BAU lacks the key; each value set is logged in `Executables/history_rule_log.csv` (untracked).
- `CostaRica/*/A2_Output_Params/` and `B1_Output_Params/`: folders NDCcond renamed NDC and DCC renamed LTS (git mv),
  NDCincond removed (git rm); every table recompiled from the workbooks above with the patched scripts.
- `CostaRica/*/SelectedResults.csv`: restored to the tracked version (the solves rewrite it with the last summary).

## Commit 2: factors and job folder

- `inputs/scenarios/sector_scaling_cr.csv`: the factor of each Costa Rica sector model and target year (NDC 2030 and
  2035, LTS 2050) with the published value it matches, the solved value and the gap; an ASSUMPTION sentence where a
  bound, not a published figure, set the factor.
- `_LAC_HUB/sectors_cr_20261130T070101Z/`: the brief, PROGRESS, REPORT, GAPS and this file; the published values and
  their readings (`sector_targets.csv`, `third_readings.csv`, `sources.csv`); the records of every changed cell
  (`history_identity.csv`, `cost_cells.csv`, `measure_cells.csv`, `scaling_cells.csv`); the scenario difference
  register; the check results (`compile_diff*.csv`, `history_identity_check.csv`, `lts_ndc_check.csv`,
  `names_left.csv`, `solve_status.csv`, `sector_targets_check.csv`, `gate_counts.csv`, `gates_base/`,
  `gates_final/`, `wording_scan.csv`); baseline and final runs (`sector_baseline.csv`, `emissions_baseline.csv`,
  `emissions_final.csv`); intermediate tables (`work/`) and the scripts (`scripts/`).
