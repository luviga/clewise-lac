# GAPS LAC_SECTORS_ECU 20261129T231046Z

Judgement calls, open points and incidents of the Ecuador sector job (ECU_AGR, ECU_IPPU, ECU_USCUSS, ECU_WASTE).

## Judgement calls

1. **ECU_USCUSS NDC is not NDCCON by values.** After #20 the A2 tables of NDC and NDCCON are equal, but the scenario
   workbook (`B1_Scenario_Config.xlsx`, sheets Efficiency and SmartGrid) gives NDCCON 1,658 land-change demand values
   below BAU from 2026 (deforestation and land conversion cut to about 8 percent of BAU by 2035), while its NDC rows
   equal BAU. The NDC is the full commitment, conditional part included, and NDCCON is the workbook's conditional
   scenario that includes the unconditional measures, so NDC took the NDCCON rows; NDCINC and NDCCON were then removed.
   The other choice (keep NDC equal to BAU) would leave the land-use NDC without any measure. Listed under "Decisions
   for Luis" in REPORT.
2. **No NDC sector figure, so no NDC scaling.** The second NDC (ECU-01, the NDC in force for 2026 to 2035) gives an
   economy-wide target only (7 percent unconditional, 8 percent more conditional, p.52 to p.57) and sector action lines
   without quantities (Tabla 3, p.55). A search of the whole text for kt CO2-eq, Gg and percent figures found no sector
   figure. Rule 1e applies: the model's existing NDC measures stay, each labelled ASSUMPTION in the register.
3. **Long-term figures used: the 2050 sector targets of PLANMICC.** PLANMICC (ECU-03) names its CC 2070 scenario as the
   mitigation pathway and gives sector targets per phase (Agriculture p.115, LULUCF p.125, IPPU p.133, Waste p.143). The
   2035 values (ECU-T044, T047, T052, T054, T056 and the P rows of 2035) are overruled by the NDC (rule 4); the 2070
   values lie after the model horizon (2050). The 2050 values ECU-P117 (LULUCF net), ECU-P122 (IPPU) and ECU-P127
   (Waste) are matched in LTS; ECU-P112 (Agriculture) is reported only, because ECU_AGR values stay as they are.
4. **Figura 16 against the sector chapters.** PLANMICC Figura 16 (p.97) labels waste 2050 at 3,255 kt and agriculture
   2050 at 17,801 kt (livestock plus crops), while the sector chapters give 2,785 kt and 17,257 kt as the sector targets.
   The sector targets are used, because the plan names them as targets ("Metas del sector"); Figura 16 values are
   reported beside them in `sector_targets.csv`.
5. **IPPU emission label.** ECU_IPPU has no single CO2e label for the sector: CO2e_CEM (cement clinker), CO2e_IPPU
   (other processes) and CO2e_HFC are separate category labels. PLANMICC states that HFC and other fluorinated gases were
   not modelled in its IPPU pathway (p.126, p.128), so the figure is compared with CO2e_CEM plus CO2e_IPPU, the two
   labels of the processes it covers. These are category labels in CO2e, not gas labels.
6. **ECU_AGR has no single CO2e label** (ten CO2e category labels). No figure is matched for ECU_AGR (its values stay);
   REPORT gives each label.
7. **Model emission units.** ECU_IPPU and ECU_WASTE solve in Mt CO2e, ECU_USCUSS and ECU_AGR in kt CO2e (checked
   against the 2022 inventory of ECU-01 p.26 and the workbook unit columns). `sector_targets.csv` carries the conversion
   factor of each row (0.001 from kt to Mt, source SI-01, or 1).
8. **Long-term measures loaded (rule 1a).** Only IPPU measures with a lever in the same unit were loaded into LTS after
   2035: clinker factor 0.60 in 2050 (ECU-M201), ceramics emission factor minus 10 percent (ECU-M202) and lime emission
   factor minus 5 percent (ECU-M203), each on a straight line from its 2035 value. The ceramics and lime cuts are read as
   cuts of the emission factor per unit produced (the lime cut names no base). Not loaded: the HFC and PFC import cut
   (ECU-M204, no base of comparison printed), carbon capture in cement (ECU-M205, no capture technology), the waste
   shares by treatment route (ECU-M206) and the land-use rates and areas (ECU-M207), whose levers are activity limits and
   yearly land-change demands that would need a conversion from a share of a modelled flow or from a rate and a stock;
   agriculture measures (ECU-M208) because ECU_AGR values stay.
9. **Scaling bounds (rule 1c).** The scaling acts on every compiled value in which LTS differs from BAU after 2035. Rules
   added where the brief is silent, each the least change that keeps the scenario solvable and physical:
   a row present only in the policy tables keeps its value; an upper limit at 99 or more (the no-limit marker of these
   workbooks: 99, 999) in BAU scales from the BAU lower limit of the same key, or keeps its value when there is none;
   values stay at or above 0 (demands, limits, ratios, costs); an emission factor does not change sign, and one whose
   sign the policy already reverses (the landfill gas credit of ECU_WASTE, -1 against +1) moves no further than the
   policy value; a lower activity limit never exceeds the upper limit of the same key nor the demand the technology
   supplies (one step up the chain); a value the scenario already holds at 0 stays at 0.
10. **The factor stops at the physical bounds.** Physical bounds hold is read as a limit on the factor: it never goes
   past the point where a value would cross 0, leave [0, 1] or change sign (found on the scaled tables before solving).
   Without this limit the ECU_WASTE landfill gas demand, which the model does not tie to the waste generated, grows
   without end and any figure is met with flows larger than the waste produced.
11. **History rows the base scenario lacks.** ECU_USCUSS policy tables carry an output row of a non-motorised transport
   technology (TRANE6NOMOT) that BAU lacks. Dropping it for 2021 to 2024 broke the data file (a table row short of
   values), so the compilers give such history cells the parameter's declared default (B1_Default_Param.xlsx, 0 for
   OutputActivityRatio), which is what BAU holds without the row. The row stays in NDC and LTS from 2025 and is in the
   register; it has no land-use or emission effect.
12. **Static files of renamed folders.** The tracked A2 and B1 policy folders held 11 A2 files and 10 B1 files that no
   compiler writes (for example `TotalAnnualMinCapacity.csv`, `DiscountRate.csv`, most of them headers only). They were
   carried into the new NDC and LTS folders from the folders they replace (`work/static_a2_files.txt`).
13. **History cells.** History cells of NDC and LTS rows were set to the value of the BAU compile only where the 4-decimal
   rounding of the B1 runners would otherwise give a different compiled value; cells that already compiled to the BAU
   value were left (`history_identity_cells.csv` lists the cells, `history_identity.csv` the compiled keys).
14. **Cost rule.** Both cases of rule 6 were checked on CapitalCost, FixedCost and VariableCost; only "BAU 0, policy
   value" occurs (ECU_IPPU 150 cells, HFC import capital costs 2026 to 2050; ECU_WASTE 50 cells, wastewater treatment
   variable costs). BAU rows carrying the policy values were added to the policy sheets of the scenario workbooks.
15. **Gate models table.** `config/gates/models.csv` (which this job may not edit) still lists NDCincond and NDCcond for
   ECU_IPPU and ECU_WASTE and NDCINC, NDCCON for ECU_USCUSS. The suite was run on a scratch root whose models table lists
   the activated scenarios of each model's configuration, as `build_models_table.py` of #20 builds it (BAU|NDC|LTS for
   all four); the rest of the scratch root is a copy of the clone.
17. **ECU_AGR LTS through 2035.** The decision of 23 November keeps ECU_AGR's values except what the standing rules
   require, and "LTS equals NDC through 2035" is one of the rules in force (gate 8.3 applies to every model). ECU_AGR's
   workbook LTS rows (SmartGrid emission factors) differed from NDC from 2027 to 2035 in 131 compiled keys; their cells of
   2025 to 2035 took the NDC values (143 cells, `lts_ndc_cells.csv`); after 2035 the LTS rows keep their own values.
16. **Sector baseline comparison.** LAC_ALIGN's `sector_baseline.csv` holds the objectives before #19; the baseline of
   this job equals the "after" objectives of the #19 REPORT for ECU_WASTE and for ECU_USCUSS BAU, NDC and NDCINC. ECU_USCUSS
   NDCCON differs from that table by the change #20 made when it regenerated NDCCON (penalty to 0).

## Known-limitation candidates

- Ecuador/ECU_WASTE: the landfill gas power demand (E5TSWLANDFILL_ELEC) is a separate demand, not a share of the waste
  generated (E5TSWTSW); a scenario can raise it beyond the waste that exists.
- Ecuador/ECU_WASTE: the model's waste emissions follow the 2022 inventory (about 5 Mt) while PLANMICC's waste pathway
  starts from the 2018 inventory (2,541 kt); its sector targets cannot be compared as levels without that recalculation.
- Ecuador/ECU_USCUSS and ECU_AGR: the policy tables of the workbooks carry an output row of a non-motorised transport
  technology (TRANE6NOMOT) in a land-use model.
- Ecuador/ECU_AGR: no single CO2e label for the sector; ten category labels.
- Ecuador/ECU_IPPU: process demands of the scenario workbook rise against BAU after 2035 with activity limits pinned to
  them; BAU keeps the 2035 lower limits frozen while its demands grow.
- config/gates/models.csv: scenario lists of the Ecuador sector models still carry the removed names.
- gates/standard.py (R5): the suite reads the scenario difference register of the latest job folder by stamp only; the
  parallel sector jobs each write one, so the register of the last merged stamp must carry the other jobs' rows.
- Ecuador/*/B2_Results_Creator*.py: the results creators stop on a missing `local_dataset_creator_0.py` (ignored folder
  Executables), as in #19; solved values are read from the solver output.

## Left unchecked

- The NDC search for sector figures was one full reading plus a full-text search; no second reader checked the absence.
- Measures ECU-M206 to ECU-M208 have one reading only (not loaded).

## Manual downloads

None. Every document used was already downloaded (ECU-01, ECU-03) or downloaded directly (SI-01).

## Incidents

- No Excel lock was found held by another job at any save; no stale lock.
- Disk: free space on C: stayed above 160 GB.
- Compile check mode makes the sector B1 runners stop when they look for a solution file (`ini_line` errors in the
  logs); the data files are written before that point and translate.
- The ECU_IPPU and ECU_WASTE compilers failed twice during this job on errors of the new history helper (row index,
  empty tables); both fixed before any committed compile.
