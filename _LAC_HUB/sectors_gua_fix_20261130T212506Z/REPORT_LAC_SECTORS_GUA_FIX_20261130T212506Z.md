# REPORT LAC_SECTORS_GUA_FIX 20261130T212506Z

Pull request #25 (draft, new commits on its branch). The two rules of 30 November 2026 are applied to the Guatemala
sector models GUA_AFOLU, GUA_IPPU and GUA_WASTE. Rule N1: every scaling factor is back to 1, so each NDC holds the
published measures with a value (gross deforestation, GUA-M01) and otherwise the model's own measures, and the
published totals are compared with the solved values in a table instead of driving inputs. Rule N2: after 2035 the
LTS emits no more than the NDC in any CO2e label and year. All nine scenarios solve OPTIMAL, the suite finds 0 FAIL at
b1, and every difference from the head is tied to a recorded cell.

## Factors at the head and now

| model | scenario | factor at the head | factor now |
|---|---|---|---|
| GUA_IPPU | NDC | 1.08017 | 1 |
| GUA_IPPU | LTS | 0.996725 (ramp from 1 in 2035) | 1, no ramp |
| GUA_WASTE | NDC | 1.0 | 1 |
| GUA_WASTE | LTS | 1.174178 (ramp from 1 in 2035) | 1, no ramp |
| GUA_AFOLU | NDC | 4.827499 | 1 |
| GUA_AFOLU | LTS | 2.041978 (ramp from 1 in 2035) | 1, no ramp |

2,510 cells returned to the model's own value (`unscaled_cells.csv`; GUA_IPPU 624, GUA_WASTE 676, GUA_AFOLU 1,210),
exactly the cells of `scaling_cells_head.csv`. Each NDC cell takes the value the model held before any factor, from
the pre-scaling copies of the original job; the original scaling rerun with factor 1 gives the same value in every
cell. LTS through 2035 equals NDC; after 2035 GUA_IPPU and GUA_WASTE continue the model NDC difference from BAU on its
2030 to 2035 line (rule 4b) and GUA_AFOLU runs on a straight line from the NDC 2035 value to the 2050 value of the
model's own long-term case (rule 4a), with no factor. No continued value fell below 0. The 52 cells of the published
deforestation measure keep their values; `inputs/scenarios/sector_scaling_gua.csv` is deleted.

## Solved emissions, Mt CO2e (head, then now)

| model | label | year | BAU head | BAU now | NDC head | NDC now | LTS head | LTS now |
|---|---|---|---|---|---|---|---|---|
| GUA_IPPU | CO2e_IPPU | 2030 | 4.664 | 4.664 | 4.488 | 4.502 | 4.488 | 4.502 |
| GUA_IPPU | CO2e_IPPU | 2035 | 6.218 | 6.218 | 5.823 | 5.852 | 5.823 | 5.852 |
| GUA_IPPU | CO2e_IPPU | 2040 | 8.342 | 8.342 | 7.684 | 7.733 | 7.728 | 7.733 |
| GUA_IPPU | CO2e_IPPU | 2050 | 15.274 | 15.274 | 14.222 | 14.300 | 14.222 | 14.299 |
| GUA_WASTE | CO2e_WASTE | 2030 | 3.213 | 3.213 | 2.145 | 2.145 | 2.145 | 2.145 |
| GUA_WASTE | CO2e_WASTE | 2035 | 3.974 | 3.974 | 2.354 | 2.354 | 2.354 | 2.354 |
| GUA_WASTE | CO2e_WASTE | 2040 | 4.908 | 4.908 | 2.558 | 2.558 | 2.576 | 2.558 |
| GUA_WASTE | CO2e_WASTE | 2050 | 7.447 | 7.447 | 2.933 | 2.933 | 3.374 | 2.933 |
| GUA_AFOLU | co2e | 2030 | 31.054 | 31.054 | 22.999 | 26.478 | 22.999 | 26.478 |
| GUA_AFOLU | co2e | 2035 | 28.284 | 28.284 | 12.389 | 19.660 | 12.389 | 19.660 |
| GUA_AFOLU | co2e | 2040 | 24.315 | 24.315 | 1.604 | 14.279 | 2.112 | 13.287 |
| GUA_AFOLU | co2e | 2050 | 11.728 | 11.728 | -23.669 | -0.936 | -18.611 | -5.482 |

Head: `emissions_head.csv`; now: `emissions_final.csv`. BAU is unchanged in every model.

## Solve status and objective

| model | scenario | status | objective now | objective at the head |
|---|---|---|---|---|
| GUA_IPPU | BAU | OPTIMAL | 1,470.14 | 1,470.14 |
| GUA_IPPU | NDC | OPTIMAL | 283.91 | 188.44 |
| GUA_IPPU | LTS | OPTIMAL | 283.76 | 217.46 |
| GUA_WASTE | BAU | OPTIMAL | 4,408.02 | 4,408.02 |
| GUA_WASTE | NDC | OPTIMAL | 4,770.77 | 4,770.77 |
| GUA_WASTE | LTS | OPTIMAL | 4,770.77 | 4,860.77 |
| GUA_AFOLU | BAU | OPTIMAL | 6,450.39 | 6,450.39 |
| GUA_AFOLU | NDC | OPTIMAL | 6,515.15 | 6,763.01 |
| GUA_AFOLU | LTS | OPTIMAL | 6,532.00 | 6,732.25 |

No scenario was infeasible at the model's own level, so step 2 needed no fix. The GUA_IPPU NDC objective equals the
objective of the old NDP scenario before the original job (283.91).

## What step 3 changed (rule N2)

After step 1, LTS was above NDC in 32 label-years: GUA_AFOLU co2e 2036 to 2038, GUA_IPPU CO2e_IPPU 2036 to 2049,
GUA_WASTE CO2e_WASTE 2036 to 2050 (`lts_ndc_emissions_check.csv`). Tolerance: rel_tol 1e-6 of the absolute NDC value
(`config/gates/thresholds.csv`); years after lts_equals_ndc_until 2035 (stage controller table). Step 3.3 set 589
LTS cells to the NDC value of their year (`lts_ndc_cells.csv`; groups in `lts_ndc_groups.csv`):

- GUA_IPPU, 165 cells: for each HFC (HFC-32, HFC-125, HFC-134a, HFC-143a) the demand and the two activity limits of
  its technology take the NDC values in every year from 2036 to 2049 (HFC-125 to 2048), where the continued 2030 to
  2035 pace stayed closer to BAU than the model's own NDC path. In 2050 (and HFC-125 in 2049) the continued line is
  further from BAU than NDC and stays.
- GUA_WASTE, 390 cells: solid waste generation with the lower limits of its 16 collection, separation and disposal
  routes, domestic wastewater (collected and not collected) and industrial wastewater take the NDC values in every
  year from 2036 to 2050. The result is LTS equal to NDC in every value of GUA_WASTE.
- GUA_AFOLU, 34 cells: gross deforestation (Deforestacion, lower and upper limit) takes the NDC value 0.020833 Mha
  from 2036 to 2050, where the model's own long-term case ends at 0.0271 Mha in 2050; restoration (Restauracion) takes
  the NDC values in 2036 and 2037. Every other practice limit of the long-term case is further from BAU than NDC and
  stays on its line.

After step 3: 0 label-years above NDC, nine solves OPTIMAL. Step 3.4 (LTS equal to NDC in every row) was not needed.

## Published totals compared (rule N1, `published_totals_comparison.csv`)

Model quantities are cuts against the model BAU in Mt CO2e (cumulative over 2019 to 2050 where the document says so);
difference is model minus published.

| value | year | published | model NDC | model LTS | difference NDC | difference LTS |
|---|---|---|---|---|---|---|
| GUA-T026 IPPU cut | 2035 | 0.894 | 0.366 | 0.366 | -0.529 (-59.1 %) | -0.529 (-59.1 %) |
| GUA-T031 UTCUTS cut (co2e covers agriculture too) | 2035 | 15.895 | 8.624 | 8.624 | -7.271 (-45.7 %) | -7.271 (-45.7 %) |
| GUA-T030 UTCUTS cut as a share | 2035 | 49 % | 30.5 % | 30.5 % | -18.5 points | -18.5 points |
| Cuadro 2 agriculture cut | 2035 | 0.0 | no agriculture-only label | | | |
| Cuadro 2 waste cut | 2035 | 0.0 | 1.620 | 1.620 | 1.620 | 1.620 |
| GUA-T063 industry, cumulative | 2019-2050 | 103 | 12.55 | 12.55 | -90.45 (-87.8 %) | -90.45 (-87.8 %) |
| GUA-T064 + GUA-T065 agriculture and land use, cumulative | 2019-2050 | 1,989 | 214.66 | 245.14 | -1,774.3 (-89.2 %) | -1,743.9 (-87.7 %) |
| GUA-T066 waste, cumulative | 2019-2050 | 186 | 54.83 | 54.83 | -131.17 (-70.5 %) | -131.17 (-70.5 %) |
| GUA-T056 economy-wide share (three sector models only) | 2050 | 59 % | 52.7 % | 65.9 % | -6.3 points | +6.9 points |

GUA-T064 and GUA-T065 also have rows of their own with no model value, since the model has one label for both
sectors. The document's own reference for each total (NDC 3.0 BAU for 2035, the strategy's cumulative reference
paths and its 203 Mt economy-wide projection for 2050) is in the table with its page, and so is a sentence on each
document's basis. `sector_targets_check.csv` now holds the measure and the checks only: GUA-M01 equal in NDC 2025 to
2050 and in LTS 2025 to 2035; GUA-M02, GUA-M03 and GUA-M04 pass in NDC and LTS.

## Gates

| gate | result |
|---|---|
| 6.1 names | 0 names other than BAU, NDC, LTS (`names_left.csv`) |
| 6.2 history | 0 keys up to 2024 where NDC or LTS differs from BAU (`history_identity_check.csv`) |
| 6.3 LTS equals NDC through 2035 | 0 keys, every parameter (`lts_ndc_check.csv`) |
| 6.4 penalties and costs | every EmissionsPenalty 0; capital, fixed and variable cost equal in every scenario; 0 findings (`cost_penalty_check.csv`) |
| 6.5 measures | GUA-M01 equal to its published value in NDC and in LTS through 2035; 52 workbook cells unchanged |
| 6.6 rule N1 | 0 of 2,510 cells of `unscaled_cells.csv` off the model's own value (589 of them later set by step 3, checked against `lts_ndc_cells.csv`: 0 off); no factor table and no factor value left for Guatemala in `inputs/` or the three models |
| 6.7 rule N2 | 0 label-years with LTS above NDC after 2035 |
| 6.8 solves | 9 of 9 OPTIMAL (`solve_status.csv`) |
| 6.9 suite at b1 | 0 FAIL; WARN 18 against 23 at the head: R8 GUA_IPPU 6 (6), GUA_WASTE 3 (3); S3 GUA_IPPU 0 (5), GUA_WASTE 9 (9) (`gate_counts.csv`) |
| 6.9 GUA_AFOLU checks | translation of the three data files, history, LTS against NDC, penalties 0, same costs, register coverage, three solves OPTIMAL: all pass (`gua_afolu_checks.csv`) |
| 6.10 compile comparison with the head | 2,041 differences, 0 unexplained, 0 in BAU (`compile_diff.csv`, `compile_diff_unexplained.csv`) |
| 6.11 hygiene | no model file in the diff; nothing outside the write scope; tests pass (test_gates 35, test_ao_safe_save 5, test_ao_cost_repair_manager 4); no file above 50 MB; no em dash; wording scan clean (`wording_scan.csv`); `git diff --check` with cr-at-eol flags only the trailing spaces of the GUA_AFOLU data files and solver outputs, in the same format as on main |

The five S3 warnings of GUA_IPPU at the head came from HFC fuels whose scaled NDC demand reached 0 in 2050; with
factor 1 every HFC demand stays above 0.

## Decisions for Luis

1. **The NDC totals are now far from the published figures.** With the model's own measures, the 2035 cut is
   0.366 Mt for IPPU against 0.894 Mt (NDC 3.0) and 8.62 Mt for agriculture and land use against 15.895 Mt. Under
   rule N1 these are reported only. If a published total should again drive an input, it needs the baseline and method
   the document used, which NDC 3.0 does not print by measure.
2. **GUA_WASTE LTS is now equal to NDC in every value.** Rule N2 replaced every LTS value after 2035, because the
   model NDC itself bends faster after 2035 than its 2030 to 2035 pace (waste 2050: NDC 2.93 Mt; the continued pace
   gave 3.98 Mt). The model holds no long-term waste measure of its own. Options: accept; or name a published
   long-term waste measure with a value for the LTS.
3. **GUA_IPPU LTS equals NDC from 2036 to 2049 for every HFC.** Only 2050 keeps the continued pace, which is slightly
   below NDC there (14.299 against 14.300 Mt). The same reason as item 2 applies.
4. **GUA_AFOLU LTS gross deforestation held at the NDC value after 2035.** The model's own long-term case ends at
   0.0271 Mha in 2050, above the NDC measure of 0.020833 Mha that holds after 2035; rule N2 keeps the LTS at the NDC
   value. The other practices of the long-term case go further than NDC and stay.
5. **Waste and agriculture under the cut of 0.0 of NDC 3.0 (Cuadro 2).** The waste NDC keeps its own measures and
   cuts 1.62 Mt in 2035 against the printed 0.0; agriculture cannot be read apart from land use in GUA_AFOLU.
