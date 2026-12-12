# REPORT LAC_STRUCTURE_LAYOUT 20261210T203603Z

## Failed gates first

Gates 1, 2 and 7 of step 7 fail in bytes and pass in values; gate 5 holds one table with two rows that differ from
#32. Each cause was found; none changes a model input or a solved value.

- Bytes (gates 1, 2, 7). The B1 runners build their lists of names with `list(set(...))`, so the order of rows in
  `B1_Output_Params` and of blocks in the `_0` data files follows the hash seed each Python process draws. The
  committed files and the #32 files were written under seeds no one recorded; no compile can give their bytes again.
  `run.py` now gives every step one fixed seed (`config/execution/run_settings.csv` `python_hash_seed`), so later
  runs repeat their own bytes, and `--reference` compares a data file by parameter and key when its bytes differ
  (GAPS choice 20). Gate 1 also lists 17 `SelectedResults.csv` and 2 `Blend_Shares_0.pickle` that the solver and two
  AFOLU runners rewrite at every run (read by nothing; GAPS choice 22) and one RD_AFOLU file that prints 0 for 0.0.
- `rule_a_shares.csv` (gate 5). Key Guatemala, GUA_ENERGY, PPCOA, coal and petcoke, fossil, 2025 and 2026, stage0;
  column `output_potential_pj`; #32 13.9197 and 13.9197, this run 13.8761 and 13.8342. The #32 table was written in
  that job's first pass, before its rule K fix took Guatemala PPCOA out of the rule, and its second pass did not write
  the table again; 13.9197 is the potential at the 2024 factor. The writer here gives the rule as coded. Every other
  cell of the 202 rows is equal.

## Pull request and commits

Draft pull request #33 on `job/layout`, not marked ready, not merged. Commit titles in order:

1. LAC_STRUCTURE_LAYOUT: moves into the OSTRAM layout (git mv only, no content change)
2. LAC_STRUCTURE_LAYOUT: one command (run.py), the clewise package, the folder table, registers and writers in
   tracked places, decided items, tests
3. LAC_STRUCTURE_LAYOUT: README, file map and every path and command of the documents in the new layout
4. LAC_STRUCTURE_LAYOUT: run.py fixes the Python hash seed of every step and compares a reference data file by value
   when its bytes differ
5. run.py writes the scenario difference register before the b1 check, so a clean clone has the tracked rows when R5
   reads them
6. stage4_run.py calls solve.py and stage4_apply.py beside it (they moved into clewise/pipeline)
7. sector_tables.py gives the GLPK output reader a path, as it expects
8. run.py writes run_record.csv before it lists the paper tables missing from results/
9. Published sector totals: the reference projection of the Jamaica waste sector is set beside the base scenario
10. results/: the paper tables, check tables and run record of the proof run from a clean clone
11. the job folder (this commit)

Commits 4 to 9 are the fixes the proof run found (GAPS, incidents).

## The layout as built

Top two levels:

```
run.py, lac_tables.py, README.md, .gitignore
areas/      CostaRica, DominicanRepublic, Ecuador, Guatemala, Honduras, Jamaica (model folders inside unchanged)
clewise/    __init__.py, pipeline/, results/, gates/, workbooks/
config/     compilation/, execution/, gates/, preparation/, results/, scenarios/
inputs/     history/, scenarios/, stage2_corrections/
results/    the paper tables, checks/, stages/ (stage0 to stage3)
tests/      the ten test files, solve/
tools/      17 tool scripts, legacy/
docs/       five moved documents, file-map.md
workspace/  (ignored) logs, timings and solver files of each run
_LAC_HUB/   job records
```

Where each root file went: CHANGES (table of moves) and `moves.csv` (6,583 rows, old path and new path).

## The command

`py -I run.py` runs 19 named steps: compile_energy, compile_models, check_b1, stage0, stage1, stage2, stage3_apply,
stage3_base, stage3_hold, check_final, stage3_policy, stage4_base, stage4_apply, check_final_stage4, stage4_solves,
results, check_results, reproduction, record. Options `--from`, `--to`, `--steps`, `--run-name`, `--reference`,
`--reference-results`; subcommands `test` and `check`. A FAIL at a check point, a failed solve or a failed command
stops the run with the step named; logs and timings go to `workspace/<run>/`.

## Paper tables (`config/results/paper_tables.csv`) and their writers

| Table | Writer |
|---|---|
| results_summary, paper_indicators, technology_activity, build_limit_binding, fuel_balance, capacity_left_out | `clewise/results/results_tables.py` main |
| capacity_use, smoothness, backstop_activity | `results_tables.py` capacity_use_rows, smoothness, backstop_rows |
| results_runs | `results_tables.py` main and `clewise/results/sector_tables.py` sector_runs |
| sector_emissions, published_totals_comparison | `sector_tables.py` sector_emissions, published_totals |
| scenario_difference_register | `clewise/pipeline/stage4_apply.py` write_difference_register |
| pace_limits_by_group, release_factors, opt_build_limits, ltsopt_limits_check | `stage4_apply.py` pace_rows, release_factor_rows, build_limit_rows, ltsopt_check_rows |
| rule_a_shares, capacity_factor_floor, cf_floor_plants | `clewise/pipeline/normal_hydrology.py` rule_a_rows, rule_k_rows |
| checks/b1, final, final_stage4, results gate_summary | `clewise/gates/run.py` main |
| checks/reproduction | `clewise/results/reproduction.py` main |
| run_record | `clewise/results/run_record.py` main |
| stages/stage3/EMISSION_CAPS.csv, stage3_results.xlsx | `stage3_emission_cap.py`, `stage3_results.py` |
| inputs: scenario_values, fuel_prices_cases, published_sector_totals; config solver.csv | inputs |

What the paper drafts added: 91 tables and figures read in six drafts (`paper_tables_from_drafts.csv`), 28 with a
matching table. They added to the list `sector_emissions.csv` and `published_totals_comparison.csv` (JCLP draft
Figures 5 to 7, Tables 2 and 3), `run_record.csv` and `solver.csv` (MOMF MethodsX Table 3), the four gate summaries
(MOMF MethodsX Tables 4 and 5), and the fuel price cases (Data in Brief). Needs no tracked writer gives (GDP series,
sector model costs, base-year inventory, the Data in Brief input tables) are known-limitation candidates in GAPS.

## Proof gates (step 7)

| Gate | Result | Counts |
|---|---|---|
| 1. Git status after the compile | fails in bytes | 65 tracked files: 46 same rows in another order (40 B1_Output_Params, 6 RD_AFOLU A2_Output_Params), 1 prints 0 for 0.0 (33 rows), 17 SelectedResults.csv, 2 Blend_Shares_0.pickle |
| 2. Data files against #32 | fails in bytes, equal in values | 155 of 155: 18 `_0`, 3 JAM_TRANSPORT base, 18 `_S0_0`, 18 FINAL, 98 Stage 4 |
| 3. Checks b1, final, final `--stage4` | pass | 0 FAIL; counts below |
| 4. Solves | pass | 119 energy and transport OPTIMAL, 51 sector OPTIMAL (objectives equal to the sector reference, 51 of 51) |
| 5. Reproduction | 17 of 18 tables equal | rule_a_shares 200 of 202 (above) |
| 6. Results point | pass | 0 FAIL, counts below |
| 7. Git status after the run | fails in bytes for one file | 35 new files under results/; stage outputs: 47 equal bytes, 2 workbooks metadata only, 2 workbooks without the Generated row, STAGE0_LOG without its date line, STAGE0_CHANGES_DETAIL.csv the same 15,379 rows in another order |

## reproduction.csv in summary

| Table | Reference rows | Rows | Equal | Added |
|---|---|---|---|---|
| backstop_activity | 561 | 561 | 561 | 0 |
| build_limit_binding | 1,244 | 1,244 | 1,244 | 0 |
| capacity_factor_floor | 78 | 78 | 78 | 0 |
| capacity_left_out | 51 | 51 | 51 | 0 |
| capacity_use | 2,814 | 2,814 | 2,814 | 0 |
| cf_floor_plants | 80 | 80 | 80 | 0 |
| fuel_balance | 6,446 | 6,446 | 6,446 | 0 |
| ltsopt_limits_check | 198 | 198 | 198 | 0 |
| opt_build_limits | 7,496 | 7,496 | 7,496 | 0 |
| pace_limits_by_group | 50 | 50 | 50 | 0 (column limit_at_head_gw not compared) |
| paper_indicators | 440,560 | 440,560 | 440,560 | 0 |
| release_factors | 20 | 20 | 20 | 0 |
| results_runs | 119 | 170 | 119 | 51 sector runs |
| results_summary | 3,893 | 3,893 | 3,893 | 0 |
| rule_a_shares | 202 | 202 | 200 | 0 (columns before_stage2_share, before_stage2_lower_pj not compared) |
| scenario_difference_register | 13,372 | 20,578 | 13,372 | 7,206 tracked rows |
| smoothness | 675 | 675 | 675 | 0 |
| technology_activity | 66,249 | 66,249 | 66,249 | 0 |

## Check counts beside the reference (`gate_counts.csv`, 99 rows)

| Point | Check | Reference | Now |
|---|---|---|---|
| b1 (LAC_RUN_FIX3) | FAIL | 0 | 0 |
| b1 | R8, S3, S6 WARN | 93, 413, 514 | 93, 413, 514 |
| final (#32) | FAIL | 0 | 0 |
| final | R8, S3, S6, X12 WARN | 73, 383, 510, 2 | 73, 383, 510, 2 |
| final | R7 WARN | 114 | 0 (expected with freshly compiled files) |
| final `--stage4` | FAIL | 0 | 0 |
| final `--stage4` | R8, S3, S6, X12 WARN | 469, 2,338, 2,894, 2 | 469, 2,338, 2,894, 2 |
| final `--stage4` | R7 WARN | 646 | 0 (expected) |
| results | FAIL (X13 now FAIL) | 0 | 0 |
| results | X1, X3, X8, X12 WARN | 619, 16, 2, 18 | 619, 16, 2, 18 |

The other 86 rows (R1 information counts per model) are equal but one: b1 `r1_unchecked_scenario_years` ECU_Energy
10 then, 22 now. The count leaves out cells that the scenario difference register covers. At b1 the register of the
run holds the tracked rows only; the LAC_RUN_FIX3 b1 check read the job registers, which also held rows that later
rules of a run write. The suite at b1 on the same files with the full register of this run gives 10.

## Tests

`py -I run.py test` on the branch head: `test_gates.py` 70, `test_stage4.py` 36 (37 less the removed `normal_shares`
test), `test_solve.py` 7, `test_layout.py` 4 (new), `test_ao_safe_save.py` 5, `test_ao_cost_repair_manager.py` 4,
`stage0_test.py` 10, `stage1_test_v16.py` 13 of 13, `stage2_test_v2.py` 7 hard (soft T9 fails as before),
`stage3_test.py` 11 of 11; every file exits 0. `clewise/gates/models_table.py --check` exits 0.

## Solves by status

| Solves | Count | Status |
|---|---|---|
| Stage 0 (`_S0_0`) | 18 | OPTIMAL |
| Stage 3 FINAL | 18 | OPTIMAL |
| JAM_TRANSPORT base | 3 | OPTIMAL |
| Stage 4 (OPT 7, LTSOPT 7, cases 84) | 98 | OPTIMAL |
| B1 runners, energy and transport | 21 | OPTIMAL |
| B1 runners, sector models | 51 | OPTIMAL |

`run_record.csv`: solves through `solve.py` 137 OPTIMAL, B1 runner solves 72 OPTIMAL. The three JAM_TRANSPORT base
solves of the attempt that stopped (incident 3) never ran; `stage4_run.py` logged them from old outputs.

## New tables and hand checks

- `published_totals_comparison.csv`, 77 rows: 22 energy rows (published emission levels reported after the solve) and
  55 sector rows. Energy rows ECU-T020, HON-T008 and JAM-T018: the model value equals the `energy_emissions` indicator
  of `paper_indicators.csv` for the same model, scenario and year, the published value equals the newest published
  values register, the difference is model minus published. Sector rows: 54 of 55 equal the model values of the
  LAC_RULES_FIX2 comparison in the scenario of the row (DR-T038 and DR-SF-AGR read by hand); JAM-LTS-p89, a reference
  projection, is now set beside the base scenario (GAPS choice 23).
- `sector_emissions.csv`, 6,144 rows (every label of the 17 sector models, three scenarios, every year, in the model
  unit). Against the job tables: LAC_RULES_FIX2 `sector_emissions_head_now` (now) 348 of 348 equal; SECTORS_GUA_FIX
  198 of 198; SECTORS_HON_FIX 1,452 of 1,452; SECTORS_CR_FIX 1,105 of 1,155, the 50 others being CO2E_ACCIONES of
  CR_AFOLU NDC and LTS, where that job's table kept the second of two runner rows (0) and this table the first, which
  holds the solved value (GAPS choice 24); SECTORS_DR 138 of 297 and SECTORS_ECU 1,276 of 1,350, the others being
  rows LAC_RULES_FIX changed after those jobs (LAC_RULES_FIX2 now equals this table). Script:
  `scripts/hand_check_sector_emissions.py`.

## Seconds per step of the proof run (from the workspace; not tracked anywhere else)

| Step | Seconds |
|---|---|
| compile_energy | 1,484 |
| compile_models | 4,057 |
| check_b1 | 14 |
| stage0 | 1,320 |
| stage1 | 59 |
| stage2 | 63 |
| stage3_apply | 100 |
| stage3_base | 394 |
| stage3_hold | 77 |
| check_final | 58 |
| stage3_policy | 1,007 |
| stage4_base | 66 |
| stage4_apply | 1,138 |
| check_final_stage4 | 102 |
| stage4_solves | 5,625 |
| results | 547 |
| check_results | 5 |
| reproduction | 9 |
| record | 1 |

Completed steps 4.5 hours; with the attempts that stopped (incidents 2 to 6), 5.3 hours.
