# CHANGES LAC_RUN_FIX 20261207T045249Z

Decisions D1 to D5 of 6 December 2026: every scenario equals BAU through 2026, smooth curves, LTS-OPT built from LTS
and released little by little like OPT from BAU, a 15-year release, NDC and LTS never above BAU.

## Tables

- `config/scenarios/rules/stage_controller.csv`: two rows of stage `all`: `scenario_start_year` 2026 (the last year in
  which every scenario equals BAU, D1) and `release_years` 15 (ASSUMPTION sentence: the floors that hold OPT on BAU
  and LTS-OPT on LTS fall in 15 equal yearly steps after the start year). Every rule of this job reads these two keys.
- `config/scenarios/rules/start_year_exceptions.csv` (new): the keys a policy scenario keeps different from BAU up to
  the start year because a published document dates them there. Eight rows: Guatemala NDC and LTS, ethanol E10 of
  2026 (GUA-T014, NDC 3.0), on the gasoline supply cost and emission factors the blend rule writes.
- `config/scenarios/opt_limit_classes.csv`: R06, R07 and R09 say how they are released after the start year
  (gradual floors, upper limits at once); OPT2 applies after the start year and never below the solved base capacity;
  OPT7 shares the group limit among the plants of the group on the menu, with the solved base build as a second term,
  and describes rule 8 (no building in the past).
- `config/scenarios/scenario_catalogue.csv`: the OPT row (rule 4 replaced by the gradual release, rules 2, 7 and 8)
  and the LTSOPT row (LTS with its measures, released from LTS by the OPT rules, emission limit after the start year).
- `config/scenarios/stage4_cases.csv`: a case keeps the values of its base scenario through the start year.
- `config/gates/thresholds.csv`: `x6_identity_rel_tol` 0.005 and `x9_unused_share` 0.01 (ASSUMPTION sentences);
  `p1_raise_rel_tol` 1e-5 (ASSUMPTION: limits written from solved values carry the 6 printed digits, so P1 does not
  raise a floor on a shortfall below this share).
- `config/gates/checks.csv`: rows R14, X6, X7, X8, X9, X10; X1, R4, R13 and P1 rows say what changed.

## Rules (scripts)

- `lac_tables.py`: `blend_shares` starts a policy blend line at the start year from the BAU share (a share dated by a
  source up to the start year stays); `apply_start_year_rule` (with `_copy_years`) is the runners' start-year rule:
  every value up to the start year takes the BAU value, except the exceptions table, and LTS takes NDC after the start
  year through `lts_equals_ndc_until`; `policy_start_year`, `start_year_exceptions`, `is_start_year_exception`,
  `model_of_folder`.
- The seven B1 runners (`B1_Base_Scenarios_Adj_Parallel*.py` of CR_ENERGY, RD_ENERGY, ECU_Energy, GUA_ENERGY,
  HON_ENERGY, JAM_ENERGY, JAM_TRANSPORT): call `apply_start_year_rule` before they print; a linear vehicle adoption or
  mode shift line of a policy scenario starts at the start year at the earliest (`policy_start_year`), from the BAU
  share of that year (adoption anchor). Rule of step 2.3.
- `scenario_rules.py`: the history rule holds through `scenario_start_year` (was `history_end_year`) and keeps the
  keys of the exceptions table. Rule of step 2.3.
- `stage3_apply.py`: `start_year_rule`: a policy FINAL file takes the BAU FINAL values through the start year
  (controller rows of 2025 and 2026 included), exceptions kept. Rule of step 2.3.
- `stage0_collect_outputs.py`: `delivery` measures, for each Stage 0 solve, the electricity each plant delivers after
  transmission and distribution and the plant need (delivered electricity less the non-plant supply at its anchor-year
  share); written to `STAGE0_DELIVERY.csv` and to columns of `STAGE0_DENOMINATORS.xlsx`. Rule of step 3.3.
- `stage2_apply_v2.py`: `needed_lower` gives the plants, in every year after `history_end_year`, lower limits that
  deliver the plant need with the controller shares (one factor for all plants of the year, so the shares and the
  renewable targets are kept). Rule of step 3.3: the generation the shares multiply is the generation the demand needs.
- `stage4_apply.py`: OPT from BAU and LTSOPT from LTS with their solved outputs; gradual release (`release_factor`);
  rule 8 (build limits up to the start year from the solved base); rule 7 per plant; rule 2 never below the solved
  base capacity; LTS-OPT emission limits after the start year written with the file; cases change only after the
  start year; `base-check` command; `solved_ceiling` (a limit written from a solved value: raised by the larger of half
  a printed unit and `solver_abs_tol`, rounded up at the sixth digit); `fmt` keeps small values exact.
- `stage4_run.py`: docstring of the ltsopt-limits step (the limits are now written by `stage4_apply.py ltsopt`).
- `stage0_run.py`, `stage0_run_all.bat`, `stage0_run_all.sh`, `stage3_run_all.bat`: Stage 0 writes the tracked batch
  and shell text (one `solve.py` call per run); no `pause` at the end of the batch files.
- `stage3_test.py`: `controller_slice` is the function of `stage3_apply.py` (LTS-equals-NDC rule).

## Checks and result tables

- `gates/standard.py`, `gates/run.py`: R14 (start-year identity of every scenario and case against the file it starts
  from, b1 and final, Stage 4 included); the Stage 4 source of LTSOPT is LTS; R4 leaves out the rule 8 build limits;
  R13 reads LTSOPT against LTS.
- `gates/layers.py`: P1 raises no floor for a shortfall below `p1_raise_rel_tol` of the requirement and never for a
  technology that charges or discharges storage.
- `gates/results.py`: X6, X7, X8, X9, X10; X1 leaves the X8 pairs to X8.
- `results_tables.py`: `fuel_balance.csv`, `capacity_left_out.csv` (the plants X5 reads leave the new capacity columns
  and indicators), `smoothness.csv`; the extract keeps the demands of the data file.
- `test_gates.py` (+10 tests: R14 two, X6 to X10 five, R4, R13, P1) and `test_stage4.py` (+8 tests and the earlier
  tests pinned to their own start year).
- `PIPELINE_WORKFLOW.md`: OPT and LTS-OPT definition (rules 2, 4, 7, 8), base-check, run order, start year, plant need,
  result checks and tables.

## Tracked outputs of the rerun

- `_STAGE0_OUTPUT`, `_STAGE1_OUTPUT`, `_STAGE2_OUTPUT`, `_STAGE3_RESULTS`: written by the rerun (with
  `_STAGE0_OUTPUT/STAGE0_DELIVERY.csv` new).
- `B1_Output_Params/NDC` and `/LTS` of the seven models (90 tables) and `Blend_Shares_0.pickle` of Guatemala and
  Honduras: written by the B1 runners under the start-year rule (step 2.3); the BAU tables are equal by key to the
  commit and were restored.

## Job folder

- Brief copy, PROGRESS, REPORT, GAPS, CHANGES, the tables of the steps, the gate folders of each point and the scripts.
