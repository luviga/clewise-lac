# PROGRESS LAC_RUN_FIX3 20261208T035915Z

## Setup (done)
- Clone on job/lac-run at the head the brief names, remote at the same commit, status clean apart from untracked files.
- Job folder, brief copy, harness of LAC_RUN_FIX2 copied to scripts/ (machine.json untracked). Free disk 106 GB.
- Data files and extract pickles of LAC_RUN_FIX2 in the clone (281 files, 174 MB) and _STAGE0_OUTPUT copied to tmp/before.

## Step 0 (done)
- Tests: test_gates 66, test_stage4 27, test_ao_safe_save 5, test_ao_cost_repair_manager 4, test_solve 7, all pass;
  stage3_test T3 and T4 FAIL (148 and 226 keys, start year rule), others pass (stage_logs/step0).
- before_values.csv from the LAC_RUN_FIX2 results: 560 rows.

## Step 1 (done)
- join_cause.csv: 26 plants (J1, J2 and every BAU plant moving more than 25 percent and 0.3 PJ, 2024 to 2025, LAC_RUN_FIX2);
  16 with the Stage 0 anchor share more than 0.002 off the solved 2024 share. Cause: Stage 1 reads column E of the
  recommended shares (max of the lower limit share and the full-capacity share, scaled), not the history output.

## Step 2 (code done)
- normal_hydrology.py: anchor_activity, hydro_normal_pj, hydro_split, rule_a_shares, rule_a_fixed, rule_a_inputs.
- Stage 1: plateau years and projection start from rule A; hydro freeze split by 2024 output.
- Stage 2: hydro freeze from rule A; a correction row before cutoff_year no longer moves the forward rule start;
  partial correction rows of plateau years give their difference to the fossil plants (Guatemala hydro 2025).
- stage1_test 8 starts from cutoff_year with normal hydrology (CR fossil holds the hydro difference).
- Trial on the LAC_RUN_FIX2 Stage 0 outputs: stage1_test 13/13, stage2_test hard 7/7 (T9 soft as before, T12 0).
## Step 3 (code done)
- X12 in gates/results.py (results point) and join_rule_inputs (final point, input form); checks.csv row; thresholds
  join_min_pj, join_ratio_tolerance, join_share_tolerance; config/gates/join_committed_builds.csv header only (no
  committed build of 2025 or 2026 needs more than its group record). results_tables.py: new_capacity_gw column.
- X12 on the LAC_RUN_FIX2 results: 391 FAIL (as expected). Input form on the trial Stage 2: 0 FAIL, 2 WARN (GUA hydro rows).
- stage3_test T3, T4: base rows up to scenario_start_year; all 11 pass on the LAC_RUN_FIX2 state.
## Step 4 (done)
- dry_factor_min_operator_years 10 (controller); dry_hydro_factors.csv: HON 0.6765 and JAM 0.5276 (Ember), others operator.
- Tests: test_gates 69, test_stage4 33.

## Step 5 (done)
- Compile A2 and B1 of the six energy models (1,516 s, 18 B1 solves OPTIMAL) and JAM_TRANSPORT (BAU, NDC, LTS OPTIMAL).
- 31 rewritten B1 tables equal by key and 2 SelectedResults files: restored (compile_tracked_rewrites.csv).
- Suite b1: 0 FAIL, 1,020 WARN. compile_vs_before.csv: 0 differing keys (steps 2 and 4 act after the compile);
  FINAL files are compared before their solves in step 6 (final_vs_before.csv).
- Compiled files in tmp/compiled_b1 (suite provenance) and tmp/compiled_rules (scenario rules applied, compared).
## Step 6 (running)
- step9_stages.py tmp/compiled_b1 started (Stages 0 to 3).
- Stage 0: 18 solves OK (2,261 s), stage0_test 10/10. Stage 1 test 13/13. Stage 2 hard tests 7/7 (T9 soft as before).
- Stage 3 apply 18 OK; stage3_test 11/11 (T3, T4 pass). final_vs_before.csv: 0 keys outside the step 2 categories.
  join_rule_overrides.csv: the two Guatemala 2025 hydro correction rows. history_years_check.csv: 0 cells differ.
- BAU FINAL 6 OPTIMAL (616 s). Hold 60 s. Suite final first run 66 FAIL, all R5: technologies that gain a key under
  rule A (rule 8 holds new BAU builds, e.g. CR oil 2025-2026; policy activity cells where BAU moved). register_fix3.py
  wrote 66 job register rows; suite final again 0 FAIL, 968 WARN.
- step9_stages.py --from s3_policy (NDC, LTS FINAL solves, cap, results).
- NDC, LTS FINAL 12 OPTIMAL (1,325 s); emission cap; Stage 3 results. Two-solver RD BAU FINAL: GLPK 156,351.9586,
  CPLEX 156,352.1053 (9.38e-7, pass); rd_two_solver_after.csv 264 rows, largest 0.18 kt, 0 fail.
- Early results point (base scenarios, tmp/early): 15 X12 FAIL: CR PWRBMS 2025 (2024 output 0.857 PJ against the Stage 0
  anchor 0.453; 2024 not fixed by the inputs), new capacity above record: CR oil 0.975 GW 2025 and 0.261 GW 2026, ECU oil
  0.305 GW 2025, RD hydro 0.144 GW 2025. Cause in rule A (step 2): the fossil fill and normal hydro ask more than the
  capacity in service gives (CR oil residual capacity also falls in 2025).
- Rule fix (once, brief step 6): normal_hydrology.rule_a_capped / output_potential / rule_a_year: hydro at most its
  potential (2024 capacity of the Stage 0 BAU solve less residual retirements plus committed builds, x CF x AF x CAU),
  fossil fill within fossil potential, then fossil with room, hydro with room, other plants. Hydro freeze capped at the
  potential of cutoff_year. Test test_rule_a_within_output_potential (test_stage4 34). Stage 1 13/13, Stage 2 hard 7/7.
- Re-solve of the chain of every model (all six change): step9_stages.py --from stage3a. First-pass tables in
  tmp/first_pass.
- Re-solve: stage3_test 11/11; final_vs_before 0 other keys; BAU FINAL 6 OPTIMAL; suite first 7 R5 FAIL (new rule 8
  builds), register_fix3 7 rows, suite final 0 FAIL 968 WARN; NDC, LTS FINAL 12 OPTIMAL; cap; Stage 3 results.
- Early results point 2 (tmp/early2): 3 X12 FAIL, all CR oil new capacity 2025 0.624 GW > record 0.2408 GW (BAU, NDC,
  LTS): second failure, reported, not patched (CR residual oil capacity falls in 2025; keeping the 2024 oil share needs
  the retired capacity replaced). 3 X12 WARN: GUA natural gas 2026 0.0437 GW, a group without record (committed build
  of the BAU inputs, no source id found: not listed in join_committed_builds.csv).
- Stage 4: step9_stage4.py started.
- Stage 4: base-check, suite final --stage4 0 FAIL 5703 WARN, 101 solves OPTIMAL (stage_logs/stage4_solves.csv).
- Results tables (results_tables.py into the job folder) running; Dominican two-solver test rerun on the current BAU
  FINAL file running (first-pass result kept as two_solver_test_first_pass.csv, two_solver_compare_first_pass.csv).
- Stage 4 done: 101 solves OPTIMAL. Results tables written; results point 17 FAIL (all X12, CR oil 2025, second
  failure, reported) and 655 WARN. Two-solver test rerun on the final RD BAU FINAL file: pass (9.38e-7).
- after_values, before_after, expected_values (16 of 17 met), join_tables, growth_2025_vs_record, gate_counts,
  solve_log and stage_seconds (solve_log3.py), report tables written. Final tests pass; models_table --check 0;
  diff --check clean; no em dash.
- REPORT, GAPS and CHANGES written. Commits 1 to 3 made (code and tests; PIPELINE_WORKFLOW.md; stage outputs).
- Next: job folder commit, push, PR body section LAC_RUN_FIX3, empty the temporary folder.
