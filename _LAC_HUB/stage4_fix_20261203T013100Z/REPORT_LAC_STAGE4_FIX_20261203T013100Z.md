# REPORT LAC_STAGE4_FIX 20261203T013100Z

Fix of #30 (branch `job/stage4-inputs`), as asked by `BRIEF_LAC_STAGE4_FIX.md`. The energy chain is not solved; every data file gets `glpsol --check` only.

## Summary

- **Guatemala:** the three fuel emission factors of the supply label are back in the IPCC order (fuel oil > gasoline > LPG). Only those cells change in the compiled and FINAL files.
- **OPT rules as data:** every OPT rule is a row of the class table.
  - Rule 2 holds 9 more plants at capacity 0 (20 plants in total).
  - Rule 3 keeps 15 technologies that have no sourced cost.
  - Rule 6 keeps 43 class and mode technologies and the whole JAM_TRANSPORT model (41 technologies).
  - Rule 7 writes 2,821 build limits from the capacity record.
  - The new suite check R13 finds no technology with a placeholder cost left open.
- **Build limits:** 50 rows for all six countries, one window 2000-2024, read from national statistics and the CEPAL SICA series.
  - Honduras solar is 388.0 MW (2015), not 59.9 MW (2018).
  - The headroom check finds no year where the build limits cannot reach the BAU lower limits.
  - The pathways need more than the record pace in 467 group-years.
- **Dry hydro:**
  - The factors are now computed on mid-year capacity.
  - The case scales hydro output limits as well as hydro availability, and releases the fossil upper limits.
  - The static checks P1 to P4 find nothing on the 21 files.
- **Checks:** suite at `b1` 0 FAIL, 5,346 WARN; at `final` with `--stage4` 0 FAIL, 4,726 WARN. Tests 48 + 8 + 4 + 5 pass. `glpsol --check` translates 95 of 95 files (18 base FINAL, 77 Stage 4).

## Commits added to #30

1. Guatemala fuel emission factors in IPCC order: fuel oil, gasoline, LPG (step 1)
2. OPT rules as data: zero capacity, no sourced cost, transport structure, pace; check R13 and tests (step 2)
3. Build limits for six countries, dry hydro factors on mid-year capacity, dry hydro case rows (steps 3 to 5)
4. LAC_STAGE4_FIX job folder: report, gaps, changes, step tables, gate results and scripts (step 7)

## Step 0. Tests and baseline

- **Tests** at the head of #30: test_gates 46, test_stage4 5, test_ao_cost_repair_manager 4, test_ao_safe_save 5, all pass.
- **Baseline:** 72 compiled `_0` files, 18 FINAL files and 77 Stage 4 files, kept with SHA-256 (`baseline_files.csv`); none missing.
- **Suite:** at `b1`, 0 FAIL and 5,346 WARN; at `final` with `--stage4`, 0 FAIL and 4,732 WARN (1,017 on the base files, 3,715 on the Stage 4 files).

## Step 1. Guatemala fuel emission factors

**IPCC 2006 Guidelines, Volume 2, Chapter 2, Table 2.2** (source IPCC2006-V2-CH2), default CO2 factors for stationary combustion:

| Fuel | kg CO2 per TJ |
|---|---|
| Residual fuel oil | 77,400 |
| Motor gasoline | 69,300 |
| Liquefied petroleum gases | 63,100 |

The order confirms the fix. Each model value is the IPCC factor in Mt CO2 per PJ (kg per TJ divided by 1,000,000: 77,400 gives 0.0774) plus the same 0.0002568 for the other gases of CO2e (0.0774 + 0.0002568 = 0.0776568).

| Cell (sheet GHGs) | Technology | Before | After |
|---|---|---|---|
| C3 | DIST_FOI | 0.0695568 | 0.0776568 |
| C4 | DIST_GSL | 0.0631568 | 0.0695568 |
| C6 | DIST_LPG | 0.0776568 | 0.0631568 |

- DIST_FLEXFUEL (C5) stays 0.0631568; it is listed in GAPS.
- GUA_ENERGY was recompiled (A2, then B1, the three scenarios, check mode) and its three FINAL files rebuilt. All 18 FINAL files were rebuilt and translated.

**Gate** (`step1_gate.csv`, `step1_gate_cells.csv`):
- 84 of the 90 compiled and FINAL files are byte-identical to the baseline.
- The six GUA_ENERGY files (`BAU_0`, `NDC_0`, `LTS_0` and the three FINAL files) differ in exactly 99 keys each, all EmissionActivityRatio of DIST_FOI, DIST_GSL and DIST_LPG on CO2e_sources.
- In BAU the three values equal the workbook cells in all 33 years.
- In NDC and LTS, DIST_FOI and DIST_LPG equal the cells. The DIST_GSL ratio of new to old equals 0.0695568 / 0.0631568 exactly in 2018-2024, and within the 4-decimal rounding of the file in 2025-2050 (GAPS, judgement 7).
- History through 2024 is equal in BAU, NDC and LTS (63 cells per kind of file).

## Step 2. OPT rules as data

Rows added to `config/scenarios/opt_limit_classes.csv` (columns `selection` and `computed_set` added; class `kept` added). They sit ahead of R04 to R09.

| Row | Parameter | Selection | Set | Class | Writes |
|---|---|---|---|---|---|
| OPT6b | all | pattern, model JAM_TRANSPORT | every technology | kept | BAU value |
| OPT2 | TotalAnnualMaxCapacity | computed | power plants at 0 in every year after 2024 in the compiled BAU | physical | compiled BAU value (0) |
| OPT6a | all | computed | technologies of rule R09 whose output fuel carries a demand in the compiled BAU | kept | BAU value |
| OPT3 | all | computed | power plants and rule R09 technologies with CapitalCost absent or at or below `placeholder_cost_at_or_below` (1) after 2024 | kept | BAU value |
| OPT7 | TotalAnnualMaxCapacityInvestment | computed | power plants named in `build_rate_limits.csv` | physical | record limit, with the two guards |

### Rule 2, plants held at zero (`opt_zero_capacity.csv`)

All 20 power plants at 0 in the compiled BAU. The nine of section 3 (CR PWRSUG; RD PPCCFOIDSL, PPCCTNGSDSL; ECU PPGEO, PPPVDS; HON PPBGS, PPCOA, PPNGS, PPNUC) change from 99999 to 0, 26 keys each. That gives 234 keys in OPT, and the same in LTSOPT. The other eleven already held 0.

| Model | Technology | Compiled BAU | BAU FINAL | OPT |
|---|---|---|---|---|
| CR_ENERGY | PP_WNDOFS | 0 | 0 | 0 |
| CR_ENERGY | PWRSUG | 0 | 99999 | 0 |
| RD_ENERGY | PPCCFOIDSL | 0 | 99999 | 0 |
| RD_ENERGY | PPCCTNGSDSL | 0 | 99999 | 0 |
| RD_ENERGY | PPGEO | 0 | 0 | 0 |
| RD_ENERGY | PPHROR | 0 | 0 | 0 |
| RD_ENERGY | PPPVTS | 0 | 0 | 0 |
| RD_ENERGY | PPWNDOFF | 0 | 0 | 0 |
| ECU_Energy | PPGEO | 0 | 99999 | 0 |
| ECU_Energy | PPPVDS | 0 | 99999 | 0 |
| HON_ENERGY | PPBGS | 0 | 99999 | 0 |
| HON_ENERGY | PPCOA | 0 | 99999 | 0 |
| HON_ENERGY | PPNGS | 0 | 99999 | 0 |
| HON_ENERGY | PPNUC | 0 | 99999 | 0 |
| HON_ENERGY | PPPVDS | 0 | 0 | 0 |
| HON_ENERGY | PPPVT2 | 0 | 0 | 0 |
| HON_ENERGY | PPPVTS | 0 | 0 | 0 |
| HON_ENERGY | PPWNDS | 0 | 0 | 0 |
| JAM_ENERGY | PPPVTS | 0 | 0 | 0 |
| JAM_ENERGY | PPWNDOFF | 0 | 0 | 0 |

### Rule 3, no sourced cost (`opt_no_cost.csv`)

Found: the ten expected technologies and five more, all closed anyway (GAPS, judgement 5).
- CR PP_WNDOFS and PWRSUG: capacity 0 by rule 2.
- ECU PPGEO: capacity 0 by rule 2.
- ECU PPWNDOFF and PPWNDONS: no output, no limit key.

| Model | Technology | Lowest CapitalCost after 2024 | Keys kept |
|---|---|---|---|
| CR_ENERGY | PP_SPV_US_H2 | absent | 26 |
| CR_ENERGY | PP_WNDOFS | absent | 26 |
| CR_ENERGY | PP_WND_OF_H2 | absent | 26 |
| CR_ENERGY | PP_WND_US_H2 | absent | 26 |
| CR_ENERGY | PWRSUG | absent | 26 |
| CR_ENERGY | TRNFRERAIDSL | absent | 26 |
| CR_ENERGY | TRNFRERAIELE | absent | 26 |
| CR_ENERGY | TRNFRERAIHYBDSL | absent | 26 |
| CR_ENERGY | TRNPASRAIDSL | absent | 26 |
| CR_ENERGY | TRNPASRAIHYBDSL | absent | 26 |
| ECU_Energy | PPGEO | 1.0 | 52 |
| ECU_Energy | PPPVDS | 1.0 | 52 |
| ECU_Energy | PPWNDOFF | absent | 0 |
| ECU_Energy | PPWNDONS | absent | 0 |
| ECU_Energy | TRXTRAIELE | absent | 26 |

### Rule 6, transport structure (`opt_transport_structure.csv`)

- **6a:** 43 class and mode technologies (CR 10, RD 13, ECU 1, GUA 10, HON 9), as section 3 lists them.
- **6b:** JAM_TRANSPORT, every limit key of its 41 technologies with keys.

| Model | Rule | Technologies | Keys kept |
|---|---|---|---|
| CR_ENERGY | OPT6a | TRNBUS, TRNFREHEA, TRNFRELIG, TRNFRERAI, TRNMIC, TRNMOT, TRNPASRAI, TRNSED, TRNSUV, TRNTAX | 520 |
| RD_ENERGY | OPT6a | Techs_Auto, Techs_Bus_Efi, Techs_Buses_Micro, Techs_Buses_Pub, Techs_Buses_Tur, Techs_He_Freight, Techs_Li_Freight, Techs_Motos, Techs_SUV, Techs_Taxi, Techs_Telef, Techs_Trains, Techs_Trains_Freight | 676 |
| ECU_Energy | OPT6a | Techs_Rail | 52 |
| GUA_ENERGY | OPT6a | Techs_Auto, Techs_Buses_Micro, Techs_Buses_Pri, Techs_Buses_Pub, Techs_He_Freight, Techs_Li_Freight, Techs_Motos, Techs_Telef, Techs_Trains, Techs_Trains_Freight | 520 |
| HON_ENERGY | OPT6a | Techs_Auto, Techs_Buses_Micro, Techs_Buses_Pub, Techs_Buses_Tur, Techs_He_Freight, Techs_Li_Freight, Techs_Motos, Techs_SUV, Techs_Taxi | 468 |
| JAM_TRANSPORT | OPT6b | 41 technologies | 2232 |

### Rule 7, pace (`opt_build_limits.csv`)

- 2,821 TotalAnnualMaxCapacityInvestment keys in OPT and in LTSOPT: CR 260, RD 598, ECU 754, GUA 364, HON 442, JAM 403.
- **Guard "committed build above the limit":** applies in 12 technology-years, where BAU commits more than the record.
  - GUA: PPGEO 2030, 2034 and 2040; PPPVD 2033; PPPVT 2028; PPPVTS 2030; PPWNDON 2032.
  - JAM: PPHROR 2027, 2028 and 2029; PPPVT 2027 and 2028.
- **Guard "file maximum below the limit":** never applies.

### R13 and the cost completeness list

- R13 (`gates/standard.py`, row in `config/gates/checks.csv`) runs at `final` with `--stage4` on the scenarios of roles `opt` and `lts_optimal`. It finds 0 technologies.
- `opt_cost_completeness.csv` replaces the list of #30. It holds every technology of that list and of the rule 2 and rule 3 tables (88), with the rule that now closes or keeps it. Every one of the 64 technologies of #30 is now covered by rule 2, 3 or 6.

### Classes per model (`opt_classes.csv`)

| Model | pin | physical | kept | keys that change | changed in #30 |
|---|---|---|---|---|---|
| CR_ENERGY | 2,392 | 2,678 | 780 | 1,987 | 2,377 |
| RD_ENERGY | 2,938 | 3,354 | 676 | 3,052 | 3,026 |
| ECU_Energy | 1,430 | 5,980 | 182 | 1,809 | 1,107 |
| GUA_ENERGY | 2,418 | 3,302 | 520 | 2,311 | 2,389 |
| HON_ENERGY | 2,106 | 2,808 | 468 | 2,394 | 2,316 |
| JAM_ENERGY | 620 | 2,976 | 0 | 919 | 516 |
| JAM_TRANSPORT | 0 | 589 | 2,232 | 0 | 2,066 |
| Total | 11,904 | 21,687 | 4,858 | 12,472 | 13,797 |

#30 had 35,654 keys (16,710 pin, 18,944 physical). There are 2,795 more keys now: the rule 7 keys that the BAU FINAL file did not hold (2,821 less the 26 keys of GUA PPGEO, which already held 1.0). The keys that change are:
- 5,438 released pins of R09;
- 2,634 of R07;
- 1,345 of R06;
- 234 rule 2 capacities;
- 2,821 rule 7 build limits.

## Step 3. Build limits for six countries

`config/scenarios/rules/build_rate_limits.csv` now has 50 rows, with one window, 2000-2024, for all six countries. Sources in the order of the brief:
- **National statistics:** ARCONEL for Ecuador; the Integrated Resource Plans and the regulator's expansion plans for Jamaica; ICE / CENCE for Costa Rica, which matches CEPAL exactly in 2023 and 2024.
- **CEPAL SICA series:** Costa Rica, Guatemala and Honduras, editions 2009 to 2024.

The Ember file was not needed for any group. Every document is in `sources.csv` with its SHA-256.

| Country | Group | Plants | MW | Year | Source | Locator |
|---|---|---|---|---|---|---|
| DominicanRepublic | solar | PPPVT, PPPVD, PPPVTHYD | 269.60 | 2023 | OC_MEM2024 | OC Memoria Anual 2024 Tabla 36 p.126; PPPVTHYD (solar plant feeding hydrogen production) added to the group of its energy source |
| DominicanRepublic | wind | PPWNDON | 187.00 | 2019 | OC_MEM2024 | Tabla 36 p.126 |
| DominicanRepublic | hydro | PPHDAM, PPDHYD | 89.62 | 2012 | OC_MEM2024 | Tabla 36 p.126 |
| DominicanRepublic | biomass | PPBIM, PPDBIM | 30.00 | 2017 | OC_MEM2024 | Tabla 36 p.126 (San Pedro Bio-Energy) |
| DominicanRepublic | coal | PPCOA | 782.00 | 2019 | OC_MEM2024 | Tabla 36 p.126 (Punta Catalina) |
| DominicanRepublic | oil engines and turbines | PPICEFOI, PPICEGASFOI, PPAFOI, PPADSL, PPDDSL, PPDFOI, PPDGSL, PPDGLP, PPCCFOIDSL, PPCCTDSL | 225.20 | 2013 | OC_MEM2024 | Tabla 36 p.126 internal combustion engines; the 376.05 MW step of 2012 crosses the break between Tablas 35 and 36 (new market participants enter) and is not used |
| DominicanRepublic | natural gas | PPCCTNGS, PPCCTNGSDSL, PPANGS, PPDNGS | 359.25 | 2017 | OC_MEM2024 | Tabla 36 p.125 combined cycle |
| DominicanRepublic | biogas | PPDBGS | none |  | OC_MEM2024 | no limit: the record does not report biogas apart |
| CostaRica | solar | PWRSPVTRN, PWRSPVDTR, PP_SPV_DG | 10.1 | 2024 | CEPAL_SICA2024 | Cuadro 28 p.46 |
| CostaRica | wind | PWRWNONS | 81.6 | 2015 | CEPAL_SICA2015 | Cuadro 25 p.47 |
| CostaRica | hydro | PWRHYDDAM, PWRHYDROR | 392.7 | 2016 | CEPAL_SICA2023 | Cuadro 28 p.46 |
| CostaRica | geothermal | PWRGEO | 55.0 | 2019 | CEPAL_SICA2024 | Cuadro 28 p.46 |
| CostaRica | biomass | PWRBMS | 20.0 | 2009 | CEPAL_CA2012 | Cuadro 13 p.30 Cogeneracion |
| CostaRica | oil engines and turbines | PWRFOI, PWRDSL | 240.8 | 2008 | CEPAL_CA2012 | Cuadro 13 p.30 Diesel plus Gas (Vapor blank) |
| Guatemala | solar | PPPVT, PPPVT2, PPPVTS, PPPVD, PPPVDS | 80.0 | 2015 | CEPAL_SICA2015 | Cuadro 40 p.62 |
| Guatemala | wind | PPWNDON | 75.9 | 2015 | CEPAL_SICA2015 | Cuadro 40 p.62 |
| Guatemala | hydro | PPHDAM, PPHROR | 263.3 | 2016 | CEPAL_SICA2023 | Cuadro 45 p.63 |
| Guatemala | geothermal | PPGEO | 15.0 | 2007 | CEPAL_CA2012 | Cuadro 26 p.44 Geo |
| Guatemala | biomass | PPBIM | 178.5 | 2016 | CEPAL_SICA2023 | Cuadro 45 p.63 Cogeneracion |
| Guatemala | biogas | PPBGS | 3.6 | 2017 | CEPAL_SICA2023 | Cuadro 45 p.63 Biogas |
| Guatemala | coal | PPCOA | 300.0 | 2015 | CEPAL_SICA2015 | Grafico 7 p.65, plant additions of 2015 |
| Guatemala | oil engines and turbines | PPDSL, PPFOI | 113.5 | 2003 | CEPAL_CA2012 | Cuadro 26 p.44 Vapor plus Diesel plus Gas |
| Guatemala | natural gas | PPNGS | none |  | CEPAL_SICA2023 | no limit: no addition on record (Cuadro 47 p.65 shows gas turbines of 4.0 MW in 2022 and 2023, year of entry not given) |
| Honduras | solar | PPPVT, PPPVT2, PPPVTS, PPPVD, PPPVDS | 388.0 | 2015 | CEPAL_SICA2015 | Cuadro 49 p.73 |
| Honduras | wind | PPWNDON, PPWNDS | 102.0 | 2011 | CEPAL_SICA2015 | Cuadro 49 p.73 |
| Honduras | hydro | PPHDAM, PPHROR | 110.8 | 2020 | CEPAL_SICA2024 | Cuadro 53 p.71 |
| Honduras | biomass | PPBIM | 44.0 | 2011 | CEPAL_SICA2015 | Cuadro 49 p.73 Cogeneracion |
| Honduras | geothermal | PPGEO | 35.0 | 2017 | CEPAL_SICA2024 | Cuadro 53 p.71 |
| Honduras | oil engines and turbines | PPICEDSL, PPFOI, PPGTDSL, PPGTGLP | 322.9 | 2004 | CEPAL_CA2012 | Cuadro 33 p.52 Diesel plus Gas |
| Honduras | coal | PPCOA, PPCOK | 60.0 | 2016 | CEPAL_SICA2016 | Cuadro 47 p.73 steam turbines 81.0 (2016) against 21.0 (2015, CEPAL_SICA2015 Cuadro 51 p.75); the same page names Becosa 60.0 MW in 2016 |
| Honduras | natural gas | PPNGS | none |  | CEPAL_SICA2024 | no limit: no natural gas plant in the record |
| Honduras | biogas | PPBGS | none |  | CEPAL_SICA2024 | no limit: the record does not report biogas apart |
| Honduras | nuclear | PPNUC | none |  | CEPAL_SICA2024 | no limit: no nuclear plant in the record |
| Ecuador | solar | PPPVT, PPPVTS, PPPVD, PPPVDS | 22.50 | 2014 | ECU-ARC-2015 | effective capacity, Tabla No. 94 PDF p180 |
| Ecuador | wind | PPWNDON, PPWNDONS, PPWNDOFF, PPWNDD | 28.57 | 2022 | ECU-ARC-2024 | effective capacity, Tabla Nro. 29 PDF p45 |
| Ecuador | hydro | PPHD, PPIHD, PPHDAMAB, PPHDAMAM, PPHDAMAS, PPHDAMPM, PPHDAMPS, PPHRORAB, PPHRORAM, PPHRORAS, PPHRORPM, PPHRORPS | 2016.66 | 2016 | ECU-ARC-2024 | effective capacity, Tabla Nro. 29 PDF p45 |
| Ecuador | biomass | PPBIM, PPIBIM | 43.00 | 2014 | ECU-ARC-2015 | effective capacity, bagasse, Tabla No. 94 PDF p180 |
| Ecuador | biogas | PPBGS | 4.74 | 2017 | ECU-ARC-2024 | effective capacity, Tabla Nro. 29 PDF p45 |
| Ecuador | geothermal | PPGEO | none |  | ECU-ARC-2024 | no limit: no geothermal plant in any edition |
| Ecuador | natural gas | PPNGS, PPRNGS | 145.75 | 2002 | ECU-ARC-2002 | effective capacity, Termica Gas Natural PDF p74 (none in the 2001 edition, PDF p38) |
| Ecuador | oil engines and turbines | PPDSL, PPFOI, PPCRU, PPRDSL, PPDFOI, PPDDSL, PPILPG | 243.05 | 2006 | ECU-ARC-2015 | effective capacity, No Renovable Termica of Tabla No. 94 PDF p180 and of the 2013 edition PDF p37 |
| Jamaica | solar | PPPVT, PPPVTS, PPPVD, PPPVDS | 37.5 | 2019 | JAM-IRP2022 | printed p38 (PDF p39) |
| Jamaica | wind | PPWNDON, PPWNDONS, PPWNDOFF | 60.3 | 2016 | JAM-IRP2018 | Figure 63 PDF p139 plant list with in-service years |
| Jamaica | hydro | PPHDAM, PPHROR | 6.3 | 2014 | JAM-IRP2018 | Figure 63 PDF p139 |
| Jamaica | biomass | PPBIM | 5.0 | 2016 | JAM-IRP2018 | Figure 63 PDF p139 |
| Jamaica | geothermal | PPGEO | none |  | JAM-IRP2018 | no limit: no geothermal plant on record |
| Jamaica | biogas | PPBGS | none |  | JAM-IRP2018 | no limit: no biogas plant on record |
| Jamaica | natural gas | PPNGS | 194.0 | 2019 | JAM-IRP2022 | printed p38 (PDF p39) and Table 5-1 PDF p40 |
| Jamaica | oil diesel turbines and combined cycle | PPDSL | 114.0 | 2003 | JAM-OUR-GEP2010 | Table 6.7-1 PDF p72 |
| Jamaica | oil heavy fuel oil engines and steam | PPFOI | 65.5 | 2012 | JAM-OUR-GEP2010 | PDF p27 |

### Findings

- **Honduras solar:** the record is 388.0 MW in 2015 (CEPAL_SICA2015, Cuadro 49 p.73: blank in 2014, 388 in 2015; Cuadro 51 lists 12 plants of 2015 that sum to 388.0), not 59.9 MW in 2018. The row is corrected.
- **Honduras, the rest:** the window is now 2000-2024 for every group.
  - Wind goes from 50.0 (2017) to 102.0 MW (2011), and biomass from 37.5 (2016) to 44.0 MW (2011).
  - The single fossil row (234.9 MW, 2024) becomes oil 322.9 MW (2004), coal 60.0 MW (2016) and natural gas with no record.
- **Dominican rows:** one error found and corrected. PPPVTHYD, a solar plant open in OPT, belonged to no group; it now belongs to the solar group. The other values stay.
- **Groups with no addition on record** keep an empty value and get no limit:

  | Country | Group | Plant | Status in OPT |
  |---|---|---|---|
  | Dominican Republic | biogas | PPDBGS | open |
  | Ecuador | geothermal | PPGEO | closed by rule 2 |
  | Guatemala | natural gas | PPNGS | open |
  | Honduras | natural gas | PPNGS | closed by rule 2 |
  | Honduras | biogas | PPBGS | closed by rule 2 |
  | Honduras | nuclear | PPNUC | closed by rule 2 |
  | Jamaica | geothermal | PPGEO | not open |
  | Jamaica | biogas | PPBGS | not open |

- **Group membership:** every power plant open in OPT belongs to exactly one group of its country (`open_plants_groups.csv`: 96 open plants, none in no group, none in two).
- **Sources that disagree by more than 10 percent:**
  - **Guatemala, 2023 against 2024 CEPAL edition, 2016-2023:** biomass 1,049.2 / 906.9 against 644.8 / 577.6 MW; geothermal 49.2 / 62.7 against 33.6 / 38.2; thermal 1,547.2 against 1,294.7 (2016). The 2024 edition prints effective capacity; the 2023 edition (installed) is used.
  - **Ecuador oil, 2006:** ARCONEL multiannual series +243.05 MW against the unit-type tables of the annual editions, +338.06 MW. The multiannual series is used (GAPS, judgement 15).
  - **Ecuador, ARCONEL against UNdata** (all fuel-burning capacity): 1,424.4 against 1,906 (1999), 2,108.6 against 2,429 (2007), 3,108.8 against 3,969 (2015). Wind 71.13 against 50 and solar 28.17 against 71 (2023). ARCONEL is kept (national source).
  - **Jamaica, plant lists against UNdata:** solar 57 against 77 (2019-2023); biomass 5 against 32; hydro 22.37 against 33 to 35 (2002-2006); oil 2003, a 114 MW addition against +40. The national documents are kept.
  - **Jamaica solar 2019:** the 2022 IRP text gives 37.5 MW in 2019, its Table 5-1 gives 20.0 in 2019 and 57.0 in 2020. The text is used.
  - **Guatemala biogas 2014:** 1.3 MW in CEPAL_CA2014 against a blank in CEPAL_SICA2015.

### Headroom (`build_rate_headroom.csv`, `build_rate_min_capacity.csv`)

**No finding.** In every country and year after 2024, the largest output of the power plants under residual capacity plus the cumulative build limits (capacity factor by year split, availability, capacity to activity unit, the kept activity upper limits) is above the sum of the power plant lower limits of BAU FINAL. The bounded plants alone suffice as well.

Smallest margins, all in 2025:

| Country | Output (PJ) | Lower limits (PJ) |
|---|---|---|
| Costa Rica | 60.69 | 51.29 |
| Dominican Republic | 133.33 | 98.26 |
| Ecuador | 548.69 | 125.90 |
| Guatemala | 71.83 | 51.68 |
| Honduras | 110.20 | 47.00 |
| Jamaica | 20.21 | 15.58 |

No technology and year has TotalAnnualMinCapacity of BAU FINAL above residual capacity plus the cumulative build limit.

### Pace of the published pathways (`pace_against_pathways.csv`, report only)

There are 467 group-years in which the capacity the FINAL lower limits need grows faster than the record. The table below gives, per country, scenario and group, the years, the largest build needed and the record. The rows of 2025 measure the step from the last history year (GAPS, judgement 18).

| Country | Scenario | Group | Years above the record | Largest build needed, MW (year) | Record, MW |
|---|---|---|---|---|---|
| CostaRica | BAU | oil engines and turbines | 2025 | 718.7 (2025) | 240.8 |
| CostaRica | BAU | wind | 17 years, 2027 to 2050 | 119.9 (2050) | 81.6 |
| CostaRica | LTS | oil engines and turbines | 2025 | 726.7 (2025) | 240.8 |
| CostaRica | LTS | solar | 2027, 2036 | 17.3 (2036) | 10.1 |
| CostaRica | LTS | wind | 24 years, 2027 to 2050 | 362.1 (2036) | 81.6 |
| CostaRica | NDC | oil engines and turbines | 2025 | 726.7 (2025) | 240.8 |
| CostaRica | NDC | solar | 2027 | 14.5 (2027) | 10.1 |
| CostaRica | NDC | wind | 19 years, 2027 to 2050 | 302.7 (2027) | 81.6 |
| DominicanRepublic | BAU | oil engines and turbines | 2025 | 2760.5 (2025) | 225.2 |
| DominicanRepublic | BAU | solar | 12 years, 2039 to 2050 | 441.9 (2050) | 269.6 |
| DominicanRepublic | LTS | oil engines and turbines | 17 years, 2025 to 2050 | 2770.8 (2025) | 225.2 |
| DominicanRepublic | LTS | solar | 15 years, 2036 to 2050 | 534.0 (2050) | 269.6 |
| DominicanRepublic | NDC | oil engines and turbines | 2025, 2032, 2039, 2040 | 2770.8 (2025) | 225.2 |
| DominicanRepublic | NDC | solar | 15 years, 2036 to 2050 | 439.4 (2050) | 269.6 |
| Ecuador | BAU | biogas | 2025 | 132.6 (2025) | 4.7 |
| Ecuador | BAU | biomass | 2025 | 94.4 (2025) | 43.0 |
| Ecuador | BAU | natural gas | 2025 | 217.6 (2025) | 145.8 |
| Ecuador | BAU | solar | 26 years, 2025 to 2050 | 350.8 (2036) | 22.5 |
| Ecuador | BAU | wind | 25 years, 2026 to 2050 | 267.0 (2036) | 28.6 |
| Ecuador | LTS | biogas | 2025 | 132.7 (2025) | 4.7 |
| Ecuador | LTS | biomass | 2025 | 94.5 (2025) | 43.0 |
| Ecuador | LTS | natural gas | 2025 | 217.8 (2025) | 145.8 |
| Ecuador | LTS | solar | 26 years, 2025 to 2050 | 671.7 (2032) | 22.5 |
| Ecuador | LTS | wind | 25 years, 2026 to 2050 | 512.7 (2032) | 28.6 |
| Ecuador | NDC | biogas | 2025 | 132.7 (2025) | 4.7 |
| Ecuador | NDC | biomass | 2025 | 94.5 (2025) | 43.0 |
| Ecuador | NDC | natural gas | 2025 | 217.8 (2025) | 145.8 |
| Ecuador | NDC | solar | 26 years, 2025 to 2050 | 671.7 (2032) | 22.5 |
| Ecuador | NDC | wind | 25 years, 2026 to 2050 | 512.7 (2032) | 28.6 |
| Guatemala | BAU | biogas | 2025 | 7.1 (2025) | 3.6 |
| Guatemala | BAU | geothermal | 2030, 2034, 2040 | 235.0 (2040) | 15.0 |
| Guatemala | BAU | oil engines and turbines | 2025, 2035, 2036, 2037 | 149.1 (2025) | 113.5 |
| Guatemala | BAU | solar | 11 years, 2028 to 2050 | 217.7 (2028) | 80.0 |
| Guatemala | BAU | wind | 8 years, 2038 to 2050 | 139.4 (2050) | 75.9 |
| Guatemala | LTS | biogas | 2025 | 8.0 (2025) | 3.6 |
| Guatemala | LTS | geothermal | 2030 | 100.0 (2030) | 15.0 |
| Guatemala | LTS | oil engines and turbines | 2025, 2036 | 210.1 (2025) | 113.5 |
| Guatemala | LTS | solar | 16 years, 2027 to 2050 | 926.1 (2036) | 80.0 |
| Guatemala | LTS | wind | 22 years, 2027 to 2050 | 792.7 (2036) | 75.9 |
| Guatemala | NDC | biogas | 2025 | 8.0 (2025) | 3.6 |
| Guatemala | NDC | geothermal | 2030 | 100.0 (2030) | 15.0 |
| Guatemala | NDC | oil engines and turbines | 2025 | 210.1 (2025) | 113.5 |
| Guatemala | NDC | solar | 14 years, 2027 to 2040 | 529.1 (2033) | 80.0 |
| Guatemala | NDC | wind | 22 years, 2027 to 2050 | 304.2 (2032) | 75.9 |
| Honduras | BAU | biomass | 2025 | 73.5 (2025) | 44.0 |
| Honduras | BAU | hydro | 2026 | 135.1 (2026) | 110.8 |
| Honduras | BAU | oil engines and turbines | 2029 | 808.3 (2029) | 322.9 |
| Honduras | LTS | biomass | 2025 | 73.5 (2025) | 44.0 |
| Honduras | LTS | hydro | 2026 | 134.8 (2026) | 110.8 |
| Honduras | NDC | biomass | 2025 | 73.5 (2025) | 44.0 |
| Honduras | NDC | hydro | 2026 | 134.8 (2026) | 110.8 |
| Jamaica | BAU | hydro | 2027, 2028, 2029 | 12.9 (2027) | 6.3 |
| Jamaica | BAU | oil diesel turbines and combined cycle | 2025 | 208.0 (2025) | 114.0 |
| Jamaica | BAU | oil heavy fuel oil engines and steam | 2025 | 93.9 (2025) | 65.5 |
| Jamaica | BAU | solar | 2027, 2028 | 133.0 (2028) | 37.5 |
| Jamaica | LTS | hydro | 2027, 2028, 2029 | 12.9 (2027) | 6.3 |
| Jamaica | LTS | oil diesel turbines and combined cycle | 2025 | 208.0 (2025) | 114.0 |
| Jamaica | LTS | oil heavy fuel oil engines and steam | 2025 | 93.9 (2025) | 65.5 |
| Jamaica | LTS | solar | 28 years, 2027 to 2055 | 184.0 (2036) | 37.5 |
| Jamaica | LTS | wind | 2029, 2037, 2041 | 67.9 (2037) | 60.3 |
| Jamaica | NDC | hydro | 2027, 2028, 2029 | 12.9 (2027) | 6.3 |
| Jamaica | NDC | oil diesel turbines and combined cycle | 2025 | 208.0 (2025) | 114.0 |
| Jamaica | NDC | oil heavy fuel oil engines and steam | 2025 | 93.9 (2025) | 65.5 |
| Jamaica | NDC | solar | 11 years, 2027 to 2040 | 145.1 (2030) | 37.5 |
| Jamaica | NDC | wind | 2029 | 66.0 (2029) | 60.3 |

What this means for LTS-OPT:
- At the record pace, the wind and solar capacity that the LTS pins need cannot be built in Costa Rica, Ecuador, Guatemala and Jamaica, and in the Dominican Republic for solar after 2036.
- With rule 7, LTS-OPT can reach the LTS emissions only through other plants or lower demand. Otherwise its emission cap will need slack in those years.

## Step 4. Dry hydro factors with mid-year capacity

Each factor is the lowest yearly capacity factor divided by the mean, 2001-2024 (24 years). Capacity is the mean of the year and the year before (Ember yearly file, EMBER-YEARLY-2025).

| Country | Factor | Expected | #30 (end-of-year capacity) | Lowest year |
|---|---|---|---|---|
| Costa Rica | 0.7834 | 0.783 | 0.7955 | 2019 |
| Dominican Republic | 0.5535 | 0.553 | 0.5586 | 2001 |
| Ecuador | 0.8415 | 0.841 | 0.7805 | 2005 |
| Guatemala | 0.7070 | 0.707 | 0.6989 | 2019 |
| Honduras | 0.6765 | 0.677 | 0.6726 | 2004 |
| Jamaica | 0.5276 | 0.528 | 0.5313 | 2001 |

All six are within 0.002 of the expected values.

## Step 5. Dry hydro case rule

- **`config/scenarios/stage4_cases.csv`:** three rows for the case.
  - Hydro CapacityFactor times the factor.
  - Hydro activity lower and upper limits times the factor.
  - Fossil activity upper limits released to the no-limit value of `config/gates/no_limit_values.csv`.
- **`stage4_apply.apply_dry_hydro`:**
  - scales the hydro limits after 2024 and rounds them to the Stage 2 limit digits (4), leaving no-limit values as they are;
  - releases the fossil upper limits, except on the plants of rule 2;
  - leaves the fossil lower limits unchanged.
- **The 21 files** were rebuilt. `dry_hydro_cells.csv` lists 6,333 changed limit cells outside CapacityFactor.

Costa Rica, BAU 2030 (`dry_hydro_spot.csv`, factor 0.7834):

| Technology | Limit | Before | After |
|---|---|---|---|
| PWRHYDDAM | lower | 16.2293 | 12.714 |
| PWRHYDDAM | upper | 17.0408 | 13.3498 |
| PWRHYDROR | lower | 19.0522 | 14.9255 |
| PWRDSL | lower | 2.039 | 2.039 |
| PWRDSL | upper | 2.141 | 99999 |
| PWRFOI | lower | 4.1394 | 4.1394 |
| PWRFOI | upper | 4.3464 | 99999 |

**Static feasibility:** the propagation checks P1 to P4 run on every file the suite reads at `final` with `--stage4`. They give 0 findings on the 21 dry hydro files, as at the head of #30.

## Step 6. Rebuild and gates

- **Rebuild:** OPT and LTSOPT for the seven energy-chain models, and the fuel high, fuel low and dry hydro cases of BAU, NDC and LTS: 77 Stage 4 files.
- **Comparison with the baseline** (`compile_diff.csv`): 123 files byte-identical, 44 with every key difference explained, 0 unexplained (`compile_diff_unexplained.csv` is empty). The explained keys by category:

  | Category | Keys |
  |---|---|
  | Guatemala cells | 1,683 (base, OPT, LTSOPT and case files of GUA_ENERGY) |
  | Rule 2 capacity 0 | 468 (OPT and LTSOPT) |
  | Kept by rule 3 or 6 at the BAU FINAL value | 4,628 |
  | Kept by rule 6b in JAM_TRANSPORT | 4,132 (2,066 in each of OPT and LTSOPT) |
  | Rule 7 build limits | 5,642 |
  | Hydro CapacityFactor at the new factor | 1,824 |
  | Dry hydro limit cells | 6,333 |

- **OPT against BAU FINAL** (`opt_gates.csv`), pass in all seven models:
  - history keys identical;
  - the keys that differ are exactly the released pins, the rule 2 capacities and the rule 7 limits;
  - JAM_TRANSPORT OPT equals its BAU file in every key;
  - the 43 class and mode technologies and the technologies of `opt_no_cost.csv` differ in 0 keys;
  - every EmissionsPenalty is 0.
- **LTSOPT against OPT** (`ltsopt_gates.csv`): only the AnnualEmissionLimit placeholders differ (CR 78 keys on three labels; RD, ECU, GUA, HON 26; JAM 31; JAM_TRANSPORT 0). Pass in all seven.
- **Case files** (`case_gates.csv`): 63 of 63 pass. The fuel cases differ only in VariableCost cells of the price table. The dry hydro cases differ only in hydro CapacityFactor, hydro activity limits and fossil upper limits after 2024, exactly the cells of `dry_hydro_cells.csv`. History is identical.
- **Suite** (`gate_counts.csv`):
  - at `b1`: 0 FAIL, 5,346 WARN (no count moved);
  - at `final` with `--stage4`: 0 FAIL, 4,726 WARN (1,017 base, 3,709 Stage 4).
  - The only count that moved is R8 on the Stage 4 files, 6 fewer. CR PP_SPV_US_H2, PP_WND_OF_H2 and PP_WND_US_H2 were free unlimited sources in OPT and LTSOPT of #30. Rule 3 now keeps their activity upper limit of 0.
  - R13 is new and finds 0.
- **Tests:** test_gates 48 (2 new), test_stage4 8 (3 new), test_ao_cost_repair_manager 4, test_ao_safe_save 5. All pass.
- **Final checks:**
  - no `OSeMOSYS_Model.txt` in the diff;
  - nothing outside the write scope;
  - `gates/models_table.py --check` exits 0;
  - `git diff --check` (cr-at-eol) is clean;
  - no file above 50 MB;
  - no em dash added (`PIPELINE_WORKFLOW.md` keeps the 17 it had);
  - generated data files stay out of git.

## `glpsol --check` per file

| Model | File | Result | Rows | Columns |
|---|---|---|---|---|
| CR_ENERGY | BAU FINAL | translated | 2,843,813 | 2,822,927 |
| CR_ENERGY | NDC FINAL | translated | 2,843,911 | 2,822,953 |
| CR_ENERGY | LTS FINAL | translated | 2,843,926 | 2,822,953 |
| CR_ENERGY | BAU_fuel_high | translated | 2,843,813 | 2,822,927 |
| CR_ENERGY | BAU_fuel_low | translated | 2,843,813 | 2,822,927 |
| CR_ENERGY | BAU_dry_hydro | translated | 2,843,813 | 2,822,927 |
| CR_ENERGY | NDC_fuel_high | translated | 2,843,911 | 2,822,953 |
| CR_ENERGY | NDC_fuel_low | translated | 2,843,911 | 2,822,953 |
| CR_ENERGY | NDC_dry_hydro | translated | 2,843,911 | 2,822,953 |
| CR_ENERGY | LTS_fuel_high | translated | 2,843,926 | 2,822,953 |
| CR_ENERGY | LTS_fuel_low | translated | 2,843,926 | 2,822,953 |
| CR_ENERGY | LTS_dry_hydro | translated | 2,843,926 | 2,822,953 |
| CR_ENERGY | OPT | translated | 2,843,282 | 2,822,927 |
| CR_ENERGY | LTSOPT | translated | 2,843,282 | 2,822,927 |
| RD_ENERGY | BAU FINAL | translated | 3,631,526 | 3,605,498 |
| RD_ENERGY | NDC FINAL | translated | 3,631,727 | 3,605,524 |
| RD_ENERGY | LTS FINAL | translated | 3,631,721 | 3,605,524 |
| RD_ENERGY | BAU_fuel_high | translated | 3,631,526 | 3,605,498 |
| RD_ENERGY | BAU_fuel_low | translated | 3,631,526 | 3,605,498 |
| RD_ENERGY | BAU_dry_hydro | translated | 3,631,526 | 3,605,498 |
| RD_ENERGY | NDC_fuel_high | translated | 3,631,727 | 3,605,524 |
| RD_ENERGY | NDC_fuel_low | translated | 3,631,727 | 3,605,524 |
| RD_ENERGY | NDC_dry_hydro | translated | 3,631,727 | 3,605,524 |
| RD_ENERGY | LTS_fuel_high | translated | 3,631,721 | 3,605,524 |
| RD_ENERGY | LTS_fuel_low | translated | 3,631,721 | 3,605,524 |
| RD_ENERGY | LTS_dry_hydro | translated | 3,631,721 | 3,605,524 |
| RD_ENERGY | OPT | translated | 3,630,476 | 3,605,498 |
| RD_ENERGY | LTSOPT | translated | 3,630,476 | 3,605,498 |
| ECU_Energy | BAU FINAL | translated | 3,106,499 | 3,085,332 |
| ECU_Energy | NDC FINAL | translated | 3,106,499 | 3,085,332 |
| ECU_Energy | LTS FINAL | translated | 3,106,499 | 3,085,332 |
| ECU_Energy | BAU_fuel_high | translated | 3,106,499 | 3,085,332 |
| ECU_Energy | BAU_fuel_low | translated | 3,106,499 | 3,085,332 |
| ECU_Energy | BAU_dry_hydro | translated | 3,106,499 | 3,085,332 |
| ECU_Energy | NDC_fuel_high | translated | 3,106,499 | 3,085,332 |
| ECU_Energy | NDC_fuel_low | translated | 3,106,499 | 3,085,332 |
| ECU_Energy | NDC_dry_hydro | translated | 3,106,499 | 3,085,332 |
| ECU_Energy | LTS_fuel_high | translated | 3,106,499 | 3,085,332 |
| ECU_Energy | LTS_fuel_low | translated | 3,106,499 | 3,085,332 |
| ECU_Energy | LTS_dry_hydro | translated | 3,106,499 | 3,085,332 |
| ECU_Energy | OPT | translated | 3,106,172 | 3,085,332 |
| ECU_Energy | LTSOPT | translated | 3,106,172 | 3,085,332 |
| GUA_ENERGY | BAU FINAL | translated | 2,333,398 | 2,313,175 |
| GUA_ENERGY | NDC FINAL | translated | 2,333,432 | 2,313,201 |
| GUA_ENERGY | LTS FINAL | translated | 2,333,447 | 2,313,201 |
| GUA_ENERGY | BAU_fuel_high | translated | 2,333,398 | 2,313,175 |
| GUA_ENERGY | BAU_fuel_low | translated | 2,333,398 | 2,313,175 |
| GUA_ENERGY | BAU_dry_hydro | translated | 2,333,398 | 2,313,175 |
| GUA_ENERGY | NDC_fuel_high | translated | 2,333,432 | 2,313,201 |
| GUA_ENERGY | NDC_fuel_low | translated | 2,333,432 | 2,313,201 |
| GUA_ENERGY | NDC_dry_hydro | translated | 2,333,432 | 2,313,201 |
| GUA_ENERGY | LTS_fuel_high | translated | 2,333,447 | 2,313,201 |
| GUA_ENERGY | LTS_fuel_low | translated | 2,333,447 | 2,313,201 |
| GUA_ENERGY | LTS_dry_hydro | translated | 2,333,447 | 2,313,201 |
| GUA_ENERGY | OPT | translated | 2,332,713 | 2,313,175 |
| GUA_ENERGY | LTSOPT | translated | 2,332,713 | 2,313,175 |
| HON_ENERGY | BAU FINAL | translated | 2,986,506 | 2,964,283 |
| HON_ENERGY | NDC FINAL | translated | 2,986,783 | 2,964,309 |
| HON_ENERGY | LTS FINAL | translated | 2,986,776 | 2,964,309 |
| HON_ENERGY | BAU_fuel_high | translated | 2,986,506 | 2,964,283 |
| HON_ENERGY | BAU_fuel_low | translated | 2,986,506 | 2,964,283 |
| HON_ENERGY | BAU_dry_hydro | translated | 2,986,506 | 2,964,283 |
| HON_ENERGY | NDC_fuel_high | translated | 2,986,783 | 2,964,309 |
| HON_ENERGY | NDC_fuel_low | translated | 2,986,783 | 2,964,309 |
| HON_ENERGY | NDC_dry_hydro | translated | 2,986,783 | 2,964,309 |
| HON_ENERGY | LTS_fuel_high | translated | 2,986,776 | 2,964,309 |
| HON_ENERGY | LTS_fuel_low | translated | 2,986,776 | 2,964,309 |
| HON_ENERGY | LTS_dry_hydro | translated | 2,986,776 | 2,964,309 |
| HON_ENERGY | OPT | translated | 2,985,802 | 2,964,283 |
| HON_ENERGY | LTSOPT | translated | 2,985,802 | 2,964,283 |
| JAM_ENERGY | BAU FINAL | translated | 4,859,817 | 4,832,548 |
| JAM_ENERGY | NDC FINAL | translated | 4,859,860 | 4,832,548 |
| JAM_ENERGY | LTS FINAL | translated | 4,859,842 | 4,832,548 |
| JAM_ENERGY | BAU_fuel_high | translated | 4,859,817 | 4,832,548 |
| JAM_ENERGY | BAU_fuel_low | translated | 4,859,817 | 4,832,548 |
| JAM_ENERGY | BAU_dry_hydro | translated | 4,859,817 | 4,832,548 |
| JAM_ENERGY | NDC_fuel_high | translated | 4,859,860 | 4,832,548 |
| JAM_ENERGY | NDC_fuel_low | translated | 4,859,860 | 4,832,548 |
| JAM_ENERGY | NDC_dry_hydro | translated | 4,859,860 | 4,832,548 |
| JAM_ENERGY | LTS_fuel_high | translated | 4,859,842 | 4,832,548 |
| JAM_ENERGY | LTS_fuel_low | translated | 4,859,842 | 4,832,548 |
| JAM_ENERGY | LTS_dry_hydro | translated | 4,859,842 | 4,832,548 |
| JAM_ENERGY | OPT | translated | 4,859,689 | 4,832,548 |
| JAM_ENERGY | LTSOPT | translated | 4,859,689 | 4,832,548 |
| JAM_TRANSPORT | BAU_fuel_high | translated | 1,366,575 | 1,351,276 |
| JAM_TRANSPORT | BAU_fuel_low | translated | 1,366,575 | 1,351,276 |
| JAM_TRANSPORT | BAU_dry_hydro | translated | 1,366,575 | 1,351,276 |
| JAM_TRANSPORT | NDC_fuel_high | translated | 1,366,709 | 1,351,307 |
| JAM_TRANSPORT | NDC_fuel_low | translated | 1,366,709 | 1,351,307 |
| JAM_TRANSPORT | NDC_dry_hydro | translated | 1,366,709 | 1,351,307 |
| JAM_TRANSPORT | LTS_fuel_high | translated | 1,366,685 | 1,351,307 |
| JAM_TRANSPORT | LTS_fuel_low | translated | 1,366,685 | 1,351,307 |
| JAM_TRANSPORT | LTS_dry_hydro | translated | 1,366,685 | 1,351,307 |
| JAM_TRANSPORT | OPT | translated | 1,366,575 | 1,351,276 |
| JAM_TRANSPORT | LTSOPT | translated | 1,366,575 | 1,351,276 |
