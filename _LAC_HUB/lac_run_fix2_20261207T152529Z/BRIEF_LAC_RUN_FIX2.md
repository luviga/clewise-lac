# BRIEF LAC_RUN_FIX2: normal hydrology for BAU, BAU builds through 2026 in every scenario, no backstop, one emission label per fuel, then one full rerun

Repository: https://github.com/luviga/clewise-lac, `main` at `cabd718`. Draft pull request #32 is open on branch `job/lac-run`, head `bfc8fb3` (three commits of LAC_RUN and four of LAC_RUN_FIX). This job adds commits on top of `bfc8fb3` in the same clone, `C:\clw_run`, and keeps #32 a draft.

You work alone and to the end. Never ask Luis anything and never wait for a reply. Where this brief leaves a choice, take the option that changes least and record it in GAPS. If something blocks a step, record it, finish every step you still can, and write the three output files anyway. Never mark the pull request ready, never merge, never force-push and never rebase. Estimate: 6 to 9 hours (sourcing 1 to 3, code 2 to 3, solves about 3). Keep `PROGRESS.md` in your job folder current after every step, so a restart can continue from it.

## 1. Goal

The hub's review of LAC_RUN_FIX found that BAU carries the plant mix of the 2023 and 2024 droughts into every projection year, that Guatemala LTS uses the backstop in 2047 to 2050, that policy scenarios still invest differently from BAU in 2025 and 2026, that 86 pairs of supply routes make the same fuel at the same cost with different emission labels, and that Jamaica NDC and LTS leave electricity unused. This job fixes each by rule, proves the fixes with checks, and solves the chain once more.

Decisions taken by Luis on 7 December 2026 (hub 28) that this job applies, in addition to D1 to D5 of the LAC_RUN_FIX brief (copy in `_LAC_HUB/lac_run_fix_20261207T045249Z/`):

- F1. Every scenario and case keeps the solved BAU new capacity through `scenario_start_year` (2026). OPT and LTS-OPT already do it (rule 8 of LAC_RUN_FIX); NDC, LTS and the cases on BAU, NDC and LTS do not yet.
- F2. BAU shares rest on normal hydrology. Drought belongs only to the dry hydro case.
- F3. Normal hydrology is the mean over the last ten history years, 2015 to 2024, from each country's national grid operator or regulator, drought years included. The drought numbers of the dry hydro case are checked against the same records.
- No backstop in any solved file.

## 2. The standard

Unchanged from the LAC_RUN_FIX brief, section 2. Every new value enters through a tracked table with its source (URL or DOI, page or sheet and cell) or a plain ASSUMPTION sentence; follow the external-citations-only rule: no internal file is a source. A document you cannot download goes to GAPS under "For Luis to download", with its URL; finish everything else with the best record you can open, and say which.

Rule of 7 December 2026 (Luis): in the final version the code on GitHub produces every table the papers analyse. In this job, every table of section 6 that the papers will read is written by tracked code (`results_tables.py`, `stage4_apply.py`, `gates/`, the stage scripts), not by a script that exists only in your job folder. Job scripts may compare, count and prove.

No `OSeMOSYS_Model.txt` changes. No cost, demand or published value changes, except the emission labels of step 3 and the history-based shares of step 4. Scope is frozen: do only what section 5 lists; anything new goes to GAPS under "Known-limitation candidates". Sector models are out of scope.

## 3. Facts already checked by values (hub 28, tracked files at `bfc8fb3`)

Result values are from `_LAC_HUB/lac_run_fix_20261207T045249Z/results_summary.csv` unless stated.

- Backstop. `Guatemala/GUA_ENERGY/B1_Output_Params/{BAU,NDC,LTS}/` hold BACKSTOP with VariableCost, FixedCost and CapitalCost 9999999.0. Guatemala LTS: discounted cost of the year 1,101,980 (2047), 3,416,370 (2048), 5,292,070 (2049), 6,955,760 M USD (2050), of which in 2050 `other:fixed` 3,442,767 and `other:variable` 3,442,670 (`paper_indicators.csv`); objective 17,032,357.19 against 277,810.48 in LAC_RUN. The same in its three cases. No other model, scenario or case has such a year. `technology_activity.csv` holds power plants only, so no table shows backstop activity; X10 leaves money out.
- Guatemala LTS inputs against LAC_RUN (`B1_Output_Params/LTS/TotalTechnologyAnnualActivityLowerLimit.csv`, `git diff 06fff60 bfc8fb3`): 274 keys after 2026 changed; fossil vehicle floors about 4 percent higher through 2049 (TRMOTGSL 2047: 8.0786 to 8.4152; TRBPRDSL 2047: 0.2903 to 0.3024; TRMBSGSL 2047: 0.9858 to 1.0269), electric vehicle floors lower in 2027 to 2029, power plant floors changed through 2035. The Stage 3 FINAL limits changed too (not tracked).
- X6 at the results point of LAC_RUN_FIX: 53 FAIL rows. Through 2026 the largest energy emission gap to BAU: Ecuador NDC and LTS +284.4 kt (2025) and +279.8 (2026); Dominican LTS-OPT 344.7; Guatemala NDC and LTS 555 (the E10 exception of `start_year_exceptions.csv`, allowed); Dominican renewable share about one point above BAU in 2025 and 2026 in NDC, LTS, OPT and LTSOPT; Jamaica OPT 0.100 against 0.101.
- Equal-cost routes: `equal_cost_routes.csv` lists 86 pairs (RD 67, ECU 8, GUA 8, JAM 2, CR 1). `rd_two_solver_explained.csv`: the 0.298 Mt CO2e_sources gap between the two solvers in Dominican BAU 2030 is DIST_COA (imported coal, on CO2e_sources) against PRO_COA (domestic coal, on CO2e_FUG), to the digit.
- X9: Jamaica NDC 2034 and 2039 to 2046, LTS 2034, E1ELE unused 1.2 to 2.25 percent of production; the activity floors do not force it (LAC_RUN_FIX GAPS: Stage 3 renewable rule).
- Drought in BAU, renewable share of plant generation in BAU (history through 2024, projection after): Costa Rica 1.000 (2021), 0.993 (2022), 0.946 (2023), 0.884 (2024), 0.894 in every year 2025 to 2050; Guatemala 0.781 (2022), 0.662 (2023), 0.677 (2024), 0.643 (2025); Honduras 0.619 (2022), 0.536 (2023), 0.539 (2024). Hydro output in BAU is not low: Costa Rica 35.3 PJ after 2026 (history 34.0, 35.4, 31.6, 31.6 in 2021 to 2024), Guatemala 20.5 to 22.6 (history 2018 to 2024 mean 18.7), Honduras 13.7 (history mean 11.8). What carries the drought is the share of the plants that filled it: Costa Rica oil plants 5.4 PJ in BAU 2025, 10.6 percent of generation; Guatemala coal 30.5 percent of generation in 2024 against about 20 percent in 2022 (8.0 of 39.1 PJ), 13.9 to 16.4 PJ in BAU 2025 to 2029.
- Where the shares come from: `stage1_share_analyzer_v16.py` takes the anchor shares at `anchor_year` 2024 from `_STAGE0_OUTPUT/STAGE0_RECOMMENDED_SHARES.csv` and holds them in `plateau_years` 2025 and 2026; `stage2_apply_v2.py` applies country correction CSVs (overrides), the hydro PJ freeze at the corrected anchor value, frozen output and committed builds, and `fossil_decline_rate` 0.01 a year after `cutoff_year` (`config/scenarios/rules/stage_controller.csv`). Guatemala BAU uses its correction CSV through 2050 (earlier finding, not rechecked).
- Published records, leads to open and cite (not checked page by page by the hub): Costa Rica renewable generation 98 to 99 percent in 2015 to 2022, 94.91 percent in 2023 (Tico Times, 7 April 2024, citing ICE and CENCE); 86 to 91 percent in 2024 and 98.6 percent in 2025 (ICE, reported by Canal Solar and El Observador, 2026); CENCE's yearly report, for example https://apps.grupoice.com/CenceWeb/documentos/3/3008/23/INFORME%20GENERACION%20RENOVABLE%202024.pdf. Operators and regulators to source for the other countries: OC-SENI (Dominican Republic), CENACE and ARCERNNR (Ecuador), AMM (Guatemala), ENEE or ODS (Honduras), JPS and OUR (Jamaica). OLADE SIELAC and Ember are cross-checks, not the first source.
- Dry hydro factors on main (`inputs/scenarios/dry_hydro_factors.csv`, Ember yearly data 2001 to 2024, lowest hydro capacity factor over the mean, mid-year capacity): Costa Rica 0.7834 (lowest year 2019), Dominican Republic 0.5535 (2001), Ecuador 0.8415 (2005), Guatemala 0.707 (2019), Honduras 0.6765 (2004), Jamaica 0.5276 (2001).
- Guatemala BAU: plant generation 43.5 PJ (2024) to 46.6 PJ (2025), +7.1 percent; the electricity demand rows of BAU (`SpecifiedAnnualDemand`, fuels with ELE) 48.07 to 49.86 PJ, +3.7 percent; total final demand 688.1 to 723.3 PJ, +5.1 percent. The hub did not close the gap.
- Costa Rica published steps (kept, not to smooth): NDC renewable share 0.95 dated 2027 (`scenario_values.csv` CR-T032, NDC 3.0 p.46) and LTS 1.0 from 2036 (CR-T090, National Decarbonization Plan p.52).
- Tests at `bfc8fb3` (LAC_RUN_FIX REPORT): `test_gates.py` 61, `test_stage4.py` 21, `test_ao_safe_save.py` 5, `test_ao_cost_repair_manager.py` 4, `test_solve.py` 7.

## 4. Setup

- Environment, machine file, PATH, Excel lock, at most three background tasks, disk pruning at 80 GB free: as in section 4 of the LAC_RUN_FIX brief and as its GAPS records them.
- Clone: the existing `C:\clw_run`, branch `job/lac-run`. Start check: `git rev-parse --short HEAD` gives `bfc8fb3`, the remote branch at the same commit, `git status --short` clean apart from untracked files. If not, record it in GAPS and continue from the remote head. The data files and solver outputs of LAC_RUN_FIX in the clone are the "before" state: copy to your temporary folder what you need after the rerun.
- One UTC stamp at the start, format `YYYYMMDDTHHMMSSZ`. Job folder `C:\clw_run\_LAC_HUB\lac_run_fix2_<stamp>\`; copy this brief into it. Reuse the harness of `_LAC_HUB/lac_run_fix_20261207T045249Z/scripts/`.
- Temporary folder `C:\clw_run_tmp`. Downloads go to `C:\clw_run_tmp\downloads\` (never into git).
- Write only inside `C:\clw_run`, `C:\clw_run_tmp` and `C:\clw_excel_lock`. Read-only, never write: `C:\clw_stage4`, `C:\clw_machine`, `C:\Users\luisfernando\Desktop\OSeMOSYS\MODELS_LAC_5` (except reading this brief), `C:\Users\luisfernando\Desktop\OSeMOSYS\LAC_sources_archive\` (read it: earlier jobs archived regulator documents there), every other `C:\clw_*` folder, anything under Dropbox and OneDrive.

## 5. Work

### Step 0. Start state
Run the five test files and record the counts. Write `before_values.csv` from the LAC_RUN_FIX results in the layout of that job's `before_values.csv`.

### Step 1. No backstop (Guatemala LTS)
1. Find what the backstop supplies in Guatemala LTS 2047 to 2050 and its cases (fuel, year, amount, from the LTS output) and which limits make it needed (the propagation of the activity floors along the chain, as the P checks do, on the LTS FINAL file). Write `backstop_cause.csv`.
2. Fix the cause at its origin by rule (a runner, `lac_tables.py`, `scenario_rules.py` or a stage rule). A published value is never changed; if the cause is a published value, report it and stop that step.
3. New check X11 (FAIL, results point): every technology whose VariableCost, FixedCost or CapitalCost is at or above `backstop_cost_at_or_above` (new key of `config/gates/thresholds.csv`, 1000000, ASSUMPTION sentence: a cost this high marks a backstop, not a real technology) has zero activity in every solved file. Extend `results_tables.py` with the activity of those technologies (`backstop_activity.csv`). Tests.

### Step 2. F1: BAU builds through the start year in every scenario
1. In `stage3_apply.py` (NDC and LTS FINAL files, after BAU is solved) and in `stage4_apply.py case` (cases on BAU, NDC and LTS), apply rule 8 of `stage4_apply.py`: for every technology with capacity and every year at or before `scenario_start_year`, `TotalAnnualMaxCapacityInvestment` = `solved_ceiling` of the solved BAU new capacity, and `TotalAnnualMinCapacityInvestment` = the solved BAU new capacity rounded down at the sixth significant digit less `solver_abs_tol` (not below 0). One function, used by both scripts.
2. Run order: BAU FINAL is solved before the NDC and LTS FINAL files are written. Change `stage3_run_all.bat` and the runner only as far as that order needs.
3. `base-check` extended: the solved BAU meets every limit of every NDC, LTS and case file through the start year.
4. After the rerun, X6 must find nothing outside `start_year_exceptions.csv`. If it still finds rows and step 3 has been applied, hold the activity of each technology through the start year at the solved BAU as well (lower limit rounded down, upper limit `solved_ceiling`), by the same function, and solve the affected models again once.

### Step 3. One emission label per fuel (the 86 equal-cost routes)
1. For each pair of `equal_cost_routes.csv`, write `route_decision.csv`: the fuel, the two technologies, their emission labels and factors, their activity in the history years of BAU, and whether the national energy balance records production on the domestic route (source).
2. Rule A: when the two routes supply the same fuel and their combustion factors are equal in value, both are booked on the same label, the label of group `energy_cap` of `config/scenarios/emission_labels.csv` for that country. A fugitive factor of the extraction step stays on its fugitive label.
3. Rule B: a domestic production route with no production in the national energy balance in any history year gets an activity upper limit of 0 in every scenario, with that source in the register.
4. A pair that neither rule covers (different factor values) is reported, not changed.
5. After the rerun, the Dominican BAU 2030 emissions under CPLEX and under GLPK (one GLPK solve of that FINAL file, logged) differ by less than `x3_tolerance`.

### Step 4. F2 and F3: normal hydrology
1. Source, for each country and each year 2015 to 2024, generation by plant group (hydro, geothermal, wind, solar, bioenergy, coal, natural gas, oil products, imports where reported) and installed hydro capacity, from the national operator or regulator (section 3). New tracked table `inputs/history/normal_hydrology_records.csv` (country, year, group, value, unit, source_id, locator) and its sources in a new tracked table `inputs/history/normal_hydrology_sources.csv` (source_id, title, publisher, year, URL, retrieval date, SHA-256 of the downloaded file; the repository has no single source register outside job folders). Ember stays as a cross-check column.
2. Normal hydrology, new tracked table `inputs/history/normal_hydrology.csv`, computed by a tracked script from step 4.1:
   - normal hydro capacity factor = mean over 2015 to 2024 of hydro generation over mid-year hydro capacity;
   - normal share of each other plant group = its mean share of non-hydro generation over 2015 to 2024.
3. Anchor rule, at its origin in Stages 1 and 2 (`stage1_share_analyzer_v16.py`, `stage2_apply_v2.py`): for every year after `history_end_year`, the hydro PJ freeze of existing plants = normal hydro capacity factor x hydro capacity in service in `anchor_year` x `capacity_pj_per_gw_year`; the anchor shares of the other plants = the normal shares, split among the plants of a group by their `anchor_year` proportions. History years do not change. Committed builds, frozen output of other plants and published values keep their rules. The 1 percent fossil decline then starts from the normal shares.
4. Country correction CSVs that set BAU shares after 2024: list each value in `correction_csv_after_history.csv` with its source. A value with a published source stays; a value without one is replaced by the rule. Guatemala's BAU CSV through 2050 is the known case.
5. Dry hydro factors: lowest hydro capacity factor in the operator's record (the longest series you can source, at least 2015 to 2024) over the normal hydro capacity factor of step 4.2. Update `inputs/scenarios/dry_hydro_factors.csv` with columns for both records (operator and Ember) and the factor used (the operator's where they differ). Record the lowest year of each.
6. Write `normal_hydrology_effect.csv`: per country, BAU renewable share in 2024, 2025, 2026, 2030 and 2050, and hydro, fossil and other generation, before (LAC_RUN_FIX) and after. Expected direction for Costa Rica: BAU renewable share near the 2015 to 2024 mean, about 0.97 to 0.98.

### Step 5. Jamaica unused electricity (X9)
Find the rule that makes Jamaica NDC and LTS produce electricity they do not use in 2034 and 2039 to 2046 (renewable production target with fossil floors) and fix it by rule, so that floors and target never need more production than demand plus use. X9 must pass.

### Step 6. The Guatemala join, to the digit
Write `guatemala_join_bridge.csv` for BAU 2024 and 2025: electricity demand rows, electricity used by other technologies, storage, network losses, imports and exports, and plant generation, with the change of each, so that the sum closes within 0.01 PJ. If a rule, not data, makes the plants generate more than the demand needs, fix it by rule and say which.

### Step 7. Checks and tables
- X11 (step 1). X6 and X9 pass. X8 FAIL rows allowed only on the two Costa Rica steps of section 3 (published values), listed in a new table `config/gates/published_steps.csv` that X8 reads (model, scenario, from year, to year, source id).
- `results_tables.py` writes `backstop_activity.csv`; `technology_activity.csv` keeps power plants.
- Tests for every new rule and check.

### Step 8. Checks before the solves
Compile A2 and B1 of the six energy models and JAM_TRANSPORT. Suite at b1: 0 FAIL. `compile_vs_before.csv` against LAC_RUN_FIX: only keys explained by steps 1, 3 and 4 differ (list each group with its step); every other differing key is a failure to find and fix before any solve.

### Step 9. One full rerun
Stages 0 to 3 for BAU, NDC and LTS (BAU FINAL solved before NDC and LTS FINAL are written), the suite at final between apply and solve (0 FAIL), then Stage 4 as in LAC_RUN_FIX (JAM_TRANSPORT base, OPT, LTSOPT, cases), `base-check` 0 failures, suite final `--stage4` 0 FAIL, the solves, the result tables and the results point with X1 to X11. If a result check fails and its cause lies in a rule of steps 1 to 6, fix the rule, prove it with the input checks, and solve again the chain of the affected model only, once. A second failure, or one whose cause lies outside this brief, is reported with its values and not patched.

### Step 10. Gates of the job
1. Every solve OPTIMAL. Suite 0 FAIL at b1, final, final `--stage4` and results. Test files pass with the new tests. `py -I gates/models_table.py --check` exits 0. `git diff --check` clean (`core.whitespace=cr-at-eol`). No em dash in files you wrote.
2. Diff scope: the files of LAC_RUN_FIX's scope that steps 1 to 7 need (name each in CHANGES with the rule changed), `inputs/history/` (new), `inputs/scenarios/dry_hydro_factors.csv`, `config/gates/published_steps.csv`, `config/gates/thresholds.csv`, `config/scenarios/emission_labels.csv` or the runner tables that carry emission labels, the tracked stage output folders, the B1_Output_Params tables the runners rewrite, and your job folder. No `OSeMOSYS_Model.txt`. A workbook only where a rule cannot reach the value, recorded cell by cell.
3. `after_values.csv` and `before_after.csv` as in LAC_RUN_FIX.

### Step 11. Pull request
- Commits on `job/lac-run`, pushed without force: (1) rules, tables and tests of steps 1 to 6; (2) checks and result tables of step 7, `PIPELINE_WORKFLOW.md`; (3) the tracked stage outputs and B1 tables of this rerun; (4) your job folder. No attribution line in any commit.
- #32 stays a draft. Append a section "LAC_RUN_FIX2" to its description, taken from CHANGES. Add no generated-with line.
- Empty `C:\clw_run_tmp` at the end except `downloads\`, which stays for the hub to archive. Leave `C:\clw_run` in place.

## 6. Outputs

All three in the job folder, same stamp, plain English, no em dashes.

`REPORT_LAC_RUN_FIX2_<stamp>.md`: commit titles; the backstop cause and the rule changed; the decision of each route pair in counts and the Dominican two-solver gap after the fix; the normal hydrology table per country (normal hydro capacity factor, normal shares, the 2015 to 2024 records behind them with their sources) and `normal_hydrology_effect.csv` in full; the dry factors before and after with lowest years; the Guatemala bridge; every solve that is not OPTIMAL; suite and test counts at every point; every X row of the results point; per country, energy emissions, renewable share and discounted cost for BAU, NDC, LTS, OPT and LTSOPT in every year 2024 to 2030 and in 2035, 2041 and 2050, with the LAC_RUN_FIX value beside each; seconds per stage.

`GAPS_LAC_RUN_FIX2_<stamp>.md`: every judgement call and its reason; "For Luis to download" (URL and what it would replace); "Known-limitation candidates"; "For the Discussion" (the 2024 to 2025 step of history into normal hydrology where the operator's 2025 record shows the same recovery, the Costa Rica published steps); anything left unchecked; incidents.

`CHANGES_LAC_RUN_FIX2_<stamp>.md`: file by file, what changed and why, in two or three lines each.

Tables in the job folder: those named in the steps, plus `results_summary.csv`, `paper_indicators.csv`, `technology_activity.csv`, `backstop_activity.csv`, `build_limit_binding.csv`, `pace_limits_by_group.csv`, `ltsopt_limits_check.csv`, `base_feasibility_check.csv`, `smoothness.csv`, `gate_counts.csv`, `solve_log.csv`, `stage_seconds.csv` and the gate folders of each point.
