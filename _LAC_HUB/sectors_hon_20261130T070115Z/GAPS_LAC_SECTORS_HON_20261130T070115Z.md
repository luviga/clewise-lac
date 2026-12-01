# GAPS LAC_SECTORS_HON 20261130T070115Z

Judgement calls, items for the discussion, known-limitation candidates, items left unchecked and incidents of the
Honduras sector job. Tables named here are in this folder.

## 1. Judgement calls and their reasons

1. **The NDC 3.0 prints one figure per sector (p.25).** IPPU, waste and LULUCF each carry their own line on p.25
   (PIUP, Residuos, UTCUTS: 503.8 kt in 2030 and 755.7 kt in 2035), so each figure is matched in its own model
   (HON_IPPU, HON_WASTE, and the land-use part of HON_AFOLU), as the brief says for a page that prints a figure per
   sector. The equal values are arithmetic (the economy-wide cut minus energy and agriculture, split in three); the
   page still prints them separately. Three readings: `third_readings.csv`.
2. **Rule 1d applies to every sector figure.** The NDC 3.0 sector paths start from its own BAU (Tabla 2, p.24, "una
   proyeccion lineal usando los valores GEI de cada sector del periodo de referencia" 2011-2020, p.23), while the
   models reproduce the BTR1 inventory (2022: IPPU 2,087.33 kt in both; waste 2,563 kt against 2,566.06; agriculture
   6.3 Mt against 6,261.81 kt). The NDC's own 2022 values differ (IPPU 2,192; waste 2,465; agriculture 6,530; LULUCF
   net -10,694 kt against the BTR's -33,131). Each figure is matched as the NDC's percentage cut against its own sector
   BAU, applied to the model BAU: inputs in `work/targets_model.csv` and the `use` column of `sector_targets.csv`.
3. **LULUCF base of opposite sign.** The NDC's LULUCF BAU is a net source in 2030 (28,062 kt) and the model's is a net
   removal (-5.56 Mt). The percentage (1.80 percent in 2030, 1.78 percent in 2035) is applied to the size of the model
   BAU (its absolute value): the cut is a lower net emission by that share of the model's net flow.
4. **HON-T043 and HON-T016 read as the same target.** p.30 says LULUCF net emissions 1 percent below BAU in 2030; p.25
   gives every sector percentage against the national BAU (agriculture 9 percent = 4,534.3 of 50,381.3; UTCUTS 1
   percent = 503.8). Read the same way, p.30 restates the 503.8 kt of p.25, so the two do not disagree and HON-T016
   is used. The other reading (1 percent of the LULUCF BAU, 280.6 kt in the NDC's own terms) is the smaller cut; under
   rule 1d it would give 0.0556 Mt instead of 0.0999 Mt (Decisions for Luis in REPORT).
5. **Agriculture labels.** HON_AFOLU has no single agriculture label. The agriculture figure is compared with the sum
   of the agricultural CO2e category labels (CO2e_LULUCF_FERMEN, _GESTI, _GESTI_N2O, _DIREC, _INDIR, _DOLO, _PIEDRA,
   _UREA, _ACCIONES) plus the rice term of CO2e_LULUCF (technology AG_RIC, read per technology from the solver
   output). CO2e_LULUCF_ACCIONES (coffee agroforestry and crop and pasture actions) is counted in agriculture because
   the NDC lists these actions in its agriculture measures (p.29, p.30). The LULUCF figure is compared with
   CO2e_LULUCF without the rice term. The labels AGCOF, CONAG, CONHICK, CONSOIL, CONVAR, REFOR, RESTORMAN, SAF and SSP
   are not CO2e labels and equal in every scenario; they are left out.
6. **One factor per sector part of HON_AFOLU.** HON_AFOLU holds two published figures (agriculture and LULUCF), so its
   NDC rows are scaled with two factors: agriculture (crop and livestock technologies AG_, GA_ and the agricultural
   emission labels of LU_CUL and LU_PAS) and land (land-use and forest technologies LU_, NS_LU_). Its energy and
   transport rows keep their NDC values (no figure of this model covers them; HON_ENERGY covers that sector), as in
   the Dominican wave 1 job.
7. **Livestock cumulative figure (HON-T036, 2,100 kt to 2035) not matched.** The agriculture figures of p.25 set the
   one agriculture factor; a second figure on part of the same rows cannot be met with the same factor. The model's
   cumulative livestock cut is reported beside it in `sector_targets_check.csv`.
8. **Waste measures loaded (rule 1a).** Per capita generation 5 and 10 percent below "la linea base" (p.31) is read
   against the BAU generation of the same year (population is the same in every scenario, so a per capita cut is the
   same cut of the total; the base year of a per capita base line is not stated). The rate of use of recoverable waste
   (22 and 30 percent, p.32) is the separated inorganic and organic waste over the generated waste, the quantity the
   model's own NDC rows hold (22.0 percent in 2030, 29.6 percent in 2035 before this job); its 2024 value is the BAU
   rate (6.0 percent). The collection chains that follow are rebuilt from the mass balance (`measure_cells.csv`); the
   split of mixed collected waste between landfill and open dumps stays a model measure and is scaled (rule 1c) as a
   share.
9. **Clinker measure (rule 1a).** "7.4 puntos porcentuales respecto a los valores reportados en el BTR" (p.28) is read
   on the BTR clinker fraction of 0.75 (HON-05, p.272): 0.676 in 2030 and 0.665 in 2035. The raw material input of
   cement takes 1 minus the factor, and the cap of traditional clinker production (the model's NDC caps it at the
   clinker the cement demand needs) is rebuilt from the factor as the runner rounds it (4 decimals), rounded up.
10. **HFC measure not loaded.** The NDC states HFC consumption at 90 percent (2029) and 70 percent (2035) "respecto a
    la linea base del pais" under the Kigali Amendment, without the base quantity. The model's own HFC measures stay
    and are scaled with the IPPU factor.
11. **Costs (rule 6).** Where both BAU and NDC held different non-zero costs (fixed and variable cost of traditional
    clinker production, PROD_CLK_TRAD, 25 years each), the BAU value is kept in NDC and LTS; no source says otherwise
    (`cost_cells.csv`).
12. **History rule extended to keys the policy scenario lacks.** BAU caps the hydrogen bus and truck (TRBPUHYD,
    TRYTKHYD) at a maximum capacity of 0 in 2018 to 2024; the NDC tables had no such row (the default 99999 applied).
    The runners' history rule now appends such a key with the BAU history values and the declared default after 2024
    (the value the scenario read before), so history is identical and the later years do not change.
13. **Header-only templates.** The compilers now copy a header-only template of `A2_Output_Params/Default` into a
    policy folder only when the BAU folder holds that table; HON_AFOLU's runner writes the other parameters itself,
    and a copied template made glpsol stop on a parameter given twice.
14. **Formula cells.** In the NDC and LTS rows of the sheets the scaling writes (IPPU, SmartGrid), formula cells of
    years after 2024 are written as their stored results before the scaled values are written, so no formula follows
    a scaled cell; formulas up to 2024 stay.
15. **HON_AFOLU LTS (rule 4a) on the agriculture and land parts only.** The NDP scenario's agriculture and land values
    are yearly cells; LTS runs on a straight line from the NDC 2035 value to the NDP 2050 value there. The NDP values
    of the energy and transport rows (power plant limits, vehicle fleet curves, transport demands) are set by curve and
    milestone rows with no yearly cells; LTS keeps the NDC values there after 2035, as the NDC does.
16. **AFOLU history differences.** The 407 history keys where the old NDC differed from BAU are measure paths drawn
    back into history (for example coffee agroforestry LU_AGCAF limits of about 6.4 in NDC against 0 in BAU, forest
    limits and emission factors of NS_LU_FOR_PER, energy demands); none was found to be a BAU history error with a
    source, so rule 5 alone applies (no BAU change).
17. **LULUCF factor at the 4-decimal precision.** The factor search ran on trial data files. With 6-decimal values it
    met the figure (2030: factor 0.0372, cut 0.0998 Mt against 0.0999; 2035: factor 0.0190, cut 0.0990 against
    0.0991). The runner writes the workbook values with 4 decimals, and the compiled scenario then gave 0.1142 and
    0.0749 Mt. A second search on 4-decimal trial values (6 solves per year, `work/scale_af_land_2030_r4.out`,
    `work/scale_af_land_2035_r4.out`) found the cut jumping between levels (about 0.03, 0.075 and 0.114 Mt) with no
    factor inside 1 percent; the closest factors are kept (0.0372 for 2030, 0.0224 for 2035; gaps +14.4 and +15.0
    percent). Item 2 of "For the Discussion".
18. **Two rounding-edge cells.** Formula cells written as their stored results (item 14) can sit on the runner's
    rounding edge: the upper limits of AG_CAF (2046) and AG_MAI (2050) stored 0.47975, which the runner rounds to
    0.4798 where the formula gave 0.4797. These four cells (NDC and LTS rows) take 0.4797 (`work/rounding_cells.csv`).

## 2. For the Discussion

1. **HON_AFOLU agriculture, NDC 3.0 HON-T010 and HON-T011: unreachable.** Published 4,534.3 kt (2030) and 6,801.5 kt
   (2035), in model terms 4.295 and 6.404 Mt (65.5 and 94.9 percent of the model BAU). Solved NDC cut 1.765 and 2.956
   Mt; gaps -58.9 and -53.8 percent. What stops it: at factor 1.344 the dolomite liming emission factor of cropland
   (LU_CUL, CO2e_LULUCF_DOLO, 0.0082 in BAU and 0.0021 in the NDC in 2035) reaches 0; a larger factor would turn an
   emission source into a removal.
2. **HON_AFOLU LULUCF, NDC 3.0 HON-T016 and HON-T017: not within 1 percent.** Published 503.8 kt (2030) and 755.7 kt
   (2035), in model terms 0.0999 and 0.0991 Mt. Solved NDC cut 0.1142 and 0.1139 Mt; gaps +14.4 and +15.0 percent.
   What stops it: the 4-decimal precision of the workbook values the runner writes (item 17); no physical bound.

## 3. Known-limitation candidates

1. `Honduras/HON_AFOLU/HON_AFOLU`: hydrogen technologies with open limits after 2024 in every scenario (HYD_DIST,
   HYD_G_PROD, T4HYD_HEA, T4HYD_PUB, T5HYDIND, and in NDC and LTS the hydrogen bus and truck TRBPUHYD, TRYTKHYD, which
   BAU closes with a maximum capacity of 0); demand E5INDHYD and fuels E2HYDG, E3HYD, E4HYD_HEA, E4HYD_PUB exist. No
   change made (step 3.3).
2. `Honduras/HON_AFOLU/HON_AFOLU`, `Honduras/HON_IPPU`, `Honduras/HON_WASTE`: the B2 results creators need
   `Executables/local_dataset_creator_0.py`, which is not in the repository; the tracked `HONOutput.csv` and
   `HONInput.csv` result tables are left as they are and describe the old scenarios.
3. `Honduras/HON_AFOLU/HON_AFOLU/B1_Scenario_Config.xlsx`: several SmartGrid NDC rows exist twice for the same
   parameter and technology (for example the CO2e_LULUCF_INDIR factor of LU_PAS); the runner applies only the first;
   both were written alike.
4. `Honduras/HON_AFOLU/HON_AFOLU`: the policy scenarios draw measure paths back into history (coffee agroforestry,
   forest limits, energy demands); the runner's history rule now removes them at compile time, the workbook still
   holds them.
5. `Honduras/HON_AFOLU/HON_AFOLU`: the A2 compiler adds NDC-only rows (OutputActivityRatio of TRANE6NOMOT,
   TotalAnnualMinCapacity of TRANRAILINF) through its Other_Techs table; they are transport rows of the energy part.
6. The suite's R4 reads a missing key as 0, not as the declared default, so a key BAU holds at 0 and a policy scenario
   lacks (the hydrogen caps of item 12 of section 1) passes R4 although the scenario reads 99999.

## 4. Manual downloads

None. Every document used was already downloaded (`sources.csv`); `manual_downloads.csv` is empty.

## 5. Left unchecked

1. The cause of the 336 HON_WASTE value-register rows the suite could not check (R1 unchecked, 6 at the baseline).
2. The BAU history of HON_AFOLU was not checked value by value against the BTR (rule 5 only); no BAU history value
   changed.
3. The model unit of HON_AFOLU (Mt CO2e) rests on the 2022 agriculture value (6.26 Mt in the model, 6,261.81 kt in the
   BTR1 Tabla 2-20); the units of the other labels were not checked one by one.

## 6. Incidents

- Excel lock: no stale lock met; every workbook save held the lock folder for one save.
- Disk: free space stayed above 140 GB; solver outputs were deleted after reading.
- Two trial searches and two solves were stopped by this job (a rounding fix changed the data files they read, and
  the 4-decimal LULUCF searches had shown the steps); their solver processes were stopped with them.
- The first data file of HON_AFOLU after the renames failed to translate (a parameter given twice by a copied
  template); fixed (section 1, item 13).
- HON_IPPU NDC was infeasible after the clinker measure until the cap of traditional clinker followed the factor as
  the runner rounds it (section 1, item 9).
