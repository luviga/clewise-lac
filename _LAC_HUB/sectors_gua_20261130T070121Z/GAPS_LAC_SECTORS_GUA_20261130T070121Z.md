# GAPS LAC_SECTORS_GUA 20261130T070121Z

Judgement calls, limitations and incidents of this job (pull request #25). Where the brief left a choice, the option
that changes least was taken.

## 1. Judgement calls

1. **Units.** The three models solve in Mt CO2e (emission factors labelled MtCO2e per Mt in the IPPU and waste
   emission tables; the solved 2022 values equal the 2022 inventory of NDC 3.0 in Mt: GUA_IPPU 2.714 against
   2,739.6 kt, GUA_AFOLU 38.06 against 6,578.4 plus 31,473.7 kt). Published kt values are converted with 0.001 (SI-01).
2. **Same inventory, absolute NDC figures.** Because the models reproduce the 2022 inventory that NDC 3.0 starts from,
   the NDC cuts are matched as printed (894.4 kt for IPPU, 15,895 kt for UTCUTS), not as percentages. The long-term
   strategy (ENDBE) starts from a 2015 inventory with very different sector levels (LULUCF 71 Mt in 2015), so its
   cumulative cuts are matched as percentages of its own reference (`endbe_reference.csv`).
3. **One AFOLU figure.** GUA_AFOLU has one co2e label for agriculture and land use. The NDC cut is matched as the UTCUTS
   cut plus the agriculture cut of Cuadro 2 (0.0), that is 15,895 kt; the LTS cumulative cut as the sum of the
   agriculture (753 Mt) and land use (1,236 Mt) cuts over the sum of their references (3,927.9 Mt), 50.64 percent.
   GUA-T030 (49 percent) agrees with GUA-T031 on the page (15,895 / 32,198.1 = 0.494) and is not matched separately.
4. **ENDBE reference sums.** The strategy prints its sector references only for 2015, 2030 and 2050 (waste: 2015 and
   a doubling by 2050). The yearly reference is the straight line between the printed years, summed over 2019 to
   2050 (the period of its cumulative cuts). The waste figure 24 reads about 4.6 Mt in 2050 against the 4.0 Mt of the
   text; the text value is used (`third_readings.csv`, GUA-R066).
5. **ENDBE industry against GUA_IPPU.** The strategy's industry sector covers fuel use, electricity and process
   emissions and has no HFC data (p.34); GUA_IPPU covers process emissions and HFC. Its percentage (28.73 percent) is
   applied to the GUA_IPPU cumulative BAU as the brief directs.
6. **HFC measure PIUP-1 is a check, not a load.** The measure is set against the Kigali baseline, which the NDC does not
   print. The Ozone Secretariat table gives 1,217,998 t CO2e (OZ-01), but also shows that Guatemala's HFC consumption
   (1.333 Mt CO2e in 2022) is not the quantity of the model: the model's HFC use equals the inventory HFC emissions
   (0.527 Mt CO2e in 2022, NDC p.43: 527.2 kt). With no lever for consumption, the measure is checked: model NDC HFC use
   stays below 1.0, 0.9 and 0.7 of the baseline in 2024, 2029 and 2035 (`sector_targets_check.csv`).
7. **Forest gain is a check, not a load.** The model's Restauracion holds 21,139 to 34,061 ha per year in BAU from 2025
   to 2035, above the 22,994 ha per year that NDC 3.0 presents as an increase over its own BAU, so it is not the same
   quantity. Loading 22,994 ha would have cut restoration below BAU. It is checked (NDC 41,180 ha in 2035, pass), as
   is net deforestation zero (net gain 20,347 ha in 2035, pass). Gross deforestation is the same quantity
   (Deforestacion, 38,674 ha per year in BAU, emission factor 377 t CO2e per ha) and loads on rule E from 2025.
8. **One NDC factor for every year after 2024.** Every NDC figure is dated 2035, so each model has one factor applied
   from 2025 to 2050. For GUA_IPPU the physical bound that stops it falls in 2050 (HFC-134a demand at 0).
9. **LTS factor ramp.** LTS factors move linearly from 1 in 2035 (where LTS equals NDC) to the factor in 2050.
10. **AG2 and FOLU1 above their land areas.** The model's own NDC already holds agroforestry practice (AG2) above the
    agroforestry area (SAF) and FOLU1 above plantations; these are separate activities in the model, so no share bound
    was applied to them. The scaled values stay within the pasture and crop areas, and every solve is OPTIMAL.
11. **Workbook history cells of GUA_AFOLU.** The 72 NDC and 76 LTS history differences on main were rounding of the
    activity limits (4 decimals against BAU); the 172 workbook cells were set to the BAU workbook values.
12. **Header-only tables.** The A2 compilers never write about 17 header-only tables; LTS folders were created as a copy
    of NDC and the compilers now copy the Default templates a policy folder lacks.
13. **Generated files with trailing spaces.** `git diff --check` (with cr-at-eol) flags only trailing spaces in
    `2_Model/<scenario>/data_land.txt` (written by `1_csv_generation.py`) and `data_land_output.txt` (written by glpsol),
    the same format as the tracked versions on main. They were kept exactly as the model's own scripts write them.
14. **Removed scenarios** (from the baseline compile, `work/removed_scenarios.csv`):
    - GUA_IPPU NDPhigh: HFC demands and limits about half of NDP in 2035 (HFC-134a 0.0474 against 0.0958 kt); HFC
      alternative capital costs about three times NDP (2035: 422.29 against 139.40). NDPlow: HFC demands about 1.5 times
      NDP (HFC-134a 0.1442 kt in 2035), capital costs about one third (46.29).
    - GUA_WASTE NDPhigh: lower solid waste generation (3.477 against 3.840 Mt in 2035), more composting (1.369 against
      1.008 Mt) and recycling (0.939 against 0.691), less open burning (0.249 against 1.217); wastewater demands about
      2.5 percent below NDP. NDPlow: higher generation (4.238 Mt), less composting (0.556) and recycling (0.381), more
      collection without separation; wastewater about 2.5 percent above NDP.
15. **Penalties of GUA_AFOLU set to 0.** Sheet EmissionsPenalty held money values per unit of 11 accounting emissions:
    ecosystem services (servicios_ecosistemicos, BAU -2,627.66 in 2016 to -7,292.05 in 2050, a credit), fuelwood damage
    (dano_lena, 2,500 to 6,866.65, a cost) and incomes of nine practices (AG1a, AG2, AG3, FOLU1 to FOLU3, GAN1 to GAN3;
    for example AG3_income 179.46 to 569.44). All 1,155 cells (385 per scenario) are 0; the old values are in
    `work/afolu_penalties_before.csv`. No externality is loaded; the objective of GUA_AFOLU BAU fell from 90,993.15 to
    6,450.39.

## 2. For the Discussion

| model | figure | published | solved | gap | what stops it |
|---|---|---|---|---|---|
| GUA_IPPU | NDC cut against BAU in 2035 (GUA-T026) | 0.8944 Mt CO2e | 0.3949 Mt CO2e | 55.8 % | the only NDC measure is the HFC phase-down; HFC-134a demand reaches 0 in 2050 at factor 1.0802; model BAU HFC use in 2035 (0.727 Mt) is below the cut itself |
| GUA_IPPU | LTS cumulative cut 2019-2050 (GUA-T063) | 63.99 Mt CO2e (28.73 % of 222.69) | 13.21 Mt CO2e | 79.4 % | HFC-125 demand reaches 0 in 2050 at factor 0.9967; the model's NDC has no cement or lime measure, which the strategy's industry options cover |
| GUA_WASTE | LTS cumulative cut 2019-2050 (GUA-T066) | 249.55 Mt CO2e (186.6 % of 133.70) | 52.83 Mt CO2e | 78.8 % | the strategy's cut is larger than its own cumulative reference (186 against 99.7 Mt), so no model can reach it; uncontrolled dumping reaches 0 in 2047 at factor 1.1742 |

## 3. Known-limitation candidates

- `Guatemala/GUA_AFOLU`: the check suite cannot read this model's layout (no `OSeMOSYS_Model.txt`, data files in
  `2_Model/<scenario>`); this job checked it with its own script (`gua_afolu_checks.csv`).
- `Guatemala/GUA_IPPU/GUAOutput.csv`, `GUAInput.csv` and the GUA_WASTE ones: the B2 results creators need
  `Executables/local_dataset_creator_0.py`, which is not in the repository; the tracked result tables were not
  regenerated and still carry the old scenario names. Solved emissions were read from the solver output.
- `config/gates/models.csv`: still lists BAU|NDP|NDPhigh|NDPlow for GUA_IPPU and GUA_WASTE; it needs a rebuild after
  merge (the suite here ran on a scratch root whose table lists BAU|NDC|LTS).
- Scenario difference registers: the suite reads only the register of the newest job folder; after the parallel sector
  jobs merge, the newest register must also carry the rows of the other jobs.
- `Guatemala/GUA_AFOLU/1_csv_generation.py`: writes the data file sets in the iteration order of Python sets, so a
  compile reorders blocks of `data_land.txt` without a content change.
- Hydrogen: no hydrogen technology in GUA_AFOLU, GUA_IPPU or GUA_WASTE (step 3.4: nothing to list).
- ENDBE measures dated 2050 (avoided deforestation 1.2 Mha, planted forest 715,000 ha, p.54): cumulative quantities
  against the strategy's own reference path, which the document does not print by year; no lever loaded.

## 4. Unchecked

- Results point of the suite (X1 to X3): no `results_summary.csv` for sector models.
- The NDC sector BAU of NDC 3.0 against the model BAU in 2035 is reported, not reconciled (IPPU 4,404.3 kt against
  6.218 Mt; AFOLU 39,960.2 kt against 28.28 Mt).
- r1_unchecked 495 for GUA_WASTE in the final suite run (value register rows whose compiler converts units); not a FAIL.

## 5. Manual downloads

None. The NDC and the strategy were already downloaded; the Ozone Secretariat table and the SI brochure downloaded
directly (`sources.csv`).

## 6. Incidents

- No Excel lock held by another job was met; no stale lock removed.
- Disk stayed above 140 GB free; solver outputs were deleted after reading (the three tracked GUA_AFOLU solution files
  of about 33 MB each are the model's own outputs).
- The first patch of the four scripts rewrote their CRLF line ends as LF (whole-file diff); restored and patched again
  keeping CRLF.
- One AFOLU LTS cell of 2025 differed from NDC by 4e-7 after the first write; the LTS cells through 2035 now copy the NDC
  cells exactly.
- No restart of the brief happened.
