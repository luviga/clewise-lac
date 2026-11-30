# CHANGES LAC_SECTORS_HON 20261130T070115Z

File by file, what changed and why. Pull request: #27 (draft).

## Honduras/HON_AFOLU/HON_AFOLU

- `A2_Compiler.py`: writes one `A2_Output_Params/<scenario>` folder per activated policy scenario of
  `B1_Scenario_Config.xlsx` (instead of the fixed NDP and NDC folders), and copies a header-only template of
  `A2_Output_Params/Default` into a policy folder only when the BAU folder holds that table.
- `B1_Base_Scenarios_Adj_Parallel.py`: history rule before the printer: every policy value of a year up to
  `history_end_year` (read through `lac_tables.py`) takes the BAU value of the same key, or the declared default where
  BAU lacks it; a key BAU holds and the policy table lacks is appended with the BAU history and the default after 2024.
  Each value set is logged in `Executables/history_rule_log.csv`.
- `B1_Scenario_Config.xlsx`: NDP removed after its values were read (rule 4a); LTS rows built from the NDC rows; the
  same cost in every scenario (BAU takes the policy cost where it held 0: 60 cells); NDC rows of the agriculture and
  land parts scaled (rule 1c); LTS rows after 2035 on a straight line to the NDP 2050 values (rule 4a); formula cells of
  scaled rows after 2024 written as numbers.
- `A2_Extra_Inputs/A-Xtra_Scenarios.xlsx`: Other_Scenarios NDP to NDC (the compiler no longer reads it).
- `A2_Output_Params/LTS/`, `B1_Output_Params/LTS/`: new compiled inputs of LTS. `A2_Output_Params/NDP/`,
  `B1_Output_Params/NDP/`: removed. `B1_Output_Params/BAU/`, `NDC/`: recompiled.

## Honduras/HON_IPPU

- `A2_Compiler_IPPU.py`, `B1_Base_Scenarios_Adj_Parallel_IPPU.py`: the same two changes as HON_AFOLU.
- `B1_Scenario_Config.xlsx`: NDCcond renamed NDC, NDCincond removed (it equalled NDCcond), LTS rows built; costs
  (rule 6: 185 BAU cells take the policy cost, 50 keys of NDC and LTS take the BAU cost); clinker measure (rule 1a);
  NDC scaled (rule 1c); LTS after 2035 by rule 4b.
- `A2_Extra_Inputs/A-Xtra_Scenarios.xlsx`: Other_Scenarios NDCincond to NDC.
- `A2_Output_Params/` and `B1_Output_Params/`: `NDCcond` moved to `NDC` and recompiled, `NDCincond` removed, `LTS` new.

## Honduras/HON_WASTE

- `A2_Compiler_Waste.py`, `B1_Base_Scenarios_Adj_Parallel_Waste.py`: the same two changes as HON_AFOLU.
- `B1_Scenario_Config.xlsx`: NDCcond renamed NDC, NDCincond removed, LTS rows built; costs (rule 6: 50 BAU cells);
  per capita generation and rate of use of recoverable waste (rule 1a) with the collection chains rebuilt; NDC scaled
  (rule 1c); LTS after 2035 by rule 4b.
- `A2_Extra_Inputs/A-Xtra_Scenarios.xlsx`: Other_Scenarios NDCincond to NDC.
- `A2_Output_Params/` and `B1_Output_Params/`: as HON_IPPU.

## inputs/scenarios/sector_scaling_hon.csv

- New: one row per model, sector, scenario and target year with the factor, the value matched, the solved and
  published values, the gap and the ASSUMPTION sentence where a factor is not set by a published figure.

## _LAC_HUB/sectors_hon_20261130T070115Z

- New job folder: brief, PROGRESS, REPORT, GAPS, CHANGES, the tables of the brief and `scripts/` (job scripts; the
  gates job scripts copied into `scripts/gates/`). Downloads stay out of git.
