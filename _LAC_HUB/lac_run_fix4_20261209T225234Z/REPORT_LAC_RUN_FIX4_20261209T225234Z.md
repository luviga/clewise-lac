# REPORT LAC_RUN_FIX4 20261209T225234Z

Draft pull request luviga/clewise-lac#32, branch `job/lac-run`. Commits of this job on top of the LAC_RUN_FIX3 head.

## Outcome in short

- Costa Rica BAU builds 0.0126 GW (PWRFOI) and 0.0141 GW (PWRDSL) of oil plants in 2025, 0.0267 GW together, under the
  record of 0.2408 GW (LAC_RUN_FIX3: 0.6239 GW). Oil output, renewable share and energy emissions are unchanged; the
  objective falls from 92,326.39 to 91,314.77. X12: 0 FAIL in every model, scenario and case (LAC_RUN_FIX3: 17).
- Ecuador: the capital of 2025 in cost group other was the lossless route STOELE, bought because the plant need factor
  of Stage 2 counted two emission-only plants as delivering. Fixed in `stage2_apply_v2.needed_lower`; the capital of
  cost group other in 2025 is 0.0 in every Ecuador run (LAC_RUN_FIX3: 10,913.2); BAU objective 143,790.30 (156,214.43).
- Rule K (existing fossil plants keep their 2024 capacity factor) changes 78 cells: Costa Rica PWRFOI and PWRDSL and
  Honduras PPCOK. Its first form also caught Guatemala PPCOA (104 cells) and failed X2 once (Guatemala LTS 2050);
  the rule was narrowed once and the Guatemala chain solved again (step 6).
- Check X13 (capacity bought without use, WARN): 4 rows on the LAC_RUN_FIX3 results (Costa Rica PWRDSL and PWRFOI,
  Ecuador STOELE, Honduras PPCOK, all 2025), 0 rows after this run.
- Every solve OPTIMAL; suite 0 FAIL at final, final --stage4 and results; 22 of 22 expected values of step 7 met.

## Commits

1. LAC_RUN_FIX4: rule K, the plant need of plants without output, check X13 and the capacity use table, tests
2. LAC_RUN_FIX4: PIPELINE_WORKFLOW.md, rule K, plant need and X13
3. LAC_RUN_FIX4: stage outputs of the rerun (Stages 1 to 3)
4. LAC_RUN_FIX4: job folder

## Step 1. Ecuador capital of 2025 (`ecuador_capital_2025.csv`)

Two technologies hold at least 50 M US$ of discounted capital in 2025 or 2026 in the Ecuador BAU FINAL solve of
LAC_RUN_FIX3:

| technology | cost group | discounted capital 2025, 2026 | new capacity 2024, 2025, 2026 | activity 2024, 2025 (PJ) | fuels |
|---|---|---|---|---|---|
| STOELE | other | 10,913.2, 33.3 | 0, 306.822, 1.127 | 0, 39.887 | E1ELE to E2ELE |
| PPHDAMPM | power plants | 155.1, 138.5 | 0, 0.0685, 0.0685 | 4.644, 4.474 | to E1ELE (committed build) |

STOELE alone makes the other group: 10,913.2 in 2025 with no salvage, the table's value. Its data: capital cost 59.93
(2024), 55.97 (2025), 52.00 (2026) M US$ per unit, residual capacity 0, capacity factor 0.13, availability 1,
`CapacityToActivityUnit` 1, operational life 15, no capacity or activity limit in 2024 to 2026 but the maximum capacity
9999; input E1ELE and output E2ELE at ratio 1 (no loss).

Chain of values, 2025:

- Final electricity E3ELE: demand 111.97 PJ (compiled demand, the B1 value). E3ELE comes from the distribution step
  ELE_DIST (E2ELE to E3ELE, 0.8777) and from the plants that feed E3ELE directly (25.47 PJ, all at their upper limit).
- E2ELE comes from ELE_TRANS (E1ELE to E2ELE, 0.9617) or STOELE (no loss). The plants that feed E1ELE produce 99.12
  PJ, every one at its Stage 3 upper limit, plus imports IMPELE 1.759 (the B1 upper limit). Through ELE_TRANS alone
  this gives about 1.5 PJ less E2ELE than the distribution step needs (98.55 PJ). Each PJ passed through STOELE saves
  0.0383 PJ of losses, so the solver passes 39.9 PJ through it and buys 306.8 units (17,172 M US$).
- The plant limits of 2025 are written by Stage 3 (`stage3_apply.patch_block`) from the Stage 2 controller
  (`stage2_apply_v2.recalc_limits` and `needed_lower`); the B1 values of the same keys are the history floor and
  9999 (PPHDAMAB: 14.95 and 9999). `needed_lower` scales every plant by one factor so that the delivered output equals
  the plant need of the Stage 0 solve (110.53 PJ in 2025). It counted PPIBIM (1.7972 PJ) and PPILPG (1.2987 PJ) with
  delivery factor 1.0, the default for a plant the Stage 0 delivery table does not list. These two plants have no input
  or output activity ratio at all, only emission ratios: their output reaches no fuel. So the plants that deliver were
  scaled to 107.43 PJ of delivered output at their lower limits, about 3 percent short.
- Against LAC_RUN_FIX2 (tracked tables): the Stage 2 lower limit of PPIBIM was 0.4901 PJ (the Stage 0 share; LAC_RUN_FIX3
  rule A takes the 1.8146 PJ the inputs fix for 2024), and the same shortfall was then met by 2.6 GW of hydro (6,838.5
  M US$ of power plant capital in 2025, 0.0 in group other); rule A of LAC_RUN_FIX3 holds hydro at its normal output, so
  the lossless route was bought instead.

Jamaica, cause only (`jamaica_capital_2025.csv`): group other in JAM_ENERGY BAU is 484.0 (2025) and 485.9 (2026) M US$,
held by demand-side technologies: TM_HOU (housing output E1HOU, capital cost 75,946 M US$ per unit, operational life
20; residual capacity 1.7714 flat while its output grows 1.791 to 1.797 to 1.801, so 0.0065 and 0.0039 units a year
are bought: 341.3 and 187.9), T5ELECOM (commercial electricity, operational life 1, so its whole stock of about 5.4
units is bought every year at 37.59: 140.6 and 129.4) and T5ELERES (residential electricity, life 5, the stock of 4.07
units renewed in 2026: 167.4). The values follow from the compiled costs, lives and demands; no rule of the stages
sets them. Not changed.

## Step 3. Ecuador fix (`ecuador_fix_choice.csv`)

| option | type | points 1 and 2 | FINAL keys CR, RD, ECU, GUA, HON, JAM | removes the capital |
|---|---|---|---|---|
| E1 a plant without a delivery factor delivers nothing (taken) | a | yes | 0, 0, 4,200, 0, 0, 0 | yes |
| E2 a plant without a delivery factor gets lower limit 0 | a | yes | 0, 0, 4,200, 0, 0, 0 | yes |
| E3 E1 through scenario_start_year only | a | yes | 0, 0, 312, 0, 0, 0 | no: the purchase moves to 2027 |
| E4 rule K on STOELE | b | yes | 0 | not applicable |

Taken: E1 (`stage2_apply_v2.needed_lower`, test `test_plant_need_counts_no_output_of_a_plant_without_delivery_factor`).
After the rerun Ecuador's plant activity limits after 2024 differ from LAC_RUN_FIX3 (the 4,200 keys of the trial in the
three Stage 3 files, and the Stage 4 files from them); no other Ecuador key differs beyond rule 8, the pace limits and
the LTSOPT emission limit.

## Rule K and the rule fix of step 6

Rule K first ran as the brief writes it (anchor share of the plateau year's generation above the potential): 104 cells,
Costa Rica PWRFOI and PWRDSL, Honduras PPCOK, Guatemala PPCOA. The results point of that pass failed X2 once:
Guatemala LTS 2050 renewable share 0.7949 against the published 0.80 (GUA-T008, tolerance 0.005); NDC 2050 fell to
0.7955. The floor raised the Guatemala coal factor of 2050 from 0.734 to 0.7976; the factor applies to new coal too,
so in 2050 the solver built coal (NDC 0.067 GW, LTS 0.148 GW) and ran it to its Stage 3 upper limit (lower limit x
1.05). Guatemala PPCOA met the condition only because generation grows: its own 2024 output (12.10 PJ) fits its 2025
potential (13.88 PJ). The rule was narrowed once: the condition reads the plant's own anchor-year output against its
plateau-year potential (options and counts in GAPS). Guatemala's FINAL and Stage 4 files then came out byte for byte the
LAC_RUN_FIX3 files; its chain was solved again (Stage 3 outputs of LAC_RUN_FIX3 reused, the 14 Stage 4 runs solved).
The results point of the final state has 0 FAIL.

## Solves

Not OPTIMAL: none. Every run of `results_runs.csv` (119) is OPTIMAL. Stage 3: 9 solved (CR, ECU, HON BAU, NDC, LTS), 9
reused (RD, JAM, GUA). Stage 4: 56 solved (CR, ECU, GUA, HON), 45 reused (RD, JAM, JAM_TRANSPORT, with the three
JAM_TRANSPORT base runs). First pass, replaced: Guatemala Stage 3 BAU, NDC, LTS and its 14 Stage 4 runs. The Dominican
BAU FINAL file did not change, so the two-solver test was not run again.

## Suite and tests

| point | result |
|---|---|
| start (step 0) tests | test_gates 69, test_stage4 34, test_ao_safe_save 5, test_ao_cost_repair_manager 4, test_solve 7, stage3_test 11 of 11, stage1_test_v16 13 of 13, stage2_test_v2 7 hard (soft T9 fails as before) |
| Stages 1 and 2 (both passes) | stage1_test_v16 13 of 13; stage2_test_v2 7 hard pass, T9 soft fails (68 rows, Guatemala LTS after 2050) as before |
| Stage 3 apply (both passes) | stage3_test 11 of 11 |
| suite final, first run | 6 FAIL (R5: rule 8 holds tiny Ecuador BAU builds in NDC and LTS, PPHRORPS 2023, PPWNDD and PPILPG 2025 to 2026); 6 job register rows (rule 8) |
| suite final | 0 FAIL, 1,082 WARN (both passes) |
| base-check | 116,031 limits met, 0 failures |
| suite final --stage4 | 0 FAIL, 6,349 WARN |
| results point, first pass | 1 FAIL (X2 Guatemala LTS 2050), 655 WARN |
| results point | 0 FAIL, 655 WARN |
| end (step 8) tests | test_gates 70, test_stage4 37, test_ao_safe_save 5, test_ao_cost_repair_manager 4, test_solve 7, stage3_test 11 of 11, stage1_test_v16 13 of 13, stage2_test_v2 7 hard (T9 soft as before) |
| other gates | `gates/models_table.py --check` exit 0; `git -c core.whitespace=cr-at-eol diff --check` clean; no em dash in the files of this job |

The WARN counts at final and final --stage4 rise by R7 rows only (provenance, see GAPS: the suite read the compiled
files of the clone because the files as B1 wrote them were not kept).

## Rows of the results point (X1 to X13)

| check | class | rows | what |
|---|---|---|---|
| X1 | WARN | 619 | group generation, new capacity and emission steps; the same model, scenario, parameter and year as LAC_RUN_FIX3 for 618 rows, with values that move in the Ecuador runs and the Costa Rica dry case; one Ecuador OPT dry case row moves from 2041 to 2043 (oil products generation) |
| X3 | WARN | 16 | Costa Rica 2021, solved history differs between BAU and the other runs (as before) |
| X8 | WARN | 2 | Costa Rica LTS 2036 and LTSOPT 2027, published steps CR-T090 and CR-T032 |
| X12 | WARN | 18 | Guatemala natural gas 2026, 0.0437 GW, a group without a record (17 runs); Costa Rica LTSOPT 2027 published step |
| X12 | FAIL | 0 | (LAC_RUN_FIX3: 17, Costa Rica oil 2025) |
| X13 | WARN | 0 | (LAC_RUN_FIX3 results: 4, below) |
| X2, X4 to X7, X9 to X11 | none | 0 | pass |

Checks of section 3 that must still hold: every solve OPTIMAL; no backstop (X11 empty); every scenario and case equal to
BAU through 2026 within X6 (X6 empty, Guatemala 2026 E10 allowed); NDC and LTS never above BAU after history (X7
empty, and 0 years in `results_summary.csv`); LTS at or below NDC after 2035 (X4 empty); LTSOPT at or below LTS and OPT
at or below BAU in energy emissions in every year after history (0 exceptions); X12 ratio tests pass; BAU emissions
2024 to 2025 as in the expected values below.

### Rule K cells (`capacity_factor_floor.csv`)

| country | plant | cells | years | before (2025, 2026, 2027, 2050) | after |
|---|---|---|---|---|---|
| CostaRica | PWRDSL | 26 | 2025 to 2050 | 0.0803, 0.0803, 0.0803, 0.0803 | 0.217, 0.217, 0.217, 0.217 |
| CostaRica | PWRFOI | 26 | 2025 to 2050 | 0.2936, 0.28, 0.2908, 0.2908 | 0.4616, 0.4616, 0.4616, 0.4616 |
| Honduras | PPCOK | 26 | 2025 to 2050 | 0.8, 0.8, 0.8, 0.8 | 0.9479, 0.9479, 0.9479, 0.9479 |

### FINAL and Stage 4 files against LAC_RUN_FIX3, keys per model, point, parameter and category (`final_vs_before.csv`)

| model | point | parameter | category | keys |
|---|---|---|---|---|
| CR_ENERGY | after rule 8 | CapacityFactor | rule K capacity factor | 104 |
| CR_ENERGY | after rule 8 | TotalAnnualMaxCapacityInvestment | rule 8 follows | 8 |
| CR_ENERGY | after rule 8 | TotalAnnualMinCapacityInvestment | rule 8 follows | 8 |
| CR_ENERGY | stage 3 apply | CapacityFactor | rule K capacity factor | 156 |
| CR_ENERGY | stage 3 apply | TotalAnnualMaxCapacityInvestment | rule 8 follows | 8 |
| CR_ENERGY | stage 3 apply | TotalAnnualMinCapacityInvestment | rule 8 follows | 8 |
| CR_ENERGY | stage 4 | CapacityFactor | rule K capacity factor | 728 |
| CR_ENERGY | stage 4 | TotalAnnualMaxCapacityInvestment | rule 8 follows | 56 |
| CR_ENERGY | stage 4 | TotalAnnualMaxCapacityInvestment | stage 4 pace limits | 192 |
| CR_ENERGY | stage 4 | TotalAnnualMinCapacityInvestment | rule 8 follows | 56 |
| ECU_Energy | after rule 8 | TotalAnnualMaxCapacityInvestment | rule 8 follows | 80 |
| ECU_Energy | after rule 8 | TotalAnnualMinCapacityInvestment | rule 8 follows | 80 |
| ECU_Energy | after rule 8 | TotalTechnologyAnnualActivityLowerLimit | plant activity limits | 1,400 |
| ECU_Energy | after rule 8 | TotalTechnologyAnnualActivityUpperLimit | plant activity limits | 1,400 |
| ECU_Energy | stage 3 apply | TotalAnnualMaxCapacityInvestment | rule 8 follows | 80 |
| ECU_Energy | stage 3 apply | TotalAnnualMinCapacityInvestment | rule 8 follows | 80 |
| ECU_Energy | stage 3 apply | TotalTechnologyAnnualActivityLowerLimit | plant activity limits | 2,100 |
| ECU_Energy | stage 3 apply | TotalTechnologyAnnualActivityUpperLimit | plant activity limits | 2,100 |
| ECU_Energy | stage 4 | AnnualEmissionLimit | LTSOPT emission limit | 30 |
| ECU_Energy | stage 4 | TotalAnnualMaxCapacityInvestment | rule 8 follows | 563 |
| ECU_Energy | stage 4 | TotalAnnualMaxCapacityInvestment | stage 4 pace limits | 816 |
| ECU_Energy | stage 4 | TotalAnnualMinCapacityInvestment | rule 8 follows | 563 |
| ECU_Energy | stage 4 | TotalTechnologyAnnualActivityLowerLimit | plant activity limits | 9,140 |
| ECU_Energy | stage 4 | TotalTechnologyAnnualActivityUpperLimit | plant activity limits | 6,032 |
| GUA_ENERGY | stage 3 apply | TotalAnnualMaxCapacityInvestment | rule 8 follows | 2,382 |
| GUA_ENERGY | stage 3 apply | TotalAnnualMinCapacityInvestment | rule 8 follows | 1,346 |
| HON_ENERGY | after rule 8 | CapacityFactor | rule K capacity factor | 52 |
| HON_ENERGY | after rule 8 | TotalAnnualMaxCapacityInvestment | rule 8 follows | 4 |
| HON_ENERGY | after rule 8 | TotalAnnualMinCapacityInvestment | rule 8 follows | 4 |
| HON_ENERGY | stage 3 apply | CapacityFactor | rule K capacity factor | 78 |
| HON_ENERGY | stage 3 apply | TotalAnnualMaxCapacityInvestment | rule 8 follows | 4 |
| HON_ENERGY | stage 3 apply | TotalAnnualMinCapacityInvestment | rule 8 follows | 4 |
| HON_ENERGY | stage 4 | CapacityFactor | rule K capacity factor | 364 |
| HON_ENERGY | stage 4 | TotalAnnualMaxCapacity | OPT capacity at least solved BAU | 48 |
| HON_ENERGY | stage 4 | TotalAnnualMaxCapacityInvestment | rule 8 follows | 28 |
| HON_ENERGY | stage 4 | TotalAnnualMinCapacityInvestment | rule 8 follows | 28 |

Keys of category other: 0. Models with no differing key: JAM_ENERGY, JAM_TRANSPORT, RD_ENERGY.

### Reused runs (data file byte for byte the LAC_RUN_FIX3 file, its output in place)

| stage | model | runs | scenarios and cases |
|---|---|---|---|
| stage 3 | GUA_ENERGY | 3 | BAU, LTS, NDC |
| stage 3 | JAM_ENERGY | 3 | BAU, LTS, NDC |
| stage 3 | RD_ENERGY | 3 | BAU, LTS, NDC |
| stage 4 | JAM_ENERGY | 14 | BAU_dry_hydro, BAU_fuel_high, BAU_fuel_low, LTSOPT, LTS_dry_hydro, LTS_fuel_high, LTS_fuel_low, NDC_dry_hydro, NDC_fuel_high, NDC_fuel_low, OPT, OPT_dry_hydro, OPT_fuel_high, OPT_fuel_low |
| stage 4 | JAM_TRANSPORT | 14 | BAU_dry_hydro, BAU_fuel_high, BAU_fuel_low, LTSOPT, LTS_dry_hydro, LTS_fuel_high, LTS_fuel_low, NDC_dry_hydro, NDC_fuel_high, NDC_fuel_low, OPT, OPT_dry_hydro, OPT_fuel_high, OPT_fuel_low |
| stage 4 | RD_ENERGY | 14 | BAU_dry_hydro, BAU_fuel_high, BAU_fuel_low, LTSOPT, LTS_dry_hydro, LTS_fuel_high, LTS_fuel_low, NDC_dry_hydro, NDC_fuel_high, NDC_fuel_low, OPT, OPT_dry_hydro, OPT_fuel_high, OPT_fuel_low |
| stage 4 base | JAM_TRANSPORT | 3 | BAU, LTS, NDC |

Rows of `solve_log.csv`: stage 3, first pass, replaced after the rule K fix, OPTIMAL: 3; stage 3, reused, reused: 9; stage 3, solve, OPTIMAL: 9; stage 4, first pass, replaced after the rule K fix, OPTIMAL: 14; stage 4, reused, reused: 42; stage 4, solve, OPTIMAL: 56; stage 4 base, reused, reused: 3.

### BAU new capacity by plant group of the build rate limits table, 2025 and 2026 (GW), this run (LAC_RUN_FIX3 in brackets), with the record year of additions

| country | group | record (GW) | 2025 | 2026 |
|---|---|---|---|---|
| DominicanRepublic | solar | 0.2696 | 0.0144 (0.0144) | 0.0191 (0.0191) |
| DominicanRepublic | wind | 0.1870 | 0.0138 (0.0138) | 0.0146 (0.0146) |
| DominicanRepublic | biomass | 0.0300 | 0.0004 (0.0004) | 0.0010 (0.0010) |
| DominicanRepublic | coal | 0.7820 | 0.0372 (0.0372) | 0.0384 (0.0384) |
| DominicanRepublic | oil engines and turbines | 0.2252 | 0.0549 (0.0549) | 0.0624 (0.0624) |
| DominicanRepublic | natural gas | 0.3593 | 0.0453 (0.0453) | 0.0468 (0.0468) |
| CostaRica | solar | 0.0101 | 0.0058 (0.0058) | 0.0046 (0.0046) |
| CostaRica | wind | 0.0816 | 0.0222 (0.0222) | 0.0181 (0.0181) |
| CostaRica | hydro | 0.3927 | 0.0000 (0.0000) | 0.0016 (0.0016) |
| CostaRica | geothermal | 0.0550 | 0.0062 (0.0062) | 0.0168 (0.0168) |
| CostaRica | biomass | 0.0200 | 0.0000 (0.0000) | 0.0031 (0.0031) |
| CostaRica | oil engines and turbines | 0.2408 | 0.0267 (0.6239) | 0.0141 (0.0494) |
| Guatemala | solar | 0.0800 | 0.0041 (0.0041) | 0.0509 (0.0509) |
| Guatemala | wind | 0.0759 | 0.0024 (0.0024) | 0.0043 (0.0043) |
| Guatemala | geothermal | 0.0150 | 0.0000 (0.0000) | 0.0010 (0.0010) |
| Guatemala | oil engines and turbines | 0.1135 | 0.0177 (0.0177) | 0.0000 (0.0000) |
| Guatemala | natural gas | none | 0.0000 (0.0000) | 0.0437 (0.0437) |
| Honduras | solar | 0.3880 | 0.0000 (0.0000) | 0.0080 (0.0080) |
| Honduras | geothermal | 0.0350 | 0.0000 (0.0000) | 0.0041 (0.0041) |
| Honduras | coal | 0.0600 | 0.0049 (0.0252) | 0.0031 (0.0037) |
| Ecuador | solar | 0.0225 | 0.0016 (0.0000) | 0.0009 (0.0005) |
| Ecuador | wind | 0.0286 | 0.0019 (0.0000) | 0.0010 (0.0006) |
| Ecuador | hydro | 2.0167 | 0.0685 (0.0685) | 0.0709 (0.0709) |
| Ecuador | biomass | 0.0430 | 0.0040 (0.0000) | 0.0022 (0.0001) |
| Ecuador | natural gas | 0.1457 | 0.0000 (0.0000) | 0.0003 (0.0054) |
| Ecuador | oil engines and turbines | 0.2431 | 0.0029 (0.0251) | 0.0171 (0.0177) |
| Jamaica | wind | 0.0603 | 0.0000 (0.0000) | 0.0015 (0.0015) |
| Jamaica | natural gas | 0.1940 | 0.0073 (0.0073) | 0.0077 (0.0077) |
| Jamaica | oil diesel turbines and combined cycle | 0.1140 | 0.0478 (0.0478) | 0.0005 (0.0005) |
| Jamaica | oil heavy fuel oil engines and steam | 0.0655 | 0.0597 (0.0597) | 0.0000 (0.0000) |

Groups with no new capacity in 2025 and 2026 in either run are left out.

### X13 rows before (LAC_RUN_FIX3 results): 4

| model | scenario | technology | cost group | year | values |
|---|---|---|---|---|---|
| CR_ENERGY | BAU | PWRDSL | power plants | 2025 | capacity 0.255935 -> 0.72976 (ratio 2.8513); activity 1.5763 -> 1.6632 PJ (ratio 1.0551); new capacity 0.473824 beyond required investment and committed builds; capital 741.6 M US$ |
| CR_ENERGY | BAU | PWRFOI | power plants | 2025 | capacity 0.2277 -> 0.377731 (ratio 1.6589); activity 3.31463 -> 3.4974 PJ (ratio 1.0551); new capacity 0.150031 beyond required investment and committed builds; capital 239.3 M US$ |
| ECU_Energy | BAU | STOELE | other | 2025 | capacity 0 -> 306.822 (ratio n/a); activity 0 -> 39.8869 PJ (ratio n/a); new capacity 306.822 beyond required investment and committed builds; capital 17172.2 M US$ |
| HON_ENERGY | BAU | PPCOK | power plants | 2025 | capacity 0.105 -> 0.130232 (ratio 1.2403); activity 3.13876 -> 3.2856 PJ (ratio 1.0468); new capacity 0.025232 beyond required investment and committed builds; capital 123.9 M US$ |

### X13 rows after (this run, results point): 0


### Suite counts per point, LAC_RUN_FIX3 and this run (`gate_counts.csv`)

| point | class | LAC_RUN_FIX3 | this run |
|---|---|---|---|
| final | WARN | 968 | 1,082 |
| final --stage4 | WARN | 5,703 | 6,349 |
| results | FAIL | 17 | 0 |
| results | WARN | 655 | 655 |

Rows that moved: final R7 WARN CR_ENERGY 0 to 24; final R7 WARN ECU_Energy 0 to 9; final R7 WARN GUA_ENERGY 0 to 18; final R7 WARN HON_ENERGY 0 to 15; final R7 WARN JAM_ENERGY 0 to 24; final R7 WARN RD_ENERGY 0 to 24; final --stage4 R7 WARN CR_ENERGY 0 to 136; final --stage4 R7 WARN ECU_Energy 0 to 51; final --stage4 R7 WARN GUA_ENERGY 0 to 102; final --stage4 R7 WARN HON_ENERGY 0 to 85; final --stage4 R7 WARN JAM_ENERGY 0 to 136; final --stage4 R7 WARN RD_ENERGY 0 to 136; results X12 FAIL CR_ENERGY 17 to 0.

### Seconds per step (`stage_seconds.csv`)

| step | seconds |
|---|---|
| stage1 | 82 |
| stage2 | 85 |
| stash | 0 |
| stage3a | 66 |
| stage3test | 4 |
| cf_floor | 66 |
| final_compare | 7 |
| rule_a_tables | 73 |
| s3_bau | 266 |
| s3_hold | 80 |
| final_compare_hold | 4 |
| suite | 48 |
| suite | 50 |
| s3_policy | 330 |
| s3_cap | 1 |
| s3_results | 163 |
| s4_base | 0 |
| s4_opt | 54 |
| s4_ltsopt | 80 |
| s4_fuel_high | 55 |
| s4_fuel_low | 57 |
| s4_dry_hydro | 59 |
| s4_pace | 2 |
| s4_tables | 1 |
| s4_compare | 20 |
| s4_compare | 25 |
| s4_base_check | 490 |
| s4_ltsopt_check | 37 |
| s4_register | 22 |
| s4_suite | 85 |
| s4_solves | 2,737 |
| results_tables | 1,276 |
| results_point | 8 |
| solve_log | 0 |
| after_values | 0 |
| before_after | 0 |
| expected_values | 6 |
| gate_counts | 0 |
| g2_stage1 | 64 |
| g2_stage2 | 71 |
| g2_cf_floor | 52 |
| g2_stage3a | 9 |
| g2_stage3test | 3 |
| g2_final_compare | 7 |
| g2_s3_bau | 0 |
| g2_s3_hold | 10 |
| g2_final_compare_hold | 5 |
| g2_suite | 69 |
| g2_s3_policy | 0 |
| g2_s3_cap | 1 |
| g2_s3_results | 241 |
| g2_s4_opt | 84 |
| g2_s4_ltsopt | 116 |
| g2_s4_fuel_high | 85 |
| g2_s4_fuel_low | 83 |
| g2_s4_dry_hydro | 121 |
| g2_s4_pace | 3 |
| g2_s4_tables | 2 |
| g2_s4_compare | 47 |
| g2_s4_base_check | 776 |
| g2_s4_ltsopt_check | 32 |
| g2_s4_register | 31 |
| g2_s4_suite | 130 |
| g2_s4_solves | 756 |
| results_tables | 1,012 |
| results_point | 8 |

### Energy emissions (kt CO2 eq), this run (LAC_RUN_FIX3 in brackets)


**CR_ENERGY**

| scenario | 2024 | 2025 | 2026 | 2027 | 2028 | 2029 | 2030 | 2035 | 2041 | 2050 |
|---|---|---|---|---|---|---|---|---|---|---|
| BAU | 10,547 (10,547) | 10,841 (10,841) | 11,071 (11,071) | 11,253 (11,253) | 11,447 (11,447) | 11,633 (11,633) | 11,814 (11,814) | 12,771 (12,771) | 14,262 (14,262) | 16,951 (16,951) |
| NDC | 10,547 (10,547) | 10,841 (10,841) | 11,071 (11,071) | 9,548 (9,548) | 9,561 (9,561) | 9,567 (9,567) | 9,567 (9,567) | 9,735 (9,735) | 10,877 (10,877) | 12,831 (12,831) |
| LTS | 10,547 (10,547) | 10,841 (10,841) | 11,071 (11,071) | 9,548 (9,548) | 9,562 (9,562) | 9,567 (9,567) | 9,568 (9,568) | 9,735 (9,735) | 7,563 (7,563) | 6,408 (6,408) |
| OPT | 10,547 (10,547) | 10,841 (10,841) | 11,071 (11,071) | 10,683 (10,683) | 10,308 (10,308) | 9,929 (9,929) | 9,550 (9,550) | 7,816 (7,816) | 5,317 (5,317) | 3,260 (3,260) |
| LTSOPT | 10,547 (10,547) | 10,841 (10,841) | 11,071 (11,071) | 9,188 (9,188) | 8,838 (8,838) | 8,512 (8,512) | 8,182 (8,182) | 6,862 (6,862) | 4,951 (4,951) | 2,928 (2,928) |

**ECU_Energy**

| scenario | 2024 | 2025 | 2026 | 2027 | 2028 | 2029 | 2030 | 2035 | 2041 | 2050 |
|---|---|---|---|---|---|---|---|---|---|---|
| BAU | 30,736 (30,736) | 33,571 (33,651) | 30,992 (31,074) | 31,291 (31,376) | 30,808 (30,893) | 32,384 (32,470) | 32,648 (32,735) | 37,594 (37,689) | 42,315 (42,436) | 49,085 (49,213) |
| NDC | 30,736 (30,736) | 33,571 (33,651) | 30,992 (31,074) | 30,522 (30,603) | 29,573 (29,653) | 30,485 (30,561) | 30,095 (30,165) | 31,043 (31,086) | 35,414 (35,491) | 41,774 (41,859) |
| LTS | 30,736 (30,736) | 33,571 (33,651) | 30,992 (31,074) | 30,522 (30,603) | 29,573 (29,653) | 30,485 (30,561) | 30,095 (30,165) | 31,043 (31,086) | 31,713 (31,791) | 33,276 (33,362) |
| OPT | 30,736 (30,736) | 33,571 (33,651) | 30,992 (31,074) | 31,026 (30,925) | 30,372 (30,278) | 31,628 (31,544) | 31,563 (31,488) | 35,574 (35,651) | 39,963 (39,939) | 47,646 (47,646) |
| LTSOPT | 30,736 (30,736) | 33,571 (33,651) | 30,992 (31,074) | 30,279 (30,190) | 29,134 (29,061) | 29,855 (29,800) | 29,319 (29,280) | 29,960 (29,864) | 30,165 (30,434) | 31,161 (31,434) |

**GUA_ENERGY**

| scenario | 2024 | 2025 | 2026 | 2027 | 2028 | 2029 | 2030 | 2035 | 2041 | 2050 |
|---|---|---|---|---|---|---|---|---|---|---|
| BAU | 21,727 (21,727) | 23,156 (23,156) | 24,384 (24,384) | 25,792 (25,792) | 27,175 (27,175) | 28,573 (28,573) | 28,137 (28,137) | 36,896 (36,896) | 47,629 (47,629) | 67,044 (67,044) |
| NDC | 21,727 (21,727) | 23,156 (23,156) | 23,828 (23,828) | 24,978 (24,978) | 26,136 (26,136) | 27,290 (27,290) | 27,122 (27,122) | 30,504 (30,504) | 37,079 (37,079) | 52,698 (52,698) |
| LTS | 21,727 (21,727) | 23,156 (23,156) | 23,828 (23,828) | 24,835 (24,835) | 25,819 (25,819) | 26,769 (26,769) | 26,367 (26,367) | 30,525 (30,525) | 34,278 (34,278) | 43,663 (43,663) |
| OPT | 21,727 (21,727) | 23,156 (23,156) | 24,384 (24,384) | 24,701 (24,701) | 24,986 (24,986) | 25,168 (25,168) | 24,240 (24,240) | 26,456 (26,456) | 28,601 (28,601) | 41,682 (41,682) |
| LTSOPT | 21,727 (21,727) | 23,156 (23,156) | 23,828 (23,828) | 23,910 (23,910) | 23,993 (23,993) | 23,896 (23,896) | 22,923 (22,923) | 22,735 (22,735) | 24,788 (24,788) | 34,687 (34,687) |

**HON_ENERGY**

| scenario | 2024 | 2025 | 2026 | 2027 | 2028 | 2029 | 2030 | 2035 | 2041 | 2050 |
|---|---|---|---|---|---|---|---|---|---|---|
| BAU | 11,157 (11,157) | 11,526 (11,526) | 12,019 (12,019) | 12,311 (12,311) | 12,620 (12,620) | 12,940 (12,940) | 13,244 (13,244) | 14,834 (14,834) | 16,828 (16,828) | 20,001 (20,001) |
| NDC | 11,157 (11,157) | 11,526 (11,526) | 12,019 (12,019) | 11,582 (11,582) | 11,462 (11,462) | 11,317 (11,317) | 11,153 (11,153) | 12,466 (12,466) | 14,655 (14,655) | 18,518 (18,518) |
| LTS | 11,157 (11,157) | 11,526 (11,526) | 12,019 (12,019) | 11,582 (11,582) | 11,462 (11,462) | 11,317 (11,317) | 11,153 (11,153) | 12,465 (12,465) | 14,204 (14,204) | 17,129 (17,129) |
| OPT | 11,157 (11,157) | 11,526 (11,526) | 12,019 (12,019) | 11,969 (11,969) | 11,849 (11,849) | 11,785 (11,785) | 11,703 (11,703) | 11,041 (11,041) | 9,661 (9,661) | 10,433 (10,340) |
| LTSOPT | 11,157 (11,157) | 11,526 (11,526) | 12,019 (12,019) | 11,331 (11,331) | 11,008 (11,008) | 10,731 (10,732) | 10,456 (10,417) | 10,308 (10,304) | 9,720 (9,702) | 11,058 (10,947) |

**JAM_ENERGY**

| scenario | 2024 | 2025 | 2026 | 2027 | 2028 | 2029 | 2030 | 2035 | 2041 | 2050 |
|---|---|---|---|---|---|---|---|---|---|---|
| BAU | 5,346 (5,346) | 5,363 (5,363) | 5,538 (5,538) | 5,623 (5,623) | 5,485 (5,485) | 5,542 (5,542) | 5,622 (5,622) | 6,048 (6,048) | 6,629 (6,629) | 7,584 (7,584) |
| NDC | 5,346 (5,346) | 5,363 (5,363) | 5,538 (5,538) | 5,497 (5,497) | 5,274 (5,274) | 5,059 (5,059) | 4,827 (4,827) | 4,523 (4,523) | 4,834 (4,834) | 5,755 (5,755) |
| LTS | 5,346 (5,346) | 5,363 (5,363) | 5,538 (5,538) | 5,497 (5,497) | 5,274 (5,274) | 5,059 (5,059) | 4,827 (4,827) | 4,523 (4,523) | 3,181 (3,181) | 1,916 (1,916) |
| OPT | 5,346 (5,346) | 5,363 (5,363) | 5,538 (5,538) | 5,493 (5,493) | 5,355 (5,355) | 5,190 (5,190) | 5,145 (5,145) | 4,893 (4,893) | 4,570 (4,570) | 5,467 (5,467) |
| LTSOPT | 5,346 (5,346) | 5,363 (5,363) | 5,538 (5,538) | 5,369 (5,369) | 5,045 (5,045) | 4,761 (4,761) | 4,490 (4,490) | 3,904 (3,904) | 2,853 (2,853) | 1,916 (1,916) |

**JAM_TRANSPORT**

| scenario | 2024 | 2025 | 2026 | 2027 | 2028 | 2029 | 2030 | 2035 | 2041 | 2050 |
|---|---|---|---|---|---|---|---|---|---|---|
| BAU | n/a (n/a) | n/a (n/a) | n/a (n/a) | n/a (n/a) | n/a (n/a) | n/a (n/a) | n/a (n/a) | n/a (n/a) | n/a (n/a) | n/a (n/a) |
| NDC | n/a (n/a) | n/a (n/a) | n/a (n/a) | n/a (n/a) | n/a (n/a) | n/a (n/a) | n/a (n/a) | n/a (n/a) | n/a (n/a) | n/a (n/a) |
| LTS | n/a (n/a) | n/a (n/a) | n/a (n/a) | n/a (n/a) | n/a (n/a) | n/a (n/a) | n/a (n/a) | n/a (n/a) | n/a (n/a) | n/a (n/a) |
| OPT | n/a (n/a) | n/a (n/a) | n/a (n/a) | n/a (n/a) | n/a (n/a) | n/a (n/a) | n/a (n/a) | n/a (n/a) | n/a (n/a) | n/a (n/a) |
| LTSOPT | n/a (n/a) | n/a (n/a) | n/a (n/a) | n/a (n/a) | n/a (n/a) | n/a (n/a) | n/a (n/a) | n/a (n/a) | n/a (n/a) | n/a (n/a) |

**RD_ENERGY**

| scenario | 2024 | 2025 | 2026 | 2027 | 2028 | 2029 | 2030 | 2035 | 2041 | 2050 |
|---|---|---|---|---|---|---|---|---|---|---|
| BAU | 25,522 (25,522) | 26,573 (26,573) | 27,620 (27,620) | 28,427 (28,427) | 29,255 (29,255) | 30,079 (30,079) | 30,920 (30,920) | 35,178 (35,178) | 40,399 (40,399) | 48,530 (48,530) |
| NDC | 25,522 (25,522) | 26,573 (26,573) | 27,620 (27,620) | 27,852 (27,852) | 28,321 (28,321) | 28,777 (28,777) | 29,232 (29,232) | 32,977 (32,977) | 37,672 (37,672) | 45,199 (45,199) |
| LTS | 25,522 (25,522) | 26,573 (26,573) | 27,620 (27,620) | 27,856 (27,856) | 28,324 (28,324) | 28,777 (28,777) | 29,232 (29,232) | 32,977 (32,977) | 37,100 (37,100) | 43,001 (43,001) |
| OPT | 25,522 (25,522) | 26,573 (26,573) | 27,620 (27,620) | 27,843 (27,843) | 28,102 (28,102) | 28,353 (28,353) | 28,615 (28,615) | 29,884 (29,884) | 30,698 (30,698) | 42,509 (42,509) |
| LTSOPT | 25,522 (25,522) | 26,573 (26,573) | 27,620 (27,620) | 27,395 (27,395) | 27,394 (27,394) | 27,395 (27,395) | 27,416 (27,416) | 28,108 (28,108) | 27,969 (27,969) | 34,941 (34,941) |

### Renewable share, this run (LAC_RUN_FIX3 in brackets)


**CR_ENERGY**

| scenario | 2024 | 2025 | 2026 | 2027 | 2028 | 2029 | 2030 | 2035 | 2041 | 2050 |
|---|---|---|---|---|---|---|---|---|---|---|
| BAU | 0.900 (0.900) | 0.899 (0.899) | 0.899 (0.899) | 0.899 (0.899) | 0.899 (0.899) | 0.899 (0.899) | 0.899 (0.899) | 0.899 (0.899) | 0.899 (0.899) | 0.899 (0.899) |
| NDC | 0.900 (0.900) | 0.899 (0.899) | 0.899 (0.899) | 0.950 (0.950) | 0.950 (0.950) | 0.950 (0.950) | 0.950 (0.950) | 0.950 (0.950) | 0.950 (0.950) | 0.950 (0.950) |
| LTS | 0.900 (0.900) | 0.899 (0.899) | 0.899 (0.899) | 0.950 (0.950) | 0.950 (0.950) | 0.950 (0.950) | 0.950 (0.950) | 0.950 (0.950) | 1.000 (1.000) | 1.000 (1.000) |
| OPT | 0.900 (0.900) | 0.899 (0.899) | 0.899 (0.899) | 0.907 (0.907) | 0.915 (0.915) | 0.923 (0.923) | 0.930 (0.930) | 0.964 (0.964) | 1.000 (1.000) | 1.000 (1.000) |
| LTSOPT | 0.900 (0.900) | 0.899 (0.899) | 0.899 (0.899) | 0.954 (0.954) | 0.958 (0.958) | 0.961 (0.961) | 0.965 (0.965) | 0.981 (0.981) | 1.000 (1.000) | 1.000 (1.000) |

**ECU_Energy**

| scenario | 2024 | 2025 | 2026 | 2027 | 2028 | 2029 | 2030 | 2035 | 2041 | 2050 |
|---|---|---|---|---|---|---|---|---|---|---|
| BAU | 0.794 (0.790) | 0.768 (0.760) | 0.766 (0.759) | 0.769 (0.761) | 0.771 (0.764) | 0.773 (0.766) | 0.776 (0.768) | 0.787 (0.780) | 0.799 (0.792) | 0.817 (0.810) |
| NDC | 0.794 (0.790) | 0.768 (0.760) | 0.766 (0.759) | 0.786 (0.780) | 0.806 (0.801) | 0.827 (0.822) | 0.848 (0.843) | 0.889 (0.886) | 0.889 (0.886) | 0.889 (0.886) |
| LTS | 0.794 (0.790) | 0.768 (0.760) | 0.766 (0.759) | 0.786 (0.780) | 0.806 (0.801) | 0.827 (0.822) | 0.848 (0.843) | 0.889 (0.886) | 0.889 (0.886) | 0.889 (0.886) |
| OPT | 0.794 (0.790) | 0.768 (0.760) | 0.766 (0.759) | 0.772 (0.788) | 0.779 (0.804) | 0.785 (0.803) | 0.791 (0.803) | 0.808 (0.804) | 0.833 (0.832) | 0.822 (0.822) |
| LTSOPT | 0.794 (0.790) | 0.768 (0.760) | 0.766 (0.759) | 0.795 (0.804) | 0.813 (0.836) | 0.829 (0.850) | 0.844 (0.857) | 0.855 (0.858) | 0.878 (0.869) | 0.897 (0.889) |

**GUA_ENERGY**

| scenario | 2024 | 2025 | 2026 | 2027 | 2028 | 2029 | 2030 | 2035 | 2041 | 2050 |
|---|---|---|---|---|---|---|---|---|---|---|
| BAU | 0.677 (0.677) | 0.665 (0.665) | 0.670 (0.670) | 0.673 (0.673) | 0.677 (0.677) | 0.680 (0.680) | 0.703 (0.703) | 0.652 (0.652) | 0.611 (0.611) | 0.655 (0.655) |
| NDC | 0.677 (0.677) | 0.665 (0.665) | 0.670 (0.670) | 0.673 (0.673) | 0.676 (0.676) | 0.679 (0.679) | 0.702 (0.702) | 0.796 (0.796) | 0.801 (0.801) | 0.801 (0.801) |
| LTS | 0.677 (0.677) | 0.665 (0.665) | 0.670 (0.670) | 0.673 (0.673) | 0.676 (0.676) | 0.679 (0.679) | 0.702 (0.702) | 0.796 (0.796) | 0.801 (0.801) | 0.801 (0.801) |
| OPT | 0.677 (0.677) | 0.665 (0.665) | 0.670 (0.670) | 0.752 (0.752) | 0.786 (0.786) | 0.809 (0.809) | 0.829 (0.829) | 0.883 (0.883) | 0.938 (0.938) | 0.951 (0.951) |
| LTSOPT | 0.677 (0.677) | 0.665 (0.665) | 0.670 (0.670) | 0.742 (0.742) | 0.775 (0.775) | 0.791 (0.791) | 0.820 (0.820) | 0.925 (0.925) | 0.975 (0.975) | 0.977 (0.977) |

**HON_ENERGY**

| scenario | 2024 | 2025 | 2026 | 2027 | 2028 | 2029 | 2030 | 2035 | 2041 | 2050 |
|---|---|---|---|---|---|---|---|---|---|---|
| BAU | 0.539 (0.539) | 0.524 (0.524) | 0.502 (0.502) | 0.506 (0.506) | 0.511 (0.511) | 0.517 (0.517) | 0.522 (0.522) | 0.545 (0.545) | 0.571 (0.571) | 0.607 (0.607) |
| NDC | 0.539 (0.539) | 0.524 (0.524) | 0.502 (0.502) | 0.595 (0.595) | 0.629 (0.629) | 0.664 (0.664) | 0.698 (0.698) | 0.698 (0.698) | 0.697 (0.697) | 0.697 (0.697) |
| LTS | 0.539 (0.539) | 0.524 (0.524) | 0.502 (0.502) | 0.595 (0.595) | 0.629 (0.629) | 0.664 (0.664) | 0.698 (0.698) | 0.698 (0.698) | 0.697 (0.697) | 0.697 (0.697) |
| OPT | 0.539 (0.539) | 0.524 (0.524) | 0.502 (0.502) | 0.539 (0.539) | 0.581 (0.581) | 0.615 (0.615) | 0.647 (0.647) | 0.799 (0.799) | 0.952 (0.952) | 0.970 (0.973) |
| LTSOPT | 0.539 (0.539) | 0.524 (0.524) | 0.502 (0.502) | 0.620 (0.620) | 0.672 (0.672) | 0.717 (0.717) | 0.757 (0.759) | 0.848 (0.848) | 0.957 (0.957) | 0.968 (0.973) |

**JAM_ENERGY**

| scenario | 2024 | 2025 | 2026 | 2027 | 2028 | 2029 | 2030 | 2035 | 2041 | 2050 |
|---|---|---|---|---|---|---|---|---|---|---|
| BAU | 0.133 (0.133) | 0.131 (0.131) | 0.131 (0.131) | 0.166 (0.166) | 0.251 (0.251) | 0.260 (0.260) | 0.258 (0.258) | 0.246 (0.246) | 0.253 (0.253) | 0.317 (0.317) |
| NDC | 0.133 (0.133) | 0.131 (0.131) | 0.131 (0.131) | 0.201 (0.201) | 0.301 (0.301) | 0.400 (0.400) | 0.500 (0.500) | 0.631 (0.631) | 0.631 (0.631) | 0.630 (0.630) |
| LTS | 0.133 (0.133) | 0.131 (0.131) | 0.131 (0.131) | 0.201 (0.201) | 0.301 (0.301) | 0.400 (0.400) | 0.500 (0.500) | 0.631 (0.631) | 0.910 (0.910) | 1.000 (1.000) |
| OPT | 0.133 (0.133) | 0.131 (0.131) | 0.131 (0.131) | 0.221 (0.221) | 0.313 (0.313) | 0.407 (0.407) | 0.455 (0.455) | 0.698 (0.698) | 1.000 (1.000) | 1.000 (1.000) |
| LTSOPT | 0.133 (0.133) | 0.131 (0.131) | 0.131 (0.131) | 0.253 (0.253) | 0.393 (0.393) | 0.520 (0.520) | 0.633 (0.633) | 0.852 (0.852) | 1.000 (1.000) | 1.000 (1.000) |

**JAM_TRANSPORT**

| scenario | 2024 | 2025 | 2026 | 2027 | 2028 | 2029 | 2030 | 2035 | 2041 | 2050 |
|---|---|---|---|---|---|---|---|---|---|---|
| BAU | n/a (n/a) | n/a (n/a) | n/a (n/a) | n/a (n/a) | n/a (n/a) | n/a (n/a) | n/a (n/a) | n/a (n/a) | n/a (n/a) | n/a (n/a) |
| NDC | n/a (n/a) | n/a (n/a) | n/a (n/a) | n/a (n/a) | n/a (n/a) | n/a (n/a) | n/a (n/a) | n/a (n/a) | n/a (n/a) | n/a (n/a) |
| LTS | n/a (n/a) | n/a (n/a) | n/a (n/a) | n/a (n/a) | n/a (n/a) | n/a (n/a) | n/a (n/a) | n/a (n/a) | n/a (n/a) | n/a (n/a) |
| OPT | n/a (n/a) | n/a (n/a) | n/a (n/a) | n/a (n/a) | n/a (n/a) | n/a (n/a) | n/a (n/a) | n/a (n/a) | n/a (n/a) | n/a (n/a) |
| LTSOPT | n/a (n/a) | n/a (n/a) | n/a (n/a) | n/a (n/a) | n/a (n/a) | n/a (n/a) | n/a (n/a) | n/a (n/a) | n/a (n/a) | n/a (n/a) |

**RD_ENERGY**

| scenario | 2024 | 2025 | 2026 | 2027 | 2028 | 2029 | 2030 | 2035 | 2041 | 2050 |
|---|---|---|---|---|---|---|---|---|---|---|
| BAU | 0.185 (0.185) | 0.183 (0.183) | 0.182 (0.182) | 0.190 (0.190) | 0.198 (0.198) | 0.206 (0.206) | 0.214 (0.214) | 0.253 (0.253) | 0.296 (0.296) | 0.357 (0.357) |
| NDC | 0.185 (0.185) | 0.183 (0.183) | 0.182 (0.182) | 0.194 (0.194) | 0.206 (0.206) | 0.219 (0.219) | 0.231 (0.231) | 0.253 (0.253) | 0.296 (0.296) | 0.357 (0.357) |
| LTS | 0.185 (0.185) | 0.183 (0.183) | 0.182 (0.182) | 0.194 (0.194) | 0.206 (0.206) | 0.219 (0.219) | 0.231 (0.231) | 0.253 (0.253) | 0.296 (0.296) | 0.357 (0.357) |
| OPT | 0.185 (0.185) | 0.183 (0.183) | 0.182 (0.182) | 0.200 (0.200) | 0.215 (0.215) | 0.228 (0.228) | 0.238 (0.238) | 0.265 (0.265) | 0.328 (0.328) | 0.387 (0.387) |
| LTSOPT | 0.185 (0.185) | 0.183 (0.183) | 0.182 (0.182) | 0.207 (0.207) | 0.228 (0.228) | 0.246 (0.246) | 0.262 (0.262) | 0.298 (0.298) | 0.376 (0.376) | 0.466 (0.466) |

### Discounted cost (M US$), this run (LAC_RUN_FIX3 in brackets)


**CR_ENERGY**

| scenario | 2024 | 2025 | 2026 | 2027 | 2028 | 2029 | 2030 | 2035 | 2041 | 2050 |
|---|---|---|---|---|---|---|---|---|---|---|
| BAU | 5,560 (5,560) | 4,734 (5,427) | 4,745 (4,793) | 4,748 (4,762) | 4,243 (4,262) | 3,986 (4,007) | 3,719 (3,738) | 2,725 (2,736) | 1,997 (2,004) | 957 (959) |
| NDC | 5,560 (5,560) | 4,734 (5,427) | 4,745 (4,793) | 5,123 (5,132) | 4,226 (4,235) | 3,925 (3,933) | 3,620 (3,627) | 2,502 (2,506) | 1,778 (1,780) | 829 (830) |
| LTS | 5,560 (5,560) | 4,734 (5,427) | 4,745 (4,793) | 5,122 (5,132) | 4,226 (4,235) | 3,925 (3,933) | 3,620 (3,627) | 2,502 (2,507) | 1,659 (1,661) | 614 (614) |
| OPT | 5,560 (5,560) | 4,734 (5,427) | 4,745 (4,793) | 4,946 (4,956) | 4,343 (4,351) | 4,004 (4,012) | 3,633 (3,640) | 2,280 (2,284) | 1,407 (1,409) | 363 (363) |
| LTSOPT | 5,560 (5,560) | 4,734 (5,427) | 4,745 (4,793) | 5,250 (5,260) | 4,272 (4,281) | 3,922 (3,930) | 3,557 (3,564) | 2,196 (2,200) | 1,367 (1,370) | 352 (352) |

**ECU_Energy**

| scenario | 2024 | 2025 | 2026 | 2027 | 2028 | 2029 | 2030 | 2035 | 2041 | 2050 |
|---|---|---|---|---|---|---|---|---|---|---|
| BAU | 9,699 (9,690) | 7,539 (18,562) | 7,595 (7,713) | 7,364 (7,529) | 6,737 (6,771) | 6,038 (6,079) | 5,495 (5,522) | 3,376 (3,394) | 1,807 (1,815) | 688 (691) |
| NDC | 9,699 (9,690) | 7,539 (18,562) | 7,595 (7,713) | 7,482 (7,550) | 6,800 (6,832) | 6,047 (6,082) | 5,436 (5,459) | 3,045 (3,060) | 1,632 (1,638) | 623 (625) |
| LTS | 9,699 (9,690) | 7,539 (18,562) | 7,595 (7,713) | 7,482 (7,550) | 6,800 (6,832) | 6,047 (6,082) | 5,436 (5,459) | 3,045 (3,060) | 1,536 (1,542) | 543 (545) |
| OPT | 9,699 (9,690) | 7,539 (18,562) | 7,595 (7,713) | 7,310 (7,405) | 6,630 (6,668) | 5,925 (5,924) | 5,353 (5,354) | 3,223 (3,240) | 1,695 (1,697) | 653 (653) |
| LTSOPT | 9,699 (9,690) | 7,539 (18,562) | 7,595 (7,713) | 7,442 (7,505) | 6,664 (6,705) | 5,880 (5,894) | 5,237 (5,229) | 2,939 (2,955) | 1,464 (1,465) | 516 (517) |

**GUA_ENERGY**

| scenario | 2024 | 2025 | 2026 | 2027 | 2028 | 2029 | 2030 | 2035 | 2041 | 2050 |
|---|---|---|---|---|---|---|---|---|---|---|
| BAU | 10,484 (10,484) | 11,254 (11,254) | 12,487 (12,487) | 12,577 (12,577) | 11,975 (11,975) | 11,529 (11,529) | 11,949 (11,949) | 8,876 (8,876) | 6,373 (6,373) | 3,500 (3,500) |
| NDC | 10,484 (10,484) | 11,254 (11,254) | 12,488 (12,488) | 13,202 (13,202) | 12,375 (12,375) | 11,851 (11,851) | 12,153 (12,153) | 8,593 (8,593) | 5,533 (5,533) | 2,967 (2,967) |
| LTS | 10,484 (10,484) | 11,254 (11,254) | 12,488 (12,488) | 13,322 (13,322) | 12,501 (12,501) | 11,980 (11,980) | 12,281 (12,281) | 8,477 (8,477) | 6,206 (6,206) | 2,395 (2,395) |
| OPT | 10,484 (10,484) | 11,254 (11,254) | 12,487 (12,487) | 12,717 (12,717) | 11,389 (11,389) | 10,607 (10,607) | 10,791 (10,791) | 7,141 (7,141) | 4,620 (4,620) | 2,165 (2,165) |
| LTSOPT | 10,484 (10,484) | 11,254 (11,254) | 12,488 (12,488) | 13,239 (13,239) | 11,823 (11,823) | 10,871 (10,871) | 10,934 (10,934) | 6,879 (6,879) | 4,383 (4,383) | 2,010 (2,010) |

**HON_ENERGY**

| scenario | 2024 | 2025 | 2026 | 2027 | 2028 | 2029 | 2030 | 2035 | 2041 | 2050 |
|---|---|---|---|---|---|---|---|---|---|---|
| BAU | 2,624 (2,624) | 2,385 (2,430) | 2,201 (2,202) | 2,003 (2,004) | 1,844 (1,846) | 1,814 (1,817) | 1,590 (1,590) | 984 (985) | 631 (631) | 173 (174) |
| NDC | 2,624 (2,624) | 2,385 (2,430) | 2,201 (2,202) | 2,366 (2,367) | 1,992 (1,992) | 1,837 (1,838) | 1,669 (1,670) | 1,008 (1,008) | 599 (599) | 171 (171) |
| LTS | 2,624 (2,624) | 2,385 (2,430) | 2,201 (2,202) | 2,366 (2,367) | 1,992 (1,992) | 1,837 (1,838) | 1,669 (1,670) | 1,008 (1,008) | 598 (598) | 158 (159) |
| OPT | 2,624 (2,624) | 2,385 (2,430) | 2,201 (2,202) | 2,075 (2,075) | 1,927 (1,927) | 1,778 (1,778) | 1,580 (1,580) | 926 (926) | 549 (549) | 125 (125) |
| LTSOPT | 2,624 (2,624) | 2,385 (2,430) | 2,201 (2,202) | 2,419 (2,419) | 1,989 (1,990) | 1,740 (1,740) | 1,603 (1,623) | 916 (905) | 544 (543) | 125 (125) |

**JAM_ENERGY**

| scenario | 2024 | 2025 | 2026 | 2027 | 2028 | 2029 | 2030 | 2035 | 2041 | 2050 |
|---|---|---|---|---|---|---|---|---|---|---|
| BAU | 1,897 (1,897) | 1,994 (1,994) | 1,876 (1,876) | 1,777 (1,777) | 1,560 (1,560) | 1,358 (1,358) | 1,244 (1,244) | 792 (792) | 1,569 (1,569) | 464 (464) |
| NDC | 1,897 (1,897) | 1,994 (1,994) | 1,876 (1,876) | 1,897 (1,897) | 1,608 (1,608) | 1,437 (1,437) | 1,261 (1,261) | 694 (694) | 1,532 (1,532) | 440 (440) |
| LTS | 1,897 (1,897) | 1,994 (1,994) | 1,876 (1,876) | 1,897 (1,897) | 1,608 (1,608) | 1,437 (1,437) | 1,261 (1,261) | 694 (694) | 1,487 (1,487) | 387 (387) |
| OPT | 1,897 (1,897) | 1,994 (1,994) | 1,876 (1,876) | 1,779 (1,779) | 1,555 (1,555) | 1,423 (1,423) | 1,256 (1,256) | 749 (749) | 1,506 (1,506) | 428 (428) |
| LTSOPT | 1,897 (1,897) | 1,994 (1,994) | 1,876 (1,876) | 1,894 (1,894) | 1,617 (1,617) | 1,451 (1,451) | 1,262 (1,262) | 680 (680) | 1,470 (1,470) | 380 (380) |

**JAM_TRANSPORT**

| scenario | 2024 | 2025 | 2026 | 2027 | 2028 | 2029 | 2030 | 2035 | 2041 | 2050 |
|---|---|---|---|---|---|---|---|---|---|---|
| BAU | 2,680 (2,680) | 2,703 (2,703) | 2,567 (2,567) | 2,471 (2,471) | 2,378 (2,378) | 2,292 (2,292) | 2,275 (2,275) | 1,929 (1,929) | 1,900 (1,900) | 1,249 (1,249) |
| NDC | 2,680 (2,680) | 2,703 (2,703) | 2,567 (2,567) | 2,503 (2,503) | 2,372 (2,372) | 2,247 (2,247) | 2,185 (2,185) | 1,672 (1,672) | 1,530 (1,530) | 964 (964) |
| LTS | 2,680 (2,680) | 2,703 (2,703) | 2,567 (2,567) | 2,509 (2,509) | 2,376 (2,376) | 2,243 (2,243) | 2,196 (2,196) | 1,690 (1,690) | 1,456 (1,456) | 607 (607) |
| OPT | 2,680 (2,680) | 2,703 (2,703) | 2,567 (2,567) | 2,471 (2,471) | 2,378 (2,378) | 2,292 (2,292) | 2,275 (2,275) | 1,929 (1,929) | 1,900 (1,900) | 1,249 (1,249) |
| LTSOPT | 2,680 (2,680) | 2,703 (2,703) | 2,567 (2,567) | 2,509 (2,509) | 2,376 (2,376) | 2,243 (2,243) | 2,196 (2,196) | 1,690 (1,690) | 1,456 (1,456) | 607 (607) |

**RD_ENERGY**

| scenario | 2024 | 2025 | 2026 | 2027 | 2028 | 2029 | 2030 | 2035 | 2041 | 2050 |
|---|---|---|---|---|---|---|---|---|---|---|
| BAU | 6,946 (6,946) | 6,223 (6,223) | 6,057 (6,057) | 5,949 (5,949) | 5,743 (5,743) | 5,544 (5,544) | 5,295 (5,295) | 3,953 (3,953) | 2,806 (2,806) | 1,211 (1,211) |
| NDC | 6,946 (6,946) | 6,223 (6,223) | 6,057 (6,057) | 6,285 (6,285) | 5,979 (5,979) | 5,657 (5,657) | 5,344 (5,344) | 3,912 (3,912) | 2,565 (2,565) | 1,071 (1,071) |
| LTS | 6,946 (6,946) | 6,223 (6,223) | 6,057 (6,057) | 6,281 (6,281) | 5,980 (5,980) | 5,659 (5,659) | 5,344 (5,344) | 3,913 (3,913) | 2,567 (2,567) | 925 (925) |
| OPT | 6,946 (6,946) | 6,223 (6,223) | 6,057 (6,057) | 5,767 (5,767) | 5,435 (5,435) | 5,169 (5,169) | 4,858 (4,858) | 3,490 (3,490) | 2,340 (2,340) | 940 (940) |
| LTSOPT | 6,946 (6,946) | 6,223 (6,223) | 6,057 (6,057) | 6,158 (6,158) | 5,696 (5,696) | 5,322 (5,322) | 4,924 (4,924) | 3,377 (3,377) | 2,215 (2,215) | 881 (881) |

### BAU generation (PJ) and new capacity (GW) by plant group, 2024 to 2027 (LAC_RUN_FIX3 in brackets)


**CR_ENERGY**

| item | 2024 | 2025 | 2026 | 2027 |
|---|---|---|---|---|
| gen_pj_bioenergy | 0.48 (0.48) | 0.48 (0.48) | 0.50 (0.50) | 0.50 (0.50) |
| gen_pj_geothermal | 5.33 (5.33) | 5.62 (5.62) | 5.85 (5.85) | 5.85 (5.85) |
| gen_pj_hydro | 32.28 (32.28) | 33.89 (33.89) | 34.63 (34.63) | 31.69 (31.69) |
| gen_pj_oil products | 4.89 (4.89) | 5.16 (5.16) | 5.30 (5.30) | 5.44 (5.44) |
| gen_pj_solar | 0.45 (0.45) | 0.47 (0.47) | 0.49 (0.49) | 0.81 (0.81) |
| gen_pj_wind | 5.39 (5.39) | 5.68 (5.68) | 5.92 (5.92) | 9.74 (9.74) |
| newcap_gw_bioenergy | 0.004 (0.004) | 0.000 (0.000) | 0.003 (0.003) | 0.000 (0.000) |
| newcap_gw_geothermal | 0.000 (0.000) | 0.006 (0.006) | 0.017 (0.017) | 0.000 (0.000) |
| newcap_gw_hydro | 0.028 (0.028) | 0.000 (0.000) | 0.002 (0.002) | 0.000 (0.000) |
| newcap_gw_oil products | 0.095 (0.095) | 0.027 (0.624) | 0.014 (0.049) | 0.013 (0.019) |
| newcap_gw_solar | 0.030 (0.030) | 0.006 (0.006) | 0.005 (0.005) | 0.075 (0.075) |
| newcap_gw_wind | 0.000 (0.000) | 0.022 (0.022) | 0.018 (0.018) | 0.285 (0.285) |

**ECU_Energy**

| item | 2024 | 2025 | 2026 | 2027 |
|---|---|---|---|---|
| gen_pj_bioenergy | 1.81 (1.81) | 1.85 (1.80) | 1.87 (1.82) | 1.86 (1.81) |
| gen_pj_hydro | 98.56 (98.07) | 96.67 (94.37) | 97.42 (95.14) | 97.95 (95.66) |
| gen_pj_natural gas | 3.02 (3.02) | 6.05 (6.18) | 6.39 (6.53) | 6.45 (6.59) |
| gen_pj_oil products | 23.32 (23.73) | 23.99 (24.42) | 24.16 (24.59) | 24.39 (24.84) |
| gen_pj_solar | 0.48 (0.48) | 0.49 (0.48) | 0.50 (0.48) | 1.44 (1.41) |
| gen_pj_wind | 0.45 (0.45) | 0.46 (0.45) | 0.46 (0.45) | 1.32 (1.29) |
| newcap_gw_bioenergy | 0.000 (0.000) | 0.004 (0.000) | 0.002 (0.000) | 0.000 (0.000) |
| newcap_gw_hydro | 0.227 (0.227) | 0.069 (0.069) | 0.071 (0.071) | 0.071 (0.071) |
| newcap_gw_natural gas | 0.000 (0.000) | 0.000 (0.000) | 0.000 (0.005) | 0.002 (0.002) |
| newcap_gw_oil products | 0.000 (0.000) | 0.003 (0.025) | 0.017 (0.018) | 0.023 (0.024) |
| newcap_gw_solar | 0.016 (0.016) | 0.002 (0.000) | 0.001 (0.000) | 0.164 (0.161) |
| newcap_gw_wind | 0.000 (0.000) | 0.002 (0.000) | 0.001 (0.001) | 0.192 (0.188) |

**GUA_ENERGY**

| item | 2024 | 2025 | 2026 | 2027 |
|---|---|---|---|---|
| gen_pj_bioenergy | 6.73 (6.73) | 7.34 (7.34) | 7.63 (7.63) | 7.88 (7.88) |
| gen_pj_coal and petcoke | 12.10 (12.10) | 13.18 (13.18) | 13.07 (13.07) | 13.46 (13.46) |
| gen_pj_geothermal | 0.97 (0.97) | 1.03 (1.03) | 1.05 (1.05) | 1.08 (1.08) |
| gen_pj_hydro | 19.34 (19.34) | 19.49 (19.49) | 20.51 (20.51) | 19.13 (19.13) |
| gen_pj_natural gas | 0.03 (0.03) | 0.04 (0.04) | 0.53 (0.53) | 0.54 (0.54) |
| gen_pj_oil products | 1.93 (1.93) | 2.10 (2.10) | 2.08 (2.08) | 2.15 (2.15) |
| gen_pj_solar | 0.92 (0.92) | 0.96 (0.96) | 1.00 (1.00) | 1.94 (1.94) |
| gen_pj_wind | 1.52 (1.52) | 1.59 (1.59) | 1.66 (1.66) | 3.21 (3.21) |
| newcap_gw_geothermal | 0.000 (0.000) | 0.000 (0.000) | 0.001 (0.001) | 0.002 (0.002) |
| newcap_gw_natural gas | 0.000 (0.000) | 0.000 (0.000) | 0.044 (0.044) | 0.000 (0.000) |
| newcap_gw_oil products | 0.000 (0.000) | 0.018 (0.018) | 0.000 (0.000) | 0.014 (0.014) |
| newcap_gw_solar | 0.000 (0.000) | 0.004 (0.004) | 0.051 (0.051) | 0.057 (0.057) |
| newcap_gw_wind | 0.000 (0.000) | 0.002 (0.002) | 0.004 (0.004) | 0.103 (0.103) |

**HON_ENERGY**

| item | 2024 | 2025 | 2026 | 2027 |
|---|---|---|---|---|
| gen_pj_bioenergy | 2.49 (2.49) | 2.74 (2.74) | 2.81 (2.81) | 2.81 (2.81) |
| gen_pj_coal and petcoke | 3.14 (3.14) | 3.29 (3.29) | 3.38 (3.38) | 3.45 (3.45) |
| gen_pj_geothermal | 1.10 (1.10) | 1.21 (1.21) | 1.18 (1.18) | 1.18 (1.18) |
| gen_pj_hydro | 13.80 (13.80) | 13.82 (13.82) | 13.20 (13.20) | 13.19 (13.19) |
| gen_pj_oil products | 17.28 (17.28) | 19.09 (19.09) | 20.71 (20.71) | 21.20 (21.20) |
| gen_pj_solar | 4.13 (4.13) | 4.35 (4.35) | 4.47 (4.47) | 5.10 (5.10) |
| gen_pj_wind | 2.40 (2.40) | 2.52 (2.52) | 2.60 (2.60) | 2.98 (2.98) |
| newcap_gw_coal and petcoke | 0.000 (0.000) | 0.005 (0.025) | 0.003 (0.004) | 0.002 (0.003) |
| newcap_gw_geothermal | 0.000 (0.000) | 0.000 (0.000) | 0.004 (0.004) | 0.000 (0.000) |
| newcap_gw_solar | 0.000 (0.000) | 0.000 (0.000) | 0.008 (0.008) | 0.039 (0.039) |
| newcap_gw_wind | 0.000 (0.000) | 0.000 (0.000) | 0.000 (0.000) | 0.019 (0.019) |

**JAM_ENERGY**

| item | 2024 | 2025 | 2026 | 2027 |
|---|---|---|---|---|
| gen_pj_hydro | 0.50 (0.50) | 0.50 (0.50) | 0.50 (0.50) | 0.67 (0.67) |
| gen_pj_natural gas | 9.38 (9.38) | 9.48 (9.48) | 9.58 (9.58) | 9.30 (9.30) |
| gen_pj_oil products | 3.99 (3.99) | 4.06 (4.06) | 4.11 (4.11) | 3.99 (3.99) |
| gen_pj_solar | 0.56 (0.56) | 0.56 (0.56) | 0.56 (0.56) | 0.96 (0.96) |
| gen_pj_wind | 0.99 (0.99) | 0.99 (0.99) | 1.01 (1.01) | 1.01 (1.01) |
| newcap_gw_hydro | 0.000 (0.000) | 0.000 (0.000) | 0.000 (0.000) | 0.013 (0.013) |
| newcap_gw_natural gas | 0.017 (0.017) | 0.007 (0.007) | 0.008 (0.008) | 0.000 (0.000) |
| newcap_gw_oil products | 0.005 (0.005) | 0.107 (0.107) | 0.001 (0.001) | 0.074 (0.074) |
| newcap_gw_solar | 0.000 (0.000) | 0.000 (0.000) | 0.000 (0.000) | 0.100 (0.100) |
| newcap_gw_wind | 0.000 (0.000) | 0.000 (0.000) | 0.001 (0.001) | 0.000 (0.000) |

**JAM_TRANSPORT**

| item | 2024 | 2025 | 2026 | 2027 |
|---|---|---|---|---|

**RD_ENERGY**

| item | 2024 | 2025 | 2026 | 2027 |
|---|---|---|---|---|
| gen_pj_bioenergy | 1.06 (1.06) | 1.09 (1.09) | 1.13 (1.13) | 1.13 (1.13) |
| gen_pj_coal and petcoke | 26.71 (26.71) | 27.62 (27.62) | 28.56 (28.56) | 29.22 (29.22) |
| gen_pj_hydro | 4.19 (4.19) | 4.19 (4.19) | 4.19 (4.19) | 4.18 (4.18) |
| gen_pj_natural gas | 31.09 (31.09) | 32.13 (32.13) | 33.22 (33.22) | 33.99 (33.99) |
| gen_pj_oil products | 19.62 (19.62) | 20.44 (20.44) | 21.28 (21.28) | 21.78 (21.78) |
| gen_pj_solar | 8.24 (8.24) | 8.51 (8.51) | 8.80 (8.80) | 9.80 (9.80) |
| gen_pj_wind | 4.06 (4.06) | 4.20 (4.20) | 4.34 (4.34) | 4.83 (4.83) |
| newcap_gw_bioenergy | 0.000 (0.000) | 0.000 (0.000) | 0.001 (0.001) | 0.000 (0.000) |
| newcap_gw_coal and petcoke | 0.000 (0.000) | 0.037 (0.037) | 0.038 (0.038) | 0.027 (0.027) |
| newcap_gw_natural gas | 0.013 (0.013) | 0.067 (0.067) | 0.070 (0.070) | 0.050 (0.050) |
| newcap_gw_oil products | 0.000 (0.000) | 0.033 (0.033) | 0.039 (0.039) | 0.028 (0.028) |
| newcap_gw_solar | 0.380 (0.380) | 0.014 (0.014) | 0.019 (0.019) | 0.160 (0.160) |
| newcap_gw_wind | 0.008 (0.008) | 0.014 (0.014) | 0.015 (0.015) | 0.050 (0.050) |

### Expected values of step 7

| item | model | expected | solved | LAC_RUN_FIX3 | met | note |
|---|---|---|---|---|---|---|
| BAU new capacity PWRFOI 2025 (GW) | CR_ENERGY | about 0.013 | 0.012555 | 0.150031 | yes |  |
| BAU new capacity PWRDSL 2025 (GW) | CR_ENERGY | about 0.014 | 0.01411 | 0.473824 | yes |  |
| BAU new capacity oil 2025 (GW) | CR_ENERGY | about 0.027, under the record 0.2408 | 0.026665 | 0.623855 | yes |  |
| X12 FAIL rows, every model, scenario and case | all | 0 | 0 | 17 | yes |  |
| BAU output PWRFOI 2025 (PJ) | CR_ENERGY | 3.497 | 3.4974 | 3.4974 | yes |  |
| BAU output PWRDSL 2025 (PJ) | CR_ENERGY | 1.663 | 1.6632 | 1.6632 | yes |  |
| BAU renewable share 2025 | CR_ENERGY | 0.899 | 0.8994 | 0.8994 | yes |  |
| BAU renewable share 2026 | CR_ENERGY | 0.899 | 0.8994 | 0.8994 | yes |  |
| BAU energy emissions, every year, within x6_identity_rel_tol of LAC_RUN_FIX3 | CR_ENERGY | relative change <= 0.005 | 0.0 | 0.0 | yes | no year differs; 2025 10,841.0 kt (before 10,841.0), 2050 16,950.9 kt (before 16,950.9) |
| BAU energy emissions, every year, within x6_identity_rel_tol of LAC_RUN_FIX3 | HON_ENERGY | relative change <= 0.005 | 0.0 | 0.0 | yes | no year differs; 2025 11,526.4 kt (before 11,526.4), 2050 20,001.3 kt (before 20,001.3) |
| BAU objective | CR_ENERGY | below 92,326.39 | 91314.76911 | 92326.38531 | yes |  |
| BAU new capacity PPCOK 2025 (GW) | HON_ENERGY | below 0.0252 | 0.004912 | 0.025232 | yes |  |
| discounted_cost:other:capital 2025, every Ecuador run (largest) | ECU_Energy | at or below 344.1 | 0.0 | 10913.2 | yes | largest in OPT fuel_low; 17 runs |
| BAU total discounted cost 2025 below 2024 | ECU_Energy | 2025 < 2024 (9,699.4) | 7539.47 | 18562.1 | yes |  |
| BAU objective | ECU_Energy | below 156,214.43 | 143790.2989 | 156214.4251 | yes |  |
| BAU new capacity PPHDAMPM 2025 (GW) | ECU_Energy | 0.0685 | 0.0685 | 0.0685 | yes |  |
| BAU energy emissions 2024 to 2025 (percent) | RD_ENERGY | +4.1 | 4.117216 | 4.117216 | yes |  |
| BAU energy emissions 2024 to 2025 (percent) | CR_ENERGY | +2.8 | 2.790446 | 2.790446 | yes |  |
| BAU energy emissions 2024 to 2025 (percent) | GUA_ENERGY | +6.6 | 6.576731 | 6.576731 | yes |  |
| BAU energy emissions 2024 to 2025 (percent) | HON_ENERGY | +3.3 | 3.307222 | 3.307222 | yes |  |
| BAU energy emissions 2024 to 2025 (percent) | JAM_ENERGY | +0.3 | 0.310495 | 0.310495 | yes |  |
| runs OPTIMAL | all | every run | 119 | 119 | yes | 119 runs in results_runs.csv |

### Objectives of the base scenarios (no case)

| model | scenario | status | objective | LAC_RUN_FIX3 | difference |
|---|---|---|---|---|---|
| CR_ENERGY | BAU | OPTIMAL | 91,314.77 | 92,326.39 | -1,011.62 |
| CR_ENERGY | LTS | OPTIMAL | 86,162.20 | 86,986.54 | -824.34 |
| CR_ENERGY | LTSOPT | OPTIMAL | 80,066.34 | 80,890.67 | -824.34 |
| CR_ENERGY | NDC | OPTIMAL | 87,629.21 | 88,494.17 | -864.95 |
| CR_ENERGY | OPT | OPTIMAL | 81,002.85 | 81,827.19 | -824.34 |
| ECU_Energy | BAU | OPTIMAL | 143,790.30 | 156,214.43 | -12,424.13 |
| ECU_Energy | LTS | OPTIMAL | 139,074.15 | 151,309.71 | -12,235.56 |
| ECU_Energy | LTSOPT | OPTIMAL | 136,770.35 | 148,150.54 | -11,380.19 |
| ECU_Energy | NDC | OPTIMAL | 140,301.35 | 152,547.64 | -12,246.28 |
| ECU_Energy | OPT | OPTIMAL | 141,158.78 | 152,538.83 | -11,380.05 |
| GUA_ENERGY | BAU | OPTIMAL | 285,320.24 | 285,320.24 | 0.00 |
| GUA_ENERGY | LTS | OPTIMAL | 277,834.87 | 277,834.87 | 0.00 |
| GUA_ENERGY | LTSOPT | OPTIMAL | 246,820.24 | 246,820.24 | 0.00 |
| GUA_ENERGY | NDC | OPTIMAL | 276,480.65 | 276,480.65 | 0.00 |
| GUA_ENERGY | OPT | OPTIMAL | 249,626.60 | 249,626.60 | 0.00 |
| HON_ENERGY | BAU | OPTIMAL | 47,773.47 | 47,830.34 | -56.87 |
| HON_ENERGY | LTS | OPTIMAL | 48,076.80 | 48,123.57 | -46.77 |
| HON_ENERGY | LTSOPT | OPTIMAL | 46,804.95 | 46,849.81 | -44.86 |
| HON_ENERGY | NDC | OPTIMAL | 48,202.64 | 48,249.46 | -46.82 |
| HON_ENERGY | OPT | OPTIMAL | 46,615.84 | 46,661.98 | -46.14 |
| JAM_ENERGY | BAU | OPTIMAL | 38,067.89 | 38,067.89 | 0.00 |
| JAM_ENERGY | LTS | OPTIMAL | 36,384.64 | 36,384.64 | 0.00 |
| JAM_ENERGY | LTSOPT | OPTIMAL | 35,975.76 | 35,975.76 | 0.00 |
| JAM_ENERGY | NDC | OPTIMAL | 37,120.11 | 37,120.11 | 0.00 |
| JAM_ENERGY | OPT | OPTIMAL | 37,033.04 | 37,033.04 | 0.00 |
| JAM_TRANSPORT | BAU | OPTIMAL | 69,506.68 | 69,506.68 | 0.00 |
| JAM_TRANSPORT | LTS | OPTIMAL | 58,008.57 | 58,008.57 | 0.00 |
| JAM_TRANSPORT | LTSOPT | OPTIMAL | 58,008.57 | 58,008.57 | 0.00 |
| JAM_TRANSPORT | NDC | OPTIMAL | 62,032.63 | 62,032.63 | 0.00 |
| JAM_TRANSPORT | OPT | OPTIMAL | 69,506.68 | 69,506.68 | 0.00 |
| RD_ENERGY | BAU | OPTIMAL | 156,406.88 | 156,406.88 | 0.00 |
| RD_ENERGY | LTS | OPTIMAL | 154,205.25 | 154,205.25 | 0.00 |
| RD_ENERGY | LTSOPT | OPTIMAL | 145,085.75 | 145,085.75 | 0.00 |
| RD_ENERGY | NDC | OPTIMAL | 154,909.62 | 154,909.62 | 0.00 |
| RD_ENERGY | OPT | OPTIMAL | 146,180.77 | 146,180.77 | 0.00 |

### Rule A shares of BAU, 2025 and 2026 (Stage 2 share of this run; LAC_RUN_FIX3 Stage 2 share in brackets), plants with a share of at least 0.005 in either

| country | plant | kind | anchor share (source) | 2025 | 2026 |
|---|---|---|---|---|---|
| CostaRica | PWRBMS | other | 0.0093 (stage0) | 0.0093 (0.0093) | 0.0094 (0.0094) |
| CostaRica | PWRDSL | fossil | 0.0324 (stage0) | 0.0324 (0.0324) | 0.0324 (0.0324) |
| CostaRica | PWRFOI | fossil | 0.0682 (stage0) | 0.0682 (0.0682) | 0.0682 (0.0682) |
| CostaRica | PWRGEO | other | 0.1096 (stage0) | 0.1096 (0.1096) | 0.1111 (0.1111) |
| CostaRica | PWRHYDDAM | hydro | 0.2821 (input) | 0.2845 (0.2845) | 0.2646 (0.2646) |
| CostaRica | PWRHYDROR | hydro | 0.3783 (stage0) | 0.3758 (0.3758) | 0.3926 (0.3926) |
| CostaRica | PWRSPVDTR | other | 0.0074 (stage0) | 0.0074 (0.0074) | 0.0075 (0.0075) |
| CostaRica | PWRWNONS | other | 0.1108 (stage0) | 0.1108 (0.1108) | 0.1123 (0.1123) |
| DominicanRepublic | PPAFOI | fossil | 0.0432 (input) | 0.0432 (0.0432) | 0.0432 (0.0432) |
| DominicanRepublic | PPANGS | fossil | 0.0233 (input) | 0.0233 (0.0233) | 0.0233 (0.0233) |
| DominicanRepublic | PPBIM | other | 0.0078 (stage0) | 0.0078 (0.0078) | 0.0078 (0.0078) |
| DominicanRepublic | PPCCTNGS | fossil | 0.1923 (stage0) | 0.1923 (0.1923) | 0.1923 (0.1923) |
| DominicanRepublic | PPCOA | fossil | 0.2813 (stage0) | 0.2813 (0.2813) | 0.2813 (0.2813) |
| DominicanRepublic | PPDDSL | fossil | 0.0351 (input) | 0.0356 (0.0356) | 0.0361 (0.0361) |
| DominicanRepublic | PPHDAM | hydro | 0.0438 (stage0) | 0.0424 (0.0424) | 0.0410 (0.0410) |
| DominicanRepublic | PPICEFOI | fossil | 0.1226 (stage0) | 0.1226 (0.1226) | 0.1226 (0.1226) |
| DominicanRepublic | PPICEGASFOI | fossil | 0.1117 (stage0) | 0.1117 (0.1117) | 0.1117 (0.1117) |
| DominicanRepublic | PPPVD | other | 0.0303 (stage0) | 0.0303 (0.0303) | 0.0303 (0.0303) |
| DominicanRepublic | PPPVT | other | 0.0565 (stage0) | 0.0565 (0.0565) | 0.0565 (0.0565) |
| DominicanRepublic | PPWNDON | other | 0.0428 (stage0) | 0.0428 (0.0428) | 0.0428 (0.0428) |
| Ecuador | PPCRU | fossil | 0.0322 (stage0) | 0.0333 (0.0333) | 0.0329 (0.0329) |
| Ecuador | PPFOI | fossil | 0.0738 (stage0) | 0.0738 (0.0738) | 0.0738 (0.0738) |
| Ecuador | PPHD | hydro | 0.0172 (input) | 0.0167 (0.0167) | 0.0165 (0.0165) |
| Ecuador | PPHDAMAB | hydro | 0.1419 (stage0) | 0.1373 (0.1373) | 0.1361 (0.1361) |
| Ecuador | PPHDAMAM | hydro | 0.0504 (stage0) | 0.0488 (0.0488) | 0.0484 (0.0484) |
| Ecuador | PPHDAMPM | hydro | 0.0366 (stage0) | 0.0354 (0.0354) | 0.0377 (0.0377) |
| Ecuador | PPHDAMPS | hydro | 0.0052 (stage0) | 0.0050 (0.0050) | 0.0050 (0.0050) |
| Ecuador | PPHRORAB | hydro | 0.1916 (input) | 0.1854 (0.1854) | 0.1846 (0.1846) |
| Ecuador | PPHRORAM | hydro | 0.0639 (stage0) | 0.0618 (0.0618) | 0.0613 (0.0613) |
| Ecuador | PPHRORAS | hydro | 0.0191 (stage0) | 0.0185 (0.0185) | 0.0193 (0.0193) |
| Ecuador | PPHRORPM | hydro | 0.0893 (stage0) | 0.0864 (0.0864) | 0.0857 (0.0857) |
| Ecuador | PPHRORPS | hydro | 0.1074 (stage0) | 0.1040 (0.1040) | 0.1031 (0.1031) |
| Ecuador | PPIBIM | other | 0.0143 (input) | 0.0143 (0.0143) | 0.0143 (0.0143) |
| Ecuador | PPIHD | hydro | 0.0485 (input) | 0.0469 (0.0469) | 0.0469 (0.0469) |
| Ecuador | PPILPG | fossil | 0.0100 (input) | 0.0103 (0.0103) | 0.0102 (0.0102) |
| Ecuador | PPNGS | fossil | 0.0155 (stage0) | 0.0161 (0.0161) | 0.0160 (0.0160) |
| Ecuador | PPRDSL | fossil | 0.0591 (stage0) | 0.0591 (0.0591) | 0.0591 (0.0591) |
| Ecuador | PPRNGS | fossil | 0.0083 (stage0) | 0.0306 (0.0306) | 0.0329 (0.0329) |
| Guatemala | PPBIM | other | 0.1527 (stage0) | 0.1527 (0.1527) | 0.1527 (0.1527) |
| Guatemala | PPCOA | fossil | 0.2778 (stage0) | 0.2911 (0.2911) | 0.2778 (0.2778) |
| Guatemala | PPFOI | fossil | 0.0437 (stage0) | 0.0458 (0.0458) | 0.0437 (0.0437) |
| Guatemala | PPGEO | other | 0.0223 (stage0) | 0.0223 (0.0223) | 0.0223 (0.0223) |
| Guatemala | PPHDAM | hydro | 0.4158 (input) | 0.4003 (0.4003) | 0.4078 (0.4078) |
| Guatemala | PPHROR | hydro | 0.0285 (input) | 0.0282 (0.0282) | 0.0260 (0.0260) |
| Guatemala | PPNGS | fossil | 0.0007 (stage0) | 0.0010 (0.0010) | 0.0112 (0.0112) |
| Guatemala | PPPVT | other | 0.0167 (stage0) | 0.0167 (0.0167) | 0.0167 (0.0167) |
| Guatemala | PPWNDON | other | 0.0350 (stage0) | 0.0350 (0.0350) | 0.0350 (0.0350) |
| Honduras | PPBIM | other | 0.0561 (stage0) | 0.0561 (0.0561) | 0.0561 (0.0561) |
| Honduras | PPCOK | fossil | 0.0708 (stage0) | 0.0708 (0.0708) | 0.0708 (0.0708) |
| Honduras | PPFOI | fossil | 0.3679 (stage0) | 0.3810 (0.3810) | 0.3992 (0.3992) |
| Honduras | PPGEO | other | 0.0248 (stage0) | 0.0248 (0.0248) | 0.0248 (0.0248) |
| Honduras | PPGTGLP | fossil | 0.0099 (stage0) | 0.0103 (0.0103) | 0.0108 (0.0108) |
| Honduras | PPHDAM | hydro | 0.1751 (stage0) | 0.1666 (0.1666) | 0.1616 (0.1616) |
| Honduras | PPHROR | hydro | 0.1362 (stage0) | 0.1297 (0.1297) | 0.1135 (0.1135) |
| Honduras | PPICEDSL | fossil | 0.0116 (stage0) | 0.0130 (0.0130) | 0.0153 (0.0153) |
| Honduras | PPPVD | other | 0.0089 (stage0) | 0.0089 (0.0089) | 0.0089 (0.0089) |
| Honduras | PPPVT | other | 0.0843 (stage0) | 0.0843 (0.0843) | 0.0843 (0.0843) |
| Honduras | PPWNDON | other | 0.0541 (stage0) | 0.0541 (0.0541) | 0.0541 (0.0541) |
| Jamaica | PPDSL | fossil | 0.0126 (stage0) | 0.0126 (0.0126) | 0.0126 (0.0126) |
| Jamaica | PPFOI | fossil | 0.2481 (input) | 0.2481 (0.2481) | 0.2481 (0.2481) |
| Jamaica | PPHDAM | hydro | 0.0323 (stage0) | 0.0319 (0.0319) | 0.0316 (0.0316) |
| Jamaica | PPNGS | fossil | 0.6081 (stage0) | 0.6081 (0.6081) | 0.6081 (0.6081) |
| Jamaica | PPPVT | other | 0.0355 (stage0) | 0.0356 (0.0356) | 0.0357 (0.0357) |
| Jamaica | PPWNDON | other | 0.0635 (stage0) | 0.0637 (0.0637) | 0.0639 (0.0639) |

### Results point: rows by check, class and model

| check | class | model | rows |
|---|---|---|---|
| X1 | WARN | CR_ENERGY | 86 |
| X1 | WARN | ECU_Energy | 92 |
| X1 | WARN | GUA_ENERGY | 190 |
| X1 | WARN | HON_ENERGY | 68 |
| X1 | WARN | JAM_ENERGY | 49 |
| X1 | WARN | RD_ENERGY | 134 |
| X12 | WARN | CR_ENERGY | 1 |
| X12 | WARN | GUA_ENERGY | 17 |
| X3 | WARN | CR_ENERGY | 16 |
| X8 | WARN | CR_ENERGY | 2 |
