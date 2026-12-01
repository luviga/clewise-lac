# CHANGES LAC_SECTORS_HON_FIX 20261130T212507Z

File by file, what changed and why. Pull request: #27 (draft). Rules N1 (no input scaled to a published total) and N2
(the LTS never emits more than the NDC after 2035) of 30 November 2026.

## Honduras/HON_AFOLU/HON_AFOLU

- `B1_Scenario_Config.xlsx`: 1,517 scaled cells of the agriculture and land rows (NDC 2025 to 2050, LTS 2025 to 2035)
  back to the model's own values (rule N1); 564 LTS cells after 2035 rewritten by rule 4a with no factor (250 on the
  line to the NDP 2050 values, 314 back to the NDC value); 8 LTS enteric fermentation factors of GA_LEC and GA_CAR in
  2036 to 2039 set to the NDC value (rule N2).
- `B1_Output_Params/NDC/`, `LTS/`: recompiled (emission ratios and activity limits). BAU unchanged.

## Honduras/HON_IPPU

- `B1_Scenario_Config.xlsx`: 735 scaled cells of the HFC demands and activity limits back to the model's own values;
  315 LTS cells after 2035 rewritten by rule 4b with no factor, then set to the NDC value by rule N2 (seven refrigerant
  groups, 2036 to 2050). The clinker measure and its cap are untouched.
- `B1_Output_Params/NDC/`, `LTS/`: recompiled (demands and activity limits). BAU unchanged.

## Honduras/HON_WASTE

- `B1_Scenario_Config.xlsx`: 352 scaled cells (wastewater demands and limits, landfill gas factors, the landfill and
  open dump split of mixed collected waste) back to the model's own values, so the collection chains balance with the
  model's own split; 150 LTS cells after 2035 rewritten by rule 4b with no factor. The two published waste measures
  are untouched.
- `B1_Output_Params/NDC/`, `LTS/`: recompiled. BAU unchanged.

## inputs/scenarios/sector_scaling_hon.csv

- Deleted (rule N1): no factor is applied any more, and no tracked code outside `_LAC_HUB/` read it.

## _LAC_HUB/sectors_hon_20261130T070115Z

- `scenario_difference_register.csv`: regenerated from the compiled differences (448 rows); the model's measures at
  their own level, no scaled value, LTS rows touched by rule N2 named.
- `REPORT_LAC_SECTORS_HON_20261130T070115Z.md`: one line under the title pointing to this folder.

## _LAC_HUB/sectors_hon_fix_20261130T212507Z

- New folder: the brief, PROGRESS, REPORT, GAPS, CHANGES; `emissions_head.csv` and `scaling_cells_head.csv` (the head
  values); `unscaled_cells.csv`, `lts_cells.csv`, `lts_ndc_cells.csv` (every cell written); `lts_ndc_emissions_check.csv`,
  `published_totals_comparison.csv`, `sector_targets_check.csv`, `emissions_fix.csv`, `solve_status.csv`,
  `gate_counts.csv`, `compile_diff.csv`, `compile_diff_unexplained.csv` (empty), `wording_scan.csv`; `work/` (groups
  of rule N2 and check tables).
- `scripts/`: the original job's scripts, copied, and the new or changed ones under new names: `unscale.py`,
  `check_unscaled.py`, `step6_lts_fix.py`, `n2_check.py`, `n2_apply.py`, `published_totals.py`, `measures_check.py`,
  `emission_tables.py`, `step7_register_fix.py`, `compile_diff_fix.py`, `gates_fix.py`, `wording_scan_fix.py`.
