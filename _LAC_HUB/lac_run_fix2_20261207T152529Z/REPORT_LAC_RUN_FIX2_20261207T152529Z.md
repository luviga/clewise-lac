# REPORT LAC_RUN_FIX2 20261207T152529Z

Job LAC_RUN_FIX2 on branch `job/lac-run` (draft pull request 32 of luviga/clewise-lac), on top of LAC_RUN_FIX.
Decisions of 7 December 2026: F1 (the solved BAU builds through the start year in every scenario), F2 and F3 (normal
hydrology from the operator records of 2015 to 2024), no backstop in any solved file.

## Outcome

- Every solve of the final run is OPTIMAL: 21 B1 compile solves, 18 Stage 0, 18 Stage 3 FINAL, 101 Stage 4 (3 base
  JAM_TRANSPORT, 7 OPT, 7 LTSOPT, 84 cases). Four Stage 3 launches did not give a solution and were replaced (see
  "Every solve that is not OPTIMAL").
- Check suite: 0 FAIL at b1 (1,020 WARN), final (966 WARN), final --stage4 (5,701 WARN) and results (773 WARN). At the
  results point X6, X8, X9 and X11 have no row (LAC_RUN_FIX: X6 53 FAIL, X8 2 FAIL, X9 10 FAIL); X1 757 WARN, X3 16
  WARN.
- Tests: test_gates 66, test_stage4 27, test_ao_safe_save 5, test_ao_cost_repair_manager 4, test_solve 7, all pass;
  stage tests: stage0_test 10/10, stage1_test_v16 13/13, stage2_test_v2 7/7, stage3_test 9 of 11 (T3 and T4 as in
  LAC_RUN_FIX, see "Suite and test counts").
- `py -I gates/models_table.py --check` exit 0; `git -c core.whitespace=cr-at-eol diff --check` clean; no em dash in
  the added lines.
- No backstop activity in any solved file (`backstop_activity.csv`: 561 rows, all 0 PJ).
- The largest result change is normal hydrology: every country enters 2025 on normal water and normal shares of the
  other plant groups. Costa Rica BAU oil plants fall from 5.0 PJ in 2024 to 1.4 PJ in 2025 (the normal oil share of
  non-hydro generation, the 2015 to 2024 mean, is 0.073), and its energy emissions of 2025 from 10,982 to 9,036 kt
  (LAC_RUN_FIX against this run); the Dominican Republic BAU renewable share
  of 2025 falls from 0.176 to 0.126 because its normal solar share (the 2015 to 2024 mean) is below its 2024 share.

## Commits

1. `LAC_RUN_FIX2: rules, tables and tests of steps 1 to 6 (plant need without backstop, BAU builds through 2026 in
   every scenario, route rule B, normal hydrology, free output)`
2. `LAC_RUN_FIX2: checks X11, X8 published steps, R4, R9, R13, R14 and result tables; workflow`
3. `LAC_RUN_FIX2: tracked stage outputs of the rerun`
4. `LAC_RUN_FIX2: job folder (brief copy, REPORT, GAPS, CHANGES, PROGRESS, tables, gate folders, scripts)`

No B1 table changed in the compile (32 rewritten tables equal by key, restored), so commit 3 holds the Stage 0 to 3
outputs only.

## Step 1: no backstop

`backstop_cause.csv` (12 rows): in LAC_RUN_FIX the Guatemala LTS FINAL file and its fuel_high and fuel_low cases used
the electricity backstop in 2047 to 2050 (0.35, 1.22, 2.10 and 3.00 PJ). The suite propagation with the backstop at 0
reproduces each amount to the digit: the electric end uses at their floors need more distributed electricity than the
plants and the imports can give. The plants were sized by the plant need rule of LAC_RUN_FIX, which held the non-plant
supply (imports, IMP_ELE) at its 2024 share of delivered electricity (12.4 percent, 30.1 PJ in 2050), while the
imports technology has an activity upper limit of 17.03 PJ (16.51 PJ deliverable). The LTS dry hydro case solved
without the backstop.

Rule (in `stage0_collect_outputs.delivery`): the plant need counts the non-plant supply only up to what its limits let
it give, and never a backstop (a technology whose variable, fixed or capital cost is at or above
`backstop_cost_at_or_above`, 1,000,000, in `config/gates/thresholds.csv`). Guatemala LTS 2050 plant need: 212.56 to
226.19 PJ. Check X11 (no backstop activity in any solved file) and the table `backstop_activity.csv` were added; X11
has no row.

## Step 2: BAU builds through 2026 in every scenario (F1)

One function, `stage4_apply.hold_base` (rule 8), writes the solved BAU new capacity of every technology as maximum and
minimum investment up to `scenario_start_year` (2026): `stage3_apply.py --hold-base-builds` on the NDC and LTS FINAL
files after BAU FINAL is solved, and `stage4_apply.py` on OPT, LTSOPT and every case on BAU, NDC and LTS. Stage 3 now
solves BAU first (`stage3_run_all.bat BAU`), then holds, then solves NDC and LTS. `base-check` covers the NDC and LTS
FINAL files and every Stage 4 file through 2026: 118,503 limits, all met (`base_feasibility_check.csv`). X6 has no row
(nothing outside `start_year_exceptions.csv`); the activity hold fallback was not needed.

The minimum is the solved value lowered by half a printed unit (or the solver tolerance), the mirror of the maximum,
after the first hold made RD NDC and LTS infeasible (a no-limit build printed 1e+11 and rounded up).

## Step 3: one emission label per fuel

`route_decision.csv` (86 pairs of production routes of one fuel with different labels): rule A (equal combustion
factors on different labels) 0 pairs; rule B (a domestic production route the national energy balance shows without
production) 2 pairs, both Dominican Republic (coal PRO_COA and crude oil EXTT_CRU, MEM Balance Nacional de Energia
Util 2018, Tomo I); 84 reported without change. Rule B holds each route at 0 (66 keys per scenario in the compiled
files, the only compile difference, `compile_vs_before.csv`); the routes had activity 0 in every LAC_RUN_FIX solve, so
results do not move.

Two solvers on RD BAU FINAL: objective 161,761.3813 (GLPK) and 161,761.5248 (CPLEX), a relative gap of 8.9e-7;
CO2e_sources 2030 34.6441 Mt in both; every label and year within 0.1 kt (`rd_two_solver_after.csv`, 231 rows, 0
above `x3_tolerance` 0.5 kt).

## Step 4: normal hydrology

- Records: `inputs/history/normal_hydrology_records.csv` (659 values, each as printed beside the value in GWh or MW)
  and `normal_hydrology_sources.csv` (90 sources with URL, retrieval date and SHA-256), from each country's grid
  operator or regulator: ICE CENCE (Costa Rica), OC del SENI (Dominican Republic), ARCONEL (Ecuador), AMM (Guatemala),
  ODS planning reports and SEN tables citing the CND (Honduras), OUR and the Ministry statistics (Jamaica).
  `records_total_check.csv`: the groups add to the printed total within 0.43 GWh in every year used; the Dominican
  Republic 2016 is left out by the 1 percent completeness rule (the operator printed shares only), and the Honduras
  2018 total, printed with imports, is compared without them.
- `normal_hydrology.csv` is written by the tracked script `normal_hydrology.py`. Stage 1 and Stage 2 anchor the plateau
  years 2025 and 2026 on it: hydro is the normal capacity factor times the hydro capacity in service in 2024 times
  31.536 PJ per GW-year; the other plant groups share the rest by their normal shares; the projection from 2027 starts
  from these normal shares.
- Correction files: of 410 rows, 69 are read by Stage 2 (the loader skips years after 2026); 67 had no published
  source and are comment lines now, 2 (Guatemala PPHDAM and PPHROR 2025, the operator's observed 2025 hydro) stay
  (`correction_csv_after_history.csv`, `correction_decisions.csv`).
- Dry hydro factors: `inputs/scenarios/dry_hydro_factors.csv` keeps the Ember columns and adds the operator columns;
  the factor used is the lowest operator capacity factor over the normal one.

The tables per country, the dry factors before and after, and `normal_hydrology_effect.csv` in full are below.

## Step 5: Jamaica unused electricity (X9)

The Jamaica NDC and LTS files have no renewable production target; the plant floors add up to the electricity the
network uses, and the unused electricity of LAC_RUN_FIX was solar output that costs nothing, which the solver ran to
its upper limit (the floor times 1.05) because it is indifferent. Rule: the upper limit of a plant whose output costs
nothing in the year (no variable cost, no input fuel) is the floor times `free_output_upper_factor` (1.005,
ASSUMPTION). X9 has no row.

## Step 6: Guatemala join

`guatemala_join_bridge.csv`: BAU plant generation 2024 to 2025 rises 2.15 PJ (4.9 percent) in this run (LAC_RUN_FIX:
3.09 PJ, 7.1 percent). The bridge closes to the digit: electricity used by end uses and other technologies +1.90 PJ,
network losses +0.06 PJ, imports -0.19 PJ (from the pinned 2024 history to the least-cost 2025 value). No rule makes
the plants generate more than the demand needs.

## Step 7: checks

X11 added; X8 reads `config/gates/published_steps.csv` (Costa Rica NDC, LTS, LTSOPT 2026 to 2027, CR-T032; LTS, LTSOPT
2035 to 2036, CR-T090) and reports a listed pair as WARN. In this run no Costa Rica pair passes the emission jump
threshold at all (LTS 2035 to 2036 -11.1 percent, LTSOPT 2026 to 2027 -5.6 percent), so X8 has no row. R9 at the final
point lets a renewable share above the published floor pass where the base implies it (Costa Rica NDC and LTS keep the
BAU share 0.971 above 0.95). R4, R14 and R13 leave out the rule 8 build limits.

## Every solve that is not OPTIMAL

- RD NDC and LTS FINAL, first hold: infeasible (CPLEX wrote no solution; conflict file beside the output). Cause: the
  rule 8 minimum of DIST_FIR 2018 to 2026 was the printed no-limit build 1e+11 rounded up, above the true build and the
  maximum capacity. Fixed in `solved_floor`, hold written again for RD, both solved OPTIMAL (159,945.83 and 159,354.68).
- RD NDC and LTS FINAL, two launches whose paths lost their backslashes in a shell `read`: stopped at the data check,
  no solve. Launched again.

No solve of the final run is other than OPTIMAL.

## Suite and test counts at every point

| point | result |
|---|---|
| step 0 (start) | test_gates 61, test_stage4 21, test_ao_safe_save 5, test_ao_cost_repair_manager 4, test_solve 7, all pass |
| step 8, suite b1 | 0 FAIL, 1,020 WARN (first run 1 FAIL, R11, a job name in a controller description; reworded) |
| step 9, Stage 0 | stage0_test 10/10 |
| step 9, Stages 1 and 2 | stage1_test_v16 13/13, stage2_test_v2 7/7 (first pass: tests 4 and 8 failed on the old rule, updated) |
| step 9, Stage 3 | stage3_test 9 of 11: T3 7,653 of 7,801 and T4 7,757 of 7,983 (LAC_RUN_FIX: 7,725 and 7,837); the sample shows Dominican Republic NDC 2025 and 2026 plant keys, the start-year rule writes the BAU values there while the test compares the NDC controller row, as in LAC_RUN_FIX |
| step 9, suite final (base scenarios) | 0 FAIL, 966 WARN (first run 3,220 FAIL: R5 register rows of the rule 8 keys and R9; fixed) |
| step 9, suite final --stage4 | 0 FAIL, 5,701 WARN (first run 465 FAIL, all R13 on rule 8 limits of 2025 and 2026; fixed) |
| step 9, results point | 0 FAIL, 773 WARN |
| step 10 (end) | test_gates 66, test_stage4 27, test_ao_safe_save 5, test_ao_cost_repair_manager 4, test_solve 7, all pass; models_table --check exit 0 |

The WARN counts of b1, final and final --stage4 equal LAC_RUN_FIX row for row (`gate_counts.csv`).

## History years

The 2023 and 2024 keys of the solved files equal LAC_RUN_FIX (checked key by key on Costa Rica BAU FINAL), but Costa
Rica and Ecuador history-year generation moved within the room between the floors and the upper limits (Costa Rica
2024: oil -0.64 PJ, bioenergy +0.42 PJ, hydro +0.19 PJ, renewable share 0.884 to 0.898; Ecuador 2024: hydro -0.40 PJ,
oil +0.64 PJ, gas -0.36 PJ), because later years changed. X3 lists the Costa Rica 2021 emission differences between
BAU and the other scenarios (16 WARN, at most 10 kt).

## Tables of step 4 and of the run

### Normal hydrology per country (inputs/history/normal_hydrology.csv)

| country | normal_hydro_cf | cf_years | lowest_cf | normal_shares_of_non_hydro | share_years | records | sources | record_years |
|---|---|---|---|---|---|---|---|---|
| CostaRica | 0.4258 | 2015 2016 2017 2018 2019 2020 2021 2022 2023 2024 | 0.3789 (2019) | bioenergy 0.022; geothermal 0.450; oil products 0.073; solar 0.003; wind 0.452 | 2015 2016 2017 2018 2019 2020 2021 2022 2023 2024 | 112 | 16 | 2007 to 2025 |
| DominicanRepublic | 0.2614 | 2015 2016 2017 2018 2019 2020 2021 2022 2023 2024 | 0.1732 (2015) | bioenergy 0.010; coal and petcoke 0.257; natural gas 0.386; oil products 0.279; solar 0.024; wind 0.045 | 2015 2017 2018 2019 2020 2021 2022 2023 2024 | 125 | 10 | 2001 to 2025 |
| Ecuador | 0.5433 | 2015 2016 2017 2018 2019 2020 2021 2022 2023 2024 | 0.4421 (2005) | bioenergy 0.050; fossil thermal 0.935; solar 0.004; wind 0.011 | 2015 2016 2017 2018 2019 2020 2021 2022 2023 2024 | 127 | 26 | 2001 to 2025 |
| Guatemala | 0.417 | 2015 2016 2017 2018 2019 2020 2021 2022 2023 2024 | 0.3270 (2019) | bioenergy 0.263; coal and petcoke 0.507; geothermal 0.042; natural gas 0.001; oil products 0.109; solar 0.034; wind 0.043 | 2015 2016 2017 2018 2019 2020 2021 2022 2023 2024 | 150 | 20 | 2001 to 2025 |
| Honduras | 0.4745 | 2021 2022 2023 2024 | 0.4012 (2023) | bioenergy 0.105; coal and petcoke 0.112; geothermal 0.042; oil products 0.503; solar 0.135; wind 0.104 | 2018 2021 2022 2023 2024 | 65 | 9 | 2015 to 2025 |
| Jamaica | 0.487 | 2021 2022 2023 2024 | 0.4393 (2023) | natural gas 0.372; oil products 0.550; solar 0.020; wind 0.058 | 2015 2016 2017 2018 2019 2020 2021 2022 2023 2024 | 80 | 5 | 2009 to 2025 |

### Dry hydro factors, before (Ember, LAC_RUN_FIX) and after (operator records)

| country | before_factor | before_lowest | before_mean | before_years | after_factor | after_lowest | after_normal | after_years |
|---|---|---|---|---|---|---|---|---|
| CostaRica | 0.7834 | 0.3757 (2019) | 0.4796 | 2001-2024 | 0.8899 | 0.3789 (2019) | 0.4258 | 2010-2025 |
| DominicanRepublic | 0.5535 | 0.1682 (2001) | 0.3039 | 2001-2024 | 0.6629 | 0.1732 (2015) | 0.2614 | 2001-2025 |
| Ecuador | 0.8415 | 0.4430 (2005) | 0.5264 | 2001-2024 | 0.8138 | 0.4421 (2005) | 0.5433 | 2001-2025 |
| Guatemala | 0.707 | 0.3313 (2019) | 0.4687 | 2001-2024 | 0.7842 | 0.3270 (2019) | 0.417 | 2015-2025 |
| Honduras | 0.6765 | 0.3272 (2004) | 0.4836 | 2001-2024 | 0.8455 | 0.4012 (2023) | 0.4745 | 2021-2025 |
| Jamaica | 0.5276 | 0.3425 (2001) | 0.6491 | 2001-2024 | 0.902 | 0.4393 (2023) | 0.487 | 2021-2024 |

### normal_hydrology_effect.csv (in full)

| model | scenario | year | item | before_lac_run_fix | after | difference |
|---|---|---|---|---|---|---|
| CR_ENERGY | BAU | 2024 | renewable_share | 0.8843 | 0.8975 | 0.0132 |
| CR_ENERGY | BAU | 2024 | hydro_pj | 31.563 | 31.7493 | 0.1863 |
| CR_ENERGY | BAU | 2024 | fossil_pj | 5.6474 | 5.0031 | -0.6443 |
| CR_ENERGY | BAU | 2024 | other_pj | 11.6061 | 12.0625 | 0.4564 |
| CR_ENERGY | BAU | 2024 | plant_generation_pj | 48.8165 | 48.8149 | -0.0016 |
| CR_ENERGY | BAU | 2025 | renewable_share | 0.8941 | 0.972 | 0.0779 |
| CR_ENERGY | BAU | 2025 | hydro_pj | 34.3356 | 31.7027 | -2.6329 |
| CR_ENERGY | BAU | 2025 | fossil_pj | 5.4319 | 1.4347 | -3.9972 |
| CR_ENERGY | BAU | 2025 | other_pj | 11.5363 | 18.1664 | 6.6301 |
| CR_ENERGY | BAU | 2025 | plant_generation_pj | 51.3038 | 51.3038 | 0.0 |
| CR_ENERGY | BAU | 2026 | renewable_share | 0.8941 | 0.9708 | 0.0767 |
| CR_ENERGY | BAU | 2026 | hydro_pj | 35.2837 | 31.7026 | -3.5811 |
| CR_ENERGY | BAU | 2026 | fossil_pj | 5.5819 | 1.5384 | -4.0435 |
| CR_ENERGY | BAU | 2026 | other_pj | 11.8548 | 19.4794 | 7.6246 |
| CR_ENERGY | BAU | 2026 | plant_generation_pj | 52.7204 | 52.7204 | -0.0 |
| CR_ENERGY | BAU | 2030 | renewable_share | 0.8941 | 0.9708 | 0.0767 |
| CR_ENERGY | BAU | 2030 | hydro_pj | 35.2948 | 31.7019 | -3.5929 |
| CR_ENERGY | BAU | 2030 | fossil_pj | 6.1786 | 1.7028 | -4.4758 |
| CR_ENERGY | BAU | 2030 | other_pj | 16.8824 | 24.9511 | 8.0687 |
| CR_ENERGY | BAU | 2030 | plant_generation_pj | 58.3558 | 58.3558 | -0.0 |
| CR_ENERGY | BAU | 2050 | renewable_share | 0.8941 | 0.9708 | 0.0767 |
| CR_ENERGY | BAU | 2050 | hydro_pj | 35.2918 | 31.6968 | -3.595 |
| CR_ENERGY | BAU | 2050 | fossil_pj | 9.0587 | 2.4968 | -6.5619 |
| CR_ENERGY | BAU | 2050 | other_pj | 41.2074 | 51.3643 | 10.1569 |
| CR_ENERGY | BAU | 2050 | plant_generation_pj | 85.5579 | 85.5579 | 0.0 |
| ECU_Energy | BAU | 2024 | renewable_share | 0.782 | 0.7796 | -0.0024 |
| ECU_Energy | BAU | 2024 | hydro_pj | 96.963 | 96.5667 | -0.3963 |
| ECU_Energy | BAU | 2024 | fossil_pj | 27.7917 | 28.0711 | 0.2794 |
| ECU_Energy | BAU | 2024 | other_pj | 2.7468 | 2.745 | -0.0018 |
| ECU_Energy | BAU | 2024 | plant_generation_pj | 127.5015 | 127.3828 | -0.1187 |
| ECU_Energy | BAU | 2025 | renewable_share | 0.7573 | 0.7553 | -0.002 |
| ECU_Energy | BAU | 2025 | hydro_pj | 91.0498 | 93.5953 | 2.5455 |
| ECU_Energy | BAU | 2025 | fossil_pj | 31.349 | 31.0049 | -0.3441 |
| ECU_Energy | BAU | 2025 | other_pj | 6.7854 | 2.1218 | -4.6636 |
| ECU_Energy | BAU | 2025 | plant_generation_pj | 129.1842 | 126.722 | -2.4622 |
| ECU_Energy | BAU | 2026 | renewable_share | 0.758 | 0.7475 | -0.0105 |
| ECU_Energy | BAU | 2026 | hydro_pj | 91.0299 | 93.4959 | 2.466 |
| ECU_Energy | BAU | 2026 | fossil_pj | 31.5642 | 32.3339 | 0.7697 |
| ECU_Energy | BAU | 2026 | other_pj | 7.8587 | 2.212 | -5.6467 |
| ECU_Energy | BAU | 2026 | plant_generation_pj | 130.4528 | 128.0418 | -2.411 |
| ECU_Energy | BAU | 2030 | renewable_share | 0.7717 | 0.7575 | -0.0142 |
| ECU_Energy | BAU | 2030 | hydro_pj | 92.0289 | 94.5087 | 2.4798 |
| ECU_Energy | BAU | 2030 | fossil_pj | 32.2464 | 33.7913 | 1.5449 |
| ECU_Energy | BAU | 2030 | other_pj | 16.9921 | 11.0448 | -5.9473 |
| ECU_Energy | BAU | 2030 | plant_generation_pj | 141.2674 | 139.3448 | -1.9226 |
| ECU_Energy | BAU | 2050 | renewable_share | 0.8163 | 0.8018 | -0.0145 |
| ECU_Energy | BAU | 2050 | hydro_pj | 90.4942 | 94.0223 | 3.5281 |
| ECU_Energy | BAU | 2050 | fossil_pj | 36.1072 | 39.2361 | 3.1289 |
| ECU_Energy | BAU | 2050 | other_pj | 69.9423 | 64.7375 | -5.2048 |
| ECU_Energy | BAU | 2050 | plant_generation_pj | 196.5437 | 197.9959 | 1.4522 |
| GUA_ENERGY | BAU | 2024 | renewable_share | 0.6772 | 0.6772 | 0.0 |
| GUA_ENERGY | BAU | 2024 | hydro_pj | 19.344 | 19.344 | 0.0 |
| GUA_ENERGY | BAU | 2024 | fossil_pj | 14.0558 | 14.0558 | 0.0 |
| GUA_ENERGY | BAU | 2024 | other_pj | 10.1425 | 10.1425 | 0.0 |
| GUA_ENERGY | BAU | 2024 | plant_generation_pj | 43.5423 | 43.5423 | 0.0 |
| GUA_ENERGY | BAU | 2025 | renewable_share | 0.6431 | 0.6355 | -0.0076 |
| GUA_ENERGY | BAU | 2025 | hydro_pj | 20.3633 | 19.4934 | -0.8699 |
| GUA_ENERGY | BAU | 2025 | fossil_pj | 16.6447 | 16.6551 | 0.0104 |
| GUA_ENERGY | BAU | 2025 | other_pj | 9.6275 | 9.5464 | -0.0811 |
| GUA_ENERGY | BAU | 2025 | plant_generation_pj | 46.6355 | 45.6949 | -0.9406 |
| GUA_ENERGY | BAU | 2026 | renewable_share | 0.6264 | 0.6354 | 0.009 |
| GUA_ENERGY | BAU | 2026 | hydro_pj | 19.8742 | 18.5359 | -1.3383 |
| GUA_ENERGY | BAU | 2026 | fossil_pj | 18.0987 | 17.3132 | -0.7855 |
| GUA_ENERGY | BAU | 2026 | other_pj | 10.4663 | 11.6338 | 1.1675 |
| GUA_ENERGY | BAU | 2026 | plant_generation_pj | 48.4392 | 47.4829 | -0.9563 |
| GUA_ENERGY | BAU | 2030 | renewable_share | 0.6667 | 0.6599 | -0.0068 |
| GUA_ENERGY | BAU | 2030 | hydro_pj | 22.618 | 22.2726 | -0.3454 |
| GUA_ENERGY | BAU | 2030 | fossil_pj | 18.9353 | 18.9141 | -0.0212 |
| GUA_ENERGY | BAU | 2030 | other_pj | 15.2664 | 14.43 | -0.8364 |
| GUA_ENERGY | BAU | 2030 | plant_generation_pj | 56.8197 | 55.6167 | -1.203 |
| GUA_ENERGY | BAU | 2050 | renewable_share | 0.6234 | 0.6239 | 0.0005 |
| GUA_ENERGY | BAU | 2050 | hydro_pj | 25.7564 | 25.4383 | -0.3181 |
| GUA_ENERGY | BAU | 2050 | fossil_pj | 45.9191 | 44.9659 | -0.9532 |
| GUA_ENERGY | BAU | 2050 | other_pj | 50.2562 | 49.167 | -1.0892 |
| GUA_ENERGY | BAU | 2050 | plant_generation_pj | 121.9317 | 119.5712 | -2.3605 |
| HON_ENERGY | BAU | 2024 | renewable_share | 0.5395 | 0.5395 | 0.0 |
| HON_ENERGY | BAU | 2024 | hydro_pj | 13.8032 | 13.8032 | 0.0 |
| HON_ENERGY | BAU | 2024 | fossil_pj | 20.418 | 20.418 | 0.0 |
| HON_ENERGY | BAU | 2024 | other_pj | 10.1196 | 10.1196 | 0.0 |
| HON_ENERGY | BAU | 2024 | plant_generation_pj | 44.3408 | 44.3408 | 0.0 |
| HON_ENERGY | BAU | 2025 | renewable_share | 0.5789 | 0.5663 | -0.0126 |
| HON_ENERGY | BAU | 2025 | hydro_pj | 13.9951 | 13.8212 | -0.1739 |
| HON_ENERGY | BAU | 2025 | fossil_pj | 19.6822 | 20.3877 | 0.7055 |
| HON_ENERGY | BAU | 2025 | other_pj | 13.0582 | 12.8001 | -0.2581 |
| HON_ENERGY | BAU | 2025 | plant_generation_pj | 46.7355 | 47.009 | 0.2735 |
| HON_ENERGY | BAU | 2026 | renewable_share | 0.5564 | 0.5603 | 0.0039 |
| HON_ENERGY | BAU | 2026 | hydro_pj | 13.6753 | 13.7818 | 0.1065 |
| HON_ENERGY | BAU | 2026 | fossil_pj | 21.3744 | 21.2585 | -0.1159 |
| HON_ENERGY | BAU | 2026 | other_pj | 13.1314 | 13.3046 | 0.1732 |
| HON_ENERGY | BAU | 2026 | plant_generation_pj | 48.1811 | 48.3449 | 0.1638 |
| HON_ENERGY | BAU | 2030 | renewable_share | 0.574 | 0.5787 | 0.0047 |
| HON_ENERGY | BAU | 2030 | hydro_pj | 13.6753 | 13.7666 | 0.0913 |
| HON_ENERGY | BAU | 2030 | fossil_pj | 23.4781 | 23.3171 | -0.161 |
| HON_ENERGY | BAU | 2030 | other_pj | 17.9625 | 18.258 | 0.2955 |
| HON_ENERGY | BAU | 2030 | plant_generation_pj | 55.1159 | 55.3417 | 0.2258 |
| HON_ENERGY | BAU | 2050 | renewable_share | 0.6513 | 0.6533 | 0.002 |
| HON_ENERGY | BAU | 2050 | hydro_pj | 13.6584 | 13.6916 | 0.0332 |
| HON_ENERGY | BAU | 2050 | fossil_pj | 35.1853 | 35.2917 | 0.1064 |
| HON_ENERGY | BAU | 2050 | other_pj | 52.06 | 52.8078 | 0.7478 |
| HON_ENERGY | BAU | 2050 | plant_generation_pj | 100.9037 | 101.7911 | 0.8874 |
| JAM_ENERGY | BAU | 2024 | renewable_share | 0.1312 | 0.1312 | 0.0 |
| JAM_ENERGY | BAU | 2024 | hydro_pj | 0.4979 | 0.4979 | 0.0 |
| JAM_ENERGY | BAU | 2024 | fossil_pj | 13.4013 | 13.4013 | 0.0 |
| JAM_ENERGY | BAU | 2024 | other_pj | 1.5255 | 1.5255 | 0.0 |
| JAM_ENERGY | BAU | 2024 | plant_generation_pj | 15.4247 | 15.4247 | 0.0 |
| JAM_ENERGY | BAU | 2025 | renewable_share | 0.1013 | 0.105 | 0.0037 |
| JAM_ENERGY | BAU | 2025 | hydro_pj | 0.3896 | 0.4491 | 0.0595 |
| JAM_ENERGY | BAU | 2025 | fossil_pj | 14.0258 | 13.9516 | -0.0742 |
| JAM_ENERGY | BAU | 2025 | other_pj | 1.1922 | 1.1872 | -0.005 |
| JAM_ENERGY | BAU | 2025 | plant_generation_pj | 15.6076 | 15.5879 | -0.0197 |
| JAM_ENERGY | BAU | 2026 | renewable_share | 0.1013 | 0.1047 | 0.0034 |
| JAM_ENERGY | BAU | 2026 | hydro_pj | 0.3938 | 0.4491 | 0.0553 |
| JAM_ENERGY | BAU | 2026 | fossil_pj | 14.1768 | 14.1064 | -0.0704 |
| JAM_ENERGY | BAU | 2026 | other_pj | 1.205 | 1.2004 | -0.0046 |
| JAM_ENERGY | BAU | 2026 | plant_generation_pj | 15.7756 | 15.7559 | -0.0197 |
| JAM_ENERGY | BAU | 2030 | renewable_share | 0.2407 | 0.2505 | 0.0098 |
| JAM_ENERGY | BAU | 2030 | hydro_pj | 0.9264 | 0.9817 | 0.0553 |
| JAM_ENERGY | BAU | 2030 | fossil_pj | 12.5571 | 12.3204 | -0.2367 |
| JAM_ENERGY | BAU | 2030 | other_pj | 3.0538 | 3.1371 | 0.0833 |
| JAM_ENERGY | BAU | 2030 | plant_generation_pj | 16.5373 | 16.4392 | -0.0981 |
| JAM_ENERGY | BAU | 2050 | renewable_share | 0.2929 | 0.2964 | 0.0035 |
| JAM_ENERGY | BAU | 2050 | hydro_pj | 0.9813 | 1.0344 | 0.0531 |
| JAM_ENERGY | BAU | 2050 | fossil_pj | 14.9529 | 14.8785 | -0.0744 |
| JAM_ENERGY | BAU | 2050 | other_pj | 5.2122 | 5.2335 | 0.0213 |
| JAM_ENERGY | BAU | 2050 | plant_generation_pj | 21.1464 | 21.1464 | 0.0 |
| JAM_TRANSPORT | BAU | 2024 | renewable_share | 0.0 | 0.0 | 0.0 |
| JAM_TRANSPORT | BAU | 2024 | hydro_pj | 0.0 | 0.0 | 0.0 |
| JAM_TRANSPORT | BAU | 2024 | fossil_pj | 0.0 | 0.0 | 0.0 |
| JAM_TRANSPORT | BAU | 2024 | other_pj | 0.0 | 0.0 | 0.0 |
| JAM_TRANSPORT | BAU | 2024 | plant_generation_pj | 0.0 | 0.0 | 0.0 |
| JAM_TRANSPORT | BAU | 2025 | renewable_share | 0.0 | 0.0 | 0.0 |
| JAM_TRANSPORT | BAU | 2025 | hydro_pj | 0.0 | 0.0 | 0.0 |
| JAM_TRANSPORT | BAU | 2025 | fossil_pj | 0.0 | 0.0 | 0.0 |
| JAM_TRANSPORT | BAU | 2025 | other_pj | 0.0 | 0.0 | 0.0 |
| JAM_TRANSPORT | BAU | 2025 | plant_generation_pj | 0.0 | 0.0 | 0.0 |
| JAM_TRANSPORT | BAU | 2026 | renewable_share | 0.0 | 0.0 | 0.0 |
| JAM_TRANSPORT | BAU | 2026 | hydro_pj | 0.0 | 0.0 | 0.0 |
| JAM_TRANSPORT | BAU | 2026 | fossil_pj | 0.0 | 0.0 | 0.0 |
| JAM_TRANSPORT | BAU | 2026 | other_pj | 0.0 | 0.0 | 0.0 |
| JAM_TRANSPORT | BAU | 2026 | plant_generation_pj | 0.0 | 0.0 | 0.0 |
| JAM_TRANSPORT | BAU | 2030 | renewable_share | 0.0 | 0.0 | 0.0 |
| JAM_TRANSPORT | BAU | 2030 | hydro_pj | 0.0 | 0.0 | 0.0 |
| JAM_TRANSPORT | BAU | 2030 | fossil_pj | 0.0 | 0.0 | 0.0 |
| JAM_TRANSPORT | BAU | 2030 | other_pj | 0.0 | 0.0 | 0.0 |
| JAM_TRANSPORT | BAU | 2030 | plant_generation_pj | 0.0 | 0.0 | 0.0 |
| JAM_TRANSPORT | BAU | 2050 | renewable_share | 0.0 | 0.0 | 0.0 |
| JAM_TRANSPORT | BAU | 2050 | hydro_pj | 0.0 | 0.0 | 0.0 |
| JAM_TRANSPORT | BAU | 2050 | fossil_pj | 0.0 | 0.0 | 0.0 |
| JAM_TRANSPORT | BAU | 2050 | other_pj | 0.0 | 0.0 | 0.0 |
| JAM_TRANSPORT | BAU | 2050 | plant_generation_pj | 0.0 | 0.0 | 0.0 |
| RD_ENERGY | BAU | 2024 | renewable_share | 0.1848 | 0.1847 | -0.0001 |
| RD_ENERGY | BAU | 2024 | hydro_pj | 4.1918 | 4.1871 | -0.0047 |
| RD_ENERGY | BAU | 2024 | fossil_pj | 77.4079 | 77.4175 | 0.0096 |
| RD_ENERGY | BAU | 2024 | other_pj | 13.3589 | 13.3546 | -0.0043 |
| RD_ENERGY | BAU | 2024 | plant_generation_pj | 94.9586 | 94.9592 | 0.0006 |
| RD_ENERGY | BAU | 2025 | renewable_share | 0.1765 | 0.1265 | -0.05 |
| RD_ENERGY | BAU | 2025 | hydro_pj | 4.1248 | 5.1676 | 1.0428 |
| RD_ENERGY | BAU | 2025 | fossil_pj | 80.9138 | 86.0365 | 5.1227 |
| RD_ENERGY | BAU | 2025 | other_pj | 13.2129 | 7.2873 | -5.9256 |
| RD_ENERGY | BAU | 2025 | plant_generation_pj | 98.2515 | 98.4914 | 0.2399 |
| RD_ENERGY | BAU | 2026 | renewable_share | 0.1761 | 0.1249 | -0.0512 |
| RD_ENERGY | BAU | 2026 | hydro_pj | 4.2637 | 5.1669 | 0.9032 |
| RD_ENERGY | BAU | 2026 | fossil_pj | 83.6585 | 89.1174 | 5.4589 |
| RD_ENERGY | BAU | 2026 | other_pj | 13.6132 | 7.5483 | -6.0649 |
| RD_ENERGY | BAU | 2026 | plant_generation_pj | 101.5354 | 101.8326 | 0.2972 |
| RD_ENERGY | BAU | 2030 | renewable_share | 0.2084 | 0.1594 | -0.049 |
| RD_ENERGY | BAU | 2030 | hydro_pj | 4.2573 | 5.1608 | 0.9035 |
| RD_ENERGY | BAU | 2030 | fossil_pj | 91.3909 | 97.3873 | 5.9964 |
| RD_ENERGY | BAU | 2030 | other_pj | 19.7988 | 13.3021 | -6.4967 |
| RD_ENERGY | BAU | 2030 | plant_generation_pj | 115.447 | 115.8502 | 0.4032 |
| RD_ENERGY | BAU | 2050 | renewable_share | 0.3525 | 0.3124 | -0.0401 |
| RD_ENERGY | BAU | 2050 | hydro_pj | 4.2219 | 5.1299 | 0.908 |
| RD_ENERGY | BAU | 2050 | fossil_pj | 145.5114 | 155.4203 | 9.9089 |
| RD_ENERGY | BAU | 2050 | other_pj | 75.0028 | 65.4817 | -9.5211 |
| RD_ENERGY | BAU | 2050 | plant_generation_pj | 224.7361 | 226.0319 | 1.2958 |

### gate_counts.csv (LAC_RUN_FIX against this run)

| point | check | cls | lac_run_fix | now | change |
|---|---|---|---|---|---|
| b1 | R8 | WARN | 93 | 93 | 0 |
| b1 | S3 | WARN | 413 | 413 | 0 |
| b1 | S6 | WARN | 514 | 514 | 0 |
| final | R8 | WARN | 73 | 73 | 0 |
| final | S3 | WARN | 383 | 383 | 0 |
| final | S6 | WARN | 510 | 510 | 0 |
| final --stage4 | R8 | WARN | 469 | 469 | 0 |
| final --stage4 | S3 | WARN | 2338 | 2338 | 0 |
| final --stage4 | S6 | WARN | 2894 | 2894 | 0 |
| results | X1 | WARN | 662 | 757 | 95 |
| results | X3 | WARN | 119 | 16 | -103 |
| results | X6 | FAIL | 53 | 0 | -53 |
| results | X8 | FAIL | 2 | 0 | -2 |
| results | X9 | FAIL | 10 | 0 | -10 |

### stage_seconds.csv

| stage | seconds | note |
|---|---|---|
| compile A2 and B1, six energy models | 2174.3 | full_run.py compile, one country after another |
| compile A2 and B1, JAM_TRANSPORT | 187.0 | sector_run.py |
| stage0 | 2914.1 | stage 0 steps (18 S0 solves, collect, tests) |
| stage1 | 10.3 | stage 1, second pass (after the Ecuador boundary fix) |
| stage2 | 12.6 | stage 2, second pass |
| stage3a | 4.1 | stage3_apply and the test, second pass |
| s3_bau | 830.0 | BAU FINAL solves (stage3_run_all.bat BAU) |
| s3_hold | 82.3 | rule 8 on the NDC and LTS FINAL files (stage3_apply.py --hold-base-builds) |
| suite | 18.3 | check suite, point final (base scenarios), the passing run |
| s3_policy | 1650.1 | NDC and LTS FINAL solves (first pass, RD infeasible) |
| s3_cap | 0.7 | stage3_emission_cap |
| s3_results | 294.8 | stage3_results (after the RD NDC and LTS solves again) |
| s3_policy RD again | 316.9 | RD NDC and LTS FINAL solved again after the floor fix (solve seconds) |
| s4_base | 199.7 |  |
| s4_opt | 94.8 |  |
| s4_ltsopt | 147.4 |  |
| s4_fuel_high | 99.3 |  |
| s4_fuel_low | 99.3 |  |
| s4_dry_hydro | 95.7 |  |
| s4_pace | 1.5 |  |
| s4_tables | 1.0 |  |
| s4_base_check | 758.4 |  |
| s4_ltsopt_check | 54.7 |  |
| s4_register | 30.2 |  |
| s4_solves | 5795.1 | OPT, LTSOPT and the 84 cases, three solves at a time |
| s4_suite | 61.5 | check suite, point final --stage4 (first run; the passing run after the R13 fix took about as long) |
| total | 15934.1 | sum of the rows above; the stopped first Stage 1 to 3 pass and the result tables not counted |

### Solves by stage (solve_log.csv)

| stage | step | run | status | solves |
|---|---|---|---|---|
| compile B1 | b1 | final | OPTIMAL | 21 |
| stage 0 | S0 | final | OPTIMAL | 18 |
| stage 3 | FINAL | final | OPTIMAL | 18 |
| stage 3 | FINAL | first hold (replaced: rule 8 floor of a no-limit build) | UNDEFINED | 2 |
| stage 3 | FINAL | launch with a broken path (backslashes lost), not solved | no output | 2 |
| stage 4 | base | final | OPTIMAL | 3 |
| stage 4 | cases | final | OPTIMAL | 84 |
| stage 4 | ltsopt | final | OPTIMAL | 7 |
| stage 4 | opt | final | OPTIMAL | 7 |

## Per country: energy emissions, renewable share, discounted cost (this run / LAC_RUN_FIX)

BAU, NDC, LTS, OPT and LTSOPT; 2024 to 2030, 2035, 2041 and 2050 (before_after.csv). JAM_TRANSPORT has no energy emission label of group energy_report and no power plants, so its cells read n/a.

### Energy emissions, kt CO2 eq (this run / LAC_RUN_FIX)

**CR_ENERGY**

| scenario | 2024 | 2025 | 2026 | 2027 | 2028 | 2029 | 2030 | 2035 | 2041 | 2050 |
|---|---|---|---|---|---|---|---|---|---|---|
| BAU | 10,599.0 / 10,886.5 | 9,035.5 / 10,982.3 | 9,254.2 / 11,214.9 | 9,388.8 / 11,400.6 | 9,528.7 / 11,598.4 | 9,664.6 / 11,788.2 | 9,796.4 / 11,973.4 | 10,534.6 / 12,946.3 | 11,811.9 / 14,453.5 | 13,962.3 / 17,182.9 |
| NDC | 10,599.0 / 10,886.5 | 9,035.5 / 10,982.3 | 9,254.2 / 11,214.9 | 9,057.1 / 9,554.9 | 9,054.4 / 9,568.0 | 9,045.3 / 9,573.6 | 9,030.9 / 9,573.9 | 9,132.7 / 9,742.2 | 10,210.5 / 10,884.1 | 12,007.2 / 12,838.0 |
| LTS | 10,598.9 / 10,886.5 | 9,035.5 / 10,982.3 | 9,254.2 / 11,214.9 | 9,057.2 / 9,555.0 | 9,054.5 / 9,568.2 | 9,045.5 / 9,573.9 | 9,031.2 / 9,574.2 | 9,132.8 / 9,742.3 | 7,633.1 / 7,570.2 | 6,478.3 / 6,415.4 |
| OPT | 10,598.9 / 10,886.5 | 9,035.5 / 10,982.3 | 9,254.2 / 11,214.9 | 8,947.5 / 10,827.3 | 8,654.1 / 10,440.8 | 8,369.1 / 10,055.3 | 8,089.0 / 9,668.5 | 6,963.1 / 7,890.3 | 5,387.2 / 5,324.8 | 3,339.9 / 3,267.0 |
| LTSOPT | 10,598.8 / 10,886.5 | 9,035.5 / 10,982.3 | 9,254.2 / 11,214.4 | 8,734.1 / 9,195.0 | 8,407.0 / 8,844.5 | 8,108.2 / 8,517.7 | 7,807.4 / 8,188.2 | 6,662.9 / 6,868.7 | 5,021.2 / 4,956.9 | 2,998.2 / 2,934.4 |

**ECU_Energy**

| scenario | 2024 | 2025 | 2026 | 2027 | 2028 | 2029 | 2030 | 2035 | 2041 | 2050 |
|---|---|---|---|---|---|---|---|---|---|---|
| BAU | 30,887.6 / 30,748.6 | 33,637.7 / 33,674.6 | 31,193.5 / 31,088.4 | 31,499.7 / 31,376.7 | 31,023.6 / 30,871.7 | 32,603.9 / 32,430.4 | 32,874.1 / 32,653.7 | 37,854.8 / 37,534.7 | 42,611.3 / 42,251.8 | 49,412.2 / 49,019.8 |
| NDC | 30,887.7 / 30,736.0 | 33,637.7 / 33,959.0 | 31,193.5 / 31,368.2 | 30,596.2 / 30,716.1 | 29,647.8 / 29,619.8 | 30,552.3 / 30,425.8 | 30,153.5 / 30,028.2 | 31,080.6 / 30,958.1 | 35,475.8 / 35,318.8 | 41,821.6 / 41,663.4 |
| LTS | 30,887.7 / 30,736.0 | 33,637.7 / 33,959.0 | 31,193.5 / 31,368.2 | 30,596.2 / 30,716.1 | 29,647.8 / 29,619.8 | 30,552.3 / 30,425.8 | 30,153.5 / 30,028.2 | 31,080.6 / 30,958.1 | 31,777.5 / 31,616.4 | 33,325.5 / 33,162.8 |
| OPT | 30,887.7 / 30,748.4 | 33,637.7 / 33,694.7 | 31,193.5 / 31,103.5 | 31,035.3 / 30,977.0 | 30,385.8 / 30,324.8 | 31,643.5 / 31,583.8 | 31,582.2 / 31,522.2 | 35,204.8 / 35,273.2 | 39,704.5 / 39,932.6 | 47,646.5 / 47,358.0 |
| LTSOPT | 30,887.8 / 30,735.8 | 33,637.7 / 33,694.7 | 31,193.5 / 31,103.9 | 30,183.7 / 30,227.5 | 29,056.8 / 29,084.2 | 29,793.1 / 29,806.0 | 29,269.9 / 29,269.8 | 29,550.7 / 29,669.4 | 30,593.2 / 29,701.4 | 33,325.6 / 30,377.6 |

**GUA_ENERGY**

| scenario | 2024 | 2025 | 2026 | 2027 | 2028 | 2029 | 2030 | 2035 | 2041 | 2050 |
|---|---|---|---|---|---|---|---|---|---|---|
| BAU | 21,726.6 / 21,726.6 | 23,500.2 / 23,474.6 | 24,941.9 / 25,183.0 | 26,366.2 / 26,614.2 | 27,766.4 / 28,021.3 | 29,182.2 / 29,444.6 | 28,935.3 / 28,939.0 | 37,465.9 / 37,671.2 | 48,516.6 / 48,848.0 | 68,195.0 / 68,607.6 |
| NDC | 21,726.6 / 21,726.6 | 23,500.2 / 23,474.6 | 24,386.3 / 24,627.4 | 25,564.2 / 25,844.8 | 26,760.4 / 26,905.4 | 27,706.9 / 27,706.4 | 27,480.5 / 27,482.5 | 30,503.6 / 30,503.6 | 37,078.6 / 37,078.6 | 52,698.5 / 52,510.2 |
| LTS | 21,726.6 / 21,726.6 | 23,500.2 / 23,474.6 | 24,386.3 / 24,627.7 | 25,420.9 / 25,701.5 | 26,443.5 / 26,588.6 | 27,185.8 / 27,185.3 | 26,724.7 / 26,726.7 | 30,524.9 / 30,524.9 | 34,278.3 / 34,152.4 | 43,662.9 / 43,463.4 |
| OPT | 21,726.6 / 21,726.6 | 23,500.2 / 23,474.6 | 24,941.9 / 25,258.7 | 25,237.5 / 25,458.2 | 25,499.2 / 25,709.3 | 25,655.8 / 25,854.9 | 24,817.8 / 24,821.4 | 26,658.7 / 26,766.0 | 28,550.6 / 28,612.3 | 41,682.5 / 41,682.5 |
| LTSOPT | 21,726.6 / 21,726.6 | 23,500.2 / 23,474.6 | 24,386.3 / 24,627.8 | 24,457.2 / 24,717.2 | 24,534.5 / 24,658.3 | 24,229.9 / 24,228.2 | 23,194.0 / 23,194.0 | 22,734.6 / 22,733.3 | 24,788.6 / 24,781.5 | 34,687.4 / 34,659.1 |

**HON_ENERGY**

| scenario | 2024 | 2025 | 2026 | 2027 | 2028 | 2029 | 2030 | 2035 | 2041 | 2050 |
|---|---|---|---|---|---|---|---|---|---|---|
| BAU | 11,157.4 / 11,157.4 | 11,198.4 / 11,020.2 | 11,538.0 / 11,510.0 | 11,818.9 / 11,784.8 | 12,113.6 / 12,081.4 | 12,419.3 / 12,380.9 | 12,711.7 / 12,670.8 | 14,238.8 / 14,182.7 | 16,156.5 / 16,076.7 | 19,202.6 / 19,078.0 |
| NDC | 11,157.4 / 11,157.4 | 11,198.5 / 11,020.2 | 11,538.1 / 11,532.3 | 11,567.7 / 11,546.0 | 11,449.3 / 11,421.6 | 11,314.6 / 11,285.3 | 11,152.1 / 11,119.4 | 12,466.5 / 12,421.5 | 14,656.3 / 14,554.5 | 18,519.9 / 18,376.5 |
| LTS | 11,157.4 / 11,157.4 | 11,198.5 / 11,020.2 | 11,538.1 / 11,532.3 | 11,567.7 / 11,546.0 | 11,449.3 / 11,421.6 | 11,314.6 / 11,285.3 | 11,152.1 / 11,119.4 | 12,465.5 / 12,420.5 | 14,205.1 / 14,102.3 | 17,130.6 / 16,990.3 |
| OPT | 11,157.4 / 11,157.4 | 11,198.5 / 11,020.3 | 11,538.1 / 11,510.6 | 11,524.5 / 11,624.2 | 11,422.9 / 11,440.3 | 11,387.3 / 11,393.1 | 11,336.6 / 11,328.2 | 10,855.8 / 10,735.3 | 9,823.7 / 9,810.4 | 10,531.0 / 10,506.6 |
| LTSOPT | 11,157.4 / 11,157.4 | 11,198.5 / 11,020.3 | 11,538.1 / 11,513.9 | 11,384.7 / 11,324.3 | 11,134.7 / 11,025.9 | 10,849.7 / 10,736.9 | 10,452.9 / 10,386.5 | 10,446.1 / 10,338.6 | 9,950.7 / 9,831.2 | 11,212.9 / 11,213.3 |

**JAM_ENERGY**

| scenario | 2024 | 2025 | 2026 | 2027 | 2028 | 2029 | 2030 | 2035 | 2041 | 2050 |
|---|---|---|---|---|---|---|---|---|---|---|
| BAU | 5,351.5 / 5,351.5 | 5,610.7 / 5,470.0 | 5,789.7 / 5,646.7 | 5,820.1 / 5,709.6 | 5,664.9 / 5,567.8 | 5,722.0 / 5,625.2 | 5,804.3 / 5,705.6 | 6,242.4 / 6,133.7 | 6,886.6 / 6,740.0 | 7,849.2 / 7,698.4 |
| NDC | 5,351.5 / 5,351.5 | 5,610.7 / 5,470.0 | 5,789.7 / 5,646.7 | 5,497.4 / 5,497.4 | 5,273.7 / 5,273.7 | 5,059.0 / 5,059.0 | 4,826.8 / 4,826.8 | 4,522.7 / 4,522.7 | 4,834.2 / 4,834.2 | 5,754.8 / 5,754.8 |
| LTS | 5,351.5 / 5,351.5 | 5,610.7 / 5,470.0 | 5,789.7 / 5,646.7 | 5,497.4 / 5,497.4 | 5,273.7 / 5,273.7 | 5,059.0 / 5,059.0 | 4,826.8 / 4,826.8 | 4,522.7 / 4,522.7 | 3,181.2 / 3,181.2 | 1,915.5 / 1,915.5 |
| OPT | 5,351.5 / 5,351.5 | 5,610.7 / 5,470.0 | 5,789.7 / 5,646.7 | 5,677.1 / 5,573.9 | 5,519.2 / 5,429.4 | 5,345.4 / 5,258.8 | 5,278.4 / 5,206.0 | 4,970.7 / 4,927.2 | 4,569.7 / 4,569.7 | 5,467.3 / 5,467.3 |
| LTSOPT | 5,351.5 / 5,351.5 | 5,610.7 / 5,470.0 | 5,789.7 / 5,646.7 | 5,369.2 / 5,369.2 | 5,045.4 / 5,045.4 | 4,760.6 / 4,760.6 | 4,489.5 / 4,489.5 | 3,904.0 / 3,904.0 | 2,853.4 / 2,853.4 | 1,915.5 / 1,915.5 |

**JAM_TRANSPORT**

| scenario | 2024 | 2025 | 2026 | 2027 | 2028 | 2029 | 2030 | 2035 | 2041 | 2050 |
|---|---|---|---|---|---|---|---|---|---|---|
| BAU | n/a / n/a | n/a / n/a | n/a / n/a | n/a / n/a | n/a / n/a | n/a / n/a | n/a / n/a | n/a / n/a | n/a / n/a | n/a / n/a |
| NDC | n/a / n/a | n/a / n/a | n/a / n/a | n/a / n/a | n/a / n/a | n/a / n/a | n/a / n/a | n/a / n/a | n/a / n/a | n/a / n/a |
| LTS | n/a / n/a | n/a / n/a | n/a / n/a | n/a / n/a | n/a / n/a | n/a / n/a | n/a / n/a | n/a / n/a | n/a / n/a | n/a / n/a |
| OPT | n/a / n/a | n/a / n/a | n/a / n/a | n/a / n/a | n/a / n/a | n/a / n/a | n/a / n/a | n/a / n/a | n/a / n/a | n/a / n/a |
| LTSOPT | n/a / n/a | n/a / n/a | n/a / n/a | n/a / n/a | n/a / n/a | n/a / n/a | n/a / n/a | n/a / n/a | n/a / n/a | n/a / n/a |

**RD_ENERGY**

| scenario | 2024 | 2025 | 2026 | 2027 | 2028 | 2029 | 2030 | 2035 | 2041 | 2050 |
|---|---|---|---|---|---|---|---|---|---|---|
| BAU | 25,522.8 / 25,224.1 | 29,905.9 / 29,044.9 | 31,019.0 / 30,100.8 | 31,907.4 / 30,976.2 | 32,814.7 / 31,866.7 | 33,720.3 / 32,755.0 | 34,644.1 / 33,958.9 | 39,377.2 / 38,591.3 | 45,246.9 / 44,024.5 | 54,542.8 / 53,069.7 |
| NDC | 25,522.9 / 25,236.7 | 29,906.0 / 29,030.3 | 31,019.0 / 30,091.3 | 30,936.0 / 30,311.4 | 31,109.3 / 30,786.9 | 31,248.5 / 31,247.0 | 31,365.0 / 32,002.2 | 36,175.9 / 36,397.2 | 42,667.4 / 41,438.1 | 51,324.5 / 49,852.4 |
| LTS | 25,522.8 / 25,232.6 | 29,905.9 / 29,021.2 | 31,019.0 / 30,068.6 | 30,940.0 / 30,316.0 | 31,112.3 / 30,792.7 | 31,248.6 / 31,248.7 | 31,365.0 / 32,002.4 | 36,175.9 / 36,397.4 | 42,248.7 / 40,990.3 | 49,712.7 / 48,115.5 |
| OPT | 25,522.8 / 25,233.2 | 29,905.9 / 29,033.8 | 31,019.0 / 30,079.3 | 30,329.8 / 30,477.3 | 30,882.7 / 30,589.8 | 31,142.5 / 30,685.0 | 31,238.8 / 30,781.8 | 31,623.7 / 31,104.7 | 30,757.0 / 30,217.2 | 42,321.4 / 41,771.7 |
| LTSOPT | 25,522.8 / 25,232.7 | 29,905.9 / 29,021.3 | 31,019.0 / 30,068.7 | 29,555.6 / 29,659.2 | 29,269.8 / 29,476.8 | 29,663.6 / 29,290.8 | 29,399.2 / 29,121.9 | 29,617.6 / 29,010.7 | 27,937.6 / 27,769.3 | 34,475.7 / 34,509.5 |

### Renewable share of power plant generation (this run / LAC_RUN_FIX)

**CR_ENERGY**

| scenario | 2024 | 2025 | 2026 | 2027 | 2028 | 2029 | 2030 | 2035 | 2041 | 2050 |
|---|---|---|---|---|---|---|---|---|---|---|
| BAU | 0.897 / 0.884 | 0.972 / 0.894 | 0.971 / 0.894 | 0.971 / 0.894 | 0.971 / 0.894 | 0.971 / 0.894 | 0.971 / 0.894 | 0.971 / 0.894 | 0.971 / 0.894 | 0.971 / 0.894 |
| NDC | 0.897 / 0.884 | 0.972 / 0.894 | 0.971 / 0.894 | 0.971 / 0.950 | 0.971 / 0.950 | 0.971 / 0.950 | 0.971 / 0.950 | 0.971 / 0.950 | 0.971 / 0.950 | 0.971 / 0.950 |
| LTS | 0.897 / 0.884 | 0.972 / 0.894 | 0.971 / 0.894 | 0.971 / 0.950 | 0.971 / 0.950 | 0.971 / 0.950 | 0.971 / 0.950 | 0.971 / 0.950 | 1.000 / 1.000 | 1.000 / 1.000 |
| OPT | 0.897 / 0.884 | 0.972 / 0.894 | 0.971 / 0.894 | 0.973 / 0.903 | 0.975 / 0.911 | 0.978 / 0.919 | 0.980 / 0.926 | 0.990 / 0.962 | 1.000 / 1.000 | 1.000 / 1.000 |
| LTSOPT | 0.897 / 0.884 | 0.972 / 0.894 | 0.971 / 0.894 | 0.973 / 0.954 | 0.975 / 0.958 | 0.977 / 0.961 | 0.979 / 0.965 | 0.989 / 0.981 | 1.000 / 1.000 | 1.000 / 1.000 |

**ECU_Energy**

| scenario | 2024 | 2025 | 2026 | 2027 | 2028 | 2029 | 2030 | 2035 | 2041 | 2050 |
|---|---|---|---|---|---|---|---|---|---|---|
| BAU | 0.780 / 0.782 | 0.755 / 0.757 | 0.748 / 0.758 | 0.750 / 0.761 | 0.752 / 0.765 | 0.755 / 0.768 | 0.757 / 0.772 | 0.769 / 0.785 | 0.783 / 0.798 | 0.802 / 0.816 |
| NDC | 0.780 / 0.784 | 0.755 / 0.756 | 0.748 / 0.758 | 0.777 / 0.783 | 0.799 / 0.807 | 0.820 / 0.828 | 0.842 / 0.849 | 0.886 / 0.892 | 0.886 / 0.891 | 0.887 / 0.891 |
| LTS | 0.780 / 0.784 | 0.755 / 0.756 | 0.748 / 0.758 | 0.777 / 0.783 | 0.799 / 0.807 | 0.820 / 0.828 | 0.842 / 0.849 | 0.886 / 0.892 | 0.886 / 0.891 | 0.887 / 0.891 |
| OPT | 0.780 / 0.782 | 0.755 / 0.756 | 0.748 / 0.757 | 0.777 / 0.773 | 0.795 / 0.779 | 0.808 / 0.785 | 0.800 / 0.792 | 0.819 / 0.818 | 0.842 / 0.833 | 0.821 / 0.831 |
| LTSOPT | 0.780 / 0.784 | 0.755 / 0.756 | 0.748 / 0.758 | 0.801 / 0.796 | 0.834 / 0.821 | 0.849 / 0.837 | 0.863 / 0.851 | 0.883 / 0.866 | 0.863 / 0.893 | 0.834 / 0.919 |

**GUA_ENERGY**

| scenario | 2024 | 2025 | 2026 | 2027 | 2028 | 2029 | 2030 | 2035 | 2041 | 2050 |
|---|---|---|---|---|---|---|---|---|---|---|
| BAU | 0.677 / 0.677 | 0.635 / 0.643 | 0.635 / 0.626 | 0.639 / 0.629 | 0.643 / 0.634 | 0.646 / 0.638 | 0.660 / 0.667 | 0.626 / 0.625 | 0.578 / 0.575 | 0.624 / 0.623 |
| NDC | 0.677 / 0.677 | 0.635 / 0.643 | 0.635 / 0.626 | 0.639 / 0.628 | 0.642 / 0.642 | 0.658 / 0.662 | 0.683 / 0.690 | 0.796 / 0.802 | 0.801 / 0.808 | 0.801 / 0.808 |
| LTS | 0.677 / 0.677 | 0.635 / 0.643 | 0.635 / 0.626 | 0.639 / 0.628 | 0.642 / 0.642 | 0.658 / 0.662 | 0.683 / 0.690 | 0.796 / 0.802 | 0.801 / 0.808 | 0.801 / 0.800 |
| OPT | 0.677 / 0.677 | 0.635 / 0.643 | 0.635 / 0.626 | 0.726 / 0.714 | 0.764 / 0.754 | 0.788 / 0.780 | 0.809 / 0.808 | 0.879 / 0.874 | 0.941 / 0.937 | 0.951 / 0.951 |
| LTSOPT | 0.677 / 0.677 | 0.635 / 0.643 | 0.635 / 0.626 | 0.715 / 0.707 | 0.752 / 0.747 | 0.781 / 0.781 | 0.808 / 0.808 | 0.925 / 0.925 | 0.975 / 0.976 | 0.977 / 0.978 |

**HON_ENERGY**

| scenario | 2024 | 2025 | 2026 | 2027 | 2028 | 2029 | 2030 | 2035 | 2041 | 2050 |
|---|---|---|---|---|---|---|---|---|---|---|
| BAU | 0.539 / 0.539 | 0.566 / 0.579 | 0.560 / 0.556 | 0.564 / 0.561 | 0.569 / 0.565 | 0.575 / 0.570 | 0.579 / 0.574 | 0.599 / 0.595 | 0.622 / 0.618 | 0.653 / 0.651 |
| NDC | 0.539 / 0.539 | 0.566 / 0.579 | 0.560 / 0.556 | 0.597 / 0.601 | 0.631 / 0.634 | 0.665 / 0.668 | 0.698 / 0.702 | 0.698 / 0.702 | 0.697 / 0.704 | 0.697 / 0.704 |
| LTS | 0.539 / 0.539 | 0.566 / 0.579 | 0.560 / 0.556 | 0.597 / 0.601 | 0.631 / 0.634 | 0.665 / 0.668 | 0.698 / 0.702 | 0.698 / 0.702 | 0.697 / 0.704 | 0.697 / 0.704 |
| OPT | 0.539 / 0.539 | 0.566 / 0.579 | 0.560 / 0.556 | 0.592 / 0.574 | 0.630 / 0.622 | 0.659 / 0.653 | 0.687 / 0.682 | 0.818 / 0.820 | 0.941 / 0.930 | 0.959 / 0.963 |
| LTSOPT | 0.539 / 0.539 | 0.566 / 0.579 | 0.560 / 0.556 | 0.616 / 0.620 | 0.663 / 0.670 | 0.710 / 0.717 | 0.755 / 0.761 | 0.842 / 0.851 | 0.951 / 0.959 | 0.972 / 0.972 |

**JAM_ENERGY**

| scenario | 2024 | 2025 | 2026 | 2027 | 2028 | 2029 | 2030 | 2035 | 2041 | 2050 |
|---|---|---|---|---|---|---|---|---|---|---|
| BAU | 0.131 / 0.131 | 0.105 / 0.101 | 0.105 / 0.101 | 0.159 / 0.146 | 0.244 / 0.234 | 0.253 / 0.243 | 0.251 / 0.241 | 0.240 / 0.231 | 0.230 / 0.232 | 0.296 / 0.293 |
| NDC | 0.131 / 0.131 | 0.105 / 0.101 | 0.105 / 0.101 | 0.201 / 0.201 | 0.301 / 0.301 | 0.400 / 0.400 | 0.500 / 0.500 | 0.631 / 0.632 | 0.631 / 0.638 | 0.630 / 0.630 |
| LTS | 0.131 / 0.131 | 0.105 / 0.101 | 0.105 / 0.101 | 0.201 / 0.201 | 0.301 / 0.301 | 0.400 / 0.400 | 0.500 / 0.500 | 0.631 / 0.632 | 0.910 / 0.910 | 1.000 / 1.000 |
| OPT | 0.131 / 0.131 | 0.105 / 0.100 | 0.105 / 0.100 | 0.214 / 0.200 | 0.305 / 0.294 | 0.398 / 0.389 | 0.450 / 0.439 | 0.696 / 0.690 | 1.000 / 1.000 | 1.000 / 1.000 |
| LTSOPT | 0.131 / 0.131 | 0.105 / 0.100 | 0.105 / 0.100 | 0.253 / 0.253 | 0.393 / 0.393 | 0.520 / 0.520 | 0.633 / 0.633 | 0.852 / 0.852 | 1.000 / 1.000 | 1.000 / 1.000 |

**JAM_TRANSPORT**

| scenario | 2024 | 2025 | 2026 | 2027 | 2028 | 2029 | 2030 | 2035 | 2041 | 2050 |
|---|---|---|---|---|---|---|---|---|---|---|
| BAU | n/a / n/a | n/a / n/a | n/a / n/a | n/a / n/a | n/a / n/a | n/a / n/a | n/a / n/a | n/a / n/a | n/a / n/a | n/a / n/a |
| NDC | n/a / n/a | n/a / n/a | n/a / n/a | n/a / n/a | n/a / n/a | n/a / n/a | n/a / n/a | n/a / n/a | n/a / n/a | n/a / n/a |
| LTS | n/a / n/a | n/a / n/a | n/a / n/a | n/a / n/a | n/a / n/a | n/a / n/a | n/a / n/a | n/a / n/a | n/a / n/a | n/a / n/a |
| OPT | n/a / n/a | n/a / n/a | n/a / n/a | n/a / n/a | n/a / n/a | n/a / n/a | n/a / n/a | n/a / n/a | n/a / n/a | n/a / n/a |
| LTSOPT | n/a / n/a | n/a / n/a | n/a / n/a | n/a / n/a | n/a / n/a | n/a / n/a | n/a / n/a | n/a / n/a | n/a / n/a | n/a / n/a |

**RD_ENERGY**

| scenario | 2024 | 2025 | 2026 | 2027 | 2028 | 2029 | 2030 | 2035 | 2041 | 2050 |
|---|---|---|---|---|---|---|---|---|---|---|
| BAU | 0.185 / 0.185 | 0.127 / 0.176 | 0.125 / 0.176 | 0.134 / 0.184 | 0.142 / 0.192 | 0.151 / 0.200 | 0.159 / 0.208 | 0.201 / 0.247 | 0.247 / 0.291 | 0.312 / 0.352 |
| NDC | 0.185 / 0.185 | 0.127 / 0.178 | 0.125 / 0.178 | 0.151 / 0.190 | 0.178 / 0.204 | 0.205 / 0.217 | 0.231 / 0.231 | 0.231 / 0.247 | 0.247 / 0.291 | 0.312 / 0.352 |
| LTS | 0.185 / 0.185 | 0.127 / 0.179 | 0.125 / 0.178 | 0.151 / 0.190 | 0.178 / 0.204 | 0.205 / 0.217 | 0.231 / 0.231 | 0.231 / 0.247 | 0.247 / 0.291 | 0.312 / 0.352 |
| OPT | 0.185 / 0.185 | 0.127 / 0.177 | 0.125 / 0.178 | 0.197 / 0.194 | 0.210 / 0.210 | 0.220 / 0.223 | 0.229 / 0.233 | 0.244 / 0.262 | 0.309 / 0.324 | 0.388 / 0.385 |
| LTSOPT | 0.185 / 0.185 | 0.127 / 0.177 | 0.125 / 0.177 | 0.204 / 0.202 | 0.228 / 0.224 | 0.249 / 0.244 | 0.267 / 0.260 | 0.282 / 0.296 | 0.362 / 0.375 | 0.473 / 0.465 |

### Discounted cost of the year, M US$ (this run / LAC_RUN_FIX)

**CR_ENERGY**

| scenario | 2024 | 2025 | 2026 | 2027 | 2028 | 2029 | 2030 | 2035 | 2041 | 2050 |
|---|---|---|---|---|---|---|---|---|---|---|
| BAU | 5,578.9 / 5,667.7 | 5,770.0 / 5,835.5 | 4,922.8 / 5,132.9 | 4,338.3 / 4,505.3 | 4,089.8 / 4,270.6 | 3,841.0 / 4,015.6 | 3,581.9 / 3,747.2 | 2,623.5 / 2,743.7 | 1,929.0 / 2,009.3 | 918.1 / 962.2 |
| NDC | 5,578.9 / 5,667.7 | 5,770.0 / 5,835.5 | 4,922.8 / 5,132.9 | 4,607.3 / 4,873.5 | 4,188.8 / 4,228.9 | 3,890.1 / 3,928.3 | 3,587.0 / 3,623.3 | 2,477.8 / 2,505.2 | 1,762.0 / 1,779.6 | 820.7 / 829.0 |
| LTS | 5,578.9 / 5,667.7 | 5,770.0 / 5,835.5 | 4,922.8 / 5,132.9 | 4,607.2 / 4,873.4 | 4,188.8 / 4,228.8 | 3,890.0 / 3,927.1 | 3,587.0 / 3,624.3 | 2,478.0 / 2,505.4 | 1,661.6 / 1,659.5 | 617.6 / 612.4 |
| OPT | 5,578.9 / 5,667.8 | 5,770.0 / 5,835.5 | 4,922.8 / 5,132.9 | 4,560.5 / 4,754.4 | 4,151.2 / 4,444.6 | 3,852.7 / 4,025.4 | 3,528.2 / 3,651.2 | 2,234.5 / 2,289.2 | 1,405.7 / 1,410.3 | 367.6 / 363.2 |
| LTSOPT | 5,578.8 / 5,667.8 | 5,770.0 / 5,835.5 | 4,922.8 / 5,135.7 | 4,753.9 / 5,042.6 | 4,220.2 / 4,375.3 | 3,830.0 / 3,933.1 | 3,532.3 / 3,566.3 | 2,186.6 / 2,201.4 | 1,370.7 / 1,370.3 | 356.6 / 352.2 |

**ECU_Energy**

| scenario | 2024 | 2025 | 2026 | 2027 | 2028 | 2029 | 2030 | 2035 | 2041 | 2050 |
|---|---|---|---|---|---|---|---|---|---|---|
| BAU | 9,706.6 / 9,703.3 | 14,434.1 / 7,656.9 | 7,922.0 / 7,718.5 | 7,531.7 / 7,267.2 | 6,876.7 / 6,697.0 | 6,178.6 / 6,021.0 | 5,623.6 / 5,467.2 | 3,478.3 / 3,359.8 | 1,861.0 / 1,797.3 | 706.4 / 685.7 |
| NDC | 9,706.6 / 9,703.5 | 14,434.1 / 7,652.6 | 7,922.0 / 7,731.5 | 7,702.6 / 7,478.4 | 6,953.1 / 6,729.4 | 6,216.5 / 6,001.0 | 5,641.9 / 5,385.0 | 3,140.8 / 3,026.4 | 1,682.4 / 1,620.8 | 639.0 / 619.5 |
| LTS | 9,706.6 / 9,703.5 | 14,434.1 / 7,652.6 | 7,922.0 / 7,731.5 | 7,702.6 / 7,478.4 | 6,953.1 / 6,729.4 | 6,216.5 / 6,001.0 | 5,641.9 / 5,385.0 | 3,140.8 / 3,026.4 | 1,587.9 / 1,524.3 | 559.3 / 539.4 |
| OPT | 9,706.6 / 9,703.3 | 14,434.1 / 7,644.1 | 7,922.0 / 7,723.3 | 7,337.7 / 7,226.6 | 6,732.2 / 6,593.9 | 6,035.8 / 5,908.8 | 5,419.4 / 5,319.9 | 3,288.3 / 3,218.3 | 1,732.3 / 1,693.3 | 665.7 / 651.3 |
| LTSOPT | 9,706.5 / 9,710.4 | 14,434.0 / 7,652.1 | 7,921.9 / 7,729.5 | 7,605.1 / 7,405.2 | 6,769.4 / 6,620.3 | 5,991.2 / 5,844.1 | 5,381.1 / 5,202.1 | 3,005.2 / 2,933.0 | 1,492.4 / 1,461.2 | 532.8 / 514.5 |

**GUA_ENERGY**

| scenario | 2024 | 2025 | 2026 | 2027 | 2028 | 2029 | 2030 | 2035 | 2041 | 2050 |
|---|---|---|---|---|---|---|---|---|---|---|
| BAU | 10,484.5 / 10,484.5 | 11,460.5 / 11,333.1 | 12,625.3 / 12,607.7 | 12,523.8 / 12,490.1 | 12,023.8 / 12,007.5 | 11,563.4 / 11,550.7 | 11,978.7 / 11,963.5 | 8,890.2 / 8,879.6 | 6,391.3 / 6,386.1 | 3,510.7 / 3,504.8 |
| NDC | 10,484.5 / 10,484.5 | 11,460.5 / 11,333.1 | 12,626.4 / 12,608.9 | 13,101.1 / 13,269.8 | 12,352.5 / 12,367.2 | 11,869.7 / 11,839.2 | 12,159.9 / 12,147.0 | 8,594.5 / 8,587.6 | 5,527.3 / 5,516.4 | 2,966.6 / 2,962.6 |
| LTS | 10,484.5 / 10,484.5 | 11,460.5 / 11,333.1 | 12,626.4 / 12,608.1 | 13,221.4 / 13,391.0 | 12,478.2 / 12,492.8 | 11,998.3 / 11,967.8 | 12,288.1 / 12,275.2 | 8,478.7 / 8,471.7 | 6,198.2 / 6,188.4 | 2,394.5 / 6,955,760.0 |
| OPT | 10,484.5 / 10,484.5 | 11,460.5 / 11,333.1 | 12,625.3 / 12,619.7 | 12,641.8 / 12,678.2 | 11,407.9 / 11,406.2 | 10,630.0 / 10,648.4 | 10,810.5 / 10,802.6 | 7,152.1 / 7,127.7 | 4,622.2 / 4,623.0 | 2,164.6 / 2,164.9 |
| LTSOPT | 10,484.5 / 10,484.5 | 11,460.5 / 11,333.1 | 12,626.4 / 12,608.9 | 13,120.3 / 13,159.3 | 11,843.1 / 11,860.5 | 10,950.7 / 10,930.1 | 10,935.1 / 10,942.2 | 6,880.1 / 6,877.4 | 4,383.8 / 4,382.3 | 2,010.7 / 2,008.2 |

**HON_ENERGY**

| scenario | 2024 | 2025 | 2026 | 2027 | 2028 | 2029 | 2030 | 2035 | 2041 | 2050 |
|---|---|---|---|---|---|---|---|---|---|---|
| BAU | 2,623.8 / 2,623.8 | 2,536.5 / 2,498.7 | 2,313.2 / 2,232.7 | 1,992.0 / 2,003.6 | 1,821.3 / 1,824.5 | 1,749.9 / 1,755.6 | 1,567.5 / 1,573.0 | 970.1 / 972.1 | 622.7 / 623.7 | 170.6 / 170.5 |
| NDC | 2,623.8 / 2,623.8 | 2,536.5 / 2,498.7 | 2,313.2 / 2,238.4 | 2,260.0 / 2,238.0 | 1,992.2 / 1,971.0 | 1,835.0 / 1,825.8 | 1,670.3 / 1,666.2 | 1,001.3 / 1,004.3 | 599.0 / 603.8 | 171.5 / 170.5 |
| LTS | 2,623.8 / 2,623.8 | 2,536.5 / 2,498.7 | 2,313.2 / 2,238.4 | 2,260.0 / 2,238.0 | 1,992.2 / 1,971.0 | 1,835.0 / 1,825.8 | 1,670.3 / 1,666.2 | 1,001.3 / 1,004.3 | 597.6 / 597.2 | 159.2 / 158.2 |
| OPT | 2,623.8 / 2,623.8 | 2,536.5 / 2,498.7 | 2,313.2 / 2,232.9 | 2,032.0 / 2,034.8 | 1,897.0 / 1,927.8 | 1,714.2 / 1,738.2 | 1,557.7 / 1,567.1 | 919.9 / 921.8 | 550.0 / 549.5 | 126.7 / 126.3 |
| LTSOPT | 2,623.8 / 2,623.8 | 2,536.5 / 2,498.7 | 2,313.2 / 2,234.4 | 2,301.3 / 2,280.2 | 1,952.8 / 1,978.7 | 1,751.8 / 1,751.9 | 1,663.3 / 1,642.1 | 880.0 / 908.3 | 543.4 / 544.7 | 129.0 / 128.6 |

**JAM_ENERGY**

| scenario | 2024 | 2025 | 2026 | 2027 | 2028 | 2029 | 2030 | 2035 | 2041 | 2050 |
|---|---|---|---|---|---|---|---|---|---|---|
| BAU | 1,897.9 / 1,897.9 | 2,318.5 / 2,051.2 | 1,894.9 / 1,876.6 | 1,786.2 / 1,782.6 | 1,571.4 / 1,566.0 | 1,366.6 / 1,363.8 | 1,249.6 / 1,249.0 | 788.0 / 794.5 | 1,564.4 / 1,568.8 | 460.9 / 464.3 |
| NDC | 1,897.9 / 1,897.9 | 2,318.5 / 2,051.2 | 1,894.9 / 1,876.6 | 1,792.8 / 1,854.2 | 1,609.6 / 1,607.5 | 1,439.0 / 1,439.4 | 1,262.8 / 1,261.2 | 695.0 / 693.9 | 1,532.7 / 1,532.1 | 439.7 / 439.7 |
| LTS | 1,897.9 / 1,897.9 | 2,318.5 / 2,051.2 | 1,894.9 / 1,876.6 | 1,792.8 / 1,854.2 | 1,609.6 / 1,607.5 | 1,439.0 / 1,439.4 | 1,262.8 / 1,261.2 | 695.0 / 693.9 | 1,487.6 / 1,487.0 | 387.1 / 387.1 |
| OPT | 1,897.9 / 1,897.9 | 2,318.5 / 2,051.2 | 1,894.9 / 1,876.6 | 1,773.4 / 1,757.0 | 1,563.6 / 1,560.6 | 1,429.6 / 1,428.4 | 1,264.9 / 1,261.5 | 748.9 / 750.8 | 1,507.5 / 1,506.6 | 428.0 / 427.9 |
| LTSOPT | 1,897.9 / 1,897.9 | 2,318.5 / 2,051.2 | 1,894.9 / 1,876.6 | 1,807.8 / 1,858.3 | 1,619.4 / 1,617.0 | 1,453.5 / 1,451.3 | 1,264.4 / 1,262.4 | 682.8 / 681.5 | 1,470.7 / 1,469.9 | 380.2 / 380.2 |

**JAM_TRANSPORT**

| scenario | 2024 | 2025 | 2026 | 2027 | 2028 | 2029 | 2030 | 2035 | 2041 | 2050 |
|---|---|---|---|---|---|---|---|---|---|---|
| BAU | 2,680.2 / 2,680.2 | 2,703.1 / 2,703.1 | 2,566.8 / 2,566.8 | 2,471.2 / 2,471.2 | 2,378.1 / 2,378.1 | 2,291.7 / 2,291.7 | 2,275.0 / 2,275.0 | 1,929.4 / 1,929.4 | 1,899.7 / 1,899.7 | 1,248.9 / 1,248.9 |
| NDC | 2,680.2 / 2,680.2 | 2,703.1 / 2,703.1 | 2,566.8 / 2,566.8 | 2,502.9 / 2,502.9 | 2,372.1 / 2,372.1 | 2,247.0 / 2,247.0 | 2,185.4 / 2,185.4 | 1,672.1 / 1,672.1 | 1,530.3 / 1,530.3 | 963.7 / 963.7 |
| LTS | 2,680.2 / 2,680.2 | 2,703.1 / 2,703.1 | 2,566.8 / 2,566.8 | 2,509.4 / 2,509.4 | 2,375.5 / 2,375.5 | 2,242.8 / 2,242.8 | 2,195.7 / 2,195.7 | 1,690.1 / 1,690.1 | 1,456.4 / 1,456.4 | 606.5 / 606.5 |
| OPT | 2,680.2 / 2,680.2 | 2,703.1 / 2,703.1 | 2,566.8 / 2,566.8 | 2,471.2 / 2,471.2 | 2,378.1 / 2,378.1 | 2,291.7 / 2,291.7 | 2,275.0 / 2,275.0 | 1,929.4 / 1,929.4 | 1,899.7 / 1,899.7 | 1,248.9 / 1,248.9 |
| LTSOPT | 2,680.2 / 2,680.2 | 2,703.1 / 2,703.1 | 2,566.8 / 2,566.8 | 2,509.4 / 2,509.4 | 2,375.5 / 2,375.5 | 2,242.8 / 2,242.8 | 2,195.7 / 2,195.7 | 1,690.1 / 1,690.1 | 1,456.4 / 1,456.4 | 606.5 / 606.5 |

**RD_ENERGY**

| scenario | 2024 | 2025 | 2026 | 2027 | 2028 | 2029 | 2030 | 2035 | 2041 | 2050 |
|---|---|---|---|---|---|---|---|---|---|---|
| BAU | 6,945.5 / 6,945.4 | 7,036.8 / 6,261.5 | 6,382.8 / 6,259.9 | 6,157.3 / 6,168.8 | 5,950.4 / 6,004.0 | 5,742.9 / 5,789.6 | 5,520.0 / 5,527.8 | 4,149.9 / 4,129.6 | 2,978.8 / 2,931.8 | 1,318.5 / 1,280.6 |
| NDC | 6,945.5 / 6,948.2 | 7,036.8 / 6,258.9 | 6,382.8 / 6,264.8 | 6,600.8 / 6,487.2 | 6,202.8 / 6,237.7 | 5,855.0 / 5,898.3 | 5,515.8 / 5,567.8 | 4,078.0 / 4,082.4 | 2,743.1 / 2,698.8 | 1,179.7 / 1,141.3 |
| LTS | 6,945.5 / 6,950.0 | 7,036.8 / 6,286.6 | 6,382.8 / 6,289.4 | 6,597.5 / 6,430.0 | 6,204.4 / 6,231.9 | 5,857.3 / 5,901.5 | 5,516.2 / 5,568.7 | 4,078.2 / 4,084.7 | 2,752.4 / 2,703.5 | 1,045.3 / 1,003.7 |
| OPT | 6,945.5 / 6,950.9 | 7,036.8 / 6,257.4 | 6,382.8 / 6,212.7 | 5,849.3 / 5,964.9 | 5,565.5 / 5,648.2 | 5,366.4 / 5,358.5 | 5,065.9 / 5,023.5 | 3,586.7 / 3,550.2 | 2,376.1 / 2,347.5 | 949.8 / 939.9 |
| LTSOPT | 6,945.4 / 6,949.4 | 7,036.8 / 6,263.9 | 6,382.8 / 6,221.8 | 6,310.2 / 6,353.2 | 5,922.1 / 5,919.7 | 5,497.2 / 5,515.8 | 5,088.9 / 5,086.6 | 3,459.0 / 3,434.9 | 2,252.2 / 2,222.3 | 890.8 / 881.0 |

### smoothness.csv, BAU and OPT

| model | scenario | series | rank | from | to | from value | to value | change share |
|---|---|---|---|---|---|---|---|---|
| CR_ENERGY | BAU | energy_emissions_kt | 1 | 2024 | 2025 | 1.06e+04 | 9036 | -0.147514 |
| CR_ENERGY | BAU | energy_emissions_kt | 2 | 2025 | 2026 | 9036 | 9254 | 0.024205 |
| CR_ENERGY | BAU | energy_emissions_kt | 3 | 2035 | 2036 | 1.053e+04 | 1.074e+04 | 0.019953 |
| CR_ENERGY | BAU | gen_pj_geothermal | 1 | 2024 | 2025 | 5.326 | 8.822 | 0.656509 |
| CR_ENERGY | BAU | gen_pj_geothermal | 2 | 2025 | 2026 | 8.822 | 9.46 | 0.072271 |
| CR_ENERGY | BAU | gen_pj_geothermal | 3 | 2041 | 2042 | 9.46 | 9.458 | -0.000159 |
| CR_ENERGY | BAU | gen_pj_hydro | 1 | 2024 | 2025 | 31.75 | 31.7 | -0.001468 |
| CR_ENERGY | BAU | gen_pj_hydro | 2 | 2041 | 2042 | 31.7 | 31.7 | -0.000151 |
| CR_ENERGY | BAU | gen_pj_hydro | 3 | 2043 | 2044 | 31.7 | 31.7 | -3.8e-05 |
| CR_ENERGY | BAU | gen_pj_oil products | 1 | 2024 | 2025 | 5.003 | 1.435 | -0.713238 |
| CR_ENERGY | BAU | gen_pj_oil products | 2 | 2025 | 2026 | 1.435 | 1.538 | 0.07228 |
| CR_ENERGY | BAU | gen_pj_oil products | 3 | 2027 | 2028 | 1.577 | 1.621 | 0.027959 |
| CR_ENERGY | BAU | gen_pj_wind | 1 | 2024 | 2025 | 5.386 | 8.854 | 0.64391 |
| CR_ENERGY | BAU | gen_pj_wind | 2 | 2027 | 2028 | 10.78 | 12.24 | 0.135371 |
| CR_ENERGY | BAU | gen_pj_wind | 3 | 2026 | 2027 | 9.494 | 10.78 | 0.135284 |
| CR_ENERGY | OPT | energy_emissions_kt | 1 | 2024 | 2025 | 1.06e+04 | 9036 | -0.147506 |
| CR_ENERGY | OPT | energy_emissions_kt | 2 | 2041 | 2042 | 5387 | 4920 | -0.086817 |
| CR_ENERGY | OPT | energy_emissions_kt | 3 | 2042 | 2043 | 4920 | 4523 | -0.080598 |
| CR_ENERGY | OPT | gen_pj_geothermal | 1 | 2024 | 2025 | 5.326 | 8.822 | 0.656509 |
| CR_ENERGY | OPT | gen_pj_geothermal | 2 | 2025 | 2026 | 8.822 | 9.46 | 0.072271 |
| CR_ENERGY | OPT | gen_pj_geothermal | 3 | 2027 | 2028 | 9.46 | 9.507 | 0.005011 |
| CR_ENERGY | OPT | gen_pj_hydro | 1 | 2027 | 2028 | 32.96 | 34.81 | 0.056207 |
| CR_ENERGY | OPT | gen_pj_hydro | 2 | 2026 | 2027 | 31.7 | 32.96 | 0.039678 |
| CR_ENERGY | OPT | gen_pj_hydro | 3 | 2028 | 2029 | 34.81 | 35.24 | 0.012176 |
| CR_ENERGY | OPT | gen_pj_oil products | 1 | 2024 | 2025 | 5.003 | 1.435 | -0.713232 |
| CR_ENERGY | OPT | gen_pj_oil products | 2 | 2032 | 2033 | 1.066 | 0.9669 | -0.092964 |
| CR_ENERGY | OPT | gen_pj_oil products | 3 | 2031 | 2032 | 1.16 | 1.066 | -0.080717 |
| CR_ENERGY | OPT | gen_pj_wind | 1 | 2024 | 2025 | 5.386 | 8.854 | 0.64391 |
| CR_ENERGY | OPT | gen_pj_wind | 2 | 2029 | 2030 | 12.46 | 14.75 | 0.183872 |
| CR_ENERGY | OPT | gen_pj_wind | 3 | 2028 | 2029 | 10.61 | 12.46 | 0.174384 |
| RD_ENERGY | BAU | energy_emissions_kt | 1 | 2024 | 2025 | 2.552e+04 | 2.991e+04 | 0.171733 |
| RD_ENERGY | BAU | energy_emissions_kt | 2 | 2025 | 2026 | 2.991e+04 | 3.102e+04 | 0.03722 |
| RD_ENERGY | BAU | energy_emissions_kt | 3 | 2026 | 2027 | 3.102e+04 | 3.191e+04 | 0.028641 |
| RD_ENERGY | BAU | gen_pj_bioenergy | 1 | 2024 | 2025 | 1.056 | 0.8881 | -0.159315 |
| RD_ENERGY | BAU | gen_pj_coal and petcoke | 1 | 2024 | 2025 | 26.71 | 24.03 | -0.100516 |
| RD_ENERGY | BAU | gen_pj_coal and petcoke | 2 | 2025 | 2026 | 24.03 | 24.89 | 0.035807 |
| RD_ENERGY | BAU | gen_pj_coal and petcoke | 3 | 2049 | 2050 | 42.4 | 43.4 | 0.02368 |
| RD_ENERGY | BAU | gen_pj_hydro | 1 | 2024 | 2025 | 4.187 | 5.168 | 0.234172 |
| RD_ENERGY | BAU | gen_pj_hydro | 2 | 2048 | 2049 | 5.134 | 5.131 | -0.000643 |
| RD_ENERGY | BAU | gen_pj_hydro | 3 | 2046 | 2047 | 5.138 | 5.136 | -0.000428 |
| RD_ENERGY | BAU | gen_pj_natural gas | 1 | 2024 | 2025 | 31.09 | 36 | 0.158085 |
| RD_ENERGY | BAU | gen_pj_natural gas | 2 | 2025 | 2026 | 36 | 37.29 | 0.035808 |
| RD_ENERGY | BAU | gen_pj_natural gas | 3 | 2049 | 2050 | 63.53 | 65.03 | 0.023681 |
| RD_ENERGY | BAU | gen_pj_oil products | 1 | 2024 | 2025 | 19.62 | 26.01 | 0.325666 |
| RD_ENERGY | BAU | gen_pj_oil products | 2 | 2025 | 2026 | 26.01 | 26.94 | 0.035813 |
| RD_ENERGY | BAU | gen_pj_oil products | 3 | 2049 | 2050 | 45.9 | 46.99 | 0.02368 |
| RD_ENERGY | BAU | gen_pj_solar | 1 | 2024 | 2025 | 8.235 | 2.233 | -0.728806 |
| RD_ENERGY | BAU | gen_pj_solar | 2 | 2026 | 2027 | 2.313 | 2.785 | 0.204133 |
| RD_ENERGY | BAU | gen_pj_solar | 3 | 2027 | 2028 | 2.785 | 3.273 | 0.175235 |
| RD_ENERGY | BAU | gen_pj_wind | 1 | 2026 | 2027 | 4.315 | 5.196 | 0.204116 |
| RD_ENERGY | BAU | gen_pj_wind | 2 | 2027 | 2028 | 5.196 | 6.107 | 0.17525 |
| RD_ENERGY | BAU | gen_pj_wind | 3 | 2028 | 2029 | 6.107 | 7.061 | 0.156372 |
| RD_ENERGY | OPT | energy_emissions_kt | 1 | 2024 | 2025 | 2.552e+04 | 2.991e+04 | 0.171733 |
| RD_ENERGY | OPT | energy_emissions_kt | 2 | 2044 | 2045 | 3.324e+04 | 3.537e+04 | 0.064042 |
| RD_ENERGY | OPT | energy_emissions_kt | 3 | 2043 | 2044 | 3.155e+04 | 3.324e+04 | 0.05362 |
| RD_ENERGY | OPT | gen_pj_bioenergy | 1 | 2024 | 2025 | 1.056 | 0.8881 | -0.159315 |
| RD_ENERGY | OPT | gen_pj_coal and petcoke | 1 | 2044 | 2045 | 37.63 | 46.37 | 0.232156 |
| RD_ENERGY | OPT | gen_pj_coal and petcoke | 2 | 2043 | 2044 | 31.86 | 37.63 | 0.181264 |
| RD_ENERGY | OPT | gen_pj_coal and petcoke | 3 | 2040 | 2041 | 26.71 | 30.02 | 0.123982 |
| RD_ENERGY | OPT | gen_pj_hydro | 1 | 2024 | 2025 | 4.187 | 5.168 | 0.234172 |
| RD_ENERGY | OPT | gen_pj_hydro | 2 | 2026 | 2027 | 5.167 | 5.823 | 0.126923 |
| RD_ENERGY | OPT | gen_pj_hydro | 3 | 2027 | 2028 | 5.823 | 6.467 | 0.110653 |
| RD_ENERGY | OPT | gen_pj_natural gas | 1 | 2024 | 2025 | 31.09 | 36 | 0.158085 |
| RD_ENERGY | OPT | gen_pj_natural gas | 2 | 2033 | 2034 | 60.13 | 68.05 | 0.131589 |
| RD_ENERGY | OPT | gen_pj_natural gas | 3 | 2032 | 2033 | 53.67 | 60.13 | 0.120498 |
| RD_ENERGY | OPT | gen_pj_oil products | 1 | 2040 | 2041 | 2.479 | 0 | -1.0 |
| RD_ENERGY | OPT | gen_pj_oil products | 2 | 2039 | 2040 | 4.844 | 2.479 | -0.488192 |
| RD_ENERGY | OPT | gen_pj_oil products | 3 | 2024 | 2025 | 19.62 | 26.01 | 0.325666 |
| RD_ENERGY | OPT | gen_pj_solar | 1 | 2026 | 2027 | 2.313 | 9.289 | 3.015649 |
| RD_ENERGY | OPT | gen_pj_solar | 2 | 2024 | 2025 | 8.235 | 2.233 | -0.728806 |
| RD_ENERGY | OPT | gen_pj_solar | 3 | 2027 | 2028 | 9.289 | 10.49 | 0.128765 |
| RD_ENERGY | OPT | gen_pj_wind | 1 | 2038 | 2039 | 6.146 | 9.899 | 0.610546 |
| RD_ENERGY | OPT | gen_pj_wind | 2 | 2039 | 2040 | 9.899 | 13.65 | 0.379093 |
| RD_ENERGY | OPT | gen_pj_wind | 3 | 2040 | 2041 | 13.65 | 17.4 | 0.274886 |
| ECU_Energy | BAU | energy_emissions_kt | 1 | 2024 | 2025 | 3.089e+04 | 3.364e+04 | 0.089036 |
| ECU_Energy | BAU | energy_emissions_kt | 2 | 2025 | 2026 | 3.364e+04 | 3.119e+04 | -0.072663 |
| ECU_Energy | BAU | energy_emissions_kt | 3 | 2028 | 2029 | 3.102e+04 | 3.26e+04 | 0.050939 |
| ECU_Energy | BAU | gen_pj_bioenergy | 1 | 2024 | 2025 | 1.815 | 1.627 | -0.103549 |
| ECU_Energy | BAU | gen_pj_bioenergy | 2 | 2025 | 2026 | 1.627 | 1.696 | 0.042479 |
| ECU_Energy | BAU | gen_pj_bioenergy | 3 | 2033 | 2034 | 1.691 | 1.69 | -0.000473 |
| ECU_Energy | BAU | gen_pj_hydro | 1 | 2024 | 2025 | 96.57 | 93.6 | -0.03077 |
| ECU_Energy | BAU | gen_pj_hydro | 2 | 2026 | 2027 | 93.5 | 94.59 | 0.011665 |
| ECU_Energy | BAU | gen_pj_hydro | 3 | 2025 | 2026 | 93.6 | 93.5 | -0.001062 |
| ECU_Energy | BAU | gen_pj_natural gas | 1 | 2024 | 2025 | 3.637 | 6.592 | 0.812615 |
| ECU_Energy | BAU | gen_pj_natural gas | 2 | 2025 | 2026 | 6.592 | 6.873 | 0.042534 |
| ECU_Energy | BAU | gen_pj_natural gas | 3 | 2027 | 2028 | 6.947 | 7.059 | 0.01618 |
| ECU_Energy | BAU | gen_pj_oil products | 1 | 2025 | 2026 | 24.41 | 25.46 | 0.042953 |
| ECU_Energy | BAU | gen_pj_oil products | 2 | 2027 | 2028 | 25.74 | 26.14 | 0.015608 |
| ECU_Energy | BAU | gen_pj_oil products | 3 | 2031 | 2032 | 26.87 | 27.24 | 0.013727 |
| ECU_Energy | BAU | gen_pj_solar | 1 | 2027 | 2028 | 0.5062 | 1.338 | 1.642631 |
| ECU_Energy | BAU | gen_pj_solar | 2 | 2029 | 2030 | 1.879 | 2.655 | 0.412804 |
| ECU_Energy | BAU | gen_pj_solar | 3 | 2028 | 2029 | 1.338 | 1.879 | 0.404725 |
| ECU_Energy | BAU | gen_pj_wind | 1 | 2026 | 2027 | 0.3728 | 1.247 | 2.34603 |
| ECU_Energy | BAU | gen_pj_wind | 2 | 2027 | 2028 | 1.247 | 3.341 | 1.678451 |
| ECU_Energy | BAU | gen_pj_wind | 3 | 2029 | 2030 | 4.68 | 6.697 | 0.43087 |
| ECU_Energy | OPT | energy_emissions_kt | 1 | 2024 | 2025 | 3.089e+04 | 3.364e+04 | 0.089032 |
| ECU_Energy | OPT | energy_emissions_kt | 2 | 2025 | 2026 | 3.364e+04 | 3.119e+04 | -0.072663 |
| ECU_Energy | OPT | energy_emissions_kt | 3 | 2028 | 2029 | 3.039e+04 | 3.164e+04 | 0.041391 |
| ECU_Energy | OPT | gen_pj_bioenergy | 1 | 2024 | 2025 | 1.815 | 1.627 | -0.103549 |
| ECU_Energy | OPT | gen_pj_bioenergy | 2 | 2025 | 2026 | 1.627 | 1.696 | 0.042479 |
| ECU_Energy | OPT | gen_pj_bioenergy | 3 | 2030 | 2031 | 1.676 | 1.636 | -0.023922 |
| ECU_Energy | OPT | gen_pj_hydro | 1 | 2026 | 2027 | 93.5 | 98.18 | 0.05014 |
| ECU_Energy | OPT | gen_pj_hydro | 2 | 2035 | 2036 | 110.5 | 114.2 | 0.033675 |
| ECU_Energy | OPT | gen_pj_hydro | 3 | 2024 | 2025 | 96.57 | 93.6 | -0.030766 |
| ECU_Energy | OPT | gen_pj_natural gas | 1 | 2024 | 2025 | 3.638 | 6.592 | 0.812316 |
| ECU_Energy | OPT | gen_pj_natural gas | 2 | 2029 | 2030 | 6.054 | 9.08 | 0.499843 |
| ECU_Energy | OPT | gen_pj_natural gas | 3 | 2030 | 2031 | 9.08 | 11.31 | 0.245743 |
| ECU_Energy | OPT | gen_pj_oil products | 1 | 2040 | 2041 | 1.873 | 0 | -1.0 |
| ECU_Energy | OPT | gen_pj_oil products | 2 | 2039 | 2040 | 3.71 | 1.873 | -0.495108 |
| ECU_Energy | OPT | gen_pj_oil products | 3 | 2038 | 2039 | 5.522 | 3.71 | -0.328185 |
| ECU_Energy | OPT | gen_pj_solar | 1 | 2027 | 2028 | 0.5086 | 1.162 | 1.28549 |
| ECU_Energy | OPT | gen_pj_solar | 2 | 2030 | 2031 | 1.958 | 2.795 | 0.427324 |
| ECU_Energy | OPT | gen_pj_solar | 3 | 2028 | 2029 | 1.162 | 1.511 | 0.300241 |
| ECU_Energy | OPT | gen_pj_wind | 1 | 2026 | 2027 | 0.3728 | 1.168 | 2.133584 |
| ECU_Energy | OPT | gen_pj_wind | 2 | 2027 | 2028 | 1.168 | 2.891 | 1.474662 |
| ECU_Energy | OPT | gen_pj_wind | 3 | 2029 | 2030 | 3.735 | 4.896 | 0.310818 |
| GUA_ENERGY | BAU | energy_emissions_kt | 1 | 2024 | 2025 | 2.173e+04 | 2.35e+04 | 0.081633 |
| GUA_ENERGY | BAU | energy_emissions_kt | 2 | 2030 | 2031 | 2.894e+04 | 3.097e+04 | 0.070277 |
| GUA_ENERGY | BAU | energy_emissions_kt | 3 | 2025 | 2026 | 2.35e+04 | 2.494e+04 | 0.061348 |
| GUA_ENERGY | BAU | gen_pj_bioenergy | 1 | 2028 | 2029 | 6.652 | 6.918 | 0.03996 |
| GUA_ENERGY | BAU | gen_pj_bioenergy | 2 | 2045 | 2046 | 6.645 | 6.908 | 0.039456 |
| GUA_ENERGY | BAU | gen_pj_bioenergy | 3 | 2046 | 2047 | 6.908 | 7.18 | 0.039391 |
| GUA_ENERGY | BAU | gen_pj_coal and petcoke | 1 | 2029 | 2030 | 15.5 | 10.13 | -0.346549 |
| GUA_ENERGY | BAU | gen_pj_coal and petcoke | 2 | 2030 | 2031 | 10.13 | 11.93 | 0.178408 |
| GUA_ENERGY | BAU | gen_pj_coal and petcoke | 3 | 2035 | 2036 | 15.34 | 17.51 | 0.141377 |
| GUA_ENERGY | BAU | gen_pj_geothermal | 1 | 2029 | 2030 | 1.058 | 2.988 | 1.824998 |
| GUA_ENERGY | BAU | gen_pj_geothermal | 2 | 2039 | 2040 | 5.192 | 9.703 | 0.868894 |
| GUA_ENERGY | BAU | gen_pj_geothermal | 3 | 2033 | 2034 | 2.985 | 5.192 | 0.739189 |
| GUA_ENERGY | BAU | gen_pj_hydro | 1 | 2027 | 2028 | 19.13 | 20.26 | 0.058861 |
| GUA_ENERGY | BAU | gen_pj_hydro | 2 | 2029 | 2030 | 21.07 | 22.27 | 0.057227 |
| GUA_ENERGY | BAU | gen_pj_hydro | 3 | 2025 | 2026 | 19.49 | 18.54 | -0.049119 |
| GUA_ENERGY | BAU | gen_pj_natural gas | 1 | 2029 | 2030 | 0.0451 | 6.598 | 145.308204 |
| GUA_ENERGY | BAU | gen_pj_natural gas | 2 | 2039 | 2040 | 6.607 | 9.346 | 0.414444 |
| GUA_ENERGY | BAU | gen_pj_natural gas | 3 | 2045 | 2046 | 9.344 | 9.712 | 0.039449 |
| GUA_ENERGY | BAU | gen_pj_oil products | 1 | 2024 | 2025 | 1.929 | 2.951 | 0.530174 |
| GUA_ENERGY | BAU | gen_pj_oil products | 2 | 2029 | 2030 | 3.348 | 2.188 | -0.346546 |
| GUA_ENERGY | BAU | gen_pj_oil products | 3 | 2030 | 2031 | 2.188 | 2.578 | 0.178407 |
| GUA_ENERGY | BAU | gen_pj_solar | 1 | 2025 | 2026 | 0.8143 | 1.702 | 1.089648 |
| GUA_ENERGY | BAU | gen_pj_solar | 2 | 2027 | 2028 | 1.925 | 3.204 | 0.664692 |
| GUA_ENERGY | BAU | gen_pj_solar | 3 | 2032 | 2033 | 4.366 | 5.949 | 0.362604 |
| GUA_ENERGY | BAU | gen_pj_wind | 1 | 2025 | 2026 | 1.053 | 2.2 | 1.089579 |
| GUA_ENERGY | BAU | gen_pj_wind | 2 | 2031 | 2032 | 1.053 | 2.131 | 1.024796 |
| GUA_ENERGY | BAU | gen_pj_wind | 3 | 2040 | 2041 | 2.159 | 3.541 | 0.640372 |
| GUA_ENERGY | OPT | energy_emissions_kt | 1 | 2024 | 2025 | 2.173e+04 | 2.35e+04 | 0.081633 |
| GUA_ENERGY | OPT | energy_emissions_kt | 2 | 2042 | 2043 | 2.973e+04 | 3.164e+04 | 0.064395 |
| GUA_ENERGY | OPT | energy_emissions_kt | 3 | 2025 | 2026 | 2.35e+04 | 2.494e+04 | 0.061348 |
| GUA_ENERGY | OPT | gen_pj_bioenergy | 1 | 2028 | 2029 | 6.652 | 6.918 | 0.03996 |
| GUA_ENERGY | OPT | gen_pj_bioenergy | 2 | 2045 | 2046 | 6.645 | 6.908 | 0.039456 |
| GUA_ENERGY | OPT | gen_pj_bioenergy | 3 | 2046 | 2047 | 6.908 | 7.18 | 0.039391 |
| GUA_ENERGY | OPT | gen_pj_coal and petcoke | 1 | 2041 | 2042 | 0 | 1.221 | from 0 |
| GUA_ENERGY | OPT | gen_pj_coal and petcoke | 2 | 2042 | 2043 | 1.221 | 4.473 | 2.663091 |
| GUA_ENERGY | OPT | gen_pj_coal and petcoke | 3 | 2040 | 2041 | 1.417 | 0 | -1.0 |
| GUA_ENERGY | OPT | gen_pj_geothermal | 1 | 2029 | 2030 | 1.058 | 2.988 | 1.824998 |
| GUA_ENERGY | OPT | gen_pj_geothermal | 2 | 2039 | 2040 | 5.192 | 9.703 | 0.868894 |
| GUA_ENERGY | OPT | gen_pj_geothermal | 3 | 2033 | 2034 | 2.985 | 5.192 | 0.739189 |
| GUA_ENERGY | OPT | gen_pj_hydro | 1 | 2026 | 2027 | 18.54 | 25 | 0.348923 |
| GUA_ENERGY | OPT | gen_pj_hydro | 2 | 2029 | 2030 | 25.83 | 28.16 | 0.090131 |
| GUA_ENERGY | OPT | gen_pj_hydro | 3 | 2025 | 2026 | 19.49 | 18.54 | -0.049119 |
| GUA_ENERGY | OPT | gen_pj_natural gas | 1 | 2029 | 2030 | 0.0361 | 6.598 | 181.783934 |
| GUA_ENERGY | OPT | gen_pj_natural gas | 2 | 2039 | 2040 | 6.607 | 9.346 | 0.414444 |
| GUA_ENERGY | OPT | gen_pj_natural gas | 3 | 2045 | 2046 | 9.344 | 9.712 | 0.039449 |
| GUA_ENERGY | OPT | gen_pj_oil products | 1 | 2024 | 2025 | 1.929 | 2.951 | 0.530174 |
| GUA_ENERGY | OPT | gen_pj_oil products | 2 | 2029 | 2030 | 2.678 | 1.604 | -0.401001 |
| GUA_ENERGY | OPT | gen_pj_oil products | 3 | 2037 | 2038 | 1.123 | 0.8671 | -0.228215 |
| GUA_ENERGY | OPT | gen_pj_solar | 1 | 2026 | 2027 | 1.702 | 6.192 | 2.639104 |
| GUA_ENERGY | OPT | gen_pj_solar | 2 | 2025 | 2026 | 0.8143 | 1.702 | 1.089648 |
| GUA_ENERGY | OPT | gen_pj_solar | 3 | 2027 | 2028 | 6.192 | 10.68 | 0.725159 |
| GUA_ENERGY | OPT | gen_pj_wind | 1 | 2026 | 2027 | 2.2 | 4.896 | 1.225622 |
| GUA_ENERGY | OPT | gen_pj_wind | 2 | 2025 | 2026 | 1.053 | 2.2 | 1.089579 |
| GUA_ENERGY | OPT | gen_pj_wind | 3 | 2027 | 2028 | 4.896 | 7.202 | 0.471087 |
| HON_ENERGY | BAU | energy_emissions_kt | 1 | 2025 | 2026 | 1.12e+04 | 1.154e+04 | 0.030326 |
| HON_ENERGY | BAU | energy_emissions_kt | 2 | 2028 | 2029 | 1.211e+04 | 1.242e+04 | 0.025236 |
| HON_ENERGY | BAU | energy_emissions_kt | 3 | 2027 | 2028 | 1.182e+04 | 1.211e+04 | 0.024935 |
| HON_ENERGY | BAU | gen_pj_bioenergy | 1 | 2024 | 2025 | 2.49 | 3.584 | 0.439566 |
| HON_ENERGY | BAU | gen_pj_bioenergy | 2 | 2025 | 2026 | 3.584 | 3.716 | 0.037 |
| HON_ENERGY | BAU | gen_pj_bioenergy | 3 | 2035 | 2036 | 3.715 | 3.713 | -0.000431 |
| HON_ENERGY | BAU | gen_pj_coal and petcoke | 1 | 2024 | 2025 | 3.139 | 3.651 | 0.163279 |
| HON_ENERGY | BAU | gen_pj_coal and petcoke | 2 | 2028 | 2029 | 3.985 | 4.292 | 0.076933 |
| HON_ENERGY | BAU | gen_pj_coal and petcoke | 3 | 2025 | 2026 | 3.651 | 3.8 | 0.040588 |
| HON_ENERGY | BAU | gen_pj_geothermal | 1 | 2024 | 2025 | 1.097 | 1.376 | 0.253759 |
| HON_ENERGY | BAU | gen_pj_geothermal | 2 | 2028 | 2029 | 1.432 | 1.492 | 0.042182 |
| HON_ENERGY | BAU | gen_pj_geothermal | 3 | 2025 | 2026 | 1.376 | 1.432 | 0.040625 |
| HON_ENERGY | BAU | gen_pj_hydro | 1 | 2025 | 2026 | 13.82 | 13.78 | -0.002851 |
| HON_ENERGY | BAU | gen_pj_hydro | 2 | 2024 | 2025 | 13.8 | 13.82 | 0.001304 |
| HON_ENERGY | BAU | gen_pj_hydro | 3 | 2038 | 2039 | 13.74 | 13.74 | -0.000371 |
| HON_ENERGY | BAU | gen_pj_oil products | 1 | 2025 | 2026 | 16.74 | 17.46 | 0.043175 |
| HON_ENERGY | BAU | gen_pj_oil products | 2 | 2024 | 2025 | 17.28 | 16.74 | -0.031413 |
| HON_ENERGY | BAU | gen_pj_oil products | 3 | 2027 | 2028 | 17.87 | 18.31 | 0.024954 |
| HON_ENERGY | BAU | gen_pj_solar | 1 | 2027 | 2028 | 5.202 | 5.936 | 0.141245 |
| HON_ENERGY | BAU | gen_pj_solar | 2 | 2026 | 2027 | 4.604 | 5.202 | 0.129825 |
| HON_ENERGY | BAU | gen_pj_solar | 3 | 2028 | 2029 | 5.936 | 6.669 | 0.123494 |
| HON_ENERGY | BAU | gen_pj_wind | 1 | 2024 | 2025 | 2.4 | 3.414 | 0.422695 |
| HON_ENERGY | BAU | gen_pj_wind | 2 | 2027 | 2028 | 4.032 | 4.58 | 0.136093 |
| HON_ENERGY | BAU | gen_pj_wind | 3 | 2026 | 2027 | 3.552 | 4.032 | 0.134951 |
| HON_ENERGY | OPT | energy_emissions_kt | 1 | 2025 | 2026 | 1.12e+04 | 1.154e+04 | 0.030325 |
| HON_ENERGY | OPT | energy_emissions_kt | 2 | 2037 | 2038 | 1.055e+04 | 1.035e+04 | -0.018849 |
| HON_ENERGY | OPT | energy_emissions_kt | 3 | 2040 | 2041 | 1e+04 | 9824 | -0.017846 |
| HON_ENERGY | OPT | gen_pj_bioenergy | 1 | 2024 | 2025 | 2.49 | 3.584 | 0.439526 |
| HON_ENERGY | OPT | gen_pj_bioenergy | 2 | 2025 | 2026 | 3.584 | 3.716 | 0.036973 |
| HON_ENERGY | OPT | gen_pj_bioenergy | 3 | 2035 | 2036 | 3.715 | 3.713 | -0.000431 |
| HON_ENERGY | OPT | gen_pj_coal and petcoke | 1 | 2049 | 2050 | 3.8 | 2.797 | -0.263798 |
| HON_ENERGY | OPT | gen_pj_coal and petcoke | 2 | 2024 | 2025 | 3.139 | 3.651 | 0.163279 |
| HON_ENERGY | OPT | gen_pj_coal and petcoke | 3 | 2025 | 2026 | 3.651 | 3.8 | 0.040588 |
| HON_ENERGY | OPT | gen_pj_geothermal | 1 | 2024 | 2025 | 1.097 | 1.376 | 0.253759 |
| HON_ENERGY | OPT | gen_pj_geothermal | 2 | 2025 | 2026 | 1.376 | 1.432 | 0.040625 |
| HON_ENERGY | OPT | gen_pj_geothermal | 3 | 2026 | 2027 | 1.432 | 1.432 | 0.0 |
| HON_ENERGY | OPT | gen_pj_hydro | 1 | 2026 | 2027 | 13.78 | 14.24 | 0.033356 |
| HON_ENERGY | OPT | gen_pj_hydro | 2 | 2025 | 2026 | 13.82 | 13.78 | -0.002851 |
| HON_ENERGY | OPT | gen_pj_hydro | 3 | 2024 | 2025 | 13.8 | 13.82 | 0.001304 |
| HON_ENERGY | OPT | gen_pj_natural gas | 1 | 2049 | 2050 | 0 | 1.75 | from 0 |
| HON_ENERGY | OPT | gen_pj_natural gas | 2 | 2040 | 2041 | 0.3878 | 1.104 | 1.846055 |
| HON_ENERGY | OPT | gen_pj_natural gas | 3 | 2041 | 2042 | 1.104 | 0.2573 | -0.766875 |
| HON_ENERGY | OPT | gen_pj_oil products | 1 | 2040 | 2041 | 1.546 | 0 | -1.0 |
| HON_ENERGY | OPT | gen_pj_oil products | 2 | 2039 | 2040 | 3.029 | 1.546 | -0.48975 |
| HON_ENERGY | OPT | gen_pj_oil products | 3 | 2038 | 2039 | 4.452 | 3.029 | -0.319564 |
| HON_ENERGY | OPT | gen_pj_solar | 1 | 2027 | 2028 | 5.123 | 6.628 | 0.29381 |
| HON_ENERGY | OPT | gen_pj_solar | 2 | 2032 | 2033 | 11.56 | 13.82 | 0.195827 |
| HON_ENERGY | OPT | gen_pj_solar | 3 | 2028 | 2029 | 6.628 | 7.788 | 0.17502 |
| HON_ENERGY | OPT | gen_pj_wind | 1 | 2026 | 2027 | 3.552 | 5.242 | 0.475678 |
| HON_ENERGY | OPT | gen_pj_wind | 2 | 2024 | 2025 | 2.4 | 3.414 | 0.422695 |
| HON_ENERGY | OPT | gen_pj_wind | 3 | 2027 | 2028 | 5.242 | 6.932 | 0.322346 |
| JAM_ENERGY | BAU | energy_emissions_kt | 1 | 2024 | 2025 | 5352 | 5611 | 0.048435 |
| JAM_ENERGY | BAU | energy_emissions_kt | 2 | 2025 | 2026 | 5611 | 5790 | 0.031903 |
| JAM_ENERGY | BAU | energy_emissions_kt | 3 | 2027 | 2028 | 5820 | 5665 | -0.026666 |
| JAM_ENERGY | BAU | gen_pj_hydro | 1 | 2030 | 2031 | 0.9817 | 1.018 | 0.036569 |
| JAM_ENERGY | BAU | gen_pj_hydro | 2 | 2031 | 2032 | 1.018 | 1.036 | 0.018573 |
| JAM_ENERGY | BAU | gen_pj_hydro | 3 | 2046 | 2047 | 1.036 | 1.034 | -0.002123 |
| JAM_ENERGY | BAU | gen_pj_natural gas | 1 | 2024 | 2025 | 9.38 | 5.627 | -0.40016 |
| JAM_ENERGY | BAU | gen_pj_natural gas | 2 | 2027 | 2028 | 5.405 | 4.909 | -0.091716 |
| JAM_ENERGY | BAU | gen_pj_natural gas | 3 | 2026 | 2027 | 5.689 | 5.405 | -0.049957 |
| JAM_ENERGY | BAU | gen_pj_oil products | 1 | 2024 | 2025 | 4.021 | 8.325 | 1.070251 |
| JAM_ENERGY | BAU | gen_pj_oil products | 2 | 2027 | 2028 | 7.997 | 7.264 | -0.091709 |
| JAM_ENERGY | BAU | gen_pj_oil products | 3 | 2026 | 2027 | 8.418 | 7.997 | -0.049955 |
| JAM_ENERGY | BAU | gen_pj_solar | 1 | 2027 | 2028 | 0.9622 | 2.244 | 1.332675 |
| JAM_ENERGY | BAU | gen_pj_solar | 2 | 2041 | 2042 | 2.346 | 2.473 | 0.053877 |
| JAM_ENERGY | BAU | gen_pj_solar | 3 | 2042 | 2043 | 2.473 | 2.593 | 0.048857 |
| JAM_ENERGY | BAU | gen_pj_wind | 1 | 2045 | 2046 | 1.327 | 1.444 | 0.08808 |
| JAM_ENERGY | BAU | gen_pj_wind | 2 | 2043 | 2044 | 1.122 | 1.221 | 0.088073 |
| JAM_ENERGY | BAU | gen_pj_wind | 3 | 2042 | 2043 | 1.031 | 1.122 | 0.087859 |
| JAM_ENERGY | OPT | energy_emissions_kt | 1 | 2024 | 2025 | 5352 | 5611 | 0.048435 |
| JAM_ENERGY | OPT | energy_emissions_kt | 2 | 2025 | 2026 | 5611 | 5790 | 0.031903 |
| JAM_ENERGY | OPT | energy_emissions_kt | 3 | 2028 | 2029 | 5519 | 5345 | -0.03149 |
| JAM_ENERGY | OPT | gen_pj_hydro | 1 | 2028 | 2029 | 0.8404 | 1.03 | 0.226202 |
| JAM_ENERGY | OPT | gen_pj_hydro | 2 | 2030 | 2031 | 1.03 | 1.067 | 0.034934 |
| JAM_ENERGY | OPT | gen_pj_hydro | 3 | 2031 | 2032 | 1.067 | 1.085 | 0.017628 |
| JAM_ENERGY | OPT | gen_pj_natural gas | 1 | 2024 | 2025 | 9.38 | 5.627 | -0.40016 |
| JAM_ENERGY | OPT | gen_pj_natural gas | 2 | 2038 | 2039 | 1.119 | 0.7594 | -0.321601 |
| JAM_ENERGY | OPT | gen_pj_natural gas | 3 | 2037 | 2038 | 1.469 | 1.119 | -0.238089 |
| JAM_ENERGY | OPT | gen_pj_oil products | 1 | 2024 | 2025 | 4.021 | 8.325 | 1.070251 |
| JAM_ENERGY | OPT | gen_pj_oil products | 2 | 2039 | 2040 | 1.124 | 0.5716 | -0.491278 |
| JAM_ENERGY | OPT | gen_pj_oil products | 3 | 2038 | 2039 | 1.656 | 1.124 | -0.32162 |
| JAM_ENERGY | OPT | gen_pj_solar | 1 | 2026 | 2027 | 0.3078 | 1.714 | 4.567576 |
| JAM_ENERGY | OPT | gen_pj_solar | 2 | 2027 | 2028 | 1.714 | 3.086 | 0.80049 |
| JAM_ENERGY | OPT | gen_pj_solar | 3 | 2028 | 2029 | 3.086 | 4.457 | 0.444596 |
| JAM_TRANSPORT | BAU | energy_emissions_kt | 1 | 2024 | 2025 | 0 | 0 | 0.0 |
| JAM_TRANSPORT | BAU | energy_emissions_kt | 2 | 2025 | 2026 | 0 | 0 | 0.0 |
| JAM_TRANSPORT | BAU | energy_emissions_kt | 3 | 2026 | 2027 | 0 | 0 | 0.0 |
| JAM_TRANSPORT | OPT | energy_emissions_kt | 1 | 2024 | 2025 | 0 | 0 | 0.0 |
| JAM_TRANSPORT | OPT | energy_emissions_kt | 2 | 2025 | 2026 | 0 | 0 | 0.0 |
| JAM_TRANSPORT | OPT | energy_emissions_kt | 3 | 2026 | 2027 | 0 | 0 | 0.0 |

### Results point by check, class and model

| check | class | model | rows |
|---|---|---|---|
| X1 | WARN | CR_ENERGY | 111 |
| X1 | WARN | ECU_Energy | 119 |
| X1 | WARN | GUA_ENERGY | 239 |
| X1 | WARN | HON_ENERGY | 50 |
| X1 | WARN | JAM_ENERGY | 66 |
| X1 | WARN | RD_ENERGY | 172 |
| X3 | WARN | CR_ENERGY | 16 |
