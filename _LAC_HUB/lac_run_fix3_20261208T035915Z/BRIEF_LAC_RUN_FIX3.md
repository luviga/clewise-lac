# BRIEF LAC_RUN_FIX3: BAU in 2025 and 2026 starts from the 2024 plant mix (rule A), a check on the join, dry factors from the longer record, then one full rerun

Repository: https://github.com/luviga/clewise-lac, `main` at `cabd718`. Draft pull request #32 is open on branch `job/lac-run`, head `1b3d54c` (eleven commits: LAC_RUN, LAC_RUN_FIX and LAC_RUN_FIX2). This job adds commits on top of `1b3d54c` in the same clone, `C:\clw_run`, and keeps #32 a draft.

You work alone and to the end. Never ask Luis anything and never wait for a reply. Where this brief leaves a choice, take the option that changes least and record it in GAPS. If something blocks a step, record it, finish every step you still can, and write the three output files anyway. Never mark the pull request ready, never merge, never force-push and never rebase. Estimate: 5 to 7 hours (code 1.5 to 2.5, solves about 3). Keep `PROGRESS.md` in your job folder current after every step, so a restart can continue from it.

## 1. Goal

The hub's review of LAC_RUN_FIX2 (hub 29, 7 December 2026) found that BAU leaves its 2024 plant mix in one year. LAC_RUN_FIX2 gave every plant group other than hydro its 2015 to 2024 mean share of non-hydro generation in 2025 and 2026, so groups that grew or shrank inside the window jump back to their old level, and BAU then builds plants in 2025 and 2026 that do not exist; F1 holds those builds in every scenario. A second, older step sits inside the groups: the 2025 split among plants does not follow the 2024 history. This job replaces the rule for 2025 and 2026 with rule A, adds a check that fails on the join, applies the dry factor rule of section 5 step 4, and solves the chain once more.

Decision taken by Luis on 7 December 2026 (hub 29), option A: for BAU in 2025 and 2026 (and so for every scenario, which equals BAU through `scenario_start_year`), each power plant keeps its 2024 share of plant generation; hydro goes to its normal output (the 2015 to 2024 mean hydro capacity factor times the hydro capacity in service in `anchor_year`), split among the hydro plants by their 2024 output; the fossil plants take the difference in proportion to their 2024 output; if the difference is larger than the fossil output, the other non-hydro plants take the rest in proportion to their 2024 output. The ten-year mean is used for hydro only. Accepted limitation: growth that really happened in 2025 is understated; the 2025 operator records stay in the records table and are not used for BAU. All decisions of LAC_RUN_FIX and LAC_RUN_FIX2 stay in force (D1 to D5, F1 to F3, no backstop, one emission label per fuel, the start year exceptions, the Costa Rica published steps).

## 2. The standard

Unchanged from the LAC_RUN_FIX2 brief, section 2 (copy in `_LAC_HUB/lac_run_fix2_20261207T152529Z/`). Every new constant enters through a tracked table with a plain ASSUMPTION sentence or a source; follow the external-citations-only rule. Luis's rule of 7 December 2026 holds: every table the papers will read is written by tracked code; job scripts may compare, count and prove.

No `OSeMOSYS_Model.txt` changes. No cost, demand, published value, emission label or route change. No new sourcing (the records of `inputs/history/` stay as they are). Scope is frozen: do only what section 5 lists; anything new goes to GAPS under "Known-limitation candidates". Sector models are out of scope.

## 3. Facts already checked by values (hub 29, tracked files at `1b3d54c`)

Result values are from `_LAC_HUB/lac_run_fix2_20261207T152529Z/results_summary.csv` and `technology_activity.csv` (BAU, base case) unless stated; "fix1" is the same table of `_LAC_HUB/lac_run_fix_20261207T045249Z/`.

- Where the 2025 and 2026 shares come from now: `stage1_share_analyzer_v16.py` reads the anchor shares at `anchor_year` 2024 from `_STAGE0_OUTPUT/STAGE0_RECOMMENDED_SHARES.csv`; for a country in `inputs/history/normal_hydrology.csv` the plateau years (`plateau_years` 2025|2026) take `normal_hydrology.normal_shares()` (hydro from `hydro_freeze_pj()`, each hydro plant its own capacity in service x the normal capacity factor; every other group its normal share of non-hydro generation, split by anchor proportions), and the projection starts from `normal_of(cutoff_year)`. `stage2_apply_v2.py` gives the plateau years the Stage 1 shares when `(country, scenario)` is in `NORMAL_FREEZE`. Correction rows: 2 kept (Guatemala PPHDAM and PPHROR 2025, the operator's observed hydro, `correction_decisions.csv`), 408 replaced by the rule.
- J1, groups that leave their 2024 level (PJ, 2024 to 2025): Dominican utility solar PPPVT 5.36 to 1.45 and distributed PPPVD 2.87 to 0.78 (fix1: 5.27 and 2.87 in 2025); Jamaica PPNGS 9.38 to 5.63, PPFOI 3.99 to 7.24, PPDSL 0.03 to 1.09; Costa Rica PWRWNONS 5.39 to 8.85, PWRGEO 5.33 to 8.82, PWRFOI 3.31 to 0.97, PWRDSL 1.69 to 0.46; Ecuador PPPVD 0.46 to 0.13, PPIBIM 1.81 to 0.49.
- J1, BAU new capacity in 2025 plus 2026, GW (fix1 in brackets): Ecuador hydro 2.691 (0.173), of which 2.620 in 2025; Jamaica oil 0.450 (0.165); Dominican gas 0.401 (0.034), oil 0.290 (0.050), hydro 0.148 (0.011); Costa Rica wind 0.307 (0), geothermal 0.199 (0.044); Guatemala oil 0.300 (0.078). Ecuador BAU objective 153,244.8 against 143,585.9 in fix1.
- J2, plants whose 2025 output does not follow their 2024 history, present in fix1 too (PJ, 2024 to 2025, fix2 and fix1): Dominican PPDFOI 0.17 to 6.25 (5.78), PPADSL 0.02 to 1.61 (1.49); Ecuador PPRNGS 1.05 to 4.45 (4.52), PPBGS 0 to 0.80 (2.93), PPBIM 0 to 0.34 (1.23), PPHD 2.19 to 10.77 (2.20); Honduras PPBIM 2.49 to 3.58 (3.23), PPWNDON 2.40 to 3.41 (3.27). The Dominican step is the whole Dominican emission step of 2025: label CO2e_AP 2.292 to 6.529 Mt, total energy emissions 25,523 to 29,906 kt (+17.2 percent; +15.1 in fix1), while CO2e_PP goes 13.784 to 13.513 Mt.
- Plants whose output moves more than 25 percent and 0.3 PJ from 2024 to 2025: 26 in fix2, 12 in fix1.
- BAU total plant generation (PJ, 2024 and 2025) and hydro (2024, and 2025 under the normal rule): Costa Rica 48.81, 51.30, hydro 31.75 and 31.70; Dominican Republic 94.96, 98.49, hydro 4.19 and 5.17; Ecuador 127.38, 126.72, hydro 96.57 and 93.60; Guatemala 43.54, 45.69, hydro 19.34 and 19.49; Honduras 44.34, 47.01, hydro 13.80 and 13.82; Jamaica 15.42, 15.59, hydro 0.50 and 0.45. Renewable share 2024: 0.897, 0.185, 0.780, 0.677, 0.539, 0.131.
- Emission steps of BAU from 2024 to 2025 in fix2: Costa Rica -14.8 percent, Dominican Republic +17.2, Ecuador +8.9 (then -7.3 in 2026), Guatemala +8.2, Honduras +0.4, Jamaica +4.8. No check reads this pair of years: X8 starts after `scenario_start_year`, X6 compares scenarios with BAU.
- Dry hydro factors (`inputs/scenarios/dry_hydro_factors.csv`): operator record years and factor, Ember factor (2001 to 2024, 24 years): Costa Rica 16 years 0.8899, Ember 0.7834; Dominican Republic 25 years 0.6629, 0.5535; Ecuador 25 years 0.8138, 0.8415; Guatemala 11 years 0.7842, 0.707; Honduras 5 years (2021 to 2025) 0.8455, 0.6765; Jamaica 4 years (2021 to 2024) 0.902, 0.5276. The factor used is the operator's in all six.
- Build records: the record year of additions of each plant group is the `record_limit_gw` column of `_LAC_HUB/lac_run_fix2_20261207T152529Z/pace_limits_by_group.csv`, written by the pace rule of `stage4_apply.py` (Costa Rica wind 0.0816, solar 0.0101).
- `stage3_test.py` T3 and T4 fail at `1b3d54c`: they compare NDC and LTS keys of 2025 and 2026 with the scenario's own controller rows, while the start year rule writes BAU there.
- Tests at `1b3d54c` (LAC_RUN_FIX2 REPORT): `test_gates.py` 66, `test_stage4.py` 27, `test_ao_safe_save.py` 5, `test_ao_cost_repair_manager.py` 4, `test_solve.py` 7.
- Stage seconds of LAC_RUN_FIX2 (`stage_seconds.csv`): compile 2,361; Stage 0 2,914; Stage 3 BAU 830, policy 1,650; Stage 4 under 200 per step.

## 4. Setup

- Environment, machine file, PATH, Excel lock, at most three background tasks, disk pruning at 80 GB free: as in section 4 of the LAC_RUN_FIX brief and as the LAC_RUN_FIX2 GAPS records them.
- Clone: the existing `C:\clw_run`, branch `job/lac-run`. Start check: `git rev-parse --short HEAD` gives `1b3d54c`, the remote branch at the same commit, `git status --short` clean apart from untracked files. If not, record it in GAPS and continue from the remote head. The data files and solver outputs of LAC_RUN_FIX2 in the clone are the "before" state: copy to your temporary folder what you need after the rerun.
- One UTC stamp at the start, format `YYYYMMDDTHHMMSSZ`. Job folder `C:\clw_run\_LAC_HUB\lac_run_fix3_<stamp>\`; copy this brief into it. Reuse the harness of `_LAC_HUB/lac_run_fix2_20261207T152529Z/scripts/`.
- Temporary folder `C:\clw_run_tmp`. Leave `C:\clw_run_tmp\downloads\` exactly as it is (2.2 GB of LAC_RUN_FIX2 sources the hub archives later); this job downloads nothing.
- Write only inside `C:\clw_run`, `C:\clw_run_tmp` (outside `downloads\`) and `C:\clw_excel_lock`. Read-only, never write: `C:\clw_run_tmp\downloads`, `C:\clw_machine`, `C:\Users\luisfernando\Desktop\OSeMOSYS\MODELS_LAC_5` (except reading this brief), `C:\Users\luisfernando\Desktop\OSeMOSYS\LAC_sources_archive\`, every other `C:\clw_*` folder, anything under Dropbox and OneDrive.

## 5. Work

### Step 0. Start state
Run the five test files and record the counts (T3 and T4 of `stage3_test.py` are expected to fail). Write `before_values.csv` from the LAC_RUN_FIX2 results in the layout of that job's `before_values.csv`.

### Step 1. Why the 2025 split does not follow 2024 (J2)
1. For each plant of section 3 (J1 and J2 lists) and every other plant that moves more than 25 percent and 0.3 PJ from 2024 to 2025 in BAU, write `join_cause.csv`: model, plant, plant group, solved 2024 and 2025 output (fix2), its share of plant generation in 2024 as solved, its anchor share in `STAGE0_RECOMMENDED_SHARES.csv` at `anchor_year`, its Stage 1 and Stage 2 share of 2025, its Stage 3 lower and upper limits of 2025, and the rule that set the 2025 value (normal share, anchor share, correction row, committed build, frozen output, fossil floor, or another rule, named with its file and function).
2. Where the anchor share of a plant differs from its solved 2024 share by more than 0.002, find why (for example Stage 0 is relaxed in 2024, or the history rows of the inputs do not pin that plant) and write it in the same table.

### Step 2. Rule A for 2025 and 2026
1. Anchor shares = each power plant's share of plant generation in `anchor_year` as BAU holds it in history. Take it from the history activity the inputs fix for `anchor_year` (name the file and parameter in CHANGES); for a plant whose 2024 activity the inputs do not fix, from the Stage 0 BAU solve of the same run in `anchor_year` (computed every run, nothing stored). Replace the read of `STAGE0_RECOMMENDED_SHARES.csv` at `anchor_year` only as far as this needs; history years before `anchor_year` keep their source.
2. New function in `normal_hydrology.py` (replacing the use of `normal_shares()` for the plateau years), for a year with plant generation G:
   - hydro total = normal hydro capacity factor x the hydro capacity in service in `anchor_year` (`capacity_in_service()`) x `capacity_pj_per_gw_year`; each hydro plant gets the hydro total x its share of the 2024 hydro output (a hydro plant with no 2024 output gets 0); hydro share = hydro PJ / G;
   - delta = (2024 hydro shares summed) - (new hydro shares summed);
   - each fossil plant (plant groups natural gas, coal and petcoke, oil products of `config/scenarios/technology_types.csv`) gets its 2024 share + delta x its 2024 share / the fossil 2024 shares summed; when delta is negative and larger in size than the fossil shares, the fossil shares go to 0 and the rest is taken from the other non-hydro plants in proportion to their 2024 shares;
   - every other plant keeps its 2024 share; the shares sum to 1 (test).
   A country without normal hydrology keeps its anchor shares. `normal_shares()` and the normal shares rows of `normal_hydrology.csv` stay in the code and the table, used by nothing; say so in the module text.
3. Stage 1 and Stage 2: the plateau years take the rule A shares; the projection after `cutoff_year` starts from the rule A shares of `cutoff_year` (the fossil decline starts there). Correction rows kept by LAC_RUN_FIX2 (Guatemala hydro 2025) stay. Committed builds, frozen output of other plants and published values keep their rules; if one of them overrides rule A in 2025 or 2026, list it in `join_rule_overrides.csv` with its source.
4. Tests: the worked rule on a toy country (hydro up, hydro down, delta larger than fossil), shares sum to 1, history years unchanged.

### Step 3. A check on the join
1. New check X12 (FAIL, results point, every model, every scenario and case, years `anchor_year` + 1 to `scenario_start_year`, and the step from `scenario_start_year` to the year after):
   - each non-hydro, non-fossil plant with at least `join_min_pj` in `anchor_year`: its output in the year over its output in the year before differs from total plant generation in the year over the year before by at most `join_ratio_tolerance`;
   - the fossil plants together: the same test on their output after adding back the hydro change of the year;
   - new capacity of each plant group in each of the years `anchor_year` + 1 to `scenario_start_year`: at most the group's record year of additions (`record_limit_gw` of the pace rule), except where a committed build with a source in the inputs needs more (listed in a new tracked table `config/gates/join_committed_builds.csv`: model, technology, year, GW, source id);
   - from `scenario_start_year` to the next year, X12 applies the X8 limit; the published steps of `config/gates/published_steps.csv` stay allowed.
2. New keys in `config/gates/thresholds.csv`: `join_min_pj` 0.3 (ASSUMPTION: plants below 0.3 PJ a year are too small for a ratio test to mean anything) and `join_ratio_tolerance` 0.10 (ASSUMPTION: the Stage 3 band lets each plant run up to 5 percent above or below its controller value, so two years together can differ by about 10 percent).
3. An input form of the same test at the final point (Stage 2 shares of the plateau years against rule A, within 0.002 per plant). Tests for both.
4. `stage3_test.py` T3 and T4: compare NDC and LTS keys of the years at or before `scenario_start_year` with the BAU controller rows (the start year rule), and later years with their own rows. Both pass after the change.

### Step 4. Dry factors: the longer record decides
In `normal_hydrology.write_dry_factors()`: the operator's factor is used where the operator record has at least `dry_factor_min_operator_years` years (new key of `config/scenarios/rules/stage_controller.csv`, 10, ASSUMPTION sentence: a drought factor needs at least ten years of record, the length of the normal hydrology window); otherwise the Ember factor is used and `factor_used_record` says Ember. Expected: Costa Rica 0.8899, Dominican Republic 0.6629, Ecuador 0.8138 and Guatemala 0.7842 (operator); Honduras 0.6765 and Jamaica 0.5276 (Ember). The normal hydro capacity factors do not change. Test.

### Step 5. Checks before the solves
Compile A2 and B1 of the six energy models and JAM_TRANSPORT. Suite at b1: 0 FAIL. `compile_vs_before.csv` against LAC_RUN_FIX2: only keys explained by steps 2 and 4 differ (activity limits of power plants in 2025 and later, the build limits that follow from them, the dry hydro case factors of Honduras and Jamaica); list each group with its step. Every other differing key is a failure to find and fix before any solve.

### Step 6. One full rerun
As step 9 of the LAC_RUN_FIX2 brief: Stages 0 to 3 for BAU, NDC and LTS (BAU FINAL solved before NDC and LTS FINAL are written, rule 8 holds), the suite at final between apply and solve (0 FAIL), then Stage 4 (JAM_TRANSPORT base, OPT, LTSOPT, cases), `base-check` 0 failures, suite final `--stage4` 0 FAIL, the solves, the result tables and the results point with X1 to X12. Run the Dominican two-solver test again (one GLPK solve of the BAU FINAL file, logged) and write `rd_two_solver_after.csv`. If a result check fails and its cause lies in a rule of steps 2 to 4, fix the rule, prove it with the input checks, and solve again the chain of the affected model only, once. A second failure, or one whose cause lies outside this brief, is reported with its values and not patched.

### Step 7. Expected values after the rerun (each in REPORT with the solved value; a miss is explained in GAPS, not patched)
- No plant in BAU 2025 outside hydro and fossil moves by more than 10 percent against the change of total generation: Dominican PPPVT about 5.36 x 98.49 / 94.96 = 5.6 PJ, PPPVD about 3.0; Costa Rica PWRWNONS about 5.6, PWRGEO about 5.6; Jamaica PPNGS about 9.4 to 9.5 with PPFOI near 4.
- Dominican PPDFOI and PPADSL in 2025 near their 2024 output (0.17 and 0.02 PJ) plus their part of the fossil fill; Dominican energy emissions 2024 to 2025 within the change of total generation plus the fill (a few percent, not 17).
- BAU new capacity in 2025 and 2026 no larger than the record year of each group, apart from the committed builds of `join_committed_builds.csv`: no 2.6 GW of hydro in Ecuador, no 0.45 GW of oil plants in Jamaica.
- BAU renewable share in 2025 (hub estimate: 2024 non-hydro renewable shares kept, hydro at its normal output of fix2): Costa Rica about 0.86 (hydro 31.70 PJ is below 2024 hydro scaled to the 2025 total, so the oil plants fill about 1.7 PJ), Dominican Republic about 0.19, Ecuador about 0.76, Guatemala about 0.66, Honduras about 0.52, Jamaica about 0.13.
- Everything LAC_RUN_FIX2 achieved still holds: every solve OPTIMAL, no backstop, every scenario equal to BAU through 2026 within X6, NDC and LTS never above BAU, LTS-OPT at or below LTS and OPT at or below BAU in objective and emissions.

### Step 8. Gates of the job
1. Every solve OPTIMAL. Suite 0 FAIL at b1, final, final `--stage4` and results. Test files pass with the new tests, `stage3_test.py` included. `py -I gates/models_table.py --check` exits 0. `git -c core.whitespace=cr-at-eol diff --check` clean. No em dash in files you wrote.
2. Diff scope: `normal_hydrology.py`, `stage1_share_analyzer_v16.py`, `stage2_apply_v2.py`, `stage3_test.py`, `gates/`, `results_tables.py` if X12 needs a column, `test_*.py`, `config/gates/thresholds.csv`, `config/gates/join_committed_builds.csv`, `config/scenarios/rules/stage_controller.csv`, `inputs/scenarios/dry_hydro_factors.csv`, `PIPELINE_WORKFLOW.md`, the tracked stage output folders, the B1_Output_Params tables the runners rewrite, and your job folder. Any other file: name it in CHANGES with the reason. No `OSeMOSYS_Model.txt`, no workbook.
3. `after_values.csv` and `before_after.csv` as in LAC_RUN_FIX2.

### Step 9. Pull request
- Commits on `job/lac-run`, pushed without force: (1) rule A, the dry factor rule, X12, the stage3_test change and tests; (2) `PIPELINE_WORKFLOW.md`; (3) the tracked stage outputs and B1 tables of this rerun; (4) your job folder. No attribution line in any commit message.
- #32 stays a draft. Append a section "LAC_RUN_FIX3" to its description, taken from CHANGES. Add no generated-with line.
- Empty `C:\clw_run_tmp` at the end except `downloads\`. Leave `C:\clw_run` in place.

## 6. Outputs

All three in the job folder, same stamp, plain English, no em dashes.

`REPORT_LAC_RUN_FIX3_<stamp>.md`: commit titles; `join_cause.csv` in summary (counts by rule, and every plant of section 3 with its cause); the source of the anchor shares; the rule A shares of 2025 and 2026 per country against fix2; every row of `join_rule_overrides.csv`; the dry factors used; every solve that is not OPTIMAL; suite and test counts at every point; every X row of the results point; per country, BAU generation by plant group and new capacity by group in 2024, 2025, 2026 and 2027 against fix2; per country, energy emissions, renewable share and discounted cost for BAU, NDC, LTS, OPT and LTSOPT in every year 2024 to 2030 and in 2035, 2041 and 2050, with the LAC_RUN_FIX2 value beside each; the expected values of step 7 with the solved value beside each; the objectives of every base scenario against fix2; seconds per stage.

`GAPS_LAC_RUN_FIX3_<stamp>.md`: every judgement call and its reason; "Known-limitation candidates"; "For the Discussion" (2025 growth understated against the operator record, per country with the 2025 record beside the model value where the records table has it); anything left unchecked; incidents.

`CHANGES_LAC_RUN_FIX3_<stamp>.md`: file by file, what changed and why, in two or three lines each.

Tables in the job folder: those named in the steps, plus `results_summary.csv`, `paper_indicators.csv`, `technology_activity.csv`, `backstop_activity.csv`, `build_limit_binding.csv`, `pace_limits_by_group.csv`, `ltsopt_limits_check.csv`, `base_feasibility_check.csv`, `smoothness.csv`, `gate_counts.csv`, `solve_log.csv`, `stage_seconds.csv` and the gate folders of each point.
