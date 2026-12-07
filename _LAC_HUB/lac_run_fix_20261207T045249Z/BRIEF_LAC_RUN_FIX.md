# BRIEF LAC_RUN_FIX: start year 2026, gradual release of OPT and LTS-OPT, early-year defects, then one full rerun

Repository: https://github.com/luviga/clewise-lac, `main` at `cabd718`. Draft pull request #32 is open on branch `job/lac-run`, head `06fff60` (three commits of LAC_RUN). This job adds commits on top of `06fff60` in the same clone, `C:\clw_run`, and keeps #32 a draft.

You work alone and to the end. Never ask Luis anything and never wait for a reply. Where this brief leaves a choice, take the option that changes least and record it in GAPS. If something blocks a step, record it, finish every step you still can, and write the three output files anyway. Never mark the pull request ready, never merge, never force-push and never rebase. Estimate: 6 to 10 hours, about 3 of them solver time. Keep `PROGRESS.md` in your job folder current after every step, so a restart can continue from it.

## 1. Goal

LAC_RUN solved the chain once and its checks passed, but the hub's review of the early years found defects: OPT builds in history years and moves by up to 32 percent in its first free year, NDC and LTS emit more than BAU in 2025 in four countries, LTS-OPT is infeasible in three countries and equal to OPT in the other three, and one result table shows an open limit as capacity. This job fixes the rules behind those results, proves the fixes with checks before any solve where a check can, and solves the chain once more.

Decisions taken by Luis on 6 December 2026 (hub 28) that this job applies:

- D1, start year. Through 2026 every scenario is BAU. Scenarios differ from 2027. A measure of NDC or LTS keeps a value before 2027 only where a published document dates it there.
- D2, smooth curves. A one-year jump is a defect. No cliff in any base scenario.
- D3, LTS-OPT. LTS-OPT is the LTS with its measures, released little by little until it is almost free and never fully free. It is built from the LTS file as OPT is built from the BAU file, and it must be feasible. The same gradual release applies to OPT against BAU. This replaces OPT rule 4 of 2 December (limits released at once after `history_end_year`).
- D4, release period. The release takes 15 years: the floors that hold a scenario on its base are at 14/15 of their value in 2027 and reach zero in 2041, so the last decade is free of them.
- D5, NDC and LTS never emit more than BAU in any year. A breach fails the run.

## 2. The standard

Unchanged from the LAC_RUN brief (copy in `_LAC_HUB/lac_run_20261206T022530Z/BRIEF_LAC_RUN.md`, section 2): every value enters through a table or workbook, never a script or `OSeMOSYS_Model.txt`; no technology name, fuel name, country name or number in code; facts from values; plain English, no em dashes; no attribution line in any commit (check `git log -1 --format=%B` after each commit and amend if one appears) and none in the pull request description; no commit hashes, machine paths or figures from model results in tracked documents. Result tables in your job folder are data and carry the numbers. Every new number in a table carries its basis; a number without an external source is labelled ASSUMPTION in one plain sentence that states what is assumed.

No `OSeMOSYS_Model.txt` changes. No cost, demand, emission factor or published value changes. Scope is frozen: do only what section 5 lists. Anything new goes to GAPS under "Known-limitation candidates", with where it is and one sentence on what it is. Sector models (AFOLU, IPPU, WASTE) are out of scope.

## 3. Facts already checked by values (hub 28, tracked files at `06fff60`)

All result values below are from `_LAC_HUB/lac_run_20261206T022530Z/results_summary.csv` unless stated.

- E1, OPT builds and redispatches in history years. Dominican OPT adds 1.559 GW of hydro in 2024 and hydro generation goes from 4.2 PJ (2024) to 27.9 PJ (2025). Costa Rica OPT 2024 emits 10,546.6 kt against BAU 10,886.5. Jamaica OPT adds 0.023 GW of solar in 2024. The build limits of OPT start after `history_end_year` (2024).
- E2, OPT in its first free year, energy emissions against BAU in 2025: Costa Rica -21.7 percent, Dominican Republic -31.4, Ecuador -8.7, Guatemala -32.2, Honduras -3.6, Jamaica -8.6. Guatemala OPT 2025: coal generation 0 against 15.8 PJ in BAU, renewable share 1.000 against 0.632, 0.999 GW of solar added in 2025 and in 2026 against a group limit of 0.499679 GW (`pace_limits_by_group.csv`): the group limit sits on each of the two solar plants at its full value.
- E3, NDC and LTS above BAU: Dominican Republic 2025 +35.9 kt (NDC) and +12.3 (LTS); Ecuador 2025 +255.0 and 2026 +51.0 (both); Guatemala 2025 +269.2 (both) and NDC 2026 +57.6; Honduras 2025 +79.0. Guatemala NDC 2025 generates 17.1 PJ from coal and 19.7 from hydro against 15.8 and 22.1 in BAU. In Ecuador the generation by group is equal in 2025 and the difference sits outside the power plants.
- E4, Costa Rica BAU 2025 holds 99999.0 in column `newcap_gw_bioenergy`.
- E5, the join of history and projection in BAU. Plant generation, 2024 to 2025: Costa Rica 48.8 to 51.3 PJ, Dominican Republic 95.0 to 98.3, Ecuador 127.5 to 129.3, Guatemala 43.5 to 51.7 (+18.7 percent), Honduras 44.3 to 47.0, Jamaica 15.4 to 15.6. Energy emissions 2024 to 2025: Dominican Republic +15.2 percent, Guatemala +11.7, Ecuador +9.1 and then -7.6 in 2026.
- E6, Guatemala 2025: the plant groups generate 51.5 PJ in BAU and 44.9 PJ in OPT for the same demand; in the other five countries BAU and OPT agree within 3 percent. In the tracked controller of `main` (`_STAGE2_OUTPUT/CONTROLLER_NEW_SCENARIOS.xlsx`, sheets TARGET_SHARES and CURRENT_LOWER) the Guatemala BAU coal share is 0.3046 in 2024 and 0.3062 in 2025 while its lower limit goes from 13.2616 to 15.8236 PJ; `_STAGE0_OUTPUT/Guatemala/EMPIRICAL_GEN__Guatemala__BAU_S0.csv` gives 51.680333 PJ for 2025.
- LTS-OPT as built (`ltsopt_limits_check.csv`, `results_runs.csv`): infeasible for CR_ENERGY, ECU_Energy and JAM_ENERGY; OPT is above the LTS limit in 25 of 26 years (Costa Rica label CO2e_DE), 21 of 26 (Ecuador) and 19 of 31 (Jamaica). For RD_ENERGY, GUA_ENERGY and HON_ENERGY the limit binds in no year and the LTSOPT objective equals the OPT objective to ten digits. Jamaica road fuel demand in 2050 (`Jamaica/JAM_ENERGY/B1_Output_Params/<scenario>/SpecifiedAnnualDemand.csv`): gasoline 37.42414 PJ in BAU and 3.7623 in LTS, diesel 17.869466 and 3.6386.
- Tables that exist: `config/scenarios/rules/stage_controller.csv` holds `history_end_year` 2024, `anchor_year` 2024, `cutoff_year` 2026, `plateau_years` 2025|2026, `first_patch_year` 2025 (stage 3), `lower_to_upper_factor` 1.05, `lts_equals_ndc_until` 2035, `trend_start_year` 2024. `config/scenarios/opt_limit_classes.csv` classes the limit keys as `pin`, `physical` or `kept`, with a `release_to` column (rows R06, R07 for power plants, R09 for vehicles). `config/gates/thresholds.csv` holds `x1_emissions_jump` 0.15, `x3_tolerance` 0.5, `no_limit_at_or_above` 99999 and `placeholder_cost_at_or_below` 1.
- Published values dated before 2030: `inputs/scenarios/scenario_values.csv` (43 rows) holds none before 2027 (two Costa Rica rows of 2027). `inputs/scenarios/blend_shares.csv` holds rows dated 2025 and 2026 for Ecuador (6 each) and 2026 for Guatemala (2). Not checked: whether those blend rows apply to BAU too, and the dated rows of the transport sheets of the workbooks.
- Dominican crude supply (`DominicanRepublic/RD_ENERGY/B1_Output_Params/BAU`): EXTT_CRU and DIST_CRU both produce E1CRU at ratio 1.0 with the same VariableCost (20.4509 in 2022, 15.4083 in 2030), upper limits 46.2945 and 51.22 PJ in 2022. In `two_solver_compare.csv` the two solvers split crude differently between them at the same objective and CO2e_sources differs by up to 0.3374 Mt in a year (2030: 33.701 against 33.999). The 0.3 Mt is not explained by these two rows alone.
- LAC_RUN GAPS, confirmed in the files: `stage0_run.py` rewrites `stage0_run_all.bat` with direct `glpsol` lines; the Stage 0 batch file ends with `pause`; `stage3_test.controller_slice` lacks the LTS-equals-NDC rule of `stage3_apply.controller_slice`; the run left 49 tracked stage output files rewritten and uncommitted in `C:\clw_run`; the 19 JAM_ENERGY solver outputs over 500 MB were deleted.
- Tests at `06fff60`: `test_gates.py` 51, `test_stage4.py` 13 (run by the hub), `test_ao_safe_save.py` 5, `test_ao_cost_repair_manager.py` 4, `test_solve.py` 7 (reported by LAC_RUN).

## 4. Setup

- Environment, machine file, PATH, Excel lock, background task limit and disk pruning: as in section 4 of the LAC_RUN brief and as LAC_RUN's GAPS records them (the Anaconda Python of the machine file for the pipeline, `-I` for your own scripts, suite as `python -I gates ...`).
- Clone: the existing `C:\clw_run`, branch `job/lac-run`. Start check: `git rev-parse --short HEAD` gives `06fff60` and `git fetch` shows the remote branch at the same commit. If not, record it in GAPS and continue from the remote head. The solved outputs and data files of LAC_RUN in this clone are your "before" state: read them in steps 1 to 4 before the rerun overwrites them. Copy to your temporary folder any file you need after the rerun.
- One UTC stamp at the start, format `YYYYMMDDTHHMMSSZ`. Job folder `C:\clw_run\_LAC_HUB\lac_run_fix_<stamp>\`; copy this brief into it. Reuse the harness of `_LAC_HUB/lac_run_20261206T022530Z/scripts/`; a script you change keeps its new version in your `scripts\`.
- Temporary folder `C:\clw_run_tmp`.
- Write only inside `C:\clw_run`, `C:\clw_run_tmp` and `C:\clw_excel_lock`. Read-only, never write: `C:\clw_stage4`, `C:\clw_machine`, `C:\Users\luisfernando\Desktop\OSeMOSYS\MODELS_LAC_5` (except reading this brief), `C:\Users\luisfernando\Desktop\OSeMOSYS\LAC_sources_archive\`, every other `C:\clw_*` folder, anything under Dropbox and OneDrive.
- The solver stays the one cell of `config/execution/solver.csv` (cplex). The two-solver test is not repeated.

## 5. Work

### Step 0. Start state
Run the five test files and record the counts. Record `git status --short` (the 49 rewritten stage outputs). Write `before_values.csv` from the LAC_RUN results: per model and base scenario (BAU, NDC, LTS, OPT, LTSOPT), energy emissions, renewable share and discounted cost for every year 2018 to 2030 and for 2035 and 2050.

### Step 1. Two new values in the stage controller table
Add to `config/scenarios/rules/stage_controller.csv`, stage `all`:
- `scenario_start_year` 2026: the last year in which every scenario equals BAU (decision D1 of 6 December 2026).
- `release_years` 15: ASSUMPTION sentence: the floors that hold OPT on BAU and LTS-OPT on LTS fall in 15 equal yearly steps after the start year.

No year and no period of this job is written in code: every rule below reads these two keys and `history_end_year`.

### Step 2. D1 on NDC and LTS: equal to BAU through the start year
1. Before changing anything, write `start_year_differences.csv`: every key of the compiled `_0` files and of the FINAL files of NDC and LTS (six energy models and JAM_TRANSPORT) with a year at or before `scenario_start_year` whose value differs from the BAU key, with model, scenario, parameter, key, both values and where the value comes from (workbook sheet and row, table row, runner rule or controller rule).
2. Decide each group of differences by this rule. A value stays only if a published document dates it at or before `scenario_start_year` and the row carries that source in a tracked input table (`scenario_values.csv`, `blend_shares.csv` or the scenario workbook with its source id). Every other difference is removed: the scenario takes the BAU value through `scenario_start_year`. Write the kept groups to `config/scenarios/rules/start_year_exceptions.csv` (model, scenario, parameter, technology or fuel, first year, last year, source id, one sentence). An empty table is a valid result.
3. Make the change at the origin, by rule, with the least change: the rules that today hold history equal to BAU through `history_end_year` (the runners' copy of BAU history, `scenario_rules.py`, the Stage 1 and Stage 2 controller, `stage3_apply.py`) hold it through `scenario_start_year` for every scenario that is not BAU. A line that today starts at `anchor_year` or `trend_start_year` toward a published value starts at `scenario_start_year` from the BAU value of that year. Published values keep their own years and stay exact. LTS stays equal to NDC through `lts_equals_ndc_until`.
4. New suite check R14 (FAIL, points b1 and final, also on the Stage 4 files): for every scenario and case that is not BAU, every key with a year at or before `scenario_start_year` equals the key of its base file (BAU for NDC, LTS and OPT; LTS for LTSOPT; the base scenario for a case), within `b1_compare_tol`, except the keys of `start_year_exceptions.csv` and the build limit keys of step 4.3. Tests for it.

### Step 3. The join of history and projection in BAU (E5, E6)
1. New result check X9 (FAIL): in every solved base scenario, for every fuel that power plants produce and every year after `history_end_year`, production does not exceed demand plus use by more than `x9_unused_share` of production. Add the key to `thresholds.csv` with value 0.01 and an ASSUMPTION sentence (rounding of the printed output and network losses booked on other technologies stay below this share). Extend `results_tables.py` with the table X9 reads (`fuel_balance.csv`: model, scenario, case, fuel, year, production, use, demand).
2. Run X9 on the LAC_RUN outputs first and write `excess_production_before.csv`. For every model and year it lists, find which limits force the unused production (sum the activity lower limits times output ratio of the technologies that produce the fuel and compare with demand plus use; read the Stage 0 output, the controller sheets and the FINAL file). Guatemala 2025 is the known case (fact E6).
3. Fix the cause in the stage that creates it, by rule, not by a number: the generation that the controller shares multiply in a projection year must be the generation the demand of that year needs. Record the rule you changed, the file, and the before and after generation per model and year in `join_generation.csv`. If the cause is a published or history value, do not change it: report it.
4. A step between 2024 and 2026 that comes from a history share file or a country correction file is data, not a rule: list it in `join_steps.csv` with the file and row that sets it, and leave it.

### Step 4. OPT and LTS-OPT, built again (D2, D3, D4)
Change `stage4_apply.py`, `config/scenarios/opt_limit_classes.csv` and the OPT and LTSOPT rows of `config/scenarios/scenario_catalogue.csv`. The seven OPT rules stay except rule 4; rules 2, 3, 5, 6 and 7 read the base file of the scenario.

1. Base file. OPT is written from the BAU FINAL file, LTSOPT from the LTS FINAL file (demands, end-use inputs and measures of LTS). The cases stay on BAU, NDC, LTS and OPT.
2. Gradual release (new rule 4). For a limit key of class `pin` in year y, with s = `scenario_start_year`, N = `release_years`, f(y) = 1 for y at or before s and max(0, 1 - (y - s)/N) after:
   - a lower limit or a minimum capacity: value = released value + f(y) x (base value - released value), where the released value is what the `release_to` column gives today;
   - an upper limit or a maximum capacity: the base value through s, the released value after s.
   Write `release_factors.csv` (year, f) and, per model and scenario, the count of keys by class and year group.
3. No building in the past. For every power plant and every year at or before s, `TotalAnnualMaxCapacityInvestment` in the OPT and LTSOPT file equals the solved new capacity of that plant and year in the base scenario, rounded up at the sixth significant digit. Stage 4 already runs after Stage 3, so the solved base is on disk.
4. Build limit once per group (rule 7). The pace of a group stays as computed today (the larger of the record and the pathway pace, pathways read after s instead of after the first projection year). The limit of a plant in a year after s is the larger of (a) the group limit divided by the number of plants of the group that are on the menu of the scenario, ASSUMPTION sentence: a group's yearly additions are shared equally among its plant types; and (b) the largest new capacity of that plant in any year after s in the solved base scenario of the file. Write `opt_build_limits.csv` with both terms, the value written and, per group and year, the sum over its plants against the group limit.
5. LTS-OPT emission limit: `AnnualEmissionLimit` of each `energy_cap` label in every year after s equals the solved LTS emission of that label and year, rounded up at the sixth significant digit. Through s no limit row is needed (the file equals LTS).
6. Feasibility gate before any Stage 4 solve (FAIL, new command `stage4_apply.py base-check`): for each OPT and LTSOPT file, every limit of the file (limit parameters of `thresholds.csv` and the emission limits) is met by the solved values of its base scenario (BAU for OPT, LTS for LTSOPT), within `rel_tol` and `solver_abs_tol`. Write `base_feasibility_check.csv` (model, scenario, parameter, key, limit, base value, result). The solved base is then a solution of the new file. If a row fails, fix the rule that wrote the limit, not the limit by hand.
7. Cases: a case differs from its base only after s (the fuel price rows and the dry hydro factors of years at or before s take the base values). Change `stage4_apply.py case` and the cases table wording accordingly.
8. Tests in `test_stage4.py` for 2 to 7 on small files. Update rule 4 and the LTSOPT definition in `PIPELINE_WORKFLOW.md` and in the catalogue rows, in words, with no result figure.

### Step 5. New result checks and the result tables
Add to `gates/results.py`, `config/gates/checks.csv` and `thresholds.csv`, each with tests in `test_gates.py`:
- X6 (FAIL): through `scenario_start_year`, energy emissions and renewable share of every scenario and case equal those of BAU of the same model within `x6_identity_rel_tol` (new key, 0.005, ASSUMPTION sentence: two solves of equal inputs agree within this share when equal-cost choices exist), except labels touched by `start_year_exceptions.csv`.
- X7 (FAIL): in every year after `scenario_start_year`, energy emissions of NDC and of LTS are at most those of BAU plus `x3_tolerance`.
- X8 (FAIL): in BAU, NDC, LTS, OPT and LTSOPT (no case), for every pair of consecutive years whose later year is after `scenario_start_year`, energy emissions change by at most `x1_emissions_jump`. X1 stays a WARN list for everything else.
- X10 (FAIL): no value at or above `no_limit_at_or_above` in `results_summary.csv` or `paper_indicators.csv`.
- `results_tables.py`: capacity and new capacity columns leave out the power plants X5 lists (absent or placeholder capital cost) and write them to `capacity_left_out.csv` with their activity. Add `smoothness.csv`: per model and base scenario, the three largest year-to-year changes of energy emissions and of generation by group after `history_end_year`, with years and values.

### Step 6. Small defects
- `stage0_run.py` writes the batch and shell files with the `solve.py` line of the tracked `stage0_run_all.bat`, so a run without the harness follows the solver table; the generated file equals the tracked one.
- The Stage 0 and Stage 3 batch files do not end with `pause`.
- `stage3_test.controller_slice` uses the same LTS-equals-NDC rule as `stage3_apply.controller_slice` (one function, imported).

### Step 7. Equal-cost choices that move emissions (report only)
From the LAC_RUN outputs and `two_solver_compare.csv`, find for RD_ENERGY which technologies explain the CO2e_sources difference of fact "Dominican crude supply" at equal objective, and list for all six energy models every pair of technologies that produce the same fuel with the same costs in every year but different emission factors (`equal_cost_routes.csv`: model, fuel, the two technologies, costs, factors, limits). Change nothing. This goes to GAPS with a proposed fix per pair.

### Step 8. Checks before the solves
Compile A2 and B1 of the six energy models and JAM_TRANSPORT. Suite at b1: 0 FAIL, R14 included. `compile_vs_before.csv`: against the LAC_RUN compiled files, only keys of NDC and LTS in years after `history_end_year` and at or before `scenario_start_year` may differ, plus keys your step 3 rule explains; every other differing key is a failure to find and fix. No solve starts while a FAIL stands in a check that reads inputs.

### Step 9. One full rerun
Stages 0 to 3 for BAU, NDC and LTS, the suite at final between apply and solve (0 FAIL), then Stage 4 in this order: JAM_TRANSPORT base scenarios, `stage4_apply.py` for OPT, LTSOPT and the cases, the pace table, `base-check` (0 failures), suite final `--stage4` (0 FAIL), then the solves: OPT 7, LTSOPT 7, cases 84. Every solve through `solve.py` with a row in `solve_log.csv`. Then the result tables and the results point with X1 to X10.

If a result check fails and its cause lies in a rule of steps 2 to 6, fix the rule, prove it with the input checks, and solve again the chain of the affected model only, once. A second failure, or a failure whose cause is outside this brief, is reported with its values and not patched.

### Step 10. Gates of the job
1. Every solve OPTIMAL, LTSOPT of all seven models included. Suite 0 FAIL at b1, final, final `--stage4` and results. Test files pass with the new tests. `py -I gates/models_table.py --check` exits 0. `git diff --check` clean. No em dash in files you wrote.
2. Diff scope: `stage4_apply.py`, `stage4_run.py`, `results_tables.py`, `gates/`, `config/gates/checks.csv`, `config/gates/thresholds.csv`, `config/scenarios/rules/stage_controller.csv`, `config/scenarios/rules/start_year_exceptions.csv`, `config/scenarios/opt_limit_classes.csv`, `config/scenarios/scenario_catalogue.csv`, `config/scenarios/stage4_cases.csv`, `stage0_run.py`, the two batch files, `stage3_test.py`, the files step 2.3 and step 3.3 need (name each in CHANGES with the rule changed), test files, `PIPELINE_WORKFLOW.md`, the tracked stage output folders (`_STAGE0_OUTPUT`, `_STAGE1_OUTPUT`, `_STAGE2_OUTPUT`, `_STAGE3_RESULTS`) and your job folder. No `OSeMOSYS_Model.txt`. A workbook only if step 2.3 cannot be done by rule, recorded cell by cell.
3. `after_values.csv` in the layout of `before_values.csv`, and `before_after.csv` with both and the difference.

### Step 11. Pull request
- Commits on `job/lac-run`, pushed without force: (1) tables and rules of steps 1 to 4 and 6 with tests; (2) checks and result tables of step 5 with tests, `PIPELINE_WORKFLOW.md`; (3) the tracked stage outputs of this rerun; (4) your job folder.
- #32 stays a draft. Append a section "LAC_RUN_FIX" to its description, taken from CHANGES. Remove the generated-with line at the end of the description and add none.
- Empty `C:\clw_run_tmp` at the end if the session allows. Leave `C:\clw_run` and its data files in place.

## 6. Outputs

All three in the job folder, same stamp, plain English, no em dashes.

`REPORT_LAC_RUN_FIX_<stamp>.md`: commit titles; the decision of each group of `start_year_differences.csv` with counts and the exceptions kept; the cause found for each row of `excess_production_before.csv` and the rule changed; the release factors and the count of keys they touch; `opt_build_limits.csv` in summary; `base_feasibility_check.csv` result; every solve that is not OPTIMAL; suite and test counts at every point; every X row of the results point; `smoothness.csv` in full for BAU and OPT; per country, energy emissions, renewable share and discounted cost for BAU, NDC, LTS, OPT and LTSOPT in every year 2024 to 2030 and in 2035, 2041 and 2050, with the LAC_RUN value beside each; seconds per stage.

`GAPS_LAC_RUN_FIX_<stamp>.md`: every judgement call and its reason; "Known-limitation candidates" (the equal-cost routes of step 7 among them); "For the Discussion" (join steps that are data, anything a rule cannot smooth); anything left unchecked; incidents.

`CHANGES_LAC_RUN_FIX_<stamp>.md`: file by file, what changed and why, in two or three lines each.

Tables in the job folder: those named in the steps, plus `results_summary.csv`, `paper_indicators.csv`, `technology_activity.csv`, `build_limit_binding.csv`, `pace_limits_by_group.csv`, `ltsopt_limits_check.csv`, `gate_counts.csv`, `solve_log.csv`, `stage_seconds.csv` and the gate folders of each point.
