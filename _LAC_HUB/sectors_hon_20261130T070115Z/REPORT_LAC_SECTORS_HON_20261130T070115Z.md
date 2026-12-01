# REPORT LAC_SECTORS_HON 20261130T070115Z

The scaling results of this report are superseded by `_LAC_HUB/sectors_hon_fix_20261130T212507Z/`: since 30 November 2026 no input is scaled to a published total.

Pull request: #27 (draft), branch `job/sectors-hon`, from `main` at #21 (start check: tree as the brief names
it). Energy models untouched and never solved.

## 1. Outcome

- HON_AFOLU, HON_IPPU and HON_WASTE carry BAU, NDC and LTS only. All nine scenarios solve OPTIMAL.
- History (years up to 2024) is identical in every scenario (0 differing keys); LTS equals NDC in every value through
  2035 (0 differing keys); every EmissionsPenalty is 0; the same cost in every scenario.
- NDC 3.0 sector figures (p.25), matched under rule 1d as the NDC's percentage cut against its own sector BAU
  (Tabla 2, p.24) applied to the model BAU: IPPU and waste met within 0.05 percent in 2030 and 2035; agriculture
  unreachable (the scaling stops at a physical bound); LULUCF unreachable within 1 percent (the 4-decimal precision of
  the workbook values; gap +14.4 and +15.0 percent). Both are listed in GAPS under "For the Discussion".
- Published measures loaded (rule 1a): clinker factor of cement 0.676 (2030) and 0.665 (2035); solid waste generation
  5 and 10 percent below BAU; rate of use of recoverable waste 22 and 30 percent. All equal their published values in
  NDC and LTS (`sector_targets_check.csv`).
- Suite at b1: 0 FAIL in the three models (baseline: the #20 counts exactly).
- No long-term strategy of Honduras is published (rule 4c): the SERNA library holds a 2025-2050 strategy document
  whose authors are Climate Lead Group consultants and whose foreword is an unfilled placeholder, a lead and not a
  source (`lts_search.csv`). The NDC 3.0 states no economy-wide 2050 figure (searched for 2050, 67 and neutralidad):
  the 67 percent cut against the trend scenario in 2050 is printed only in that strategy document (PDF p.8 and p.113),
  so no gap to a published 2050 figure is given.

## 2. Scenarios before and after

| model | before | after | what the removed scenario held |
|---|---|---|---|
| HON_AFOLU | BAU, NDP, NDC | BAU, NDC, LTS | NDP (National Decarbonization Plan vision): the NDC measures plus deeper agriculture, land-use, power and transport measures after 2035 (1,042 keys differ from NDC, 675 after 2035); its 2050 agriculture and land values are the LTS end points (rule 4a) |
| HON_IPPU | BAU, NDCincond, NDCcond | BAU, NDC (from NDCcond), LTS (new) | NDCincond: equal to NDCcond in every compiled key |
| HON_WASTE | BAU, NDCincond, NDCcond | BAU, NDC (from NDCcond), LTS (new) | NDCincond: equal to NDCcond in every compiled key |

## 3. Published figures and solved values

Units: HON_AFOLU Mt CO2e, HON_IPPU and HON_WASTE kt CO2e (the models reproduce the BTR1 inventory of 2022). The figure
in model terms is the published cut over the NDC's own sector BAU (Tabla 2) times the model BAU (absolute value for
LULUCF, whose model BAU is a net removal). LTS equals NDC in 2030 and 2035.

| value | model, labels | year | published (kt) | NDC sector BAU (kt) | share | model BAU | figure in model terms | solved NDC cut | gap | factor |
|---|---|---|---|---|---|---|---|---|---|---|
| HON-T010 | HON_AFOLU, agriculture labels | 2030 | 4,534.3 | 6,924 | 0.6549 | 6.559 | 4.295 | 1.765 | -58.9 % | 1.3443 (bound) |
| HON-T011 | HON_AFOLU, agriculture labels | 2035 | 6,801.5 | 7,169 | 0.9487 | 6.750 | 6.404 | 2.956 | -53.8 % | 1.3443 (bound) |
| HON-T016 | HON_AFOLU, CO2e_LULUCF without rice | 2030 | 503.8 | 28,062 | 0.0180 | -5.564 | 0.0999 | 0.1142 | +14.4 % | 0.0372 |
| HON-T017 | HON_AFOLU, CO2e_LULUCF without rice | 2035 | 755.7 | 42,432 | 0.0178 | -5.564 | 0.0991 | 0.1139 | +15.0 % | 0.0224 |
| HON-T012 | HON_IPPU, CO2e_IPPU | 2030 | 503.8 | 3,062 | 0.1645 | 2,721.51 | 447.78 | 447.78 | 0.0 % | 1.2346 |
| HON-T013 | HON_IPPU, CO2e_IPPU | 2035 | 755.7 | 3,550 | 0.2129 | 3,039.26 | 646.98 | 646.98 | 0.0 % | 1.1158 |
| HON-T014 | HON_WASTE, CO2e_WASTE | 2030 | 503.8 | 3,173 | 0.1588 | 3,343.88 | 530.93 | 530.89 | -0.01 % | 1.2971 |
| HON-T015 | HON_WASTE, CO2e_WASTE | 2035 | 755.7 | 3,501 | 0.2159 | 3,913.62 | 844.77 | 845.18 | +0.05 % | 1.0858 |

Factors: one per model part and target year, held from 2025 to 2030, linear to 2035, held after
(`inputs/scenarios/sector_scaling_hon.csv`). Solves used in the search: IPPU 3 and 3, waste 4 and 3, LULUCF 3 and 3 on
6-decimal trial values (which met the figure: 0.0998 and 0.0990 Mt) and 6 and 6 on 4-decimal values, agriculture none
(the bound is found on the tables). The livestock cumulative figure HON-T036 (2,100 kt to 2035) is not matched; the
model's cumulative cut of the livestock labels 2021-2035 is 5.18 Mt in NDC (`sector_targets_check.csv`).

Solved CO2e by scenario (`emissions_final.csv`; baseline in `emissions_baseline.csv`):

| model, group | year | BAU | NDC | LTS |
|---|---|---|---|---|
| HON_AFOLU agriculture (Mt) | 2030 | 6.559 | 4.794 | 4.794 |
| HON_AFOLU agriculture (Mt) | 2035 | 6.750 | 3.793 | 3.793 |
| HON_AFOLU agriculture (Mt) | 2050 | 7.348 | 3.174 | 3.719 |
| HON_AFOLU land (Mt) | 2030 | -5.564 | -5.678 | -5.678 |
| HON_AFOLU land (Mt) | 2035 | -5.564 | -5.678 | -5.678 |
| HON_AFOLU land (Mt) | 2050 | -5.565 | -5.805 | -19.813 |
| HON_IPPU (kt) | 2030 | 2,721.51 | 2,273.73 | 2,273.73 |
| HON_IPPU (kt) | 2035 | 3,039.26 | 2,392.28 | 2,392.28 |
| HON_IPPU (kt) | 2050 | 3,953.66 | 2,267.34 | 2,690.56 |
| HON_WASTE (kt) | 2030 | 3,343.88 | 2,812.99 | 2,812.99 |
| HON_WASTE (kt) | 2035 | 3,913.62 | 3,068.44 | 3,068.44 |
| HON_WASTE (kt) | 2050 | 5,866.28 | 4,239.02 | 3,841.78 |

## 4. Measures

Loaded (rule 1a, `measure_cells.csv`, three readings each in `third_readings.csv`):
- HON_IPPU clinker factor (HON-S01, HON-S02 on the BTR fraction 0.75, HON-S03): 0.676 in 2030, 0.665 in 2035, held
  after in NDC; raw material input 1 minus the factor; the cap of traditional clinker follows the factor.
- HON_WASTE per capita generation (HON-T046, HON-T047): BAU generation x 0.95 (2030) and x 0.90 (2035).
- HON_WASTE rate of use of recoverable waste (HON-S04, HON-S05): 0.22 (2030) and 0.30 (2035) of the generated waste,
  with the collection chains rebuilt from the mass balance.
Not loaded and why (`sector_targets.csv`): HFC consumption against the Kigali baseline (the base quantity is not in the
NDC), forest loss in conservation areas (no conservation-area split), landfill capacity of Tegucigalpa (a site
capacity, not a yearly flow), and the farm, area, site and plant counts of p.29, p.30, p.32 and p.38 (not model
quantities).

## 5. Solve status and objectives

| model | scenario | baseline status | baseline objective | final status | final objective |
|---|---|---|---|---|---|
| HON_AFOLU | BAU | OPTIMAL | 440,208.19 | OPTIMAL | 440,801.58 |
| HON_AFOLU | NDC | OPTIMAL | 431,932.83 | OPTIMAL | 428,444.86 |
| HON_AFOLU | LTS | | | OPTIMAL | 430,064.33 |
| HON_AFOLU | NDP | OPTIMAL | 436,301.05 | removed | |
| HON_IPPU | BAU | OPTIMAL | 1,871.29 | OPTIMAL | 2,826.27 |
| HON_IPPU | NDC (NDCcond) | OPTIMAL | 2,344.62 | OPTIMAL | 2,186.71 |
| HON_IPPU | LTS | | | OPTIMAL | 2,316.51 |
| HON_IPPU | NDCincond | OPTIMAL | 2,344.62 | removed | |
| HON_WASTE | BAU | OPTIMAL | 4,080.80 | OPTIMAL | 6,711.26 |
| HON_WASTE | NDC (NDCcond) | OPTIMAL | 6,403.61 | OPTIMAL | 7,025.44 |
| HON_WASTE | LTS | | | OPTIMAL | 7,009.91 |
| HON_WASTE | NDCincond | OPTIMAL | 6,403.61 | removed | |

Every data file was solved on its own with glpsol (`sector_baseline.csv`, `solve_status.csv`). BAU objectives rise
because BAU now pays the costs the policy scenarios paid where BAU held 0 (rule 6: HFC equipment, wastewater
treatment, land-use technologies). The baseline statuses agree with LAC_ALIGN's; its objectives differ (that run came
before the cost changes of #19 and #20, and it holds no HON_IPPU row).

## 6. Gates

| gate | result |
|---|---|
| 8.1 compile comparison | 5,660 differences, all explained (history, cost, scaled, measure, rule 4); `compile_diff_unexplained.csv` empty |
| 8.2 history | 776 values set by the history rule (`history_identity.csv`); `history_identity_check.csv` empty |
| 8.3 LTS equals NDC through 2035 | 0 differing keys (`lts_ndc_check.csv`) |
| 8.4 solves | 9 of 9 OPTIMAL (`solve_status.csv`) |
| 8.5 targets | IPPU and waste met; agriculture and LULUCF unreachable with gaps; measures equal (`sector_targets_check.csv`) |
| 8.6 names | 0 names other than BAU, NDC, LTS (`names_left.csv`) |
| 8.7 suite at b1 | baseline 678 FAIL (equal to the #20 counts), final 0 FAIL (`gate_counts.csv`) |
| 8.8 hygiene | wording scan: 4 ASSUMPTION sentences, no listed word, no em dash (`wording_scan.csv`); no model file in the diff; changes only in the three model folders, `inputs/scenarios/sector_scaling_hon.csv` and this folder; tests pass (35, 5, 4); `git -c core.whitespace=cr-at-eol diff --check` clean; no file above 50 MB; no attribution line |

FAIL counts, baseline to final: HON_AFOLU R4 164 to 0, R5 398 to 0; HON_IPPU R5 68 to 0; HON_WASTE R5 48 to 0. The
suite ran from a scratch copy of the root whose models table lists BAU, NDC and LTS for these models.

Remaining WARN groups (final, all present at the baseline):

| check | HON_AFOLU | HON_IPPU | HON_WASTE | what |
|---|---|---|---|---|
| R7 | 446 | 39 | 44 | limit values with no workbook, rule or register origin found by the suite (UNTRACED) |
| R8 | 47 | 6 | 3 | technologies with no input fuel, no limit and zero cost |
| S3 | 115 | 3 | 12 | fuels produced but neither demanded, used nor tagged |
| S6 | 124 | | | no explicit value; the declared default applies |

The suite also reports 336 HON_WASTE value-register rows it could not check (R1 unchecked, information only; 6 at the
baseline); the cause was not traced (GAPS section 5).

## 7. Decisions for Luis

1. **Agriculture unreachable (For the Discussion).** The NDC 3.0 agriculture cut (4,534.3 kt in 2030, 6,801.5 kt in
   2035) is 65.5 and 94.9 percent of the NDC's own agriculture BAU; applied to the model it asks for 4.30 and 6.40 Mt.
   The model's agriculture measures, scaled up to the point where the dolomite liming factor of cropland reaches 0
   (factor 1.344), cut 1.76 and 2.96 Mt. The p.25 split looks arithmetic (the economy-wide cut minus energy, split in
   three), so the agriculture figure may not be a sector target the NDC means to hold.
2. **LULUCF within 15 percent, not 1 percent (For the Discussion).** The figure in model terms is 0.10 Mt on a net
   flow of -5.6 Mt, finer than the 4-decimal workbook values resolve (a forest technology emits about 528 Mt per unit of
   activity, so a 0.0001 step moves the flow by about 0.05 Mt). On 6-decimal trial values the factor 0.0372 met it
   (0.0998 Mt). Keeping the figure would need more decimals in the runners' policy rows. The figure itself scales the
   model's land-use measures down to about 2 to 4 percent of their size (its own NDC land cut was 2.50 Mt in 2030).
3. **HON-T043 against HON-T016.** Read as the same 1 percent of the national BAU (503.8 kt), as used here. The hub
   table reads p.30 as 1 percent of the LULUCF BAU (280.6 kt in the NDC's own terms); that reading gives 0.056 Mt.
4. **LTS above NDC after 2035 in two places.** HON_IPPU: the NDC rows keep the model's own HFC path after 2035 (scaled
   by the 2035 factor), which falls faster than the 2030 to 2035 pace that rule 4b continues (2050: LTS 2,690.6 kt,
   NDC 2,267.3 kt). HON_AFOLU agriculture: the LTS line runs to the unscaled NDP 2050 values while NDC holds the scaled
   ones (2050: LTS 3.72 Mt, NDC 3.17 Mt).
5. **HON_AFOLU energy and transport rows.** They keep their NDC values in NDC and LTS (no figure of this model covers
   them; NDP's energy and transport changes after 2035 are not carried into LTS).
6. **Gate models table and registers.** `config/gates/models.csv` still lists BAU|NDP|NDC and BAU|NDCincond|NDCcond
   for these models (outside this job's scope); it needs a rebuild after merge. This folder's register holds the
   Honduras sector rows only.
