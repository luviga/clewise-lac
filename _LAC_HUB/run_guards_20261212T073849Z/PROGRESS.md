# PROGRESS LAC_RUN_GUARDS 20261212T073849Z

## Setup (done)
- New clone on branch job/guards from origin/main (upstream unset, so nothing is pushed to main); start tree equals
  the brief's tree: main has not moved.
- Free space on C: 816 GB at the start.
- Job folder with the brief copy; machine file of the run in config/execution/machine.local.json (ignored).
- Reference copy: results/ of origin/main taken from Git into the temporary folder before anything ran (88 files).

## Step 0 (done)
- py -I run.py test: test_gates 70 PASS; test_stage4 36; test_solve 7; test_layout 4; test_ao_safe_save 5;
  test_ao_cost_repair_manager unittest 4; stage0_test 10; stage1_test_v16 14 PASS lines; stage2_test_v2 12 PASS
  lines, 1 FAIL line (T9 soft, as in earlier jobs); stage3_test exit 1, 10 PASS, 1 FAIL (T1: a fresh clone holds no
  FINAL files, as recorded by the #33 job).
- py -I clewise/gates/models_table.py --check: exit 0.

## Step 1 (code done, commit A made locally, gates running)
- scripts/sort_sets.py: list(set(...)) becomes sorted(set(...)) in the 48 A2 compilers and B1 runners of
  models.csv, except membership tests (x in list(set(...))); 724 lines in 48 files (changed_lines_step1.csv).
- clewise/: the check suite walked parameter keys from set unions in five loops of standard.py whose rows reach
  gate_results.csv (tracked): sorted. Other set iterations in clewise/ and run.py either sort already or do not reach
  a file (read and listed in GAPS).
- Seed removed (run_settings.csv row, run.py line and docstring) before the gate 1a compiles, so that the seed of
  each compile comes from the environment of the job script (GAPS).
- Tests: test_layout gains two tests (lists from sets sorted; no hash seed); they pass, and the first fails on the
  scripts of main.
- Gate 1a running: scripts/compile_with_seed.py, clones seed0 and seed12345 in the temporary folder, one after the
  other.

## Step 2 (code ready, commit C after commit B)
- No reader of SelectedResults.csv or Blend_Shares_0.pickle in the code (glpsol model files and B1 runners only
  write them; the yaml files only name the pickle the runner writes). 38 tracked copies under areas/ (20 and 18) to
  untrack; .gitignore patterns /areas/**/SelectedResults.csv and /areas/**/Blend_Shares_0.pickle added. The copies
  under _LAC_HUB and tools/legacy are records that no run writes: left tracked.

## Step 3 (code and tests ready, commit D later)
- solve.py: clear_old deletes the output and conflict files before any solver starts; exit 0 only for an OPTIMAL
  output of this solve; a solver not on PATH or an unknown solver logs FAILED.
- stage4_run.py: FAILED with empty objective on a non-zero solve.py exit; output deleted before the call; main exits 1
  when a record is not OPTIMAL (limits: not written); LTS-OPT limits only when the solve log of the run shows the last
  solve of the LTS output OPTIMAL.
- run.py: Stage 0 and Stage 3 failures name model, scenario and status; each B1 runner's solves are read from
  b1_solves.jsonl (every scenario needs an OPTIMAL solve with exit 0). glpsol_wrap.py deletes the -o output first.
- Tests (test_solve.py): a, b (glpk and cplex), c, d pass (11 of 11); with the four code files of commit A: the five
  rule tests fail (a: old file kept; b: exit 0 twice; c: exit None; d: the run went on).

## Step 4 (done in code, commit E later)
- inputs/scenarios/published_energy_totals.csv (22 rows) built by scripts/build_published_energy_totals.py; kinds from
  the documents (GUA NDC 3.0 PDF p.26, p.27 Cuadro 1, p.29 Cuadro 2; HON NDC 3.0 p.25 and BAU p.22; ECU PLANMICC
  p.101 and p.102; JAM NDC 3.0 p.21): GUA-T005, HON-T008, HON-T009 cut against BAU; GUA-T007 cumulative from 2026; 18
  levels.
- sector_tables.published_totals reads it; hand check on main's results (energy_totals_hand_check.csv): GUA-T005
  6,392.4; HON-T008 2,091.6; HON-T009 2,368.0; GUA-T007 24,216.5 (sum of the yearly cuts 2026 to 2035); every level
  row keeps main's value; the 55 sector rows unchanged. New test in test_layout.py; paper_tables.csv gains the input.

## Step 5 (code done, commit F later)
- config/execution/model_scripts.csv: GUA_AFOLU steps 1_csv_generation.py, 7_run_model_mathprog.py (data file
  2_Model/{scenario}/data_land.txt, model file Long_Model.txt), 3_append.py; no arguments; no pandas shim (the scripts
  use pandas 2's _append).
- models_table.py: column checks (empty, or the reason a model is out of the checks); one row per model of the step
  table, kind scripts, scenarios of the run, appended after the others so no other model_file_version moves
  (Long_Model.txt has the content of version v1). The suite skips rows with a checks reason.
- clewise/gates/config.py data_file/output_file: the data file of a model's scenario (B1 layout, or the step table's);
  run.py runs the steps with the glpsol wrapper and checks the solves through it; sector_tables reads emissions and
  runs through it (kind not energy or transport). model_emission_units.csv: GUA_AFOLU Mt CO2e.
- No row of published_sector_totals.csv names GUA_AFOLU (no Guatemala rows at all): nothing to compare.
- Dry run in a scratch copy: three solves OPTIMAL, objectives 6,450.390903, 6,515.149307, 6,532.001161 (equal to the
  GUA_FIX job); solver outputs and result tables byte-equal; 21 tracked files differ: data_land.txt in block order
  (sets in hash order in 1_csv_generation.py) and 1_Parameters tables in the last printed digit. Step 1's rule
  applied to the step table's scripts (2 lines of 1_csv_generation.py); test extended. Two-seed dry run running.
- R11 on the new and changed tables: models.csv description reworded ('script' is a process term), step table
  description reworded ('workbook'); clean now.

## Step 6 (done)
- README: sector model count, solve rule, no hash seed, kind scripts, published totals by kind.
- docs/file-map.md: solve.py, stage4_run.py, glpsol_wrap.py, sector_tables.py, run_settings.csv rows; new rows
  model_scripts.csv; config/gates checks column; inputs/scenarios published energy totals; areas text and the
  GUA_AFOLU model file row. The file mixes CRLF and LF lines: edited at byte level so each line keeps its end.
- Two-seed dry run (PYTHONHASHSEED 0 and 12345) after the 2-line sort: 126 tracked files of GUA_AFOLU byte-equal
  under both seeds; 125 equal to main by value (gua_afolu_gate.csv), 105 of them byte-equal; the 20 others (3 data
  files in block order, 17 parameter tables in the last printed digit, at most about 2e-16 relative) copied into the
  clone for commit F. The one file not equal by value is SelectedResults.csv (untracked in commit C).

## Gate 1a, incident 1
- Seed 0 compile: compile_energy done (1,413 s); compile_models stopped at HON_AFOLU_b1: sorted() raised on the
  Emission_Set column, which mixes blanks (NaN) and text. Fix per the brief: that line sorts with key=str; commit A
  amended locally (not pushed). The seed 12345 compile, which had just started on the same code, was stopped by its
  process tree and its clone removed.
- Seed 0 continues in its clone from HON_AFOLU (scripts/compile_rest.py, run.py's own A2 and B1 steps, same run
  name); the models before HON_AFOLU are not touched by the fix. Seed 12345 restarted as a clean full compile of the
  amended commit.

## Gates 1a and 1b (pass)
- Seed 0 compile finished (remainder from HON_AFOLU); seed 12345 one clean compile of the amended commit A
  (compile_energy 1,653 s, compile_models 3,217 s).
- order_gate.csv: 4,902 compiled files (A2 and B1 tables, compiled data files), all byte-equal under both seeds;
  4,830 tracked, all equal to main by value. Both compiles changed the same 46 tracked files (40 B1_Output_Params,
  6 RD_AFOLU A2_Output_Params), with the bytes of commit B. The other tracked changes of the compile are the 19 side
  files of commit C and nothing else.
- Commits A to G made locally; tests at G: all pass except the two known (stage2 T9 soft, stage3 T1 without FINAL
  files); models table check 0; diff check clean but 25 GUA_AFOLU data file lines (GAPS).

## Step 7 (starting)
- Branch pushed; proof clone of the pushed branch in the temporary folder.
- Proof run started (one command, py -I run.py with the reference results). compile_energy 1,313 s,
  compile_models 3,318 s (GUA_AFOLU steps ran from the step table, 3 solves OPTIMAL).
- Gate 7.1: git status taken when compile_models ended showed no compiled file, data file or side file changed.
  The one changed tracked file was results/scenario_difference_register.csv, written 0.3 s later by the next step
  (difference_register), which rewrites it without the OPT rows that Stage 4 adds at the end of the run; it is a
  result of the run, checked under gate 7.4.
- Proof run finished, exit 0 (3 h 36 min). Gates 7.2 (check counts equal section 3, 0 FAIL, R5 0), 7.3 (119 + 54
  runs OPTIMAL, solve.py log 137, glpsol wrapper 75) and 7.4 (21 tables; only the allowed rows differ) pass.
- Commit H (14 result files from the proof clone) pushed; draft pull request #34 opened with the CHANGES text.
- REPORT, GAPS and CHANGES complete; commit I next, then the temporary folder emptied.
