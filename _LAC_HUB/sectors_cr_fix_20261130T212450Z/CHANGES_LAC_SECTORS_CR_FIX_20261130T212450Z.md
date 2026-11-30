# CHANGES LAC_SECTORS_CR_FIX (stamp 20261130T212450Z)

Changes of this job on pull request #26, file by file. Rules of 30 November 2026: no input is scaled to a published
total (N1); the solved LTS never emits more than the solved NDC after 2035 (N2).

## Models (commit 1)

- `CostaRica/CR_IPPU/B1_Scenario_Config.xlsx`: the 450 LTS cells of 2036 to 2050 return to factor 1 (sheet IPPU, rows of
  HFC demand and activity limits, the clinker and raw material input ratios of cement and the clinker production
  limit). HFC rows now equal the NDC; the clinker ratio runs from 0.62 in 2035 to 0.60 in 2050 (was 0.3366). The LTS
  description in the Scenarios sheet no longer says the LTS is scaled.
- `CostaRica/CR_IPPU/B1_Output_Params/LTS/` (InputActivityRatio, SpecifiedAnnualDemand,
  TotalTechnologyAnnualActivityLowerLimit, TotalTechnologyAnnualActivityUpperLimit): recompiled from that workbook;
  450 keys of 2036 to 2050 change, nothing else.
- `CostaRica/CR_AFOLU/t1_confection/B1_Scenario_Config.xlsx`, `CostaRica/CR_WASTE/B1_Scenario_Config.xlsx`: the LTS
  description in the Scenarios sheet no longer says the LTS is scaled; no other cell changes and the compiled tables
  are identical to the head.

## Tables, registers and job folder (commit 2)

- `inputs/scenarios/sector_scaling_cr.csv`: deleted. No input is scaled to a published total, and no tracked code
  outside `_LAC_HUB/` reads it.
- `_LAC_HUB/sectors_cr_20261130T070101Z/scenario_difference_register.csv`: regenerated from the compiled tables. Sources
  name the model's own measures and the rule 4a line with no factor; six NDC rows of CR_IPPU HFC-125 and HFC-134a
  that the old skip of values above 99,999 dropped are now listed (593 rows; 587 at the head).
- `_LAC_HUB/sectors_cr_20261130T070101Z/REPORT_LAC_SECTORS_CR_20261130T070101Z.md`: one line under the title says its
  scaling results are superseded by this folder.
- `_LAC_HUB/sectors_cr_fix_20261130T212450Z/`: this job's brief, PROGRESS, REPORT, GAPS and CHANGES; the tables of
  steps 0 to 6 (`emissions_head.csv`, `scaling_cells_head.csv`, `unscaled_cells.csv`, `lts_ndc_emissions_check.csv`,
  `lts_ndc_cells.csv`, `published_totals_comparison.csv`, `plan_table4_p34.csv`, `published_basis.csv`,
  `sector_targets_check.csv`, `emissions_final.csv`, `solve_status.csv`, `gate_counts.csv`, `compile_diff.csv`,
  `compile_diff_unexplained.csv` and the other check tables), `gates_final/` and `scripts/`.
