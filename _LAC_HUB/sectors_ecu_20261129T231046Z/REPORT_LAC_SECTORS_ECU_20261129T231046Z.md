# REPORT LAC_SECTORS_ECU 20261129T231046Z

The scaling results of this report are superseded by `_LAC_HUB/rules_fix2_20261130T212454Z/`: since 30 November 2026 no input is scaled to a published total and no scenario carries an emissions cap.

Pull request #23 (draft). Ecuador sector models ECU_AGR, ECU_IPPU, ECU_USCUSS and ECU_WASTE now carry BAU, NDC and
LTS only. History (2021 to 2024) is identical in every scenario, costs are the same in every scenario, LTS equals NDC
through 2035, every EmissionsPenalty is 0, and the check suite finds no FAIL at the b1 point. All 12 scenarios solve
OPTIMAL. Of the three long-term sector figures matched, IPPU is met; LULUCF and waste are unreachable within the
physical bounds (Decisions for Luis).

## Published values used

- NDC in force: the second NDC of Ecuador 2026-2035 (ECU-01). It sets an economy-wide target only (7 percent
  unconditional, 8 percent more conditional, against the trend scenario in 2035; p.52 to p.57) and sector action lines
  without quantities (Tabla 3, p.55). No sector figure: the model's existing NDC measures stay, labelled ASSUMPTION
  (rule 1e), and no NDC scaling was done.
- Long-term document: PLANMICC 2024-2070 (ECU-03), a published national plan. Its mitigation pathway is the CC 2070
  scenario. Sector targets for 2050 (FASE II) are matched in LTS: LULUCF net -20,547 kt CO2e (ECU-P117, p.125), IPPU
  4,245 kt (ECU-P122, p.133), Waste 2,785 kt (ECU-P127, p.143). Agriculture 17,257 kt (ECU-P112) is reported only.
  Values dated 2035 are overruled by the NDC; 2070 values lie after the model horizon. Figura 16 sub-sector values are
  reported beside, never matched (`sector_targets.csv`).
- Measures loaded into LTS from 2036 (rule 1a, three readings each in `third_readings.csv`): clinker factor of cement
  0.60 in 2050 (ECU-M201), ceramics emission factor minus 10 percent (ECU-M202), lime emission factor minus 5 percent
  (ECU-M203). Measures not loaded and why: `sector_targets.csv` and GAPS item 8.
- Units: ECU_IPPU and ECU_WASTE solve in Mt CO2e (factor 0.001 from kt, source SI-01), ECU_USCUSS and ECU_AGR in kt.

## Scenarios before and after

| model | before | after |
|---|---|---|
| ECU_AGR | BAU, NDC, LTS (NDC and LTS compiled folders written by no compile) | BAU, NDC, LTS from a compile; values kept (penalty 0, history and LTS through 2035 equal to the rules) |
| ECU_IPPU | BAU, NDCincond, NDCcond | BAU, NDC (from NDCcond), LTS (new) |
| ECU_USCUSS | BAU, NDCINC, NDCCON, NDC | BAU, NDC (takes the NDCCON rows), LTS (new) |
| ECU_WASTE | BAU, NDCincond, NDCcond | BAU, NDC (from NDCcond), LTS (new) |

Removed scenarios (summary of what they held, against the kept NDC source): ECU_IPPU NDCincond had the same measures
as NDCcond plus capital, fixed and variable costs of traditional clinker production; ECU_WASTE NDCincond had no landfill
gas power and slightly different waste routes and wastewater demands; ECU_USCUSS NDCINC and the old NDC equalled BAU
except an output row of a non-motorised transport technology; ECU_USCUSS NDCCON became NDC.

## Published figures and solved values (2050, LTS)

| model | label | published | solved LTS | gap | factor | result |
|---|---|---|---|---|---|---|
| ECU_IPPU | CO2e_CEM + CO2e_IPPU | 4.245 Mt | 4.245 Mt | 0.001 % | 1.1494 | met |
| ECU_USCUSS | CO2e_CUT (net) | -20,547 kt | -8,539 kt | 58.4 % | 1.0714 (bound) | unreachable |
| ECU_WASTE | CO2e_WASTE | 2.785 Mt | 11.83 Mt | 324.8 % | 8.4892 (bound) | unreachable |
| ECU_AGR | ten CO2e category labels | 17,257 kt | 12,503 kt (sum, information) | | 1 | not matched (values stay) |

NDC rows (no sector figure): factor 1 for every model (`inputs/scenarios/sector_scaling_ecu.csv`).

Solved CO2e by scenario (ECU_IPPU and ECU_WASTE Mt CO2e, ECU_USCUSS and ECU_AGR kt CO2e):

| model | label | year | BAU | NDC | LTS |
|---|---|---|---|---|---|
| ECU_IPPU | CO2e_CEM | 2035 | 3.330 | 2.800 | 2.800 |
| ECU_IPPU | CO2e_CEM | 2050 | 4.864 | 4.090 | 3.421 |
| ECU_IPPU | CO2e_IPPU | 2050 | 0.885 | 0.887 | 0.824 |
| ECU_IPPU | CO2e_HFC | 2035 | 5.426 | 4.789 | 4.789 |
| ECU_IPPU | CO2e_HFC | 2050 | 5.600 | 4.210 | 4.002 |
| ECU_USCUSS | CO2e_CUT | 2030 | 21,369 | 4,806 | 4,806 |
| ECU_USCUSS | CO2e_CUT | 2035 | 20,275 | -6,623 | -6,623 |
| ECU_USCUSS | CO2e_CUT | 2050 | 20,275 | -6,623 | -8,539 |
| ECU_WASTE | CO2e_WASTE | 2030 | 10.55 | 10.44 | 10.44 |
| ECU_WASTE | CO2e_WASTE | 2035 | 14.53 | 14.21 | 14.21 |
| ECU_WASTE | CO2e_WASTE | 2050 | 14.53 | 14.21 | 11.83 |
| ECU_AGR | sum of CO2e labels | 2030 | 15,866 | 13,820 | 13,820 |
| ECU_AGR | sum of CO2e labels | 2035 | 17,258 | 12,484 | 12,484 |
| ECU_AGR | sum of CO2e labels | 2050 | 17,258 | 12,484 | 12,503 |

Every label and year: `emissions_final.csv`; baseline: `emissions_baseline.csv`.

## Solve status and objective

| model | scenario | baseline status | baseline objective | final status | final objective |
|---|---|---|---|---|---|
| ECU_AGR | BAU | OPTIMAL | 15,094.66 | OPTIMAL | 15,040.42 |
| ECU_AGR | NDC | OPTIMAL | 15,094.66 | OPTIMAL | 15,040.42 |
| ECU_AGR | LTS | OPTIMAL | 15,094.66 | OPTIMAL | 15,040.42 |
| ECU_IPPU | BAU | OPTIMAL | 3,556.25 | OPTIMAL | 3,999.09 |
| ECU_IPPU | NDC (NDCcond) | OPTIMAL | 3,381.85 | OPTIMAL | 3,381.85 |
| ECU_IPPU | LTS | | | OPTIMAL | 3,249.27 |
| ECU_IPPU | NDCincond | OPTIMAL | 5,608.75 | removed | |
| ECU_USCUSS | BAU | OPTIMAL | 949,103.56 | OPTIMAL | 949,103.56 |
| ECU_USCUSS | NDC (NDCCON) | OPTIMAL | 947,761.84 | OPTIMAL | 947,761.84 |
| ECU_USCUSS | LTS | | | OPTIMAL | 947,738.13 |
| ECU_USCUSS | NDC (old), NDCINC | OPTIMAL | 949,103.56 | removed | |
| ECU_WASTE | BAU | OPTIMAL | 17,044.48 | OPTIMAL | 18,126.31 |
| ECU_WASTE | NDC (NDCcond) | OPTIMAL | 18,026.71 | OPTIMAL | 18,026.65 |
| ECU_WASTE | LTS | | | OPTIMAL | 17,741.43 |
| ECU_WASTE | NDCincond | OPTIMAL | 17,743.10 | removed | |

Objective changes: ECU_AGR by the EXT_REGAIR penalty set to 0; ECU_IPPU and ECU_WASTE BAU by the cost rule (BAU now
pays the HFC import and wastewater treatment costs the policy scenarios pay). Every data file was solved on its own with
glpsol (`solve_status.csv`, `sector_baseline.csv`); the baseline objectives equal the #19 REPORT values after its
changes for ECU_WASTE and ECU_USCUSS BAU.

## Gates

| gate | result |
|---|---|
| 8.1 compile comparison | 2,514 differences, all explained (history, repair, cost, measure, scaled, LTS equal to NDC); `compile_diff_unexplained.csv` empty |
| 8.2 history | 394 compiled keys set to BAU; 0 keys up to 2024 where NDC or LTS differs from BAU (`history_identity.csv`) |
| 8.3 LTS equals NDC through 2035 | 0 differing keys (`lts_ndc_check.csv`) |
| 8.4 solves | 12 of 12 OPTIMAL (`solve_status.csv`) |
| 8.5 targets | IPPU met; LULUCF and waste unreachable with gaps (`sector_targets_check.csv`) |
| 8.6 names | 0 names other than BAU, NDC, LTS (`names_left.csv`) |
| 8.7 suite at b1 | baseline 458 FAIL (equal to the #20 counts), final 0 FAIL (`gate_counts.csv`) |
| 8.8 hygiene | no OSeMOSYS_Model.txt in the diff; only the folders of the brief; tests pass (33, 5, 4); `git diff --check` clean with core.whitespace=cr-at-eol (the plain form flags only the CR line ends of the CRLF files the pipeline writes); no file above 50 MB; no em dash; no attribution line |

Suite counts per model (FAIL, baseline to final): ECU_AGR R2 3 to 0, R4 59 to 0, R5 136 to 0; ECU_IPPU R4 6 to 0, R5 101
to 0; ECU_USCUSS R4 3 to 0, R5 70 to 0; ECU_WASTE R4 19 to 0, R5 61 to 0. WARN 2,365 to 1,883.

Remaining WARN groups (final):

| check | model | count | what |
|---|---|---|---|
| R7 | ECU_AGR, ECU_IPPU, ECU_USCUSS, ECU_WASTE | 306, 65, 3, 59 | limit values with no workbook, rule or register origin found by the suite (UNTRACED) |
| R8 | ECU_AGR, ECU_IPPU, ECU_USCUSS | 3, 6, 2 | technologies with no input fuel, no limit and zero cost |
| S3 | ECU_AGR, ECU_IPPU, ECU_USCUSS, ECU_WASTE | 54, 9, 168, 4 | fuels produced but neither demanded, used nor tagged |
| S6 | ECU_AGR, ECU_USCUSS | 114, 1,090 | no explicit value; the declared default applies |

## Decisions for Luis

1. **Waste LTS 2050 unreachable: 11.83 Mt against 2.785 Mt (gap 325 percent).** The scaling factor stops at 8.49, where
   domestic wastewater demand reaches 0. PLANMICC's waste pathway starts from the 2018 inventory (2,541 kt) while the
   model follows the 2022 inventory (5.07 Mt in 2022 against 4,790.54 kt published); a level of 2.785 Mt is below the
   model's own 2021 history (4.80 Mt). Options: match the PLANMICC waste target as a cut against its trend scenario
   instead of a level, or keep the level and accept the gap.
2. **LULUCF LTS 2050 unreachable: -8,539 kt against -20,547 kt net (gap 58 percent).** The factor stops at 1.071, where
   the land-change demands of the conditional NDC reach 0. More removals need the PLANMICC levers the model's NDC does
   not use (conservation area 9 Mha, restoration, deforestation rates, ECU-M207), which need a conversion from rates and
   stocks to yearly land-change demands.
3. **ECU_USCUSS NDC now carries the conditional land-use measures.** The workbook's NDC rows equalled BAU; NDCCON held
   the land-change demand cuts. NDC took the NDCCON rows (net 2035: -6,623 kt against 20,275 kt in BAU).
4. **ECU_AGR workbook policy tables.** The unused A2 policy tables differ from BAU only by an output row of a
   non-motorised transport technology; compiled into NDC on a scratch copy and solved, they change no emission label in
   2030, 2035 or 2050 (difference 0 in every CO2e label). The model's NDC and LTS measures come from the scenario
   workbook (SmartGrid emission factors) and stay. LTS cells of 2025 to 2035 took the NDC values (143 cells) for the
   rule that LTS equals NDC through 2035. ECU_AGR's 2050 LTS (sum of its CO2e category labels, 12,503 kt) lies below
   PLANMICC's 17,257 kt; it was not matched because its values stay.
5. **IPPU label.** The IPPU figure is compared with CO2e_CEM plus CO2e_IPPU because PLANMICC did not model HFC; HFC
   (CO2e_HFC) still moves with the factor.
6. **Gate models table and registers.** `config/gates/models.csv` still lists the removed scenario names of ECU_IPPU,
   ECU_WASTE and ECU_USCUSS; it needs a rebuild after merge (the suite here ran on a scratch copy with BAU|NDC|LTS). The
   suite reads only the register of the latest job folder by stamp; when the parallel sector jobs merge, the register
   of the last stamp must also carry the other jobs' rows.
