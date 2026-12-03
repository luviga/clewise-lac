# BRIEF LAC_STAGE4_PACE: the building pace of OPT as the larger of the record year and the country's own pathways, on draft #30 (no energy solve)

Repository: https://github.com/luviga/clewise-lac, `main` at `e507e0d`. Draft pull request #30 on branch `job/stage4-inputs`, head `7a9cc4b` (jobs LAC_STAGE4_INPUTS and LAC_STAGE4_FIX; job folders `_LAC_HUB/stage4_inputs_20261201T233530Z/` and `_LAC_HUB/stage4_fix_20261203T013100Z/`). This job adds commits on top of that head, in the clone that built it.

You work alone and to the end. Never ask Luis anything and never wait for a reply. Where this brief leaves a choice, take the option that changes least and record it in GAPS. If something blocks a step, record it, finish every step you still can, and write the three output files anyway. Never mark the pull request ready, never merge, never force-push and never rebase. Estimate: 1 to 2 hours. Keep `PROGRESS.md` in your job folder current after every step.

## 1. Goal

Rule 7 of the OPT definition limits how fast OPT and LTS-OPT build each plant group. LAC_STAGE4_FIX set that limit to the largest single-year addition on record. Its own table `pace_against_pathways.csv` shows that BAU, NDC and LTS need faster building than the record in 467 group-years, so at the record pace OPT could not build what BAU builds and LTS-OPT could not follow LTS. Luis decided on 2 December 2026 (hub 25): the limit of each plant group is the larger of the record year and the fastest pace the country's own BAU, NDC and LTS files need. This job writes that rule, rebuilds the OPT and LTSOPT files, and proves that only the build limits moved.

## 2. Rules

Standard, unchanged from the LAC_STAGE4_FIX brief (copy in `_LAC_HUB/stage4_fix_20261203T013100Z/BRIEF_LAC_STAGE4_FIX.md`, section 2): values in tables, never in a script; no technology name, fuel name or number in code; `OSeMOSYS_Model.txt` unchanged; facts from values; plain English, no em dashes, no attribution lines in commits (check `git log -1 --format=%B` after each commit and amend if one appears), pull requests named by number, no commit hashes and no machine paths in tracked files. The energy chain is never solved here; files are checked with `glpsol --check` only.

Rule 7, as decided:

- Pathway pace of a plant group in a country: the largest `build_needed_gw` of that group over the scenarios BAU, NDC and LTS and over every year after the first projection year (the first year after `history_end_year` is left out, because it measures the step from the last history year). `build_needed_gw` is defined as in `pace_against_pathways.csv` of LAC_STAGE4_FIX: the increase, from one year to the next, of the capacity the group needs to produce the sum of its activity lower limits in the FINAL file, where that increase exceeds the fall in residual capacity.
- Limit of the group: the larger of the record limit of `config/scenarios/rules/build_rate_limits.csv` and the pathway pace. A group with no record takes the pathway pace. A group with neither gets no limit and is listed.
- The limit is written as before: TotalAnnualMaxCapacityInvestment in OPT and LTSOPT, every year after `history_end_year`, on every power plant of the group, with the two guards of LAC_STAGE4_FIX (a committed build above the limit becomes the limit of that technology and year; a lower limit already in the BAU FINAL file stays).
- The pathway pace is computed every run from the FINAL files of BAU, NDC and LTS. It is stored in no input table.

Scope is frozen. Do only what section 5 lists. Anything new goes to GAPS under "Known-limitation candidates". Do not fix it.

## 3. Facts checked by values at `7a9cc4b` (hub 25)

- `config/scenarios/rules/build_rate_limits.csv`: 50 rows (Dominican Republic 8, Costa Rica 6, Ecuador 8, Guatemala 9, Honduras 10, Jamaica 9), window 2000-2024. Rows with an empty `largest_addition_mw`: Dominican biogas; Guatemala natural gas; Honduras natural gas, biogas and nuclear; Ecuador geothermal; Jamaica geothermal and biogas.
- `config/scenarios/opt_limit_classes.csv` holds the rule row OPT7 (`selection` computed, `computed_set` `build_rate_table`). `opt_build_limits.csv` of LAC_STAGE4_FIX: 2,821 keys with columns model, technology, group, year, record_limit_gw, committed_build_gw, value_written_gw, guard; 12 keys carry the guard "committed build above the limit".
- `pace_against_pathways.csv` of LAC_STAGE4_FIX: 4,035 rows with columns country, model, scenario, group, year, capacity_needed_gw, increase_gw, residual_fall_gw, build_needed_gw, record_limit_gw, above_record; 467 rows above the record (BAU 122, NDC 152, LTS 193).
- Largest `build_needed_gw` after 2025 that the hub read from that table, beside the record: Ecuador solar 0.672 (LTS and NDC, 2032) against 0.0225; Ecuador wind 0.513 (2032) against 0.02857; Guatemala solar 0.926 (LTS, 2036) against 0.08; Guatemala wind 0.793 (LTS, 2036) against 0.0759; Costa Rica wind 0.362 (LTS, 2036) against 0.0816; Costa Rica solar 0.017 (LTS, 2036) against 0.0101; Dominican solar 0.534 (LTS, 2050) against 0.2696; Jamaica solar 0.184 (LTS, 2036) against 0.0375; Jamaica wind 0.068 (LTS, 2037) against 0.0603; Guatemala geothermal 0.235 (BAU, 2040) against 0.015; Honduras hydro 0.135 (2026) against 0.1108; Honduras oil engines and turbines 0.808 (BAU, 2029) against 0.3229.
- Groups with a build needed and no record: Guatemala natural gas (50 group-years) and Dominican biogas (6).
- Suite at `7a9cc4b`: 0 FAIL at `b1` (5,346 WARN) and at `final` with `--stage4` (4,726 WARN). Tests: `test_gates.py` 48, `test_stage4.py` 8, `test_ao_safe_save.py` 5, `test_ao_cost_repair_manager.py` 4.

## 4. Setup

- Environment: the Anaconda Python the pipeline uses and glpsol, paths in `C:\clw_machine\machine.json`. Run your own scripts with `-I`.
- Clone: `C:\clw_stage4`, which exists. Start check: `git -C C:\clw_stage4 status --short` prints nothing tracked, `git rev-parse HEAD` starts with `7a9cc4b`, and after `git fetch origin` the branch `origin/job/stage4-inputs` is at the same commit. If the head differs, record it, read `git log 7a9cc4b..HEAD`, and continue.
- One UTC stamp at the start, format `YYYYMMDDTHHMMSSZ`. New job folder `C:\clw_stage4\_LAC_HUB\stage4_pace_<stamp>\`; copy this brief into it. Reuse the scripts of `_LAC_HUB/stage4_fix_20261203T013100Z/scripts/`; a script you change is saved under a new name in your folder's `scripts\`.
- Baseline: the head itself. The 18 FINAL files and the 77 Stage 4 files of LAC_STAGE4_FIX should be in the clone's model folders. Before any edit, copy them to `C:\clw_stage4_tmp\head` with their SHA-256 in `baseline_files.csv`. If any is missing, rebuild it from the head first and say so in GAPS.
- Write scope inside the clone: `stage4_apply.py`; `config/scenarios/opt_limit_classes.csv`; `config/scenarios/scenario_catalogue.csv` (the wording of rule 7 only); `test_stage4.py`; `PIPELINE_WORKFLOW.md`; your job folder. Nothing else. `config/scenarios/rules/build_rate_limits.csv` does not change.
- Write only inside `C:\clw_stage4` and `C:\clw_stage4_tmp`. Never delete `C:\clw_stage4_tmp\downloads\` or anything in it. Read-only, never write: `C:\Users\luisfernando\Desktop\OSeMOSYS\MODELS_LAC_5` (except reading this brief), `C:\clw_machine`, `C:\clw_auto`, `C:\clw_auto_tmp`, `C:\clw_auto_venv`, `C:\Users\luisfernando\Desktop\OSeMOSYS\LAC_sources_archive\`.
- At most three background tasks at a time. `git diff --check` runs with `-c core.whitespace=cr-at-eol`.

## 5. Work

### Step 0. Tests and baseline
Run the four test files (48, 8, 5 and 4 pass at the head). Build the baseline of section 4. Record the suite counts of section 3 from `_LAC_HUB/stage4_fix_20261203T013100Z/gate_counts.csv` as the head counts.

### Step 1. The rule
1. Move the computation behind `pace_against_pathways.csv` into a function that `stage4_apply.py` calls (in `stage4_apply.py` itself or a module it imports). It reads the FINAL files of BAU, NDC and LTS of a model and `build_rate_limits.csv`, and returns the pathway pace of each group as section 2 defines it. The scenarios it reads are the scenarios of group `in_use` of `config/scenarios/scenario_catalogue.csv` (roles `base`, `ndc` and `lts`); take them from the table, never from names in code.
2. Rule OPT7 writes, per power plant and year, the larger of the record limit and the pathway pace of its group, then applies the two guards. Update the OPT7 row of `opt_limit_classes.csv` (basis and `computed_set`) so it states the rule and the files it reads.
3. Tests in `test_stage4.py`: a group whose pathway pace is above its record (the pace is written); a group whose record is above its pathway pace (the record is written); a group with no record and a pathway pace (the pace is written); a group with neither (no limit); the first projection year left out.
4. Rewrite the wording of rule 7 in the OPT and LTSOPT rows of `scenario_catalogue.csv` and in the Stage 4 section of `PIPELINE_WORKFLOW.md`: no plant group is built faster than the country's largest single-year addition on record or than its own BAU, NDC and LTS pathways build it, whichever is larger.

### Step 2. Rebuild and tables
1. Rebuild OPT and LTSOPT for the seven energy-chain models (14 files). No other file is rebuilt.
2. `opt_build_limits.csv` in your job folder, with the columns of LAC_STAGE4_FIX plus `pathway_pace_gw`, `pathway_scenario`, `pathway_year` and `limit_basis` (`record`, `pathway`, `committed build`, `existing lower limit`).
3. `pace_limits_by_group.csv`: country, group, technologies, record limit, pathway pace with its scenario and year, limit written, limit at the head.
4. `pace_against_pathways.csv` recomputed with a column for the new limit: the count of group-years after the first projection year in which BAU, NDC or LTS needs more than the new limit must be 0. List any row that is above it.
5. `build_rate_headroom.csv` recomputed as in LAC_STAGE4_FIX: 0 findings expected.

### Step 3. Gates
1. Against the baseline, key by key (`compile_diff.csv`, `compile_diff_unexplained.csv`): the 18 FINAL files and the 63 case files are byte-identical; in the 14 OPT and LTSOPT files only TotalAnnualMaxCapacityInvestment keys differ. `compile_diff_unexplained.csv` must be empty.
2. Every limit written is at or above the limit of the head for the same technology and year. A technology that had no limit at the head and has one now belongs to a group with no record and a pathway pace (expected: Guatemala PPNGS; the Dominican biogas plant if its pathway pace is above 0); list each.
3. The values of section 3 appear in `pace_limits_by_group.csv` as the pathway pace of their group, within 0.001 GW. A value that differs: recheck, then report both.
4. `glpsol --check` passes on the 14 rebuilt files. Suite at `final` with `--stage4`: 0 FAIL; every count that moved against the head has its cause in REPORT. The four test files pass, with the new tests. `py -I gates/models_table.py --check` exits 0.
5. Nothing outside the write scope in the diff; `git diff --check` clean; no em dash in files you wrote; no attribution line in any commit; generated data files stay out of git.

### Step 4. Pull request
- New commits on `job/stage4-inputs`, on top of `7a9cc4b`. Commit 1: the rule, the table row, the tests and the two wording changes. Commit 2: your job folder.
- Push. The pull request stays a draft. Append a section "Building pace of 2 December 2026" to its description, taken from CHANGES (`gh pr edit 30 --body-file`, keeping the existing text above it). If `gh` cannot do it, say so in GAPS.
- Delete the contents of `C:\clw_stage4_tmp` except `downloads\` at the end if the session allows; otherwise say so in GAPS.

## 6. Outputs

All three in the job folder, same stamp, plain English, no em dashes.

`REPORT_LAC_STAGE4_PACE_<stamp>.md`: the commit titles added to #30; `pace_limits_by_group.csv` in full; the number of build limit keys by `limit_basis`; the technologies that gained a limit; the count of pathway group-years above the new limit; headroom findings; suite and test counts; `glpsol --check` results.

`GAPS_LAC_STAGE4_PACE_<stamp>.md`: judgement calls and reasons; "Known-limitation candidates"; anything left unchecked; incidents.

`CHANGES_LAC_STAGE4_PACE_<stamp>.md`: file by file, what changed and why, two or three lines each.

End your session with a final message that states: FAIL count at `final`; test counts; the number of build limit keys by basis; the number of groups whose limit rose and the technologies that gained a limit; the count of pathway group-years above the new limit; and the number of headroom findings.
