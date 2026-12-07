# CHANGES LAC_RUN_FIX2 20261207T152529Z

Decisions of 7 December 2026 (F1 BAU builds through the start year in every scenario, F2 and F3 normal hydrology, no
backstop in any solved file) on top of D1 to D5 of 6 December 2026.

## Tables

- `config/gates/thresholds.csv`: `backstop_cost_at_or_above` 1000000 (ASSUMPTION sentence: a cost this high marks a
  backstop, not a real technology); read by X11 and by the Stage 0 plant need.
- `config/gates/checks.csv`: row X11 (no backstop activity in any solved file); X8 says that a pair of the published
  steps table is a WARN; R9 says that at the final point a renewable share above the published one passes where the
  base scenario implies that share; R13 says that the rule 8 build limits up to `scenario_start_year` are not a
  release.
- `config/gates/published_steps.csv` (new): the two Costa Rica steps that published values date (renewable share 0.95
  of NDC 3.0 in 2027, CR-T032; 1.0 of the National Decarbonization Plan from 2036, CR-T090), one row per scenario that
  carries them (NDC, LTS, LTSOPT in 2027; LTS, LTSOPT in 2036).
- `config/scenarios/rules/stage_controller.csv`: `normal_hydrology_first_year` 2015 and `normal_hydrology_last_year`
  2024 (the window of decision F3); `free_output_upper_factor` 1.005 (ASSUMPTION sentence: the room above the floor
  of a plant whose output costs nothing, held below half of `x9_unused_share`).
- `config/scenarios/rules/route_rules.csv` (new): rule B of step 3, the domestic production routes with no production
  in the national energy balance, with the balance and its locator.
- `config/scenarios/emission_labels.csv`: group `fugitive_token` (FUG), the fugitive labels the route rule keeps.
- `config/scenarios/technology_types.csv`: group `domestic_production_prefix` (PRO_, EXTT_), the domestic production
  routes of a fuel.
- `inputs/history/normal_hydrology_records.csv`, `normal_hydrology_sources.csv`, `normal_hydrology_groups.csv`
  (new): generation by plant group and installed hydro capacity per year from each country's grid operator or
  regulator (659 records), the value as printed beside the value in GWh or MW, an Ember cross-check column; the
  sources with URL, retrieval date and SHA-256 (90 rows); record groups that cover several plant groups (Ecuador fossil
  thermal) or that the record prints under another name (Jamaica net billing and other counted with solar, Dominican
  Republic dual-fuel units with natural gas, Guatemala petroleum coke and syngas with coal and petcoke), each with an
  ASSUMPTION sentence where the mapping is a judgement.
- `inputs/history/normal_hydrology.csv` (new, written by `normal_hydrology.py`): normal hydro capacity factor, normal
  share of each other plant group, lowest hydro capacity factor of the record with its year.
- `inputs/scenarios/dry_hydro_factors.csv`: operator columns (years, normal and lowest capacity factor, lowest year,
  factor), the Ember factor kept as `ember_factor`, `factor` the one used (the operator's), `factor_used_record`.
- `_STAGE2_INPUTS/STAGE2_OVERWRITES_*.csv` (Ecuador, Guatemala, Honduras, Jamaica): the BAU rows of 2025 and 2026
  without a published source are comment lines (step 4.4); the two Guatemala hydro rows of 2025 (AMM observed) stay.

## Rules (scripts)

- `normal_hydrology.py` (new): builds the normal hydrology table and the dry factor columns; `hydro_freeze_pj` and
  `normal_shares`, the rule of step 4.3 used by Stages 1 and 2.
- `stage1_share_analyzer_v16.py`: after `history_end_year` the hydro freeze is the normal one and the plateau years and
  the projection anchor take the normal shares (fossil decline from them). Step 4.3.
- `stage2_apply_v2.py`: the plateau years take the Stage 1 shares (normal hydrology) and the hydro freeze after the
  correction boundary is the normal one. Step 4.3.
- `stage0_collect_outputs.py`: the plant need counts the non-plant supply only up to what its limits let it give and
  never a backstop (`_supply_limits`); new columns `Backstop_Delivered_PJ`, `NonPlant_Most_PJ`. Step 1 (the cause of
  the Guatemala LTS backstop).
- `stage4_apply.py`: `hold_base` (rule 8: maximum and minimum investment of every technology through the start year
  from the solved base), `floor_sig`, `solved_floor` (the minimum investment is the solved value lowered by half a
  printed unit or the solver tolerance, whichever is larger, then cut at the sixth significant digit, never below 0:
  the mirror of `solved_ceiling`, so a floor never exceeds the true solved build), `base_new_capacity`; OPT and LTSOPT rule 8 through it; the cases
  on BAU, NDC and LTS hold the solved BAU builds; `base-check` also checks the NDC and LTS FINAL files and every case
  through the start year. Step 2.
- `stage3_apply.py`: `--hold-base-builds` (rule 8 on the NDC and LTS FINAL files after BAU is solved); the upper limit
  of a plant whose output costs nothing is the lower limit times `free_output_upper_factor` (`free_output_plants`).
  Steps 2 and 5.
- `lac_tables.py`, `stage3_run_all.bat`: `solver-runs` takes a list of scenarios and the batch file passes its
  arguments, so BAU FINAL is solved before the NDC and LTS FINAL files take its builds. Step 2.2.
- `scenario_rules.py`: route rule B (`apply_routes`, `route_rules`). Step 3.

## Checks and result tables

- `gates/results.py`: X11 (`backstop_idle`); X8 reads the published steps table.
- `gates/run.py`, `gates/standard.py`: R4 and R14 leave out the rule 8 build limits (maximum and minimum investment of
  every technology) of the files rule 8 writes (NDC and LTS FINAL, OPT, LTSOPT, the cases); R13 leaves out the rule 8
  build limits up to `scenario_start_year` (a solved no-limit base build written as a maximum is not a released
  limit); the provenance of R7 names the route rule.
- `gates/targets.py`: R9 at the final point: a renewable share above the published share passes where the base
  scenario of the model implies that share in the year (the scenario keeps the base share through rule 8); above it
  without such a base, or below it, it fails as before.
- `results_tables.py`: `backstop_activity.csv`; the data picks hold VariableCost and FixedCost.
- `test_gates.py` (+5 tests, 61 to 66: R14 rule 8 keys, X8 published step, X11, R9 floor kept by the base, R13 rule 8
  build limit up to the start year) and `test_stage4.py` (+6 tests, 21 to 27: hold_base, plant need, normal hydrology
  table, normal shares, route rule B, free output plants).
- `stage1_test_v16.py`: tests 4 and 8 read the projection from `cutoff_year` for a country with normal hydrology (the
  plateau rests on normal hydrology, not on the 2024 anchor). `stage3_test.py`: T4 expects the lower limit times
  `free_output_upper_factor` for a plant whose output costs nothing.
- `stage2_apply_v2.py` (also): when a country with normal hydrology has no correction rows, the forward rule starts at
  `cutoff_year` (Ecuador BAU lost its only correction row in step 4.4 and would otherwise skip the forward rule).
- `PIPELINE_WORKFLOW.md`: Stage 3 run order and the section on normal hydrology, rule 8, routes and free output.

## Stage outputs of the rerun (tracked)

- `_STAGE0_OUTPUT/` (SCENARIO_RULES_LOG.csv, STAGE0_CHANGES_DETAIL.csv, STAGE0_DENOMINATORS.xlsx, STAGE0_LOG.txt,
  STAGE0_RUN_STATUS.csv), `_STAGE1_OUTPUT/CONTROLLER_NEW_SCENARIOS.xlsx`, `_STAGE2_OUTPUT/CONTROLLER_NEW_SCENARIOS.xlsx`,
  `_STAGE3_RESULTS/stage3_results.xlsx`: written by the rerun of step 9. The B1 tables the compile rewrote were equal
  by key to the committed ones and were restored, with `SelectedResults.csv`.

## Job folder

- Brief copy, PROGRESS, REPORT, GAPS, this file; the tables of the steps and of the results point; gate folders
  `gates_b1`, `gates_final_stage3`, `gates_final_stage4`, `gates_results`; `scripts/` (the harness of LAC_RUN_FIX and
  this job's scripts; the machine file is not tracked). Stage logs stay out of git.
