# CHANGES LAC_SECTORS_JAM 20261129T231102Z

Jamaica sector scenarios (JAM_AFOLU, JAM_WASTE) on the published NDC 3.0 and long-term strategy, with history the same in every scenario. The energy models and `OSeMOSYS_Model.txt` are unchanged.

## Model files

- `Jamaica/JAM_AFOLU/B1_Scenario_Config.xlsx`: NDC rows of the dense forest and mangrove demands carry the published NDC measures (JAM-T036, JAM-T039, JAM-T040), with their activity bands scaled to match. LTS rows equal NDC through 2035; after 2035 they add the long-term strategy's mangrove, afforestation and cropland agroforestry measures (JAM-T096, JAM-T097, JAM-T100) and keep the model's own agriculture path. Six history cells of LU_SET and LU_OTL take the BAU value; one cell repaired for Excel save precision.
- `Jamaica/JAM_WASTE/B1_Scenario_Config.xlsx`: new NDC scenario (Scenarios sheet) with a copy of the six BAU rows of the Waste sheet, so NDC equals BAU (NDC 3.0 holds no waste measure). LTS rows take BAU values through 2035; the LTS waste demand row, a constant 2.56 percent above BAU in every year, is switched off.
- `Jamaica/JAM_AFOLU/B1_Base_Scenarios_Adj_Parallel.py`, `Jamaica/JAM_WASTE/B1_Base_Scenarios_Adj_Parallel.py`: history rule before the output step; every non-base value of a year up to `history_end_year` (stage controller) takes the base value of the same key. Needed because the runner rounds scenario rows to 4 decimals.
- `Jamaica/JAM_WASTE/A2_Compiler.py`: also writes `A2_Output_Params/NDC`, as the JAM_AFOLU compiler does.
- `Jamaica/JAM_WASTE/A2_Output_Params/NDC/*.csv`: new; 19 files written by the A2 compiler and 11 header-only files copied from the LTS folder.
- `Jamaica/JAM_AFOLU/B1_Output_Params/{NDC,LTS}/*.csv`, `Jamaica/JAM_WASTE/B1_Output_Params/{NDC,LTS}/*.csv`: recompiled inputs. BAU files are unchanged; every other difference from main is listed and explained in `compile_diff.csv`.
- `Jamaica/JAM_AFOLU/SelectedResults.csv`, `Jamaica/JAM_WASTE/SelectedResults.csv`: written by the runners after the solves of this job (summary of the last scenario solved).
- `Jamaica/JAM_WASTE/Blend_Shares_0.pickle`: written by the runner; now lists the NDC scenario (empty blend shares, as for BAU and LTS).

## Inputs

- `inputs/scenarios/sector_scaling_jam.csv`: new; one row per sector model, sector, scenario and target year with the factor or the loaded measure, the published and solved value, the gap, and the ASSUMPTION sentence of every kept model measure.

## Job folder `_LAC_HUB/sectors_jam_20261129T231102Z/`

- `BRIEF_LAC_SECTORS_JAM.md`, `PROGRESS.md`: the brief and the step log.
- `REPORT_...`, `GAPS_...`, `CHANGES_...`: the three outputs.
- `sources.csv`, `manual_downloads.csv`: the two documents used, with SHA-256 and local copy (downloads are gitignored); no manual download.
- `sector_targets.csv`, `third_readings.csv`, `measures.csv`: every Jamaica sector value of the #13 table and of the documents, how each maps to the models, the three readings of values the table lacks, and the measures loaded with their derivation.
- `sector_baseline.csv`, `emissions_baseline.csv`, `emissions_after.csv`, `solve_status.csv`: status, objective and CO2e emissions before and after.
- `sector_targets_check.csv`: published values against the solved models.
- `history_identity.csv`, `lts_ndc_check.csv`, `compile_diff.csv`, `compile_diff_unexplained.csv`, `names_left.csv`, `gate_counts.csv`: gates of step 8.
- `scaling_cells.csv`, `cost_cells.csv`: every workbook cell changed for a measure or for LTS equals NDC; no cost cell met rule 6.
- `scenario_difference_register.csv`: the LAC_ALIGN register unchanged plus 124 rows for the policy measures of the two Jamaica sector models.
- `work/`: cell logs of the workbook edits (history, structure, precision, duplicates).
- `scripts/`: the job scripts (`edit_workbooks.py`, `fix_precision.py`, `round_cells.py`, `register_jam.py`, `compile_diff_jam.py`, `targets_tables.py`, `scaling_tables.py`, `emissions_jam.py`, `scen_diff_jam.py`, `jamlib.py`) and the copied scripts of the gates and LAC_ALIGN jobs; `machine.json` stays out of git.
