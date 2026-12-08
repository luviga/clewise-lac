# CHANGES LAC_RUN_FIX3 20261208T035915Z

## Rule A (step 2)

- `normal_hydrology.py`: rule A for the plateau years (decision of 7 December 2026, option A). New functions:
  `anchor_activity` (each plant's output in `anchor_year`: `TotalTechnologyAnnualActivityLowerLimit` of
  `B1_Output_Params/<BAU>` where the same folder gives an upper limit within `lower_to_upper_factor` of it, else
  `Gen_PJ` of the Stage 0 BAU solve in `_STAGE0_OUTPUT/STAGE0_SHARES.csv`), `hydro_normal_pj`, `hydro_split`,
  `rule_a_shares`, `rule_a_fixed` (a correction row of a plateau year, difference to the fossil plants),
  `output_potential`, `solved_capacity` and `rule_a_capped` (each hydro and fossil plant within the output its capacity
  in service can give: the 2024 capacity of the Stage 0 BAU solve of the same run, less residual retirements, plus
  committed builds), `rule_a_inputs` and `rule_a_year`. `normal_shares`, `hydro_freeze_pj` and the normal shares rows of
  `normal_hydrology.csv` stay, used by nothing (module text says so).
- `stage1_share_analyzer_v16.py`: the plateau years take `rule_a_year`; the projection after `cutoff_year` starts from
  the rule A shares of `cutoff_year`; the hydro freeze is the normal hydro output split by the 2024 output, each plant at
  most its potential of `cutoff_year`. The read of `STAGE0_RECOMMENDED_SHARES.csv` at `anchor_year` stays for the
  history years and the other rules (policy targets, committed-build floors).
- `stage2_apply_v2.py`: the hydro freeze from `rule_a_inputs`; with normal hydrology a correction row of a plateau year
  before `cutoff_year` no longer moves the start of the forward rule (Guatemala BAU 2026 kept the forward rule from 2025
  before); a partial correction row of a plateau year sets its plants and gives the difference to the fossil plants
  (`rule_a_fixed`) instead of rescaling the other renewables.

## Dry factors (step 4)

- `normal_hydrology.write_dry_factors`: the operator's factor where its record has at least
  `dry_factor_min_operator_years` years, else the Ember factor.
- `config/scenarios/rules/stage_controller.csv`: new key `dry_factor_min_operator_years` 10 (ASSUMPTION sentence).
- `inputs/scenarios/dry_hydro_factors.csv`: rewritten by `py normal_hydrology.py`; Honduras 0.6765 and Jamaica 0.5276
  (Ember), the other four unchanged (operator). `inputs/history/normal_hydrology.csv` unchanged.

## Check X12 (step 3)

- `gates/results.py`: `join_steps` (X12 at the results point: plant ratios, fossil plants with the hydro departure
  added back, new capacity against the record year of additions and the committed builds table, the X8 limit from
  `scenario_start_year` to the next year) and `join_rule_inputs` with `compare_join_shares` (X12 input form at the final
  point: Stage 2 BAU shares of the plateau years against `rule_a_year`).
- `gates/run.py`: the final point calls `join_rule_inputs`.
- `config/gates/checks.csv`: row X12.
- `config/gates/thresholds.csv`: `join_min_pj` 0.3, `join_ratio_tolerance` 0.10 (ASSUMPTION sentences of the brief) and
  `join_share_tolerance` 0.002 (the brief's per-plant tolerance of the input form, with an ASSUMPTION sentence).
- `config/gates/join_committed_builds.csv`: new table (model, technology, year, gw, source_id), header only: no committed
  build of 2025 or 2026 needs more than its group's record year of additions.
- `results_tables.py`: `technology_activity.csv` gets the column `new_capacity_gw` (X12 reads it).

## Tests

- `stage3_test.py`: T3 and T4 compare the years up to `scenario_start_year` of every scenario other than the base with
  the base controller rows and the base file's free output plants (the start year rule).
- `stage1_test_v16.py` (outside the brief's file list): test 8 compares the Costa Rica fossil and renewable shares of
  2050 with `cutoff_year` instead of `anchor_year` when the country has normal hydrology; under rule A the Costa Rica oil
  plants hold the hydro difference in 2025 and 2026, so 2050 is above 2024 while it still falls from the projection start.
- `test_stage4.py`: seven tests (rule A with hydro down, hydro up, delta larger than the fossil shares, within the output
  potential, correction row, anchor activity source, dry factor record length).
- `test_gates.py`: three tests (X12 plant and fossil tests, new capacity against record and committed builds, input
  form).

## Workflow

- `PIPELINE_WORKFLOW.md`: section "Rule A for the plateau years, check X12, dry factors (LAC_RUN_FIX3)"; the
  LAC_RUN_FIX2 normal hydrology paragraph points to it; the row of `dry_hydro_factors.csv` names the factor used.

## Stage outputs and B1 tables of the rerun

- `_STAGE0_OUTPUT/STAGE0_CHANGES_DETAIL.csv`, `_STAGE0_OUTPUT/STAGE0_DENOMINATORS.xlsx`, `_STAGE0_OUTPUT/STAGE0_LOG.txt`,
  `_STAGE1_OUTPUT/CONTROLLER_NEW_SCENARIOS.xlsx`, `_STAGE2_OUTPUT/CONTROLLER_NEW_SCENARIOS.xlsx` and
  `_STAGE3_RESULTS/stage3_results.xlsx`, as the runners rewrote them in the rerun (Stages 1 to 3 after the rule fix).
- No B1_Output_Params table changes: the tables the compile rewrote were equal by key and restored
  (`compile_tracked_rewrites.csv`). The root `SelectedResults.csv`, rewritten by a GLPK solve and read by no step, was
  restored too.
