# CHANGES LAC_RULES_FIX (stamp 20261130T070102Z)

File by file, what changed and why. Every value written is in `value_register.csv` of the job folder; every
compiled difference against the baseline is in `compile_diff.csv`, each tied to its step.

## Inputs (commit 1)

- `CostaRica/CR_ENERGY/t1_confection/B1_Scenario_Config.xlsx`: Tech_Adoption LTS rows of 13 classes take the NDC start
  columns, restriction and 2035 share, then a straight line to their own 2050 share (D1); TRNSUVDSL and TRNTAXDSL keep
  their own restriction Min (the runner cannot write a falling Min/Max path); Mode_Shift LTS logistic row of public
  passenger transport takes the NDC parameters.
- `DominicanRepublic/RD_ENERGY/B1_Scenario_Config.xlsx`: Tech_Adoption gets a `v_2035` column; 33 LTS rows equal NDC
  through 2035, then a line to the LTS 2050 share (D1); the six INTRANT classes take the 2050 shares of the plan
  (cars and jeeps 0.70, motorcycles 0.35, buses and minibuses 1.00, light freight 0.50) as Min/Max (D2); the fossil bus
  classes fall to 0 in 2050; motorcycles take the NDC share of 2040 (0.30) so LTS is never below NDC.
- `Guatemala/GUA_ENERGY/B1_Scenario_Config.xlsx`: `v_2035` column; 13 LTS rows as D1; the LTS-only zero-share rows of
  TRAUTHG and TRAUTPHG removed; their LTS Electrical block rows keep the compiled values through 2035 and run on a line
  to their 2050 value; Mode_Shift LTS row takes the NDC parameters.
- `Honduras/HON_ENERGY/B1_Scenario_Config.xlsx`: 16 LTS Tech_Adoption rows as D1; Mode_Shift LTS rows take the NDC
  parameters.
- `Jamaica/JAM_TRANSPORT/B1_Scenario_Config.xlsx`: `v_2035` column; 23 LTS rows as D1.
- `Ecuador/ECU_Energy/B1_Scenario_Config.xlsx`, `Jamaica/JAM_ENERGY/B1_Scenario_Config.xlsx`: LTS road transport demand
  rows (Efficiency) equal NDC through 2035, then a line to their 2050 value (D1).
- `Jamaica/JAM_WASTE/B1_Scenario_Config.xlsx`: 14 LTS limit rows run on a line from the NDC 2035 value to the LTS 2050
  value instead of starting in 2036 from the BAU level (D5); 4-decimal values.
- `DominicanRepublic/RD_IPPU/B1_Scenario_Config.xlsx`: HFC demands and the activity limits of the refrigerant
  technologies exactly 0.95 x BAU in 2030 (DR-SM-01), line from 2024, held after; LTS continuation after 2035 (D7).
- `DominicanRepublic/RD_WASTE/B1_Scenario_Config.xlsx`: recycled share of municipal solid waste exactly 0.07 in 2035
  (DR-SM-02), routes rebuilt from their shares; the other NDC measures scaled by 1.0020; LTS after 2035 by the
  continuation rule (D7).
- `inputs/scenarios/fuel_heating_values.csv` (new): lower heating values of ethanol, biodiesel, gasoline and diesel
  (AFDC fuel properties p.1) with the conversion constants.
- `inputs/scenarios/blend_shares.csv`: `basis` column (volume or energy); Ecuador rows cite Decrees 675 and 1303;
  76 sentences rewritten to the wording rule.
- `inputs/scenarios/biofuel_prices.csv`: heating value columns removed (read from the new table); 34 notes rewritten.
- `inputs/scenarios/scenario_values.csv`: 9 notes rewritten (Honduras r stays 0.40).
- `inputs/scenarios/sector_scaling_ecu.csv`: ECU_WASTE LTS row on PLANMICC's percentage cut (W_cc, W_trend, model BAU
  2050 and target columns, D4); 2 sentences rewritten.
- `inputs/scenarios/sector_scaling_dr.csv`: RD_IPPU and RD_WASTE factors, solved cuts and sentences after the refit.
- `config/scenarios/rules/stage_controller.csv`, `scenario_catalogue.csv`, `technology_types.csv`,
  `build_rate_limits.csv`: descriptions and notes rewritten to the wording rule.
- `config/execution/Config_MOMF_T1_AB.yaml`: `adoption_milestone_years` and `adoption_milestone_column` for the
  Dominican Republic, Guatemala and Jamaica (the runners read the 2035 Tech_Adoption column from them).

## Code and checks (commit 2)

- `gates/wording.py` (new), `gates/run.py`: check R11 (process and history words in ASSUMPTION sentences and notes of
  the tracked tables under `inputs/` and `config/`), once per run.
- `config/gates/process_words.csv` (new): the terms R11 reads and why each is a process or history word.
- `gates/standard.py`: R5 reads the scenario difference register of every dated folder together.
- `gates/models_table.py` (new): builder of `config/gates/models.csv` (formerly a job script); folder-name markers in
  `config/gates/thresholds.csv`; `config/gates/models.csv` regenerated (current scenario lists).
- `gates/targets.py`: R9 compares a blend share with the energy share the blend rule computes.
- `config/gates/checks.csv`, `thresholds.csv`: R11 row; R5 and model-table rows; descriptions rewritten.
- `test_gates.py`: R11 flagged and passing cases, R5 row of an older folder, tracked models table equals the builder.
- `lac_tables.py`: blend shares published by volume enter the model as energy shares (D3); heating values from the
  new table.
- `stage3_apply.py`: the LTS controller values of years up to `lts_equals_ndc_until` are the NDC values (D1).
- Runners of RD_ENERGY, GUA_ENERGY, JAM_TRANSPORT: the Tech_Adoption milestone columns come from the configuration
  (a 2035 column); JAM_TRANSPORT gets the lac_tables header the other runners carry.
- `FEASIBILITY_PROTOCOL.md`: R5, R9 and R11 lines. `PIPELINE_WORKFLOW.md`: run the models table builder after every
  merge that changes a model's scenarios.

## Regenerated compiled inputs (commit 3)

- `B1_Output_Params` and `A2_Output_Params` of the changed models as the compilers write them (files whose rows only
  changed order were restored); `Guatemala/GUA_ENERGY/Blend_Shares_0.pickle` (runner bookkeeping);
  `_STAGE0_OUTPUT/SCENARIO_RULES_LOG.csv`.

## Job folder and one REPORT line (commit 4)

- `_LAC_HUB/rules_fix_20261130T070102Z/`: brief, scripts, registers (`value_register.csv`,
  `scenario_difference_register.csv`, `published_values_loaded.csv`), `sources.csv`, `manual_downloads.csv`,
  `third_readings.csv`, `intrant_mapping.csv`, `wording_cells.csv`, `blend_energy_shares.csv`, `lts_ndc_cells.csv`,
  `jam_waste_cells.csv`, `group_check.csv`, `compile_diff.csv` and the empty `compile_diff_unexplained.csv`,
  `history_identity.csv`, `lts_ndc_check.csv`, `solve_status.csv`, `sector_targets_check.csv`, `gate_counts.csv`,
  REPORT, GAPS, CHANGES.
- `_LAC_HUB/energy_fix_20261129T224602Z/REPORT_LAC_ENERGY_FIX_20261129T224602Z.md`: the Costa Rica 450 MW line says
  the value continues the NDC pace between CR-T042 and CR-T043 (10 MW a year).
