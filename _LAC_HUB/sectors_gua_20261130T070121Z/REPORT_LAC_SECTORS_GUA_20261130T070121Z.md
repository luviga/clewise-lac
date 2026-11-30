# REPORT LAC_SECTORS_GUA 20261130T070121Z

The scaling results of this report are superseded by `_LAC_HUB/sectors_gua_fix_20261130T212506Z/`: since 30 November 2026 no input is scaled to a published total.

Pull request #25 (draft). The Guatemala sector models GUA_AFOLU, GUA_IPPU and GUA_WASTE now carry BAU, NDC and LTS
only. History (years up to 2024) is identical in every scenario, costs are the same in every scenario, every
EmissionsPenalty is 0, LTS equals NDC through 2035, and the check suite finds no FAIL at the b1 point. All nine
scenarios solve OPTIMAL. The AFOLU figures of NDC 3.0 and of the long-term strategy are met; the IPPU NDC and LTS
figures and the waste LTS figure are unreachable within the physical bounds (Decisions for Luis).

## Published values used

- NDC in force: NDC 3.0 (GUA-01, MARN 2026). Sector figures for 2035: IPPU cut 894.4 kt CO2e against BAU (GUA-T026,
  Cuadro 1 p.27) and UTCUTS cut 15,895 kt (GUA-T031; 49 percent, GUA-T030, agrees on the page). Agriculture and waste
  have projections only (Cuadro 2 p.29 gives them a cut of 0.0): their model NDC measures stay (GUA_AFOLU agriculture
  limits move with the AFOLU factor, as the model has one AFOLU label).
- NDC measures with a lever: gross deforestation 20,833 ha per year in 2035 (GUA-M01, Cuadro 3 p.33), loaded into
  Deforestacion. Checked, no matching lever: forest gain 22,994 ha (GUA-M02), net deforestation zero (GUA-M03), HFC
  consumption against the Kigali baseline (GUA-M04; baseline 1,217,998 t CO2e from the Ozone Secretariat, OZ-01; the
  model quantity is HFC emissions, not consumption). All three checks pass (`sector_targets_check.csv`).
- Long-term document: Estrategia Nacional de Desarrollo con Bajas Emisiones (GUA-04, ENDBE, 2018), published by MARN,
  the Ministry of Economy and SEGEPLAN and submitted to the UNFCCC as Guatemala's long-term strategy, so its figures
  dated after 2035 apply. Cumulative cuts 2019-2050: industry 103 Mt (GUA-T063), agriculture 753 Mt (GUA-T064), forest
  and land use 1,236 Mt (GUA-T065), waste 186 Mt (GUA-T066); GUA-T064 and GUA-T065 got a third reading that agrees
  (`third_readings.csv`). The strategy starts from a 2015 inventory, so each is matched as its share of the strategy's
  own cumulative reference (`endbe_reference.csv`): industry 28.73 %, agriculture plus land use 50.64 %, waste 186.6 %,
  applied to the model's cumulative BAU 2019-2050. Economy-wide 59 percent in 2050 (GUA-T056) is reported only.
- Units: the three models solve in Mt CO2e (factor 0.001 from kt, SI-01). `sector_targets.csv` lists every value.

## Scenarios before and after

| model | before | after |
|---|---|---|
| GUA_IPPU | BAU, NDP, NDPhigh, NDPlow | BAU, NDC (from NDP), LTS (new) |
| GUA_WASTE | BAU, NDP, NDPhigh, NDPlow | BAU, NDC (from NDP), LTS (new) |
| GUA_AFOLU | BAU, NDC, LTS | BAU, NDC, LTS (values per the rules; the model's own LTS gives the 2050 end points after 2035) |

NDPhigh and NDPlow were the high and low variants of the HFC and waste paths around NDP (GAPS item 14).

## Published figures and solved values

| model | scenario | figure | published | solved | gap | factor | result |
|---|---|---|---|---|---|---|---|
| GUA_IPPU | NDC | cut of CO2e_IPPU against BAU, 2035 | 0.8944 Mt | 0.3949 Mt | 55.8 % | 1.0802 (bound) | unreachable |
| GUA_AFOLU | NDC | cut of co2e against BAU, 2035 | 15.895 Mt | 15.895 Mt | 0.001 % | 4.8275 | met |
| GUA_WASTE | NDC | no figure | | | | 1 | measures unchanged |
| GUA_IPPU | LTS | cumulative cut 2019-2050 | 63.99 Mt | 13.21 Mt | 79.4 % | 0.9967 (bound) | unreachable |
| GUA_AFOLU | LTS | cumulative cut 2019-2050 | 467.47 Mt | 467.47 Mt | 0.0 % | 2.0420 | met |
| GUA_WASTE | LTS | cumulative cut 2019-2050 | 249.55 Mt | 52.83 Mt | 78.8 % | 1.1742 (bound) | unreachable |

Solved emissions, Mt CO2e (`emissions_final.csv`; baseline `emissions_baseline.csv`):

| model | label | year | BAU | NDC | LTS |
|---|---|---|---|---|---|
| GUA_IPPU | CO2e_IPPU | 2030 | 4.664 | 4.488 | 4.488 |
| GUA_IPPU | CO2e_IPPU | 2035 | 6.218 | 5.823 | 5.823 |
| GUA_IPPU | CO2e_IPPU | 2050 | 15.274 | 14.222 | 14.222 |
| GUA_IPPU | CO2e_IPPU | sum 2019-2050 | 222.69 | 209.13 | 209.48 |
| GUA_WASTE | CO2e_WASTE | 2030 | 3.213 | 2.145 | 2.145 |
| GUA_WASTE | CO2e_WASTE | 2035 | 3.974 | 2.354 | 2.354 |
| GUA_WASTE | CO2e_WASTE | 2050 | 7.447 | 2.933 | 3.374 |
| GUA_WASTE | CO2e_WASTE | sum 2019-2050 | 133.70 | 78.87 | 80.87 |
| GUA_AFOLU | co2e | 2030 | 31.054 | 22.999 | 22.999 |
| GUA_AFOLU | co2e | 2035 | 28.284 | 12.389 | 12.389 |
| GUA_AFOLU | co2e | 2050 | 11.728 | -23.669 | -18.612 |
| GUA_AFOLU | co2e | sum 2019-2050 | 923.17 | 427.36 | 455.70 |

Measures loaded: GUA_AFOLU Deforestacion lower and upper limits from 0.038674 Mha in 2024 to 0.020833 Mha in 2035 on a
straight line, held after (52 cells, `measure_cells.csv`). Scaled cells: `scaling_cells.csv`; factors and sentences:
`inputs/scenarios/sector_scaling_gua.csv`.

## Solve status and objective

| model | scenario | baseline status | baseline objective | final status | final objective |
|---|---|---|---|---|---|
| GUA_IPPU | BAU | OPTIMAL | 0.00 | OPTIMAL | 1,470.14 |
| GUA_IPPU | NDC (NDP) | OPTIMAL | 283.91 | OPTIMAL | 188.44 |
| GUA_IPPU | LTS | | | OPTIMAL | 217.46 |
| GUA_IPPU | NDPhigh, NDPlow | OPTIMAL | 160.91, 147.59 | removed | |
| GUA_WASTE | BAU | OPTIMAL | 4,408.02 | OPTIMAL | 4,408.02 |
| GUA_WASTE | NDC (NDP) | OPTIMAL | 4,770.77 | OPTIMAL | 4,770.77 |
| GUA_WASTE | LTS | | | OPTIMAL | 4,860.77 |
| GUA_WASTE | NDPhigh, NDPlow | OPTIMAL | 5,557.72, 4,373.13 | removed | |
| GUA_AFOLU | BAU | OPTIMAL | 90,993.15 | OPTIMAL | 6,450.39 |
| GUA_AFOLU | NDC | OPTIMAL | 91,249.93 | OPTIMAL | 6,763.01 |
| GUA_AFOLU | LTS | OPTIMAL | 91,321.81 | OPTIMAL | 6,732.25 |

Objective changes: GUA_IPPU BAU now pays the HFC alternative capital costs the policy scenarios pay (cost rule, 100
cells); GUA_AFOLU by the penalties set to 0. Every data file was solved on its own with glpsol (`solve_status.csv`,
`sector_baseline.csv`). LAC_ALIGN's GUA_WASTE baseline objectives (20,926.62 for BAU) differ from this baseline
(4,408.02); the merges since then changed GUA_WASTE, and this job's baseline compile reproduces the tracked compiled
tables of main exactly.

## Gates

| gate | result |
|---|---|
| 8.1 compile comparison | 3,520 differences, all explained (history, repair, cost, measure, scaled, LTS equal to NDC); `compile_diff_unexplained.csv` empty |
| 8.2 history | 0 keys up to 2024 where NDC or LTS differs from BAU (`history_identity_check.csv`); values set: `history_identity.csv` |
| 8.3 LTS equals NDC through 2035 | 0 differing keys (`lts_ndc_check.csv`) |
| 8.4 solves | 9 of 9 OPTIMAL (`solve_status.csv`) |
| 8.5 targets | 2 met, 3 unreachable with gaps listed for the Discussion; the loaded measure equals its value; 5 checks pass (`sector_targets_check.csv`) |
| 8.6 names | 0 names other than BAU, NDC, LTS (`names_left.csv`) |
| 8.7 suite at b1 | baseline 126 FAIL (GUA_IPPU R5 48, GUA_WASTE R5 78, equal to the #20 counts); final 0 FAIL (`gate_counts.csv`) |
| 8.7 GUA_AFOLU checks | translation of the three data files, history, LTS against NDC, penalties 0, same costs, register coverage, solves: all pass (`gua_afolu_checks.csv`) |
| 8.8 wording | clean (`wording_scan.csv`) |
| 8.9 hygiene | no model file in the diff; only the folders of the brief; tests pass (35, 5, 4); no file above 50 MB; no em dash; no attribution line; `git diff --check` with cr-at-eol flags only the trailing spaces the AFOLU data file generator and glpsol write (GAPS item 13) |

Remaining WARN groups (final): R8 (technologies with no input fuel, no limit and zero cost) GUA_IPPU 6, GUA_WASTE 3;
S3 (fuels produced but neither demanded, used nor tagged) GUA_IPPU 5, GUA_WASTE 9. WARN went from 28 to 23.

## Decisions for Luis

1. **IPPU NDC cut unreachable: 0.395 Mt against 0.894 Mt in 2035.** The model's BAU HFC use in 2035 is 0.727 Mt CO2e,
   below the NDC cut itself; the NDC BAU must project HFC much higher (NDC IPPU BAU 4,404.3 kt against a model BAU of
   6.22 Mt led by cement). Options: accept the gap; or match the IPPU figure as a share of the NDC BAU (894.4 / 4,404.3
   = 20.3 % of the model BAU, 1.26 Mt), which is also beyond the HFC lever.
2. **LTS after 2035 is less ambitious than NDC in GUA_IPPU and GUA_WASTE.** Continuing the NDC measures at their 2030
   to 2035 pace is slower than the model's own NDC paths after 2035 (waste 2050: LTS 3.37 Mt, NDC 2.93 Mt), and the
   scaling toward the strategy stops at a physical bound. Options: let LTS take the larger of the continued and the
   NDC difference; or accept.
3. **The ENDBE waste and agriculture cuts exceed their own references** (186 Mt against 99.7 Mt; 753 Mt against
   406.7 Mt), presumably because they count removals and avoided emissions. The waste figure is unreachable by
   construction; the agriculture figure was matched together with land use (50.64 % of the AFOLU reference).
4. **AFOLU LTS asks for less than the scaled NDC.** The scaled NDC held after 2035 cuts 495.8 Mt over 2019-2050, more
   than the 467.5 Mt the strategy's share asks; LTS follows the strategy and lies above NDC after 2035 (2050: -18.6
   against -23.7 Mt). Options: accept; or require LTS to be at least as ambitious as NDC.
5. **AFOLU NDC factor 4.83.** Meeting 15,895 kt needs the model's NDC practice limits at 4.83 times their difference from
   BAU (for example improved pasture 1.13 Mha in 2050), plus the deforestation measure (6.7 Mt of the cut in 2035).
6. **Agriculture and waste NDC.** NDC 3.0 gives both a cut of 0.0, but the models keep their NDC measures (waste NDC
   2.35 Mt against BAU 3.97 Mt in 2035), as the brief directs.
7. **Gate models table and registers.** `config/gates/models.csv` needs BAU|NDC|LTS for GUA_IPPU and GUA_WASTE after
   merge; the newest register must carry the rows of every sector job.
