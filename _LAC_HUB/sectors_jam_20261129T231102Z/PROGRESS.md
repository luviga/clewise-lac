# PROGRESS LAC_SECTORS_JAM 20261129T231102Z

Setup done: sparse clone on branch `job/sectors-jam` from `origin/main` (tree eb8cfc62 as expected), base snapshot of JAM_AFOLU and JAM_WASTE taken before any edit, scripts copied, machine.json excluded.

## Step 0. Baseline
- Tests: test_gates 33 passed, test_ao_safe_save 5 passed, test_ao_cost_repair_manager 4 passed.
- Base compile (A2 + B1) in the snapshot reproduces the tracked A2_Output_Params and B1_Output_Params exactly.
- In progress: statuses and emissions per scenario, suite counts.
- Step 0 done: sector_baseline.csv, emissions_baseline.csv, gate_counts.csv (counts equal #20: AFOLU R4 14 R5 79, WASTE R4 1 R5 19).

## Step 1. Published values
- NDC 3.0 holds forestry measures (p.7, p.16, p.17) and no waste measure; LTS holds forestry and agriculture milestones (p.14, p.15, p.80, p.81, p.87) and undated waste statements (p.92).
- Third readings: scout (check 1), own reading of the page text, blind reader agent: all agree (to be written into third_readings.csv).
- measures.csv lists the measures loaded (T036, T039, T040 in NDC; T096, T097, T100 in LTS).

## Steps 2, 5, 6 (workbooks)
- Code: history rule in both B1 runners; JAM_WASTE A2_Compiler writes A2_Output_Params/NDC.
- edit_workbooks.py RAN and saved both workbooks (logs in work/). It refuses to run again unless the workbooks are restored to HEAD.
- WASTE NDC needed: 11 header-only A2 files copied from LTS; empty B1_Output_Params/NDC folder created (runner does not create it).
- fix_precision.py RAN (1 cell, AJ166). round_cells.py RAN (440 AFOLU cells to 4 decimals; compiled change only at rounding boundaries).
- All six scenarios OPTIMAL; suite b1 0 FAIL (also from a temporary copy listing JAM_WASTE NDC); compile_diff unexplained 0; history 0; LTS vs NDC through 2035 0.

## Step 7. Register
- scenario_difference_register.csv written (LAC_ALIGN rows plus 124 rows).

## Remaining
- Final rerun of tables after round_cells (running), REPORT, step 8.8 checks, commits and draft pull request.
- Final tables rebuilt after round_cells: suite 0 FAIL (445 WARN; 447 with the waste NDC listed), compile_diff unexplained 0.

## Step 9
- Commit 1 (model files) pushed on job/sectors-jam; draft pull request #21 opened with CHANGES as body.
- Commit 2: job folder and inputs/scenarios/sector_scaling_jam.csv, REPORT naming #21.
