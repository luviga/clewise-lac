# REPORT LAC_SECTORS_CR (stamp 20261130T070101Z)

The scaling results of this report are superseded by `_LAC_HUB/sectors_cr_fix_20261130T212450Z/`: since 30 November 2026 no input is scaled to a published total.

Pull request: #26 (draft), branch `job/sectors-cr`, from `main` at #21 (start check: tree as the brief names it).
Energy models untouched and never solved.

## 1. Outcome

- CR_AFOLU, CR_IPPU and CR_WASTE carry BAU, NDC and LTS only. Every scenario of every model solves OPTIMAL.
- NDC (NDC 3.0, 2025, conditional part included): CR_IPPU meets its published IPPU figure within 1 percent in 2030
  and 2035 (factor 1). CR_AFOLU and CR_WASTE cannot reach theirs: a physical bound stops the factor at 1 (the model
  NDC already holds deforestation and untreated sewage at or near zero), so both solve at their own NDC and the gaps
  are listed for the discussion (section 4; GAPS section 2).
- LTS equals NDC in every value through 2035. After 2035 each LTS value runs from the NDC to the 2050 value of the
  model's own higher-ambition scenario (DCC, then removed), and the 2050 sector levels of the National
  Decarbonization Plan apply through rule 1d: CR_IPPU met (factor 3.633859), CR_WASTE unreachable (bound at 1),
  CR_AFOLU already below the plan's level, recorded as met as a maximum.
- History (years up to 2024) is identical in every scenario of every model; the same cost in every scenario (198
  CR_IPPU cells took the NDC HFC equipment cost into BAU; CR_AFOLU and CR_WASTE had no cost difference).
- The published clinker factor (0.66 in 2030, 0.62 in 2035, PIUP-2) is loaded exactly on CR_IPPU.
- Suite at b1 from a scratch root with a regenerated models table: 0 FAIL in the three models (section 6).

## 2. Scenarios before and after

| model | before (activated) | after | removed |
|---|---|---|---|
| CR_AFOLU | BAU, NDCincond, NDCcond, DCC | BAU, NDC, LTS | NDCincond, DCC (2050 values used by LTS), Electrical rows of LTS and LTSNZ |
| CR_IPPU | BAU, NDCincond, NDCcond, DCC | BAU, NDC, LTS | NDCincond, DCC (2050 values used by LTS) |
| CR_WASTE | BAU, NDCincond, NDCcond, DCC | BAU, NDC, LTS | NDCincond, DCC (2050 values used by LTS) |

What the removed scenarios held is in GAPS section 5. DCC is not equal to NDCcond in CR_IPPU (75 keys) and CR_WASTE
(400 keys), against the brief's fact list, so rule 4a applies in all three models (GAPS item 1).

## 3. Published values

The NDC prints no sector totals; each contribution prints its estimated reduction in 2030 and 2035 (p.54 to p.76),
read three times (layout text, a second text extractor, the page image; `third_readings.csv`). Sector figures:
IPPU = PIUP-1 + PIUP-2 (168 and 385 kt CO2e), AFOLU = AG-1 to AG-7 + FOLU-1 to FOLU-4 (2,331 and 3,426 kt), waste
= RE-1 to RE-3 (748 and 1,298 kt). Model units: CR_IPPU and CR_WASTE in t CO2e, CR_AFOLU in Mt CO2e
(`sector_targets.csv`). The plan's Table 4 (p.34) gives 2050 levels from the 2012 inventory: matched by rule 1d as
its cut against its own base case applied to the model BAU (IPPU 0.7234, agriculture 0.7220, waste 0.7205, net
forest area -0.5714 of |BAU|).

## 4. Published figures and solved values (kt CO2e)

| value | model, label | year | published | NDC | LTS | gap (NDC) | result |
|---|---|---|---|---|---|---|---|
| CR-SF-IPPU-2030 (PIUP-1 + PIUP-2), cut | CR_IPPU, CO2e_IPPU | 2030 | 168 | 168.32 | 168.32 | +0.19 % | met |
| CR-SF-IPPU-2035, cut | CR_IPPU, CO2e_IPPU | 2035 | 385 | 384.68 | 384.68 | -0.08 % | met |
| CR-SF-AFOLU-2030 (AG + FOLU), cut | CR_AFOLU, sum of CO2E_ labels | 2030 | 2,331 | 1,919.03 | 1,919.03 | -17.67 % | unreachable |
| CR-SF-AFOLU-2035, cut | CR_AFOLU, sum of CO2E_ labels | 2035 | 3,426 | 2,683.15 | 2,683.15 | -21.68 % | unreachable |
| CR-SF-WASTE-2030 (RE-1 to RE-3), cut | CR_WASTE, CO2e_WASTE | 2030 | 748 | 671.64 | 671.64 | -10.21 % | unreachable |
| CR-SF-WASTE-2035, cut | CR_WASTE, CO2e_WASTE | 2035 | 1,298 | 1,153.95 | 1,153.95 | -11.10 % | unreachable |
| CR-T078 (rule 1d level: BAU 2,560.06 x 0.2766) | CR_IPPU, CO2e_IPPU | 2050 | 708.10 | | 708.07 | -0.004 % (LTS) | met |
| CR-T080 (rule 1d level: BAU 4,414.48 x 0.2795) | CR_WASTE, CO2e_WASTE | 2050 | 1,233.68 | | 1,920.59 | +55.68 % (LTS) | unreachable |
| CR-T079 + CR-T081 (rule 1d level: agriculture 1,022.27 + land -89.85) | CR_AFOLU, sum of CO2E_ labels | 2050 | 932.42 | | -3,153.99 | below the level | met as a maximum |

Plan levels against the model BAU of 2050 (reported, never targets): plan base case IPPU 1,410, agriculture 5,900,
waste 2,970, net forest area -3,500 kt (from the 2012 inventory); model BAU IPPU 2,560.06, agriculture labels
3,677.70, waste 4,414.48, land labels -57.18 kt.

Factors (`inputs/scenarios/sector_scaling_cr.csv`):

| model | NDC 2030 | NDC 2035 | LTS 2050 | what sets it |
|---|---|---|---|---|
| CR_IPPU | 1 | 1 | 3.633859 | published figures (met) |
| CR_AFOLU | 1 | 1 | 1 | NDC: bound limit 1.0002; LTS: below the plan's level (met as a maximum) |
| CR_WASTE | 1 | 1 | 1 | bound limit 1 (a solve at 1.1 is infeasible) |

Factor search: CR_IPPU LTS 3 solves (1.0: 2,050.4 kt; 1.5: 1,795.6 kt; 3.633859: 708.07 kt against 708.10,
`work/secant_CR_IPPU_lts_2050.csv`). No NDC search was needed: CR_IPPU met at 1, the others stop at 1.

Solved emissions (kt CO2e; CR_AFOLU is the sum of its ten CO2E_ category labels):

| model | year | BAU | NDC | LTS |
|---|---|---|---|---|
| CR_AFOLU | 2024 | -669.8 | -669.8 | -669.8 |
| CR_AFOLU | 2030 | -133.7 | -2,052.7 | -2,052.7 |
| CR_AFOLU | 2035 | 471.4 | -2,211.8 | -2,211.8 |
| CR_AFOLU | 2040 | 1,253.6 | -2,460.4 | -2,584.8 |
| CR_AFOLU | 2050 | 3,620.5 | -2,767.3 | -3,154.0 |
| CR_IPPU | 2024 | 2,057.1 | 2,057.1 | 2,057.1 |
| CR_IPPU | 2030 | 2,326.3 | 2,157.9 | 2,157.9 |
| CR_IPPU | 2035 | 2,438.4 | 2,053.8 | 2,053.8 |
| CR_IPPU | 2040 | 2,517.6 | 2,069.6 | 1,659.0 |
| CR_IPPU | 2050 | 2,560.1 | 2,078.0 | 708.1 |
| CR_WASTE | 2024 | 2,823.6 | 2,823.6 | 2,823.6 |
| CR_WASTE | 2030 | 3,200.6 | 2,529.0 | 2,529.0 |
| CR_WASTE | 2035 | 3,507.2 | 2,353.2 | 2,353.2 |
| CR_WASTE | 2040 | 3,818.5 | 2,257.9 | 2,193.9 |
| CR_WASTE | 2050 | 4,414.5 | 2,070.6 | 1,920.6 |

Measures (`sector_targets_check.csv`): CR-SM-CLK-2030 and CR-SM-CLK-2035 equal in NDC and LTS (0.66, 0.62);
CR-T047 and CR-T048 (HFC consumption against the Kigali baseline) reported, not loaded: the model NDC HFC demand is
21.9 percent (2030) and 14.5 percent (2035) above its own 2020 to 2022 average (an HFC-only base, without
the HCFC part of the Kigali baseline);
sanitation share (RE-3) 38.4 percent in 2035 against 38 percent; FOLU-1 negative forest balance: met (land labels negative in every year from 2025 to 2035). Measures with no
lever are in GAPS section 4.

## 5. Solve status and objectives (final runs)

| model | BAU | NDC | LTS |
|---|---|---|---|
| CR_AFOLU | OPTIMAL 1,225,126.16 | OPTIMAL 1,225,342.19 | OPTIMAL 1,225,342.19 |
| CR_IPPU | OPTIMAL 190.07 | OPTIMAL 150.49 | OPTIMAL 106.85 |
| CR_WASTE | OPTIMAL 6,288.46 | OPTIMAL 7,322.28 | OPTIMAL 7,433.65 |

CR_IPPU BAU rises from 0 to 190.07 because BAU now carries the HFC equipment cost (rule 6); LTS falls to 106.85
because it buys less HFC equipment.

Baseline (`sector_baseline.csv`): every scenario OPTIMAL; CR_IPPU BAU 0 (no cost in BAU before rule 6), NDCcond
150.49; CR_WASTE BAU 6,288.46 and NDCcond 7,322.28 (LAC_ALIGN's step 0, before #19 and #20, had 5,895.02 and
7,070.15; LAC_ALIGN ran no Costa Rica AFOLU or IPPU solve); CR_AFOLU BAU 1,225,126.16, NDCcond 1,225,341.70.

## 6. Gates (`gate_counts.csv`)

| check | baseline (#20 counts) | final |
|---|---|---|
| CR_AFOLU R4 FAIL | 187 | 0 |
| CR_AFOLU R5 FAIL | 471 | 0 |
| CR_IPPU R5 FAIL | 96 | 0 |
| CR_WASTE R5 FAIL | 77 | 0 |

The baseline counts equal the #20 counts exactly. Remaining WARN groups (final, all present at the baseline with
higher counts): P1 (CR_AFOLU 87), R7 untraced values (CR_AFOLU 159: values the runner computes from workbook
formulas and the rule 4a cells), R8 free unlimited sources (CR_AFOLU 9, CR_IPPU 6, CR_WASTE 6), S3 fuels produced
but not used (CR_AFOLU 93, CR_IPPU 39), S6 OperationalLife or CapacityToActivityUnit by default (CR_AFOLU 6).

Other gates of step 8: `compile_diff_unexplained.csv` empty (2,702 compiled cells differ from the
baseline compile, each explained in `compile_diff.csv`); `history_identity_check.csv` empty (1,222 values set by the
history rule in `history_identity.csv`); `lts_ndc_check.csv` empty; `names_left.csv` empty; `solve_status.csv` all
OPTIMAL; `wording_scan.csv` empty (36 cells scanned). No `OSeMOSYS_Model.txt` in the diff; changes only in the three
model folders, `inputs/scenarios/sector_scaling_cr.csv` and this folder; the three test files pass (35, 5 and 4
tests); no file above 50 MB; no em dash in the files written. `git diff --check` reports only the CR at the line end
of the CSV files the pipeline writes; with `-c core.whitespace=cr-at-eol` it is clean.

## 7. Decisions for Luis

1. `config/gates/models.csv` still lists `BAU|NDCincond|NDCcond|DCC` for CR_AFOLU, CR_IPPU and CR_WASTE (outside this
   job's scope). Change the three `scenarios` cells to `BAU|NDC|LTS`; until then a plain suite run reports S7 for the
   old names and checks none of the new scenarios.
2. Unreachable NDC figures: CR_AFOLU (AG plus FOLU, 17.7 and 21.7 percent short in 2030 and 2035) and CR_WASTE
   (RE-1 to RE-3, 10.2 and 11.1 percent short). The model NDCs already hold deforestation and untreated sewage at
   zero; the gaps need measures the models do not hold (GAPS section 2).
3. Plan levels read as maxima: the plan calls its 2050 sector values the maximum emissions of each sector (p.34).
   CR_AFOLU LTS in 2050 (-3,154.0 kt) is far below the rule 1d level (932.4 kt: agriculture at 0.278 of BAU and
   land 0.571 of |BAU| below BAU). Matching it within 1 percent would need an LTS factor of about 0.40 and would raise
   AFOLU emissions above the NDC after 2035, by about 3.7 Mt CO2e in 2050. Kept at factor 1.
4. Reference of the plan: the brief names CR-P021 to CR-P025 as the reference pathway; Table 4 labels them the 2 C
   scenario (public policy interventions) and gives the base case in its own column, which this job used. With the
   2 C column as the reference, the cuts would be IPPU 0.426, agriculture 0.418, waste 0.415: CR_IPPU LTS would sit
   at about 1,469 kt in 2050 (factor near 2.1) and CR_WASTE LTS (1,920.6 kt) would be met as a maximum.
5. IPPU figure without PIUP-3 and PIUP-4 (4 and 13 kt, 3 and 9 kt): with the whole IPPU axis the factor would be
   about 1.04 (2030) and 1.06 (2035).
6. Forest figure CR-T058 (76,938 Gg CO2e a year, FOLU-1): the printed unit cannot hold (seven times the national net
   emissions); not used. The value may be in another unit (t CO2e) or a different quantity; a reading by Luis or the
   NDC team would settle it.

## 8. Files of this folder

`sector_baseline.csv`, `emissions_baseline.csv`, `gate_counts.csv`, `gates_base/` and `gates_final/` (suite output),
`sources.csv`, `third_readings.csv`, `sector_targets.csv`, `history_identity.csv`, `history_identity_check.csv`,
`cost_cells.csv`, `measure_cells.csv`, `scaling_cells.csv`, `sector_targets_check.csv`, `solve_status.csv`,
`emissions_final.csv`, `lts_ndc_check.csv`, `names_left.csv`, `compile_diff.csv`, `compile_diff_unexplained.csv`,
`scenario_difference_register.csv`, `wording_scan.csv`, `work/` (intermediate tables), `scripts/`.
