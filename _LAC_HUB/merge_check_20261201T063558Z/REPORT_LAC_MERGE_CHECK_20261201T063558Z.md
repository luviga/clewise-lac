# REPORT LAC_MERGE_CHECK 20261201T063558Z

Pull request: #29 (draft), "Models table: BAU, NDC and LTS for the Costa Rica, Guatemala and Honduras sector
models". It is merged after #26, #25 and #27.

## Summary

| Item | Result |
|---|---|
| Merged tree (`main` with #26, #25, #27) | no conflict; changed paths equal the union of the three pull requests |
| Models table | exactly the eight rows of the brief change, each to `BAU|NDC|LTS` with base `BAU`; `--check` exits 0 |
| Compiled data files | 90 copied (72 at `b1`, 18 at `final`), size and SHA-256 equal to the source; no model BLOCKED |
| Suite at `b1`, 24 models | 0 FAIL, 5,346 WARN (baseline 0 FAIL, 5,610 WARN) |
| Suite at `final`, 6 energy models | 0 FAIL, 970 WARN (baseline 0 FAIL, 970 WARN) |
| Counts that moved | 3 rows, all R7 WARN of the Honduras sector models, all down; cause: the #27 baseline was measured without `A2_Output_Params` (below) |
| Tests | `test_gates.py` 41 pass, `test_ao_safe_save.py` 5 pass, `test_ao_cost_repair_manager.py` 4 pass (run without `-I`; under `-I` it stops at import) |
| R1 unchecked | 5,209 at `b1`; 1,065 of them (20.4 percent) are defect D2 |
| D1, CR_IPPU keys | 132, as expected |

## Step 0. Start checks

1. `git ls-remote origin`: `main`, `job/sectors-cr`, `job/sectors-gua` and `job/sectors-hon` at the commits the
   brief lists. Pass.
2. Source clones: the #28 job clone, the #26, #25 and #27 job clones each have HEAD at the commit the brief
   lists. `git status --porcelain --untracked-files=no` lists only
   `_LAC_HUB/sectors_cr_fix_20261130T212450Z/PROGRESS.md` in the #26 job clone (the edit the brief names, outside the
   model folders) and nothing in the other three. The tree of the #28 job clone HEAD equals the tree of `origin/main`.
   Pass.
3. Every data file the suite reads exists in its source clone: 90 files, 0 missing (`source_files.csv`). Pass.

## Step 1. The merged tree

Local branch `check/merged` from `origin/main`, then
`git merge --no-ff --no-edit origin/job/sectors-cr origin/job/sectors-gua origin/job/sectors-hon`: no conflict, no
unmerged path.

| Listing | #26 | #25 | #27 | Union | `origin/main` to `check/merged` |
|---|---|---|---|---|---|
| `git diff --name-only` (rename detection on, git's default) | 899 | 663 | 684 | 2,246 | 2,246 |
| `git diff --no-renames --name-only` | 1,107 | 805 | 818 | 2,730 | 2,730, identical list |

With rename detection on, the counts match the brief, but git pairs deleted and added files differently in each
diff, so 136 paths are listed under their old name in one listing and the new name in the other (272 lines differ;
for example `Honduras/HON_IPPU/A2_Output_Params/NDCcond/...` against `CostaRica/CR_IPPU/A2_Output_Params/NDCincond/...`).
Without rename detection every added and deleted path is listed, and the two lists are identical. No path is changed
by two of the three pull requests, and none is changed by both #28 and one of them.

## Step 2. Models table

`py -I gates/models_table.py` on `check/merged` wrote 24 models. `git diff config/gates/models.csv`: 8 insertions,
8 deletions, only the `scenarios` column of these rows:

| Model | Before | After |
|---|---|---|
| CR_AFOLU | `BAU|NDCincond|NDCcond|DCC` | `BAU|NDC|LTS` |
| CR_IPPU | `BAU|NDCincond|NDCcond|DCC` | `BAU|NDC|LTS` |
| CR_WASTE | `BAU|NDCincond|NDCcond|DCC` | `BAU|NDC|LTS` |
| GUA_IPPU | `BAU|NDP|NDPhigh|NDPlow` | `BAU|NDC|LTS` |
| GUA_WASTE | `BAU|NDP|NDPhigh|NDPlow` | `BAU|NDC|LTS` |
| HON_AFOLU | `BAU|NDP|NDC` | `BAU|NDC|LTS` |
| HON_IPPU | `BAU|NDCincond|NDCcond` | `BAU|NDC|LTS` |
| HON_WASTE | `BAU|NDCincond|NDCcond` | `BAU|NDC|LTS` |

Base scenario stays `BAU` in all eight. `py -I gates/models_table.py --check` printed "equals the builder output"
and exited 0. Committed on `check/merged` (local only).

## Step 3. Compiled data files

| Source clone | Models | Files |
|---|---|---|
| #28 job clone | the 16 models of #28 (energy models at `b1` and `final`) | 66 (48 at `b1`, 18 at `final`) |
| #26 job clone | CR_AFOLU, CR_IPPU, CR_WASTE | 9 |
| #25 job clone | GUA_IPPU, GUA_WASTE | 6 |
| #27 job clone | HON_AFOLU, HON_IPPU, HON_WASTE | 9 |

90 files, 21,649,058 bytes, copied to the same relative paths in the job's clone; each copy has the size and SHA-256
of its source (`source_files.csv`). Nothing else was copied from `Executables/`. Free space on C: stayed above
130 GB. No model BLOCKED. The suite's S0 check (data file against the tracked `B1_Output_Params`) reports nothing on
the merged tree, so every copied `b1` file agrees with the tables the merged branches hold.

## Step 4. Suite and tests on the merged tree

### Totals against the baselines

| Point | Group | FAIL baseline | FAIL now | WARN baseline | WARN now |
|---|---|---|---|---|---|
| `b1` | all 24 models | 0 | 0 | 5,610 | 5,346 |
| `b1` | #28, 16 models | 0 | 0 | 4,349 | 4,349 |
| `b1` | #26, CR_AFOLU, CR_IPPU, CR_WASTE | 0 | 0 | 405 | 405 |
| `b1` | #25, GUA_IPPU, GUA_WASTE | 0 | 0 | 18 | 18 |
| `b1` | #27, HON_AFOLU, HON_IPPU, HON_WASTE | 0 | 0 | 838 | 574 |
| `final` | all (the six energy models of #28) | 0 | 0 | 970 | 970 |

Baselines: #28 `_LAC_HUB/rules_fix2_20261130T212454Z/gate_counts.csv` (column `final`, the counts at its head);
#26 `_LAC_HUB/sectors_cr_fix_20261130T212450Z/gate_counts.csv` (`count_now`); #25
`_LAC_HUB/sectors_gua_fix_20261130T212506Z/gate_counts.csv` (`count_now`); #27
`_LAC_HUB/sectors_hon_fix_20261130T212507Z/gate_counts.csv` (`now`). The sector models have no `final` point. No row
of the repository-wide checks (R3, R11) appears at either point. `gate_counts.csv` holds 93 rows by point, check,
class and model (rows that are 0 at both ends come from the #28 file, which lists its R12 FAIL rows fixed by #28).

### Counts that moved

| Point | Check | Model | Baseline | Now | Example row of the baseline (none remain now for HON_IPPU, HON_WASTE) |
|---|---|---|---|---|---|
| `b1` | R7 WARN | HON_AFOLU | 445 | 264 | still present for the 264: BAU TotalAnnualMaxCapacity Techs_Auto, 2.4745, "UNTRACED: 33 cells in 2018-2050" |
| `b1` | R7 WARN | HON_IPPU | 39 | 0 | BAU TotalTechnologyAnnualActivityUpperLimit IMP_STOR, 0, "UNTRACED: 33 cells in 2018-2050" |
| `b1` | R7 WARN | HON_WASTE | 44 | 0 | BAU TotalTechnologyAnnualActivityUpperLimit AD, 0, "UNTRACED: 33 cells in 2018-2050" |

Cause: not a check that the code on `main` added or changed, and not a change of inputs. The #27 job ran the suite on
a scratch root (its `scripts/hon_suite.py`) that copied `B1_Output_Params`, `Executables`, `OSeMOSYS_Model.txt` and
`B1_Scenario_Config.xlsx` of each model but not `A2_Output_Params`. R7 credits a limit value to "A2 table" when
`A2_Output_Params/<scenario>/<parameter>.csv` holds it; without those tables the values stay UNTRACED. Shown by two
runs in a temporary worktree of the #27 head (its own checking code, that of the base of the wave 2 pull requests), with the rebuilt models
table and the Honduras data files: with `A2_Output_Params` in place R7 is 264, 0, 0 (total 574 WARN, the counts of
the merged tree); with `A2_Output_Params` moved aside R7 is 445, 39, 44 (total 838 WARN, the #27 baseline exactly).
In the provenance of the first run, for example, HON_IPPU BAU IMP_STOR and LIME_PROD activity upper limits are
traced to `A2_Output_Params/BAU/TotalTechnologyAnnualActivityUpperLimit.csv`. So the WARN totals of #27 were
overstated by 264 and the merged tree reports the true count.

Every other count is equal to its baseline, including all counts of the five other wave 2 models, which were also
measured with the checking code of the base of the wave 2 pull requests: R11, R12, the union of registers in R5 and the R1 fix of `main` add no
row for any of the eight wave 2 models.

### Tests

Run from the job's clone on `check/merged` with TMP and TEMP set to the job's temporary folder.

| Test file | Command | Result |
|---|---|---|
| `test_gates.py` | `py -I test_gates.py` | 41 pass, 0 fail (test_models_table_is_current passes on this tree) |
| `test_ao_safe_save.py` | `py -I test_ao_safe_save.py` | 5 pass, 0 fail |
| `test_ao_cost_repair_manager.py` | `py -I test_ao_cost_repair_manager.py` | stops before any test: `ModuleNotFoundError: No module named 'ao_cost_repair_manager'` |
| `test_ao_cost_repair_manager.py` | `py test_ao_cost_repair_manager.py` | 4 tests, OK |

`-I` leaves the script's folder off the import path, and this test file imports a module from the repository root;
the same 4 tests pass without `-I`, as at the #28 head. Nothing in the test or module was changed.

### R1 unchecked rows and defect D2 (step 4.6)

The suite printed `r1_unchecked` per model at `b1`. A job script repeated the R1 loop with a reason for each
unchecked item; its per-model totals equal the suite's printed values for all 24 models.

| Model | Pull request | R1 unchecked | of which D2 | D2 share | Old names (D2 rows) |
|---|---|---|---|---|---|
| CR_ENERGY | #28 | 1,591 | 0 | 0 | |
| RD_AFOLU | #28 | 915 | 0 | 0 | |
| JAM_ENERGY | #28 | 447 | 0 | 0 | |
| ECU_USCUSS | #28 | 416 | 0 | 0 | |
| RD_ENERGY | #28 | 304 | 0 | 0 | |
| ECU_WASTE | #28 | 240 | 240 | 100 % | NDCcond 120, NDCincond 120 |
| GUA_ENERGY | #28 | 173 | 0 | 0 | |
| HON_ENERGY | #28 | 130 | 0 | 0 | |
| ECU_IPPU | #28 | 101 | 0 | 0 | |
| ECU_Energy | #28 | 56 | 0 | 0 | |
| RD_WASTE | #28 | 2 | 0 | 0 | |
| GUA_WASTE | #25 | 495 | 495 | 100 % | NDP 165, NDPhigh 165, NDPlow 165 |
| HON_WASTE | #27 | 336 | 330 | 98.2 % | NDCcond 165, NDCincond 165 |
| CR_WASTE | #26 | 3 | 0 | 0 | |
| the other 10 models | | 0 | 0 | | |
| Total | | 5,209 | 1,065 | 20.4 % | |

All D2 rows come from `_LAC_HUB/align_20261124T021708Z/value_register.csv`. The other unchecked items are: register
values that are not numbers (1,124), rows whose unit says the compiler converts the value (1,213), rows naming a group
or label rather than a set member (165, RD_AFOLU), rows whose year field is not one year (16), and cell-years where the
compiled value is neither the register's before nor its after value (1,626). The align register also names old
scenarios in 36 GUA_ENERGY rows (LTSOPT, parameter column empty) and 291 JAM_TRANSPORT rows (NDP, NDCNEW, LTSNEW as
values of the scenario label column); R1 skips those before counting because they name no model parameter, so they
are outside the 5,209.

### Defect D1 (step 4.6)

CR_IPPU at `b1`, BAU against NDC: 132 keys where both values are at or above `no_limit_at_or_above` (99,999) and
differ, as expected: SpecifiedAnnualDemand 44, TotalTechnologyAnnualActivityLowerLimit 44,
TotalTechnologyAnnualActivityUpperLimit 44. R4, R5 and R12 treat them as equal.

## Step 5. Pull request

Branch `job/models-table` from `origin/main`. Commit 1: `config/gates/models.csv`, copied from `check/merged` (SHA-256
equal). Commit 2: this job folder with the brief copy, REPORT, GAPS, CHANGES, `source_files.csv`, `gate_counts.csv`,
`gates_b1/gate_summary.csv`, `gates_b1/gate_results.csv` (0.8 MB), `gates_final/gate_summary.csv` and
`gates_final/gate_results.csv` (0.1 MB). None of these file names is read by `gates/*.py` or `config/gates/*.csv`
other than `gate_results.csv` and `gate_summary.csv`, which the suite only writes.

Gates of step 5.4 and 5.5, checked on the final commit before the push of commit 2:
`git diff --name-only origin/main job/models-table` lists `config/gates/models.csv` and the ten job folder files only;
`git -c core.whitespace=cr-at-eol diff --check origin/main job/models-table` is clean; the largest file is 0.8 MB; no
em dash in any file of the job folder; no attribution line in either commit message. A second local branch from
`check/merged` merges `job/models-table` with no conflict and leaves `config/gates/models.csv` unchanged.

## Models BLOCKED

None.
