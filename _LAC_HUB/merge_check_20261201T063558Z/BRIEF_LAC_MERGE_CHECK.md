# BRIEF LAC_MERGE_CHECK: the check suite on the tree main will have after the wave 2 merges, and the rebuilt models table

Repository: https://github.com/luviga/clewise-lac, `main` at `e5cf491` (#28 squash-merged on 30 November 2026). Open draft pull requests, each based on `f4a2d83` and reviewed by values in hub 23: #26 `job/sectors-cr` at `c178011`, #25 `job/sectors-gua` at `ba8691d`, #27 `job/sectors-hon` at `a21c012`.

You work alone and to the end. Never ask Luis anything and never wait for a reply. Where this brief leaves a choice, take the option that changes least and record it in GAPS. If something blocks a step, record it, finish every step you still can, and write the three output files anyway. Never mark a pull request ready and never merge. Never push to `main` and never push to `job/sectors-cr`, `job/sectors-gua` or `job/sectors-hon`.

## 1. Goal

Luis merges #26, #25 and #27 next, then a pull request with the rebuilt models table. Before he does, this job proves on the exact tree main will hold afterwards that the check suite reports no FAIL on all 24 models at `b1` and at `final`, and that the three test files pass. It also opens that models-table pull request. This job changes no model input, compiles nothing and solves nothing.

## 2. The standard

The repository's standard holds: values in tables and workbooks, never in a script; `OSeMOSYS_Model.txt` unchanged; names BAU, NDC, LTS only; plain English, no em dashes, no attribution lines in commits (check `git log -1 --format=%B` after each commit and amend if one appears); pull requests named by number; no commit hashes and no machine paths in tracked files.

Scope is frozen. Do only what section 5 lists. A FAIL, a test failure or any other finding goes to REPORT and GAPS with its cause as far as you can trace it. Do not fix it in any branch. Known open defects (do not fix, only count where asked): D1, checks R4, R5 and R12 treat two values at or above 99,999 as equal for every parameter, so the suite does not see 132 CR_IPPU keys where BAU and NDC differ; D2, the merged align register names scenarios that no longer exist (HON_WASTE NDCcond and NDCincond, ECU_WASTE, GUA_WASTE NDP, NDPhigh and NDPlow, JAM_TRANSPORT NDP, NDCNEW and LTSNEW, GUA_ENERGY LTSOPT), so R1 leaves those rows unchecked.

## 3. Facts already checked by values (hub 24)

- The tree of `main` at `e5cf491` equals the tree of the #28 head that hub 23 reviewed.
- The three wave 2 pull requests and #28 share no file. #26 changes 899 files, #25 663, #27 684. None of the three touches `gates/`, `config/`, `lac_tables.py`, test files or any model folder outside its own country's sector models.
- Merging `origin/main`, `origin/job/sectors-cr`, `origin/job/sectors-gua` and `origin/job/sectors-hon` gives a tree whose diff from `f4a2d83` is exactly the union of the four pull requests' files (2,879 paths, no conflict).
- `config/gates/models.csv` on `main` lists old scenario names for eight models: CR_AFOLU, CR_IPPU and CR_WASTE `BAU|NDCincond|NDCcond|DCC`; GUA_IPPU and GUA_WASTE `BAU|NDP|NDPhigh|NDPlow`; HON_AFOLU `BAU|NDP|NDC`; HON_IPPU and HON_WASTE `BAU|NDCincond|NDCcond`. The sheet Scenarios of `B1_Scenario_Config.xlsx` of each of these models at its pull request head activates `BAU|NDC|LTS`. The rebuilt table must change these eight rows and no other.
- The table holds 24 models. GUA_AFOLU has no `OSeMOSYS_Model.txt` and is outside the suite.
- Suite results at the heads, which are your baselines: #28 (`_LAC_HUB/rules_fix2_20261130T212454Z/gate_counts.csv`, 16 models): `b1` 0 FAIL and 4,349 WARN, `final` 0 FAIL and 970 WARN. Wave 2: 0 FAIL in each of `_LAC_HUB/sectors_cr_fix_20261130T212450Z/gate_counts.csv`, `_LAC_HUB/sectors_gua_fix_20261130T212506Z/gate_counts.csv` and `_LAC_HUB/sectors_hon_fix_20261130T212507Z/gate_counts.csv` (three different column layouts; read each as it is). The wave 2 counts were made with the checking code of `f4a2d83`; the code on `main` adds R11, R12, the union of registers in R5 and an R1 fix, so wave 2 counts may move.
- Tests at the #28 head: `test_gates.py` 41 pass, `test_ao_safe_save.py` 5, `test_ao_cost_repair_manager.py` 4. The stale-table test in `test_gates.py` fails while the tracked models table differs from the builder's output, so it passes only on a tree with the rebuilt table.
- Commands, from the repository root: suite `py -I gates --point <b1|final> [--models ...] --out <folder>`; models table `py -I gates/models_table.py` (writes `config/gates/models.csv`) and `py -I gates/models_table.py --check`; tests `py -I test_gates.py` (the other two the same way). The `-I -m` forms do not work.
- The suite reads compiled data files that git ignores (`Executables/`): `<model path>/Executables/<scenario>_0/<scenario>_0.txt` at `b1`, and for the six energy models (column `stage3` yes) `<model path>/Executables/<folder>/<folder>.txt` at `final`, where `<folder>` comes from the scenario catalogue (`gates.config.final_folder`). These files exist only in the job clones: `C:\clw_rules` (built #28, head `136186b`, whose tree equals `main`) for every model outside the Costa Rica, Guatemala and Honduras sector folders; `C:\clw_sec_cr` (`c178011`) for `CostaRica/CR_AFOLU/t1_confection`, `CostaRica/CR_IPPU`, `CostaRica/CR_WASTE`; `C:\clw_sec_gua` (`ba8691d`) for `Guatemala/GUA_IPPU`, `Guatemala/GUA_WASTE`; `C:\clw_sec_hon` (`a21c012`) for `Honduras/HON_AFOLU/HON_AFOLU`, `Honduras/HON_IPPU`, `Honduras/HON_WASTE`. The three wave 2 clones are sparse.

## 4. Setup

- Environment: the Anaconda Python of the pipeline, path under key `anaconda` in `C:\clw_machine\machine.json`. Use `py` where the commands above say `py`; if `py` lacks a module (openpyxl, pandas, yaml), use the Anaconda Python for that command and say so in GAPS. Run your own scripts with `-I`.
- One UTC stamp at the start, format `YYYYMMDDTHHMMSSZ`.
- New full clone `C:\clw_mcheck` from GitHub. Temporary folder `C:\clw_mcheck_tmp`. Job folder `C:\clw_mcheck\_LAC_HUB\merge_check_<stamp>\`; copy this brief into it as `BRIEF_LAC_MERGE_CHECK.md`.
- Write only inside `C:\clw_mcheck` and `C:\clw_mcheck_tmp`. Read-only, never write, never run git commands that change them (no checkout, pull, fetch, merge, stash or reset): `C:\clw_rules`, `C:\clw_sec_cr`, `C:\clw_sec_gua`, `C:\clw_sec_hon`, `C:\clw_machine`, `C:\clw_scout`, `C:\clw_scout_ostram`, `C:\clw_scout_venv`, `C:\clw_fix`, `C:\Users\luisfernando\Desktop\OSeMOSYS\MODELS_LAC_5` (except reading this brief), `C:\Users\luisfernando\Desktop\OSeMOSYS\LAC_sources_archive\`. Read-only git commands (`rev-parse`, `status`, `diff`, `log`) in them are allowed. `C:\clw_sec_cr` holds an uncommitted edit of a PROGRESS.md: leave it.
- No Excel. Workbooks are read with openpyxl or pandas only.
- Disk: before copying, check free space on C:. Stop copying and record a block if it would fall below 30 GB.
- Rough duration: 1 to 3 hours.

## 5. Work

### Step 0. Start checks
Record each in REPORT; a failed check is a block for the steps that need it.
1. `git ls-remote origin` shows `main` at `e5cf491` and the three wave 2 branches at `c178011`, `ba8691d`, `a21c012`.
2. Each source clone: HEAD at the commit listed in section 3; `git status --porcelain --untracked-files=no` lists nothing inside the model folders this job copies from it.
3. Each source clone holds the data files of section 3 for every model it supplies (scenarios from the rebuilt table of step 2, BAU, NDC and LTS for the sector models). Write `source_files.csv` (model, scenario, point, source clone, relative path, size, last write time).

### Step 1. The merged tree
In `C:\clw_mcheck`, local branch `check/merged` from `origin/main`. Run `git merge --no-ff --no-edit origin/job/sectors-cr origin/job/sectors-gua origin/job/sectors-hon`. Gates: no conflict; `git diff --name-only origin/main check/merged` equals the union of the files of #26, #25 and #27 against `f4a2d83` (count them, expected 899 + 663 + 684 = 2,246). Never push `check/merged`.

### Step 2. Models table
On `check/merged`, run `py -I gates/models_table.py`. Gates: `git diff config/gates/models.csv` changes exactly the eight rows of section 3, each to scenarios `BAU|NDC|LTS` with base `BAU`, and no other row or column; `py -I gates/models_table.py --check` exits 0. Commit on `check/merged` (local only). Keep a copy of the file in `C:\clw_mcheck_tmp`.

### Step 3. Compiled data files
Copy into `C:\clw_mcheck`, same relative paths, only the data files the suite reads (section 3), each from the clone that built it. Copy nothing else from `Executables/` (no solver outputs, no result CSVs). After copying, compare each copied file with its source by size and SHA-256 and record it in `source_files.csv`. If a model's files are missing in its source clone, record that model as BLOCKED in REPORT and run the suite on the others; do not compile it.

### Step 4. Suite and tests on the merged tree
1. Suite at `b1` on all models of the table: `py -I gates --point b1 --out _LAC_HUB/merge_check_<stamp>/gates_b1`.
2. Suite at `final`: `py -I gates --point final --out _LAC_HUB/merge_check_<stamp>/gates_final`.
3. The three test files, temporary folder `C:\clw_mcheck_tmp`.
4. `gate_counts.csv`: point, check, class, model, count at the baseline (the job's own `gate_counts.csv` named in section 3: the #28 file for its sixteen models, each wave 2 file for its models), count now, equal (yes or no). Count rows of `gate_results.csv`.
5. For every row of `gate_counts.csv` with equal = no, find the cause: a new or changed check of the code on `main` (name it), or something else. List them in REPORT with one example row each. Expected: 0 FAIL at both points; WARN may move only for the eight wave 2 models and only through the checks the code on `main` added or changed.
6. Count the rows R1 leaves unchecked per model (the suite prints `r1_unchecked` per model at `b1`) and the share of them that belong to defect D2 (scenario names absent from the model's current scenarios). Count the CR_IPPU keys of defect D1 (both values at or above `no_limit_at_or_above` and different), expected 132.
7. A FAIL or a test failure: record it with its cause in REPORT and GAPS and carry on. Do not change any file to make it pass.

### Step 5. Pull request for the models table
1. In `C:\clw_mcheck`, branch `job/models-table` from `origin/main`. Copy `config/gates/models.csv` from `check/merged` (byte for byte; compare SHA-256) and your job folder, with REPORT, GAPS, CHANGES, the brief copy, `source_files.csv`, `gate_counts.csv`, `gates_b1/gate_summary.csv`, `gates_final/gate_summary.csv`, and each `gate_results.csv` if under 50 MB. No other file.
2. Before committing, check that no file name in your job folder appears in `gates/*.py` or `config/gates/*.csv` (`git grep -n <name> -- gates config/gates`) apart from `gate_results.csv` and `gate_summary.csv`, which the suite writes and never reads from job folders; rename any that does. The suite reads registers from every job folder by file name, and your folder must add nothing it reads.
3. Commit 1: `config/gates/models.csv`. Commit 2: the job folder. Push `job/models-table`. Open one draft pull request titled "Models table: BAU, NDC and LTS for the Costa Rica, Guatemala and Honduras sector models", body taken from CHANGES, with a first line saying it is merged after #26, #25 and #27 and that `test_gates.py` fails on this branch alone until they are merged.
4. Gates: `git diff --name-only origin/main job/models-table` lists only `config/gates/models.csv` and files in your job folder; `git diff --check -c core.whitespace=cr-at-eol` clean; no file above 50 MB; no em dash in files you wrote; no attribution line in either commit.
5. Final check: merge `job/models-table` into a second local branch from `check/merged` (`git merge --no-ff --no-edit job/models-table`); it must merge with no conflict and leave `config/gates/models.csv` unchanged. Never push it.

### Step 6. Clean up
Delete `C:\clw_mcheck_tmp` if the session allows; otherwise say so in GAPS. Keep `C:\clw_mcheck` (Luis deletes it after the models-table pull request is merged).

## 6. Outputs

All three in the job folder, with the same stamp, plain English, no em dashes.

`REPORT_LAC_MERGE_CHECK_<stamp>.md`: the pull request number; step 0 results; the merged tree check of step 1 with counts; the eight table rows before and after; the copy table summary; FAIL and WARN totals at `b1` and `final` for all models and per pull request (#28's sixteen models, #26's three, #25's two, #27's three), against the baselines; every count that moved, with its cause; the R1 and D1 counts of step 4.6; test counts; any model BLOCKED.

`GAPS_LAC_MERGE_CHECK_<stamp>.md`: every judgement call and its reason; "Known-limitation candidates"; anything left unchecked; incidents.

`CHANGES_LAC_MERGE_CHECK_<stamp>.md`: file by file, what changed and why, two or three lines each.

End your session with a final message that states the pull request number, FAIL counts at `b1` and `final`, test counts, and the tree hash of `check/merged` after step 2 (in the message only, never in a tracked file).
