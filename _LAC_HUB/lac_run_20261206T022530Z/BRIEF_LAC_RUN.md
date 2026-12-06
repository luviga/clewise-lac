# BRIEF LAC_RUN: one solve of the whole energy chain, Stages 0 to 4, with CPLEX through the OSTRAM recipe and GLPK as the fallback

Repository: https://github.com/luviga/clewise-lac, `main` at `cabd718` (tree `9d2113ecdec7ec0313d08ccf101a07f822e298bf`). No pull request is open. This job opens one new draft pull request.

You work alone and to the end. Never ask Luis anything and never wait for a reply. Where this brief leaves a choice, take the option that changes least and record it in GAPS. If something blocks a step, record it, finish every step you still can, and write the three output files anyway. Never mark the pull request ready, never merge, never force-push and never rebase. Estimate: 5 to 9 hours, most of it solver time. Keep `PROGRESS.md` in your job folder current after every step, so a restart can continue from it.

## 1. Goal

Every input of the final results is on `main`, checked before any solve: BAU, NDC and LTS for six energy models and JAM_TRANSPORT, the Stage 4 inputs of OPT, LTS-OPT, fuel prices high and low and a dry hydro year. This job solves the whole chain once, from the compile to the last stress case, with the solver Luis chose, runs the checks between stages, and writes the result tables the three papers read. It changes no model input.

Decisions taken by Luis that this job applies:
- Solver (hub 26, 2 to 5 December 2026): try CPLEX, the solver of Climate-Lead-Group/OSTRAM, through the OSTRAM recipe. The solver is a row of a table. One model is solved first with both solvers; if CPLEX is missing or the two objectives differ, the whole run uses GLPK and says so. One solver for every solve of the run.
- Stress cases (hub 26): fuel prices high, fuel prices low and dry hydro run on BAU, NDC, LTS and OPT, never on LTS-OPT.
- Run order (hub 25): LTS is solved before LTS-OPT, and the LTS-OPT emission limits are written from the solved LTS of the same run.
- Jamaica (hub 27, 5 December 2026): Jamaica's energy, emissions and costs come from JAM_ENERGY alone. JAM_TRANSPORT is reported in its own rows and is never added to a Jamaica total. Reason, checked by values: road gasoline in 2024 is 36.01 PJ in JAM_TRANSPORT against 24.08 PJ in JAM_ENERGY, and JAM_TRANSPORT holds no greenhouse gas factor.
- Placeholder costs (hub 27): every power plant whose capital cost is at or below `placeholder_cost_at_or_below` must produce nothing in every solved file. A new result check proves it.
- Automation (hub 27): out of scope. No automation input enters the run.

## 2. The standard

Unchanged from the LAC_STAGE4_PACE brief (copy in `_LAC_HUB/stage4_pace_20261203T024705Z/`, section 2, and the LAC_STAGE4_FIX brief it points to): every value enters through a table or workbook, never a script or `OSeMOSYS_Model.txt`; no technology name, fuel name, country name or number in code; facts from values; plain English, no em dashes, no attribution lines in commits (check `git log -1 --format=%B` after each commit and amend if one appears), pull requests named by number, no commit hashes, no machine paths and no figures from model results in tracked documents (README, `PIPELINE_WORKFLOW.md`, code comments). Result tables in your job folder are data and carry the numbers.

This job changes no model input: no workbook, no CSV under `inputs/`, no row of `config/scenarios/` except the new rows section 5 allows, no `OSeMOSYS_Model.txt`. A check that fails on results is reported with its values; you do not change inputs to clear it.

Scope is frozen. Do only what section 5 lists. Anything new goes to GAPS under "Known-limitation candidates", with where it is and one sentence on what it is. Do not fix it. Sector models (AFOLU, IPPU, WASTE) are out of scope: do not compile or solve them.

## 3. Facts already checked by values (hub 27, at `cabd718` unless stated)

- `main` at `cabd718` differs from `a294320` only by the new folder `_LAC_HUB/automation_scout_20261205T214406Z/` (37 files). `C:\clw_stage4` holds the reviewed clone of `a294320`'s tree (`da2bbe3dd34df78e32de82167d37350dfb601d63`) on branch `job/stage4-inputs` at `1e0d3fa`, with the compiled `_0`, FINAL and Stage 4 data files the hub reviewed. Those files are not tracked. They are the baseline of this job.
- Every solve of the pipeline calls `glpsol -m "%%b" -d "%%c" -o "%%d"` directly: line 10 of `stage0_run_all.bat` and line 9 of `stage3_run_all.bat`. The list of runs comes from `py lac_tables.py solver-runs S0` and `solver-runs FINAL`. No pipeline script reads a solver setting. The B1 runners solve the `_0` files with their own `os.system("glpsol ...")` call (for example line 187-188 of `DominicanRepublic/RD_ENERGY/B1_Base_Scenarios_Adj_Parallel_DominicanRepublic.py`).
- Result readers: `stage3_results.parse_glpk_output(filepath, target_vars)` (line 60), `stage0_collect_outputs.py`, `stage4_apply.py ltsopt-limits --lts-output`, and the `solve_headers.py` and `results_tables.py` scripts of earlier job folders. They read the column section of the GLPK `-o` file (variable name on one line, values on the next when the name is long) and the `Status:` and `Objective:` lines of its header.
- The OSTRAM recipe, Climate-Lead-Group/OSTRAM at `73d045a`, `ostram/pipeline/execution/orchestrator.py`: lines 764-770 build the problem with `glpsol -m <model> -d <data> --wlp <out>.lp --check`; lines 884-904 solve it with `cplex -c "set logfile <out>.cplex.log" "read <out>.lp" "set threads <n>" "set randomseed <seed>" "set parallel 1" "optimize" "write <out>.sol"`. Settings in `areas/lac/config/execution/Config_MOMF_T1_AB.yaml`: `cplex_threads: 8`, `cplex_random_seed: 12345`. OSTRAM reads the `.sol` with otoole; this repository needs a converter to the GLPK `-o` layout instead.
- CPLEX on Luis's machine (5 December 2026): `which cplex` in Git Bash gives `/c/Program Files/IBM/ILOG/CPLEX_Studio2212/cplex/bin/x64_win64/cplex`; `cplex -c quit` opens IBM ILOG CPLEX Interactive Optimizer 22.1.2.0. Not checked: whether `cplex` is on PATH in the Anaconda prompt, and whether the licence has a size limit. GLPK 4.65 is at `C:\glpk-4.65\w64\glpsol.exe`; the paths of the pipeline Python and glpsol are in `C:\clw_machine\machine.json`.
- Run times of the last full chain run (LAC_ALIGN, 24 November, GLPK): A2 and B1 of six countries 1,902 s; Stage 0 (18 solves) 1,856 s; Stages 1 and 2 23 s; Stage 3 1,849 s; JAM_TRANSPORT compile and solve 148 s. The harness of that run is in `_LAC_HUB/align_20261124T021708Z/scripts/` (`full_run.py`, `stage_runner.py`, `phaseC_run.py`, `machine.py`, `solve_headers.py`, `glpsol_wrap.py`); the newest `results_tables.py` is in `_LAC_HUB/energy_fix_20261129T224602Z/scripts/`.
- Stage 4 commands, `PIPELINE_WORKFLOW.md` section "Stage 4": `py stage4_apply.py opt`; `py stage4_apply.py ltsopt`; `py stage4_apply.py case <fuel_high|fuel_low|dry_hydro> --scenarios ...`; `py stage4_apply.py ltsopt-limits --lts-output <solved LTS -o file> --country <Country>`; `py -I gates --point final --stage4`. The cases table `config/scenarios/stage4_cases.csv` holds three cases; the dry hydro case is defined on any base file, OPT included.
- Expected Stage 4 solves: OPT 7, LTSOPT 7, cases 3 x 4 scenarios x 7 models = 84; 98 in all. JAM_TRANSPORT also needs BAU, NDC and LTS solved from its compiled `_0` files (Stage 3 does not patch it).
- `config/scenarios/emission_labels.csv` group `energy_cap`: CO2e_sources for the Dominican Republic, Honduras, Ecuador, Guatemala and Jamaica; CO2e_DE, CO2e_PWR and CO2e_TRN for Costa Rica. JAM_TRANSPORT has no row.
- `config/gates/thresholds.csv`: `placeholder_cost_at_or_below` 1. Plants at or below it, with controller lower limit 0 in BAU, NDC and LTS in every year: Ecuador PPPVDS (capital, fixed and variable cost 1.0 in every year), Ecuador PPGEO (capital cost 1.0), Costa Rica PWRSUG (no capital cost). `_LAC_HUB/stage4_fix_20261203T013100Z/opt_no_cost.csv` lists the technologies OPT rule 3 keeps at their BAU limits.
- Results check suite: `py -I gates --point results` reads `results_summary.csv` of the newest dated folder (key `results_file` of `thresholds.csv`) and runs X1 (jumps, WARN), X2 (loaded targets met), X3 (history identical) and X4 (LTS energy emissions at most NDC after `lts_equals_ndc_until`). Suite at `a294320`: 0 FAIL at `b1` (5,346 WARN) and at `final` with `--stage4` (4,726 WARN). Tests at `a294320`: `test_gates.py` 48, `test_stage4.py` 13, `test_ao_safe_save.py` 5, `test_ao_cost_repair_manager.py` 4.
- `.gitignore` keeps `_LAC_HUB/**/*.pdf`, `*.html` and `downloads/` out of git. The `Executables/` data and output files are not tracked.

## 4. Setup

- Environment: the Anaconda Python the pipeline uses (`py`), glpsol and CPLEX. Copy `C:\clw_machine\machine.json` into your scripts folder and add a key `cplex` with the CPLEX executable path (from PATH, else the path of section 3); keep it out of git (`.git/info/exclude`). Run your own scripts with `-I`. Every step of the run puts the folders of glpsol and CPLEX first on PATH, so `solve.py` finds both by name.
- New clone: `git clone https://github.com/luviga/clewise-lac C:\clw_run`. Branch `job/lac-run` from `origin/main`. Start check: `git rev-parse HEAD^{tree}` gives `9d2113ecdec7ec0313d08ccf101a07f822e298bf`. If `main` has moved, record the new head and tree in REPORT and GAPS, read `git log cabd718..origin/main`, and continue from the new head.
- One UTC stamp at the start, format `YYYYMMDDTHHMMSSZ`. Job folder `C:\clw_run\_LAC_HUB\lac_run_<stamp>\`; copy this brief into it. Copy the harness of `_LAC_HUB/align_20261124T021708Z/scripts/` and `results_tables.py` of `_LAC_HUB/energy_fix_20261129T224602Z/scripts/` into your `scripts\`; a script you change keeps its new version there.
- Temporary folder `C:\clw_run_tmp` for the two-solver test, problem files and anything else that must stay out of git.
- Write only inside `C:\clw_run`, `C:\clw_run_tmp` and `C:\clw_excel_lock`. Read-only, never write: `C:\clw_stage4` (the baseline), `C:\clw_machine`, `C:\Users\luisfernando\Desktop\OSeMOSYS\MODELS_LAC_5` (except reading this brief), `C:\Users\luisfernando\Desktop\OSeMOSYS\LAC_sources_archive\`, every other `C:\clw_*` folder, anything under Dropbox and OneDrive.
- Excel lock, as in earlier briefs: create `C:\clw_excel_lock` before any step that opens Excel (wait 30 seconds and retry if it exists), write the job name and time into `owner.txt`, one operation, close Excel, delete the folder; a lock older than 30 minutes is stale (record in GAPS, remove).
- Disk: check free space on C: before each stage. Keep the pruning rule of `full_run.py` (solver output files over 500 MB deleted after their stage's extraction when free space is below 80 GB), with one addition: the LTS outputs stay until `ltsopt-limits` has read them. Problem files (`.lp`) are deleted after their solve; `.sol` files over 500 MB are deleted after conversion.
- At most three background tasks at a time. Solves run one at a time unless free memory allows more; record the choice. `git diff --check` runs with `-c core.whitespace=cr-at-eol`.

## 5. Work

### Step 0. Tests and baseline
1. Run the four test files (counts of section 3) and record them.
2. List the baseline files in `C:\clw_stage4` (the compiled `_0` files of the 21 base scenarios of the seven models, the 18 FINAL files, the 77 Stage 4 files) with their SHA-256 in `baseline_files.csv`. Read only. A missing file is recorded in GAPS.

### Step 1. The solver as a table and one entry point
1. New table `config/execution/solver.csv`, columns `key, value, basis`: `solver` (`cplex` or `glpk`), `cplex_threads` 8, `cplex_random_seed` 12345, `two_solver_objective_rel_tol` 1e-6. Basis: the OSTRAM settings of section 3; the tolerance as an ASSUMPTION in one plain sentence (two solvers of the same linear problem agree on the objective to this share).
2. New tracked module `solve.py` at the repository root, called as `py -I solve.py -m <model> -d <data> -o <output>`. It reads `solver.csv`.
   - `glpk`: runs `glpsol -m <model> -d <data> -o <output>` and nothing else.
   - `cplex`: runs `glpsol -m <model> -d <data> --wlp <output>.lp --check`, then `cplex -c` with the command list of section 3 (logfile, read, threads, randomseed, parallel 1, optimize, write `.sol`), then writes `<output>` in the layout of a GLPK `-o` file: the header lines the readers take (`Status:` and `Objective:` with GLPK's words, `OPTIMAL` for an optimal solution) and the column section with every variable under its MathProg name (the `--wlp` writer turns brackets into parentheses; the converter turns them back) and its value in the place `parse_glpk_output` reads it. Take the exact layout from a GLPK `-o` file of the step 2 model.
   - When CPLEX finds the problem infeasible, `solve.py` writes the status GLPK would print, runs CPLEX's conflict refiner and writes the conflict to `<output>.conflict.txt`. The run continues with the next solve.
   - Every solve appends one line to a log named by the environment variable `LAC_SOLVE_LOG` when it is set (time, data file, solver, status, objective, seconds, CPLEX log file).
3. `stage0_run_all.bat` and `stage3_run_all.bat`: the `glpsol` line becomes `py -I solve.py -m "%%b" -d "%%c" -o "%%d"`. No other line changes.
4. The B1 runners keep their own glpsol call. Check by reading the stage scripts that no step reads an output of a B1 solve; record the answer in REPORT. If a step does read one, put a `glpsol.bat` that calls `solve.py` first on PATH for the B1 runs, as `glpsol_wrap` of LAC_ALIGN did, and say so.
5. New test file `test_solve.py`: a small MathProg model with one unique optimum, under a folder `tests/solve/` you add; with each solver, `solve.py` writes an output that `parse_glpk_output` reads to the same values within the tolerance; the converter maps a name with indices; an infeasible model gives the infeasible status and, with CPLEX, a conflict file. A test that needs CPLEX is skipped with a message when `cplex` is not on PATH.

### Step 2. Two-solver test on one model (the solver gate)
1. Copy the Dominican Republic BAU FINAL data file of `C:\clw_stage4` (the largest model; 21 s with GLPK on 24 November) and `DominicanRepublic/RD_ENERGY/OSeMOSYS_Model.txt` of your clone into `C:\clw_run_tmp\two_solver\`.
2. Solve it with `solver = glpk` and with `solver = cplex` through `solve.py`. Record status, objective and seconds of each in `two_solver_test.csv`.
3. Parse both outputs with `parse_glpk_output` for AnnualEmissions, TotalCapacityAnnual, NewCapacity and ProductionByTechnologyAnnual, and write `two_solver_compare.csv` (variable, key, glpk, cplex, difference). Alternative optima can move single variables with the same objective; report the largest differences, the gate is the objective.
4. Gate: CPLEX found, solve OPTIMAL, both objectives within `two_solver_objective_rel_tol`. Pass: `solver.csv` keeps `cplex` for the whole run. Fail, or CPLEX missing, or a licence size limit: set `solver.csv` to `glpk`, say why in REPORT and GAPS, and run everything with GLPK. Every later solve uses the one solver this step chose.

### Step 3. Compile and the first checks
1. A2 and B1 of the six energy models and JAM_TRANSPORT, with the harness (`full_run.py --a2b1-only` or its parts), as LAC_ALIGN ran them.
2. Gate: every compiled `_0` data file is byte-identical to its baseline in `C:\clw_stage4` (`compile_vs_baseline.csv`). Inputs did not change between `a294320` and `cabd718`. A file that differs: find the cause, key by key; if it is not explained by a non-input difference such as a timestamp line, stop the run, report it with its keys and write the outputs.
3. `py -I gates --point b1` on the seven models: 0 FAIL. Counts against section 3 in `gate_counts.csv`; every count that moved has its cause in REPORT.

### Step 4. Stages 0 to 3
1. Run Stages 0, 1 and 2 with `stage_runner.py` (commands of `PIPELINE_WORKFLOW.md`). Stage 0 solves through `solve.py`. Stage tests pass (`stage0_test.py`, `stage1_test_v16.py --skip-run`, `stage2_test_v2.py`).
2. Stage 3 in parts: `stage3_apply.py --root . --clean --uncap-pp-maxcap`, `stage3_test.py`, then `py -I gates --point final` (0 FAIL), then `stage3_run_all.bat`, `stage3_emission_cap.py` (no scenario carries a cap: it must write no limit and solve nothing; check and record), `stage3_results.py`.
3. Record every FINAL file key that differs from the baseline FINAL file of `C:\clw_stage4` (`final_vs_baseline.csv`, `final_vs_baseline_unexplained.csv`). Expected: only the keys Stage 3 writes from the Stage 2 controller (`stage3_patched_parameters` of `thresholds.csv`), because Stage 0 is solved again on inputs that changed since its last solve. Every other differing key is unexplained; report it.
4. All 18 solves OPTIMAL. A solve that is not: record it with the conflict file, continue with every solve that does not depend on it.

### Step 5. Stage 4
1. `stage4_apply.py opt` and `ltsopt` from the new FINAL files; the pace is recomputed. Write `pace_limits_by_group.csv` again and compare it with the one of `_LAC_HUB/stage4_pace_20261203T024705Z/`: list every group whose limit moved, with both values.
2. Cases: `case fuel_high`, `case fuel_low` and `case dry_hydro`, each with `--scenarios BAU NDC LTS OPT`. 84 case files.
3. `py -I gates --point final --stage4`: 0 FAIL. R13 passes on OPT and LTSOPT.
4. New tracked script `stage4_run.py`: solves, through `solve.py`, every data file it is given or every Stage 4 folder found, writing each output beside its data file as Stage 3 does; the list of folders and the order come from `scenario_catalogue.csv` and `stage4_cases.csv`, never from names in code. Order: JAM_TRANSPORT BAU, NDC and LTS; OPT of the seven models; `ltsopt-limits` for each country from the solved LTS of this run; LTSOPT of the seven models; the 84 case files.
5. Before LTSOPT is solved, check that each LTSOPT file holds the solved LTS emissions of its label and year in every year after `history_end_year` (`ltsopt_limits_check.csv`). JAM_TRANSPORT has no `energy_cap` label: its LTSOPT keeps the no-limit value; record it.
6. All 98 Stage 4 solves and the three JAM_TRANSPORT base solves OPTIMAL, or reported as in step 4.

### Step 6. Result tables and result checks
1. Promote `results_tables.py` to a tracked script at the repository root. It reads the outputs of Stages 3 and 4 and writes, in a folder you name in the call (your job folder for this run):
   - `results_summary.csv` in the format the `results` point reads, with rows for every model, scenario and case (a column `case`, empty for the base scenarios), every year;
   - `paper_indicators.csv`, long format: country, model, scenario, case, year, indicator, value, unit. Indicators: energy emissions by label and in total; electricity generation by plant group; renewable share; new capacity by plant group; final fuel use by fuel; total discounted cost and its parts (capital, fixed, variable and fuel) by technology group (power plants, fuel supply and imports, vehicles, other); each indicator's difference from BAU of the same case. The groups come from `config/scenarios/technology_types.csv`; a group missing there is added as new rows of a new group name, never written in code.
   - `build_limit_binding.csv`: for OPT, LTSOPT and the cases on OPT, every plant group and year where new capacity reaches its TotalAnnualMaxCapacityInvestment limit within the suite's tolerance, with the limit, the build and the basis of the limit (`pace_limits_by_group.csv`).
2. Jamaica rule as a table: new `config/results/country_totals.csv` (columns `model, country, in_country_total, basis`): JAM_ENERGY yes, JAM_TRANSPORT no, the other five energy models yes. Country totals in `paper_indicators.csv` read this table. JAM_TRANSPORT rows carry country Jamaica and model JAM_TRANSPORT and are never summed into a Jamaica row.
3. New result check X5 in `gates/results.py`, with its row in `config/gates/checks.csv` and tests in `test_gates.py`: every power plant whose capital cost is at or below `placeholder_cost_at_or_below` (or absent) in any year after `history_end_year` has zero activity in every solved scenario and case after `history_end_year`, within the suite's absolute tolerance. FAIL otherwise. `results_tables.py` writes the activity X5 reads (`technology_activity.csv` or columns of the summary; your choice, recorded).
4. `py -I gates --point results --out <job folder>/gates_results`: record every X row. Expected: 0 FAIL. A FAIL is reported with its values and left as it is.
5. Solve record `solve_log.csv` from `LAC_SOLVE_LOG`: one row per solve of the run with solver, status, objective and seconds. Totals per stage in REPORT.

### Step 7. Workflow text
Update `PIPELINE_WORKFLOW.md`: a section "Solver" (the table, `solve.py`, the two-solver gate, how to switch the solver by one cell), the Stage 4 run order with `stage4_run.py`, the result tables and `results_tables.py`, X5, and the Jamaica table. No result figure in the text.

### Step 8. Gates of the job
1. Diff scope: only `solve.py`, `stage4_run.py`, `results_tables.py`, `test_solve.py`, `tests/solve/`, `config/execution/solver.csv`, `config/results/country_totals.csv`, new rows of `config/scenarios/technology_types.csv`, the solver line of the two batch files, `gates/results.py`, `config/gates/checks.csv`, `test_gates.py`, `PIPELINE_WORKFLOW.md` and your job folder. No `OSeMOSYS_Model.txt`, no workbook, no file under `inputs/`.
2. The five test files pass. `py -I gates/models_table.py --check` exits 0. `git diff --check` clean; no em dash in files you wrote; no attribution line in any commit; data files and solver outputs stay out of git.

### Step 9. Pull request
- Commit 1: the solver table, `solve.py`, the batch lines, `test_solve.py`. Commit 2: `stage4_run.py`, `results_tables.py`, the Jamaica table, X5 and its tests, the technology group rows, `PIPELINE_WORKFLOW.md`. Commit 3: your job folder.
- Push and open one draft pull request titled "LAC_RUN: one solve of the energy chain, Stages 0 to 4, solver as a table", body taken from CHANGES. Name it by number in REPORT.
- Delete the contents of `C:\clw_run_tmp` at the end if the session allows; otherwise say so in GAPS. Leave `C:\clw_run` and its data files in place: the hub reviews them.

## 6. Outputs

All three in the job folder, same stamp, plain English, no em dashes.

`REPORT_LAC_RUN_<stamp>.md`: the pull request number and commit titles; the solver used and why (the two-solver table in full); seconds per stage and in total; every solve with a status other than OPTIMAL; compile and FINAL comparisons against the baseline with counts; suite and test counts at every point with the cause of every count that moved; `pace_limits_by_group.csv` changes; the LTSOPT limit check; every X row of the results point; per country, the 2030, 2035 and 2050 values of energy emissions, renewable share and total discounted cost for BAU, NDC, LTS, OPT and LTSOPT, from `paper_indicators.csv`; the plant groups at their build limit; whether any step reads a B1 solve output.

`GAPS_LAC_RUN_<stamp>.md`: every judgement call and its reason; "Known-limitation candidates"; anything left unchecked; incidents (restarts, disk, stale locks, solves rerun).

`CHANGES_LAC_RUN_<stamp>.md`: file by file, what changed and why, in two or three lines each.

Result tables in the job folder: `two_solver_test.csv`, `two_solver_compare.csv`, `baseline_files.csv`, `compile_vs_baseline.csv`, `final_vs_baseline.csv`, `final_vs_baseline_unexplained.csv`, `gate_counts.csv`, `pace_limits_by_group.csv`, `ltsopt_limits_check.csv`, `results_summary.csv`, `paper_indicators.csv`, `build_limit_binding.csv`, `solve_log.csv`, the gates folders of each point.
