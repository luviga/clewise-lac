# CHANGES LAC_ENERGY_FIX (stamp 20261129T224602Z)

File by file, what changed and why. Every workbook cell is in `value_register.csv` of the job folder.

## Inputs (commit 1)

- `CostaRica/CR_ENERGY/t1_confection/B1_Scenario_Config.xlsx`: Tech_Adoption LTS `v_2050` takes CR-T086 (0.95, light
  vehicles) and CR-T083 (0.85, buses and microbuses); rail LTS keeps the NDC path (0.5); Electrical: 36 rows of an
  earlier compile removed, history of PWRGEO, PWRSPVTRN, PWRWNONS, PWRFOI in NDC and LTS set to the BAU values,
  rule E capacity rows for PP_SPV_DG (CR-T042, CR-T043) and the new STOELE (CR-T044); Scenarios: LTSOPT deactivated.
- `CostaRica/CR_ENERGY/t1_confection/A1_Outputs/A-O_AR_Model_Base_Year.xlsx`, `A-O_AR_Projections.xlsx`,
  `A-O_Parametrization.xlsx`, `B1_Model_Structure.xlsx`: the battery technology STOELE (E1_ELE to E2_ELE, ATB 2024
  2-hour battery costs, 85 percent round trip, 15 years) added to the structure and parameters.
- `Honduras/HON_ENERGY/B1_Scenario_Config.xlsx`: Tech_Adoption gets a `v_2035` column ('interp' where no value is
  published); HON-T027 to T029 in it; LTS electric classes 0.1 (2040) and 0.15 (2050) from the SEN electromobility
  strategy; Electrical: 20 rows of an earlier compile removed, rule E rows for STOELE (HON-T093).
- `Guatemala/GUA_ENERGY/B1_Scenario_Config.xlsx`: Electrical: 54 rows of an earlier compile removed (they fixed the
  heavy freight limits against the new distance).
- `Jamaica/JAM_ENERGY/B1_Scenario_Config.xlsx`: Electrical rule E rows for STOELE (JAM-T120); its BAU minimum
  investments after 2024 set to 0 in NDC and LTS.
- `Jamaica/JAM_ENERGY/A1_Outputs/A-O_AR_Model_Base_Year.xlsx`: T4ELE_HEA ratios 0 to 1 (E4ELE_HEA gets a producer).
- `DominicanRepublic/RD_ENERGY`, `Guatemala/GUA_ENERGY`, `Honduras/HON_ENERGY`, `Jamaica/JAM_TRANSPORT`
  `A1_Outputs/A-O_Demand.xlsx`: the four sourced distances (decision d).
- `DominicanRepublic/RD_ENERGY/B1_Default_Param.xlsx`, `Jamaica/JAM_ENERGY/B1_Default_Param.xlsx`: discount rates
  0.081 (official MEPyD 2022) and 0.09482 (mean of the five).
- `Jamaica/JAM_TRANSPORT/B1_Scenario_Config.xlsx`: NDP and LTSOPT deactivated (their stray compiled folders go in
  commit 3).
- `inputs/scenarios/blend_shares.csv` (new): every biofuel blend share by country, scenario, fuel and year.
- `inputs/scenarios/biofuel_prices.csv` (new): OECD-FAO world ethanol and biodiesel prices with heating values.
- `inputs/scenarios/scenario_values.csv`: Honduras r 0.37 to 0.40 (the brief set 0.47, which P2 proves unreachable; 0.40 is the largest value P2 allows, with its
  ASSUMPTION sentence); storage and distributed capacity rows; Ecuador and Jamaica capacity rows note the rule E
  part 6 value not used.
- `config/execution/Config_MOMF_T1_AB.yaml`: blend numbers removed; Honduras milestone years and column name;
  Ecuador emission factor digits; discount rates of the Dominican and Jamaican output tables.
- `config/scenarios/technology_types.csv`, `emission_labels.csv`: blend rule groups (blend_mixer, blend_supply,
  diesel_blend, Costa Rica gasoline_blend) and the capacity-target plant.
- `config/scenarios/rules/stage_controller.csv`: locked_upper_after_release for the six countries (decision b).
- `config/scenarios/rules/build_rate_limits.csv` (new): largest single-year capacity additions (decision i).

## Code (commit 2)

- `lac_tables.py`: blend_shares, biofuel_prices_gj and apply_blend_rules (the one blend rule of the runners).
- `renewable_targets.py`: rule E part 6 (a capacity-rule share never exceeds the published share in force, or the
  country's smallest published share).
- `stage3_apply.py`: capacity-target plants kept out of the orphan rule; locked plants read decision (b) per
  country; build rate limits in the released scenarios from cap_start_year.
- Runners: Honduras reads its milestone columns from the configuration; Costa Rica, Ecuador, Guatemala, Honduras,
  Jamaica apply the blend rule; Costa Rica takes DiscountRate from B1_Default_Param.xlsx and skips duplicate default
  blocks; Ecuador keeps emission factor digits; Jamaica writes the empty TotalAnnualMinCapacity block only without
  data; JAM_TRANSPORT creates its B1 folder and equalises policy-only activity ratios in history.
- `gates/targets.py` (new): R6 rewritten for rule E, R9 and R10; `gates/run.py` wiring; `gates/standard.py` R7 runner
  rules; `config/gates/checks.csv`, `thresholds.csv`, `models.csv`, `runner_rules.csv` (new); `test_gates.py`.

## Regenerated compiled inputs (commit 3)

- `B1_Output_Params` and `A2_Output_Params` of the six energy models and JAM_TRANSPORT as the compilers and runners
  write them; `Blend_Shares_0.pickle` of Guatemala, Honduras and JAM_TRANSPORT (runner bookkeeping);
  `Jamaica/JAM_TRANSPORT/A2_Output_Params/NDP` and `LTSOPT` removed (stray compiled data of deactivated scenarios).
- `_STAGE1_OUTPUT` and `_STAGE2_OUTPUT`: controller regenerated with Stage 1 and Stage 2 (no solve) from the tracked
  Stage 0 outputs; on clean main the same commands reproduce the tracked controller, and with rule E part 6 it
  changes only Ecuador NDC and LTS and Jamaica NDC.
- `_STAGE0_OUTPUT/SCENARIO_RULES_LOG.csv`: the counts of rows `scenario_rules.py` set, as the compile wrote them.

## Job folder and docs (commit 4)

- `_LAC_HUB/energy_fix_20261129T224602Z/`: brief, scripts, `value_register.csv`, `published_values_loaded.csv`,
  `scenario_difference_register.csv`, `sources.csv`, `manual_downloads.csv`, `lts_search.csv`,
  `third_readings.csv`, `replay_check.csv`, `compile_diff.csv` (every difference tied to a step) and the empty
  `compile_diff_unexplained.csv`, `history_identity.csv`, `lts_ndc_check.csv`, `gate_counts.csv`, the check results
  before and after (`work/`), REPORT, GAPS and CHANGES.
- `FEASIBILITY_PROTOCOL.md`: R6, R7, R9 and R10 lines.

## Checks

| Point | FAIL before | FAIL after | WARN before | WARN after |
|---|---|---|---|---|
| b1 | 383 | 0 | 2956 | 1499 |
| final | 104 | 0 | 1714 | 970 |

Counts are for the seven models (`gate_counts.csv`). R4 is 0 at final. R7 untraced values: 0. Nothing was solved:
every data file was only translated with `glpsol --check`.
