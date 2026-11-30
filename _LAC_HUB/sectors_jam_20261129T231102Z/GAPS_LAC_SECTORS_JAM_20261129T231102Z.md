# GAPS LAC_SECTORS_JAM 20261129T231102Z

Judgement calls, limits and open points of the Jamaica sector job (JAM_AFOLU, JAM_WASTE). Where the brief left a choice, the option that changes least was taken.

## Judgement calls

1. **History rule in the B1 runners.** Both B1 runners (`Jamaica/JAM_AFOLU` and `Jamaica/JAM_WASTE`, `B1_Base_Scenarios_Adj_Parallel.py`) round every value a scenario row writes to 4 decimals. BAU history values that come from the A2 compile, such as the forest demands E5BOS* and the waste demand E5TSWTSW, carry more decimals, so no workbook value can make a policy row equal to BAU in history. A block before the output step now sets every non-base value of a year up to `history_end_year` to the base value of the same key. The year is read from `config/scenarios/rules/stage_controller.csv` through `lac_tables.py`, the value the check suite uses. The runner holds no new value, and BAU output is unchanged (compile_diff.csv has no BAU row). The workbook history cells that differ after rounding were also set to BAU (6 cells, history_cells in work/).
2. **JAM_WASTE NDC built as a copy of BAU (rule 1e).** NDC 3.0 covers energy, IPPU cement and AFOLU forestry only (p.6) and holds no waste measure. The NDC scenario row was added to the Scenarios sheet and the six BAU rows of the Waste sheet were copied with the name NDC. The A2 compiler of JAM_WASTE wrote only the LTS folder; it now writes the NDC folder too, as the JAM_AFOLU compiler of the same code base does. The 11 header-only A2 files that no compiler writes were copied from the LTS folder, and the empty folder `B1_Output_Params/NDC` was created because the runner does not create it.
3. **LTS waste demand row switched off.** The LTS row of SpecifiedAnnualDemand E5TSWTSW (Waste sheet) equals the BAU demand times 1.0256 in every year from 2021 to 2055, history included. A constant ratio over history is an older demand series, not a measure (a policy does not raise waste generation). Its `Built-in Parameter-Set` was set to NO, so LTS takes the BAU demand in every year. The row stays in the sheet.
4. **Closed broadleaf forest (JAM-T036) on the dense forest class.** NDC 3.0 raises closed broadleaf forest from 7.7 to 10 percent of land by 2035 (p.7). The model has no closed broadleaf class; its dense forest class (LU_DEN, demand E5BOSDEN) covers about 14 percent of the land, so the document's share cannot be set directly. The increase of 2.3 percentage points of land, 0.025277 Mha with the land area of 10,990 km2 (p.9), was added to the BAU dense forest area. A relative increase (10 / 7.7) would have added about twice as much.
5. **Mangroves and forested wetlands (JAM-T039, JAM-T040) on the mangrove class.** 2,200 ha by 2030 and 1,000 ha more by 2035 (p.17, unconditional) were added to the BAU mangrove area (LU_MAN, demand E5BOSMAN). Forested wetlands were mapped to the mangrove class, the model's only forested wetland class.
6. **Measures not loaded (no lever).** JAM-T034 (protect 67 percent of mangroves) and JAM-T042 (conserve 30 percent of forested wetlands) are protection of existing area, which the BAU area already keeps. JAM-T035 (restoration and protection of 7,000 ha by 2027) joins protection and restoration in one number; its restored part is loaded through JAM-T039. JAM-T037 (three million urban trees), JAM-T038 (tree cover in Local Planning Areas, no year) and JAM-T041 (seagrass) have no land class in the model. JAM-T044 (non-revenue water) is not in the waste model. JAM-T094 (deforestation rate) has no deforestation flow in the model. JAM-T099 (ruminant methane) is gas-specific and the model has no CH4 label.
7. **Path of a measure.** The difference against BAU grows on a straight line from 0 in 2024 to each dated value and is held after the last date. The activity band of the land-use technology of the class was scaled by the ratio new demand / old demand, which keeps the band width of the existing NDC; the total forest band LU_FOR is a sum formula of the class bands and follows.
8. **Existing NDC measures kept (rule 1e).** Levers with no published value keep the model's NDC values, each labelled ASSUMPTION in `inputs/scenarios/sector_scaling_jam.csv`: secondary and dry forest increase (JAM_AFOLU-NDC-1), settlement and other land demand (NDC-2), pasture sequestration factor (NDC-3), crop and livestock emission factor reductions (NDC-4).
9. **LTS values dated 2030 read as overruled.** JAM-T093 (forest cover), JAM-T094 (deforestation), JAM-T098 (livestock 14 percent below 2020) and JAM-T099 (ruminant methane) are dated 2030. The brief applies such a value in LTS only if the NDC holds no value for that lever. The NDC scenario holds values on forest area and on livestock emission factors, so these four are reported, not loaded. The other reading (apply JAM-T098 after 2035) would make LTS livestock emissions rise in 2036 to 14 percent below 2021, above the NDC level of 2035; it is listed under "Decisions for Luis" in REPORT.
10. **LTS after 2035.** The NDC forest measures continue (the long-term strategy keeps a no-net-loss forest policy, p.80). JAM-T096 (4,000 ha more mangrove by 2050) is counted against BAU, from the NDC's 3,200 ha in 2035. JAM-T097 (150 ha per year of afforestation) is added on top of the NDC secondary forest from 2036, so LTS never has less forest than NDC. JAM-T095 (no net loss plus 3 percent of land by 2050) is a check, met in NDC and LTS.
11. **Agroforestry on cropland (JAM-T100) on the cropland factor.** The document puts the measure on cropland (10 percent of total cropland, 27 ktCO2e per year by 2050, p.15 and p.87). The model's cropland technology LU_CROP carries its emissions in the label CO2eO only, and the existing LTS path lowered that factor from 35.9 to 20.742 per Mha by 2050 (15.69 by 2055), more than 30 times the published sequestration on a cropland area of about 0.058 Mha. The LTS cropland factor now follows the published value: 0.027 Mt CO2e per year divided by the cropland area (middle of the BAU cropland band), from 0 in 2035 to 2050, held after. CO2eO is outside the sector's CO2e label, so this measure does not move the compared AFOLU emissions.
12. **No scaling factor solved.** No published sector emission figure applies to these models: NDC 3.0 has none for AFOLU or waste, and the long-term strategy's agriculture cuts are dated 2030 (item 9). The secant search was therefore not run; the factor is 1 for kept measures and 0 for the waste NDC.
13. **2020 base read as 2021.** The model starts in 2021; values the documents relate to 2020 (JAM-T093, JAM-T095, JAM-T098) are checked against 2021.
14. **Afforestation rate.** The long-term strategy prints 150 ha per year in Table 1 (p.15) and Table 13 (p.81) and 100 ha per year in the text of p.80. The #13 table settled 150 (3 of 3); 150 was used.
15. **Model emission unit.** No model file states it. The waste BAU gives 1.31 Mt CO2e in 2050 against 1.3 Mt in the long-term strategy's baseline trajectory (p.89), so the unit is taken as Mt CO2e (1 Mt = 1,000 kt) for both models.
16. **Land area.** 10,990 km2 from NDC 3.0 (p.9) for the NDC measure; 10,991 km2 from the long-term strategy (p.30) for its own check.
17. **Excel save precision.** The safe save lets Excel store numbers with 15 significant digits. One untouched cell (SmartGrid AJ166, LTS livestock factor 2046) went from 35.913650000000004 to 35.91365 and then rounded the other way in the runner. It was set to 35.9137, the value it compiled to on main (`fix_precision.py`, work/precision_cells.csv).
18. **Workbook cells rounded to 4 decimals.** The cells this job wrote were rounded to 4 decimals (`round_cells.py`), the value the runner uses, so the check suite traces them to their cell (R7 back to its baseline count). A few derived values moved by 0.0001 where a value lay on a rounding boundary.
19. **Costs (rule 6).** No cost cell with BAU 0 and a policy value, and no cost cell with two different non-zero values, exists in either model before or after this job; `cost_cells.csv` has no row.
20. **Third readings.** Reading 1 is the scout reading of #12, reading 2 the text of the downloaded page, reading 3 an independent blind reading of the pages by a separate reader that saw only the page and the quantity name. All three agree for the eight values in `third_readings.csv`.

## Known-limitation candidates

- `Jamaica/JAM_AFOLU` and `Jamaica/JAM_WASTE`, `B1_Base_Scenarios_Adj_Parallel.py`: every scenario row value is rounded to 4 decimals, which makes measures smaller than 0.0001 vanish and shifts boundary values.
- Same runners: they do not create `B1_Output_Params/<scenario>` and fail silently when the folder is missing.
- `config/gates/models.csv`: JAM_WASTE lists scenarios BAU|LTS, so the suite run from the repository does not check the new NDC; it passed when run from a temporary copy that lists NDC.
- `Jamaica/JAM_AFOLU`: land use carries no cost, so the objective is the same in BAU, NDC and LTS, and land-use activity inside the activity bands is not unique (solved forest activity differs between scenarios in history although every input is the same).
- `Jamaica/JAM_AFOLU`: poultry emissions (T5CARPOLGAN) dominate the CO2e label in BAU; the size looks high against agriculture's share of national emissions in the Third National Communication cited by the long-term strategy (p.83).
- `Jamaica/JAM_AFOLU`: T5OTRCARGAN has zero activity in 2021 and positive activity from 2022, so the 2021 livestock total lacks one product.
- `Jamaica/JAM_AFOLU`: the emission set lists CO2eGE, CO2eFE and CO2eQ with no technology using them; LU_CROP reports only in CO2eO.
- `Jamaica/JAM_WASTE`: the LTS limits start in 2036 from the BAU level of 2035, a one-year step in composting, sanitary landfill and open dumping.
- Jamaica has no IPPU model: cement process emissions (NDC 3.0 JAM-T032, JAM-T033; long-term strategy JAM-T087, JAM-T088, JAM-T090, JAM-T092) are not modelled.
- `A2_Output_Params/Default` of both models holds parameter files without scenario rows; no runner reads it.

## Left unchecked

- The ASSUMPTION values were checked against the published documents only where the sentence says so; no other source for them was searched.
- Livestock and crop emission factors of BAU were not checked against an inventory.
- The energy models were neither solved nor edited.

## Manual downloads

None. `manual_downloads.csv` has no row.

## Incidents

- Excel lock: taken and released for each of the four workbook saves; never found held by another job, no stale lock.
- Disk: free space on C: stayed between 150 and 170 GB; no solver output above 100 MB was kept (the runners and `sector_solve.py` delete theirs).
- No restart. The baseline compile in the snapshot ran with the A2 side files restored by the runner's git step failing harmlessly (the snapshot is not a git folder); its compiled inputs equal the tracked ones.
- `sector_run.py` reads solver status from the B1 log; with two solves in parallel the log lines interleave, so statuses and objectives come from `sector_solve.py`.
- Pull request number: see REPORT; it is written in the job-folder commit, after the draft pull request was opened on the model commit.
