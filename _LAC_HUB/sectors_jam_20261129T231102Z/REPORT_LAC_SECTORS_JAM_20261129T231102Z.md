# REPORT LAC_SECTORS_JAM 20261129T231102Z

The scaling results of this report are superseded by `_LAC_HUB/rules_fix2_20261130T212454Z/`: since 30 November 2026 no input is scaled to a published total and no scenario carries an emissions cap.

Pull request: #21 (draft), on `main` after #20.

The Jamaica sector models JAM_AFOLU and JAM_WASTE now carry BAU, NDC and LTS only, built from NDC 3.0 (JAM-01) and the 2050 long-term strategy (JAM-02). History up to 2024 is the same in every scenario, LTS equals NDC through 2035, every scenario solves OPTIMAL, and the check suite at `b1` finds no FAIL for these models. Judgement calls are in GAPS, file changes in CHANGES.

## 1. Scenarios before and after

| Model | Before | After | How |
|---|---|---|---|
| JAM_AFOLU | BAU, NDC, LTS | BAU, NDC, LTS | names kept; NDC and LTS rebuilt from the published measures plus the model's own measures (ASSUMPTION) |
| JAM_WASTE | BAU, LTS | BAU, NDC, LTS | NDC added, equal to BAU (NDC 3.0 holds no waste measure); LTS equals BAU through 2035 and keeps the model's waste treatment limits after 2035 |

No scenario was removed or renamed, so no folder was deleted.

## 2. Published values and solved values

Published sector values of Jamaica and their use are listed in `sector_targets.csv` (48 rows). NDC 3.0 publishes forestry measures (p.7, p.16, p.17) but no sector emission figure for AFOLU or waste; its economy-wide and mixed-sector rows (JAM-T005 to T016, JAM-P008 to P014) are report only. IPPU and cement rows (JAM-T032, T033, T087, T088, T090, T092) are not modelled: Jamaica has no IPPU model. Values the #13 table lacks (JAM-T034 to T043) and the 2 of 3 row JAM-T096 got three readings that agree (`third_readings.csv`).

Measures loaded, against the solved models (`sector_targets_check.csv`; land areas in Mha, emissions in Mt CO2e):

| Value | Scenario | Measure | Model quantity | Published | Solved | Gap % |
|---|---|---|---|---|---|---|
| JAM-T036 | NDC | closed broadleaf forest 7.7 to 10 percent of land by 2035 | LU_DEN NDC minus BAU, 2035 | 0.025277 | 0.02529 | 0.05 |
| JAM-T039 | NDC | restore 2,200 ha of mangroves by 2030 | LU_MAN NDC minus BAU, 2030 | 0.0022 | 0.002194 | -0.26 |
| JAM-T040 | NDC | plus 1,000 ha of forested wetlands by 2035 | LU_MAN NDC minus BAU, 2035 | 0.0032 | 0.003191 | -0.29 |
| JAM-T096 | LTS | 4,000 ha more mangrove by 2050 | LU_MAN LTS minus BAU, 2050 | 0.004 | 0.00398 | -0.51 |
| JAM-T097 | LTS | afforestation 150 ha per year after 2035 | LU_SEC LTS minus NDC, 2050 | 0.00225 | 0.0022 | -2.22 |
| JAM-T100 | LTS | agroforestry on cropland, 27 ktCO2e per year by 2050 | LU_CROP LTS minus BAU, 2050 (label CO2eO) | -0.027 | -0.02711 | -0.41 |

The JAM-T097 gap comes from the B1 runner, which writes demands rounded to 4 decimals; 150 ha per year is 0.00015 Mha.

Values checked or reported:

| Value | Scenario | Quantity | Published | Solved | Use |
|---|---|---|---|---|---|
| JAM-T095 | NDC / LTS | forest 2050 minus 2021, Mha (3 percent of 10,991 km2) | at least 0.032973 | 0.065076 / 0.068076 | check, met |
| JAM-T093 | NDC | forest 2030 over 2021, minus 1 | 0.05 | 0.0627 | dated 2030, overruled by the NDC (rule 4) |
| JAM-T098 | NDC | livestock CO2e 2030 over 2021, minus 1 | -0.14 | -0.2849 | dated 2030, overruled by the NDC (rule 4) |
| JAM-T043 | all | lowest forest 2025 to 2055 minus 2021, Mha | 0 (no net loss, no year) | -0.002276 | reported; the value is BAU moving inside its ±1 percent band |
| LTS p.89 | BAU | waste CO2e 2050, reference projection, Mt | 1.3 | 1.305 | reference trajectory beside the model BAU (rule 3) |

Solved CO2e emissions, the single label of each model (Mt CO2e; `emissions_after.csv`, before in `emissions_baseline.csv`):

| Model | Scenario | 2021 | 2024 | 2030 | 2035 | 2036 | 2050 |
|---|---|---|---|---|---|---|---|
| JAM_AFOLU (CO2e) | BAU | 1.954 | 2.409 | 2.744 | 2.857 | 2.793 | 2.712 |
| JAM_AFOLU (CO2e) | NDC | 1.954 | 2.409 | 1.076 | 0.935 | 0.865 | 0.381 |
| JAM_AFOLU (CO2e) | LTS | 1.954 | 2.409 | 1.076 | 0.935 | 0.826 | -0.265 |
| JAM_WASTE (CO2e_WASTE) | BAU | 1.060 | 1.097 | 1.164 | 1.213 | 1.221 | 1.305 |
| JAM_WASTE (CO2e_WASTE) | NDC | 1.060 | 1.097 | 1.164 | 1.213 | 1.221 | 1.305 |
| JAM_WASTE (CO2e_WASTE) | LTS | 1.060 | 1.097 | 1.164 | 1.213 | 0.976 | 0.775 |

Before this job the AFOLU NDC gave 1.098 in 2030 and 0.985 in 2035; the published forest measures add sequestration. The waste LTS gave 1.050 in 2030 and 0.988 in 2035 before; it now equals the NDC (and BAU) through 2035.

## 3. Factors

No published sector emission figure applies to these two models (NDC 3.0 has none for AFOLU or waste; the long-term strategy's agriculture cuts are dated 2030 and overruled), so no scaling factor was solved. `inputs/scenarios/sector_scaling_jam.csv` records the six loaded measures and seven kept model measures with their ASSUMPTION sentences: factor 1 for kept measures (JAM_AFOLU-NDC-1 to NDC-4, JAM_AFOLU-LTS-1, JAM_WASTE-LTS-1) and 0 for the waste NDC (JAM_WASTE-NDC-1).

## 4. Gates (step 8)

| Gate | Result |
|---|---|
| 8.1 compile diff against the baseline | 25,461 differences, all explained: new waste NDC equal to BAU 24,636; LTS equals NDC 268; measures 488 (JAM-T036 255, JAM-T039/T040 93, JAM-T096 60, JAM-T097 60, JAM-T100 20); history 38; LTS waste demand row off 31. `compile_diff_unexplained.csv` is empty. No BAU key changed. |
| 8.2 history identity | 38 keys set to BAU; 0 keys up to 2024 where NDC or LTS differs from BAU |
| 8.3 LTS equals NDC through 2035 | 0 differing keys in both models (`lts_ndc_check.csv`) |
| 8.4 solve status | all six scenarios OPTIMAL (`solve_status.csv`) |
| 8.5 targets | every loaded measure within rounding of its published value; no emission figure applies, none unreachable |
| 8.6 scenario names | only BAU, NDC and LTS in the configuration and compiled outputs (`names_left.csv`; the `Default` A2 folders hold no scenario rows) |
| 8.7 suite at b1 | 0 FAIL, 445 WARN (repository models table); 0 FAIL, 447 WARN from a temporary copy whose models table lists the waste NDC |
| 8.8 hygiene | no `OSeMOSYS_Model.txt` in the diff; only the folders of the brief changed; tests pass (test_gates 33, test_ao_safe_save 5, test_ao_cost_repair_manager 4); `git diff --check` clean with CR at end of line allowed (pipeline CSVs are CRLF); no file above 50 MB; no em dash; no attribution line |

Suite counts per check (`gate_counts.csv`):

| Check | Class | Model | Before (main, #20) | After |
|---|---|---|---|---|
| R4 | FAIL | JAM_AFOLU | 14 | 0 |
| R4 | FAIL | JAM_WASTE | 1 | 0 |
| R5 | FAIL | JAM_AFOLU | 79 | 0 |
| R5 | FAIL | JAM_WASTE | 19 | 0 |
| R7 | WARN | JAM_AFOLU | 159 | 159 |
| R7 | WARN | JAM_WASTE | 6 | 6 |
| R8 | WARN | JAM_AFOLU | 3 | 3 |
| R8 | WARN | JAM_WASTE | 4 | 4 (6 with the waste NDC listed) |
| S3 | WARN | JAM_AFOLU | 15 | 15 |
| S6 | WARN | JAM_AFOLU | 258 | 258 |

Remaining WARN groups, all present on main before this job:
- R7 (165): activity limits with no workbook, rule or register origin, for example import, crop and settlement activity bands (IMP*, AG_*, GA_*, LU_SET, LU_OTL) written by formulas or by A2.
- R8 (7): free unlimited sources (SOIALL in JAM_AFOLU, two source technologies in JAM_WASTE per scenario).
- S3 (15): export fuels of JAM_AFOLU produced but not demanded in some years.
- S6 (258): OperationalLife and CapacityToActivityUnit of 43 JAM_AFOLU technologies left at the declared default.

The R5 FAILs on main were policy differences with no register row; this job's `scenario_difference_register.csv` carries the LAC_ALIGN register unchanged plus 124 rows, one per measure group of the two models.

## 5. Solve status and objectives

| Model | Scenario | Status | Objective before | Objective after |
|---|---|---|---|---|
| JAM_AFOLU | BAU | OPTIMAL | 18534.72677 | 18534.72677 |
| JAM_AFOLU | NDC | OPTIMAL | 18534.72677 | 18534.72677 |
| JAM_AFOLU | LTS | OPTIMAL | 18534.72677 | 18534.72677 |
| JAM_WASTE | BAU | OPTIMAL | 1318.499141 | 1318.499141 |
| JAM_WASTE | NDC | OPTIMAL | (new) | 1318.499141 |
| JAM_WASTE | LTS | OPTIMAL | 1630.541287 | 1550.132588 |

The step 0 baseline equals LAC_ALIGN's statuses; its objectives differ from LAC_ALIGN's `sector_baseline.csv` because those predate the costs merged in #19 (the #19 report gives the same values as here). The AFOLU objective is the same in all three scenarios because land use and emission factors carry no cost in the model.

## 6. Costs (rule 6)

No cost cell with BAU 0 and a policy value, and no cost cell with two different non-zero values, in either model; `cost_cells.csv` has no row.

## Decisions for Luis

1. **Long-term values dated 2030 (JAM-T093, T094, T098, T099).** Read as overruled because the NDC scenario holds values on forest area and livestock emission factors. If they should apply in LTS after 2035, JAM-T098 would set LTS livestock emissions to 14 percent below 2021 (about 1.77 Mt CO2e), above the NDC level of 1.36 Mt in 2035, so LTS livestock emissions would rise in 2036.
2. **Agroforestry on cropland (JAM-T100).** Loaded on the cropland emission factor, which reports in the label CO2eO, outside the sector's CO2e label. The model's earlier LTS cropland path gave about 0.88 Mt CO2e of reduction in 2050 on that label, more than 30 times the published 27 kt. The published value replaces it.
3. **Waste LTS after 2035.** No dated waste figure exists (the long-term strategy's 70 percent cut, 90 percent collection and sanitary landfill carry no year, p.92), so the model's own LTS limits stay from 2036 and start from the BAU level of 2035, a one-year step. A phase-in would need a rule.
4. **`config/gates/models.csv`.** JAM_WASTE still lists BAU|LTS; adding NDC (outside this job's scope) lets the suite check the new scenario from the repository.
5. **Model measures kept without a published value.** The NDC keeps the model's crop and livestock emission factor cuts (livestock factors 37 percent below BAU in 2030, 63 percent in 2050), the pasture sequestration factor and the secondary and dry forest increases, all labelled ASSUMPTION. None is published in NDC 3.0, which covers no agriculture.

No published figure is unreachable.
