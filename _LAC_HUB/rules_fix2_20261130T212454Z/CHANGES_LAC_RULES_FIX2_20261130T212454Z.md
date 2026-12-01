# CHANGES LAC_RULES_FIX2 (stamp 20261130T212454Z)

## Inputs

- `DominicanRepublic/RD_AFOLU/B1_Scenario_Config.xlsx`: the NDC measures of the model at their own level (factor 0.4947
  to 1, 6,425 cells, LTS lines after 2035 drawn again); the crop land and sugar cane chains of LTS take the NDC values
  after 2035 (405 cells, step 5.5); LTS equals NDC after 2035 (rules 6.3 and 6.4, 1,082 cells).
- `DominicanRepublic/RD_WASTE/B1_Scenario_Config.xlsx`: factor 1.0020 to 1, the exact valorised share with the routes
  rebuilt from their parents, LTS route shares after 2035 (990 cells); LTS waste routes take NDC after 2035 (150 cells).
- `DominicanRepublic/RD_IPPU/B1_Scenario_Config.xlsx`: LTS HFC demand and the activity limits of each refrigerant take
  the NDC values after 2035 (180 cells, rule N2); no scaled cell to undo.
- `Ecuador/ECU_IPPU`, `ECU_USCUSS`, `ECU_WASTE` workbooks: every scaled LTS cell back to the value before the factor
  (641, 959 and 405 cells). `Ecuador/ECU_AGR/B1_Scenario_Config.xlsx`: LTS equal to NDC after 2035 (240 cells).
- `inputs/scenarios/scenario_values.csv`: the two rows of lever `energy_emission_reduction_vs_bau` deleted (rule N3).
- `inputs/scenarios/sector_scaling_dr.csv`, `sector_scaling_ecu.csv`, `sector_scaling_jam.csv`: deleted (rule N1); no
  tracked code outside `_LAC_HUB/` read them.

## Code and checks

- Runners `B1_Base_Scenarios_Adj_Parallel_CostaRica.py`, `_DominicanRepublic.py`, `_Guatemala.py`, `_Honduras.py` and
  `Jamaica/JAM_TRANSPORT/B1_Base_Scenarios_Adj_Parallel.py`: restriction type by period (rule N4); the same code and
  comment wording in all five (six insertions, 65 lines each).
- `gates/standard.py`: check R12 (LTS equals NDC through `lts_equals_ndc_until`, every compiled key); R1 reads a name
  that is both a technology and a fuel as the set the parameter has. `gates/run.py`: calls R12.
- `gates/results.py`: check X4 (LTS energy emissions at most NDC after `lts_equals_ndc_until`).
- `test_gates.py`: two cases for R12, two for X4; the results helper copies the scenario catalogue.
- `config/gates/checks.csv`: rows R12 and X4; R5 says "of every dated job folder".
- `PIPELINE_WORKFLOW.md`: no scenario carries an energy emission cap since 30 November 2026 and the cap code is unused;
  the restriction type by period. `FEASIBILITY_PROTOCOL.md`: R12, X4, and P2 with no row to test.

## Compiled inputs and stage files

- `B1_Output_Params` tables whose values changed: CR_ENERGY and RD_ENERGY LTS `TotalAnnualMaxCapacity` (the eight
  classes up to 2035); RD_AFOLU NDC and LTS, RD_IPPU LTS, RD_WASTE NDC and LTS, ECU_AGR, ECU_IPPU, ECU_USCUSS and
  ECU_WASTE LTS. Tables the compiles rewrote with the same values were restored.
- `_STAGE3_RESULTS/EMISSION_CAPS.csv`: written by `stage3_emission_cap.py --no-solve`, header only.
- `_STAGE0_OUTPUT/SCENARIO_RULES_LOG.csv`: written by `scenario_rules.py` in the Stage 3 build (counts of the rules).

## Job folders

- `_LAC_HUB/rules_fix_20261130T070102Z/`: `lts_ndc_cells.csv` regenerated (738 cells, keyed); `value_register.csv`
  and `scenario_difference_register.csv` regenerated for the final state (no scaled or cap row, every row of #22 and
  INTRANT kept); `published_values_loaded.csv` unchanged; one line under the REPORT title.
- `_LAC_HUB/sectors_dr_20261129T231051Z/`, `sectors_ecu_20261129T231046Z/`, `sectors_jam_20261129T231102Z/`: one line
  under each REPORT title.
- `_LAC_HUB/rules_fix2_20261130T212454Z/` (new): brief, PROGRESS, REPORT, GAPS, CHANGES; `unscaled_cells.csv`,
  `lts_ndc_sector_cells.csv`, `lts_ndc_emissions_check.csv`, `published_totals_comparison.csv`,
  `sector_measures_check.csv`, `sector_emissions_head_now.csv`, `solve_status.csv`, `released_plants_check.csv`,
  `compile_energy.csv`, `compile_other.csv`, `compile_final.csv`, `compile_diff.csv`, `compile_diff_unexplained.csv`,
  `history_identity.csv`, `lts_ndc_check.csv`, `gate_counts.csv`; the scripts of the job in `scripts/`.
