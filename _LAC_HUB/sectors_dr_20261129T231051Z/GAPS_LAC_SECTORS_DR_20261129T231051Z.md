# GAPS LAC_SECTORS_DR (stamp 20261129T231051Z)

Judgement calls, limitations and incidents of this job. Each judgement takes the option that changes least.

## 1. Judgement calls

1. **Scenario list of the suite.** `config/gates/models.csv` still lists `BAU|NDCcond|NDCincond` for RD_AFOLU,
   RD_IPPU and RD_WASTE and is outside this job's write scope. The suite was run through `scripts/dr_gates.py`, which
   reads each model's activated scenarios from its own `B1_Scenario_Config.xlsx` (what the column says it mirrors)
   and changes nothing in `gates/`. A plain `py -I gates --point b1` run on main after this pull request reports S7
   for the old names until the three rows of `config/gates/models.csv` read `BAU|NDC|LTS` (one line each).
2. **Scenario names in the compilers.** The three A2 compilers wrote fixed folder names (NDCincond, NDCcond, LTS,
   LTSNZ). They now write one folder per activated policy scenario of `B1_Scenario_Config.xlsx`, and copy into a
   policy folder the header-only templates of `A2_Output_Params/Default` it lacks (the tracked BAU folder holds
   them; without them the IPPU runner stopped on a missing `TotalAnnualMinCapacity`). The B1 runners print into an
   existing `B1_Output_Params/<scenario>` folder and skip printing silently otherwise, so `B1_Output_Params/LTS` was
   created for RD_WASTE and RD_IPPU.
3. **History rule in the runners.** Most history differences were the 4-decimal rounding the runners apply to
   policy rows against unrounded BAU values (the suite's tolerance is 1e-6), which no workbook cell can remove. The
   three B1 runners now set every policy value up to `history_end_year` of `config/scenarios/rules/stage_controller.csv`
   to the BAU value before printing (a key BAU lacks takes the parameter default of `B1_Default_Param.xlsx`). Values
   are replaced in place because the data file printer writes tables by position. The log of every value set is
   `history_identity.csv`.
4. **Maximum capacity floor (RD_AFOLU B5, decision h).** TRAUTELE and TRMOTELE take their maximum capacity from a
   Tech_Adoption row (logistic adoption curve, 0 up to `Initial_Year_of_Uncertainty` 2024), which has no cell per
   year. The raise is written as a rule in the RD_AFOLU runner, applied before printing: in every scenario and year
   where `ResidualCapacity` is above `TotalAnnualMaxCapacity`, the maximum takes the residual value. It changed only
   TRAUTELE 2018 to 2027 and TRMOTELE 2018 to 2025, in all three scenarios (`afolu_repair.csv`).
5. **Rule 6 case B removes rows.** Where BAU and the policy scenario both held a non-zero cost (14 VariableCost rows
   of RD_AFOLU crops and livestock in SmartGrid), the NDC and LTS rows were removed so the policy scenarios read the
   BAU value; no source said otherwise. Every cell is in `cost_cells.csv` (case B). This also removed the cause of R1
   (section 3 of REPORT).
6. **Published measures load as minimums.** The project's own convention (check R6 of #20: a published target is
   written only as a minimum) was applied: a measure with a lever is checked after scaling and changed only when the
   scaled NDC falls short. HFC imports (at least 5 percent below BAU in 2030) and waste valorisation (at least 7 percent
   in 2035) were met by the scaled NDC; the wetland area rows (zero net mangrove loss) were kept at the model's NDC
   values and left out of the scaling, because scaling them would bring back a net loss.
7. **One AFOLU target from two NDC figures.** RD_AFOLU has one CO2e label for agriculture and land use together
   (`CO2e_AFOLU`); the NDC gives agriculture (29.24 kt) and UTCUTS (2,010 kt) separately. The model's NDC cut is matched
   to their sum, 2,039.24 kt (DR-SF-AFOLU in `sector_targets.csv`).
8. **RD_AFOLU factor scope.** RD_AFOLU also holds energy, transport, waste and IPPU rows (its own copies of those
   sectors). The factor scales the AFOLU sector rows only (technologies LU_, CAM, AG_, AGR_, GA_, IMP, T5..AGR and
   T5..GAN; demands E5AGR and E5CAM); the other rows keep their NDC values. They do not act on `CO2e_AFOLU`, and the
   country's energy, waste and IPPU figures are matched in their own models. Listed under Decisions for Luis.
9. **Cells kept by the scaling.** A cell where BAU holds no limit (99999, or no upper limit) is kept, as no straight
   line exists between a limit and no limit (RD_AFOLU T5..AGR upper limits). Policy rows equal to BAU within the
   runners' 4-decimal rounding are not scaled. RD_AFOLU's SmartGrid and Efficiency rows mix constants and formulas
   (crop demands grow by formula from their base year): scaling only the constants left those demands at the full NDC
   value while production and land moved toward BAU, and the NDC was infeasible. Each formula cell of a scaled AFOLU
   row after 2024 is therefore written as a number, its scaled value from its original stored result (or that result
   where it does not differ from BAU); the formulas up to 2024 stay.
10. **One target year.** Every published figure is dated 2030, so each model has one factor, applied to every year
    after 2024 (no earlier target year to interpolate from).
11. **Waste LTS on shares.** Continuing each waste route on its own breaks the mass balance once a route reaches 0
    (sanitary landfill would reach 10.4 Mt in 2050 against about 5.7 Mt of waste). For the solid waste routes of
    RD_WASTE the NDC minus BAU difference is continued on the shares of each split (recycled, collected, landfilled,
    burnt) and every flow is rebuilt from its parent (`scripts/dr_waste_lts.py`); the other rows continue cell by cell.
12. **Valorisation lever.** Waste valorised (DR-SM-02) is read as recycled inorganic waste (INORG_RCY_OS) over
    municipal solid waste (E5TSWTSW); composting and co-processing are 0 in the model's NDC.
13. **Sheet IPPU_old of RD_IPPU** is read by no runner. Its scenario labels were renamed with the rest of the
    workbook; the rule 6 BAU rows were added only to the sheet the runner reads (IPPU).
14. **Kigali beyond 2030.** The PAM 14 sheet (p.163) says a larger reduction of up to 10 percent is expected before
    2035; it appears once, as an expectation, so it was not loaded (rule 2 asks for three readings).

## 2. Known-limitation candidates

- `DominicanRepublic/RD_*/RDOutput.csv` and `RDInput.csv`: the B2 results creators need
  `Executables/local_dataset_creator_0.py`, which is not in the repository, so the tracked result tables were not
  regenerated and still carry old scenario names (RD_AFOLU: BAU, LTS, LTSNZ, NDCcond, NDCincond). Solved emissions of
  this job are read from the runners' per-scenario output tables.
- `DominicanRepublic/RD_AFOLU`: hydrogen technologies (HYD_G_PROD, HYD_DIST, TRBPUHYD, TRBTURHYD, TRYTKHYD, T4HYD_*,
  T5HYDIND) are in the model with open limits (TRBPUHYD maximum capacity 9999 in NDC); section 5 lists no hydrogen work.
- `DominicanRepublic/RD_AFOLU`: the energy, transport, waste and IPPU rows duplicate sectors that have their own
  models (item 8).
- `DominicanRepublic/RD_WASTE/B1_Output_Params` and `RD_IPPU/B1_Output_Params`: BAU and NDC hold ten header-only
  tables the runners never print (from the baseline commit); LTS holds only what the runner prints.
- `config/gates/models.csv`: scenario lists of RD_AFOLU, RD_IPPU and RD_WASTE (item 1).

## 3. Measures with no lever

| id | measure | why no lever |
|---|---|---|
| DR-SM-03 | restoration of about 4,500 km2 of degraded forest inside protected areas by 2030 (PAM 19) | the NDC places it mainly in Forest Land Remaining Forest Land (p.169, p.170): a carbon stock gain on existing forest; the model's forest technology LU_FOR is a land class area with one removal factor, and its NDC does not change that factor |
| DR-SM-04 | cattle mortality to 8 percent (dairy) and 10 percent (beef), feed inhibitors (PAM 15) | livestock technologies carry no mortality or feed additive |
| DR-SM-05 | 50 percent of slurry of mixed and intensive systems to biodigesters (PAM 16) | no manure management technology |
| DR-SM-06 | 50 percent of solid manure composted (PAM 17) | no manure management technology |
| DR-SM-07 | 10 percent less rice area under permanent flooding (PAM 18) | one rice technology with one emission factor |
| DR-SM-08 | 36,000 t per year valorised and 120 ha of dumps closed at Duquesa (PAM 22) | covered by DR-T040 inside the waste figure; no separate lever |
| DR-SM-09 | enabling frameworks for cement decarbonisation (PAM 13) | no quantity |

## 4. Removed scenarios

- NDCincond (all three models): RD_IPPU and RD_WASTE NDCincond were identical to NDCcond (0 differing cells). RD_AFOLU
  NDCincond differed from NDCcond in 618 cells: livestock emission factors (GA_CAR*, GA_OTR*), agricultural demands
  (E5AGR*), and the upper limits of land areas (LU_WET, LU_DCON, LU_DRY, LU_LATHUM).
- RD_AFOLU LTS (deactivated, old content): 9,804 cells differed from BAU (activity limits, demands, costs 757
  VariableCost, 215 CapitalCost, 99 FixedCost, 396 non-zero EmissionsPenalty cells, emission factors), with the
  workbook rows of sheets Waste (52), IPPU (14) and Emission_Restriction (1) that only LTS and LTSNZ used.
- RD_AFOLU LTSNZ (deactivated): 9,429 cells differed from BAU, the same kinds as LTS.
The rows removed per sheet are in `work/removed_rows_<model>.csv`.

## 5. Unchecked

- The agriculture (29.24 kt) and UTCUTS (2,010 kt) parts of the AFOLU figure are not compared on their own: the
  model has one label for both, and only their sum is matched.
- The results point of the suite (X1 to X3) was not run: the sector models have no `results_summary.csv`. The
  RD_AFOLU NDC solve reports 3.5 kt CO2e less than BAU in 2024 although every history input is identical (an equally
  cheap solution of the solver); X3 would flag it.
- The tracked `RDOutput.csv` and `RDInput.csv` of the three models were not regenerated (known-limitation candidate).
- Run side files that the compiles rewrite without a content change (`Blend_Shares_0.pickle`, `SelectedResults.csv`
  with the summary of whichever solve ran last, and compiled tables that differ only in row order) were restored to
  the tracked version (`work/restored_files.csv`).
- Hydrogen technologies of RD_AFOLU were not removed (known-limitation candidate).

## 6. Manual downloads

None. Every document used was already downloaded (NDC 3.0) or downloaded directly (methane roadmap).

## 7. Incidents

- No Excel lock was found held by another job and no stale lock was removed (`incidents.csv` not written).
- Disk stayed above 150 GB free. RD_AFOLU solver outputs are about 3.3 GB each; every one was deleted after its
  results were read.
- Two RD_AFOLU compiles at factor 0.4947 were infeasible because of faults in this job's scaling script (formula
  cells left unscaled, then multiplier rows scaled as absolute values); both were fixed and the third compile solved
  (`work/secant_RD_AFOLU.csv`). The first LTS of RD_AFOLU failed B3 by 0.0001 (lower above upper limit after the
  continuation); the LTS lower limit is now capped at the upper limit (10 cells, `scaling_cells.csv`).
- The first RD_IPPU LTS continuation ran while the compiled BAU still had no HFC capital cost, so it changed 60 LTS
  CapitalCost cells after 2035. They were set back to the NDC (and BAU) values (`scripts/dr_fix_ippu_lts_cost.py`),
  the scaling script now never touches cost rows, and RD_IPPU was recompiled.
- No restart of the brief happened.
