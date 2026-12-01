# BRIEF LAC_SECTORS_GUA_FIX: no scaling to published totals and LTS never above NDC after 2035, on pull request #25

Repository: https://github.com/luviga/clewise-lac, `main` at `f4a2d83` (tree `fe96f6a18be53df5af1f2eb693b26987d6e702c2`). You continue draft pull request #25, branch `job/sectors-gua`, head `00d2f0f`, in the clone `C:\clw_sec_gua` that built it. Its job folder is `_LAC_HUB/sectors_gua_20261130T070121Z/`; its brief, REPORT and GAPS are there and you read them first. Running beside you: three other jobs, each in its own clone (`C:\clw_rules` on #28, `C:\clw_sec_cr` on #26, `C:\clw_sec_hon` on #27).

You work alone and to the end. Never ask Luis anything and never wait for a reply. Where this brief leaves a choice, take the option that changes least and record it in GAPS. If something blocks a step, record it, finish every step you still can, and write the three output files anyway. Never mark the pull request ready, never merge, never force-push and never rebase. Estimate: 3 to 5 hours. Keep `PROGRESS.md` in your job folder current after every step, so a restart of this brief resumes from the last finished step.

## 1. Goal

Luis reviewed #25 on 30 November 2026 and changed two rules. This job applies them to the three Guatemala sector models and changes nothing else: every scaling factor returns to 1, the long-term scenario is checked against the NDC after 2035 on solved emissions, and the published totals move from targets to a comparison table.

## 2. Rules

The rules of `_LAC_HUB/sectors_gua_20261130T070121Z/BRIEF_LAC_SECTORS_GUA.md` stay in force, with these changes.

- **Rule N1 (Luis, 30 November): no scaling to published totals.** No model input is scaled to a published total, because how each total was modelled and from which baseline is not known. This replaces rules 1c and 1d of the original brief and the rule on out-of-reach targets. A sector scenario holds two kinds of values: measures a document publishes with a value, loaded exactly (rule 1a, unchanged), and the model's own measures at their own level (the measures as the model held them before any factor was applied). Published totals are compared with the solved values in a table and never drive an input.
- **Rule N2 (Luis, 30 November): the LTS never emits more than the NDC after 2035.** For every CO2e label of a model and every year after `lts_equals_ndc_until` (2035, stage controller table), the solved LTS emission is at most the solved NDC emission. Step 3 says what to change where it is not.
- Unchanged: scenarios BAU, NDC and LTS only; history (years up to 2024) identical in every scenario; the same cost in every scenario; every EmissionsPenalty 0; LTS equal to NDC in every value through 2035; after 2035 the LTS runs on a straight line from the NDC value of 2035 to the 2050 value of the model's own long-term scenario (rule 4a) or continues the NDC pace of 2030 to 2035 where the model holds none (rule 4b), both now without any factor; measures with no published value stay as the model holds them, with no new ASSUMPTION label.
- Sources, values in tables and workbooks (never in a script), `OSeMOSYS_Model.txt` unchanged, plain English, no em dashes, no attribution lines in commits (check `git log -1 --format=%B` after each commit and amend if one appears), pull requests named by number, no commit hashes and no machine paths in tracked files: as in the original brief.

Scope is frozen. Do only what section 5 lists. Anything new goes to GAPS under "Known-limitation candidates", with where it is and one sentence on what it is.

## 3. Facts checked by values at the pull request head (hub 22)

- In the tracked compiled tables of the head, the two models of the suite (GUA_IPPU, GUA_WASTE) carry BAU, NDC and LTS only, LTS equals NDC through 2035 in 0 keys, every EmissionsPenalty is 0, and capital, fixed and variable costs are equal in every scenario. These must still hold when you finish.
- No tracked code outside `_LAC_HUB/` names `sector_scaling` (searched in every `.py` file, `config/` and the two workflow documents on #28's branch). Confirm it on your branch before you delete the table in step 5.
- GUA_AFOLU has its own layout (`1_Parameters/<scenario>`, `2_Model/<scenario>`, no `OSeMOSYS_Model.txt`) and is outside the suite; the hub read only its report and file list. Rerun its own checks (`gua_afolu_checks.csv`).
- `inputs/scenarios/sector_scaling_gua.csv` holds six rows with these factors: GUA_IPPU NDC 2035 1.08017 and LTS 0.996725; GUA_WASTE NDC 1.0 and LTS 1.174178; GUA_AFOLU NDC 4.827499 and LTS 2.041978.
- Two rows of that table hold a wrong solved value with a blank gap: the GUA_IPPU NDC row holds 0.332 (the HFC use of check GUA-M04), while the solved cut is 0.3949 Mt (BAU 6.21789 minus NDC 5.82294 in 2035, `emissions_final.csv`); the GUA_AFOLU NDC row holds 0.020347 where the cut is 15.895 Mt. The table is deleted in step 5; carry the right values into your comparison table.
- Solved emissions at the head, Mt CO2e in 2050, BAU, NDC and LTS: GUA_IPPU 15.274, 14.222, 14.222; GUA_WASTE 7.447, 2.933, 3.374; GUA_AFOLU 11.728, -23.669, -18.612. GUA_IPPU HFC demand as a share of BAU: NDC 0.200 (2040), 0.080 (2045), 0.0 (2050); LTS 0.254, 0.106, 0.003. So at the head LTS emits more than NDC after 2035 in all three models; these values move when the factors return to 1, and step 3 then decides.
- NDC 3.0 prints a cut of 0.0 for agriculture and for waste (Cuadro 2, p.29). Luis's reading under rule N1: that 0.0 is a sector total, so it drives nothing. GUA_WASTE and the agriculture limits of GUA_AFOLU keep the model's own measures, and the 0.0 goes into the comparison table.

## 4. Setup

- Environment: the Anaconda Python the pipeline uses (path in `C:\clw_machine\machine.json`). Run your own scripts with `-I`.
- Clone: `C:\clw_sec_gua`, which exists. Start check: `git -C C:\clw_sec_gua status --short` prints nothing, `git rev-parse HEAD` starts with `00d2f0f`, and after `git fetch origin` the branch `origin/job/sectors-gua` is at the same commit. If the clone is missing, clone the repository again the way the original brief says and check out `job/sectors-gua`. If the head differs, record it, read `git log 00d2f0f..HEAD`, and continue.
- Baseline: the head itself. Create `C:\clw_sec_gua_tmp` if it is missing and empty it of old runs. Before any edit, copy the tracked compiled tables of the three models as they stand at the head (the `B1_Output_Params` folders; for GUA_AFOLU its `1_Parameters` and `2_Model` folders) into `C:\clw_sec_gua_tmp\head`, and compare against that copy.
- One UTC stamp at the start, format `YYYYMMDDTHHMMSSZ`. New job folder `C:\clw_sec_gua\_LAC_HUB\sectors_gua_fix_<stamp>\`. Copy this brief into it. Reuse the scripts of `_LAC_HUB/sectors_gua_20261130T070121Z/scripts/`; a script you change is saved under a new name in your folder's `scripts\`, and `machine.json` stays out of git as before.
- Write scope inside the clone: `Guatemala/GUA_AFOLU/`, `Guatemala/GUA_IPPU/`, `Guatemala/GUA_WASTE/`; `inputs/scenarios/sector_scaling_gua.csv` (to delete it); in `_LAC_HUB/sectors_gua_20261130T070121Z/` only `scenario_difference_register.csv` (regenerated) and one line at the top of its REPORT (step 5); your new job folder. Nothing else. Never `config/gates/models.csv`, never an energy model, never another country.
- Write only inside `C:\clw_sec_gua`, `C:\clw_sec_gua_tmp` and `C:\clw_excel_lock`. Read-only, never write: `C:\Users\luisfernando\Desktop\OSeMOSYS\MODELS_LAC_5` (except reading this brief), `C:\clw_rules`, `C:\clw_sec_cr`, `C:\clw_sec_hon` and their `_base` and `_tmp` folders, `C:\clw_machine`, `C:\clw_scout`, `C:\clw_scout_ostram`, `C:\clw_scout_venv`, `C:\clw_fix`, `C:\Users\luisfernando\Desktop\OSeMOSYS\LAC_sources_archive\`.
- Excel lock, shared with the three other jobs, as in the original brief: create the folder `C:\clw_excel_lock` before any workbook save or compile that opens Excel (if it exists, wait 30 seconds and retry), write your job name and the time into `owner.txt`, do one workbook operation, close Excel, delete the folder. A lock older than 30 minutes is stale: record it in GAPS and remove it.
- No energy model is compiled or solved. The sector models are solved as often as you need; delete solver outputs once read.
- At most three background tasks at a time. Check free space on C: before each compile round; below 60 GB, delete your own temporary files.
- `git diff --check` runs with `-c core.whitespace=cr-at-eol`.

## 5. Work

### Step 0. Tests and starting values
Run `test_gates.py`, `test_ao_safe_save.py` and `test_ao_cost_repair_manager.py` (temporary folder `C:\clw_sec_gua_tmp`); all pass. Copy the solved emissions of the head (`_LAC_HUB/sectors_gua_20261130T070121Z/emissions_final.csv`) and `scaling_cells.csv` into your folder as `emissions_head.csv` and `scaling_cells_head.csv`.

### Step 1. Every factor back to 1 (rule N1)
1. Factors at the head, all of which become 1: GUA_IPPU NDC 1.08017 and LTS 0.996725 (the ramp from 1 in 2035); GUA_WASTE LTS 1.174178 (the ramp from 1 in 2035); GUA_AFOLU NDC 4.827499 and LTS 2.041978.
2. Return every scaled cell to the model's own value. A scaled value is BAU plus the factor times the difference of the model's own value from BAU; with factor 1 it is the model's own value. Rerun the scaling scripts of the original job with every factor set to 1, and compare the result cell by cell with the `before` column of `scaling_cells_head.csv`. Where the two disagree, find why (a cell that another step of the original job also wrote, a formula written as its stored result, 4-decimal rounding) and keep the value the model held before any factor, with the other steps of the original job still applied. Record every cell in `unscaled_cells.csv` (model, sheet or table, key, year, value at the head, value now, factor at the head).
3. LTS after 2035 follows rule 4a or 4b with no factor and no factor ramp.
4. Published measures are not touched. After the write, every cell of `measure_cells.csv` still holds its published value: gross deforestation (Deforestacion, GUA-M01) from 0.038674 Mha in 2024 on a straight line to 0.020833 Mha in 2035, held after, lower and upper limit (52 cells).
5. GUA_AFOLU: every land and practice limit returns to the model's own NDC value; the agriculture limits no longer move with a land-use factor. After 2035 its LTS runs to the 2050 values of the model's own LTS (rule 4a). The penalties stay 0 and the 172 history cells stay at their BAU values.
6. GUA_IPPU and GUA_WASTE hold no long-term scenario of their own, so LTS after 2035 continues the NDC pace of 2030 to 2035 (rule 4b) with no factor.

### Step 2. Compile and solve
Compile the three models and solve BAU, NDC and LTS (nine solves). All must be OPTIMAL. If a scenario is infeasible at the model's own level, find the cause with the suite at `b1` and `bisect_blocks.py`. Fix it only when the cause lies in a cell this job or the original job wrote (a rounding edge, a limit above the flow it draws on, a product of two rows that no longer holds); record the fix and its cells. If the cause lies in the model's own measures, leave that model at its head state, mark it BLOCKED in REPORT with the conflicting rows and values under "Decisions for Luis", and finish the other models.

### Step 3. LTS never above NDC after 2035 (rule N2)
1. From the solved outputs, list every CO2e label and year after 2035 where LTS exceeds NDC by more than 1e-6 of the absolute NDC value (the relative tolerance of the suite, `rel_tol` in `config/gates/thresholds.csv`; read it from there).
2. Where the list is empty for a model, change nothing.
3. Where it is not: in that model (in HON_AFOLU and GUA_AFOLU, in the part of the model that holds the label), every LTS input value of a year after 2035 that lies closer to the BAU value of that year than the NDC value does takes the NDC value of that year. When such a value belongs to a group of rows that must balance (shares that sum to a whole, a flow and the flows it feeds, a ratio and the limit computed from it), the whole group takes the NDC values of that year. Recompile and solve.
4. If a label and year still exceed NDC, every LTS row of that model or part takes the NDC values in every year after 2035, and you record that this model or part holds LTS equal to NDC.
5. Write `lts_ndc_emissions_check.csv` (model, label, year, NDC, LTS before step 3, LTS after, action: none, values, or equal to NDC) and `lts_ndc_cells.csv` (every cell step 3 changed, before and after).
6. For GUA_AFOLU the solved quantity is the model's one `co2e` label; read it from the model's own output tables as the original job did.

### Step 4. Published totals compared
Write `published_totals_comparison.csv` with one row per published total of `_LAC_HUB/sectors_gua_20261130T070121Z/sector_targets.csv` and year: value id; document; page; the quantity as printed, with its unit; the document's own reference or baseline value for that sector and year where the document prints one, with its page; the same quantity in the model (cut against the model BAU, level, or cumulative cut, as the document defines it), for NDC and LTS; the difference and the percentage; one plain sentence on what the document says about its own basis (inventory year, baseline, method). No verdict words (met, unreachable). The totals are: GUA-T026 (IPPU cut 894.4 kt in 2035), GUA-T031 (UTCUTS cut 15,895 kt in 2035) with GUA-T030 (49 percent), the agriculture and waste cuts of Cuadro 2 (0.0 each), the cumulative cuts 2019 to 2050 of the long-term strategy GUA-T063 to GUA-T066 (103, 753, 1,236 and 186 Mt) with the strategy's own cumulative references from `endbe_reference.csv` (for waste and agriculture the cut exceeds the reference: say so in the basis sentence, in the strategy's own terms), and GUA-T056 (59 percent economy-wide in 2050). Regenerate `sector_targets_check.csv` in your folder with the measures and checks only.

### Step 5. Tables and registers
1. Confirm that no tracked code outside `_LAC_HUB/` reads `inputs/scenarios/sector_scaling_gua.csv` (search every `.py`, `.csv`, `.yaml` and `.md` file outside `_LAC_HUB/`), then delete the table with `git rm`. If something reads it, remove that read and record it.
2. Regenerate `_LAC_HUB/sectors_gua_20261130T070121Z/scenario_difference_register.csv` so that every input that differs between BAU and a policy scenario has its row and no row describes a scaled value.
3. Add one line at the top of `_LAC_HUB/sectors_gua_20261130T070121Z/REPORT_LAC_SECTORS_GUA_20261130T070121Z.md`, under its title: "The scaling results of this report are superseded by `_LAC_HUB/sectors_gua_fix_<stamp>/`: since 30 November 2026 no input is scaled to a published total." Change nothing else in that folder.

### Step 6. Gates
1. Names: only BAU, NDC and LTS in the three models.
2. History: 0 keys up to 2024 where NDC or LTS differs from BAU.
3. LTS equals NDC through 2035: 0 keys, in every parameter.
4. Every EmissionsPenalty 0; capital, fixed and variable cost equal in every scenario.
5. Measures: every published measure equals its value in NDC, and in LTS through 2035.
6. Rule N1: no cell of `unscaled_cells.csv` differs from the model's own value; no factor other than 1 is written in any tracked file of the three models or of `inputs/`.
7. Rule N2: 0 label-years where LTS exceeds NDC after 2035.
8. Nine solves OPTIMAL (`solve_status.csv`).
9. Suite at `b1` on the three models, run the way the original job ran it (scratch root with a regenerated models table): 0 FAIL. Record the counts per check in `gate_counts.csv` beside the head's counts. GUA_AFOLU: its own checks all pass (`gua_afolu_checks.csv`).
10. Compile comparison with the head, key by key (`compile_diff.csv`, `compile_diff_unexplained.csv`): every difference is tied to step 1 (a cell of `unscaled_cells.csv` or an LTS line that started from one), step 2 (a recorded fix) or step 3 (a cell of `lts_ndc_cells.csv`). BAU does not change. `compile_diff_unexplained.csv` must be empty.
11. No `OSeMOSYS_Model.txt` in the diff; nothing outside the write scope in the diff; the three test files pass; `git diff --check` clean as in section 4 (the trailing spaces that `1_csv_generation.py` and glpsol write into the `2_Model` data files of GUA_AFOLU are as on main); no file above 50 MB; no em dash in files you wrote; no attribution line in any commit; the wording scan of the original job over your tables finds nothing.

### Step 7. Pull request
- New commits on `job/sectors-gua`, on top of `00d2f0f`. Commit 1: workbooks, compiled inputs and solved outputs of the three models. Commit 2: the deleted table, the regenerated register, the REPORT line and your job folder.
- Push. The pull request stays a draft. Append a section "Fix of 30 November 2026" to its description, taken from CHANGES (`gh pr edit 25 --body-file`, keeping the existing text above it). If `gh` cannot do it, say so in GAPS.
- Delete your temporary files in `C:\clw_sec_gua_tmp` at the end if the session allows; otherwise say so in GAPS.

## 6. Outputs

All three in `_LAC_HUB/sectors_gua_fix_<stamp>/`, plain English, no em dashes, the same stamp, in commit 2.

`REPORT_LAC_SECTORS_GUA_FIX_<stamp>.md`: pull request number; each factor at the head and now; solved emissions of every CO2e label in BAU, NDC and LTS for 2030, 2035, 2040 and 2050, at the head and now; what step 3 changed, model by model; the comparison table in short (published, modelled, difference); gate results with counts; "Decisions for Luis".

`GAPS_LAC_SECTORS_GUA_FIX_<stamp>.md`: every judgement call and its reason; "Known-limitation candidates"; anything left unchecked; incidents (locks, disk, restarts).

`CHANGES_LAC_SECTORS_GUA_FIX_<stamp>.md`: file by file, what changed and why, two or three lines each.
