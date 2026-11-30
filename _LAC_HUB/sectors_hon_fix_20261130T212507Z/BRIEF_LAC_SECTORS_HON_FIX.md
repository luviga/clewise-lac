# BRIEF LAC_SECTORS_HON_FIX: no scaling to published totals and LTS never above NDC after 2035, on pull request #27

Repository: https://github.com/luviga/clewise-lac, `main` at `f4a2d83` (tree `fe96f6a18be53df5af1f2eb693b26987d6e702c2`). You continue draft pull request #27, branch `job/sectors-hon`, head `deccbd4`, in the clone `C:\clw_sec_hon` that built it. Its job folder is `_LAC_HUB/sectors_hon_20261130T070115Z/`; its brief, REPORT and GAPS are there and you read them first. Running beside you: three other jobs, each in its own clone (`C:\clw_rules` on #28, `C:\clw_sec_cr` on #26, `C:\clw_sec_gua` on #25).

You work alone and to the end. Never ask Luis anything and never wait for a reply. Where this brief leaves a choice, take the option that changes least and record it in GAPS. If something blocks a step, record it, finish every step you still can, and write the three output files anyway. Never mark the pull request ready, never merge, never force-push and never rebase. Estimate: 3 to 5 hours. Keep `PROGRESS.md` in your job folder current after every step, so a restart of this brief resumes from the last finished step.

## 1. Goal

Luis reviewed #27 on 30 November 2026 and changed two rules. This job applies them to the three Honduras sector models and changes nothing else: every scaling factor returns to 1, the long-term scenario is checked against the NDC after 2035 on solved emissions, and the published totals move from targets to a comparison table.

## 2. Rules

The rules of `_LAC_HUB/sectors_hon_20261130T070115Z/BRIEF_LAC_SECTORS_HON.md` stay in force, with these changes.

- **Rule N1 (Luis, 30 November): no scaling to published totals.** No model input is scaled to a published total, because how each total was modelled and from which baseline is not known. This replaces rules 1c and 1d of the original brief and the rule on out-of-reach targets. A sector scenario holds two kinds of values: measures a document publishes with a value, loaded exactly (rule 1a, unchanged), and the model's own measures at their own level (the measures as the model held them before any factor was applied). Published totals are compared with the solved values in a table and never drive an input.
- **Rule N2 (Luis, 30 November): the LTS never emits more than the NDC after 2035.** For every CO2e label of a model and every year after `lts_equals_ndc_until` (2035, stage controller table), the solved LTS emission is at most the solved NDC emission. Step 3 says what to change where it is not.
- Unchanged: scenarios BAU, NDC and LTS only; history (years up to 2024) identical in every scenario; the same cost in every scenario; every EmissionsPenalty 0; LTS equal to NDC in every value through 2035; after 2035 the LTS runs on a straight line from the NDC value of 2035 to the 2050 value of the model's own long-term scenario (rule 4a) or continues the NDC pace of 2030 to 2035 where the model holds none (rule 4b), both now without any factor; measures with no published value stay as the model holds them, with no new ASSUMPTION label.
- Sources, values in tables and workbooks (never in a script), `OSeMOSYS_Model.txt` unchanged, plain English, no em dashes, no attribution lines in commits (check `git log -1 --format=%B` after each commit and amend if one appears), pull requests named by number, no commit hashes and no machine paths in tracked files: as in the original brief.

Scope is frozen. Do only what section 5 lists. Anything new goes to GAPS under "Known-limitation candidates", with where it is and one sentence on what it is.

## 3. Facts checked by values at the pull request head (hub 22)

- In the tracked compiled tables of the head, the three models (HON_AFOLU, HON_IPPU, HON_WASTE) carry BAU, NDC and LTS only, LTS equals NDC through 2035 in 0 keys, every EmissionsPenalty is 0, and capital, fixed and variable costs are equal in every scenario. These must still hold when you finish.
- No tracked code outside `_LAC_HUB/` names `sector_scaling` (searched in every `.py` file, `config/` and the two workflow documents on #28's branch). Confirm it on your branch before you delete the table in step 5.
- `inputs/scenarios/sector_scaling_hon.csv` holds eight rows with these factors: HON_AFOLU agriculture 1.3443 (2030 and 2035); HON_AFOLU land 0.0372 (2030) and 0.0224 (2035); HON_IPPU 1.2346 (2030) and 1.1158 (2035); HON_WASTE 1.2971 (2030) and 1.0858 (2035).
- The land factor scaled the model's own land-use measures down to about 2 to 4 percent of their size: the original REPORT gives the model's own NDC land cut as 2.50 Mt in 2030, against 0.1142 Mt at the head. Expect the land cut to return to the model's own size.
- Compiled measures at the head, which stay: clinker input of cement (`InputActivityRatio`, `PROD_CEM`, `CLK_PROD`) 0.75 in BAU, 0.713 in 2027, 0.676 in 2030, 0.665 in 2035 in NDC; solid waste generation (`SpecifiedAnnualDemand`, `E5TSWTSW`) 0.95 of BAU in 2030 and 0.90 in 2035.
- At the head LTS emits more than NDC after 2035: HON_IPPU 2,690.6 against 2,267.3 kt in 2050, with HFC demand at 0.593 of BAU in 2040 and 0.493 in 2050 in LTS against 0.494 and 0.235 in NDC; HON_AFOLU agriculture 3.72 against 3.17 Mt in 2050; the HON_WASTE wastewater demands (`E5WWDWW_DC`, `E5WWIWW`) 0.9744 and 0.9772 of BAU in 2050 in LTS against 0.971 and 0.9739 in NDC. These values move when the factors return to 1, and step 3 then decides.
- HON_AFOLU also holds energy and transport rows; they keep their NDC values in NDC and LTS, as in the original job. Its history differs from BAU in 140 keys that exist only in the policy scenarios and hold the default (0 lower limit, 99999 upper limit); the suite passes them.
- The suite reported 336 HON_WASTE value-register rows it could not check (R1 unchecked; 6 at the baseline) and the original job did not trace the cause.

## 4. Setup

- Environment: the Anaconda Python the pipeline uses (path in `C:\clw_machine\machine.json`). Run your own scripts with `-I`.
- Clone: `C:\clw_sec_hon`, which exists. Start check: `git -C C:\clw_sec_hon status --short` prints nothing, `git rev-parse HEAD` starts with `deccbd4`, and after `git fetch origin` the branch `origin/job/sectors-hon` is at the same commit. If the clone is missing, clone the repository again the way the original brief says and check out `job/sectors-hon`. If the head differs, record it, read `git log deccbd4..HEAD`, and continue.
- Baseline: the head itself. Create `C:\clw_sec_hon_tmp` if it is missing and empty it of old runs. Before any edit, copy the tracked compiled tables of the three models as they stand at the head (the `B1_Output_Params` folders; for GUA_AFOLU its `1_Parameters` and `2_Model` folders) into `C:\clw_sec_hon_tmp\head`, and compare against that copy.
- One UTC stamp at the start, format `YYYYMMDDTHHMMSSZ`. New job folder `C:\clw_sec_hon\_LAC_HUB\sectors_hon_fix_<stamp>\`. Copy this brief into it. Reuse the scripts of `_LAC_HUB/sectors_hon_20261130T070115Z/scripts/`; a script you change is saved under a new name in your folder's `scripts\`, and `machine.json` stays out of git as before.
- Write scope inside the clone: `Honduras/HON_AFOLU/`, `Honduras/HON_IPPU/`, `Honduras/HON_WASTE/`; `inputs/scenarios/sector_scaling_hon.csv` (to delete it); in `_LAC_HUB/sectors_hon_20261130T070115Z/` only `scenario_difference_register.csv` (regenerated) and one line at the top of its REPORT (step 5); your new job folder. Nothing else. Never `config/gates/models.csv`, never an energy model, never another country.
- Write only inside `C:\clw_sec_hon`, `C:\clw_sec_hon_tmp` and `C:\clw_excel_lock`. Read-only, never write: `C:\Users\luisfernando\Desktop\OSeMOSYS\MODELS_LAC_5` (except reading this brief), `C:\clw_rules`, `C:\clw_sec_cr`, `C:\clw_sec_gua` and their `_base` and `_tmp` folders, `C:\clw_machine`, `C:\clw_scout`, `C:\clw_scout_ostram`, `C:\clw_scout_venv`, `C:\clw_fix`, `C:\Users\luisfernando\Desktop\OSeMOSYS\LAC_sources_archive\`.
- Excel lock, shared with the three other jobs, as in the original brief: create the folder `C:\clw_excel_lock` before any workbook save or compile that opens Excel (if it exists, wait 30 seconds and retry), write your job name and the time into `owner.txt`, do one workbook operation, close Excel, delete the folder. A lock older than 30 minutes is stale: record it in GAPS and remove it.
- No energy model is compiled or solved. The sector models are solved as often as you need; delete solver outputs once read.
- At most three background tasks at a time. Check free space on C: before each compile round; below 60 GB, delete your own temporary files.
- `git diff --check` runs with `-c core.whitespace=cr-at-eol`.

## 5. Work

### Step 0. Tests and starting values
Run `test_gates.py`, `test_ao_safe_save.py` and `test_ao_cost_repair_manager.py` (temporary folder `C:\clw_sec_hon_tmp`); all pass. Copy the solved emissions of the head (`_LAC_HUB/sectors_hon_20261130T070115Z/emissions_final.csv`) and `scaling_cells.csv` into your folder as `emissions_head.csv` and `scaling_cells_head.csv`.

### Step 1. Every factor back to 1 (rule N1)
1. Factors at the head, all of which become 1: HON_AFOLU agriculture 1.3443; HON_AFOLU land 0.0372 and 0.0224; HON_IPPU 1.2346 and 1.1158; HON_WASTE 1.2971 and 1.0858.
2. Return every scaled cell to the model's own value. A scaled value is BAU plus the factor times the difference of the model's own value from BAU; with factor 1 it is the model's own value. Rerun the scaling scripts of the original job with every factor set to 1, and compare the result cell by cell with the `before` column of `scaling_cells_head.csv`. Where the two disagree, find why (a cell that another step of the original job also wrote, a formula written as its stored result, 4-decimal rounding) and keep the value the model held before any factor, with the other steps of the original job still applied. Record every cell in `unscaled_cells.csv` (model, sheet or table, key, year, value at the head, value now, factor at the head).
3. LTS after 2035 follows rule 4a or 4b with no factor and no factor ramp.
4. Published measures are not touched. After the write, every cell of `measure_cells.csv` still holds its published value: the clinker factor 0.676 in 2030 and 0.665 in 2035 with the cap of traditional clinker rebuilt from it; solid waste generation at 0.95 of BAU in 2030 and 0.90 in 2035; the rate of use of recoverable waste 0.22 in 2030 and 0.30 in 2035.
5. HON_WASTE: the collection chains were rebuilt from the mass balance with a scaled split of mixed collected waste between landfill and open dumps. Rebuild them with the model's own split, so the chains balance at factor 1 and the two published waste measures stay exact.
6. HON_AFOLU: the agriculture rows and the land rows both return to the model's own NDC values. After 2035 the LTS of those two parts runs to the 2050 values of the model's own long-term scenario (the NDP rows of the base snapshot, rule 4a). The 4-decimal search of GAPS item 17 is no longer needed; the four rounding-edge cells of item 18 keep 0.4797.
7. HON_IPPU and HON_WASTE hold no long-term scenario of their own, so LTS after 2035 continues the NDC pace of 2030 to 2035 (rule 4b) with no factor; the published measures continue the same way.

### Step 2. Compile and solve
Compile the three models and solve BAU, NDC and LTS (nine solves). All must be OPTIMAL. If a scenario is infeasible at the model's own level, find the cause with the suite at `b1` and `bisect_blocks.py`. Fix it only when the cause lies in a cell this job or the original job wrote (a rounding edge, a limit above the flow it draws on, a product of two rows that no longer holds); record the fix and its cells. If the cause lies in the model's own measures, leave that model at its head state, mark it BLOCKED in REPORT with the conflicting rows and values under "Decisions for Luis", and finish the other models.

### Step 3. LTS never above NDC after 2035 (rule N2)
1. From the solved outputs, list every CO2e label and year after 2035 where LTS exceeds NDC by more than 1e-6 of the absolute NDC value (the relative tolerance of the suite, `rel_tol` in `config/gates/thresholds.csv`; read it from there).
2. Where the list is empty for a model, change nothing.
3. Where it is not: in that model (in HON_AFOLU and GUA_AFOLU, in the part of the model that holds the label), every LTS input value of a year after 2035 that lies closer to the BAU value of that year than the NDC value does takes the NDC value of that year. When such a value belongs to a group of rows that must balance (shares that sum to a whole, a flow and the flows it feeds, a ratio and the limit computed from it), the whole group takes the NDC values of that year. Recompile and solve.
4. If a label and year still exceed NDC, every LTS row of that model or part takes the NDC values in every year after 2035, and you record that this model or part holds LTS equal to NDC.
5. Write `lts_ndc_emissions_check.csv` (model, label, year, NDC, LTS before step 3, LTS after, action: none, values, or equal to NDC) and `lts_ndc_cells.csv` (every cell step 3 changed, before and after).
6. HON_AFOLU has two parts for this step: the agricultural CO2e labels with the rice term, and CO2e_LULUCF without the rice term, as the original job defined them (GAPS item 5).

### Step 4. Published totals compared
Write `published_totals_comparison.csv` with one row per published total of `_LAC_HUB/sectors_hon_20261130T070115Z/sector_targets.csv` and year: value id; document; page; the quantity as printed, with its unit; the document's own reference or baseline value for that sector and year where the document prints one, with its page; the same quantity in the model (cut against the model BAU, level, or cumulative cut, as the document defines it), for NDC and LTS; the difference and the percentage; one plain sentence on what the document says about its own basis (inventory year, baseline, method). No verdict words (met, unreachable). The totals are: HON-T010 to HON-T017 (agriculture 4,534.3 and 6,801.5 kt; UTCUTS, PIUP and Residuos 503.8 kt in 2030 and 755.7 kt in 2035 each, p.25) with the NDC's own sector BAU of Tabla 2 (p.24) beside each, HON-T043 (LULUCF 1 percent below BAU in 2030, p.30) and HON-T036 (livestock, 2,100 kt cumulative to 2035). Regenerate `sector_targets_check.csv` in your folder with the measures and checks only.

### Step 5. Tables and registers
1. Confirm that no tracked code outside `_LAC_HUB/` reads `inputs/scenarios/sector_scaling_hon.csv` (search every `.py`, `.csv`, `.yaml` and `.md` file outside `_LAC_HUB/`), then delete the table with `git rm`. If something reads it, remove that read and record it.
2. Regenerate `_LAC_HUB/sectors_hon_20261130T070115Z/scenario_difference_register.csv` so that every input that differs between BAU and a policy scenario has its row and no row describes a scaled value.
3. Add one line at the top of `_LAC_HUB/sectors_hon_20261130T070115Z/REPORT_LAC_SECTORS_HON_20261130T070115Z.md`, under its title: "The scaling results of this report are superseded by `_LAC_HUB/sectors_hon_fix_<stamp>/`: since 30 November 2026 no input is scaled to a published total." Change nothing else in that folder.
4. Trace the 336 HON_WASTE value-register rows the suite could not check: name the register file and folder they come from and why the suite cannot check them. If they come from this pull request, correct the register; if they come from a merged folder, record the cause and the rows in GAPS and change nothing there.

### Step 6. Gates
1. Names: only BAU, NDC and LTS in the three models.
2. History: 0 keys up to 2024 where NDC or LTS differs from BAU.
3. LTS equals NDC through 2035: 0 keys, in every parameter.
4. Every EmissionsPenalty 0; capital, fixed and variable cost equal in every scenario.
5. Measures: every published measure equals its value in NDC, and in LTS through 2035.
6. Rule N1: no cell of `unscaled_cells.csv` differs from the model's own value; no factor other than 1 is written in any tracked file of the three models or of `inputs/`.
7. Rule N2: 0 label-years where LTS exceeds NDC after 2035.
8. Nine solves OPTIMAL (`solve_status.csv`).
9. Suite at `b1` on the three models, run the way the original job ran it (scratch root with a regenerated models table): 0 FAIL. Record the counts per check in `gate_counts.csv` beside the head's counts.
10. Compile comparison with the head, key by key (`compile_diff.csv`, `compile_diff_unexplained.csv`): every difference is tied to step 1 (a cell of `unscaled_cells.csv` or an LTS line that started from one), step 2 (a recorded fix) or step 3 (a cell of `lts_ndc_cells.csv`). BAU does not change. `compile_diff_unexplained.csv` must be empty.
11. No `OSeMOSYS_Model.txt` in the diff; nothing outside the write scope in the diff; the three test files pass; `git diff --check` clean as in section 4; no file above 50 MB; no em dash in files you wrote; no attribution line in any commit; the wording scan of the original job over your tables finds nothing.

### Step 7. Pull request
- New commits on `job/sectors-hon`, on top of `deccbd4`. Commit 1: workbooks, compiled inputs and solved outputs of the three models. Commit 2: the deleted table, the regenerated register, the REPORT line and your job folder.
- Push. The pull request stays a draft. Append a section "Fix of 30 November 2026" to its description, taken from CHANGES (`gh pr edit 27 --body-file`, keeping the existing text above it). If `gh` cannot do it, say so in GAPS.
- Delete your temporary files in `C:\clw_sec_hon_tmp` at the end if the session allows; otherwise say so in GAPS.

## 6. Outputs

All three in `_LAC_HUB/sectors_hon_fix_<stamp>/`, plain English, no em dashes, the same stamp, in commit 2.

`REPORT_LAC_SECTORS_HON_FIX_<stamp>.md`: pull request number; each factor at the head and now; solved emissions of every CO2e label in BAU, NDC and LTS for 2030, 2035, 2040 and 2050, at the head and now; what step 3 changed, model by model; the comparison table in short (published, modelled, difference); gate results with counts; "Decisions for Luis".

`GAPS_LAC_SECTORS_HON_FIX_<stamp>.md`: every judgement call and its reason; "Known-limitation candidates"; anything left unchecked; incidents (locks, disk, restarts).

`CHANGES_LAC_SECTORS_HON_FIX_<stamp>.md`: file by file, what changed and why, two or three lines each.
