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

### Energy emissions (kt CO2 eq), this run (LAC_RUN_FIX2 in brackets)

**CR_ENERGY**

| scenario | 2024 | 2025 | 2026 | 2027 | 2028 | 2029 | 2030 | 2035 | 2041 | 2050 |
|---|---|---|---|---|---|---|---|---|---|---|
| BAU | 10,547 (10,599) | 10,841 (9,036) | 11,071 (9,254) | 11,253 (9,389) | 11,447 (9,529) | 11,633 (9,665) | 11,814 (9,796) | 12,771 (10,535) | 14,262 (11,812) | 16,951 (13,962) |
| NDC | 10,547 (10,599) | 10,841 (9,036) | 11,071 (9,254) | 9,548 (9,057) | 9,561 (9,054) | 9,567 (9,045) | 9,567 (9,031) | 9,735 (9,133) | 10,877 (10,210) | 12,831 (12,007) |
| LTS | 10,547 (10,599) | 10,841 (9,036) | 11,071 (9,254) | 9,548 (9,057) | 9,562 (9,054) | 9,567 (9,046) | 9,568 (9,031) | 9,735 (9,133) | 7,563 (7,633) | 6,408 (6,478) |
| OPT | 10,547 (10,599) | 10,841 (9,036) | 11,071 (9,254) | 10,683 (8,948) | 10,308 (8,654) | 9,929 (8,369) | 9,550 (8,089) | 7,816 (6,963) | 5,317 (5,387) | 3,260 (3,340) |
| LTSOPT | 10,547 (10,599) | 10,841 (9,036) | 11,071 (9,254) | 9,188 (8,734) | 8,838 (8,407) | 8,512 (8,108) | 8,182 (7,807) | 6,862 (6,663) | 4,951 (5,021) | 2,928 (2,998) |

**ECU_Energy**

| scenario | 2024 | 2025 | 2026 | 2027 | 2028 | 2029 | 2030 | 2035 | 2041 | 2050 |
|---|---|---|---|---|---|---|---|---|---|---|
| BAU | 30,736 (30,888) | 33,651 (33,638) | 31,074 (31,194) | 31,376 (31,500) | 30,893 (31,024) | 32,470 (32,604) | 32,735 (32,874) | 37,689 (37,855) | 42,436 (42,611) | 49,213 (49,412) |
| NDC | 30,736 (30,888) | 33,651 (33,638) | 31,074 (31,194) | 30,603 (30,596) | 29,653 (29,648) | 30,561 (30,552) | 30,165 (30,154) | 31,086 (31,081) | 35,491 (35,476) | 41,859 (41,822) |
| LTS | 30,736 (30,888) | 33,651 (33,638) | 31,074 (31,194) | 30,603 (30,596) | 29,653 (29,648) | 30,561 (30,552) | 30,165 (30,154) | 31,086 (31,081) | 31,791 (31,778) | 33,362 (33,326) |
| OPT | 30,736 (30,888) | 33,651 (33,638) | 31,074 (31,194) | 30,925 (31,035) | 30,278 (30,386) | 31,544 (31,644) | 31,488 (31,582) | 35,651 (35,205) | 39,939 (39,704) | 47,646 (47,646) |
| LTSOPT | 30,736 (30,888) | 33,651 (33,638) | 31,074 (31,194) | 30,190 (30,184) | 29,061 (29,057) | 29,800 (29,793) | 29,280 (29,270) | 29,864 (29,551) | 30,434 (30,593) | 31,434 (33,326) |

**GUA_ENERGY**

| scenario | 2024 | 2025 | 2026 | 2027 | 2028 | 2029 | 2030 | 2035 | 2041 | 2050 |
|---|---|---|---|---|---|---|---|---|---|---|
| BAU | 21,727 (21,727) | 23,156 (23,500) | 24,384 (24,942) | 25,792 (26,366) | 27,175 (27,766) | 28,573 (29,182) | 28,137 (28,935) | 36,896 (37,466) | 47,629 (48,517) | 67,044 (68,195) |
| NDC | 21,727 (21,727) | 23,156 (23,500) | 23,828 (24,386) | 24,978 (25,564) | 26,136 (26,760) | 27,290 (27,707) | 27,122 (27,480) | 30,504 (30,504) | 37,079 (37,079) | 52,698 (52,698) |
| LTS | 21,727 (21,727) | 23,156 (23,500) | 23,828 (24,386) | 24,835 (25,421) | 25,819 (26,444) | 26,769 (27,186) | 26,367 (26,725) | 30,525 (30,525) | 34,278 (34,278) | 43,663 (43,663) |
| OPT | 21,727 (21,727) | 23,156 (23,500) | 24,384 (24,942) | 24,701 (25,238) | 24,986 (25,499) | 25,168 (25,656) | 24,240 (24,818) | 26,456 (26,659) | 28,601 (28,551) | 41,682 (41,682) |
| LTSOPT | 21,727 (21,727) | 23,156 (23,500) | 23,828 (24,386) | 23,910 (24,457) | 23,993 (24,534) | 23,896 (24,230) | 22,923 (23,194) | 22,735 (22,735) | 24,788 (24,789) | 34,687 (34,687) |

**HON_ENERGY**

| scenario | 2024 | 2025 | 2026 | 2027 | 2028 | 2029 | 2030 | 2035 | 2041 | 2050 |
|---|---|---|---|---|---|---|---|---|---|---|
| BAU | 11,157 (11,157) | 11,526 (11,198) | 12,019 (11,538) | 12,311 (11,819) | 12,620 (12,114) | 12,940 (12,419) | 13,244 (12,712) | 14,834 (14,239) | 16,828 (16,156) | 20,001 (19,203) |
| NDC | 11,157 (11,157) | 11,526 (11,198) | 12,019 (11,538) | 11,582 (11,568) | 11,462 (11,449) | 11,317 (11,315) | 11,153 (11,152) | 12,466 (12,466) | 14,655 (14,656) | 18,518 (18,520) |
| LTS | 11,157 (11,157) | 11,526 (11,198) | 12,019 (11,538) | 11,582 (11,568) | 11,462 (11,449) | 11,317 (11,315) | 11,153 (11,152) | 12,465 (12,466) | 14,204 (14,205) | 17,129 (17,131) |
| OPT | 11,157 (11,157) | 11,526 (11,198) | 12,019 (11,538) | 11,969 (11,524) | 11,849 (11,423) | 11,785 (11,387) | 11,703 (11,337) | 11,041 (10,856) | 9,661 (9,824) | 10,340 (10,531) |
| LTSOPT | 11,157 (11,157) | 11,526 (11,198) | 12,019 (11,538) | 11,331 (11,385) | 11,008 (11,135) | 10,732 (10,850) | 10,417 (10,453) | 10,304 (10,446) | 9,702 (9,951) | 10,947 (11,213) |

**JAM_ENERGY**

| scenario | 2024 | 2025 | 2026 | 2027 | 2028 | 2029 | 2030 | 2035 | 2041 | 2050 |
|---|---|---|---|---|---|---|---|---|---|---|
| BAU | 5,346 (5,352) | 5,363 (5,611) | 5,538 (5,790) | 5,623 (5,820) | 5,485 (5,665) | 5,542 (5,722) | 5,622 (5,804) | 6,048 (6,242) | 6,629 (6,887) | 7,584 (7,849) |
| NDC | 5,346 (5,352) | 5,363 (5,611) | 5,538 (5,790) | 5,497 (5,497) | 5,274 (5,274) | 5,059 (5,059) | 4,827 (4,827) | 4,523 (4,523) | 4,834 (4,834) | 5,755 (5,755) |
| LTS | 5,346 (5,352) | 5,363 (5,611) | 5,538 (5,790) | 5,497 (5,497) | 5,274 (5,274) | 5,059 (5,059) | 4,827 (4,827) | 4,523 (4,523) | 3,181 (3,181) | 1,916 (1,916) |
| OPT | 5,346 (5,352) | 5,363 (5,611) | 5,538 (5,790) | 5,493 (5,677) | 5,355 (5,519) | 5,190 (5,345) | 5,145 (5,278) | 4,893 (4,971) | 4,570 (4,570) | 5,467 (5,467) |
| LTSOPT | 5,346 (5,352) | 5,363 (5,611) | 5,538 (5,790) | 5,369 (5,369) | 5,045 (5,045) | 4,761 (4,761) | 4,490 (4,490) | 3,904 (3,904) | 2,853 (2,853) | 1,916 (1,916) |

**RD_ENERGY**

| scenario | 2024 | 2025 | 2026 | 2027 | 2028 | 2029 | 2030 | 2035 | 2041 | 2050 |
|---|---|---|---|---|---|---|---|---|---|---|
| BAU | 25,522 (25,523) | 26,573 (29,906) | 27,620 (31,019) | 28,427 (31,907) | 29,255 (32,815) | 30,079 (33,720) | 30,920 (34,644) | 35,178 (39,377) | 40,399 (45,247) | 48,530 (54,543) |
| NDC | 25,522 (25,523) | 26,573 (29,906) | 27,620 (31,019) | 27,852 (30,936) | 28,321 (31,109) | 28,777 (31,248) | 29,232 (31,365) | 32,977 (36,176) | 37,672 (42,667) | 45,199 (51,324) |
| LTS | 25,522 (25,523) | 26,573 (29,906) | 27,620 (31,019) | 27,856 (30,940) | 28,324 (31,112) | 28,777 (31,249) | 29,232 (31,365) | 32,977 (36,176) | 37,100 (42,249) | 43,001 (49,713) |
| OPT | 25,522 (25,523) | 26,573 (29,906) | 27,620 (31,019) | 27,843 (30,330) | 28,102 (30,883) | 28,353 (31,142) | 28,615 (31,239) | 29,884 (31,624) | 30,698 (30,757) | 42,509 (42,321) |
| LTSOPT | 25,522 (25,523) | 26,573 (29,906) | 27,620 (31,019) | 27,395 (29,556) | 27,394 (29,270) | 27,395 (29,664) | 27,416 (29,399) | 28,108 (29,618) | 27,969 (27,938) | 34,941 (34,476) |

### Renewable share, this run (LAC_RUN_FIX2 in brackets)

**CR_ENERGY**

| scenario | 2024 | 2025 | 2026 | 2027 | 2028 | 2029 | 2030 | 2035 | 2041 | 2050 |
|---|---|---|---|---|---|---|---|---|---|---|
| BAU | 0.900 (0.897) | 0.899 (0.972) | 0.899 (0.971) | 0.899 (0.971) | 0.899 (0.971) | 0.899 (0.971) | 0.899 (0.971) | 0.899 (0.971) | 0.899 (0.971) | 0.899 (0.971) |
| NDC | 0.900 (0.897) | 0.899 (0.972) | 0.899 (0.971) | 0.950 (0.971) | 0.950 (0.971) | 0.950 (0.971) | 0.950 (0.971) | 0.950 (0.971) | 0.950 (0.971) | 0.950 (0.971) |
| LTS | 0.900 (0.897) | 0.899 (0.972) | 0.899 (0.971) | 0.950 (0.971) | 0.950 (0.971) | 0.950 (0.971) | 0.950 (0.971) | 0.950 (0.971) | 1.000 (1.000) | 1.000 (1.000) |
| OPT | 0.900 (0.897) | 0.899 (0.972) | 0.899 (0.971) | 0.907 (0.973) | 0.915 (0.975) | 0.923 (0.978) | 0.930 (0.980) | 0.964 (0.990) | 1.000 (1.000) | 1.000 (1.000) |
| LTSOPT | 0.900 (0.897) | 0.899 (0.972) | 0.899 (0.971) | 0.954 (0.973) | 0.958 (0.975) | 0.961 (0.977) | 0.965 (0.979) | 0.981 (0.989) | 1.000 (1.000) | 1.000 (1.000) |

**ECU_Energy**

| scenario | 2024 | 2025 | 2026 | 2027 | 2028 | 2029 | 2030 | 2035 | 2041 | 2050 |
|---|---|---|---|---|---|---|---|---|---|---|
| BAU | 0.790 (0.780) | 0.760 (0.755) | 0.759 (0.748) | 0.761 (0.750) | 0.764 (0.752) | 0.766 (0.755) | 0.768 (0.757) | 0.780 (0.769) | 0.792 (0.783) | 0.810 (0.802) |
| NDC | 0.790 (0.780) | 0.760 (0.755) | 0.759 (0.748) | 0.780 (0.777) | 0.801 (0.799) | 0.822 (0.820) | 0.843 (0.842) | 0.886 (0.886) | 0.886 (0.886) | 0.886 (0.887) |
| LTS | 0.790 (0.780) | 0.760 (0.755) | 0.759 (0.748) | 0.780 (0.777) | 0.801 (0.799) | 0.822 (0.820) | 0.843 (0.842) | 0.886 (0.886) | 0.886 (0.886) | 0.886 (0.887) |
| OPT | 0.790 (0.780) | 0.760 (0.755) | 0.759 (0.748) | 0.788 (0.777) | 0.804 (0.795) | 0.803 (0.808) | 0.803 (0.800) | 0.804 (0.819) | 0.832 (0.842) | 0.822 (0.821) |
| LTSOPT | 0.790 (0.780) | 0.760 (0.755) | 0.759 (0.748) | 0.804 (0.801) | 0.836 (0.834) | 0.850 (0.849) | 0.857 (0.863) | 0.858 (0.883) | 0.869 (0.863) | 0.889 (0.834) |

**GUA_ENERGY**

| scenario | 2024 | 2025 | 2026 | 2027 | 2028 | 2029 | 2030 | 2035 | 2041 | 2050 |
|---|---|---|---|---|---|---|---|---|---|---|
| BAU | 0.677 (0.677) | 0.665 (0.635) | 0.670 (0.635) | 0.673 (0.639) | 0.677 (0.643) | 0.680 (0.646) | 0.703 (0.660) | 0.652 (0.626) | 0.611 (0.578) | 0.655 (0.624) |
| NDC | 0.677 (0.677) | 0.665 (0.635) | 0.670 (0.635) | 0.673 (0.639) | 0.676 (0.642) | 0.679 (0.658) | 0.702 (0.683) | 0.796 (0.796) | 0.801 (0.801) | 0.801 (0.801) |
| LTS | 0.677 (0.677) | 0.665 (0.635) | 0.670 (0.635) | 0.673 (0.639) | 0.676 (0.642) | 0.679 (0.658) | 0.702 (0.683) | 0.796 (0.796) | 0.801 (0.801) | 0.801 (0.801) |
| OPT | 0.677 (0.677) | 0.665 (0.635) | 0.670 (0.635) | 0.752 (0.726) | 0.786 (0.764) | 0.809 (0.788) | 0.829 (0.809) | 0.883 (0.879) | 0.938 (0.941) | 0.951 (0.951) |
| LTSOPT | 0.677 (0.677) | 0.665 (0.635) | 0.670 (0.635) | 0.742 (0.715) | 0.775 (0.752) | 0.791 (0.781) | 0.820 (0.808) | 0.925 (0.925) | 0.975 (0.975) | 0.977 (0.977) |

**HON_ENERGY**

| scenario | 2024 | 2025 | 2026 | 2027 | 2028 | 2029 | 2030 | 2035 | 2041 | 2050 |
|---|---|---|---|---|---|---|---|---|---|---|
| BAU | 0.539 (0.539) | 0.524 (0.566) | 0.502 (0.560) | 0.506 (0.564) | 0.511 (0.569) | 0.517 (0.575) | 0.522 (0.579) | 0.545 (0.599) | 0.571 (0.622) | 0.607 (0.653) |
| NDC | 0.539 (0.539) | 0.524 (0.566) | 0.502 (0.560) | 0.595 (0.597) | 0.629 (0.631) | 0.664 (0.665) | 0.698 (0.698) | 0.698 (0.698) | 0.697 (0.697) | 0.697 (0.697) |
| LTS | 0.539 (0.539) | 0.524 (0.566) | 0.502 (0.560) | 0.595 (0.597) | 0.629 (0.631) | 0.664 (0.665) | 0.698 (0.698) | 0.698 (0.698) | 0.697 (0.697) | 0.697 (0.697) |
| OPT | 0.539 (0.539) | 0.524 (0.566) | 0.502 (0.560) | 0.539 (0.592) | 0.581 (0.630) | 0.615 (0.659) | 0.647 (0.687) | 0.799 (0.818) | 0.952 (0.941) | 0.973 (0.959) |
| LTSOPT | 0.539 (0.539) | 0.524 (0.566) | 0.502 (0.560) | 0.620 (0.616) | 0.672 (0.663) | 0.717 (0.710) | 0.759 (0.755) | 0.848 (0.842) | 0.957 (0.951) | 0.973 (0.972) |

**JAM_ENERGY**

| scenario | 2024 | 2025 | 2026 | 2027 | 2028 | 2029 | 2030 | 2035 | 2041 | 2050 |
|---|---|---|---|---|---|---|---|---|---|---|
| BAU | 0.133 (0.131) | 0.131 (0.105) | 0.131 (0.105) | 0.166 (0.159) | 0.251 (0.244) | 0.260 (0.253) | 0.258 (0.251) | 0.246 (0.240) | 0.253 (0.230) | 0.317 (0.296) |
| NDC | 0.133 (0.131) | 0.131 (0.105) | 0.131 (0.105) | 0.201 (0.201) | 0.301 (0.301) | 0.400 (0.400) | 0.500 (0.500) | 0.631 (0.631) | 0.631 (0.631) | 0.630 (0.630) |
| LTS | 0.133 (0.131) | 0.131 (0.105) | 0.131 (0.105) | 0.201 (0.201) | 0.301 (0.301) | 0.400 (0.400) | 0.500 (0.500) | 0.631 (0.631) | 0.910 (0.910) | 1.000 (1.000) |
| OPT | 0.133 (0.131) | 0.131 (0.105) | 0.131 (0.105) | 0.221 (0.214) | 0.313 (0.305) | 0.407 (0.398) | 0.455 (0.450) | 0.698 (0.696) | 1.000 (1.000) | 1.000 (1.000) |
| LTSOPT | 0.133 (0.131) | 0.131 (0.105) | 0.131 (0.105) | 0.253 (0.253) | 0.393 (0.393) | 0.520 (0.520) | 0.633 (0.633) | 0.852 (0.852) | 1.000 (1.000) | 1.000 (1.000) |

**RD_ENERGY**

| scenario | 2024 | 2025 | 2026 | 2027 | 2028 | 2029 | 2030 | 2035 | 2041 | 2050 |
|---|---|---|---|---|---|---|---|---|---|---|
| BAU | 0.185 (0.185) | 0.183 (0.127) | 0.182 (0.125) | 0.190 (0.134) | 0.198 (0.142) | 0.206 (0.151) | 0.214 (0.159) | 0.253 (0.201) | 0.296 (0.247) | 0.357 (0.312) |
| NDC | 0.185 (0.185) | 0.183 (0.127) | 0.182 (0.125) | 0.194 (0.151) | 0.206 (0.178) | 0.219 (0.205) | 0.231 (0.231) | 0.253 (0.231) | 0.296 (0.247) | 0.357 (0.312) |
| LTS | 0.185 (0.185) | 0.183 (0.127) | 0.182 (0.125) | 0.194 (0.151) | 0.206 (0.178) | 0.219 (0.205) | 0.231 (0.231) | 0.253 (0.231) | 0.296 (0.247) | 0.357 (0.312) |
| OPT | 0.185 (0.185) | 0.183 (0.127) | 0.182 (0.125) | 0.200 (0.197) | 0.215 (0.210) | 0.228 (0.220) | 0.238 (0.229) | 0.265 (0.244) | 0.328 (0.309) | 0.387 (0.388) |
| LTSOPT | 0.185 (0.185) | 0.183 (0.127) | 0.182 (0.125) | 0.207 (0.204) | 0.228 (0.228) | 0.246 (0.249) | 0.262 (0.267) | 0.298 (0.282) | 0.376 (0.362) | 0.466 (0.473) |

### Discounted cost (M US$), this run (LAC_RUN_FIX2 in brackets)

**CR_ENERGY**

| scenario | 2024 | 2025 | 2026 | 2027 | 2028 | 2029 | 2030 | 2035 | 2041 | 2050 |
|---|---|---|---|---|---|---|---|---|---|---|
| BAU | 5,560 (5,579) | 5,427 (5,770) | 4,793 (4,923) | 4,762 (4,338) | 4,262 (4,090) | 4,007 (3,841) | 3,738 (3,582) | 2,736 (2,624) | 2,004 (1,929) | 959 (918) |
| NDC | 5,560 (5,579) | 5,427 (5,770) | 4,793 (4,923) | 5,132 (4,607) | 4,235 (4,189) | 3,933 (3,890) | 3,627 (3,587) | 2,506 (2,478) | 1,780 (1,762) | 830 (821) |
| LTS | 5,560 (5,579) | 5,427 (5,770) | 4,793 (4,923) | 5,132 (4,607) | 4,235 (4,189) | 3,933 (3,890) | 3,627 (3,587) | 2,507 (2,478) | 1,661 (1,662) | 614 (618) |
| OPT | 5,560 (5,579) | 5,427 (5,770) | 4,793 (4,923) | 4,956 (4,561) | 4,351 (4,151) | 4,012 (3,853) | 3,640 (3,528) | 2,284 (2,235) | 1,409 (1,406) | 363 (368) |
| LTSOPT | 5,560 (5,579) | 5,427 (5,770) | 4,793 (4,923) | 5,260 (4,754) | 4,281 (4,220) | 3,930 (3,830) | 3,564 (3,532) | 2,200 (2,187) | 1,370 (1,371) | 352 (357) |

**ECU_Energy**

| scenario | 2024 | 2025 | 2026 | 2027 | 2028 | 2029 | 2030 | 2035 | 2041 | 2050 |
|---|---|---|---|---|---|---|---|---|---|---|
| BAU | 9,690 (9,707) | 18,562 (14,434) | 7,713 (7,922) | 7,529 (7,532) | 6,771 (6,877) | 6,079 (6,179) | 5,522 (5,624) | 3,394 (3,478) | 1,815 (1,861) | 691 (706) |
| NDC | 9,690 (9,707) | 18,562 (14,434) | 7,713 (7,922) | 7,550 (7,703) | 6,832 (6,953) | 6,082 (6,217) | 5,459 (5,642) | 3,060 (3,141) | 1,638 (1,682) | 625 (639) |
| LTS | 9,690 (9,707) | 18,562 (14,434) | 7,713 (7,922) | 7,550 (7,703) | 6,832 (6,953) | 6,082 (6,217) | 5,459 (5,642) | 3,060 (3,141) | 1,542 (1,588) | 545 (559) |
| OPT | 9,690 (9,707) | 18,562 (14,434) | 7,713 (7,922) | 7,405 (7,338) | 6,668 (6,732) | 5,924 (6,036) | 5,354 (5,419) | 3,240 (3,288) | 1,697 (1,732) | 653 (666) |
| LTSOPT | 9,690 (9,707) | 18,562 (14,434) | 7,713 (7,922) | 7,505 (7,605) | 6,705 (6,769) | 5,894 (5,991) | 5,229 (5,381) | 2,955 (3,005) | 1,465 (1,492) | 517 (533) |

**GUA_ENERGY**

| scenario | 2024 | 2025 | 2026 | 2027 | 2028 | 2029 | 2030 | 2035 | 2041 | 2050 |
|---|---|---|---|---|---|---|---|---|---|---|
| BAU | 10,484 (10,484) | 11,254 (11,460) | 12,487 (12,625) | 12,577 (12,524) | 11,975 (12,024) | 11,529 (11,563) | 11,949 (11,979) | 8,876 (8,890) | 6,373 (6,391) | 3,500 (3,511) |
| NDC | 10,484 (10,484) | 11,254 (11,460) | 12,488 (12,626) | 13,202 (13,101) | 12,375 (12,352) | 11,851 (11,870) | 12,153 (12,160) | 8,593 (8,594) | 5,533 (5,527) | 2,967 (2,967) |
| LTS | 10,484 (10,484) | 11,254 (11,460) | 12,488 (12,626) | 13,322 (13,221) | 12,501 (12,478) | 11,980 (11,998) | 12,281 (12,288) | 8,477 (8,479) | 6,206 (6,198) | 2,395 (2,395) |
| OPT | 10,484 (10,484) | 11,254 (11,460) | 12,487 (12,625) | 12,717 (12,642) | 11,389 (11,408) | 10,607 (10,630) | 10,791 (10,810) | 7,141 (7,152) | 4,620 (4,622) | 2,165 (2,165) |
| LTSOPT | 10,484 (10,484) | 11,254 (11,460) | 12,488 (12,626) | 13,239 (13,120) | 11,823 (11,843) | 10,871 (10,951) | 10,934 (10,935) | 6,879 (6,880) | 4,383 (4,384) | 2,010 (2,011) |

**HON_ENERGY**

| scenario | 2024 | 2025 | 2026 | 2027 | 2028 | 2029 | 2030 | 2035 | 2041 | 2050 |
|---|---|---|---|---|---|---|---|---|---|---|
| BAU | 2,624 (2,624) | 2,430 (2,537) | 2,202 (2,313) | 2,004 (1,992) | 1,846 (1,821) | 1,817 (1,750) | 1,590 (1,568) | 985 (970) | 631 (623) | 174 (171) |
| NDC | 2,624 (2,624) | 2,430 (2,537) | 2,202 (2,313) | 2,367 (2,260) | 1,992 (1,992) | 1,838 (1,835) | 1,670 (1,670) | 1,008 (1,001) | 599 (599) | 171 (171) |
| LTS | 2,624 (2,624) | 2,430 (2,537) | 2,202 (2,313) | 2,367 (2,260) | 1,992 (1,992) | 1,838 (1,835) | 1,670 (1,670) | 1,008 (1,001) | 598 (598) | 159 (159) |
| OPT | 2,624 (2,624) | 2,430 (2,537) | 2,202 (2,313) | 2,075 (2,032) | 1,927 (1,897) | 1,778 (1,714) | 1,580 (1,558) | 926 (920) | 549 (550) | 125 (127) |
| LTSOPT | 2,624 (2,624) | 2,430 (2,537) | 2,202 (2,313) | 2,419 (2,301) | 1,990 (1,953) | 1,740 (1,752) | 1,623 (1,663) | 905 (880) | 543 (543) | 125 (129) |

**JAM_ENERGY**

| scenario | 2024 | 2025 | 2026 | 2027 | 2028 | 2029 | 2030 | 2035 | 2041 | 2050 |
|---|---|---|---|---|---|---|---|---|---|---|
| BAU | 1,897 (1,898) | 1,994 (2,319) | 1,876 (1,895) | 1,777 (1,786) | 1,560 (1,571) | 1,358 (1,367) | 1,244 (1,250) | 792 (788) | 1,569 (1,564) | 464 (461) |
| NDC | 1,897 (1,898) | 1,994 (2,318) | 1,876 (1,895) | 1,897 (1,793) | 1,608 (1,610) | 1,437 (1,439) | 1,261 (1,263) | 694 (695) | 1,532 (1,533) | 440 (440) |
| LTS | 1,897 (1,898) | 1,994 (2,318) | 1,876 (1,895) | 1,897 (1,793) | 1,608 (1,610) | 1,437 (1,439) | 1,261 (1,263) | 694 (695) | 1,487 (1,488) | 387 (387) |
| OPT | 1,897 (1,898) | 1,994 (2,318) | 1,876 (1,895) | 1,779 (1,773) | 1,555 (1,564) | 1,423 (1,430) | 1,256 (1,265) | 749 (749) | 1,506 (1,508) | 428 (428) |
| LTSOPT | 1,897 (1,898) | 1,994 (2,318) | 1,876 (1,895) | 1,894 (1,808) | 1,617 (1,619) | 1,451 (1,454) | 1,262 (1,264) | 680 (683) | 1,470 (1,471) | 380 (380) |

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
| BAU | 6,946 (6,945) | 6,223 (7,037) | 6,057 (6,383) | 5,949 (6,157) | 5,743 (5,950) | 5,544 (5,743) | 5,295 (5,520) | 3,953 (4,150) | 2,806 (2,979) | 1,211 (1,319) |
| NDC | 6,946 (6,945) | 6,223 (7,037) | 6,057 (6,383) | 6,285 (6,601) | 5,979 (6,203) | 5,657 (5,855) | 5,344 (5,516) | 3,912 (4,078) | 2,565 (2,743) | 1,071 (1,180) |
| LTS | 6,946 (6,945) | 6,223 (7,037) | 6,057 (6,383) | 6,281 (6,597) | 5,980 (6,204) | 5,659 (5,857) | 5,344 (5,516) | 3,913 (4,078) | 2,567 (2,752) | 925 (1,045) |
| OPT | 6,946 (6,945) | 6,223 (7,037) | 6,057 (6,383) | 5,767 (5,849) | 5,435 (5,566) | 5,169 (5,366) | 4,858 (5,066) | 3,490 (3,587) | 2,340 (2,376) | 940 (950) |
| LTSOPT | 6,946 (6,945) | 6,223 (7,037) | 6,057 (6,383) | 6,158 (6,310) | 5,696 (5,922) | 5,322 (5,497) | 4,924 (5,089) | 3,377 (3,459) | 2,215 (2,252) | 881 (891) |

### BAU generation (PJ) and new capacity (GW) by plant group, 2024 to 2027 (LAC_RUN_FIX2 in brackets)

**CR_ENERGY**

| item | 2024 | 2025 | 2026 | 2027 |
|---|---|---|---|---|
| gen_pj_bioenergy | 0.48 (0.90) | 0.48 (0.44) | 0.50 (0.47) | 0.50 (0.47) |
| gen_pj_geothermal | 5.33 (5.33) | 5.62 (8.82) | 5.85 (9.46) | 5.85 (9.46) |
| gen_pj_hydro | 32.28 (31.75) | 33.89 (31.70) | 34.63 (31.70) | 31.69 (31.70) |
| gen_pj_oil products | 4.89 (5.00) | 5.16 (1.43) | 5.30 (1.54) | 5.44 (1.58) |
| gen_pj_solar | 0.45 (0.45) | 0.47 (0.05) | 0.49 (0.05) | 0.81 (0.06) |
| gen_pj_wind | 5.39 (5.39) | 5.68 (8.85) | 5.92 (9.49) | 9.74 (10.78) |
| newcap_gw_bioenergy | 0.004 (0.070) | 0.000 (0.000) | 0.003 (0.000) | 0.000 (0.000) |
| newcap_gw_geothermal | 0.000 (0.000) | 0.006 (0.159) | 0.017 (0.040) | 0.000 (0.000) |
| newcap_gw_hydro | 0.028 (0.000) | 0.000 (0.041) | 0.002 (0.058) | 0.000 (0.000) |
| newcap_gw_oil products | 0.095 (0.113) | 0.624 (0.000) | 0.049 (0.000) | 0.019 (0.000) |
| newcap_gw_solar | 0.030 (0.020) | 0.006 (0.000) | 0.005 (0.000) | 0.075 (0.000) |
| newcap_gw_wind | 0.000 (0.000) | 0.022 (0.259) | 0.018 (0.048) | 0.285 (0.096) |

**ECU_Energy**

| item | 2024 | 2025 | 2026 | 2027 |
|---|---|---|---|---|
| gen_pj_bioenergy | 1.81 (1.81) | 1.80 (1.63) | 1.82 (1.70) | 1.81 (1.70) |
| gen_pj_hydro | 98.07 (96.57) | 94.37 (93.60) | 95.14 (93.50) | 95.66 (94.59) |
| gen_pj_natural gas | 3.02 (3.64) | 6.18 (6.59) | 6.53 (6.87) | 6.59 (6.95) |
| gen_pj_oil products | 23.73 (24.43) | 24.42 (24.41) | 24.59 (25.46) | 24.84 (25.74) |
| gen_pj_solar | 0.48 (0.48) | 0.48 (0.14) | 0.48 (0.14) | 1.41 (0.51) |
| gen_pj_wind | 0.45 (0.45) | 0.45 (0.36) | 0.45 (0.37) | 1.29 (1.25) |
| newcap_gw_bioenergy | 0.000 (0.000) | 0.000 (0.000) | 0.000 (0.000) | 0.000 (0.000) |
| newcap_gw_hydro | 0.227 (0.227) | 0.069 (2.620) | 0.071 (0.071) | 0.071 (0.071) |
| newcap_gw_natural gas | 0.000 (0.000) | 0.000 (0.008) | 0.005 (0.011) | 0.002 (0.003) |
| newcap_gw_oil products | 0.000 (0.000) | 0.025 (0.027) | 0.018 (0.051) | 0.024 (0.012) |
| newcap_gw_solar | 0.016 (0.016) | 0.000 (0.000) | 0.000 (0.000) | 0.161 (0.005) |
| newcap_gw_wind | 0.000 (0.000) | 0.000 (0.000) | 0.001 (0.000) | 0.188 (0.181) |

**GUA_ENERGY**

| item | 2024 | 2025 | 2026 | 2027 |
|---|---|---|---|---|
| gen_pj_bioenergy | 6.73 (6.73) | 7.34 (6.65) | 7.63 (6.70) | 7.88 (6.92) |
| gen_pj_coal and petcoke | 12.10 (12.10) | 13.18 (13.66) | 13.07 (14.20) | 13.46 (14.62) |
| gen_pj_geothermal | 0.97 (0.97) | 1.03 (1.03) | 1.05 (1.03) | 1.08 (1.06) |
| gen_pj_hydro | 19.34 (19.34) | 19.49 (19.49) | 20.51 (18.54) | 19.13 (19.13) |
| gen_pj_natural gas | 0.03 (0.03) | 0.04 (0.04) | 0.53 (0.04) | 0.54 (0.04) |
| gen_pj_oil products | 1.93 (1.93) | 2.10 (2.95) | 2.08 (3.07) | 2.15 (3.16) |
| gen_pj_solar | 0.92 (0.92) | 0.96 (0.81) | 1.00 (1.70) | 1.94 (1.92) |
| gen_pj_wind | 1.52 (1.52) | 1.59 (1.05) | 1.66 (2.20) | 3.21 (2.49) |
| newcap_gw_coal and petcoke | 0.000 (0.000) | 0.000 (0.000) | 0.000 (0.015) | 0.000 (0.019) |
| newcap_gw_geothermal | 0.000 (0.000) | 0.000 (0.000) | 0.001 (0.000) | 0.002 (0.001) |
| newcap_gw_natural gas | 0.000 (0.000) | 0.000 (0.000) | 0.044 (0.044) | 0.000 (0.000) |
| newcap_gw_oil products | 0.000 (0.000) | 0.018 (0.264) | 0.000 (0.035) | 0.014 (0.027) |
| newcap_gw_solar | 0.000 (0.000) | 0.004 (0.000) | 0.051 (0.086) | 0.057 (0.025) |
| newcap_gw_wind | 0.000 (0.000) | 0.002 (0.000) | 0.004 (0.044) | 0.103 (0.016) |

**HON_ENERGY**

| item | 2024 | 2025 | 2026 | 2027 |
|---|---|---|---|---|
| gen_pj_bioenergy | 2.49 (2.49) | 2.74 (3.58) | 2.81 (3.72) | 2.81 (3.72) |
| gen_pj_coal and petcoke | 3.14 (3.14) | 3.29 (3.65) | 3.38 (3.80) | 3.45 (3.88) |
| gen_pj_geothermal | 1.10 (1.10) | 1.21 (1.38) | 1.18 (1.43) | 1.18 (1.43) |
| gen_pj_hydro | 13.80 (13.80) | 13.82 (13.82) | 13.20 (13.78) | 13.19 (13.78) |
| gen_pj_oil products | 17.28 (17.28) | 19.09 (16.74) | 20.71 (17.46) | 21.20 (17.87) |
| gen_pj_solar | 4.13 (4.13) | 4.35 (4.43) | 4.47 (4.60) | 5.10 (5.20) |
| gen_pj_wind | 2.40 (2.40) | 2.52 (3.41) | 2.60 (3.55) | 2.98 (4.03) |
| newcap_gw_bioenergy | n/a (0.000) | n/a (0.050) | n/a (0.012) | n/a (0.000) |
| newcap_gw_coal and petcoke | 0.000 (0.000) | 0.025 (0.040) | 0.004 (0.006) | 0.003 (0.003) |
| newcap_gw_geothermal | 0.000 (0.000) | 0.000 (0.004) | 0.004 (0.009) | 0.000 (0.000) |
| newcap_gw_hydro | n/a (0.000) | n/a (0.000) | n/a (0.074) | n/a (0.000) |
| newcap_gw_solar | 0.000 (0.000) | 0.000 (0.000) | 0.008 (0.011) | 0.039 (0.050) |
| newcap_gw_wind | 0.000 (0.000) | 0.000 (0.060) | 0.000 (0.008) | 0.019 (0.041) |

**JAM_ENERGY**

| item | 2024 | 2025 | 2026 | 2027 |
|---|---|---|---|---|
| gen_pj_hydro | 0.50 (0.50) | 0.50 (0.45) | 0.50 (0.45) | 0.67 (0.67) |
| gen_pj_natural gas | 9.38 (9.38) | 9.48 (5.63) | 9.58 (5.69) | 9.30 (5.40) |
| gen_pj_oil products | 3.99 (4.02) | 4.06 (8.33) | 4.11 (8.42) | 3.99 (8.00) |
| gen_pj_solar | 0.56 (0.55) | 0.56 (0.30) | 0.56 (0.31) | 0.96 (0.96) |
| gen_pj_wind | 0.99 (0.98) | 0.99 (0.88) | 1.01 (0.89) | 1.01 (0.89) |
| newcap_gw_hydro | 0.000 (0.000) | 0.000 (0.000) | 0.000 (0.000) | 0.013 (0.013) |
| newcap_gw_natural gas | 0.017 (0.017) | 0.007 (0.000) | 0.008 (0.000) | 0.000 (0.000) |
| newcap_gw_oil products | 0.005 (0.005) | 0.107 (0.447) | 0.001 (0.003) | 0.074 (0.066) |
| newcap_gw_solar | 0.000 (0.000) | 0.000 (0.000) | 0.000 (0.000) | 0.100 (0.100) |
| newcap_gw_wind | 0.000 (0.000) | 0.000 (0.000) | 0.001 (0.000) | 0.000 (0.000) |

**RD_ENERGY**

| item | 2024 | 2025 | 2026 | 2027 |
|---|---|---|---|---|
| gen_pj_bioenergy | 1.06 (1.06) | 1.09 (0.89) | 1.13 (0.92) | 1.13 (0.92) |
| gen_pj_coal and petcoke | 26.71 (26.71) | 27.62 (24.03) | 28.56 (24.89) | 29.22 (25.47) |
| gen_pj_hydro | 4.19 (4.19) | 4.19 (5.17) | 4.19 (5.17) | 4.18 (5.17) |
| gen_pj_natural gas | 31.09 (31.09) | 32.13 (36.00) | 33.22 (37.29) | 33.99 (38.16) |
| gen_pj_oil products | 19.62 (19.62) | 20.44 (26.01) | 21.28 (26.94) | 21.78 (27.57) |
| gen_pj_solar | 8.24 (8.23) | 8.51 (2.23) | 8.80 (2.31) | 9.80 (2.79) |
| gen_pj_wind | 4.06 (4.06) | 4.20 (4.17) | 4.34 (4.32) | 4.83 (5.20) |
| newcap_gw_bioenergy | 0.000 (0.000) | 0.000 (0.000) | 0.001 (0.000) | 0.000 (0.000) |
| newcap_gw_coal and petcoke | 0.000 (0.000) | 0.037 (0.000) | 0.038 (0.000) | 0.027 (0.000) |
| newcap_gw_hydro | 0.000 (0.000) | 0.000 (0.148) | 0.000 (0.000) | 0.000 (0.000) |
| newcap_gw_natural gas | 0.013 (0.013) | 0.067 (0.317) | 0.070 (0.083) | 0.050 (0.056) |
| newcap_gw_oil products | 0.000 (0.000) | 0.033 (0.179) | 0.039 (0.110) | 0.028 (0.075) |
| newcap_gw_solar | 0.380 (0.379) | 0.014 (0.000) | 0.019 (0.000) | 0.160 (0.000) |
| newcap_gw_wind | 0.008 (0.008) | 0.014 (0.011) | 0.015 (0.015) | 0.050 (0.090) |

### Expected values of step 7

| item | model | expected | solved | LAC_RUN_FIX2 | met | note |
|---|---|---|---|---|---|---|
| PPPVT BAU 2025 (PJ) | RD_ENERGY | about 5.6 | 5.5427 | 1.4511 | yes | ratio to 2024 1.0331 against plant generation 1.0340 |
| PPPVD BAU 2025 (PJ) | RD_ENERGY | about 3.0 | 2.9717 | 0.7821 | yes | ratio to 2024 1.0340 against plant generation 1.0340 |
| PWRWNONS BAU 2025 (PJ) | CR_ENERGY | about 5.6 | 5.6831 | 8.8541 | yes | ratio to 2024 1.0552 against plant generation 1.0510 |
| PWRGEO BAU 2025 (PJ) | CR_ENERGY | about 5.6 | 5.6197 | 8.8224 | yes | ratio to 2024 1.0552 against plant generation 1.0510 |
| PPNGS BAU 2025 (PJ) | JAM_ENERGY | about 9.4 to 9.5 | 9.477 | 5.6265 | yes |  |
| PPFOI BAU 2025 (PJ) | JAM_ENERGY | near 4 | 3.867 | 7.237 | yes |  |
| PPDFOI BAU 2025 (PJ) | RD_ENERGY | near 0.17 plus its part of the fossil fill | 0.2463 | 6.2454 | yes | 2024 0.1668 |
| PPADSL BAU 2025 (PJ) | RD_ENERGY | near 0.02 plus its part of the fossil fill | 0.0351 | 1.6117 | yes | 2024 0.0151 |
| Dominican energy emissions change 2024 to 2025 (percent) | RD_ENERGY | a few percent, not 17 | 4.1172 | 17.1733 | yes | 25,522 -> 26,573 kt; plant generation 3.4 percent |
| BAU new capacity hydro 2025 plus 2026 (GW) | ECU_Energy | no 2.6 GW of hydro (each group at most its record year) | 0.1394 | 2.6909 | yes |  |
| BAU new capacity oil products 2025 plus 2026 (GW) | JAM_ENERGY | no 0.45 GW of oil (each group at most its record year) | 0.108 | 0.4498 | yes |  |
| BAU renewable share 2025 | CR_ENERGY | about 0.86 | 0.8994 | 0.972 | no |  |
| BAU renewable share 2025 | RD_ENERGY | about 0.19 | 0.1832 | 0.1265 | yes |  |
| BAU renewable share 2025 | ECU_Energy | about 0.76 | 0.7604 | 0.7553 | yes |  |
| BAU renewable share 2025 | GUA_ENERGY | about 0.66 | 0.665 | 0.6355 | yes |  |
| BAU renewable share 2025 | HON_ENERGY | about 0.52 | 0.5241 | 0.5663 | yes |  |
| BAU renewable share 2025 | JAM_ENERGY | about 0.13 | 0.1313 | 0.105 | yes |  |

### Objectives of the base scenarios (no case)

| model | scenario | status | objective | LAC_RUN_FIX2 | difference |
|---|---|---|---|---|---|
| CR_ENERGY | BAU | OPTIMAL | 92,326.39 | 90,129.29 | 2,197.10 |
| CR_ENERGY | LTS | OPTIMAL | 86,986.54 | 86,593.90 | 392.63 |
| CR_ENERGY | LTSOPT | OPTIMAL | 80,890.67 | 80,552.90 | 337.77 |
| CR_ENERGY | NDC | OPTIMAL | 88,494.17 | 87,840.36 | 653.81 |
| CR_ENERGY | OPT | OPTIMAL | 81,827.19 | 80,952.97 | 874.22 |
| ECU_Energy | BAU | OPTIMAL | 156,214.43 | 153,244.78 | 2,969.64 |
| ECU_Energy | LTS | OPTIMAL | 151,309.71 | 148,725.31 | 2,584.40 |
| ECU_Energy | LTSOPT | OPTIMAL | 148,150.54 | 145,647.80 | 2,502.74 |
| ECU_Energy | NDC | OPTIMAL | 152,547.64 | 149,936.76 | 2,610.87 |
| ECU_Energy | OPT | OPTIMAL | 152,538.83 | 149,785.51 | 2,753.32 |
| GUA_ENERGY | BAU | OPTIMAL | 285,320.24 | 286,082.98 | -762.74 |
| GUA_ENERGY | LTS | OPTIMAL | 277,834.87 | 278,105.93 | -271.06 |
| GUA_ENERGY | LTSOPT | OPTIMAL | 246,820.24 | 247,178.71 | -358.46 |
| GUA_ENERGY | NDC | OPTIMAL | 276,480.65 | 276,772.67 | -292.02 |
| GUA_ENERGY | OPT | OPTIMAL | 249,626.60 | 250,038.82 | -412.23 |
| HON_ENERGY | BAU | OPTIMAL | 47,830.34 | 47,719.90 | 110.45 |
| HON_ENERGY | LTS | OPTIMAL | 48,123.57 | 48,217.26 | -93.69 |
| HON_ENERGY | LTSOPT | OPTIMAL | 46,849.81 | 46,944.18 | -94.36 |
| HON_ENERGY | NDC | OPTIMAL | 48,249.46 | 48,343.03 | -93.57 |
| HON_ENERGY | OPT | OPTIMAL | 46,661.98 | 46,636.10 | 25.88 |
| JAM_ENERGY | BAU | OPTIMAL | 38,067.89 | 38,391.07 | -323.18 |
| JAM_ENERGY | LTS | OPTIMAL | 36,384.64 | 36,644.34 | -259.70 |
| JAM_ENERGY | LTSOPT | OPTIMAL | 35,975.76 | 36,253.08 | -277.32 |
| JAM_ENERGY | NDC | OPTIMAL | 37,120.11 | 37,380.45 | -260.34 |
| JAM_ENERGY | OPT | OPTIMAL | 37,033.04 | 37,403.16 | -370.12 |
| JAM_TRANSPORT | BAU | OPTIMAL | 69,506.68 | 69,506.68 | 0.00 |
| JAM_TRANSPORT | LTS | OPTIMAL | 58,008.57 | 58,008.57 | 0.00 |
| JAM_TRANSPORT | LTSOPT | OPTIMAL | 58,008.57 | 58,008.57 | 0.00 |
| JAM_TRANSPORT | NDC | OPTIMAL | 62,032.63 | 62,032.63 | 0.00 |
| JAM_TRANSPORT | OPT | OPTIMAL | 69,506.68 | 69,506.68 | 0.00 |
| RD_ENERGY | BAU | OPTIMAL | 156,406.88 | 161,761.52 | -5,354.65 |
| RD_ENERGY | LTS | OPTIMAL | 154,205.25 | 159,354.68 | -5,149.42 |
| RD_ENERGY | LTSOPT | OPTIMAL | 145,085.75 | 147,956.09 | -2,870.34 |
| RD_ENERGY | NDC | OPTIMAL | 154,909.62 | 159,945.83 | -5,036.20 |
| RD_ENERGY | OPT | OPTIMAL | 146,180.77 | 149,118.61 | -2,937.84 |

### Rule A shares of BAU, 2025 and 2026 (Stage 2 share of this run; LAC_RUN_FIX2 Stage 2 share in brackets), plants with a share of at least 0.005 in either

| country | plant | kind | anchor share (source) | 2025 | 2026 |
|---|---|---|---|---|---|
| CostaRica | PWRBMS | other | 0.0093 (stage0) | 0.0093 (0.0086) | 0.0094 (0.0090) |
| CostaRica | PWRDSL | fossil | 0.0324 (stage0) | 0.0324 (0.0090) | 0.0324 (0.0094) |
| CostaRica | PWRFOI | fossil | 0.0682 (stage0) | 0.0682 (0.0190) | 0.0682 (0.0198) |
| CostaRica | PWRGEO | other | 0.1096 (stage0) | 0.1096 (0.1720) | 0.1111 (0.1795) |
| CostaRica | PWRHYDDAM | hydro | 0.2821 (input) | 0.2845 (0.2958) | 0.2646 (0.2879) |
| CostaRica | PWRHYDROR | hydro | 0.3783 (stage0) | 0.3758 (0.3220) | 0.3926 (0.3134) |
| CostaRica | PWRSPVDTR | other | 0.0074 (stage0) | 0.0074 (0.0000) | 0.0075 (0.0000) |
| CostaRica | PWRWNONS | other | 0.1108 (stage0) | 0.1108 (0.1726) | 0.1123 (0.1801) |
| DominicanRepublic | PPADSL | fossil | 0.0002 (input) | 0.0004 (0.0164) | 0.0006 (0.0164) |
| DominicanRepublic | PPAFOI | fossil | 0.0432 (input) | 0.0432 (0.0442) | 0.0432 (0.0443) |
| DominicanRepublic | PPANGS | fossil | 0.0233 (input) | 0.0233 (0.0261) | 0.0233 (0.0261) |
| DominicanRepublic | PPBIM | other | 0.0078 (stage0) | 0.0078 (0.0063) | 0.0078 (0.0063) |
| DominicanRepublic | PPCCTNGS | fossil | 0.1923 (stage0) | 0.1923 (0.2148) | 0.1923 (0.2152) |
| DominicanRepublic | PPCOA | fossil | 0.2813 (stage0) | 0.2813 (0.2440) | 0.2813 (0.2444) |
| DominicanRepublic | PPDDSL | fossil | 0.0351 (input) | 0.0356 (0.0360) | 0.0361 (0.0360) |
| DominicanRepublic | PPDFOI | fossil | 0.0018 (input) | 0.0025 (0.0634) | 0.0033 (0.0635) |
| DominicanRepublic | PPHDAM | hydro | 0.0438 (stage0) | 0.0424 (0.0523) | 0.0410 (0.0506) |
| DominicanRepublic | PPICEFOI | fossil | 0.1226 (stage0) | 0.1226 (0.1001) | 0.1226 (0.1003) |
| DominicanRepublic | PPICEGASFOI | fossil | 0.1117 (stage0) | 0.1117 (0.1247) | 0.1117 (0.1249) |
| DominicanRepublic | PPPVD | other | 0.0303 (stage0) | 0.0303 (0.0079) | 0.0303 (0.0079) |
| DominicanRepublic | PPPVT | other | 0.0565 (stage0) | 0.0565 (0.0147) | 0.0565 (0.0148) |
| DominicanRepublic | PPWNDON | other | 0.0428 (stage0) | 0.0428 (0.0423) | 0.0428 (0.0424) |
| Ecuador | PPBGS | other | 0.0000 (stage0) | 0.0000 (0.0061) | 0.0000 (0.0063) |
| Ecuador | PPCRU | fossil | 0.0322 (stage0) | 0.0333 (0.0340) | 0.0329 (0.0351) |
| Ecuador | PPFOI | fossil | 0.0738 (stage0) | 0.0738 (0.0741) | 0.0738 (0.0765) |
| Ecuador | PPHD | hydro | 0.0172 (input) | 0.0167 (0.0860) | 0.0165 (0.0850) |
| Ecuador | PPHDAMAB | hydro | 0.1419 (stage0) | 0.1373 (0.1685) | 0.1361 (0.1666) |
| Ecuador | PPHDAMAM | hydro | 0.0504 (stage0) | 0.0488 (0.0438) | 0.0484 (0.0433) |
| Ecuador | PPHDAMPM | hydro | 0.0366 (stage0) | 0.0354 (0.0379) | 0.0377 (0.0375) |
| Ecuador | PPHDAMPS | hydro | 0.0052 (stage0) | 0.0050 (0.0068) | 0.0050 (0.0067) |
| Ecuador | PPHRORAB | hydro | 0.1916 (input) | 0.1854 (0.1990) | 0.1846 (0.1968) |
| Ecuador | PPHRORAM | hydro | 0.0639 (stage0) | 0.0618 (0.0646) | 0.0613 (0.0639) |
| Ecuador | PPHRORAS | hydro | 0.0191 (stage0) | 0.0185 (0.0160) | 0.0193 (0.0159) |
| Ecuador | PPHRORPM | hydro | 0.0893 (stage0) | 0.0864 (0.0717) | 0.0857 (0.0709) |
| Ecuador | PPHRORPS | hydro | 0.1074 (stage0) | 0.1040 (0.0199) | 0.1031 (0.0197) |
| Ecuador | PPIBIM | other | 0.0143 (input) | 0.0143 (0.0039) | 0.0143 (0.0041) |
| Ecuador | PPIHD | hydro | 0.0485 (input) | 0.0469 (0.0320) | 0.0469 (0.0316) |
| Ecuador | PPILPG | fossil | 0.0100 (input) | 0.0103 (0.0105) | 0.0102 (0.0108) |
| Ecuador | PPNGS | fossil | 0.0155 (stage0) | 0.0161 (0.0163) | 0.0160 (0.0169) |
| Ecuador | PPRDSL | fossil | 0.0591 (stage0) | 0.0591 (0.0593) | 0.0591 (0.0612) |
| Ecuador | PPRNGS | fossil | 0.0083 (stage0) | 0.0306 (0.0340) | 0.0329 (0.0351) |
| Guatemala | PPBIM | other | 0.1527 (stage0) | 0.1527 (0.1390) | 0.1527 (0.1348) |
| Guatemala | PPCOA | fossil | 0.2778 (stage0) | 0.2911 (0.3019) | 0.2778 (0.3019) |
| Guatemala | PPFOI | fossil | 0.0437 (stage0) | 0.0458 (0.0644) | 0.0437 (0.0644) |
| Guatemala | PPGEO | other | 0.0223 (stage0) | 0.0223 (0.0225) | 0.0223 (0.0218) |
| Guatemala | PPHDAM | hydro | 0.4158 (input) | 0.4003 (0.4003) | 0.4078 (0.3640) |
| Guatemala | PPHROR | hydro | 0.0285 (input) | 0.0282 (0.0282) | 0.0260 (0.0281) |
| Guatemala | PPNGS | fossil | 0.0007 (stage0) | 0.0010 (0.0009) | 0.0112 (0.0009) |
| Guatemala | PPPVD | other | 0.0044 (stage0) | 0.0044 (0.0037) | 0.0044 (0.0075) |
| Guatemala | PPPVT | other | 0.0167 (stage0) | 0.0167 (0.0142) | 0.0167 (0.0285) |
| Guatemala | PPWNDON | other | 0.0350 (stage0) | 0.0350 (0.0231) | 0.0350 (0.0465) |
| Honduras | PPBIM | other | 0.0561 (stage0) | 0.0561 (0.0735) | 0.0561 (0.0744) |
| Honduras | PPCOK | fossil | 0.0708 (stage0) | 0.0708 (0.0787) | 0.0708 (0.0796) |
| Honduras | PPFOI | fossil | 0.3679 (stage0) | 0.3810 (0.3333) | 0.3992 (0.3372) |
| Honduras | PPGEO | other | 0.0248 (stage0) | 0.0248 (0.0296) | 0.0248 (0.0300) |
| Honduras | PPGTGLP | fossil | 0.0099 (stage0) | 0.0103 (0.0093) | 0.0108 (0.0094) |
| Honduras | PPHDAM | hydro | 0.1751 (stage0) | 0.1666 (0.1578) | 0.1616 (0.1534) |
| Honduras | PPHROR | hydro | 0.1362 (stage0) | 0.1297 (0.1385) | 0.1135 (0.1346) |
| Honduras | PPICEDSL | fossil | 0.0116 (stage0) | 0.0130 (0.0108) | 0.0153 (0.0110) |
| Honduras | PPPVD | other | 0.0089 (stage0) | 0.0089 (0.0090) | 0.0089 (0.0091) |
| Honduras | PPPVT | other | 0.0843 (stage0) | 0.0843 (0.0859) | 0.0843 (0.0869) |
| Honduras | PPWNDON | other | 0.0541 (stage0) | 0.0541 (0.0732) | 0.0541 (0.0741) |
| Jamaica | PPDSL | fossil | 0.0126 (stage0) | 0.0126 (0.0698) | 0.0126 (0.0698) |
| Jamaica | PPFOI | fossil | 0.2481 (input) | 0.2481 (0.4644) | 0.2481 (0.4645) |
| Jamaica | PPHDAM | hydro | 0.0323 (stage0) | 0.0319 (0.0287) | 0.0316 (0.0284) |
| Jamaica | PPNGS | fossil | 0.6081 (stage0) | 0.6081 (0.3610) | 0.6081 (0.3612) |
| Jamaica | PPPVT | other | 0.0355 (stage0) | 0.0356 (0.0194) | 0.0357 (0.0194) |
| Jamaica | PPWNDON | other | 0.0635 (stage0) | 0.0637 (0.0566) | 0.0639 (0.0567) |

### Results point: rows by check, class and model

| check | class | model | rows |
|---|---|---|---|
| X1 | WARN | CR_ENERGY | 86 |
| X1 | WARN | ECU_Energy | 92 |
| X1 | WARN | GUA_ENERGY | 190 |
| X1 | WARN | HON_ENERGY | 68 |
| X1 | WARN | JAM_ENERGY | 49 |
| X1 | WARN | RD_ENERGY | 134 |
| X12 | FAIL | CR_ENERGY | 17 |
| X12 | WARN | CR_ENERGY | 1 |
| X12 | WARN | GUA_ENERGY | 17 |
| X3 | WARN | CR_ENERGY | 16 |
| X8 | WARN | CR_ENERGY | 2 |
