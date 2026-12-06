# PROGRESS LAC_RUN 20261206T022530Z

Clone on branch job/lac-run from origin/main; the start tree is the one the brief names (main had not moved).

## Setup (done)
- Job folder, brief copy, harness of the LAC_ALIGN job and results_tables.py of the LAC_ENERGY_FIX job copied to scripts/.
  b1_driver.py and phaseC_run_c.py taken in their newer LAC_STAGE4_INPUTS versions; keydiff.py of LAC_STAGE4_PACE.
- scripts/machine.json (untracked, .git/info/exclude): interpreter, glpsol, cplex, tmp = the job's own tmp folder.
- machine.py: CPLEX key and solver_env() (glpsol and CPLEX folders first on PATH); full_run.py and stage_runner.py use it
  and set LAC_SOLVE_LOG to stage_logs/solve_log_raw.csv. stage_runner.py keeps the tracked stage0_run_all.bat and
  puts it back after stage0_run.py (which rewrites it with direct glpsol lines).
- Machine: 8 logical processors, 64 GB memory (33 GB free at start), 137 GB free on C:.

## Step 0 (done)
- Tests: test_gates 48 passed, test_stage4 13, test_ao_safe_save 5, test_ao_cost_repair_manager 4 (logs stage_logs/step0).
- baseline_files.csv: 21 compiled, 18 FINAL, 77 Stage 4 files present; the 21 OPT case files are new in this run.

## Step 1 (done, commit 1 made)
- config/execution/solver.csv, solve.py, test_solve.py (7 tests pass), tests/solve/, batch solver lines.
- B1 outputs: no step reads one (Stage 0 renames the copied B1 output to its own name and its solve overwrites it;
  Stage 3 copies BAU_0_output.txt into FINAL folders but reads only the FINAL output).

## Step 2 (done): two-solver gate PASS, solver stays cplex
- DR BAU FINAL: GLPK OPTIMAL 160443.1312 (82 s), CPLEX OPTIMAL 160443.2747 (136 s), relative difference 8.94e-7 <= 1e-6.
- After the gate: solve.py prints the objective with GLPK's 10 digits and reads the .sol with a line pattern
  (rerun on the same file: output identical but for the objective line format).

## Step 3 (running): A2 and B1 of six energy models (full_run.py compile --a2b1-only --phase-c), then JAM_TRANSPORT (sector_run.py)
- B1 rewrites tracked B1_Output_Params CSV files and Ecuador SelectedResults.csv: compare by key, then restore.

## Code written while the compile runs (not yet committed)
- stage4_run.py, results_tables.py (root), technology_types.csv rows plant_group and cost_group,
  config/results/country_totals.csv, gates/results.py (model and case keys, X5), checks.csv X5, test_gates.py (51 pass).

## Step 3 (done)
- A2 and B1 of six energy models 1,309 s, 18 B1 solves OPTIMAL (GLPK, the runners' own call); JAM_TRANSPORT A2 and B1
  71 s, 3 B1 solves OPTIMAL; its B2 step failed (untracked module local_dataset_creator_0 missing), not needed.
- Tracked files the compile rewrote: 33 B1_Output_Params CSV equal to the commit by key, 2 SelectedResults.csv;
  all 35 restored (compile_tracked_rewrites.csv).
- compile_vs_baseline.csv: 21 files differ in bytes, 0 keys differ; each holds exactly the baseline's lines in another
  slice order. Non-input difference: run continues.
- gates b1 (seven models): 0 FAIL, 1,496 WARN; equal to the reference in every row (gate_counts.csv).

## Step 4 (running): Stages 0, 1, 2 via stage_runner.py (LAC_RUN=run)
- Stage 0: 18 solves OPTIMAL with CPLEX through solve.py, 03:04:48 to 03:40:08 (2,120 s). The batch then waited on its
  final `pause` (the background shell's stdin never closes) until its cmd process was stopped by PID at 04:05; the
  runner's step record shows that kill as exit 4294967295. stage_runner.py now gives every step an empty stdin.
- stage0_collect_outputs 18 OK; stage0_test 10/10; Stage 1 tests 13/13; Stage 2 tests 7/7 hard PASS.
- Tracked pipeline outputs (_STAGE0_OUTPUT and later) are rewritten by the run and left in the working tree for the
  review, not committed.

## Step 4 Stage 3 (running): apply and test
- Stage 3: stage3_apply 1.5 s; stage3_test 10 of 11 PASS, T3 FAIL on one key (RD LTS PPCOA 2025: the file holds the NDC
  value by the LTS-equals-NDC rule; stage3_test.py compares with the LTS controller row). gates final (with
  --b1-data-dir of the pre-rule compiled files, see GAPS) 0 FAIL, 970 WARN. 18 FINAL solves OPTIMAL (2,096 s);
  emission cap: 0 rows, nothing solved; stage3_results 219 s.
- final_vs_baseline: 18 files, 6,632 keys differ, all activity limits Stage 3 writes; 0 unexplained.

## Step 5 (running)
- stage4_apply opt, ltsopt, three cases on BAU NDC LTS OPT: 98 files in 8 s.
- pace_limits_by_group.csv: 50 groups, 12 limits moved (pace_limits_compare.csv).
- Register rows for the 21 OPT case files (stage4_register_opt_cases.py, 165 rows). gates final --stage4: 0 FAIL,
  5,713 WARN (+987 = the OPT case files), R13 no finding.
- stage4_run.py --steps base opt ltsopt-limits --jobs 3 running.
- Incident: the first stage4_run start lacked LAC_SOLVE_LOG; stopped by PID within a minute (3 JAM_TRANSPORT solves
  in progress) and started again with it.
- stage4_run base, opt, ltsopt-limits: 10 solves OPTIMAL, limits written for six countries.
- ltsopt_limits_check.csv: every energy_cap label and year after 2024 equal to the solved LTS (213 rows);
  JAM_TRANSPORT keeps the no-limit default.
- stage4_run ltsopt cases --jobs 3 running (91 solves). Trial results_tables + results point on the first 28 runs:
  0 FAIL.
- stage4_run ltsopt and cases: 84 case solves OPTIMAL; LTSOPT OPTIMAL for DR, GUA, HON, JAM_TRANSPORT;
  LTSOPT UNDEFINED (infeasible, conflict files beside the outputs) for CR, ECU and JAM_ENERGY. Each conflict holds
  one year (CR 2050, ECU 2049, JAM 2053): the AnnualEmissionLimit row of that year (the solved LTS emissions as the
  LTS output prints them, 6 significant digits), the emission accounting and the demands of that year (ECU and JAM
  also refinery activity upper limits). Diagnostic in the job tmp folder (not in the repository): the same three files
  with each limit raised by one unit of its sixth digit, solved with solve.py.

## Step 6 (running)
- results_tables.py into the job folder (--jobs 3, --pace).
- LTSOPT diagnostic (job tmp folder): with every emission limit raised by one unit of its sixth digit the three
  solves stay infeasible in the same year, so print rounding is not the cause. LTSOPT takes the final energy demands
  of OPT, and in the conflict year these are about 11 percent above the LTS demands (CR E5COMELE 2050: 22.8529 OPT,
  20.5676 LTS; ECU E5INDDSL 2049: 39.12 and 35.34; JAM E5INDBAXFOI 2053: 8.44 and 7.60); the fossil demands with one
  supplying technology then emit more than the solved LTS emissions of that year. Reported, inputs not changed.
- solve_log.csv (158 solves: 21 B1 glpk, 18 Stage 0, 18 Stage 3, 101 Stage 4) and stage_seconds.csv written.
- results_tables.py: 119 runs read (116 OPTIMAL, the 3 infeasible LTSOPT skipped); results_summary.csv 3,798 rows,
  paper_indicators.csv 426,773, technology_activity.csv 64,344, build_limit_binding.csv 836.
- Results point: 0 FAIL, 918 WARN (X1 736, X3 182; X2, X4, X5 no finding). gate_counts.csv row group results.
- Disk 76 GB free: the 19 untracked solver outputs over 500 MB deleted after extraction (87 GB free).

## Step 7 (done)
- PIPELINE_WORKFLOW.md sections Stage 4 run order, Solver, Result tables (in commit 2).

## Step 8 (done)
- test_gates 51, test_stage4 13, test_ao_safe_save 5, test_ao_cost_repair_manager 4, test_solve 7: all pass.
- models_table --check exits 0; diff --check clean; no em dash added; diff of the branch against main holds only the
  files the brief allows (16 paths).

## Step 9
- Commit 2 made; branch pushed; draft pull request #32 opened. REPORT, GAPS, CHANGES written; commit 3 (job folder).
