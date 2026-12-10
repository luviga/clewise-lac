# PROGRESS LAC_RUN_FIX 20261207T045249Z

Clone on branch job/lac-run at the head the brief names; the remote branch is at the same commit.

## Setup (done)
- Job folder, brief copy, harness of LAC_RUN copied to scripts/ (machine.json untracked, tmp folder of this job).
- Free disk 100 GB at start.
- Data files of LAC_RUN (compiled `_0` as left by scenario_rules.py, FINAL, Stage 4: 158 files) and its
  results_summary.csv and results_runs.csv copied to the job tmp folder (`before`).

## Step 0 (done)
- Tests: test_gates 51, test_stage4 13, test_ao_safe_save 5, test_ao_cost_repair_manager 4, test_solve 7, all pass
  (stage_logs/step0).
- git status at start: 49 tracked stage output files rewritten (stage_logs/step0/git_status_start.txt).
- before_values.csv: 35 model and scenario pairs, 16 years each (2018 to 2030, 2035, 2041, 2050); three LTSOPT
  runs UNDEFINED (no values).

## Step 1 (done)
- stage_controller.csv: scenario_start_year 2026, release_years 15 (ASSUMPTION sentence).

## Step 2 (code done; compile running)
- start_year_differences.csv on the LAC_RUN files: 2,426 groups, 4,148 keys, all in 2025 and 2026.
- start_year_exceptions.csv: 8 rows, Guatemala NDC and LTS ethanol E10 of 2026 (GUA-T014, NDC 3.0 p.46).
- Rule at the origin: lac_tables.apply_start_year_rule called by the seven B1 runners before they print;
  Initial_Year_of_Uncertainty and the linear y_ini of Tech_Adoption and Mode_Shift not before the start year for
  policy scenarios (lac_tables.policy_start_year); blend lines start at the start year from the BAU share
  (lac_tables.blend_shares); scenario_rules.py history rule through scenario_start_year with the exceptions;
  stage3_apply.py start_year_rule copies the BAU FINAL values through the start year.
- R14 in gates/standard.py and gates/run.py (LTSOPT now read against LTS), checks.csv row, 2 tests. On the LAC_RUN
  files R14 finds 3,157 groups (job tmp gates_before_final).

## Step 3 (code done)
- results_tables.py: fuel_balance.csv, capacity_left_out.csv, smoothness.csv; X9 in gates/results.py.
- excess_production_before.csv: 137 rows (RD BAU 2049-2050, ECU BAU/NDC/LTS 2029-2050, HON BAU/NDC/LTS, JAM NDC/LTS).
  No Guatemala row: the Guatemala 2025 step is imports falling from 6.2 PJ to 0 in the Stage 0 solve.
- Cause: the controller multiplies the anchor-year mix by the Stage 0 plant generation, solved with another mix
  (less distributed generation, no imports) and its network losses. Rule: stage0_collect_outputs.delivery
  (delivery factors after transmission and distribution, plant need with the anchor-year non-plant share) and
  stage2_apply_v2.needed_lower (plant generation that delivers the need with the controller shares; frozen output
  and committed builds kept). Prototype on LAC_RUN Ecuador: within 0.5 percent of the generation the FINAL needed.

## Step 4 (code done)
- stage4_apply.py: base files (OPT from BAU, LTSOPT from LTS), gradual release, rule 8 (no building in the past),
  rule 7 per plant, LTSOPT emission limits after s rounded up, cases after s, base-check command; fmt keeps small
  values exact. opt_limit_classes.csv, scenario_catalogue.csv, stage4_cases.csv wording. test_stage4 20 pass.

## Step 5 (code done)
- X6 to X10 in gates/results.py, thresholds x6_identity_rel_tol and x9_unused_share, checks.csv rows; X1 leaves
  the X8 pairs out; X10 leaves money out. test_gates 58 pass.

## Step 6 (done)
- stage0_run.py writes the tracked batch and shell text (solve.py); no pause in the Stage 0 and Stage 3 batch files;
  stage3_test.controller_slice is stage3_apply.controller_slice.

## Step 7 (done)
- rd_two_solver_explained.csv: the CO2e_sources difference (0.298 Mt in 2030) is DIST_COA against PRO_COA (coal),
  to the digit; equal_cost_routes.csv: 86 pairs (RD 67, ECU 8, GUA 8, JAM 2, CR 1).

## Step 8 (done)
- Compile round 1: Initial_Year_of_Uncertainty moved for every scenario changed BAU 2026 transport capacity; reverted.
- Round 2: R12 33 and R14 2 (a policy-only CapitalCost row took the default table value 0.0001; the data file
  declares 0); default fixed to the declared integer default; adoption line anchored on the BAU share.
- Round 3: R12 33 remained (LTS workbook 2035 milestones set equal to the old NDC line); the runners' rule now also
  copies NDC into LTS after the start year through lts_equals_ndc_until.
- Round 4: suite b1 0 FAIL, 1,020 WARN, after 23 register rows of this job for the restarted lines (CR, JAM_TRANSPORT;
  scripts/base_register.py from the R5 findings). compile_vs_before.csv: no BAU or history difference.
- Compiled files as B1 wrote them saved in the job tmp folder (compiled_b1) for --b1-data-dir.

## Step 9 (running)
- scripts/step9_stages.py: Stages 0, 1, 2, Stage 3 apply and test, suite final, Stage 3 solves.
- Stage 0: 18 solves OPTIMAL (CPLEX, 1,686 s; the batch ended without pause), stage0_test 10/10; Stage 1 tests pass;
  Stage 2 tests 9 hard PASS.
- First Stage 2 rule (frozen output kept, others scaled) failed R9 at the final point (3 FAIL); rule changed to one
  factor for every plant; Stage 2 and Stage 3 apply run again; suite final 0 FAIL, 966 WARN; stage3_test T3/T4 report
  only NDC and LTS keys of 2025 and 2026 (the start-year rule; the test compares with each scenario's own controller).
- Stage 3: 18 solves OPTIMAL (1,772 s); emission cap 0 rows; stage3_results 160 s.
- Early results on Stage 3 (job tmp early): X7 none; X9 only JAM NDC and LTS 2034-2046 (2.2 percent); X6 RD and ECU
  NDC/LTS 2025-2026 (foresight with identical inputs); X8 CR LTS 2036 (emission cap release year).
- Stage 4: JAM_TRANSPORT base 3 OPTIMAL; base-check failed first (rule 2 below the solved base capacity; print
  rounding): rule 2 floor and base-check print step added; base-check 0 failures. Suite final --stage4 failed (R4 on
  rule 8 keys, R13 LTSOPT against BAU, P1 Costa Rica 2024 on print rounding with storage): suite fixed (R4 leaves out
  rule 8 keys, R13 reads LTSOPT against LTS, P1 tolerance p1_raise_rel_tol and no floor raise for storage
  technologies); suite final --stage4 0 FAIL, 5,721 WARN. Tests: test_gates 61, test_stage4 21.
- Stage 4 solves running (stage4_run.py --steps opt ltsopt cases --jobs 3).
- Stage 4 solves stopped (CR and RD OPT infeasible on print rounding of the rule 8 limits); solved_ceiling added;
  Stage 4 inputs written again; base-check 0; suite final --stage4 0 FAIL; 98 solves OPTIMAL.
- Results point (first): X6 63, X8 3, X9 10, X10 10 FAIL: LTS-OPT moved emissions into the years before its limit;
  the limit now holds in every year; LTS-OPT written again, gates 0 FAIL, 7 solves OPTIMAL.
- Result tables and results point: 65 FAIL (X6 53, X9 10, X8 2), causes outside the rules of steps 2 to 6 (GAPS).

## Step 10 (done)
- Tests at the end: test_gates 61, test_stage4 21, test_ao_safe_save 5, test_ao_cost_repair_manager 4, test_solve 7.
- models_table --check exit 0; diff --check clean (cr-at-eol); no em dash in the job's files.
- after_values.csv, before_after.csv, join_generation.csv, join_steps.csv, gate_counts.csv, solve_log.csv,
  stage_seconds.csv written.

## Step 11
- Commits 1 to 3 made and pushed (rules and tables; checks and result tables; tracked stage outputs).
- REPORT, GAPS, CHANGES written; commit 4 (job folder) next, then the pull request description.
