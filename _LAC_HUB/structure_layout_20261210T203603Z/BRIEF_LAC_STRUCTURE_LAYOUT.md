# BRIEF LAC_STRUCTURE_LAYOUT: the repository in the OSTRAM layout, one tracked command from compile to the paper tables, results in a tracked folder, proven to change no result

Repository: https://github.com/luviga/clewise-lac, `main` at `9f6e988` (tree `35da2607e14a5450beb87862e18c667737f8b589`, #32 squash-merged on 10 December 2026). No open pull request. This job opens one new draft pull request.

You work alone and to the end. Never ask Luis anything and never wait for a reply. Where this brief leaves a choice, apply the selection rule of section 1 and record the choice in GAPS. If something blocks a step, record it, finish every step you still can, and write the three output files anyway. Never mark the pull request ready, never merge, never force-push. Estimate: 9 to 12 hours (moves and code 3 to 5, the proof run 5 to 6, checks and outputs 1). Keep `PROGRESS.md` in your job folder current after every step, so a restart can continue from it.

## 1. Goal

Three things, with no change to any model input or result:

1. The repository follows the layout of Climate-Lead-Group/OSTRAM (section 5, step 2 gives the target).
2. Luis's rule of 7 December 2026: in the final version the code on GitHub, run through the system's own engine, produces every table the papers analyse. One tracked command runs compile, the sector models, Stages 0 to 4, the result tables and the checks, and writes the paper tables into a tracked folder `results/`. No table a check or a paper reads comes from a job folder.
3. Proof: that command, run once from a clean clone of the new branch, reproduces by value the result tables of #32 (job folder `_LAC_HUB/lac_run_fix4_20261209T225234Z/` on `main`) and, before each solve, writes data files byte for byte equal to the ones #32 solved (kept in `C:\clw_run`).

Also in this job, each decided earlier: check X13 becomes FAIL (decision L, 9 December 2026); the ASSUMPTION sentence of rule K is rewritten to the rule as coded; the two comparison margins written in code move to the stage controller; no tracked file a run writes carries a date or time; the unused `normal_shares()` goes.

Selection rule for every choice in this brief (Luis, 8 December 2026), in this order:

1. it uses only values already in the tracked inputs or solved by the same run (no new number, no new source);
2. it is one rule that can be written in one sentence, with no country, plant or technology name in code;
3. among options that meet 1 and 2, the one that changes the fewest files and lines.

Write every option you weighed, with its count for point 3, in GAPS. All decisions of the earlier briefs stay in force (D1 to D5, F1 to F3, rule A, rule K, fix E1, no backstop, one emission label per fuel, the start year exceptions, the Costa Rica published steps, the dry factor rule, the solver table).

## 2. The standard

Unchanged from the LAC_RUN_FIX4 brief, section 2 (copy in `_LAC_HUB/lac_run_fix4_20261209T225234Z/`). Every value enters through a table; no technology, fuel, country or plant name and no number in code; every constant in a formula comes from a table with a source or a plain ASSUMPTION sentence (follow the external-citations-only and assumption-writing rules: an ASSUMPTION sentence states the value, its reason and a public check, and never mentions jobs, hubs, runs, files of this repository or what was not found).

This job changes no model input and no result: no `OSeMOSYS_Model.txt`, no workbook content, no CSV value under `inputs/` or a country folder, no row of `config/` except those section 5 names. Moving a file with `git mv` is not a change of its content. A file that moves keeps its bytes.

Tracked documents follow the repository's writing rules: plain English, no em dashes, no machine paths, no figures from model results, no hash values, pull requests named by number, no commit hashes. Result tables under `results/` are data and carry the numbers.

Scope is frozen. Do only what section 5 lists. Anything new goes to GAPS under "Known-limitation candidates", with where it is and one sentence on what it is. Do not fix it. The model logic of the stages, the compilers and the B1 runners stays as it is; only paths, imports, entry points and the items of section 5 change.

## 3. Facts already checked by values (hub 32, at `9f6e988`)

Repository:

- Root today: 46 Python scripts (stage scripts `stage0_*.py` to `stage4_*.py`, `scenario_rules.py`, `normal_hydrology.py`, `renewable_targets.py`, `lac_tables.py`, `results_tables.py`, `solve.py`, cost repair and cleanup scripts, compare scripts), test files (`test_gates.py`, `test_stage4.py`, `test_solve.py`, `test_ao_safe_save.py`, `test_ao_cost_repair_manager.py`, `stage0_test.py`, `stage1_test_v16.py`, `stage2_test_v2.py`, `stage3_test.py`), the check suite `gates/` (13 files), `config/` (24 files), `inputs/` (10 files), `tests/solve/` (3 files), stage folders `_STAGE0_OUTPUT` (48 files), `_STAGE1_OUTPUT` (2), `_STAGE2_INPUTS` (12, the per-country correction tables), `_STAGE2_OUTPUT` (1), `_STAGE3_RESULTS` (2), old folders `_COST_AUDIT_OUTPUT` (74) and `_COST_REPAIR_OUTPUT` (12), report CSVs and Markdown files, six country folders (6,357 files), and `_LAC_HUB` (8,312 files of job records). No README at the root.
- 24 models in `config/gates/models.csv`: six energy models, JAM_TRANSPORT, 17 sector models. `Guatemala/GUA_AFOLU` exists as a folder and is not in the table. Four distinct versions of `OSeMOSYS_Model.txt` sit in 24 model folders (column `model_file_version`, v1 to v4).
- Every B1 runner finds the root by walking up from its own folder to the first folder that holds `lac_tables.py` (line 17 of `DominicanRepublic/RD_ENERGY/B1_Base_Scenarios_Adj_Parallel_DominicanRepublic.py`) and imports it.
- The check suite reads job folders: `gates/config.py` `job_files` and `latest_job_file` glob `_LAC_HUB/*/<name>` for the scenario difference registers (R5), the value registers (R1, R7), the published values loaded (R6, X2) and, without `--results-file`, the newest `results_summary.csv` (thresholds keys `register_scenario_difference`, `register_value`, `register_published`, `results_file`). `scenario_difference_register.csv` sits in 17 job folders; `value_register.csv` and `published_values_loaded.csv` in 3 each.
- The run of #32 was driven by job scripts in `_LAC_HUB/lac_run_fix4_20261209T225234Z/scripts/` (138 files): `full_run.py`, `stage_runner.py`, `a2_driver_c.py`, `b1_driver.py`, `phaseC_run_c.py` (compile), `sector_run.py` (sector models and JAM_TRANSPORT), `step9_stages.py`, `s3_solve.py`, `step9_stage4.py`, `s4_solve.py`, `after_solves.py`, and table writers. Several hold country names and model paths in code (`full_run.py` COUNTRIES and MODEL, `b1_driver.py` COUNTRIES, `a2_driver_c.py` MODE with `copy_base` for Costa Rica and Ecuador and `direct` for the other four, `sector_run.py` MODELS). `a2_driver_c.py` and `b1_driver.py` can call a pandas shim from `_LAC_HUB/cost_write_run_20261111T071733Z/scripts/run_with_append_shim.py`.
- Tables of the #32 job folder and the job script that wrote each, where it is not tracked code: `pace_limits_by_group.csv` (`pace_limits.py`), `rule_a_shares.csv` (`rule_a_tables.py`), `capacity_factor_floor.csv` and `cf_floor_plants.csv` (`cf_floor_table.py`), `release_factors.csv` and `opt_build_limits.csv` (`stage4_tables.py`), `ltsopt_limits_check.csv` (`ltsopt_check.py`), `scenario_difference_register.csv` (`scen_register.py`, `base_register.py`, `stage4_register_opt_cases.py`, `stage4_register_fix.py`, `register_fix3.py`), `solve_log.csv` and `stage_seconds.csv` (`solve_log4.py`), `gate_counts.csv`. Tracked `results_tables.py` writes `results_summary.csv`, `paper_indicators.csv`, `technology_activity.csv`, `capacity_use.csv`, `build_limit_binding.csv`, `fuel_balance.csv`, `capacity_left_out.csv`, `smoothness.csv`, `backstop_activity.csv` and `results_runs.csv`.
- The published totals comparisons are job tables: `_LAC_HUB/align_20261124T021708Z/emission_targets_check.csv` (energy, 18 rows) and `_LAC_HUB/rules_fix2_20261130T212454Z/published_totals_comparison.csv` (sector, 55 rows). Sector emissions exist only as job tables of the sector jobs, in five different layouts.

Values of #32 the proof compares with (`_LAC_HUB/lac_run_fix4_20261209T225234Z/`):

- `results_runs.csv` 119 runs, all OPTIMAL: 17 per model for the six energy models and JAM_TRANSPORT (BAU, NDC, LTS and OPT with no case and with `fuel_high`, `fuel_low`, `dry_hydro`; LTSOPT with no case).
- Objectives of BAU without a case: CR_ENERGY 91,314.76911; RD_ENERGY 156,406.8756; ECU_Energy 143,790.2989; GUA_ENERGY 285,320.2431; HON_ENERGY 47,773.475; JAM_ENERGY 38,067.88775; JAM_TRANSPORT 69,506.68391.
- Row counts: `results_summary.csv` 3,893; `paper_indicators.csv` 440,560; `technology_activity.csv` 66,249; `capacity_use.csv` 2,814; `fuel_balance.csv` 6,446; `build_limit_binding.csv` 1,244; `backstop_activity.csv` 561; `capacity_left_out.csv` 51; `smoothness.csv` 675; `pace_limits_by_group.csv` 50; `rule_a_shares.csv` 202; `capacity_factor_floor.csv` 78; `cf_floor_plants.csv` 80; `release_factors.csv` 20; `opt_build_limits.csv` 7,496; `ltsopt_limits_check.csv` 198; `scenario_difference_register.csv` 13,372 (11,525 of them rule 8).
- Check counts (`gate_counts.csv`, column `now`): final R8 73, S3 383, S6 510, X12 2 (WARN), R7 114; final `--stage4` R8 469, S3 2,338, S6 2,894, X12 2, R7 646; results X1 619, X3 16, X8 2, X12 18 (WARN), 0 FAIL at every point. The R7 rows at the two final points come from the suite reading compiled files left in the clone; with freshly compiled files the count is expected to return to that of LAC_RUN_FIX3 (0). At the b1 point (LAC_RUN_FIX3): R8 93, S3 413, S6 514, 0 FAIL.
- Sector reference: the newest committed solve status row of each sector model and scenario, 51 rows of 17 sector models, all OPTIMAL, from `_LAC_HUB/rules_fix2_20261130T212454Z/solve_status.csv` (27), `sectors_cr_fix_20261130T212450Z` (9), `sectors_hon_fix_20261130T212507Z` (9) and `sectors_gua_fix_20261130T212506Z` (6). No sector model input changed after those jobs. JAM_TRANSPORT's reference is its rows in `results_runs.csv` of #32.
- `C:\clw_run` (read-only for you) is the clone that solved #32: HEAD `514071b`, tree equal to `main`'s. Its untracked files hold the compiled `_0` files after the scenario rules of Stage 0, the Stage 0 `_S0_0` files, every FINAL and Stage 4 data file and their solver outputs, all as #32 solved them.
- Tests at `9f6e988` (LAC_RUN_FIX4 REPORT): `test_gates.py` 70, `test_stage4.py` 37, `test_ao_safe_save.py` 5, `test_ao_cost_repair_manager.py` 4, `test_solve.py` 7, `stage3_test.py` 11 of 11, `stage1_test_v16.py` 13 of 13, `stage2_test_v2.py` 7 hard (soft test T9 fails as before, 68 rows). `stage3_test.py` T3 and T4 already compare the years up to `scenario_start_year` with the base rows (LAC_RUN_FIX3) and pass; nothing more is needed for them.
- Run time of the last full chain (LAC_RUN_FIX3, `stage_seconds.csv`): compile of the six energy models 1,516 s, JAM_TRANSPORT 84 s, Stage 0 2,261 s, Stages 1 and 2 23 s, Stage 3 about 2,870 s, Stage 4 apply and checks about 1,760 s, Stage 4 solves 4,964 s; results tables about 1,000 s (LAC_RUN_FIX4). Sector solves: RD_AFOLU about 300 s each; the others shorter.

Items decided for this job:

- X13 (`gates/results.py`, `config/gates/checks.csv`): class WARN today, with the sentence ending "a WARN while its rows outside the known cases are read". It becomes FAIL (decision L). On #32 it has 0 rows.
- Rule K row of `config/scenarios/rules/stage_controller.csv` (name `fossil_capacity_factor_floor`): its sentence says the plant runs "at the capacity factor it has in 2024 ... and no higher" and that the rule applies "where the plant shares of 2025 and 2026 ask a fossil plant for more output than its capacity gives". The code (`normal_hydrology.rule_k`) tests the plant's own 2024 output against what its capacity gives at the 2025 and 2026 factors, and keeps the larger of each later factor and the 2024 factor, so a later factor above 2024 stays. Guatemala coal meets the sentence and is not under the rule.
- Two relative margins of 1e-9 are written in `normal_hydrology.py`: line 344 (`anchor_activity`, an upper limit within `lower_to_upper_factor` of the lower limit) and line 487 (`rule_k`, output above potential).
- Run dates written into tracked files: `stage0_run.py` line 626 writes `Generated: <now>` into `_STAGE0_OUTPUT/STAGE0_LOG.txt` (tracked, today `2026-12-07T21:48:32`); `stage1_share_analyzer_v16.py` line 835 writes a `Generated` row into the README sheet of the Stage 1 controller; `stage2_apply_v2.py` line 1148 writes one into the Stage 2 controller. `stage0_run.py` lines 437 and 440 hold a dated header for the Stage 0 batch files; the tracked batch files carry none today.
- `normal_hydrology.normal_shares()` is called only by one test (`test_stage4.py` line 864); the normal share rows of `inputs/history/normal_hydrology.csv` are read by nothing (`PIPELINE_WORKFLOW.md`, section on rule A).

## 4. Setup

- Environment, machine file, PATH, Excel lock, at most three background tasks, disk pruning: as in section 4 of the LAC_RUN brief (copy in `_LAC_HUB/lac_run_20261206T022530Z/`) and as the LAC_RUN_FIX4 GAPS records them. Python of `C:\clw_machine\machine.json` for the pipeline, `-I` for your own scripts. Solver: the one cell of `config/execution/solver.csv` (cplex); the two-solver test is not repeated.
- New clone: `git clone https://github.com/luviga/clewise-lac C:\clw_layout`. Branch `job/layout` from `origin/main`. Start check: `git rev-parse HEAD^{tree}` gives `35da2607e14a5450beb87862e18c667737f8b589`. If `main` has moved, record the new head in REPORT and GAPS, read `git log 9f6e988..origin/main`, and continue from it.
- Free space on C: at least 60 GB at the start; if less, record it, stop before the proof run and write the outputs.
- One UTC stamp at the start, format `YYYYMMDDTHHMMSSZ`. Job folder `C:\clw_layout\_LAC_HUB\structure_layout_<stamp>\`; copy this brief into it. Reuse the harness of `_LAC_HUB/lac_run_fix4_20261209T225234Z/scripts/` for comparisons and counts only.
- Temporary folder `C:\clw_layout_tmp`.
- Write only inside `C:\clw_layout`, `C:\clw_layout_tmp` and `C:\clw_excel_lock`. Read-only, never write: `C:\clw_run` (the reference of the proof), `C:\clw_machine`, `C:\Users\luisfernando\Desktop\OSeMOSYS\MODELS_LAC_5` (except reading this brief), `C:\Users\luisfernando\Desktop\OSeMOSYS\LAC_sources_archive\`, `C:\Users\luisfernando\OneDrive - Climate Lead Group\ODI - 2_Journals\2025_P19_CLEWs++` (the paper drafts, read in step 1), every other `C:\clw_*` folder, anything else under Dropbox and OneDrive.

## 5. Work

### Step 0. Start state

Run the test files of section 3 in the new clone and record the counts. Run `py -I gates/models_table.py --check` (exit 0).

### Step 1. The register of paper tables

Write `config/results/paper_tables.csv` (columns `table, written_by, read_by, paper_use, description`): one row for every table a paper analyses, with the tracked module and function that writes it after this job. Start from this list:

`results_summary.csv`, `paper_indicators.csv`, `technology_activity.csv`, `capacity_use.csv`, `build_limit_binding.csv`, `fuel_balance.csv`, `capacity_left_out.csv`, `smoothness.csv`, `backstop_activity.csv`, `results_runs.csv`, `scenario_difference_register.csv`, `pace_limits_by_group.csv`, `rule_a_shares.csv`, `capacity_factor_floor.csv`, `cf_floor_plants.csv`, `release_factors.csv`, `opt_build_limits.csv`, `ltsopt_limits_check.csv`, `published_totals_comparison.csv` (new, step 4), `sector_emissions.csv` (new, step 4), and the check summaries of each point.

Then read the paper drafts in the OneDrive folder of section 4 (read-only; Word, Excel and Markdown files) and add every other table a draft's tables or figures are built from, with the file and the table or figure number in `paper_use`. A table that only a job script can write today becomes a tracked writer in step 4. Run inputs the papers cite (`inputs/`, `config/`) are listed with `written_by` = `input`.

### Step 2. The layout

Target, after OSTRAM (`README.md` section Layout and `docs/file-map.md` of Climate-Lead-Group/OSTRAM at `73d045a`):

```text
run.py              the one command (step 3)
lac_tables.py       the table reader every stage script, A2 compiler and B1 runner imports; stays at the root,
                    because every B1 runner finds the root by this file
clewise/            the Python package: pipeline/ (stage scripts, scenario rules, normal hydrology, renewable
                    targets, solve), results/ (the result table writers), gates/ (the check suite)
config/             as today, plus the rows and tables this brief names
inputs/             as today, plus inputs/stage2_corrections/ (today _STAGE2_INPUTS/)
areas/<Country>/    the six country folders as they are, model folders inside unchanged
results/            tracked: the paper tables of the last full run, results/stages/ (today _STAGE0_OUTPUT,
                    _STAGE1_OUTPUT, _STAGE2_OUTPUT, _STAGE3_RESULTS), results/checks/<point>/ (gate summary and
                    results of each point), results/run_record.csv
docs/               PIPELINE_WORKFLOW.md, FEASIBILITY_PROTOCOL.md, AO_COST_REPAIR_WORKFLOW.md, HANDOFF_STAGE4.md,
                    Jamaica_PlannedCapacity_Assessment.md, and a new file-map.md
tests/              every test file, and tests/solve/
tools/              scripts the command does not run (cost repair and audit, cleanup, compare, folder analysis,
                    scan scripts), with their old output folders and report CSVs under tools/legacy/
workspace/          generated files of a run outside the model folders (logs, timings, caches); ignored by Git
_LAC_HUB/           unchanged: the job records
```

Rules for the moves:

1. Every move is `git mv` in a commit of its own that changes no file content (commit 1 of step 9).
2. A file goes to `tools/` or `tools/legacy/` only when the command of step 3 and the tests read nothing in it; prove it by search and list each file in CHANGES. Nothing is deleted in this job, except `normal_shares()` and its test (step 5).
3. Inside the country folders nothing moves: compilers, runners, workbooks, `B1_Output_Params`, `Executables/` and each model's `OSeMOSYS_Model.txt` stay where they are, relative to their model folder. The 24 model file copies and their four versions are listed in `docs/file-map.md`.
4. Every path the code reads comes from one place: `config/preparation/Config_country_codes.yaml` and `config/gates/models.csv` for model folders, and one tracked paths table or module for the stage and result folders. No folder name is written in more than one module.
5. `.gitignore` gains `workspace/` and the untracked machine file of step 3.
6. New `README.md` at the root: what the repository is (two or three sentences), the layout block above, the command of step 3, the tests command, and a link to `docs/file-map.md`. New `docs/file-map.md` in the form of OSTRAM's: every folder and key file, what it holds, what reads it. The full rewrite of the other documents belongs to the docs cleanup job; in this job every path and command they name is made true.

### Step 3. One tracked command

`py -I run.py` at the root runs, in order: A2 and B1 of the six energy models; JAM_TRANSPORT and the 17 sector models (A2, B1, B2 where a model has one); the scenario rules; Stages 0, 1, 2 and 3 with their tests and the checks at `b1` and `final` between them, as `PIPELINE_WORKFLOW.md` orders them (BAU FINAL solved before rule 8 writes NDC and LTS); Stage 4 (JAM_TRANSPORT base, OPT, LTSOPT with its limits from the solved LTS, the three cases on BAU, NDC, LTS and OPT, `base-check`, the checks at `final --stage4`, the solves); the result tables of step 4; the checks at `results`. It writes every table of `config/results/paper_tables.csv` into `results/`.

1. Steps are named; `--from <step>` and `--to <step>` restart or stop a run; `--steps` lists them. A check that fails stops the run at that point with exit 1.
2. Option `--reference <folder of a solved clone>`: before each solve, the command compares the data file with the same file under that folder and stops on the first difference, naming the file and the first differing line; after the results, it compares each table of `results/` with the same table of a reference results folder (option `--reference-results <folder>`) by value and writes `results/checks/reproduction.csv` (table, rows compared, rows equal, largest difference). Numbers are equal when they differ by at most `reproduction_rel_tol` of the reference value (new key of `config/gates/thresholds.csv`, value 1e-9, sentence: "ASSUMPTION: two runs of the same data files with the same solver settings give the same results, so a difference above one part in a billion comes from a change of input or code"); text is equal when identical.
3. Machine paths: the Python interpreter, glpsol and CPLEX are found on PATH, or in an untracked file `config/execution/machine.local.json` (listed in `.gitignore`; a tracked `config/execution/machine.example.json` documents its keys). The Excel lock of the earlier briefs is part of the command where a step opens Excel.
4. Names come from tables: the countries and their model folders from `Config_country_codes.yaml`, the A2 mode of each country (`copy_base` or `direct`) as a new key of the same file with the basis "the compiler writes the base scenario folder only" or "the compiler writes every scenario folder", the sector and transport models from `config/gates/models.csv`. No country, model or technology name in code.
5. Any job-folder script the run needs (the pandas shim of section 3 included) becomes tracked code under `clewise/`. The command reads nothing under `_LAC_HUB/`. After each A2 compiler, the command restores the tracked side files it rewrites, as `a2_driver_c.py` does today (`A1_Outputs`, `A2_Structure_Lists.xlsx`, `A2_Extra_Inputs`), so a run leaves no tracked file of a country folder changed.
6. Logs, timings and solver logs go to `workspace/<run name>/`, never into a tracked folder. `results/run_record.csv` holds, as key and value rows: the solver and its settings from `solver.csv`, the versions of Python, pandas, openpyxl, GLPK and CPLEX, the number of solves by status, and the steps run. No date, time, duration, machine path or hash.
7. Pruning: solver outputs over 500 MB are deleted after the step that reads them when free space on C: is below 80 GB, never before Stage 4 `ltsopt` limits and the result tables have read what they need (the rule of `full_run.py` and the LAC_RUN brief).
8. `py -I run.py test` runs every test file and prints one count line per file. `py -I run.py check --point <point>` replaces `py -I gates --point <point>`; keep `py -I gates` working only if removing it changes more files than keeping a thin entry (selection rule, point 3).

### Step 4. Tables written by tracked code, read from tracked places

1. Scenario difference register. Split it by origin: rows that a rule of the run writes (rule 8 of `stage4_apply.hold_base` and `stage3_apply.py --hold-base-builds`, the OPT and LTSOPT rules, the cases) are written by the code that writes those keys, every run, into `results/scenario_difference_register.csv`; rows that record a policy measure of the compiled inputs with its source (every other row of the 17 job registers, the sector registers included) move into one tracked table `config/scenarios/scenario_differences.csv` with the same columns. The run writes the register as the tracked rows plus the computed rows. R5 reads only that register. Proof: R5 gives the same rows and counts at every point as on #32, and the computed rows equal the 13,372 rows of the #32 register by key and value, the 6 rule 8 rows of LAC_RUN_FIX4 included.
2. Value registers and published values loaded: move the 3 `value_register.csv` and the 3 `published_values_loaded.csv` into `config/gates/registers/`, one file per origin, unchanged; R1, R6, R7 and X2 read them there with the same order and the same rule as today (every file for the value registers; the newest for the published values). Proof: the same rows and counts at every point as on #32.
3. `results_file`: the results point reads `results/results_summary.csv` unless `--results-file` names another. `gates/config.py` `job_files` and `latest_job_file` are removed or read only `config/` and `results/`.
4. Promote to tracked writers, called by the command: `pace_limits_by_group.csv`, `rule_a_shares.csv`, `capacity_factor_floor.csv`, `cf_floor_plants.csv`, `release_factors.csv`, `opt_build_limits.csv`, `ltsopt_limits_check.csv`, and the result tables `results_tables.py` writes today, each with the columns and rows of the #32 table. Put each writer in the module that computes the values (for example the pace into `stage4_apply`, the rule A shares and rule K tables into `normal_hydrology`).
5. New `published_totals_comparison.csv`: one row per published total of `inputs/scenarios/scenario_values.csv` and the published values tables that `emission_targets_check.csv` (energy) and the sector comparison of section 3 read, with the published value and unit, the model value of the same country, scenario, year and labels from the result tables of the run (empty where the model has no such year), and the signed difference in kt and in percent of the published value. No pass or fail column: the comparison is data. Check by hand three rows per table against the two job tables of section 3 (same ids, same published values; model values from the #32 results).
6. New `sector_emissions.csv`: country, model, scenario, emission label, year, value, unit, for the 17 sector models and JAM_TRANSPORT, read from their solved outputs by one tracked reader; and their solve status and objective as rows of `results_runs.csv`. Check: every status OPTIMAL and every objective within `two_solver_objective_rel_tol` of the sector reference of section 3 (JAM_TRANSPORT within `reproduction_rel_tol` of #32); and three rows per country against the newest sector job emissions table of that country.

### Step 5. The decided items

1. X13 becomes FAIL in `config/gates/checks.csv` and in the code; its sentence loses "a WARN while its rows outside the known cases are read". Thresholds and the committed builds table stay as they are. Test: a row of X13 is a FAIL.
2. Rule K sentence. Replace the description of the stage controller row `fossil_capacity_factor_floor` with this text, word for word: "ASSUMPTION: a fossil power plant whose 2024 output is above what its 2024 capacity in service gives at its 2025 or 2026 capacity factor keeps, in every year from 2025 and every time slice, a capacity factor of at least its 2024 value, the last history year; a later factor above the 2024 value stays. The rule lets an existing plant give its 2024 output again without new capacity beside it. The Costa Rica fuel oil and diesel plants run at 0.46 and 0.22 in 2024, when the national operator records 1,331 GWh of oil-fired generation, 2 percent below the 1,359 GWh of the model's oil plants (source CR-DOCSE-2024)." Check the two numbers against the tracked operator record and the 2024 anchor output of the two plants before writing; if either differs, write the values you find and say so in GAPS.
3. Margins. New row of the stage controller, `equal_rel_margin`, value 1e-9, sentence: "ASSUMPTION: two values computed from the same inputs count as equal when they differ by at most one part in a billion; the solver prints six significant digits, so this margin only absorbs floating-point rounding." Lines 344 and 487 of `normal_hydrology.py` read it. Any other numeric margin you meet in the modules you move is listed in GAPS and stays where it is.
4. Dates. No file the command writes into a tracked folder carries a date or time: remove the three writes of section 3 and any other you find (search every module the command runs for `datetime`, `strftime`, `isoformat`, `time.time` and `now(`). A workbook keeps fixed document properties where openpyxl allows it; where it does not, record it in GAPS, and the proof compares that workbook cell by cell.
5. Remove `normal_hydrology.normal_shares()`, its test in `test_stage4.py`, the normal share rows of `inputs/history/normal_hydrology.csv` and the code that writes them, after proving by search that nothing else reads them. The text in `PIPELINE_WORKFLOW.md` that says they stay unused goes too.

### Step 6. Checks before the proof run

1. Tests: every test file passes with the counts of section 3, less the removed `normal_shares` test, plus the new tests. `py -I run.py test` prints them.
2. `py -I gates/models_table.py --check` (or its new form) exits 0 with the new model paths; commit the regenerated `config/gates/models.csv` if the paths changed.
3. `git -c core.whitespace=cr-at-eol diff --check` clean. No em dash in any file you wrote.
4. A search of every tracked module for `_LAC_HUB` gives no hit outside tests and the job folder.

### Step 7. The proof run

From a second clean clone of your pushed branch, `C:\clw_layout_proof` (inside `C:\clw_layout_tmp` is fine), run the command once:

```
py -I run.py --reference C:\clw_run --reference-results <that clone>\_LAC_HUB\lac_run_fix4_20261209T225234Z
```

Gates, in the order the run meets them:

1. After the compile: `git status --short` in the proof clone shows no change to any tracked file (the compiled `B1_Output_Params` and every tracked side file equal the committed files of the branch, which are `main`'s files moved).
2. Every data file before its solve equals the file of `C:\clw_run` byte for byte (the `--reference` option): the `_0` files after the scenario rules, the `_S0_0` files, the 18 FINAL files, the 98 Stage 4 files and the three JAM_TRANSPORT base files.
3. Checks at `b1`, `final` and `final --stage4`: 0 FAIL; every count equals the reference of section 3 (R7 expected at the LAC_RUN_FIX3 count, 0).
4. Every solve OPTIMAL: 119 energy and transport runs and 51 sector runs.
5. `results/checks/reproduction.csv`: every table of the #32 job folder that `results/` also holds is equal by value in every row and column, with the row counts of section 3. A table that gains rows by this brief (`results_runs.csv` with the 51 sector runs) is compared on the reference rows, and its new rows are listed. The new tables pass the hand checks of step 4.
6. Results point: 0 FAIL (X13 now among the FAIL checks, 0 rows); counts equal to the reference.
7. After the run, `git status --short` in the proof clone shows changes only to files under `results/` that the run writes for the first time, and to workbooks whose only change is document metadata (list each). Every stage output under `results/stages/` equals `main`'s file at its old path, except the date lines step 5 removes.

A gate that fails: find the cause and fix it in the branch, then rerun from the first step the fix touches (`--from`), recorded in PROGRESS and GAPS. A difference whose cause you cannot find and fix is reported in REPORT with its file, key and values; then open the pull request anyway, with the failed gate at the top of its description and of REPORT.

### Step 8. Gates of the job

1. All gates of steps 6 and 7 pass.
2. Diff scope: moves; `run.py`; `clewise/`; `lac_tables.py` (paths only); `config/` rows and tables this brief names; `inputs/history/normal_hydrology.csv` (normal share rows only); `.gitignore`; `README.md`; `docs/`; `tests/`; `tools/`; `results/`; your job folder. Any other file, and any change of content inside a country folder: name it in CHANGES with the reason. No `OSeMOSYS_Model.txt`, no workbook content, no input value.
3. `git log` of your commits: author luviga as the clone is configured, no attribution line (check `git log -1 --format=%B` after each commit and amend if one appears).

### Step 9. Pull request

- Commits on `job/layout`, pushed without force: (1) the moves, `git mv` only, no content change; (2) the command, the package, paths, registers and writers, the decided items of step 5, tests; (3) `README.md`, `docs/` and every path in the documents; (4) `results/` from the proof run, copied from the proof clone; (5) your job folder.
- Open one draft pull request titled "LAC_STRUCTURE_LAYOUT: OSTRAM layout, one command from compile to the paper tables, results in a tracked folder, no result change", body taken from CHANGES, with the proof gates and their counts at the top. No generated-with line.
- At the end, empty `C:\clw_layout_tmp` (the proof clone included) and leave `C:\clw_layout` in place.

## 6. Outputs

All three in the job folder, same stamp, plain English, no em dashes.

`REPORT_LAC_STRUCTURE_LAYOUT_<stamp>.md`: pull request number and commit titles; the layout as built (tree of the top two levels) and where each root file went; the command and its steps; every table of `config/results/paper_tables.csv` with its writer; what the paper drafts added to the list; every proof gate of step 7 with its counts; `reproduction.csv` in summary; check counts at every point beside the reference; test counts; solves by status; the new published totals and sector tables with the hand checks; seconds per step of the proof run (from `workspace/`, reported here, never tracked).

`GAPS_LAC_STRUCTURE_LAYOUT_<stamp>.md`: every choice made with the selection rule, with the options and counts; every other judgement call and its reason; "Known-limitation candidates"; anything left unchecked; incidents.

`CHANGES_LAC_STRUCTURE_LAYOUT_<stamp>.md`: file by file (moves as one table: old path, new path), what changed and why, in two or three lines each.

Tables in the job folder: `PROGRESS.md`, the reproduction table, the check counts against the reference (`gate_counts.csv`), and the list of moves.
