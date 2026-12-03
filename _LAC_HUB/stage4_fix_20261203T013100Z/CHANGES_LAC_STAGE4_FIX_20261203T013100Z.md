# CHANGES LAC_STAGE4_FIX 20261203T013100Z

## Commit 1. Guatemala emission factors

- `Guatemala/GUA_ENERGY/A2_Extra_Inputs/A-Xtra_Emissions.xlsx`, sheet GHGs, label CO2e_sources: C3 DIST_FOI 0.0695568 to 0.0776568, C4 DIST_GSL 0.0631568 to 0.0695568, C6 DIST_LPG 0.0776568 to 0.0631568. The three supply values were the fuel oil, gasoline and LPG factors in rotated order; IPCC 2006 Volume 2 Table 2.2 gives fuel oil highest, gasoline middle, LPG lowest. No other cell changed; the workbook was saved under the Excel lock with `ao_safe_save`.
- `Guatemala/GUA_ENERGY/A2_Output_Params/{BAU,NDC,LTS}/EmissionActivityRatio.csv` and `B1_Output_Params/{BAU,NDC,LTS}/EmissionActivityRatio.csv`: rewritten by the recompile; 99 values change per file (three technologies, 33 years), nothing else.

## Commit 2. OPT rules, the check and tests

- `config/scenarios/opt_limit_classes.csv`: new columns `selection` (pattern or computed) and `computed_set`, a third class `kept`, and five rows ahead of R04 for OPT rules 2, 3, 6a, 6b and 7. Each row's basis names the table and parameter it reads.
- `config/gates/thresholds.csv`: new key `placeholder_cost_at_or_below` = 1, the capital cost read as a placeholder by OPT rule 3 and by R13.
- `config/gates/checks.csv`: new row R13 (no placeholder cost left open in OPT and LTS-OPT).
- `config/scenarios/scenario_catalogue.csv`: the OPT and LTS-OPT descriptions state the seven rules and the rows and tables behind them.
- `stage4_apply.py`: computed rule sets (`computed_sets`, four functions named by `computed_set`, candidates from groups and rules); the `kept` class; rule 2 writes the compiled BAU value, rule 7 the record limit with its two guards (`build_limit_value`); keys a computed rule needs are inserted where the base file has none; `--sets-out` for the computed sets. No technology name or number in code.
- `gates/standard.py`, `gates/run.py`: R13 (`opt_placeholder_cost_open`), called at the final point when Stage 4 files are read; case names taken once each.
- `test_gates.py`: two R13 tests (a plant with a placeholder cost and an open limit fails; a vehicle type without cost that keeps its BAU limits passes).
- `test_stage4.py`: tests of the computed rules on a synthetic file, of the build limit guards, and of the dry hydro limits and fossil release.
- `PIPELINE_WORKFLOW.md`: the Stage 4 table rows (selection, computed sets, kept, threshold, build rate table, three case rows) and the OPT definition with its seven rules; the dry hydro case text.
- `FEASIBILITY_PROTOCOL.md`: R13 in the list of checks.

## Commit 3. Build limits, dry hydro factors and the case rule

- `config/scenarios/rules/build_rate_limits.csv`: from 16 rows (Dominican Republic and Honduras) to 50 rows for all six countries, one window 2000-2024, fossil groups by fuel; Honduras redone (solar 388.0 MW in 2015 in place of 59.9 MW in 2018; wind, biomass and fossil widened to 2000-2024); Dominican solar gains PPPVTHYD.
- `inputs/scenarios/dry_hydro_factors.csv`: factors on mid-year capacity (mean of the year and the year before), 2001-2024: CR 0.7834, DR 0.5535, ECU 0.8415, GUA 0.707, HON 0.6765, JAM 0.5276. The dataset column states the definition.
- `config/scenarios/stage4_cases.csv`: the dry hydro case as three rows: hydro CapacityFactor times the factor; hydro activity lower and upper limits times the factor; fossil activity upper limits released to the declared no-limit value.
- `stage4_apply.py` (dry hydro part, committed with commit 2 since it is one file): `apply_dry_hydro` scales hydro limits after `history_end_year` and rounds them to the Stage 2 limit digits, keeps no-limit values, releases fossil upper limits except the plants of rule 2, and writes the changed cells with `--cells-out`.

## Job folder (commit 4)

- `_LAC_HUB/stage4_fix_20261203T013100Z/`: brief copy, PROGRESS, REPORT, GAPS, this file; `sources.csv`; step tables (`gua_emission_cells.csv`, `step1_gate*.csv`, `flexfuel_years.csv`, `opt_classes.csv`, `opt_sets.csv`, `opt_zero_capacity.csv`, `opt_no_cost.csv`, `opt_transport_structure.csv`, `opt_build_limits.csv`, `opt_cost_completeness.csv`, `open_plants_groups.csv`, `build_rate_headroom.csv`, `build_rate_min_capacity.csv`, `pace_against_pathways.csv`, `dry_hydro_capacity_factors.csv`, `dry_hydro_cells.csv`, `dry_hydro_spot.csv`, `case_gates.csv`, `opt_gates.csv`, `ltsopt_gates.csv`, `compile_diff.csv`, `compile_diff_unexplained.csv`, `compile_energy_GUA_ENERGY.csv`, `baseline_files.csv`, `glpsol_check_*.csv`, `gate_counts.csv`, `scenario_difference_register.csv`); suite results at head and now (`gates_head_*`, `gates_b1`, `gates_final`, without provenance); the job scripts in `scripts/`.
