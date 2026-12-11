# PROGRESS LAC_STRUCTURE_LAYOUT 20261210T203603Z

## Setup (done)
- New clone on branch job/layout from origin/main; start tree equals the brief's tree (main has not moved).
- Free space on C: 749 GB at the start.
- Job folder with the brief copy; scripts/machine.py and scripts/run_tests.py copied from the #32 harness;
  scripts/machine.json untracked (listed in .git/info/exclude).

## Step 0 (running)
- Tests and models_table --check running (stage_logs/step0).
- Paper drafts read by a helper (read-only) into the temporary folder.
- Step 0 counts: test_gates 70, test_stage4 37, test_ao_safe_save 5, test_ao_cost_repair_manager 4 (unittest OK),
  test_solve 7, stage1_test_v16 13 of 13, stage2_test_v2 7 hard (T9 soft fails, 68 rows, as before), stage3_test
  fails T1 only because a fresh clone holds no FINAL files; models_table --check exit 0.

## Step 1 (paper drafts read)
- Helper read the drafts (read-only): table list in the temporary folder (91 rows). Register still to write.

## Step 2 (commit 1 done; code in progress)
- Commit 1: 6,583 pure renames (moves.csv). Model paths stay relative to the area folder (paths table key areas),
  so registers, results_runs output paths and models.csv keep their text.
- config/execution/paths.csv; lac_tables folder_rel/folder/area; clewise/__init__ puts pipeline, results, workbooks
  on the import path; every moved module bootstraps the root; gates config folder_rel/area.
- Tests after the moves: test_gates 70, test_stage4 37, test_solve 7.

## Steps 2 to 5 code (commit 2, in progress; not committed yet)
- Twelve country-folder scripts reached the root by a fixed '..', '..' (sector A2 compilers and B1 runners,
  JAM_TRANSPORT B1): one more '..' each (path only). B2 results creators need an untracked module and write nothing:
  left out of the command (GAPS).
- Step 5 done: X13 FAIL (table, code, test); rule K sentence (numbers checked: operator 1,331.03 GWh; plants
  4.8909 PJ = 1,358.6 GWh; factors 0.4616 and 0.217); equal_rel_margin row read by the two margins and by the new
  writers; date writes removed (stage0_run log and batch header, Stage 1 and 2 README rows); openpyxl always stamps
  the save time, so workbooks are compared cell by cell; normal_shares, its test, its rows (32) and its writer gone.
- Registers: config/gates/registers/<name>_<n>_<origin>.csv (3 value, 3 published, copied unchanged);
  config/scenarios/scenario_differences.csv (7,206 tracked rows of the 17 job registers, computed rows left out,
  exact duplicates once); config/scenarios/register_measures.csv (the measure sentences of the computed rows); R5 reads
  results/scenario_difference_register.csv; results point reads results/results_summary.csv; R11 exempts the copied
  records (registers folder, Stage 2 corrections, scenario differences).
- Writers: stage4_apply register and tables; normal_hydrology tables; clewise/results sector_tables, reproduction,
  run_record; glpsol_wrap and pandas_compat under clewise/pipeline; run.py with 19 steps; run_settings.csv,
  model_emission_units.csv, published_sector_totals.csv (55 rows from the sector comparison), reproduction_rel_tol.
- Dry run on the #32 files copied into the clone (data files, LTS FINAL and BAU S0 outputs): register computed rows
  13,372 equal; pace 50, release 20, opt_build_limits 7,496, ltsopt check 198, capacity_factor_floor 78,
  cf_floor_plants 80 equal; rule_a_shares 200 of 202 equal (Guatemala PPCOA output_potential 2025 and 2026: the #32
  table was written before the rule K fix and not rewritten by its second pass).
- Next: suite at final, final --stage4 and results on the #32 files (running), then tests, commit 2, docs, push,
  proof run.

## Step 6 (done)
- Suite on the #32 files with the new registers and the computed register: final, final --stage4 and results 0 FAIL,
  59 count rows equal to #32 (0 changed).
- Tests (py -I run.py test): test_gates 70, test_stage4 36 (37 less the normal_shares test), test_solve 7,
  test_layout 4 (new), test_ao_safe_save 5, test_ao_cost_repair_manager 4, stage0_test 10, stage1_test_v16 13 of 13,
  stage2_test_v2 7 hard (T9 soft as before), stage3_test 11 of 11 (FINAL files of #32 copied in the clone).
- models_table --check 0; diff --check clean; no em dash in added lines; no tracked module names _LAC_HUB.
- Commits 1 to 3 made and pushed (moves; code; README and docs). Batch files cd to the root.

## Step 7 (running)
- Proof clone of the pushed branch in the temporary folder; py -I run.py --run-name proof --reference <#32 clone>
  --reference-results <proof clone>/_LAC_HUB/lac_run_fix4_20261209T225234Z (log in the temporary folder and in the
  proof clone's workspace/proof).
- Incident: the first proof run (started on the branch head with commits 1 to 3) compiled Costa Rica; its
  B1_Output_Params rows came out in another order than the committed files and its _0 data files in another block
  order than the #32 files (about 2,000 lines each, same values). Cause: the B1 runners build their tables from
  Python sets of names (list(set(...))), whose order follows the per-process hash seed; the #32 compile ran with a
  random seed, so no compile can give its bytes again. Stopped that run (its own process tree), added to run.py a
  fixed hash seed (run_settings.csv python_hash_seed 0) and, for --reference, a comparison by parameter and key when
  the bytes differ (stops on any value difference; results/checks/reference_files.csv lists every file and whether
  it matched in bytes or in values only). Commit pushed; second proof run started from a fresh clone.
- Second proof run: compile_energy and compile_models done (all 12 energy and 34 sector commands exit 0), then
  stopped at check_b1 with 1,484 R5 FAIL in seven energy and transport models. Cause: the scenario difference
  register of the run (results/) is written after the Stage 3 hold and after stage4_apply, so at b1 in a clean clone
  R5 found no register. Fix: run.py writes the register (tracked rows only at that point) before the b1 check;
  pushed; proof clone pulled; rerun with --from check_b1.
- Gate 1 (git status after the compile): 65 tracked files changed. 46 have the same rows as the committed file in
  another order (40 B1_Output_Params files, 6 RD_AFOLU A2_Output_Params files): random set order. 17
  SelectedResults.csv: written by glpsol from the model file at every solve (the scenario that writes last wins),
  read by nothing; differ from the committed file and from #32. 2 Blend_Shares_0.pickle (RD_AFOLU, HON_AFOLU):
  written by the runner with the scenarios of the run (BAU, LTS, NDC); the committed files hold scenarios of an
  older run (NDCcond, NDCincond; NDP); read by nothing; BAU (and NDC) entries equal. 1 RD_AFOLU
  B1_Output_Params/BAU/EmissionsPenalty.csv: 33 rows print 0 where the committed file prints 0.0 (same value).
  Gate 1 fails in bytes; recorded for REPORT.
- Rerun from check_b1: b1 0 FAIL (R8 93, S3 413, S6 514, as LAC_RUN_FIX3); Stages 0 to 3 done; final 0 FAIL (R8 73,
  S3 383, S6 510, X12 2, R7 0). Stopped at stage4_apply: base-check exit 1 (27 limits not met in the JAM_TRANSPORT
  OPT file, 5 in LTSOPT). Cause: stage4_run.py called solve.py and stage4_apply.py at the root, where they no longer
  are; the three JAM_TRANSPORT base solves failed (exit 2) and stage4_run took the status of the outputs the B1
  compile had left, so base-check read a BAU solution of the data before the scenario rules. Fix: stage4_run.py
  calls the two scripts beside it (2 lines); Stage 4 tests 36 pass; pushed; rerun with --from stage4_base.
- Rerun from stage4_base: three JAM_TRANSPORT base solves OPTIMAL; stage4_apply and base-check exit 0; final
  --stage4 0 FAIL (R8 469, S3 2,338, S6 2,894, X12 2, R7 0); 98 Stage 4 data files equal to #32 by value (order
  only); Stage 4 solves and results_tables done. Stopped at results: sector_tables.py passed a string to the GLPK
  output reader of stage3_results.py, which takes a path (the dry run had read the CSV outputs only). Fix: 1 line;
  sector_emissions gives 6,144 rows on the proof clone; pushed; rerun with --from results.
- Rerun from results: results_tables and sector_tables done; results check 0 FAIL (X1 619, X3 16, X8 2, X12 18);
  reproduction: 17 of 18 tables equal in every row; rule_a_shares 200 of 202 (the two Guatemala PPCOA rows known
  from the dry run). Stopped at record: the step listed the missing paper tables before it wrote run_record.csv.
  Fix: write the record first (3 lines moved); pushed; record step rerun: done.
- proof_checks.py: gate_counts 99 rows, all equal to the reference except R7 at final (114 to 0) and final --stage4
  (646 to 0), as the brief expects, and b1 r1_unchecked_scenario_years ECU_Energy 10 to 22 (an information count):
  with the full register of the run the count is 10; at b1 the register holds the tracked rows only, and the 12 cells
  are cells that rows of later rules cover (the LAC_RUN_FIX3 b1 check read the job registers with those rows).
  stage_outputs_check: 47 equal bytes, 4 workbooks equal cell by cell, STAGE0_LOG equal without its date line,
  STAGE0_CHANGES_DETAIL.csv same 15,379 rows in another order. sector_runs_check: 51 equal. Solves: 137 solve.py
  OPTIMAL (18 Stage 0, 18 FINAL, 3 base, 98 Stage 4), 72 B1 solves OPTIMAL (21 energy and transport, 51 sector).
- Hand checks: published_totals_comparison energy rows ECU-T020, HON-T008, JAM-T018 equal to paper_indicators
  energy_emissions and to the published values register; sector rows 54 of 55 equal to LAC_RULES_FIX2. JAM-LTS-p89
  (a reference projection) had no model scenario; its scenario is now the base scenario (1 cell of the new input,
  build script made to agree); pushed; rerun from results. sector_emissions: LAC_RULES_FIX2 now 348 of 348,
  GUA_FIX 198 of 198, HON_FIX 1,452 of 1,452, CR_FIX 1,105 of 1,155 (the 50 others are CO2E_ACCIONES of NDC and
  LTS, where the CR_FIX table kept the last of two runner rows, 0, and this table the first, the solved value),
  DR 138 of 297 and ECU 1,276 of 1,350 (rows LAC_RULES_FIX changed after those jobs; LAC_RULES_FIX2 now equals
  this table).
- Rerun from results after the input row: done to the record; JAM-LTS-p89 now set beside BAU; reproduction and
  check counts unchanged. proof_checks.py rerun. Tests on the branch head unchanged.

## Step 8 (done)
- results/ copied from the proof clone (35 new files and 4 stage outputs whose content changed; the 2 workbooks with
  metadata changes only keep their committed bytes); scanned for machine paths, dates and hash values (none);
  committed and pushed.
- Draft pull request #33 opened (gates at the top, body from CHANGES).
- REPORT written; GAPS (choices 20 to 24, unchecked, incidents) and CHANGES (fixes, results) finished.
- Job folder committed; temporary folder emptied.
