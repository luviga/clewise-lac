# GAPS LAC_SECTORS_CR (stamp 20261130T070101Z)

Judgement calls, limitations and incidents of this job. Each judgement takes the option that changes least.

## 1. Judgement calls

1. **DCC is a higher-ambition scenario in all three models.** The brief says CR_IPPU and CR_WASTE DCC equal NDCcond in
   values. Compiled and solved at the base snapshot they do not: CR_IPPU DCC differs from NDCcond in 75 keys (a faster
   fall of the clinker ratio, 0.668 in 2027 and 0.60 from 2030, with the clinker production limit that follows it) and
   CR_WASTE DCC in 400 keys (more composting and organic treatment, less landfill, more sewer treatment); the base
   objectives differ (CR_WASTE 7,699.95 against 7,322.28). Rule 4a was therefore applied in all three models: after
   2035 each LTS value runs on a straight line from the NDC value of 2035 to the DCC value of 2050. The DCC values
   were read from the base snapshot of each workbook (rows labelled DCC, formula cells by their stored results), which
   equals the tracked version before this job; the DCC rows were removed from the workbooks in step 2.
2. **IPPU sector figure.** The NDC prints no sector total; each contribution prints its own estimated reduction. The
   IPPU figure matched is PIUP-1 (Kigali, 115 kt in 2030, 277 kt in 2035) plus PIUP-2 (construction materials, 53
   and 108 kt). PIUP-3 (a social price of carbon for public investment appraisal, 4 and 13 kt) and PIUP-4 (a plan
   and a feasibility study of district cooling, 3 and 9 kt) are filed under the IPPU axis but act on no IPPU process
   or product-use emission the model holds (cooling energy is not in CR_IPPU), so they are measures with no lever.
   With the whole axis (175 and 407 kt) the IPPU factor would have to be about 1.04 in 2030 and 1.06 in 2035.
3. **AFOLU and waste sector figures.** AFOLU: AG-1 to AG-7 (346 kt in 2030, 409 kt in 2035) plus FOLU-1 to FOLU-4
   (1,985 and 3,017 kt), matched as the sum of the ten CO2E_ category labels of CR_AFOLU, which together cover
   agriculture and land. OC-2 (blue carbon) is left out: the NDC files the ocean and just transition contributions
   outside the IPCC source categories (p.35). Waste: RE-1 to RE-3 (748 and 1,298 kt).
4. **Two NDC target years.** Every NDC figure is dated 2030 and 2035, so each model has a factor for 2030 and one for
   2035, the 2030 factor applied from 2025, a straight line between them, and the 2035 factor held after 2035.
   All six NDC factors are 1 (IPPU met; AFOLU and waste stopped by a bound at 1, section 2).
5. **Bounds limit the factor.** The bounds of the Ecuador job (its GAPS items 9 and 10) are read as limits on the
   factor, found on the cells before solving (`scripts/cr_scale2.py --fmax`). A cell the NDC already holds at 0 where
   BAU does not stops the factor at 1. Read the other way (the cell stays at 0 and the factor goes on), CR_AFOLU
   still stops at 1.0002 (non-anthropogenic deforestation of secondary palm forest, 118.1 kha in BAU and 0.028 kha
   in the NDC in 2030), and CR_WASTE would break its own sewer balance: the treated sewage of PTAR_OLD and PTAR_NEW
   would exceed the sewer flow SEWERWW, the lower limit above the flow it draws on. A solve of CR_WASTE at 1.1 is
   infeasible in NDC and LTS (`runs/waste_f1.1_test/solve_status.csv`; the workbook was restored after the test).
6. **LTS levels of the plan.** The National Decarbonization Plan starts from the 2012 inventory (Table 4, p.34), not
   the inventory of the models, so its 2050 levels were matched by rule 1d: the plan's cut against its own base case
   (not the 2 C scenario, which the brief lists as the reference pathway; Table 4 labels it a scenario with public
   policy interventions and gives the base case in its own column) applied to the model BAU of 2050:
   IPPU 1 - 390 / 1,410 = 0.7234, agriculture 1 - 1,640 / 5,900 = 0.7220, waste 1 - 830 / 2,970 = 0.7205, net
   forest area (-5,500 - (-3,500)) / 3,500 = -0.5714, each as level = BAU - cut x |BAU|.
7. **Plan levels are maxima.** The plan sets these levels as the maximum emissions of each sector (p.34: a sectoral
   contribution target, the maximum emissions of every sector). Where the solved LTS is already below the level
   (CR_AFOLU), LTS keeps its rule 4a values (factor 1) and the figure is recorded as met as a maximum; matching it
   within 1 percent would raise LTS emissions above NDC after 2035 (Decisions for Luis in REPORT).
8. **Clinker ratio and clinker production limit (CR_IPPU).** In every scenario of the model the clinker production
   limit (PROD_CLK_TRAD) is the clinker ratio times the cement demand (E5INDCEM_PROD): BAU 0.70 x 2,593.11 = 1,815.18
   in 2035, NDC 0.62 x 2,593.11 = 1,607.73. Straight lines of the two rows (rule 4a) break that product and made LTS
   infeasible twice (once by the lines themselves, once by 4-decimal rounding of the ratio, 0.6187 against an
   unrounded limit). The LTS limit after 2035 is therefore the written (rounded) LTS ratio times the cement demand of
   the year, rounded up to 4 decimals, and both rows move with the LTS factor, which keeps the product.
9. **The clinker measure loads exactly (rule E).** CR-SM-CLK-2030 and CR-SM-CLK-2035 (0.66 and 0.62, PIUP-2) load on
   the clinker input ratio of cement as a straight line from the 2024 value (0.70) to 2030 and 2035, held after in
   NDC; raw materials take 1 minus the ratio. The model's NDC already held 0.66 and 0.62; only 2025 to 2029 changed
   (0.6933 to 0.6667 in place of 0.70 to 0.668, 20 cells in NDC and LTS). The production limit of 2025 to 2029 was
   left at its NDC value, which stays above the clinker the new ratio needs.
10. **History rule in the runners.** As in the wave 1 jobs, the three B1 runners set every policy value up to
    `history_end_year` (2024, read through `lac_tables.py`) to the BAU value before printing; a key BAU lacks takes
    the default of `B1_Default_Param.xlsx`. Values are replaced in place (the data file printer writes by position).
11. **CR_AFOLU history (step 3.1).** The 604 NDCcond keys up to 2024 that differ from BAU are forest cover demands
    the NDC has and BAU reads by default (E5FORCOV*, 70), deforestation and land change areas (DEFANT*, DEFNONANT*,
    CAMOTL*, CAMPAS*), crop yields (OutputActivityRatio of AGR*, 7 years each) and liming and grazing land emission
    factors (`work/afolu_history_604.txt`). The workbook names no source for either side, so no BAU history value was
    changed; the history rule alone sets the policy history to BAU.
12. **Compilers.** The three A2 compilers wrote fixed folders (NDCincond, NDCcond, DCC; CR_AFOLU also wrote its DCC
    tables with the label NDCcond). They now write one folder per activated policy scenario and copy the header-only
    tables a policy folder lacks, from `A2_Output_Params/Default` or, in CR_AFOLU (no Default folder), from the
    header-only tables of the BAU folder.
13. **Electrical rows of CR_AFOLU.** The Electrical sheet held two rows for scenarios LTS and LTSNZ (a lower limit on
    PWRGEO, a geothermal plant the model does not hold), outside the Scenarios list; both were removed with the other
    rows of removed scenarios, so the new LTS does not pick them up.
14. **Cells written at factor 1.** Where a factor is 1 the NDC cells were not written (no formula replaced, no
    rounding), so the NDC of every model is the model's own NDC apart from the clinker measure.

## 2. For the Discussion

| model | figure | published | solved | gap | what stops it |
|---|---|---|---|---|---|
| CR_AFOLU | CR-SF-AFOLU-2030, cut against BAU | 2,331 kt CO2e | 1,919.03 kt | -17.67 percent | deforestation areas the NDC already holds at or near 0 (non-anthropogenic deforestation of secondary palm forest 118.1 kha in BAU, 0.028 kha in NDC): factor limit 1.0002 |
| CR_AFOLU | CR-SF-AFOLU-2035, cut against BAU | 3,426 kt CO2e | 2,683.15 kt | -21.68 percent | same bound |
| CR_WASTE | CR-SF-WASTE-2030, cut against BAU | 748 kt CO2e | 671.64 kt | -10.21 percent | sewers without treatment at 0 in the NDC (334.1 thousand people in BAU); above 1 the treated sewage exceeds the sewer flow (solve at 1.1 infeasible) |
| CR_WASTE | CR-SF-WASTE-2035, cut against BAU | 1,298 kt CO2e | 1,153.95 kt | -11.10 percent | same bound |
| CR_WASTE | CR-T080 (rule 1d level), 2050 | 1,233.68 kt CO2e | 1,920.59 kt | +55.68 percent | same bound (factor limit 1 in every year after 2035) |

## 3. Known-limitation candidates

- `CostaRica/CR_*/CROutput.csv`, `CRInput.csv` and the dated copies: the B2 results creators need
  `Executables/local_dataset_creator_0.py`, which is not in the repository, so the tracked result tables were not
  regenerated and still carry the old scenario names (BAU, NDCincond, NDCcond, DCC). Solved emissions of this job are
  read from the runners' per-scenario output tables.
- `config/gates/models.csv`: lists `BAU|NDCincond|NDCcond|DCC` for CR_AFOLU, CR_IPPU and CR_WASTE (outside this job's
  write scope); the suite was run from a scratch root whose table was regenerated by `build_models_table.py`.
- `CostaRica/CR_IPPU`: the clinker production limit is stored as a number per year rather than computed from the
  clinker ratio and the cement demand, so any change of the ratio must be carried to the limit by hand.
- `CostaRica/CR_WASTE`: the NDC figures of the waste contributions are larger than the model's NDC routes can give;
  closing the gap needs routes the model lacks or values beyond its NDC (for example more sewer treatment), not a
  scaling of the routes it holds.
- `CostaRica/CR_AFOLU`: the NDC of the model brings deforestation to near zero from 2025, so its NDC cannot be scaled
  up; the AFOLU figures can only be met with measures the model does not hold.
- Hydrogen: no hydrogen technology in the three models (nothing to list).

## 4. Measures with no lever and values not used

| id | measure | why it is not loaded |
|---|---|---|
| CR-T047, CR-T048 | HFC consumption 10 percent (2030) and 30 percent (2035) below the 2020 to 2022 baseline (PIUP-1, p.54; read: a level against a historical baseline, not a cut against BAU) | the baseline of a Party under Article 5 is the 2020 to 2022 HFC average plus 65 percent of its HCFC baseline (Montreal Protocol Article 5 paragraph 8 qua (c), source MP-05); the model holds no HCFC, so the level cannot be computed in model terms; the model's HFC demand against its own 2020 to 2022 average is reported in `sector_targets_check.csv` |
| CR-T040, CR-T041 | 57,000 t (2030) and 77,000 t (2035) of fossil fuel replaced in cement kilns (EN-13, energy axis, p.49) | CR_IPPU holds the process emissions of clinker; kiln fuel is energy use (energy model) |
| CR-T058 | forest sector annual net emission 76,938 Gg CO2e (FOLU-1, p.69; p.68 prints 76 000 GgCO2e) | the printed unit cannot hold: it is about seven times the national net emissions of 2030 (11,380 Gg, CR-T001). The condition of FOLU-1 (a negative forest balance) is checked instead |
| CR-T061 | cumulative sequestration of 129.42 kt CO2e in 1,900 ha of mangrove in restoration by 2035 (OC-2, conditional) | the mangrove land classes of CR_AFOLU have no restoration or area gain path; OC contributions are outside the IPCC source categories (p.35) |
| CR-SM-SAN-2035 | 38 percent national sanitation in 2035 (RE-3, p.76) | a ratio of several wastewater routes whose denominator the NDC does not define; checked (people on sewers with treatment over people on sewers and septic systems: 38.4 percent in 2035) |
| AG-1 to AG-7 | coffee, rice, musaceae and sugar cane NAMA areas (percent of area), fertiliser cuts in kg N per ha, 26 to 27 percent of cattle farms under the NAMA, soil carbon in payments for services | the crop and livestock technologies carry yields and emission factors per area or head, with no NAMA share, nitrogen rate or farm count |
| FOLU-2 | 10,000, 30,000 and 50,000 ha of additional forest cover in urban landscapes (2027, 2030, 2035) | no urban forest area class; the model's urban cover demands (E5COVINF, E5COVNIN) are not hectares of forest |
| RE-1, RE-2 | valorisation up 8 and 13 percent; organic waste treated at least 100,000 t (2030) and 154,000 t (2035) | the base of the valorisation increase is not stated; the organic waste quantities match no single model route in 2030 (the model's HTC holds 154 kt in 2035, composting 370.8 kt in 2030) |
| PIUP-3, PIUP-4 | social price of carbon; district cooling plan and study | no IPPU emission lever (item 2) |
| CR-T093 | 70 percent of the cattle herd with low-carbon technologies (plan, dated 2030) | dated 2030: the NDC governs through 2035 |

## 5. Removed scenarios

- NDCincond (all three models): CR_AFOLU NDCincond differed from BAU in 25 cells only (emission factors of rice,
  2026 to 2050) and from NDCcond in 5,914; CR_IPPU NDCincond held the HFC demand, limits and capital cost of the NDC
  (793 cells against BAU) with the faster clinker path of DCC; CR_WASTE NDCincond held a part of the waste routes
  (325 cells against BAU, 695 against NDCcond).
- DCC (all three models): CR_AFOLU 709 EmissionActivityRatio keys of crops, cattle and grazing land (lower fertiliser,
  enteric and liming factors after 2035); CR_IPPU 75 keys (clinker ratio and clinker limit); CR_WASTE 400 keys (waste
  routes). Its 2050 values are the end points of LTS after 2035 (item 1).
- CR_AFOLU Electrical rows of LTS and LTSNZ (item 13).
The rows removed per sheet are in `work/removed_rows_<model>.csv`; the cell counts in `work/removed_scenarios_summary.txt`.

## 6. Unchecked

- The parts of each sector figure are not compared on their own (one factor per model and target year).
- The results point of the suite (X1 to X3) was not run: the sector models have no `results_summary.csv`.
- The tracked `CROutput.csv` and `CRInput.csv` tables were not regenerated (section 3).
- The AFOLU NDC solve may differ from BAU in history solved values with identical inputs (land use is degenerate in
  the model); inputs up to 2024 are identical (`history_identity_check.csv` empty).

## 7. Manual downloads

None. The NDC and plan were copied from the verified downloads (hashes equal to `sources.csv` of the verify job); the
two Montreal Protocol pages were downloaded directly.

## 8. Incidents

- No Excel lock was found held by another job and no stale lock was removed (`incidents.csv` not written).
- Disk stayed above 130 GB free; every solver output file was deleted by the runners after its results were read.
- CR_IPPU LTS was infeasible twice during the factor search (straight lines of the clinker ratio and of the clinker
  limit, then the 4-decimal rounding of the ratio), fixed as GAPS item 8; CR_WASTE LTS was infeasible with straight
  lines of the values (fixed by drawing the line on the difference from the NDC, `scripts/cr_scale2.py`).
- A test solve of CR_WASTE at factor 1.1 wrote compiled tables of that factor; the workbook was restored and the final
  compile rewrote every table.
- Rule 6 copied the NDC history cells of the CR_IPPU cost rows into BAU (residues such as -1.34e-11); the four BAU
  history cells were set back to the base BAU value 0 (`scripts/cr_cost_history.py`, case H in `cost_cells.csv`) and
  CR_IPPU was recompiled.
- The CR_AFOLU workbook writes some demand fuels with trailing spaces (E5BOSMANMSTPRI followed by two spaces); the
  data file strips them, so the scenario difference register is written with stripped names.
- No restart of the brief happened.
