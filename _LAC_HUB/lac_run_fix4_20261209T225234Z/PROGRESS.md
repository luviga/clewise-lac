# PROGRESS LAC_RUN_FIX4 20261209T225234Z

## Setup (done)
- Clone on job/lac-run at the head the brief names, remote at the same commit, status clean apart from untracked files.
- Job folder, brief copy, harness of LAC_RUN_FIX3 copied to scripts/ (machine.json untracked). Free disk 89 GB.
- Data files and extract pickles of LAC_RUN_FIX3 in the clone (279 files, 174 MB), the Ecuador BAU FINAL output with
  its extract pickle, and _STAGE0_OUTPUT copied to tmp/before.

## Step 0 (done)
- Tests (stage_logs/step0): test_gates 69, test_stage4 34, test_ao_safe_save 5, test_ao_cost_repair_manager 4,
  test_solve 7, stage3_test 11/11, stage1_test_v16 13/13, stage2_test_v2 hard 7/7 (soft T9 fails as before).
- before_values.csv from the LAC_RUN_FIX3 results: 560 rows.

## Step 1 (done)
- ecuador_capital_2025.csv: STOELE (cost group other, E1ELE to E2ELE, no losses, capital cost 55.97, life 15) builds
  306.822 units in 2025 (10,913.2 discounted, the whole of group other), PPHDAMPM (power plants, committed 0.0685).
- Chain: E3ELE demand 111.97 PJ (2025); every E1ELE plant at its Stage 3 upper limit; ELE_TRANS 0.9617 and ELE_DIST
  0.8777 losses; plants deliver about 1.4 PJ short, so the lossless STOELE takes 39.9 PJ (0.0383 x 39.9 = 1.53 PJ).
  Cause: stage2_apply_v2.needed_lower counts PPIBIM and PPILPG (no input or output fuel, emission-only) with delivery
  factor 1.0 (default), 3.096 PJ of the 2025 need; fix2 had 1.80 PJ of them (PPIBIM 0.49 from the Stage 0 share).
  Only Ecuador BAU, NDC, LTS have plants without a delivery factor (2025 to 2050).
- jamaica_capital_2025.csv: TM_HOU (housing, capital cost 75,946 per unit, 0.0065 new in 2025), T5ELECOM (life 1,
  rebuilt every year), T5ELERES (life 5, stock renewed 2026): input costs, lives and demand, not a rule.

## Step 2 (code done)
- normal_hydrology.py: rule_k_on, capacity_factor_cells, stage0_generation, rule_k, fossil_capacity_factor_floor;
  output_potential(cf_after); rule_a_inputs uses the potential after rule K. stage_controller.csv row
  fossil_capacity_factor_floor (source CR-DOCSE-2024). stage3_apply.py: capacity_factor_floor,
  write_capacity_factor_floor (every FINAL file).
- capacity_factor_floor.csv: 104 cells (CR PWRFOI 0.2936 to 0.4616 and PWRDSL 0.0803 to 0.217, HON PPCOK 0.80 to
  0.9479, GUA PPCOA 0.7951 to 0.7976 and later years); cf_floor_plants.csv: other fossil plants under the rule
  (DR 9, ECU 2, GUA 2, JAM 3) have no cell that falls.
- Tests in test_stage4.py: rule K toy, Stage 3 file holds the values, plant need (37 pass).

## Step 3 (code done)
- Fix E1 in stage2_apply_v2.needed_lower (delivery factor 0 for a plant without one, in a year with factors).
- Trials of Stages 1 and 2 (stage_logs/trial_K, trial_KE1, trial_KE2; controllers in tmp/trial): E1 and E2 4,200
  Ecuador keys, E3 312 (moves the purchase to 2027), E4 not applicable. ecuador_fix_choice.csv: E1 chosen.
- _STAGE2_OUTPUT holds the trial_KE1 controller (the rerun writes it again).

## Step 4 (done)
- results_tables.py: capacity_use.csv (capacity_use_rows; TotalCapacityAnnual added to the extract, cache read again
  when a variable is missing). gates/results.py: X13 (capacity_bought_without_use, WARN). thresholds
  join_capacity_use_tolerance 0.10, join_capital_min_musd 100; checks.csv row X13. test_gates 70 pass.
- x13_before.csv (scripts/x13_on_runs.py on the LAC_RUN_FIX3 base runs): CR PWRDSL and PWRFOI 2025, ECU STOELE 2025,
  HON PPCOK 2025 (4 rows). The repository keeps no generated check document besides checks.csv.

## Step 5 (done)
- git diff --name-only against the start commit: no compile input, no Stage 0 script or table (stage0_collect_outputs
  names Stage 2 in a comment only). No compile and no Stage 0 rerun.
- Suite at final: --b1-data-dir is the clone (the compiled files as B1 wrote them were not kept by LAC_RUN_FIX3; R7 is
  a WARN check).

## Step 6 (done)
- Harness: step9_stages.py (stash of the LAC_RUN_FIX3 Stage 3 outputs, s3_solve.py with reuse, final_vs_before
  before the BAU solves and after rule 8, stop on category other), step9_stage4.py (s4_solve.py with reuse,
  s4_compare before base-check). Before controllers of Stages 1 and 2 in tmp/before from the start commit.
- step9_stages.py: Stage 1 13/13, Stage 2 hard 7/7 (T9 soft as before), Stage 3 apply 18 OK (rule K lines),
  stage3_test 11/11, final_vs_before_stage3 and _hold: 0 keys of category other. BAU FINAL 4 solved OPTIMAL, 2 reused
  (RD, JAM). Suite final first run 6 R5 FAIL (rule 8 holds tiny Ecuador BAU builds: PPHRORPS 2023, PPWNDD and PPILPG
  2025-2026); register_fix3.py wrote 6 job register rows; suite final again 0 FAIL. NDC, LTS FINAL 8 OPTIMAL, 4
  reused. Emission cap, Stage 3 results done.
- Early X13 on the BAU runs: 0 rows (CR oil 2025 0.0126 and 0.0141 GW; ECU STOELE 0; HON PPCOK 0.0049 GW).
- Stage 4 (step9_stage4.py): JAM_TRANSPORT base 3 reused; apply OPT, LTSOPT, cases; s4_compare first 48 keys
  other (Honduras PPNGS TotalAnnualMaxCapacity of OPT and OPT cases 2039-2050: OPT never below the solved BAU
  capacity of this run); a checked category added (value equal to stage4_apply.solved_ceiling of the BAU FINAL
  capacity), then 0 other. base-check 116,029 met; suite final --stage4 0 FAIL; 56 solves OPTIMAL, 42 reused.
- Results (after_solves.py): results point 1 FAIL (X2 Guatemala LTS 2050 renewable share 0.7949 < 0.80 - 0.005),
  655 WARN; X13 0 rows; expected values 22 of 22 met. Tests at step 8 pass (70, 37, 5, 4, 7, 11/11, 13/13, 7 hard).
- Cause of X2: rule K gave Guatemala PPCOA its 2024 factor (0.7976 against 0.734 in 2050); the factor applies to new
  coal too, so in 2050 the solver builds coal and runs it to the Stage 3 upper band (NDC 2050 0.7955, LTS 0.7949).
  PPCOA was under the rule because its anchor share of a grown generation was above its potential; its own 2024
  output fits its capacity. Rule fix (once): the condition reads the plant's anchor-year output against its plateau
  year potential (CR PWRFOI, PWRDSL and HON PPCOK stay, 78 cells; GUA PPCOA leaves). test_stage4 37 pass.
  First-pass tables in first_pass/.
- gua_chain.py (second pass): Stages 1 and 2 as before; capacity_factor_floor 78 cells (CR PWRFOI, PWRDSL, HON PPCOK);
  Guatemala Stage 3 files byte for byte LAC_RUN_FIX3 (BAU, NDC, LTS reused from the stash); comparisons 0 other;
  suite final 0 FAIL; base-check 116,031 met; suite final --stage4 0 FAIL; 14 Guatemala Stage 4 solves OPTIMAL.
- Results (after_solves.py, final state): results point 0 FAIL, 655 WARN; X13 0 rows; expected values 22 of 22.
- Step 8: tests pass (70, 37, 5, 4, 7, 11/11, 13/13, 7 hard); models_table --check 0; diff --check clean; no em dash.

## Step 9 (running)
- Commits 1 to 3 made (code and tests; PIPELINE_WORKFLOW.md; stage outputs). REPORT, GAPS, CHANGES written.
- Next: job folder commit, push, PR body section LAC_RUN_FIX4, empty the temporary folder except downloads.
