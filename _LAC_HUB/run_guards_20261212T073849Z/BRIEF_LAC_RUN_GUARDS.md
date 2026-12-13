# BRIEF LAC_RUN_GUARDS: no hash seed, a failed solve stops the run, published totals compared by kind, Guatemala land use in the command

Repository: https://github.com/luviga/clewise-lac, `main` at `87235d1` (tree `94ca3d8b860aa56883e909ee8529ac28296eb416`, #33 squash-merged on 12 December 2026). No open pull request. This job opens one new draft pull request.

You work alone and to the end. Never ask Luis anything and never wait for a reply. Where this brief leaves a choice, apply the selection rule of section 1 and record the choice in GAPS. If something blocks a step, record it, finish every step you still can, and write the three output files anyway. Never mark the pull request ready, never merge, never force-push. Estimate: 8 to 10 hours on Opus (code and tests 2 to 3, the proof run 5 to 6, checks and outputs 1). Keep `PROGRESS.md` in your job folder current after every step, so a restart can continue from it.

## 1. Goal

The review of #33 by values (hub 33, 11 December) found four defects, and Luis decided (11 and 12 December) that they are fixed, not listed, before the Ecuador and Guatemala input job. This job fixes them and proves by one full run of `py -I run.py` that no model result moves:

1. The run rests on no hash seed: the order of every compiled file comes from the names themselves.
2. A solve that fails, or ends with any status other than OPTIMAL, stops the run; an output left by an earlier solve is never read as a new result.
3. `published_totals_comparison.csv` compares each published energy total with the model quantity of the same kind (a level with a level, a cut against BAU with BAU minus the scenario, a cumulative cut with the sum of the yearly cuts).
4. GUA_AFOLU is run by the command, so the code produces its tables (rule of 7 December: the code on GitHub, run through its own engine, produces every table the papers analyse).

Selection rule (Luis, 8 December): where a step meets a choice, take the best-backed option that is easiest to define. In order: only values already in the inputs or solved by the run; one rule in one sentence, with no country or plant name in code; then the fewest changed lines and values.

## 2. The standard

Unchanged from the LAC_STRUCTURE_LAYOUT brief, section 2 (copy in `_LAC_HUB/structure_layout_20261210T203603Z/`). Every value enters through a table; no technology, fuel, country or plant name and no number in code; every constant in a formula comes from a table with a source or a plain ASSUMPTION sentence (external-citations-only and assumption-writing rules: an ASSUMPTION sentence states the value, its reason and a public check, and never mentions jobs, hubs, runs, files of this repository or what was not found). Tracked documents: plain English, no em dashes, no machine paths, no figures from model results, no hash values, pull requests by number, no commit hashes.

This job changes no model input value and no model result. No `OSeMOSYS_Model.txt` or `Long_Model.txt`, no workbook content, no value under `inputs/` or `areas/`. Allowed: the order of rows of compiled files (step 1), one new input table (step 4), the code, config rows, tests and docs that section 5 names.

Scope is frozen. Do only what section 5 lists. Anything new goes to GAPS under "Known-limitation candidates", with where it is and one sentence on what it is. Do not fix it.

## 3. Facts already checked by values (hub 33, at `87235d1`)

- Tables of the #33 proof run are tracked in `results/` on `main`; they are the reference of this job. The 18 tables of #32 reproduce there (14 byte for byte, the rest by value).
- Check counts on `main` (`results/checks/<point>/gate_summary.csv`), 0 FAIL everywhere: b1: R8 93, S3 413, S6 514 WARN; final: R8 73, S3 383, S6 510, X12 2; final_stage4: R8 469, S3 2,338, S6 2,894, X12 2; results: X1 619, X3 16, X8 2, X12 18. R5 0 at every point.
- Solves of the #33 proof run, by solve.py's own log: 137 OPTIMAL (18 S0, 18 FINAL, 3 JAM_TRANSPORT base, 98 Stage 4); `results/results_runs.csv` holds 119 energy and transport rows and 51 sector rows (17 sector models).
- Hash order: the B1 runners build name lists with `list(set(...))`, about 50 uses in each of the 31 tracked `B1_Base_Scenarios*.py` files under `areas/`; 27 `A2_Compiler*.py` files use it at least once. `config/execution/run_settings.csv` row `python_hash_seed` 0 and `run.py` (`self.env`) set `PYTHONHASHSEED`. The #33 GAPS records that a compile under the fixed seed rewrites 40 `B1_Output_Params` files and 6 RD_AFOLU `A2_Output_Params` files in another row order with equal values, and one file prints 0 for 0.0.
- Side files rewritten by every run and read by nothing (per #33 GAPS): 17 `SelectedResults.csv` and 2 `Blend_Shares_0.pickle` in model folders.
- Incident 3: `clewise/pipeline/stage4_run.py` (`Run.solve`) takes status and objective from the output file whenever it exists, whatever `solve.py` returned, and `main()` exits 0 whatever the statuses; `run.py` (`stage4_solve`) does not read the Stage 4 statuses; `clewise/pipeline/solve.py` returns the CPLEX process code (0 on an infeasible model) and removes an old output only on the CPLEX path; no check in `config/gates/checks.csv` fails on a status other than OPTIMAL.
- Published energy totals: `published_totals_comparison.csv` writes every energy row with comparison `level` (`clewise/results/sector_tables.py`, function `published_totals`). Four of the 22 are published reductions: GUA-T005 (1,184.9 kt, reduction against BAU, 2035), GUA-T007 (7,211.6 kt, cumulative reduction 2026 to 2035), HON-T008 (2,519.1 kt, reduction against BAU, 2030), HON-T009 (3,778.6 kt, 2035). Model cuts on `main` (`paper_indicators.csv`, `energy_emissions_total minus BAU`, sign reversed): GUA_ENERGY NDC 2035 6,392.4 kt; HON_ENERGY NDC 2030 2,091.6 kt and 2035 2,368.0 kt. The sector rows already carry their kind in `inputs/scenarios/published_sector_totals.csv` (column `comparison`).
- GUA_AFOLU: not in `config/gates/models.csv`; its own scripts in `areas/Guatemala/GUA_AFOLU/` (`1_csv_generation.py`, `3_append.py`, `7_run_model_mathprog.py`, `output_rearreg.py`, model file `Long_Model.txt`). Solved in LAC_SECTORS_GUA_FIX (`_LAC_HUB/sectors_gua_fix_20261130T212506Z/solve_status.csv`, scripts in its `scripts/`): BAU 6,450.39, NDC 6,515.15, LTS 6,532.00, all OPTIMAL.

## 4. Setup

- Environment, machine file, PATH, Excel lock, at most three background tasks, disk pruning: as in section 4 of the LAC_STRUCTURE_LAYOUT brief and as its GAPS records them. Python of `C:\clw_machine\machine.json` for the pipeline, `-I` for your own scripts. Solver: the cell of `config/execution/solver.csv`.
- New clone: `git clone https://github.com/luviga/clewise-lac C:\clw_guards`. Branch `job/guards` from `origin/main`. Start check: `git rev-parse HEAD^{tree}` gives `94ca3d8b860aa56883e909ee8529ac28296eb416`. If `main` has moved, record the new head in REPORT and GAPS, read `git log 87235d1..origin/main`, and continue from it.
- Free space on C: at least 60 GB at the start; if less, record it, stop before the proof run and write the outputs.
- One UTC stamp at the start, format `YYYYMMDDTHHMMSSZ`. Job folder `C:\clw_guards\_LAC_HUB\run_guards_<stamp>\`; copy this brief into it.
- Temporary folder `C:\clw_guards_tmp` (the proof clone and the reference copy live inside it).
- Write only inside `C:\clw_guards`, `C:\clw_guards_tmp` and `C:\clw_excel_lock`. Read-only, never write: `C:\clw_machine`, `C:\Users\luisfernando\Desktop\OSeMOSYS\MODELS_LAC_5` (except reading this brief), `C:\Users\luisfernando\Desktop\OSeMOSYS\LAC_sources_archive\`, every other `C:\clw_*` folder, anything under Dropbox and OneDrive.

## 5. Work

### Step 0. Start state

Run `py -I run.py test` and `py -I clewise/gates/models_table.py --check` in the new clone; record the counts. Copy `results/` of `origin/main` to `C:\clw_guards_tmp\reference_results\` (from Git, before anything runs).

### Step 1. Order from the names, no seed

1. In every B1 runner and A2 compiler that a row of `config/gates/models.csv` names, write `sorted(set(...))` where the code builds a list from a set whose order reaches a written file. Where the elements mix types and `sorted` raises, sort with `key=str`. Change no other line of those files. Search `clewise/` and `run.py` for any other iteration over a set or a dict built from a set whose order reaches a written file, and sort it the same way.
2. Gate 1a: compile all models (the steps of `run.py` up to and including the B1 compile) twice from a clean state, once with `PYTHONHASHSEED=0` and once with `PYTHONHASHSEED=12345` set in the environment (temporarily, through an environment variable of your own script, not a tracked file). Every compiled file must be byte-identical between the two. A file that differs: find the set behind it and sort it; repeat.
3. Gate 1b: every compiled file equals the committed file of `main` by value (the same rows as a multiset, numbers equal within 1e-9 relative, 0 equal to 0.0). Any other difference is a failure.
4. Then remove the row `python_hash_seed` from `config/execution/run_settings.csv` and the code in `run.py` that reads it and sets `PYTHONHASHSEED`; the docs lines that mention it change with it.
5. Commit A: the code of this step and its tests. Commit B: the compiled files in their new order, with nothing else, and a message that says the values are unchanged.

### Step 2. Side files

Search the code for any reader of `SelectedResults.csv` and `Blend_Shares_0.pickle`. Where nothing reads them, stop tracking them (`git rm --cached`) and add `.gitignore` patterns scoped to those two file names. Where something reads one, keep it tracked and record the reader in GAPS.

### Step 3. A solve that fails stops the run

One rule: a solve counts only if this solve wrote its output and the status is OPTIMAL; anything else is FAILED and stops the run.

1. `clewise/pipeline/solve.py`: delete the output file and any conflict file of the run before any solver starts (GLPK and CPLEX paths alike); exit 1 when the status read after the solve is not OPTIMAL or the output is missing.
2. `clewise/pipeline/stage4_run.py`: record status FAILED and an empty objective when `solve.py` exits non-zero; never read an output file that the current call did not write; `main()` exits 1 when any record of the call is not OPTIMAL. The LTS-OPT limits (`limits()`) are written only from an LTS solve of the same run with status OPTIMAL.
3. `run.py`: the Stage 4 steps stop the run when `stage4_run.py` exits non-zero; the Stage 0 and Stage 3 solves and the B1 runner solves (`b1_solves.jsonl`) stop the run on any status other than OPTIMAL, with the model, scenario and status in the message.
4. Tests in `tests/` (small model of `tests/solve/`): (a) an OPTIMAL output left from an earlier solve beside a call of `solve.py` that cannot start is reported FAILED, the old file is gone, and the exit code is 1; (b) an infeasible small model gives exit 1 from `solve.py`; (c) `stage4_run.py` exits 1 when one of its solves fails; (d) the run step that calls Stage 4 stops on that exit code. Run each test once with the fix reverted to show it fails without it, and record that in REPORT.

### Step 4. Published energy totals by kind

1. New tracked input `inputs/scenarios/published_energy_totals.csv`, with the columns of `inputs/scenarios/published_sector_totals.csv` plus `from_year`: one row for each energy total that `published_totals_comparison.csv` lists today (22 rows), with `comparison` one of `level`, `cut against BAU`, `cumulative cut against BAU`, taken from the wording of the published document (document, page and quantity as printed, as the published values register and the verified values table of `_LAC_HUB/ndc_verify_20261121T233937Z/` record them; the document is the source, those tables are leads). `from_year` is filled only for a cumulative cut.
2. `published_totals` in `clewise/results/sector_tables.py` reads the energy rows from that table: a level compares the scenario value of the year; a cut against BAU compares BAU minus the scenario in the year; a cumulative cut compares the sum of BAU minus the scenario from `from_year` to the year. A published year before the model's first year keeps an empty model value, as today.
3. Hand checks for REPORT: GUA-T005 model 6,392.4 kt; HON-T008 2,091.6 kt; HON-T009 2,368.0 kt; GUA-T007 the sum of the yearly GUA_ENERGY NDC cuts 2026 to 2035, computed by hand from `paper_indicators.csv` and equal to the table. Every row whose kind stays `level` keeps its model value of `main`.

### Step 5. GUA_AFOLU in the command

1. Add GUA_AFOLU to the command with the fewest changes: one row in `config/gates/models.csv` with its own `kind`, and its script steps in a tracked table (the scripts, their order and arguments), which `run.py` runs for BAU, NDC and LTS as LAC_SECTORS_GUA_FIX did (read its `scripts/fix_solve.py` and `fix_run.py` for how). Its scripts change only where a path must follow the layout; no data, structure or model file changes.
2. Its data files equal its committed files by value (no input change). Its three solves: OPTIMAL with objectives 6,450.39, 6,515.15 and 6,532.00 (equal within 1e-6 relative). Its emissions enter `sector_emissions.csv` through `config/results/model_emission_units.csv`, its runs `results_runs.csv`, and any published Guatemala land-use total of `inputs/scenarios/published_sector_totals.csv` that names it is compared.
3. If the check suite cannot read a model of this kind, the models table marks it out of the checks in one column with the reason, and GAPS records it; no check changes its logic.

### Step 6. Docs

`README.md` and `docs/file-map.md`: the new input table, the GUA_AFOLU kind, the removed seed setting, the solve rule of step 3. Nothing else in `docs/`.

### Step 7. The proof run

Push the branch. From a clean clone of the pushed branch, `C:\clw_guards_tmp\proof`, run once:

```
py -I run.py --reference-results C:\clw_guards_tmp\reference_results
```

Gates, in the order the run meets them:

1. After the compile, `git status --short` in the proof clone shows no change to a tracked file.
2. Checks at `b1`, `final`, `final --stage4` and `results`: 0 FAIL, every count equal to section 3 (GUA_AFOLU adds rows only if the suite reads it; list any).
3. Every solve OPTIMAL: 119 energy and transport runs and 54 sector runs; solve.py's log counts 137 (140 if the GUA_AFOLU solves go through solve.py).
4. Every table of `reference_results` equal by value within 1e-9 relative in every row and column, except: `published_totals_comparison.csv` (the `comparison` column and the model value of the re-kinded rows, listed one by one); the new GUA_AFOLU rows of `results_runs.csv` and `sector_emissions.csv`; `run_record.csv`. A sector objective that differs by less than 1e-6 relative while its data files are equal by value is solver rounding: list it. Any other difference is a failure.

A gate that fails: find the cause, fix it in the branch, rerun from the first step the fix touches (`--from`), and record it in PROGRESS and GAPS. A difference whose cause you cannot find and fix is reported in REPORT with its file, key and values; then open the pull request anyway, with the failed gate at the top of its description and of REPORT.

### Step 8. Gates of the job

1. All gates of steps 1 and 7 pass; every test passes; `git diff --check` clean.
2. Diff scope: the runner and compiler lines of step 1 and the compiled files in their new order; `run.py`; `clewise/`; `config/execution/run_settings.csv`; `config/gates/models.csv`; the new script-step table; `config/results/model_emission_units.csv`; `inputs/scenarios/published_energy_totals.csv`; GUA_AFOLU path lines; `.gitignore`; `README.md`; `docs/file-map.md`; `tests/`; `results/`; your job folder. Any other file: name it in CHANGES with the reason.
3. `git log` of your commits: author luviga as the clone is configured; no attribution line and no generated-with line (check `git log -1 --format=%B` after each commit and amend if one appears); no em dash.

### Step 9. Pull request

- Commits on `job/guards`, pushed without force: A (sorted names, seed removed, tests); B (compiled files in their new order only); C (side files untracked); D (solve rule and tests); E (published energy totals table and writer); F (GUA_AFOLU in the command); G (docs); H (`results/` from the proof run, copied from the proof clone); I (your job folder).
- Open one draft pull request titled "LAC_RUN_GUARDS: no hash seed, a failed solve stops the run, published totals compared by kind, Guatemala land use in the command", body taken from CHANGES, with the proof gates and their counts at the top. No generated-with line.
- At the end, empty `C:\clw_guards_tmp` and leave `C:\clw_guards` in place.

## 6. Outputs

All three in the job folder, same stamp, plain English, no em dashes.

`REPORT_LAC_RUN_GUARDS_<stamp>.md`: pull request number and commit titles; the lines changed by step 1 (count per file) and the gate 1a and 1b results; side files untracked; the solve rule with each test and its result with and without the fix; the 22 energy rows with their kind, document and page, and the hand checks; GUA_AFOLU objectives and its sector emission rows; every proof gate with its counts; check counts beside section 3; solves by status; seconds per step of the proof run (from `workspace/`, reported here, never tracked).

`GAPS_LAC_RUN_GUARDS_<stamp>.md`: every choice made with the selection rule, with the options; every other judgement call and its reason; "Known-limitation candidates"; anything left unchecked; incidents.

`CHANGES_LAC_RUN_GUARDS_<stamp>.md`: file by file, what changed and why, in two or three lines each (the compiled files of commit B as one line per model).

Tables in the job folder: `PROGRESS.md`, the reproduction table against `reference_results`, the check counts against section 3, the order gate (file, bytes equal under both seeds, values equal to `main`).
