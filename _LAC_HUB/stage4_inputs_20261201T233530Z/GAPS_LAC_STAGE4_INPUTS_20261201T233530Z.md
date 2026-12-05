# GAPS LAC_STAGE4_INPUTS 20261201T233530Z

## Judgement calls

1. Baseline of step 0. The suite at the head was run with the head's own code and tables (a temporary worktree of
   `origin/main`) on the data files this job compiled, so step 0 measures the head exactly while the clone already
   holds the Part A edits. The compile itself ran in the job's clone with the wrapper of the #28 job in check mode
   (glpsol `--check`, no solve), energy and sector models in two background tasks.
2. D1, declared no-limit values. `config/gates/no_limit_values.csv` takes each model's declared defaults from the
   source its B1 runner reads: `B1_Default_Param.xlsx` sheet Default_Values for 22 runners, the
   `default_val_params` of `config_main_files/MOMF_B1_exp_manager.yaml` for the CR_AFOLU and CR_ENERGY runners (their
   workbook is not read for these values: CR_AFOLU's workbook says 999999999 for AnnualEmissionLimit, the yaml and the
   data file 99999). Every limit parameter of `limit_parameters` with its default is one row (`is_default = yes`;
   for a lower-type limit the default 0 is its "no limit"). The Stage 3 value for a limit it leaves open
   (`uncapped_value` 99999 of `stage_controller.csv`, written by `stage3_apply.py` into TotalAnnualMaxCapacity and
   activity upper limits of power plants) is one more row per Stage 3 model and parameter (`is_default = no`). The
   Stage 0 value 9999 is not listed: Stage 0 data files are not read by the suite.
3. D1, absent keys. R4, R5 and R12 read an absent key as the default the data file declares (the runner writes it),
   then as the default of the table, then as 0. The run prints any parameter read as 0 for lack of a declared default
   (`no_default_read_as_0` in the per-model line).
4. D2, names found beyond the brief. The search of the merged registers (every column of every `value_register.csv`
   and the `scenario` column of every `scenario_difference_register.csv`) found one more old name: RD_AFOLU `LTSNZ`,
   165 rows of the align register (retired by the #24 job). Guatemala `LTSOPT` rows (align register) name a scenario
   the Guatemala configuration never held; they are mapped to `retired` with the align job as basis. The three
   LTS-OPT rows of the energy fix register name the scenario only in their derivation text (no model parameter),
   so R1 never reads them; they are in the table for completeness.
5. Step 4.2, the two R1 counts. `r1_unchecked_register_rows` counts a register row once when it is left unchecked
   in whole or in part; `r1_unchecked_scenario_years` counts the scenario-years of readable rows whose compiled
   value is neither the register's before nor its after value. Rows of retired scenarios are a third count
   (`r1_retired_register_rows`). All three are printed and written to `gate_summary.csv` with the count's name in the
   `class` column.
6. Step 4.3. `test_ao_cost_repair_manager.py` received `import sys` and one `sys.path.insert` line (the form
   `test_gates.py` uses); nothing else changed.
7. Step 5, the comparison table. One output row per input row (86). Scenario: the table's own column where it has
   one; otherwise NDC for rows from an NDC document and LTS for the Costa Rica figure 8 levels (scenario 1.5 C,
   2050) and the Guatemala ENDBE rows. The modelled value is the model column of that scenario; the Jamaica
   `reference` row (long-term strategy baseline outlook) keeps the NDC column its origin table compared it with.
   Scope `measure beside sector total` where the origin row says a part of a sector (one measure) is set beside the
   whole sector cut (DR-T038, DR-SF-AGR, DR-T040, DR-T042); `same scope` where a modelled value of the same
   quantity exists; empty where the origin table has no modelled value (33 rows: Ecuador rows of 2070 or of a part of
   a sector, Jamaica economy-wide shares and levels, Guatemala agriculture apart from land use). Units: kt CO2e
   where both sides are yearly tonnes (Guatemala Mt values times 1,000), Mt CO2e for cumulative Guatemala values and
   the Jamaica waste reference, shares in their own unit.
8. Step 7, catalogue group. The OPT and LTSOPT rows carry group `stage4`, not `in_use`: `LT.scenarios()` (group
   `in_use`) is the scenario list of Stages 0 to 3 (`stage0_run.py`, `stage0_collect_outputs.py`,
   `stage2_apply_v2.py`, `stage3_apply.py`, `stage3_results.py`, `stage1_test_v16.py`), which would then try to
   build and solve OPT and LTSOPT as Stage 0 to 3 scenarios from `_0` files that do not exist. `lac_tables.py` is
   outside the write scope of this job.
9. Step 8.4, energy_cap labels. Group `energy_cap` of `config/scenarios/emission_labels.csv` held labels only for the
   Dominican Republic and Honduras. Rows were added for Ecuador, Guatemala and Jamaica (`CO2e_sources`) and Costa
   Rica (`CO2e_DE`, `CO2e_PWR`, `CO2e_TRN`, one limit per label), the labels of group `energy_report` of each country.
10. Step 9, WEO table. The brief names Table 2.32; WEO 2025 has no such table. The fuel price assumptions by
   scenario are Table 2.3 "Wholesale fossil fuel prices by scenario", page 109, which every central build read.
   It was read three times (pdftotext layout, pypdf text, the archived extract of the Ecuador cost job), all equal
   (`weo_readings.csv`).
11. Step 10, dataset. Ember yearly electricity data holds hydro generation and capacity for all six countries for
   every year 2000 to 2024, so one dataset serves all; the EIA international data was not needed.

12. Step 8, OPT power plants. The release follows the Stage 3 release of `stage3_apply.py` for emission cap
   scenarios, from 2025 instead of `cap_start_year`: power plant lower limits go to the Stage 2 FLOOR_LOWER (frozen
   output and committed builds; 0 where the sheet has no value, as in 2025 and 2026 for most plants, whose frozen
   output starts after the boundary year 2026), upper limits to the declared default, and the upper limits of the
   locked plants (biomass, biogas, bagasse, geothermal) are kept as `physical` (frozen output of existing plants),
   as `locked_upper_after_release` says for every country. The brief's list puts "a Stage 0 to 3 limit on a power
   plant's output" under `pin`; the locked upper is read as the frozen output, which the brief lists as physical.
13. Step 8, build rate limits. `build_rate_limits.csv` limits are written by Stage 3 only into released cap scenarios,
   so the BAU FINAL file holds none and OPT, which may differ from BAU only in released pin keys, gets none either.
14. Step 8, JAM_TRANSPORT hydrogen. Group `hydrogen` lists JAM_ENERGY names, and `scenario_rules.py` does not process
   JAM_TRANSPORT, so its hydrogen vehicles hold zero limits from its own BAU rows while HYD_G_PROD there has no limit.
   A first OPT run released those zero limits through the vehicle rule; rule R02b now keeps the hydrogen technologies
   of JAM_TRANSPORT as `physical` (hydrogen out). The OPT files and the gates were rerun after the change.
15. Step 8, LTSOPT placeholders. The placeholder is the block default (no limit), so LTSOPT and OPT solve alike until
   the run writes the limits; a comment line in the data file marks the rows (GMPL accepts it; `glpsol --check` passes).
   JAM_TRANSPORT has no `energy_cap` label (its emissions are not in the Jamaica energy label), so its LTSOPT equals
   its OPT.
16. Step 9, method. The case price of a projected year is the central model value times WEO case over WEO STEPS of the
   row's benchmark. This equals the central build's formula with the same ratio and benchmark year, and keeps the
   corrections written after the build (D4, D6, R3, the kept cells), which the CPS and NZE rows of the country tables
   (`cost_src_*/fuel_prices.csv`, `cost_review_.../proposals_all.csv`) do not hold. The projected years and the
   benchmark of each row come from the country tables; rows outside them follow the row whose path they take (Dominican
   EXTT_CRU and PRO_COA, Ecuador DIST_OPE) or rule R3 from 2026 (Ecuador crude), checked by values against the STEPS
   path (`fuel_case_checks.csv`).
17. Step 10, hydro technologies. The group `hydro_token` also matches hydrogen names (HYD) and a Dominican solar plant
   for hydrogen (PPPVTHYD). The dry factor applies to power plants (group `power_plant_prefix`) with a hydro token, no
   solar or wind token and not in group `hydrogen`, as Stages 1 to 3 read hydro plants. A first run that used the token
   alone was replaced before any check.
18. Step 11, the suite. `--stage4` compares each Stage 4 file with the file it starts from (R5) using rows of this job's
   `scenario_difference_register.csv` written from the Stage 4 rules (988 rows), and reads the A2 tables of the scenario
   it starts from (R7). JAM_TRANSPORT is read at `final` from its compiled files when `--stage4` is given; this adds
   47 WARN at `final` (counts that moved).
19. Commits. Part A (suite code, its tables and tests), step 5 (the comparison table and its script), Part B (Stage 4
   rule, tables, tests and workflow notes), then the job folder. The `--stage4` option of `gates/run.py` went into the
   Part A commit with the rest of the suite code. The draft pull request was opened before the job folder commit so
   the REPORT names it. Commit messages carry no attribution line, as the brief asks.

## Known-limitation candidates

- `stage4_apply.py`, OPT: four Costa Rica plants that Stage 3 caps at 0 (PP_WNDOFS, PP_WND_OF_H2, PP_WND_US_H2,
  PP_SPV_US_H2) have no capital, fixed or variable cost; released in OPT they are free electricity sources
  (`opt_cost_completeness.csv`, R8 in OPT and LTSOPT).
- `config/scenarios/rules/build_rate_limits.csv`: not applied in OPT (item 13), so OPT has no limit on yearly builds of
  released plants.
- `inputs/scenarios/dry_hydro_factors.csv`: the Ecuador low (2016) reflects a commissioning year with end-of-year
  capacity, and Jamaica's capacity has two decimals in Ember; a mid-year capacity or a longer record would change both.
- `Jamaica/JAM_TRANSPORT`: no fuel price of the central build (its own A-O values, not the WEO path), so the fuel cases
  do not change it; hydrogen limits come from its own BAU rows, not from the hydrogen rule.
- `_LAC_HUB/sectors_dr_20261129T231051Z/scripts/dr_register.py`: still holds the skip of pairs both at or above 99,999
  (D3); it drops nothing on this tree, and the suite now sees such pairs.
- `config/scenarios/technology_types.csv`, group `hydro_token`: the token HYD also matches hydrogen names; code that
  reads the group without the power plant prefix (as Stage 1 and 2 do) can count hydrogen technologies as hydro.
- `config/gates/no_limit_values.csv`: CR_AFOLU's `B1_Default_Param.xlsx` declares AnnualEmissionLimit 999999999 while
  its runner writes the yaml value 99999; the workbook is not read by that runner.

## Left unchecked

- Nothing was solved: whether OPT, LTSOPT and the cases are feasible and what they cost is for LAC_RUN. The static checks
  (S, B, P) found nothing.
- The LTS-OPT limit function was run on a synthetic GLPK output only, as the brief asks.
- The cases were written for BAU, NDC and LTS; `stage4_apply.py case` also takes OPT and LTSOPT, which this job did not
  write (the run order belongs to LAC_RUN).
- The suite's `results` point was not run.

## Files Luis must download

None. The WEO 2025 report was already in the sources archive (copy of the Ecuador cost job, SHA-256 in
`sources.csv`). The Ember file (`ember_release_generation_yearly_global.csv`, 16.1 MB, SHA-256 in `sources.csv`) is in
`downloads` of the job's temporary folder, to be archived.

## Incidents

- The OPT files of five countries were written again (twice, with the same values) while their first `glpsol --check`
  run was going on; the run reported all ten files translated, and the OPT and LTSOPT gates were run after the last
  write. The Jamaica OPT and LTSOPT files were checked after their last write.
- The first suite run after Part A gave 10 R11 FAIL on description cells written by this job (file names in the text);
  they were reworded before any commit.
- The first dry hydro files used the hydro token alone and touched hydrogen technologies; they were rewritten before
  any check (judgement call 17).
- The summary script first counted three Jamaica check lines as not translated because the saved output line was cut
  before the word; their return codes were 0 and the problem sizes were printed; the script reads the return code
  and the row count now.
- Cleanup: the temporary worktree of the head was removed with `git worktree remove`; every file of the temporary
  folder except `downloads` was deleted. The compiled, FINAL and Stage 4 data files stay in the job's clone under the
  ignored `Executables` folders.
- `date -u` and the file times of the session disagreed by the local offset; PROGRESS holds no times.
