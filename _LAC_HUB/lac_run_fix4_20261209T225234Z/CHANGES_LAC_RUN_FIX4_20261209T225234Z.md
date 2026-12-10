# CHANGES LAC_RUN_FIX4 20261209T225234Z

## Code and tables

- `normal_hydrology.py`: rule K. `fossil_capacity_factor_floor` returns the capacity factors after the rule for the
  fossil plants of a country: a fossil plant whose anchor-year output is above the output its capacity in service gives
  at a plateau year's capacity factor keeps at least its anchor-year capacity factor in every later year and time
  slice; computed every run from `B1_Output_Params/<BAU>` and the Stage 0 BAU solve (helpers `rule_k_on`, `rule_k`,
  `capacity_factor_cells`). The first form tested the anchor share of the year's generation and was narrowed once in
  step 6 (it held up Guatemala coal, whose own output fits its capacity, and failed X2 in 2050). `output_potential`
  takes the factors after the rule (`cf_after`) and `rule_a_inputs` passes them.
- `stage3_apply.py`: `capacity_factor_floor` and `write_capacity_factor_floor` write the rule K capacity factors into
  every FINAL data file (BAU, NDC, LTS); the Stage 4 files inherit them. One log line per file.
- `stage2_apply_v2.py`: `needed_lower` (plant need factor) counts a plant without a delivery factor, in a year whose
  Stage 0 solve gives factors, as delivering nothing. Removes the Ecuador capital of 2025 (two emission-only plants
  counted as delivering, the plants that deliver scaled short of the need, a lossless route bought around the losses).
- `results_tables.py`: `capacity_use.csv` (`capacity_use_rows`: every model, the base scenario without a case, every
  technology, years `history_end_year` to `scenario_start_year`); `TotalCapacityAnnual` read from the outputs and
  `TotalAnnualMinCapacityInvestment` from the data files; an extract cache without a variable is read again.
- `gates/results.py`: check X13 (`capacity_bought_without_use`, WARN, results point), called from `layer_x`.
- `config/gates/thresholds.csv`: `join_capacity_use_tolerance` 0.10 and `join_capital_min_musd` 100, with the brief's
  ASSUMPTION sentences.
- `config/gates/checks.csv`: row X13.
- `config/scenarios/rules/stage_controller.csv`: row `fossil_capacity_factor_floor` = `anchor_year` (country all), with
  the brief's ASSUMPTION sentence and the source id CR-DOCSE-2024.
- `test_stage4.py`: rule K on a toy country (factor falls with capacity unchanged: floor; capacity falls: factors kept;
  within its potential: factors kept; own anchor output within its potential: not under the rule), the FINAL file holding the function's values, and the plant need of a plant
  without a delivery factor.
- `test_gates.py`: X13 (bought beside idle capacity and with no capacity the year before: rows; replacement with total
  capacity flat, required investment, committed build, a build below the capital threshold, a year after the start
  year: no row).

## Documentation

- `PIPELINE_WORKFLOW.md`: section "Rule K, the plant need of plants without output, check X13 (LAC_RUN_FIX4)".

## Stage outputs

- `_STAGE1_OUTPUT/CONTROLLER_NEW_SCENARIOS.xlsx`, `_STAGE2_OUTPUT/CONTROLLER_NEW_SCENARIOS.xlsx` and the other tracked
  stage output folders the rerun writes: Stages 1 to 3 of this run.
