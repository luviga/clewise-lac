# REPORT LAC_SECTORS_HON_FIX 20261130T212507Z

Pull request: #27 (draft), branch `job/sectors-hon`, two new commits on the head the brief names. Energy models
untouched and never solved. Rules applied: N1 (no input scaled to a published total) and N2 (the LTS never emits more
than the NDC after 2035), both of 30 November 2026.

## 1. Outcome

- Every scaling factor is back to 1: 2,604 workbook cells (HON_AFOLU 1,517, HON_IPPU 735, HON_WASTE 352) hold the value
  the model held before any factor (`unscaled_cells.csv`). The compiled NDC equals the original job's unscaled NDC
  tables in every key of the three models, and LTS equals NDC in every key through 2035.
- LTS after 2035 follows rule 4a (HON_AFOLU) or 4b (HON_IPPU, HON_WASTE) with no factor (`lts_cells.csv`), then rule
  N2: 323 LTS cells take the NDC value (`lts_ndc_cells.csv`). No CO2e label of any model emits more in LTS than in NDC
  after 2035 (`lts_ndc_emissions_check.csv`: 0 of 255 label-years).
- The published measures are unchanged: clinker factor 0.676 (2030) and 0.665 (2035) with the cap of traditional
  clinker rebuilt from it; solid waste generation 0.95 and 0.90 of BAU; rate of use of recoverable waste 0.22 and
  0.30 (`sector_targets_check.csv`: 168 checks, 0 differing; the 629 workbook cells of the original
  `measure_cells.csv` unchanged).
- The published totals are compared with the solved values and drive no input (`published_totals_comparison.csv`).
- `inputs/scenarios/sector_scaling_hon.csv` is deleted; no tracked code outside `_LAC_HUB/` read it.
- All nine solves OPTIMAL; suite at b1: 0 FAIL; compile comparison with the head: 3,594 differences, all explained,
  BAU unchanged.

## 2. Factors at the head and now

| model, part | 2030 at the head | 2035 at the head | now |
|---|---|---|---|
| HON_AFOLU agriculture | 1.3443 | 1.3443 | 1 |
| HON_AFOLU land | 0.0372 | 0.0224 | 1 |
| HON_IPPU | 1.2346 | 1.1158 | 1 |
| HON_WASTE | 1.2971 | 1.0858 | 1 |

At the head the factors ran linearly between 2030 and 2035 and were held after 2035; no factor and no factor ramp
remains.

## 3. Solved emissions, head and now

Every CO2e label of the three models in BAU, NDC and LTS (`emissions_fix.csv` holds every year now; the head values are
the solves of the original job). One value where head and now agree, otherwise "head / now". HON_AFOLU reads
CO2e_LULUCF as its land part (without the rice paddies of AG_RIC) and the rice term, as the original job defined them;
CO2e, CO2e_DE, CO2e_PP and CO2e_sources are labels of its energy and transport part.

HON_AFOLU (Mt CO2e):

| label | year | BAU | NDC | LTS |
|---|---|---|---|---|
| CO2e_LULUCF_FERMEN | 2030 | 5.396 | 4.934 / 5.053 | 4.934 / 5.053 |
| CO2e_LULUCF_FERMEN | 2035 | 5.540 | 4.613 / 4.850 | 4.613 / 4.850 |
| CO2e_LULUCF_FERMEN | 2040 | 5.689 | 4.447 / 4.765 | 4.577 / 4.751 |
| CO2e_LULUCF_FERMEN | 2050 | 5.998 | 4.190 / 4.653 | 4.244 |
| CO2e_LULUCF_GESTI | 2030 | 0.122 | 0.113 / 0.116 | 0.113 / 0.116 |
| CO2e_LULUCF_GESTI | 2035 | 0.125 | 0.107 / 0.112 | 0.107 / 0.112 |
| CO2e_LULUCF_GESTI | 2040 | 0.129 | 0.111 / 0.115 | 0.113 / 0.115 |
| CO2e_LULUCF_GESTI | 2050 | 0.136 | 0.118 / 0.122 | 0.122 |
| CO2e_LULUCF_GESTI_N2O | 2030 | 0.049 | 0.049 | 0.049 |
| CO2e_LULUCF_GESTI_N2O | 2035 | 0.050 | 0.050 | 0.050 |
| CO2e_LULUCF_GESTI_N2O | 2040 | 0.051 | 0.051 | 0.051 |
| CO2e_LULUCF_GESTI_N2O | 2050 | 0.054 | 0.054 | 0.054 |
| CO2e_LULUCF_DIREC | 2030 | 0.436 | 0.381 / 0.395 | 0.381 / 0.395 |
| CO2e_LULUCF_DIREC | 2035 | 0.454 | 0.345 / 0.373 | 0.345 / 0.373 |
| CO2e_LULUCF_DIREC | 2040 | 0.472 | 0.328 / 0.365 | 0.333 / 0.353 |
| CO2e_LULUCF_DIREC | 2050 | 0.509 | 0.297 / 0.351 | 0.306 |
| CO2e_LULUCF_INDIR | 2030 | 0.354 | 0.310 / 0.322 | 0.310 / 0.322 |
| CO2e_LULUCF_INDIR | 2035 | 0.369 | 0.280 / 0.303 | 0.280 / 0.303 |
| CO2e_LULUCF_INDIR | 2040 | 0.384 | 0.279 / 0.305 | 0.272 / 0.288 |
| CO2e_LULUCF_INDIR | 2050 | 0.414 | 0.275 / 0.311 | 0.251 |
| CO2e_LULUCF_DOLO | 2030 | 0.011 | 0.002 / 0.004 | 0.002 / 0.004 |
| CO2e_LULUCF_DOLO | 2035 | 0.011 | 0.000 / 0.003 | 0.000 / 0.003 |
| CO2e_LULUCF_DOLO | 2040 | 0.011 | 0.000 / 0.003 | 0.001 / 0.003 |
| CO2e_LULUCF_DOLO | 2050 | 0.012 | 0.001 / 0.004 | 0.004 |
| CO2e_LULUCF_PIEDRA | 2030 | 0.001 | 0.001 | 0.001 |
| CO2e_LULUCF_PIEDRA | 2035 | 0.001 | 0.001 | 0.001 |
| CO2e_LULUCF_PIEDRA | 2040 | 0.001 | 0.001 | 0.001 |
| CO2e_LULUCF_PIEDRA | 2050 | 0.001 | 0.001 | 0.001 |
| CO2e_LULUCF_UREA | 2030 | 0.146 | 0.124 / 0.130 | 0.124 / 0.130 |
| CO2e_LULUCF_UREA | 2035 | 0.152 | 0.123 / 0.130 | 0.123 / 0.130 |
| CO2e_LULUCF_UREA | 2040 | 0.158 | 0.129 / 0.136 | 0.131 / 0.136 |
| CO2e_LULUCF_UREA | 2050 | 0.170 | 0.141 / 0.149 | 0.149 |
| CO2e_LULUCF_ACCIONES | 2030 | 0.000 | -1.161 / -0.863 | -1.161 / -0.863 |
| CO2e_LULUCF_ACCIONES | 2035 | 0.000 | -1.761 / -1.310 | -1.761 / -1.310 |
| CO2e_LULUCF_ACCIONES | 2040 | 0.000 | -1.817 / -1.352 | -1.676 / -1.352 |
| CO2e_LULUCF_ACCIONES | 2050 | 0.000 | -1.935 / -1.440 | -1.440 |
| CO2e_LULUCF@AG_RIC (rice term) | 2030 | 0.046 | 0.040 / 0.042 | 0.040 / 0.042 |
| CO2e_LULUCF@AG_RIC (rice term) | 2035 | 0.048 | 0.036 / 0.039 | 0.036 / 0.039 |
| CO2e_LULUCF@AG_RIC (rice term) | 2040 | 0.051 | 0.035 / 0.039 | 0.035 / 0.037 |
| CO2e_LULUCF@AG_RIC (rice term) | 2050 | 0.054 | 0.032 / 0.037 | 0.029 |
| CO2e_LULUCF without AG_RIC (land) | 2030 | -5.564 | -5.678 / -8.064 | -5.678 / -8.064 |
| CO2e_LULUCF without AG_RIC (land) | 2035 | -5.564 | -5.678 / -10.592 | -5.678 / -10.592 |
| CO2e_LULUCF without AG_RIC (land) | 2040 | -5.564 | -5.688 / -12.479 | -10.735 / -13.467 |
| CO2e_LULUCF without AG_RIC (land) | 2050 | -5.565 | -5.805 / -17.111 | -19.812 |
| CO2e | 2030 | 5.244 | 4.346 | 4.346 |
| CO2e | 2035 | 5.823 | 3.489 | 3.489 |
| CO2e | 2040 | 6.354 | 2.142 | 2.142 |
| CO2e | 2050 | 7.117 | 1.366 | 1.366 |
| CO2e_DE | 2030 | 3.466 | 3.075 | 3.075 |
| CO2e_DE | 2035 | 3.807 | 3.327 | 3.327 |
| CO2e_DE | 2040 | 4.126 | 3.573 | 3.573 |
| CO2e_DE | 2050 | 4.682 | 3.355 | 3.355 |
| CO2e_PP | 2030 | 2.469 | 1.542 | 1.542 |
| CO2e_PP | 2035 | 2.560 | 1.746 | 1.746 |
| CO2e_PP | 2040 | 2.611 | 1.647 | 1.647 |
| CO2e_PP | 2050 | 2.714 | 1.449 | 1.449 |
| CO2e_sources | 2030 | 10.505 | 8.504 | 8.504 |
| CO2e_sources | 2035 | 11.463 | 8.297 | 8.297 |
| CO2e_sources | 2040 | 12.314 | 7.300 | 7.300 |
| CO2e_sources | 2050 | 13.651 | 6.126 | 6.126 |

HON_IPPU (kt CO2e):

| label | year | BAU | NDC | LTS |
|---|---|---|---|---|
| CO2e_IPPU | 2030 | 2,721.5 | 2,273.7 / 2,334.8 | 2,273.7 / 2,334.8 |
| CO2e_IPPU | 2035 | 3,039.3 | 2,392.3 / 2,442.8 | 2,392.3 / 2,442.8 |
| CO2e_IPPU | 2040 | 3,353.5 | 2,367.5 / 2,451.7 | 2,504.0 / 2,429.2 |
| CO2e_IPPU | 2050 | 3,953.7 | 2,267.3 / 2,421.5 | 2,690.6 / 2,343.5 |

HON_WASTE (kt CO2e):

| label | year | BAU | NDC | LTS |
|---|---|---|---|---|
| CO2e_WASTE | 2030 | 3,343.9 | 2,813.0 / 2,884.6 | 2,813.0 / 2,884.6 |
| CO2e_WASTE | 2035 | 3,913.6 | 3,068.4 / 3,097.2 | 3,068.4 / 3,097.2 |
| CO2e_WASTE | 2040 | 4,526.4 | 3,455.8 / 3,498.0 | 3,330.6 / 3,305.4 |
| CO2e_WASTE | 2050 | 5,866.3 | 4,239.0 / 4,316.8 | 3,841.8 / 3,675.8 |

Group cuts of the NDC against BAU now (head in brackets): agriculture (nine category labels and the rice term) 1.313
Mt in 2030 and 2.199 Mt in 2035 (1.765 and 2.956); land 2.501 and 5.027 Mt (0.114 and 0.114); HON_IPPU 386.7 and
596.4 kt (447.8 and 647.0); HON_WASTE 459.3 and 816.5 kt (530.9 and 845.2). The land cut is back at the model's own
size (2.50 Mt in 2030, the value the original REPORT gave before the scaling).

## 4. What step 3 changed (rule N2)

Solved after step 1 and before step 3, LTS emitted more than NDC after 2035 in 19 label-years:

| model, part | label | years | excess |
|---|---|---|---|
| HON_IPPU | CO2e_IPPU | 2036 to 2050 | 17.9 kt in 2036, rising to 288.0 kt in 2050 (LTS 2,709.5 against NDC 2,421.5) |
| HON_AFOLU agriculture | CO2e_LULUCF_FERMEN | 2036 to 2039 | 0.029 Mt in 2036 (LTS 4.839 against NDC 4.810), falling to 0.004 Mt in 2039 |

- HON_IPPU: the rule 4b line keeps the HFC demands near their 2035 level, while the model's own NDC rows keep cutting
  them after 2035 (HFC32 in 2050: BAU 118.4, NDC 37.2, LTS 59.5). Step 3.3 gave LTS the NDC values in every year 2036
  to 2050 for the seven refrigerant groups (demand, lower and upper activity limit of each REFR_AC_ technology): 315
  cells. The cement rows stay on the rule 4b line, which lies further from BAU than the NDC.
- HON_AFOLU agriculture: the rule 4a line from the NDC 2035 value to the NDP 2050 value lies above the NDC enteric
  fermentation factors of GA_LEC and GA_CAR in 2036 to 2039 (the NDC falls faster in those years). Step 3.3 gave LTS
  the NDC factor there: 8 cells. The methane factors of the same technologies are equal in every scenario.
- HON_AFOLU land and energy and transport, HON_WASTE: no excess, no change.
- After a recompile and solve, 0 label-years exceed; step 3.4 (LTS equal to NDC in a whole model or part) was not
  needed. No model or part holds LTS equal to NDC after 2035.

## 5. Published totals compared (`published_totals_comparison.csv`)

The model quantity is the cut against the model BAU (kt CO2e) for each figure of p.25, the cut as a share of the model
BAU for HON-T043, and the cumulative cut 2021-2035 of the livestock labels for HON-T036. LTS equals NDC in 2030 and
2035, so its columns repeat the NDC ones. The document's own sector BAU (Tabla 2, p.24) stands beside each figure.

| value | sector, year | published | NDC sector BAU (Tabla 2) | model NDC | difference | percent |
|---|---|---|---|---|---|---|
| HON-T010 | agriculture 2030 | 4,534.3 kt | 6,924 | 1,312.6 kt | -3,221.7 | -71.1 |
| HON-T011 | agriculture 2035 | 6,801.5 kt | 7,169 | 2,199.1 kt | -4,602.4 | -67.7 |
| HON-T016 | UTCUTS 2030 | 503.8 kt | 28,062 (net) | 2,500.6 kt | +1,996.8 | +396.4 |
| HON-T017 | UTCUTS 2035 | 755.7 kt | 42,432 (net) | 5,027.3 kt | +4,271.6 | +565.3 |
| HON-T012 | PIUP 2030 | 503.8 kt | 3,062 | 386.7 kt | -117.1 | -23.2 |
| HON-T013 | PIUP 2035 | 755.7 kt | 3,550 | 596.4 kt | -159.3 | -21.1 |
| HON-T014 | Residuos 2030 | 503.8 kt | 3,173 | 459.3 kt | -44.5 | -8.8 |
| HON-T015 | Residuos 2035 | 755.7 kt | 3,501 | 816.5 kt | +60.8 | +8.0 |
| HON-T043 | UTCUTS net 2030 | 1 percent of BAU | 28,062 (net) | 44.9 percent of the model BAU | +43.9 points | |
| HON-T036 | livestock, cumulative to 2035 | 2,100 kt | none printed | 3,854.1 kt | +1,754.1 | +83.5 |

The NDC 3.0 states each sector cut as a share of its national BAU (50,381.3 Gg CO2e in 2030), projected linearly from
the 2011-2020 reference period (p.23), and calls the percentages indicative (p.25). The models reproduce the BTR1
inventory, and the model BAU of UTCUTS is a net removal (-5.56 Mt) where the NDC's is a net source.

## 6. Gates

| gate | result |
|---|---|
| 6.1 names | BAU, NDC, LTS only in the three models (activated scenarios and compiled folders) |
| 6.2 history | 0 keys up to 2024 where NDC or LTS differs from BAU; 280 HON_AFOLU keys exist only in NDC and LTS at the declared default (140 per scenario, as at the head) |
| 6.3 LTS equals NDC through 2035 | 0 keys in every parameter |
| 6.4 penalty and cost | every EmissionsPenalty 0; 0 capital, fixed or variable cost keys differ from BAU |
| 6.5 measures | 168 checks equal (within the 4-decimal rounding); 629 measure cells unchanged |
| 6.6 rule N1 | 0 of 2,604 cells of `unscaled_cells.csv` differ from the model value; no Honduras scaling table in `inputs/` |
| 6.7 rule N2 | 0 label-years where LTS exceeds NDC after 2035 |
| 6.8 solves | 9 of 9 OPTIMAL (`solve_status.csv`) |
| 6.9 suite at b1 | 0 FAIL (head 0); WARN in HON_AFOLU, HON_IPPU, HON_WASTE: R7 445, 39, 44; R8 47, 6, 3; S3 115, 3, 12; S6 124 in HON_AFOLU; equal to the head except HON_AFOLU R7 (446 at the head) (`gate_counts.csv`) |
| 6.10 compile comparison | 3,594 differences: step 1 2,571, step 1.3 700, step 3 323; BAU 0; `compile_diff_unexplained.csv` empty |
| 6.11 hygiene | no model file in the diff; changes only in the write scope; tests pass (35, 5, 4); `git -c core.whitespace=cr-at-eol diff --check` clean; no file above 50 MB; no em dash; no attribution line; wording scan clean (`wording_scan.csv`) |

Objectives now (head in brackets): HON_AFOLU BAU 440,801.58 (440,801.58), NDC 431,270.53 (428,444.86), LTS 431,603.68
(430,064.33); HON_IPPU BAU 2,826.27 (2,826.27), NDC 2,239.53 (2,186.71), LTS 2,225.09 (2,316.51); HON_WASTE BAU
6,711.26 (6,711.26), NDC 7,011.83 (7,025.44), LTS 7,007.59 (7,009.91).

The suite still reports 336 HON_WASTE value-register rows it cannot check (R1 unchecked, information only): 330 come
from EmissionsPenalty rows of the merged `_LAC_HUB/align_20261124T021708Z/value_register.csv` that name the scenarios
NDCcond and NDCincond, which the model no longer holds; 6 were there at the baseline (GAPS section 1, item 9).

## 7. Decisions for Luis

1. **HON_IPPU LTS after 2035 equals the NDC on HFC.** The rule 4b continuation of the 2030 to 2035 pace is shallower
   than the model's own NDC HFC path after 2035, so rule N2 replaced it by the NDC values in all 15 years. The LTS of
   HON_IPPU now differs from the NDC only by the clinker factor continuing below 0.665.
2. **Published totals far from the model's own measures.** At the model's own level the agriculture cut is 29 and 32
   percent of the NDC 3.0 figures and the UTCUTS cut is 5.0 and 6.7 times the figures; IPPU and waste lie within 23
   percent. Section 5 gives the numbers; no input follows them.
3. **Other countries' scaling tables.** `inputs/scenarios/sector_scaling_dr.csv`, `sector_scaling_ecu.csv` and
   `sector_scaling_jam.csv` (merged) still hold factors other than 1; rule N1 reads as applying to them too, outside
   this job's scope.
4. **Register rows naming removed scenarios.** The 330 rows of gate 6.9 sit in a merged folder; a later job can map
   NDCcond to NDC and drop NDCincond there.
5. **Gate models table.** `config/gates/models.csv` still lists the old scenario names of these models (unchanged from
   the original job); it needs a rebuild after merge.
