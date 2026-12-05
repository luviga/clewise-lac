# BRIEF LAC_STAGE4_INPUTS: check fixes D1 to D4, then the Stage 4 inputs (OPT, LTS-OPT, fuel prices high and low, dry hydro year), no energy solve

Repository: https://github.com/luviga/clewise-lac, `main` at `e507e0d` (tree `038b71d6f99b5b0172cf50fa0ec64614c1045a48`). Every earlier pull request is merged; no other job is running.

You work alone and to the end. Never ask Luis anything and never wait for a reply. Where this brief leaves a choice, take the option that changes least and record it in GAPS. If something blocks a step, record it, finish every step you still can, and write the three output files anyway. Never mark the pull request ready, never merge, never force-push and never rebase. Estimate: 6 to 10 hours. Keep `PROGRESS.md` in your job folder current after every step, so a restart of this brief resumes from the last finished step.

## 1. Goal

Two parts. Part A fixes the check suite where it is blind or counts wrongly, so that the final run is checked by a suite that sees every difference. Part B writes the Stage 4 inputs as data and rules: two new energy scenarios (OPT and LTS-OPT) and three stress cases (fuel prices high, fuel prices low, a dry hydro year). The energy chain is never solved in this job: energy models are compiled and checked in check mode only (`glpsol --check`). The final run (LAC_RUN, a later job) solves everything once.

## 2. Rules

- Standard, unchanged: every value enters through a table or workbook, never a script or `OSeMOSYS_Model.txt` (unchanged); every value has an external, retrievable source (URL or DOI, locator, retrieval date, downloaded file) or is labelled ASSUMPTION with one plain sentence on what it is; facts from values; history through 2024 identical across scenarios and cases; every EmissionsPenalty 0; no scenario carries an emission cap except LTS-OPT (decision below); LTS equals NDC through 2035; plain English, no em dashes, no attribution lines in commits (check `git log -1 --format=%B` after each commit and amend if one appears), pull requests named by number, no commit hashes and no machine paths in tracked files.
- Decisions of Luis that this job applies (hub 16 and hub 24):
  - **OPT**: least cost. BAU inputs (demand, costs, efficiencies, history), with every scenario pin after 2024 released, and the sourced physical limits kept: resource potentials, frozen output and residual capacity of existing plants, committed builds, hydrogen out (activity upper limit 0). No emission cap.
  - **LTS-OPT** (folder and scenario name `LTSOPT`): the OPT inputs plus a yearly energy emission limit equal to the solved LTS energy emissions of the same run, on the labels of group `energy_cap` of `config/scenarios/emission_labels.csv`, for every year after `history_end_year`. The limit values are written by the run from the LTS results, never by hand; this job writes the rule and its test.
  - **Fuel prices**: IEA World Energy Outlook 2025, Table 2.32 (fuel price assumptions by scenario). Current Policies Scenario = high, Stated Policies Scenario = central (in the models today), Net Zero Emissions by 2050 Scenario = low. Same method as the central prices: for each country, fuel and price point, the average ratio of local price to benchmark over the years of the local history table times the WEO path of the case; history years keep observed values; the step at the join is reported, never smoothed. Rule R3 for Ecuador crude: crude imports at the Brent path of the case; extraction priced and exports credited at Ecuador's export value on the path of the case. The edition stays WEO 2025 for all three cases, so the cases differ only by scenario path.
  - **Dry hydro year** (decision A, hub 24): for each country, the lowest annual hydro capacity factor over 2000 to 2024 in one public dataset, divided by the country's mean capacity factor over the same years, multiplies the CapacityFactor of every hydro technology in every model year after `history_end_year`.
- Readings of the hub (apply them): OPT, LTS-OPT and the stress cases apply to the seven energy-chain models only; the sector models stay emission results and are not touched in Part B. A stress case changes only its own parameters and leaves every limit as it is; when a limit becomes infeasible under a case, that is a finding to report, never something to fix here. Which scenarios each case runs on, the solver and the run order belong to LAC_RUN.

Scope is frozen. Do only what section 5 lists. Anything new goes to GAPS under "Known-limitation candidates", with where it is and one sentence on what it is.

## 3. Facts checked by values at `e507e0d` (hub 24)

### Check suite
- `config/gates/thresholds.csv`: `no_limit_at_or_above` 99999, described as applying to R7 and R8; `limit_parameters` lists the eleven limit parameters. R4, R5 and R12 in `gates/standard.py` also use `no_limit_at_or_above`, for every parameter.
- D1: CR_IPPU holds 132 keys where BAU and NDC differ and both values are at or above 99,999 (HFC, kg); R4, R5 and R12 count each as equal and do not see it. R4 and R5 also read a key absent from a file as 0, where the runner declares a default for that parameter.
- D2: the merged align register names scenarios that no longer exist: HON_WASTE NDCcond 165 and NDCincond 165 rows, ECU_WASTE 120 and 120, GUA_WASTE NDP, NDPhigh and NDPlow 165 each, JAM_TRANSPORT NDP 167, NDCNEW 62 and LTSNEW 62, GUA_ENERGY LTSOPT 36; the energy fix register names LTS-OPT in 3 rows. On the merged tree (LAC_MERGE_CHECK) 1,065 of the 5,209 items R1 leaves unchecked at `b1` are these names (ECU_WASTE 240, GUA_WASTE 495, HON_WASTE 330); 36 GUA_ENERGY rows and 291 JAM_TRANSPORT rows name old scenarios but name no model parameter, so R1 never counts them.
- D3: `_LAC_HUB/sectors_dr_20261129T231051Z/scripts/dr_register.py` skips the same pairs as D1 when it builds the Dominican scenario difference register.
- D4: four tables `published_totals_comparison.csv`, in `_LAC_HUB/rules_fix2_20261130T212454Z/`, `_LAC_HUB/sectors_cr_fix_20261130T212450Z/`, `_LAC_HUB/sectors_gua_fix_20261130T212506Z/` and `_LAC_HUB/sectors_hon_fix_20261130T212507Z/`, with different columns. One Dominican row sets a single measure beside a whole sector cut (DR-SF-AGR 29.24 kt against 4,107.98 kt).
- LAC_MERGE_CHECK (`_LAC_HUB/merge_check_20261201T063558Z/`) on this tree: 0 FAIL at `b1` (24 models, 5,346 WARN) and at `final` (970 WARN); tests 41, 5 and 4 pass, `test_ao_cost_repair_manager.py` only without `-I` (it stops at import under `py -I`). R7 run on a copy without `A2_Output_Params` reported 264 more WARN (HON_AFOLU 181, HON_IPPU 39, HON_WASTE 44) with no sign that a folder was missing. `r1_unchecked` counts one per register row for most reasons and one per scenario and year for compiled values that are neither before nor after (1,626 of 5,209).
- Commands from the repository root: suite `py -I gates --point <b1|final> [--models ...] --out <folder>`; models table `py -I gates/models_table.py` and `--check`; tests `py -I test_gates.py`, `py -I test_ao_safe_save.py`, `py test_ao_cost_repair_manager.py`.

### Scenarios and Stage 3
- `config/scenarios/scenario_catalogue.csv`: BAU, NDC, LTS (stage 3 folders `<name>_FINAL_0`) and a row LTSOPT, role `lts_optimal`, group `costa_rica_b1`, no folders, "not run by Stages 0 to 3". No B1 configuration activates LTSOPT any more: `config/gates/models.csv` lists `BAU|NDC|LTS` for all seven energy-chain models.
- `stage3_apply.py` builds the FINAL data files from tracked Stage 2 outputs without solving (LAC_RULES_FIX2 built all 18). `stage3_emission_cap.py` holds the cap rule (yearly limit on the `energy_cap` labels, written through AnnualEmissionLimit into the FINAL data file, then a second solve), the GLPK output parser it uses (`stage3_results.parse_glpk_output`) and the release of power plant share pins from `cap_start_year` with frozen output and committed builds kept. No scenario carries a cap today (`inputs/scenarios/scenario_values.csv` has no row of lever `energy_emission_reduction_vs_bau`; `_STAGE3_RESULTS/EMISSION_CAPS.csv` holds only its header). `config/scenarios/rules/build_rate_limits.csv` holds the build limits of released scenarios; the stage controller holds `cap_start_year`, `cap_from_year`, `cap_target_year` and six `locked_upper_after_release` rows.
- Hydro technologies: `config/scenarios/technology_types.csv`, group `hydro_token` (HYD, DAM, ROR, PPHD, PPIHD).
- `HANDOFF_STAGE4.md` (16 May 2026) describes an older Stage 4 plan; `LAC_Fuel_Price_Projections_2026_v2_audit.xlsx` is an internal workbook with its own pass-through factors. Neither is a source; neither is used for values.

## 4. Setup

- Environment: the Anaconda Python the pipeline uses and glpsol, paths in `C:\clw_machine\machine.json`. Run your own scripts with `-I`.
- One UTC stamp at the start, format `YYYYMMDDTHHMMSSZ`. New full clone `C:\clw_stage4` from GitHub, branch `job/stage4-inputs` from `origin/main`. Temporary folder `C:\clw_stage4_tmp`. Job folder `C:\clw_stage4\_LAC_HUB\stage4_inputs_<stamp>\`; copy this brief into it. Reuse scripts of earlier job folders where they fit; a script you change is saved under a new name in your folder's `scripts\`, and `machine.json` stays out of git.
- Write scope inside the clone: `gates/`, `config/`, `inputs/scenarios/`, `test_gates.py`, `test_ao_cost_repair_manager.py` (import path only), new root scripts for Stage 4 (`stage4_*.py`) and their tests, `stage3_emission_cap.py` and `stage3_apply.py` only if a step cannot be done without them (say which lines and why in GAPS), `PIPELINE_WORKFLOW.md`, `FEASIBILITY_PROTOCOL.md`, `HANDOFF_STAGE4.md` (a note at its top that this job replaces its plan), your job folder. No model folder, no workbook, no merged job folder other than your own.
- Write only inside `C:\clw_stage4`, `C:\clw_stage4_tmp` and `C:\clw_excel_lock`. Read-only, never write: `C:\Users\luisfernando\Desktop\OSeMOSYS\MODELS_LAC_5` (except reading this brief), `C:\clw_machine`, `C:\Users\luisfernando\Desktop\OSeMOSYS\LAC_sources_archive\`.
- Excel lock as in earlier briefs, if any compile opens Excel: create `C:\clw_excel_lock` before it (wait 30 seconds and retry if it exists), write the job name and time into `owner.txt`, one operation, close Excel, delete the folder; a lock older than 30 minutes is stale (record in GAPS, remove).
- Downloads go to `C:\clw_stage4_tmp\downloads\`; each enters your job folder's `sources.csv` (source id, title, publisher, URL, locator, retrieval date, file name, SHA-256). Luis archives the files after the merge. The WEO 2025 report was downloaded by hand earlier: look for it under `LAC_sources_archive` first. If the IEA site blocks a download and the file is not in the archive, record the block in GAPS, list the exact file Luis must download, and finish every other step.
- At most three background tasks at a time. Check free space on C: before each compile round; below 60 GB, delete your own data files that are no longer needed. `git diff --check` runs with `-c core.whitespace=cr-at-eol`.

## 5. Work

### Step 0. Tests and baseline
Run the three test files (all pass: 41, 5, 4). Compile the seven energy-chain models and the seventeen sector models at `b1`, build the 18 FINAL files with `stage3_apply.py` (no solve), and run the suite at `b1` and `final` on all 24 models of the models table. Expected: 0 FAIL, WARN equal to `_LAC_HUB/merge_check_20261201T063558Z/gate_counts.csv`. Keep the compiled and FINAL files in `C:\clw_stage4_tmp\head`. Record counts in `gate_counts.csv` (point, check, class, model, count_head, count_now). A FAIL here: record its cause and continue.

### Part A. The check suite

#### Step 1. D1, the no-limit reading
1. New table `config/gates/no_limit_values.csv`: one row per parameter and value that a runner or compiler declares as "no limit" (model or `all`, parameter, value, the runner or compiler file and the line text that declares it). Only parameters of `limit_parameters` may appear.
2. In R4, R5 and R12, two values count as equal only when they are equal within the suite's tolerance, or when the parameter is a limit parameter and both values are declared no-limit values for that model. A key absent from a file is read as the default declared for that parameter (from the same table or the runner), not as 0; where no default is declared, record the parameter in GAPS and keep reading it as 0.
3. Update the descriptions of `no_limit_at_or_above` and of the checks in `config/gates/checks.csv` so they say what each check reads.
4. Tests in `test_gates.py`: a CR_IPPU-like case with two HFC values at or above 99,999 that differ (flagged), the same pair on a limit parameter at a declared no-limit value (equal), an absent key with and without a declared default.
5. Rerun the suite at `b1` on all models. Expected: the 132 CR_IPPU keys now visible. Every key R5 now reports must be covered by a register row with the measure behind it: find the measure in the Costa Rica job tables (`_LAC_HUB/sectors_cr_20261130T070101Z/` and `_LAC_HUB/sectors_cr_fix_20261130T212450Z/`, for example `measure_cells.csv`, `measure_check.csv`) and write the covering rows into your job folder's `scenario_difference_register.csv` (same columns as the merged registers; R5 reads all folders together). A key whose measure you cannot identify from those tables stays a finding in REPORT; never invent a measure.

#### Step 2. D2, old scenario names
1. New table `config/gates/scenario_renames.csv` (model, old name, new name or `retired`, basis: the merged job that renamed it, by folder name). Cover every old name of section 3, the three LTS-OPT rows of the energy fix register, and any other old name you find in a merged register (search the registers, not the code).
2. R1 maps a register row's scenario through this table before it looks the value up; a row of a retired scenario is counted as retired, not as unchecked. No merged register is rewritten.
3. Report counts before and after for every model, separately for rows that name a model parameter and rows that do not. Test in `test_gates.py`.

#### Step 3. D3, the Dominican register
With D1 in place, rerun R5 on the three Dominican sector models and RD_ENERGY. Report every key the Dominican registers miss. Cover the missing keys as in step 1.5, from the Dominican job tables (`_LAC_HUB/sectors_dr_20261129T231051Z/`, `_LAC_HUB/rules_fix_20261130T070102Z/`, `_LAC_HUB/rules_fix2_20261130T212454Z/`); a key with no identifiable measure stays a finding. Do not edit `dr_register.py`; note in GAPS that it holds the old skip.

#### Step 4. The merge check limitations
1. R7: when a model folder lacks `A2_Output_Params` for a scenario it checks, R7 reports one FAIL row for that model and scenario ("cannot trace: folder missing") instead of more WARN rows. Test.
2. `r1_unchecked`: report two counts, register rows and scenario-years, with their names in the printed line and in `gate_summary.csv`. Test.
3. `test_ao_cost_repair_manager.py`: add the two import-path lines `test_gates.py` uses, so `py -I test_ao_cost_repair_manager.py` runs; change nothing else in the file.
4. Update `PIPELINE_WORKFLOW.md` (commands of section 3, the new tables).

#### Step 5. D4, one comparison table for the paper
Build `published_totals_comparison_all.csv` in your job folder from the four tables of section 3: country, sector, model, scenario, year, published value, unit, source id, value id, modelled value in the same unit, difference, scope (`same scope` or `measure beside sector total`), percentage (only for `same scope`), origin table. No row is dropped; a row whose units cannot be made the same keeps its own unit and no difference. Gate: row count equals the sum of the four tables.

#### Step 6. Suite after Part A
Run the suite at `b1` and `final` on all models and the three test files. Expected: FAIL only where step 1.5 or step 3 left a finding; every count that moved against step 0 has its cause in REPORT.

### Part B. Stage 4 inputs (energy-chain models only)

#### Step 7. Design
One rule script `stage4_apply.py` and one table per kind of value, no value in code:
- `config/scenarios/scenario_catalogue.csv`: rows OPT (role `opt`) and LTSOPT (role `lts_optimal`, replacing the old Costa Rica row), group `in_use`, stage 3 folders `OPT_FINAL_0` and `LTSOPT_FINAL_0`, plain descriptions.
- `config/scenarios/stage4_cases.csv`: the three stress cases (`fuel_high`, `fuel_low`, `dry_hydro`), what each changes and its value table.
- `inputs/scenarios/fuel_prices_cases.csv` (step 9) and `inputs/scenarios/dry_hydro_factors.csv` (step 10).
- `config/scenarios/opt_limit_classes.csv` (step 8).
`stage4_apply.py` writes `<scenario>_FINAL_0` for OPT and LTSOPT and `<scenario>_<case>_FINAL_0` for a case on any scenario named on its command line, from the FINAL file of the base (BAU for OPT; OPT for LTSOPT; the named scenario for a case), changing only the parameters the tables name. It never solves. LTS-OPT's limit values are written by a function that reads the solved LTS output of the same run with `stage3_results.parse_glpk_output` (reuse the code of `stage3_emission_cap.py`); in this job it is tested on a small synthetic GLPK output file, never on a real one.

#### Step 8. OPT and LTS-OPT
1. Classify every limit key after `history_end_year` in the BAU FINAL file of each energy-chain model as `pin` (a scenario or controller share, a fleet or adoption share, a renewable target, a Stage 0 to 3 limit on a power plant's output) or `physical` (resource potential, frozen output or residual capacity of an existing plant, a committed build, hydrogen out, a sourced build rate limit of `build_rate_limits.csv`). Write the classification by rule in `opt_limit_classes.csv` (model or `all`, parameter, technology pattern, class, basis: the table or register row the limit comes from). Every key gets a class; a key with no traceable origin is kept as `physical`, counted, and listed in REPORT.
2. OPT: release every `pin` key to its declared no-limit value or default (step 1 table); keep every `physical` key.
3. Cost completeness: list every technology that OPT frees and that has CapitalCost, FixedCost and VariableCost all 0 or absent in every year after 2024 while it can produce a fuel that reaches a demand. These are findings for Luis, not fixed here.
4. LTSOPT: the OPT file plus the limit rule of section 2, placeholder values marked as written by the run.
5. Gates: history keys identical to BAU; keys that differ from BAU are exactly the released `pin` keys (OPT) plus the AnnualEmissionLimit keys (LTSOPT); every EmissionsPenalty 0; `glpsol --check` passes on OPT and LTSOPT of all six countries (Jamaica: both energy-chain models).

#### Step 9. Fuel prices high and low
1. Find by values where the central (Stated Policies) fuel prices live today and the build that made them (its job folder, its local history table, its ratio per country, fuel and price point). Record the location in REPORT.
2. From WEO 2025 Table 2.32, read the Current Policies and Net Zero paths of every benchmark the central build uses, three readings per value as before, and build the high and low price of every row the central build writes, with the same ratio, interpolation, history and join report, and rule R3 for Ecuador crude. Write them to `inputs/scenarios/fuel_prices_cases.csv` (country, model, technology, parameter, year, case, value, unit, ratio, benchmark, source ids).
3. Gates: every central row has a high and a low row; history years equal the central values; high is at least central and low at most central in every projected year where the WEO paths order that way (a row where they do not is listed with the WEO values); the Ecuador crude balance rows follow R3.
4. `stage4_apply.py` applies the case to a FINAL file by replacing exactly those cells. `glpsol --check` passes on BAU, NDC and LTS of every country for both cases.

#### Step 10. Dry hydro year
1. Choose one public dataset with annual hydro generation and installed hydro capacity for all six countries over 2000 to 2024 (for example Ember yearly electricity data or the EIA international energy data). Download it, record it in `sources.csv`, and say in REPORT why it was chosen. If one country lacks years in the chosen dataset, take that country from the other dataset and say so.
2. For each country and year with both values: capacity factor = generation / (capacity x 8,760 hours). Factor = lowest year / mean over the same years. Write `inputs/scenarios/dry_hydro_factors.csv` (country, dataset, years used, number of years, mean, lowest, lowest year, factor, source id). Fewer than 10 years for a country: keep the factor, flag the row, list it in REPORT.
3. `stage4_apply.py` multiplies the CapacityFactor of every hydro technology (`hydro_token`) in every timeslice and every year after `history_end_year`. A hydro technology with no CapacityFactor row gets the factor times the parameter default; list those technologies.
4. Gates: only hydro CapacityFactor cells after 2024 differ from the base; `glpsol --check` passes on BAU, NDC and LTS of every country.
5. Static feasibility: run the propagation checks (P1 to P4) of the suite on every case file. Report each limit that a case makes infeasible (for example a frozen or pinned hydro lower limit above dry-year capacity times the new factor), with model, technology, year and the two values. These are findings for LAC_RUN; change nothing.

#### Step 11. Suite, tests and pull request
1. Extend the suite only as far as needed to read the new folders (catalogue rows), and run it at `final` on the base FINAL files and every file of steps 8 to 10. Run the three test files and the new Stage 4 tests.
2. Rebuild the models table only if a B1 configuration changed (none should); `py -I gates/models_table.py --check` exits 0.
3. Commits by step (Part A, step 5, Part B), each with a plain title. Push `job/stage4-inputs`; open one draft pull request "LAC_STAGE4_INPUTS: check fixes D1 to D4, OPT, LTS-OPT, fuel price and dry hydro cases (no energy solve)", body from CHANGES. Gates: `git diff --check` clean; no file above 50 MB; no em dash in files you wrote; no attribution line; generated data files (case FINAL files, compiled files) stay out of git.
4. Delete `C:\clw_stage4_tmp` contents except `downloads\` if the session allows; otherwise say so in GAPS.

## 6. Outputs

All three in the job folder, same stamp, plain English, no em dashes.

`REPORT_LAC_STAGE4_INPUTS_<stamp>.md`: the pull request number; suite and test counts at step 0, step 6 and step 11 per check and model, with the cause of every count that moved; the 132 CR_IPPU keys and the Dominican keys with their measures or as findings; D2 counts before and after; the comparison table row counts; for OPT, the number of `pin` and `physical` keys per model, the keys with no traceable origin and the cost-completeness list; for the fuel cases, where the central prices live, the WEO values used per benchmark and case, and the rows out of order; for the dry year, the factor table and the dataset choice; every static feasibility finding; `glpsol --check` results per file.

`GAPS_LAC_STAGE4_INPUTS_<stamp>.md`: judgement calls and reasons; "Known-limitation candidates"; anything left unchecked; files Luis must download; incidents.

`CHANGES_LAC_STAGE4_INPUTS_<stamp>.md`: file by file, what changed and why, two or three lines each.

End your session with a final message that states the pull request number, FAIL counts at `b1` and `final` after Part A and after Part B, test counts, and the number of static feasibility findings per case.
