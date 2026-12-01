# GAPS LAC_RULES_FIX2 (stamp 20261130T212454Z)

## Judgement calls and their reasons

### Setup
- The start check held: clean clone, head and `origin/job/rules-fix` at the same commit, no scratch worktree. A scratch
  worktree of the head was made for this job's own baseline (head suite, head RD_AFOLU compile) and removed at the end.
- Emptying the temporary folder of the original job (`rm -rf` on a glob) was refused by a safety check of the session;
  the old files stay there and this job worked in new subfolders (head, rounds, final).
- The copy of the brief in the job folder holds the brief as written (its machine paths), as in #28.
- Unchanged scripts of #28 were copied only where this job runs them; changed ones carry new names (`dr_scale2.py`,
  `rd_measures2.py`, `dr_waste_lts2.py`, `dr_wb2.py`: only the lock owner name differs; `stage3_build2.py`: a cap
  table with its header only when no scenario carries a cap).

### Step 1 (rule N4)
- The period rule sits in BLOCK 7 of each runner, where a row becomes limits. A limit that the type of a year does not
  write keeps the value it has without the row: the technology's earlier row; for a maximum with no earlier row the
  row is taken out before the runner's own rule for technologies with no maximum and put back after it, so those years
  get exactly what that rule gives the NDC row; where that rule writes nothing either, the default the data file
  declares for the parameter (B1_Default_Param.xlsx); a lower limit with no earlier row takes 0.
- First version: those last years took the runner's open value (9999). The NDC file holds no key there, which reads as
  the declared default (99999999999 in the Dominican runner), so R12 found four Dominican classes. A second patch
  (`patch_runner_n4b.py`) writes the declared default; Costa Rica, the Dominican Republic, Guatemala, Honduras and
  JAM_TRANSPORT were compiled again.
- The order of the limits of a row whose types differ follows the Min/Max order of the runner, because the runner
  changes the shares in place for the second limit when a milestone is unknown.

### Step 2 (rule N3)
- `EMISSION_CAPS.csv` is now its header only; no test and no check fails on it, so it was kept.
- The two cap rows held no row in `published_values_loaded.csv` or in the registers of #28; nothing to remove there.

### Step 4
- `lts_ndc_cells.csv` compares rows by key (scenario, parameter, technology and their order) and columns by header, so
  the added `v_2035` column and the two removed Guatemala hybrid rows show only their own cells (a position-by-position
  comparison showed shifted rows that the workbooks do not hold).
- JAM_TRANSPORT NDC: the runner writes only its 15 `parameters_to_print` tables into every scenario folder; the other
  15 tables of BAU and LTS are static files of the baseline commit (checkout time, never rewritten by a compile). No
  table was added.

### Step 5 (rule N1)
- RD_IPPU: rerunning the scaling at factor 1 changes no cell; its NDC rows that differ from BAU are the exact HFC
  measure, which the scaling leaves out.
- RD_WASTE: factor 1, then the exact measure with the routes rebuilt from their parents (shares kept in [0, 1]), then
  the LTS continuation and the route shares after 2035, the order #28 used.
- Ecuador: `ecu_scale.py` computes BAU + f(y) x (scenario value - BAU), so with every factor 1 it returns the value
  the scenario held before the factor; each scaled LTS cell took `old_lts_value` of the wave 1 `scaling_cells.csv`
  after a check that it held the wave 1 new value (all 2,007 did).
- JAM_WASTE NDC factor "0": the wave 1 REPORT says the NDC was added equal to BAU because NDC 3.0 holds no waste
  measure and the model held only BAU and LTS; it stays. JAM_AFOLU: the wave 1 cells are measures, bands moved with
  them and LTS equal to NDC; no factor cell.
- RD_AFOLU fix (step 5.5): at factor 1 its LTS was infeasible from 2042 (UNDEFINED; P1 on E2_CUL by 0.0003 in 2049
  and 2050, a rounding-scale edge, and on the sugar cane fuels E5AGRSGC, E3_SGC and the export demand E5AGREXPSGC).
  The cause lies in cells a job wrote: the rule 4 continuation draws a separate line for the crop land supply
  (LU_AGR) and for each crop drawing on it, and for AG_SGC, IMPSGC and the two sugar cane links. The rows of those
  chains take the NDC values after 2035 (limits, activity ratios and demands; their emission factors keep the LTS
  line): 405 cells. NDC balances, so this changes least.

### Step 6 (rule N2)
- Rule 6.3 compares the distances to the BAU value of the year (the BAU row of the workbook when there is one, else the
  compiled BAU table; 1 for a multiplier row). Groups that move together: the limits of one technology; in RD_WASTE the
  solid waste routes; in RD_IPPU each refrigerant's demand with the activity limits of the technology that supplies it.
- ECU_AGR: the LTS nitrogen factors (2.2502 for every crop) and the LTS-only LU_CROP CO2e_AGF factor lie above both
  BAU and NDC, farther from BAU than NDC on the other side, so 6.3 changes nothing and the solve would not change; 6.4
  applied without that solve. The LTS-only row takes 0, what the NDC compile holds for the key.
- RD_AFOLU: 6.3 left one label-year above NDC by 0.0002 Mt (CO2e_WASTE, 2046), so 6.4 applied.
- The first 6.4 log of ECU_AGR was overwritten by a later dry run; `lts_ndc_sector_cells.csv` is built from the
  workbook difference (snapshot after step 5 against the working workbook), and those 225 cells carry rule 6.4.

### Step 7
- `published_totals_comparison.csv`: a cut against BAU is compared with the model BAU minus the scenario of the model's
  single CO2e label; a PAM-level figure (DR-T038, DR-SF-AGR, DR-T040, DR-T042) sits beside the whole sector cut, as the
  model has no label for one PAM. ECU_AGR has no single CO2e label: the sum of its CO2e labels is used. Totals no
  sector model of this job holds (economy-wide, energy and cement) carry no model value. The documents' own reference
  values were read from the archived documents (page numbers as the documents print them, PDF pages for the Dominican
  annexes and PLANMICC; noted per row); none prints a sector BAU or trend for 2030, 2035 or 2050, so the column holds
  base-year values or "not printed".
- Registers: `value_register.csv` of #28 loses the 1,738 rows of scaled values (the RD_IPPU and RD_WASTE cells #28
  wrote through the scaling scripts and the rows of the deleted scaling tables) and gains one row per workbook cell of
  the nine sector models that differs between main and now (10,182 rows; cells equal at the runners' 4-decimal rounding
  are left out). `scenario_difference_register.csv` gains 478 groups (every group this job changed or no register
  covered, among them seven RD_AFOLU groups whose NDC differs from BAU by one rounding unit at the model's own level).
  `published_values_loaded.csv` holds no cap or scaled row and is unchanged.
- Check R1 read a name that is both a technology and a fuel (DWW_DC in ECU_WASTE) as both and looked the key up with a
  fuel the parameter does not have; R1 now reads such a name as the set the parameter has (three lines in
  `gates/standard.py`).

### Records
- Compiles ran in rounds (head; round 1 with steps 2, 5 and the first runner patch; round 2 with the second runner patch
  and step 6; RD_AFOLU three more times). `compile_energy.csv` and `compile_other.csv` hold the latest compile of each
  model, with its round; every model was compiled after its last input or runner change.
- Compiled tables the compiles rewrote with the same values as the head (row order, 0 written as 0.0) and the runner's
  `Blend_Shares_0.pickle` were restored before commit 3.

## Known-limitation candidates

- `stage3_emission_cap.py`, the release of share pins in `stage3_apply.py`, the controller rows `cap_start_year`,
  `cap_from_year`, `cap_target_year` and the six `locked_upper_after_release` rows, and
  `config/scenarios/rules/build_rate_limits.csv`: inputs and code no scenario reads since 30 November 2026.
- Sector models, rule 4 continuation (`dr_scale.py --lts` and its kind): each cell continues on its own line, so rows
  that must balance drift apart after 2035 (RD_AFOLU crop land and sugar cane).
- `Ecuador/ECU_*` sector models: BAU, NDC and LTS are flat after 2035, so a 2050 published level is compared with the
  2035 level of the model.
- `DominicanRepublic/RD_AFOLU`: the model carries labels of other sectors (CO2e_PP, CO2e_TRN, CO2e_WASTE, CO2e_HFC);
  its CO2e_WASTE label decided step 6.
- `Jamaica/JAM_TRANSPORT/B1_Output_Params`: 15 static tables in BAU and LTS that no compile writes.
- `gates/standard.py` R4 and R5 read an absent key as 0 rather than the declared default (R12 reads the default).

## Left unchecked

- The energy chain was not solved: whether the Dominican and Honduran LTS solve with the controller limits after 2035,
  and what X4 reads, is not known.
- The sector solves of models whose files did not change after round 1 were not repeated after the final compile; each
  final data file equals byte for byte (or key by key, for row order) the file that was solved.
- The Guatemala, Costa Rica and Honduras sector jobs running beside this one are not on this branch; R11, R12 and the
  registers will read their tables after their merge.

## Incidents

- A copy of the compiled files into the head folder ran after the round 1 sector compile had rewritten RD_AFOLU; the
  head RD_AFOLU files were compiled again in the scratch worktree of the head and solved again.
- A stop command meant for the head solve queue matched by command-line text and also stopped its own shells; the
  process list afterwards showed both compiles and the other jobs' runs still going; the orphan head RD_AFOLU solve was
  stopped by its id.
- The Excel lock folder was taken for every workbook save and removed after; it was never found held by another job.
- Free disk on C: stayed above 130 GB.
- The contents of the temporary folder could not be deleted by this session (the safety check above); the scratch
  worktree was removed with `git worktree remove`.
