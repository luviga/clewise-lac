# PROGRESS LAC_RUN_FIX2 20261207T152529Z

Clone on branch job/lac-run at the head the brief names; the remote branch is at the same commit; git status clean
apart from untracked files.

## Setup (done)
- Job folder, brief copy, harness of LAC_RUN_FIX copied to scripts/ (machine.json untracked).
- Free disk 84 GB at start.
- Data files of LAC_RUN_FIX (compiled, FINAL, Stage 4 data files and extracts: 393 files, 298 MB) and its tables
  copied to the job tmp folder (`before`).

## Step 0 (done)
- Tests: test_gates 61, test_stage4 21, test_ao_safe_save 5, test_ao_cost_repair_manager 4, test_solve 7, all pass
  (stage_logs/step0).
- before_values.csv from the LAC_RUN_FIX results: 560 rows.

## Step 4.1 (running)
- Three background research agents source the operator records (CR+GUA, HON+DR, ECU+JAM) into the tmp folder
  (downloads/ and sourcing/).

## Step 1 (code done)
- backstop_cause.csv: 12 rows, GUA LTS and its fuel_high and fuel_low cases, 2047 to 2050, BACKSTOP gives E3ELE
  0.35 to 3.00 PJ; P propagation with the backstop at 0 reproduces the gap to the digit. Cause: the LAC_RUN_FIX plant
  need rule held imports (IMP_ELE) at their 2024 share (12.4 percent) of delivered electricity, above their 17.03 PJ
  activity limit. The LTS dry hydro case did not use the backstop (objective 278,591).
- Rule: stage0_collect_outputs.delivery counts non-plant supply only up to its limits, never a backstop
  (_supply_limits); new key backstop_cost_at_or_above in thresholds.csv. GUA LTS 2050 plant need 212.56 -> 226.19 PJ;
  BAU unchanged.
- X11 in gates/results.py, checks.csv row; results_tables.py writes backstop_activity.csv. On the LAC_RUN_FIX outputs
  X11 finds the 3 runs (job tmp rt_before, gates_results_before).
## Step 2 (code done)
- stage4_apply.hold_base (rule 8, every technology, max = solved_ceiling, min = solved_floor) used by OPT and LTSOPT
  rule 8, by the cases on BAU, NDC, LTS, and by stage3_apply.py --hold-base-builds (NDC, LTS FINAL).
- Run order: lac_tables solver-runs takes scenarios; stage3_run_all.bat passes its arguments (BAU first).
- base-check also checks NDC, LTS FINAL and the cases through the start year against the solved BAU.
- Suite: R4 and R14 leave out the rule 8 keys (max and min investment, any technology) of the files rule 8 writes.
- Job register script (stage4_register_fix.py) writes rule 8 rows for NDC and LTS too.
- Tests: test_gates 63, test_stage4 23.
## Step 3 (code done; Rule B table waits on the DR energy balance)
- route_decision.py on the 86 pairs: Rule A applies to none (no pair with equal combustion factors on different
  labels); Rule B candidates RD PRO_COA (coal) and EXTT_CRU (crude), domestic routes (table rows
  domestic_production_prefix PRO_, EXTT_; fugitive_token FUG). The DR agent sources the CNE balance.
- scenario_rules.py route rule (config/scenarios/rules/route_rules.csv, to write); suite provenance names it.
## Step 4 (code done; records of CR, GUA, ECU, JAM in; HON, DR running)
- normal_hydrology.py (tracked): builds inputs/history/normal_hydrology.csv and the operator columns of
  dry_hydro_factors.csv; hydro_freeze_pj and normal_shares used by Stage 1 and Stage 2; groups table
  inputs/history/normal_hydrology_groups.csv (fossil thermal total of Ecuador; Jamaica net billing with solar).
- Stage 1: plateau years and the projection anchor from normal shares; hydro freeze normal. Stage 2: plateau years
  take Stage 1 shares, hydro freeze normal after the boundary. Controller rows normal_hydrology_first_year 2015,
  normal_hydrology_last_year 2024.
- build_records.py (job): records and sources tables from the agents' files, numbers parsed, Ember cross-check.
- 4.4: correction_csv_after_history.csv (410 BAU rows after 2024, 69 used by Stage 2); 67 replaced by the rule
  (commented out in _STAGE2_INPUTS), 2 kept (GUA hydro 2025, AMM observed).
## Step 5 (code done)
- JAM NDC/LTS: no renewable target in the file; floors sum to the use exactly; zero-cost solar runs to lower x 1.05.
  Rule: stage3_apply upper = lower x free_output_upper_factor (1.005, ASSUMPTION) for plants with no variable cost
  and no input fuel. headroom_used.csv (tmp) measured the room used in LAC_RUN_FIX.
## Step 6 (script done)
- guatemala_bridge.py closes to the digit on LAC_RUN_FIX: plants +3.09 PJ = end uses +1.90, losses +0.06, imports
  -1.14 (2024 pinned history, 2025 least cost); no rule forces surplus. To run again on this job's output.
## Step 7 (code done)
- X8 reads config/gates/published_steps.csv (5 rows: CR NDC, LTS, LTSOPT 2027; LTS, LTSOPT 2036), WARN there.
- Tests: test_gates 64, test_stage4 27.
## Step 4.1 (done)
- All six countries sourced (agents finished). Records 659 rows, 90 sources (inputs/history). CR (CENCE),
  GUA (AMM), ECU (ARCONEL), DR (OC-SENI), JAM (OUR, Ministry 2024-2025), HON (SEN IEASEN citing CND for 2021-2025,
  ODS PIEG 2018; operator site unreachable). Gaps for Luis: HON ODS reports and ENEE bulletins, JPS reports 2015-2020,
  CNE SIEN balance (DR).
- normal_hydrology.csv built; dry_hydro_factors.csv operator columns written. Groups table: Ecuador fossil thermal,
  Jamaica other with solar, DR dual fuel with natural gas, Guatemala petcoke with coal and petcoke. Years whose groups
  miss the printed total are left out (DR 2016).
## Step 3 (done)
- route_rules.csv: RD PRO_COA and EXTT_CRU rule B (MEM BNEU 2018, the only public balance; other years behind the CNE
  login). route_decision.csv: 2 B, 84 report, 0 A.
## Step 8 (running)
- full_run.py compile --phase-c --a2b1-only (background); JAM_TRANSPORT compiled and solved (sector_run).
- Compile done (2,174 s, 18 B1 solves OPTIMAL, objectives as LAC_RUN_FIX); compiled files saved to the job tmp
  folder (compiled_b1); 32 rewritten B1 tables equal by key, restored with the two SelectedResults.csv.
- compile_vs_before.csv: only the RD route rule keys differ (66 per scenario, step 3).
- Suite b1: 0 FAIL, 1,020 WARN (after removing a job name from a controller description, R11).
## Step 9 (running)
- step9_stages.py <tmp folder>/compiled_b1 (Stages 0 to 3 in the new order).
- Stage 0: 18 solves OPTIMAL (2,914 s), stage0_test 10/10.
- First Stage 1 to 3 pass stopped by process number during the BAU FINAL solves: Ecuador BAU had lost its only
  correction row (step 4.4), so Stage 2 skipped its forward rule (bioenergy 24 percent in 2050). Rule fixed
  (stage2_apply_v2: with normal hydrology the forward rule starts at cutoff_year when a country has no correction
  rows); stage1_test 4 and 8 and stage3_test T4 updated to the new rules. Stages 1 and 2 again: tests 13/13, 7/7.
- step9_stages.py --from stage3a (running).
- Stage 3 (second pass): BAU FINAL 6 OPTIMAL; hold on NDC and LTS; suite final first failed on R5 (register rows of
  the rule 8 keys, written by the job register script) and R9 (CR NDC and LTS keep the BAU renewable share 0.971
  above the published floor 0.95; R9 changed: a share above the published one passes where the base implies it; test
  added, test_gates 65); suite final 0 FAIL; NDC and LTS FINAL: 10 OPTIMAL, RD NDC and LTS infeasible.
- RD cause: solved BAU new capacity of DIST_FIR 2018-2026 is a no-limit build printed as 1e+11; the rule 8 floor of a
  value the output rounded up exceeded the true value and the maximum capacity. solved_floor now lowers by half a
  printed unit (mirror of solved_ceiling); test updated. Hold applied again for RD only; suite RD 0 FAIL; RD NDC and
  LTS solving again (the other models keep the first hold, whose floors are at most half a printed unit higher).
- Two-solver (step 3.5): RD BAU FINAL with GLPK and CPLEX: objectives 161,761.3813 and 161,761.5248 (8.9e-7),
  CO2e_sources 2030 34.6441 Mt in both; every emission label and year within 0.1 kt (rd_two_solver_after.csv).
- RD NDC and LTS FINAL solved again: OPTIMAL (159,945.83 and 159,354.68). Emission cap 0 rows; stage3_results again.
- Early results point (base scenarios): no FAIL in BAU, NDC, LTS (X6, X7, X8, X9, X11).
- Stage 4: JAM_TRANSPORT base 3 OPTIMAL; OPT, LTSOPT, cases written; base-check 0 failures (118,503 rows listed);
  suite final --stage4 first 465 FAIL, all R13 on rule 8 build limits of 2025-2026 (99999 written 99999.1): R13 now
  leaves the rule 8 keys up to the start year out (checks.csv row, test; test_gates 66); suite 0 FAIL, 5,701 WARN.
- Stage 4 solves running (step9_stage4.py --from s4_solves).
- guatemala_join_bridge.csv: LAC_RUN_FIX and this run; this run plants +2.15 PJ (4.9 percent), closes to the digit.
- Stage 4 solves: 98 OPTIMAL (OPT 7, LTSOPT 7, cases 84; 5,795 s with 3 jobs); with base JAM_TRANSPORT 101 of 101.
## Step 10 (done)
- Result tables into the job folder (results_tables.py, 119 runs OPTIMAL); results point 0 FAIL, 773 WARN (X1 757,
  X3 16); X6, X8, X9, X11 no rows.
- after_values.csv, before_after.csv, normal_hydrology_effect.csv, gate_counts.csv, solve_log.csv, stage_seconds.csv.
- Tests at the end: test_gates 66, test_stage4 27, test_ao_safe_save 5, test_ao_cost_repair_manager 4, test_solve 7;
  models_table --check exit 0; diff --check clean; no em dash in added lines (comment copies of Stage 2 rows fixed).
- stage3_test again: T3 and T4 as in LAC_RUN_FIX (start-year rule against the policy controller rows).
- REPORT, GAPS, CHANGES written.
## Step 11
- Commits 1 to 3 made (rules, tables and tests of steps 1 to 6; checks, result tables and workflow; tracked stage
  outputs); commit 4 is this folder. Then: push without force, section LAC_RUN_FIX2 appended to the description of
  draft pull request 32, tmp folder emptied except downloads.
