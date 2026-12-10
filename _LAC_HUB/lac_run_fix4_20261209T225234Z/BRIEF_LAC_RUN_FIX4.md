# BRIEF LAC_RUN_FIX4: existing fossil plants keep their 2024 capacity factor, the Ecuador capital of 2025 found and removed, a check on capacity bought without use, then one rerun of Stages 1 to 4

Repository: https://github.com/luviga/clewise-lac, `main` at `cabd718`. Draft pull request #32 is open on branch `job/lac-run`, head `1531d72` (15 commits: LAC_RUN, LAC_RUN_FIX, LAC_RUN_FIX2, LAC_RUN_FIX3). This job adds commits on top of `1531d72` in the same clone, `C:\clw_run`, and keeps #32 a draft.

You work alone and to the end. Never ask Luis anything and never wait for a reply. Where this brief leaves a choice, apply the selection rule of section 1 and record the choice in GAPS. If something blocks a step, record it, finish every step you still can, and write the three output files anyway. Never mark the pull request ready, never merge, never force-push and never rebase. Estimate: 4 to 6 hours (diagnosis and code 1.5 to 2.5, solves 2 to 3). Keep `PROGRESS.md` in your job folder current after every step, so a restart can continue from it.

## 1. Goal

The hub's review of LAC_RUN_FIX3 (hub 30, 8 December 2026) confirmed what that job set out to do and found two defects that block the merge of #32.

1. Costa Rica BAU builds 0.624 GW of oil plants in 2025 (check X12 fails, 17 rows). No plant retires. The capacity factor of the two oil plants falls in the compiled inputs in 2025 while rule A keeps their 2024 output, so the solver buys new plants beside existing ones.
2. Every Ecuador run carries 10,913 million US$ of capital in 2025 in the cost group "other", which no earlier run has. Its cause is not known. No check reads it.

This job removes both, adds a check that reads capacity bought without use in the years through `scenario_start_year`, and solves Stages 1 to 4 once more.

Direction from Luis, 8 December 2026 (hub 30): where a choice exists, the job takes the option that is best backed and easiest to define. Selection rule for every choice in this brief, in this order:

1. it uses only values already in the tracked inputs or solved by the same run (no new number, no new source);
2. it is one rule that can be written in one sentence, with no country, plant or technology name in code;
3. among options that meet 1 and 2, the one that changes the fewest values in the FINAL data files of the six energy models.

Write every option you weighed, with its count for point 3, in GAPS. All decisions of the earlier briefs stay in force (D1 to D5, F1 to F3, rule A of 7 December, no backstop, one emission label per fuel, the start year exceptions, the Costa Rica published steps, the dry factor rule).

## 2. The standard

Unchanged from the LAC_RUN_FIX2 brief, section 2 (copy in `_LAC_HUB/lac_run_fix2_20261207T152529Z/`). Every new constant enters through a tracked table with a plain ASSUMPTION sentence or a source; follow the external-citations-only rule. An ASSUMPTION sentence states the value, its reason and a public check, and never mentions jobs, hubs, runs, files of this repository or what was not found. Luis's rule of 7 December 2026 holds: every table a check or a paper reads is written by tracked code; job scripts may compare, count and prove.

No `OSeMOSYS_Model.txt` changes. No workbook changes. No cost, demand, published value, emission label or route change. No change to the compile inputs or to any `B1_Output_Params` value that the compile writes. No new sourcing. Scope is frozen: do only what section 5 lists; anything new goes to GAPS under "Known-limitation candidates". Sector models are out of scope.

## 3. Facts already checked by values (hub 30, tracked files at `1531d72`)

Result values are from `_LAC_HUB/lac_run_fix3_20261208T035915Z/` (BAU, base case) unless stated. "fix2" and "fix1" are the same tables of `_LAC_HUB/lac_run_fix2_20261207T152529Z/` and `_LAC_HUB/lac_run_fix_20261207T045249Z/`.

Costa Rica oil plants (`CostaRica/CR_ENERGY/t1_confection/B1_Output_Params/BAU/`):

- `ResidualCapacity.csv`: PWRFOI 0.2277 GW in every year; PWRDSL 0.1533 GW in every year from 2022. With the solved builds of 2022 (0.0078 GW) and 2024 (0.0949 GW), PWRDSL has 0.2560 GW in service in 2024.
- `CapacityFactor.csv` (one time slice): PWRFOI 0.4616 in 2024, 0.2936 in 2025, 0.28 in 2026, 0.2908 from 2027. PWRDSL 0.2170 in 2024, 0.0803 from 2025. `AvailabilityFactor.csv`: PWRFOI 1, PWRDSL 0.9.
- `rule_a_shares.csv`: anchor output 3.3146 PJ (PWRFOI) and 1.5763 PJ (PWRDSL); output potential of 2025 2.1083 and 0.5833 PJ; Stage 2 lower limit of 2025 3.4974 and 1.6632 PJ.
- Solved 2025: PWRFOI 3.497 PJ with 0.1500 GW built, PWRDSL 1.663 PJ with 0.4738 GW built. By hand: 3.4974 / (0.2936 x 31.536) = 0.3777 GW needed, 0.1500 above 0.2277; 1.6632 / (0.0803 x 0.9 x 31.536) = 0.7298 GW needed, 0.4738 above 0.2560. At the 2024 factors the same output needs 0.2403 and 0.2700 GW: builds of 0.0126 and 0.0140 GW.
- Record year of oil additions in Costa Rica (`config/scenarios/rules/build_rate_limits.csv`): 0.2408 GW.
- The code path: `normal_hydrology.output_potential()` reads the capacity factor of the year; `rule_a_capped()` lets a fossil plant keep the larger of its potential and its anchor-year share (`fcap`), so the Stage 2 lower limit stays at the 2024 share when the potential is below it.
- The same build predates rule A: Costa Rica BAU built 0.573 GW of oil in 2025 in LAC_RUN and LAC_RUN_FIX (`results_summary.csv`, `newcap_gw_oil products`). Only fix2 had none.
- Costa Rica BAU at `1531d72`: oil 5.161 PJ in 2025 (10.1 percent of generation), renewable share 0.899 in 2025 and 2026, energy emissions 10,841 kt in 2025 and 16,951 kt in 2050, objective 92,326.39. These levels stay (hub 30: the tracked operator record supports them for a normal hydro year).

Fossil plants whose compiled capacity factor after 2024 is below its 2024 value, all six BAU folders read: Costa Rica PWRFOI and PWRDSL; Honduras PPCOK (0.9479 in 2024, 0.80 from 2025; 0.0252 GW built in 2025); Guatemala PPCOA (0.7976 in 2024, 0.7951 in 2025, falling to 0.7340 in 2050; no build in 2025 or 2026). 26 years each, 104 cells in all. No fossil plant of Ecuador, Jamaica or the Dominican Republic has such a cell. Jamaica PPFOI and PPDSL build in 2025 (0.0597 and 0.0478 GW) because their residual capacity falls (0.1395 to 0.0765 GW and 0.1405 to 0 GW); that is a replacement and stays.

Ecuador:

- `paper_indicators.csv`, indicator `discounted_cost:other:capital`, ECU_Energy, base case BAU: 344.1 (2023), 201.5 (2024), 10,913.2 (2025), 33.3 (2026), 128.9 (2027). The 2025 value is 10,913.2 in all 17 Ecuador runs. In fix1 and fix2 the 2025 value is 0.0.
- `discounted_cost:power plants:capital`, 2025: 170.7 (fix2: 6,838.5, the 2.6 GW of hydro; fix1: 255.3).
- BAU total discounted cost of 2025: 18,562 (fix1 7,657; fix2 14,434); of 2024: 9,690. BAU objective 156,214.43 (fix2 153,244.78; fix1 143,585.9 per the LAC_RUN_FIX3 brief).
- The cost group comes from `results_tables.py` (`classifier()` with the `cost_group` rows of `config/scenarios/technology_types.csv`, default `other`), fed by `DiscountedCapitalInvestment` less `DiscountedSalvageValue`.
- BAU plant output 2024 to 2025 (`technology_activity.csv`): PPRNGS 1.051 to 4.048 PJ, no plant capacity built for it; hydro 98.07 to 94.37 PJ; power plant new capacity of 2025 0.0936 GW in all, of which PPHDAMPM 0.0685 GW. `fuel_balance.csv`: E1ELE production 103.63 PJ (2024), 100.88 (2025), 101.69 (2026); E3ELE 110.01, 111.97, 113.15.
- Not checked by the hub: which technology holds the capital and why. The tracked tables do not name it.

Lead only, cause unknown: JAM_ENERGY `discounted_cost:other:capital` is 167.4 (2024), 484.0 (2025), 485.9 (2026), 292.7 (2027), the same in fix1, fix2 and LAC_RUN_FIX3.

What LAC_RUN_FIX3 achieved and must still hold: 190 solves OPTIMAL; no backstop; every scenario and case equal to BAU through 2026 within X6 (Guatemala 2026 E10 allowed); NDC and LTS never above BAU after history; LTS at or below NDC after 2035; LTS-OPT at or below LTS and OPT at or below BAU; the X12 plant ratio tests; BAU emissions 2024 to 2025 Dominican Republic +4.1 percent, Costa Rica +2.8, Guatemala +6.6, Honduras +3.3, Jamaica +0.3.

Tests at `1531d72` (LAC_RUN_FIX3 REPORT, not rerun by the hub): `test_gates.py` 69, `test_stage4.py` 34, `test_ao_safe_save.py` 5, `test_ao_cost_repair_manager.py` 4, `test_solve.py` 7, `stage3_test.py` 11 of 11, `stage1_test_v16.py` 13 of 13, `stage2_test_v2.py` 7 hard tests (soft test T9 fails as before).

Stage seconds of LAC_RUN_FIX3 (`stage_seconds.csv`): Stage 1 and 2 23; Stage 3 BAU FINAL 689, hold 95, NDC and LTS FINAL 1,805, results 282; Stage 4 apply steps about 100 each, base check 878, solves 4,964.

## 4. Setup

- Environment, machine file, PATH, Excel lock, at most three background tasks, disk pruning at 60 GB free: as in section 4 of the LAC_RUN_FIX brief and as the LAC_RUN_FIX3 GAPS records them.
- Clone: the existing `C:\clw_run`, branch `job/lac-run`. Start check: `git rev-parse --short HEAD` gives `1531d72`, the remote branch at the same commit, `git status --short` clean apart from untracked files. If not, record it in GAPS and continue from the remote head.
- The data files, solver outputs and extract caches of LAC_RUN_FIX3 in the clone are the "before" state. Before any stage writes, copy to `C:\clw_run_tmp\before\` every FINAL and Stage 4 data file and the Ecuador BAU FINAL output with its `.extract.pkl`.
- One UTC stamp at the start, format `YYYYMMDDTHHMMSSZ`. Job folder `C:\clw_run\_LAC_HUB\lac_run_fix4_<stamp>\`; copy this brief into it. Reuse the harness of `_LAC_HUB/lac_run_fix3_20261208T035915Z/scripts/`.
- Temporary folder `C:\clw_run_tmp`. Leave `C:\clw_run_tmp\downloads\` exactly as it is; this job downloads nothing.
- Write only inside `C:\clw_run`, `C:\clw_run_tmp` (outside `downloads\`) and `C:\clw_excel_lock`. Read-only, never write: `C:\clw_run_tmp\downloads`, `C:\clw_machine`, `C:\Users\luisfernando\Desktop\OSeMOSYS\MODELS_LAC_5` (except reading this brief), `C:\Users\luisfernando\Desktop\OSeMOSYS\LAC_sources_archive\`, every other `C:\clw_*` folder, anything under Dropbox and OneDrive.

## 5. Work

### Step 0. Start state

Run the test files of section 3 and record the counts. Write `before_values.csv` from the LAC_RUN_FIX3 results in the layout of that job's `before_values.csv`.

### Step 1. Ecuador: name the technology and the cause (read only, before any code change)

1. From the Ecuador BAU FINAL solve of the before state, write `ecuador_capital_2025.csv`: every technology whose `DiscountedCapitalInvestment` of 2025 or 2026 is at least 50 million US$, with its cost group, `NewCapacity` and `TotalCapacityAnnual` 2023 to 2027, `TotalTechnologyAnnualActivity` 2023 to 2027, and from the FINAL data file its `CapitalCost`, `ResidualCapacity`, `CapacityFactor`, `AvailabilityFactor`, `CapacityToActivityUnit`, `OperationalLife`, every capacity and activity limit of 2024 to 2026, and the fuels it uses and produces. The rows of the "other" group must sum to 10,913.2 in 2025 after salvage, within 1.
2. For each technology of the "other" group in that table, state the cause as a chain of values: what output, use or capacity the FINAL file requires of it in 2025, what its capacity of 2024 gives, and which limit, balance or rule makes the difference necessary. Name the stage and function that wrote each limit in the chain (compare the FINAL file with the `B1_Output_Params` value of the same key). Say what changed against fix2 if the tracked tables of fix2 show it.
3. Do the same for the largest JAM_ENERGY technologies of the "other" group in 2025 and 2026 (`jamaica_capital_2025.csv`), cause only. Do not change Jamaica in this job.

### Step 2. Rule K: an existing fossil plant keeps its anchor-year capacity factor

Rule, one sentence: a fossil plant whose anchor-year share of a plateau year's generation is above the output its capacity in service gives at that year's capacity factor gets, in every year after `anchor_year` and every time slice, a capacity factor of at least its `anchor_year` value.

1. One function in `normal_hydrology.py` returns the capacity factors after the rule for the fossil plants of a country (plant groups natural gas, coal and petcoke, oil products of `config/scenarios/technology_types.csv`), computed every run from the `B1_Output_Params` values. The condition is the case where the fossil floor of `rule_a_capped()` binds (`fcap` above `cap`) in any year of `plateau_years`, tested with the capacity factors before the rule.
2. `output_potential()` uses the capacity factors after the rule, so rule A, the hydro freeze and the fill see the same potential the solver gets.
3. Stage 3 writes the same capacity factors into every FINAL data file (BAU, NDC, LTS); the Stage 4 files inherit them. The `B1_Output_Params` tables and the Stage 0 files do not change.
4. The rule is switched by one new row of `config/scenarios/rules/stage_controller.csv` (key `fossil_capacity_factor_floor`, value `anchor_year`, country `all`), with this sentence, completed with the source id of the Costa Rica operator record of 2024 from `inputs/history/normal_hydrology_sources.csv`: "ASSUMPTION: where the plant shares of 2025 and 2026 ask a fossil plant for more output than its capacity gives, the plant can run in every later year at the capacity factor it has in 2024, the last year of history, and no higher. The Costa Rica oil plants reach 0.46 and 0.22 in 2024, the year the national operator records 1,331 GWh of oil-fired generation."
5. Write `capacity_factor_floor.csv`: country, model, plant, year, time slice, value before, value after. Hub expectation: PWRFOI and PWRDSL of Costa Rica and PPCOK of Honduras (78 cells), plus PPCOA of Guatemala (26 cells) if its anchor-year share is above its potential in 2025 or 2026. Any other plant in the table, or a missing one, is explained in GAPS with its values; do not force the table to match.
6. Tests: the rule on a toy country (a plant whose factor falls with capacity unchanged gets the floor; a plant whose capacity falls keeps its factors; a plant within its potential keeps its factors), and the FINAL file holding the values of the function.

### Step 3. Ecuador: remove the capital of 2025 if a rule of this run causes it

Use the cause of step 1. Allowed fixes, nothing else:

- (a) a correction to a rule that LAC_RUN_FIX3 wrote or changed (rule A, `rule_a_capped()`, the plant need factor, the anchor of plants the inputs do not fix, the per-plant hydro split), so that the value it writes for 2025 and 2026 no longer makes the capacity necessary;
- (b) rule K applied to the technology, if its capacity is unchanged from 2024 and the cause is a capacity factor or availability factor below its `anchor_year` value.

Choose with the selection rule of section 1 and write `ecuador_fix_choice.csv` (each option, whether it meets points 1 and 2, and the number of FINAL keys it changes in each of the six models). Add a test for the corrected rule.

If the cause lies outside (a) and (b), for example in a cost, a demand, a compiled input or the model structure, change nothing for it. Report the chain of step 1 in REPORT under "Ecuador capital of 2025: not fixed", name the smallest change that would remove it, and carry on with the other steps.

### Step 4. Check X13: capacity bought without use in the years through the start year

1. `results_tables.py` writes one more table beside the results summary, `capacity_use.csv`: for every model, the base scenario without a case, every technology and every year from `history_end_year` to `scenario_start_year`: `TotalCapacityAnnual`, `NewCapacity`, `TotalTechnologyAnnualActivity`, `CapitalCost` of the data file (default applied) and `TotalAnnualMinCapacityInvestment` of the data file.
2. New check X13 (WARN, results point, every model with that table). For each technology and each year y after `history_end_year` up to `scenario_start_year`: extra = `NewCapacity`(y) less `TotalAnnualMinCapacityInvestment`(y) less the committed builds of `config/gates/join_committed_builds.csv`. A row is written when extra x `CapitalCost`(y) is at least `join_capital_min_musd` and either the capacity or the activity of y-1 is zero, or capacity(y) / capacity(y-1) is above activity(y) / activity(y-1) by more than `join_capacity_use_tolerance`. The row gives the technology, its cost group, both ratios and the capital in million US$.
3. New keys in `config/gates/thresholds.csv`: `join_capacity_use_tolerance` 0.10 ("ASSUMPTION: capacity that grows more than 10 percentage points faster than the output it serves in one year is read as capacity bought without use; the same margin as join_ratio_tolerance") and `join_capital_min_musd` 100 ("ASSUMPTION: the test reads a technology only where its new capacity of the year costs at least 100 million US$, the cost of about 0.06 GW of oil-fired plant at the capital cost of the Costa Rica inputs").
4. Add X13 to the checks table and the generated docs the repository keeps for checks. Tests: a technology bought beside idle capacity gives a row; a replacement of capacity that leaves (total capacity flat) gives none; a build the inputs commit gives none.
5. Prove the check on the before state: run X13 on the LAC_RUN_FIX3 results and write `x13_before.csv`. It must hold the two Costa Rica oil plants in 2025 and the Ecuador technology of step 1. If it does not, the definition is wrong: fix it before the rerun.

X13 is a warning in this job because its rows outside Costa Rica and Ecuador are not known yet. The hub reads every row.

### Step 5. Checks before the solves

No compile and no Stage 0 rerun, unless step 3 changed something they read; prove it with `git diff --name-only 1531d72` (no compile input, no Stage 0 script or table) and say so in REPORT. If step 3 did change such a file, rerun what reads it.

Compare every FINAL and Stage 4 data file with its before copy as soon as step 6 writes it and before it is solved, and collect the result in `final_vs_before.csv`, per model, file and parameter. Only these keys may differ: `CapacityFactor` of the plants of `capacity_factor_floor.csv`; the activity and capacity limits of power plants in 2025 and later that follow from the higher potential of those plants; the keys that rule 8 of Stage 3 and Stage 4 compute from the solves of this run (the BAU new capacity held through `scenario_start_year`, the pace limits, the LTS emission limit of LTSOPT); the keys the Ecuador fix of step 3 explains, listed with the rule. Every other differing key is a failure to find and fix before that file is solved. Hub expectation: the Dominican, Jamaica and JAM_TRANSPORT files do not differ at all unless step 3 changed a rule that reaches them.

### Step 6. One rerun of Stages 1 to 4

As step 6 of the LAC_RUN_FIX3 brief from Stage 1 on: Stages 1 and 2, Stage 3 for BAU, the hold of rule 8, Stage 3 for NDC and LTS, the suite at final between apply and solve (0 FAIL), then Stage 4 (OPT, LTSOPT, cases), `base-check` 0 failures, suite final `--stage4` 0 FAIL, the solves, the result tables and the results point with X1 to X13.

A solve may be reused only when its data file is byte for byte the file LAC_RUN_FIX3 solved (compare with the copy in `C:\clw_run_tmp\before\`) and its output is in place. Mark each such row `reused` in `solve_log.csv`. Every result table is written from the final state of all models, reused or not. Run the Dominican two-solver test again only if the Dominican BAU FINAL file changed.

If a result check fails and its cause lies in a rule of steps 2 to 4, fix the rule, prove it with the input checks, and solve again the chain of the affected model only, once. A second failure, or one whose cause lies outside this brief, is reported with its values and not patched.

### Step 7. Expected values after the rerun (each in REPORT with the solved value; a miss is explained in GAPS, not patched)

- Costa Rica BAU new oil capacity of 2025: PWRFOI about 0.013 GW and PWRDSL about 0.014 GW, about 0.027 GW together, under the record of 0.2408 GW. X12: 0 FAIL in every model, scenario and case.
- Costa Rica BAU oil output 3.497 and 1.663 PJ in 2025; renewable share 0.899 in 2025 and 2026; energy emissions of every year within `x6_identity_rel_tol` of LAC_RUN_FIX3 (10,841 kt in 2025, 16,951 kt in 2050); objective below 92,326.39.
- Honduras PPCOK: new capacity of 2025 below 0.0252 GW; BAU energy emissions within `x6_identity_rel_tol` of LAC_RUN_FIX3 in every year.
- Ecuador, if step 3 applied a fix: `discounted_cost:other:capital` of 2025 at or below 344.1 in every Ecuador run; BAU total discounted cost of 2025 below that of 2024; BAU objective below 156,214.43; PPHDAMPM still builds 0.0685 GW in 2025.
- X13 after the rerun: no row for the Costa Rica oil plants; no row for the Ecuador technology of step 1 if step 3 applied a fix. Every remaining row is listed in REPORT with its values and, where the values show it, its cause.
- Everything of section 3 under "must still hold".
- NDC, LTS, OPT, LTSOPT and the cases of Costa Rica, Honduras, Guatemala and Ecuador may move; give each base scenario's energy emissions and objective beside the LAC_RUN_FIX3 value, and the largest change of any case.

### Step 8. Gates of the job

1. Every solve OPTIMAL. Suite 0 FAIL at final, final `--stage4` and results. Test files pass with the new tests. `py -I gates/models_table.py --check` exits 0. `git -c core.whitespace=cr-at-eol diff --check` clean. No em dash in files you wrote.
2. Diff scope: `normal_hydrology.py`, `stage3_apply.py`, `results_tables.py`, `gates/`, `test_*.py`, `stage3_test.py` if a test needs it, the rule file or files of step 3 among `stage1_share_analyzer_v16.py` and `stage2_apply_v2.py`, `config/gates/thresholds.csv`, `config/gates/checks.csv`, `config/scenarios/rules/stage_controller.csv`, `PIPELINE_WORKFLOW.md`, the generated docs of the checks, the tracked stage output folders, and your job folder. Any other file: name it in CHANGES with the reason. No `OSeMOSYS_Model.txt`, no workbook, no file under a country folder that the compile reads.
3. `after_values.csv` and `before_after.csv` as in LAC_RUN_FIX3.

### Step 9. Pull request

- Commits on `job/lac-run`, pushed without force: (1) rule K, the Ecuador rule fix if any, X13, the results table, tests; (2) `PIPELINE_WORKFLOW.md` and the generated docs; (3) the tracked stage outputs of this rerun; (4) your job folder. No attribution line in any commit message.
- #32 stays a draft. Append a section "LAC_RUN_FIX4" to its description, taken from CHANGES. Add no generated-with line.
- Empty `C:\clw_run_tmp` at the end except `downloads\`. Leave `C:\clw_run` in place.

## 6. Outputs

All three in the job folder, same stamp, plain English, no em dashes.

`REPORT_LAC_RUN_FIX4_<stamp>.md`: commit titles; the Ecuador technology or technologies of step 1 with the chain of values, and the Jamaica ones; the options of `ecuador_fix_choice.csv` and the one taken, or the section "Ecuador capital of 2025: not fixed"; `capacity_factor_floor.csv` in summary (plants, cells, values before and after); `final_vs_before.csv` in summary per model and parameter; every solve that is not OPTIMAL and every reused solve; suite and test counts at every point; every X row of the results point, every X13 row in full, before and after; the expected values of step 7 with the solved value beside each; per country, BAU new capacity by plant group in 2025 and 2026 beside the record year and beside LAC_RUN_FIX3; per country, energy emissions, renewable share and discounted cost for BAU, NDC, LTS, OPT and LTSOPT in every year 2024 to 2030 and in 2035, 2041 and 2050, with the LAC_RUN_FIX3 value beside each; the objectives of every base scenario against LAC_RUN_FIX3; seconds per stage.

`GAPS_LAC_RUN_FIX4_<stamp>.md`: every choice made with the selection rule, with the options and counts; every other judgement call and its reason; "Known-limitation candidates"; anything left unchecked; incidents.

`CHANGES_LAC_RUN_FIX4_<stamp>.md`: file by file, what changed and why, in two or three lines each.

Tables in the job folder: those named in the steps, plus `results_summary.csv`, `paper_indicators.csv`, `technology_activity.csv`, `capacity_use.csv`, `backstop_activity.csv`, `build_limit_binding.csv`, `fuel_balance.csv`, `rule_a_shares.csv`, `smoothness.csv`, `gate_counts.csv`, `solve_log.csv`, `stage_seconds.csv` and the gate folders of each point.

Tracked files follow the repository's writing rules: no machine paths, no figures from model results, no hash values.
