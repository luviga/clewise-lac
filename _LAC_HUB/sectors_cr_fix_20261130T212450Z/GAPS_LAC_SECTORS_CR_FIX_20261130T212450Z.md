# GAPS LAC_SECTORS_CR_FIX (stamp 20261130T212450Z)

Judgement calls, limitations and incidents of this job, on pull request #26. Each judgement takes the option that
changes least.

## 1. Judgement calls

1. **Only one factor was not 1, so only CR_IPPU LTS changed.** At the head the scaling table held nine factors; eight
   were 1 and CR_IPPU LTS 2050 was 3.633859. The original job's scaling script was rerun at factor 1 for every model
   and mode (`scripts/fx_scale.py`, made from `cr_scale2.py` by `scripts/fx_make_scale.py`): CR_AFOLU LTS (5,340
   cells), CR_WASTE NDC and LTS (1,628 and 660), CR_IPPU NDC (1,036) all give the values the workbooks hold now
   (`work/factor1_rerun.csv`), so no cell of CR_AFOLU or CR_WASTE was scaled. Only the 450 CR_IPPU LTS cells of 2036
   to 2050 were written (`unscaled_cells.csv`).
2. **CR_AFOLU NDC at factor 1 was not written.** The rerun of CR_AFOLU NDC at factor 1 would replace 2,884 formula
   cells by numbers and round 3,795 unrounded numbers to 4 decimals (largest change 0.00005). The original job did not
   write them (its GAPS item 14), and the workbook holds the model's own values, so they stay as they are. The
   original `scaling_cells.csv` lists these cells with factor 1 from a dry run; the workbook at the head held the
   values before that run in every one of them (checked cell by cell).
3. **The `before` column and rule 4a.** For 405 of the 450 CR_IPPU cells the value at factor 1 equals the `before`
   column of `scaling_cells_head.csv` (the HFC demand and limits: the model's long-term rows of HFC equal its NDC
   rows, so the rule 4a line is the NDC value). The other 45 are the clinker rows, which another step of the original
   job (rule 4a) also wrote: the clinker ratio runs on a straight line from 0.62 in 2035 to 0.60 in 2050 (the model's
   long-term value), raw materials from 0.38 to 0.40, and the clinker production limit is the written ratio times the
   cement demand of the year, rounded up to 4 decimals (GAPS item 8 of the original job). The `before` column holds the
   NDC value there (0.62, 0.38 and the NDC limit), because it was read before rule 4a; the values now keep rule 4a with
   no factor, as the brief asks.
4. **LTS description in the workbooks.** The Scenarios sheet of each of the three workbooks described LTS as "scaled to
   the 2050 sector levels of the National Decarbonization Plan". Under rule N1 that is no longer true, so the clause was
   removed (one cell per workbook, `scripts/fx_desc.py`); a cell by cell comparison with the head shows no other cell
   changed in CR_AFOLU and CR_WASTE and only the 450 step 1 cells besides it in CR_IPPU. A full compile after the edit
   gives the same compiled tables and solves (runs/final).
5. **Rule N2 needed no change.** No CO2e label of any model has LTS above NDC by more than 1e-6 of |NDC| in any year
   from 2036 to 2050 (180 label-years, `lts_ndc_emissions_check.csv`), so step 3 changed nothing and
   `lts_ndc_cells.csv` holds its header only. The labels checked are every emission label whose name holds CO2E: the
   ten CO2E_ category labels of CR_AFOLU, CO2e_IPPU and CO2e_WASTE. The tolerance is `rel_tol` alone, as the brief
   words it (the suite's `abs_tol` was not added); with it the list stays empty.
6. **Register rows above 99,999.** The original register skipped every key whose BAU and policy values were both 99,999
   or more, reading them as no limit. That dropped real values: the HFC-125 and HFC-134a demands and activity limits
   of CR_IPPU (BAU 199,337 and 390,865 kg in 2040, NDC 153,764 and 301,504). Step 5.2 asks for a row for every input
   that differs, so the skip was removed (`scripts/fx_make_register.py`); it adds six NDC rows. At the head the LTS rows
   of these keys appeared only because the factor took them below 99,999 in nine and four years. No no-limit marker of
   the three models is at or above 99,999 with different values in BAU and a policy scenario (the register would show
   them; it shows none).
7. **Published totals compared, not targeted.** `published_totals_comparison.csv` compares each total with the same
   quantity in the solved models as the document defines it: the NDC prints each contribution as Gg CO2e avoided in
   2030 and 2035, so the model figure is the cut against the model BAU; the plan prints levels, so the model figure is
   the level. The NDC prints no sector value of its scenario without additional measures, so that column says "not
   printed". CR_AFOLU is compared on its ten CO2E_ labels for the NDC totals, on the agriculture labels for CR-T079 and
   on the land labels for CR-T081, as the original job split them.
8. **Which column of Table 4 CR-T078 to CR-T081 are.** The page image of the plan (p.34, printed page 25) shows Table 4
   with four columns: Reference GHG 2012 Inventory (IMN), Base case scenario (2050, Scenario 2 °C (2050 and Scenario
   1.5 °C (2050); the closing brackets are missing on the page. CR-T078 to CR-T081 (390, 1,640, 830, -5,500 kt) are the
   1.5 °C column, whose total is 0,00; the 2 °C column is CR-P022 to CR-P025 (680, 2,820, 1,420, -3,500). Item 4 of
   "Decisions for Luis" in the original REPORT calls CR-T078 to CR-T081 the 2 °C scenario; the page does not support
   that reading. The comparison table carries all four columns as printed (`plan_table4_p34.csv`), so the reader sees
   both scenarios and the plan's own references. The table prints no unit; Figure 8 on the same page reads MtCO2eq,
   and the verified table reads the values as kt CO2 eq (0,39 Mt = 390 kt).
9. **Scripts.** Unchanged scripts of the original job are copied into `scripts/` under their own names
   (`cr_machine.py`, `cr_lib.py`, `cr_run.py`, `cr_suite.py` and five files of `scripts/gates/`), so their outputs land in
   this folder. Changed ones carry new names: `fx_scale.py` and `fx_register.py` are written by `fx_make_scale.py` and
   `fx_make_register.py` from the original scripts with listed replacements; `fx_wb.py` is `cr_wb.py` with this job's
   name on the Excel lock; `fx_targets_check.py`, `fx_checks.py` and `fx_wording.py` are reduced or adapted copies of
   `cr_targets_check.py`, `cr_checks.py` and `cr_wording.py`.

## 2. Known-limitation candidates

- `CostaRica/CR_*/CROutput.csv` and `CRInput.csv`: still not regenerated (the B2 results creators need
  `Executables/local_dataset_creator_0.py`, not in the repository); they carry the old scenario names. No solved output
  of the three models is tracked, so commit 1 holds workbooks and compiled inputs only.
- `config/gates/models.csv`: still lists `BAU|NDCincond|NDCcond|DCC` for the three models (outside this job's scope);
  the suite ran from a scratch root with a regenerated table, as in the original job.
- `inputs/scenarios/sector_scaling_dr.csv`, `sector_scaling_ecu.csv`, `sector_scaling_jam.csv`: the other countries'
  scaling tables, with factors other than 1, remain; rule N1 may apply to them too (outside this job's scope).
- `_LAC_HUB/sectors_cr_20261130T070101Z/REPORT_LAC_SECTORS_CR_20261130T070101Z.md`, "Decisions for Luis" item 4: names
  CR-T078 to CR-T081 the 2 °C scenario; Table 4 shows them in the 1.5 °C column (item 8 above). Left unchanged (only one
  line may be added to that file).
- `_LAC_HUB/sectors_dr_20261129T231051Z/scripts/dr_register.py`: holds the same skip of keys whose BAU and policy
  values are both 99,999 or more (item 6), so the Dominican Republic register may miss real values above that number.
- CR_IPPU: the clinker production limit is still a number per year rather than a product of the clinker ratio and the
  cement demand (as in the original GAPS).

## 3. Unchecked

- Whether the totals of the NDC and the plan were modelled from the same inventory and BAU as the models: the
  documents say what they rest on (`published_basis.csv`) but give no sector baseline of their own beyond the plan's
  base case, so the comparison table gives differences without reading them.
- The results point of the suite (X1 to X3), as in the original job: no `results_summary.csv` for sector models.
- Rule N2 on labels that do not hold CO2E in their name (single gases such as CH4_WASTE, HFC134a_IPPU): not in the
  rule's scope; not checked.

## 4. Incidents

- Excel lock: free at every write (three operations: the 450 CR_IPPU cells, then the three description cells, one
  workbook at a time); no stale lock found or removed.
- Temporary folder: the original job's leftovers in it were removed file by file by name (a wildcard removal was
  refused by a safety check of the session).
- A search with `git grep` over this partial clone's tree began fetching missing blobs and was stopped; the search for
  readers of the scaling table used the main tree in the read-only full clone of the parallel rules job instead (a
  `git grep` of the commit of `main` this branch starts from, reading only) plus a `grep` of this branch's checked-out
  files.
- Disk stayed above 140 GB free. Solver output files were deleted by the runners after their results were read.
- No restart of the brief happened.
- The copy of this brief in the folder (`BRIEF_LAC_SECTORS_CR_FIX.md`) holds machine paths, as the brief itself
  names them; it is copied unchanged, as the brief asks. No other tracked file of this job holds one.
