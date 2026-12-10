# REPORT LAC_RUN_FIX3 20261208T035915Z

Branch `job/lac-run`, draft pull request #32 (stays a draft). Brief: `BRIEF_LAC_RUN_FIX3.md` in this folder.

## Outcome in short

- Rule A is in place for BAU 2025 and 2026 (and so for every scenario through `scenario_start_year`). Most of the jumps
  of LAC_RUN_FIX2 are gone. Dominican energy emissions rise 4.1 percent from 2024 to 2025 (17.2 in LAC_RUN_FIX2), and
  no BAU plant group in Ecuador, Jamaica, the Dominican Republic, Guatemala or Honduras builds more in 2025 or 2026 than
  its record year. Ecuador hydro builds 0.139 GW in 2025 plus 2026 (2.691 before); Jamaica oil 0.108 GW (0.450).
- Every solve is OPTIMAL: 190 solves in all (35 compile B1, 18 Stage 0, 36 Stage 3 over two passes, 101 Stage 4).
- The suite has 0 FAIL at b1, at final and at final `--stage4`. The results point has **17 FAIL, all X12, all one
  cause**: Costa Rica builds 0.624 GW of oil plants in 2025 against a record year of 0.2408 GW, in BAU and in every
  scenario and case that equals BAU through 2026. This is the second X12 failure after the one rule fix the brief
  allows, so it is reported here and not patched (GAPS, "Known-limitation candidates").
- 16 of the 17 expected values of step 7 are met. The miss is the Costa Rica BAU renewable share of 2025: 0.899
  against about 0.86 (GAPS).
- Dominican two-solver test on the final BAU FINAL file: GLPK 156,406.7289, CPLEX 156,406.8756, relative difference
  9.38e-7, gate 1e-6 passed. `rd_two_solver_after.csv` covers 264 label-years, 0 fail, largest difference 0.2 kt.

## Commits

1. LAC_RUN_FIX3: rule A for 2025 and 2026, dry factor rule, check X12, stage3_test start years, tests
2. LAC_RUN_FIX3: PIPELINE_WORKFLOW.md for rule A, check X12 and the dry factor rule
3. LAC_RUN_FIX3: stage outputs of the rerun
4. LAC_RUN_FIX3: job folder

## Step 1. Why the 2025 split did not follow 2024 (`join_cause.csv`)

`join_cause.csv` covers 26 plants: the 19 plants of brief section 3 plus 7 more that moved by more than 25 percent and
0.3 PJ from 2024 to 2025 in LAC_RUN_FIX2. Counts by the rule that set 2025:

| rule that set 2025 in LAC_RUN_FIX2 | plants |
|---|---|
| normal share of the plant group, split by the anchor shares of the group (`normal_hydrology.normal_shares`, Stage 1 plateau years), then the plant need factor (Stage 2) and the Stage 3 band | 22 |
| normal hydro freeze: normal capacity factor times the capacity in service, per plant (`normal_hydrology.hydro_freeze_pj`) | 4 |

Where the 2025 value sat in the LAC_RUN_FIX2 solve: 14 at their Stage 3 lower limit, 11 at their upper limit, 1 between.

There were two causes, both upstream of the solver:

- **Group level (J1).** Every non-hydro group took its 2015 to 2024 mean share of non-hydro generation, so a group that
  grew or shrank inside the window went back to its old level.
- **Plant level (J2).** Within a group, the plants were split by the Stage 1 anchor shares read from column E of
  `STAGE0_RECOMMENDED_SHARES.csv` (`Share_E_Proportional_Pct`). Column E is max(lower-limit share A, full-potential
  share B), rescaled to 100. A plant that the inputs do not pin in 2024 (lower limit near 0) therefore gets its
  potential share B rather than its 2024 output. The rescaling also gives pinned plants slightly different shares than
  the solve.

Plants of section 3 (PJ, solved 2024 and 2025 in LAC_RUN_FIX2, then 2025 in this run, BAU):

| model | plant | 2024 | 2025 fix2 | 2025 now | cause of the fix2 value |
|---|---|---|---|---|---|
| RD_ENERGY | PPDFOI | 0.17 | 6.25 | 0.25 | column E: max(A 0.18, B 6.19) percent, potential share of an unpinned plant |
| RD_ENERGY | PPADSL | 0.02 | 1.61 | 0.04 | column E: max(A 0.02, B 1.6) percent |
| RD_ENERGY | PPPVT | 5.36 | 1.45 | 5.54 | normal share of solar (2015 to 2024 mean) |
| RD_ENERGY | PPPVD | 2.87 | 0.78 | 2.97 | normal share of solar |
| ECU_Energy | PPRNGS | 1.05 | 4.45 | 4.05 | column E: max(A 0.75, B 3.37) percent; in this run it is the fossil plant with room for the fill (below) |
| ECU_Energy | PPBGS | 0.00 | 0.80 | 0.00 | column E: max(A 0, B 2.19) percent |
| ECU_Energy | PPBIM | 0.00 | 0.34 | 0.00 | column E: max(A 0, B 0.93) percent |
| ECU_Energy | PPHD | 2.19 | 10.77 | 2.11 | hydro freeze per plant: capacity in service times normal factor |
| ECU_Energy | PPPVD | 0.46 | 0.13 | 0.46 | normal share of solar |
| ECU_Energy | PPIBIM | 1.81 | 0.49 | 1.80 | normal share of bioenergy |
| HON_ENERGY | PPBIM | 2.49 | 3.58 | 2.74 | normal share of bioenergy |
| HON_ENERGY | PPWNDON | 2.40 | 3.41 | 2.52 | normal share of wind |
| JAM_ENERGY | PPNGS | 9.38 | 5.63 | 9.48 | normal share of natural gas; column E max(A 60.81, B 59.36) |
| JAM_ENERGY | PPFOI | 3.99 | 7.24 | 3.87 | normal share of oil |
| JAM_ENERGY | PPDSL | 0.03 | 1.09 | 0.20 | column E: max(A 0.23, B 3.73) percent |
| CR_ENERGY | PWRWNONS | 5.39 | 8.85 | 5.68 | normal share of wind |
| CR_ENERGY | PWRGEO | 5.33 | 8.82 | 5.62 | normal share of geothermal |
| CR_ENERGY | PWRFOI | 3.31 | 0.97 | 3.50 | normal share of oil |
| CR_ENERGY | PWRDSL | 1.69 | 0.46 | 1.66 | normal share of oil |

In this run, one BAU plant still moves by more than 25 percent and 0.3 PJ from 2024 to 2025 (26 in LAC_RUN_FIX2):
Ecuador PPRNGS, 1.05 to 4.05 PJ. In 2025, Ecuador hydro goes down to its normal output. The other Ecuador fossil plants
cannot produce more than their capacity in service gives, so the capacity cap of the rule sends the fill to the one
fossil plant with room, PPRNGS (output potential 4.30 PJ). Its 2024 anchor is the Stage 0 output; the FINAL solve put it
lower (1.05 PJ). X12 passes because its fossil test reads the fossil plants together (GAPS).

## Source of the anchor shares

Each plant's output in `anchor_year` 2024 comes from one of two places:

- the `TotalTechnologyAnnualActivityLowerLimit` of `B1_Output_Params/<BAU>`, where the same folder gives an upper
  limit within `lower_to_upper_factor` (1.05) of it ("input" in `rule_a_shares.csv`);
- otherwise the `Gen_PJ` of the Stage 0 BAU solve of the same run (`_STAGE0_OUTPUT/STAGE0_SHARES.csv`, "stage0").

The shares are the plant outputs over their sum. `history_years_check.csv` shows that Stages 1 and 2 leave every year
up to 2024 unchanged against LAC_RUN_FIX2 (0 differing cells).

## Rows of `join_rule_overrides.csv`

| country | plant | year | rule | value (share) | rule A value | source |
|---|---|---|---|---|---|---|
| Guatemala | PPHDAM | 2025 | kept correction row (Stage 2) | 0.40034 | 0.417282 | STAGE2_OVERWRITES_Guatemala.csv: AMM Generacion Mensual por Planta 2025, sheet Energia, row 8 PLANTAS HIDROELECTRICAS |
| Guatemala | PPHROR | 2025 | kept correction row (Stage 2) | 0.028206 | 0.026725 | same |

The hydro difference of these two rows goes to the Guatemala fossil plants (`normal_hydrology.rule_a_fixed`). The
policy rows of 2025 and 2026 do not reach a FINAL file, because the start year rule writes BAU there (GAPS).

## Dry factors used (`dry_factor_check.csv`)

| model | operator years | operator factor | Ember factor | factor used | record used |
|---|---|---|---|---|---|
| CR_ENERGY | 16 | 0.8899 | 0.7834 | 0.8899 | operator |
| RD_ENERGY | 25 | 0.6629 | 0.5535 | 0.6629 | operator |
| ECU_Energy | 25 | 0.8138 | 0.8415 | 0.8138 | operator |
| GUA_ENERGY | 11 | 0.7842 | 0.7070 | 0.7842 | operator |
| HON_ENERGY | 5 | 0.8455 | 0.6765 | 0.6765 | Ember |
| JAM_ENERGY | 4 | 0.9020 | 0.5276 | 0.5276 | Ember |

Rule: the operator's factor where its record has at least `dry_factor_min_operator_years` (10) years, else the Ember
factor. The median ratio of the dry case hydro lower limit to BAU in the solved files is the factor used, in all six.

## Solves that are not OPTIMAL

None. `solve_log.csv` lists 190 solves (35 compile B1 including JAM_TRANSPORT, 18 Stage 0, 18 Stage 3 FINAL of the
first pass, 18 Stage 3 FINAL after the rule fix, 101 Stage 4). The first-pass FINAL files were replaced by the second
pass. Their results are not in any table except `solve_log.csv`.

## Suite and tests

| point | FAIL | WARN | note |
|---|---|---|---|
| b1 | 0 | 1,020 | `gates_b1` |
| final (Stage 3, after the rule fix) | 0 | 968 | `gates_final_stage3`; first runs stopped on R5 register rows: 66 cells in the first pass, 7 after the rule fix; `register_fix3.py` wrote them |
| final `--stage4` | 0 | 5,703 | `gates_final_stage4` |
| results | 17 | 655 | `gates_results`; all 17 FAIL are X12 Costa Rica oil 2025 |

`gate_counts.csv` gives the counts per check, class and model against the reviewed baseline.

| test file | result |
|---|---|
| `test_gates.py` | 69 PASS, 0 FAIL (66 before, plus 3 X12 tests) |
| `test_stage4.py` | 34 PASS, 0 FAIL (27 before, plus 7 rule A and dry factor tests) |
| `test_ao_safe_save.py` | 5 PASS |
| `test_ao_cost_repair_manager.py` | 4 tests OK |
| `test_solve.py` | 7 PASS |
| `stage3_test.py` (in the chain, after the rule fix) | 11 of 11 PASS (T3 7,749 keys, T4 7,983 keys) |
| `stage1_test_v16.py` | 13 of 13 PASS |
| `stage2_test_v2.py` | hard tests 7 of 7 PASS; soft test T9 (hydro PJ freeze, Guatemala LTS after 2050) fails as in LAC_RUN_FIX2 |
| `gates/models_table.py --check` | exit 0 |
| `git -c core.whitespace=cr-at-eol diff --check` | clean |

## Rows of the results point (X1 to X12)

| check | class | rows | what |
|---|---|---|---|
| X1 | WARN | 619 | 490 group generation steps, 41 new capacity steps, 88 energy emission steps. The emission steps are all in history years except Costa Rica 2027 (+17.1, one case run) and 2036 (-17.3, LTS published step). The Dominican 2025 step of LAC_RUN_FIX2 (+17.2 percent, 17 rows) is gone. |
| X3 | WARN | 16 | Costa Rica 2021, solved history differs between BAU and the other runs by 5 to 10 kt (as in LAC_RUN_FIX2) |
| X8 | WARN | 2 | Costa Rica LTS 2036 and LTSOPT 2027, published steps CR-T090 and CR-T032 |
| X12 | FAIL | 17 | Costa Rica oil engines and turbines, new capacity 2025 0.623855 GW above the record year 0.2408 GW: BAU, NDC, LTS, OPT, LTSOPT and the fuel and dry cases of BAU, NDC, LTS and OPT |
| X12 | WARN | 18 | Guatemala natural gas 2026, 0.0437 GW, a group without a record year (17 runs); Costa Rica LTSOPT 2027, energy emissions change by more than 0.15 from 2026 (published step CR-T032) |
| X2, X4 to X7, X9 to X11 | none | 0 | pass |

In LAC_RUN_FIX2 the results point had X1 757 WARN and X3 16 WARN. X12 did not exist.

Checks of step 7, last item:

- every solve OPTIMAL;
- no backstop (X11 empty);
- every scenario equals BAU through 2026 within X6 (X6 empty);
- NDC and LTS never above BAU (X7 empty);
- LTSOPT at or below LTS, and OPT at or below BAU, in energy emissions in every year: 0 exceptions in
  `results_summary.csv`;
- in objective, see the objectives table below;
- `ltsopt_limits_check.csv`: 197 rows "equal, rounded up", 1 row without an energy cap label;
- `base_feasibility_check.csv`: every row met.

## Seconds per stage (`stage_seconds.csv`)

| stage | seconds |
|---|---|
| compile A2 and B1, six energy models | 1,516 |
| compile A2 and B1, JAM_TRANSPORT | 84 |
| Stage 0 | 2,261 |
| Stages 1 and 2 | 23 |
| Stage 3 BAU FINAL, first pass (replaced) | 616 |
| Stage 3 NDC and LTS FINAL, first pass (replaced) | 1,325 |
| Stage 3 BAU FINAL | 689 |
| Stage 3 hold (rule 8) | 95 |
| Stage 3 NDC and LTS FINAL | 1,805 |
| Stage 3 results | 282 |
| Stage 4 base, apply and prepare of OPT, LTSOPT and the cases | 718 |
| Stage 4 base-check | 878 |
| Stage 4 solves (101, three at a time) | 4,964 |
| Dominican two-solver test | GLPK 142, CPLEX 187 |

## Tables

The tables below are written by `scripts/report_make.py` from `before_after.csv`, `join_tables.csv`,
`expected_values.csv`, `results_runs.csv` of both runs and `rule_a_shares.csv`. JAM_TRANSPORT has no power plants and
no energy emissions in these tables; only its cost rows are kept. Its results equal LAC_RUN_FIX2. An n/a in a new
capacity row (Honduras hydro and bioenergy) means the run builds nothing of that group in any year: the solver output
holds no NewCapacity row for it, so `results_summary.csv` has no column. The value is 0.
