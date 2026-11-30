# CHANGES LAC_SECTORS_ECU 20261129T231046Z

Pull request #23. Ecuador sector models ECU_AGR, ECU_IPPU, ECU_USCUSS and ECU_WASTE carry BAU, NDC and LTS only,
history identical in every scenario, the same cost in every scenario, the long-term scenario on the PLANMICC CC 2070
pathway after 2035, and no FAIL of the check suite at the b1 point.

## Commit 1: workbooks, configuration, compiled inputs and solved outputs

- `Ecuador/ECU_IPPU/A2_Compiler_IPPU.py`, `Ecuador/ECU_WASTE/A2_Compiler_Waste.py`: the policy tables go to every
  policy scenario that `B1_Scenario_Config.xlsx` activates (in place of the hard-coded NDCincond and NDCcond), and their
  rows up to the history end year of `config/scenarios/rules/stage_controller.csv` carry the BAU values.
- `Ecuador/ECU_USCUSS/A2_Compiler.py`: the #20 loop over the activated policy scenarios keeps its scope without the
  Other_Scenarios name, and adds the same history rule; a history row BAU lacks takes the declared default of
  `B1_Default_Param.xlsx`.
- `Ecuador/ECU_AGR/A2_Compiler.py`: writes the activated policy scenarios (NDC, LTS) from a compile, with the BAU tables,
  so their values stay those of the tracked copies; it no longer writes `A2_Output_Params/NDCINC`.
- `Ecuador/*/A2_Extra_Inputs/A-Xtra_Scenarios.xlsx` (four models): Other_Scenarios set to NDC (old scenario name).
- `Ecuador/ECU_AGR/A2_Extra_Inputs/A-Xtra_Emissions.xlsx`: Externalities, EXT_REGAIR EmissionsPenalty 1 to 0 (R2).
- `Ecuador/ECU_IPPU/B1_Scenario_Config.xlsx`: NDCcond renamed NDC, NDCincond removed, LTS built from NDC; history cells
  of NDC and LTS set to BAU; BAU rows of HFC import capital costs (rule 6); LTS: PLANMICC IPPU measures from 2036
  (clinker factor 0.60, ceramics and lime emission factors) and the rule 1c scaling towards 4,245 kt in 2050.
- `Ecuador/ECU_WASTE/B1_Scenario_Config.xlsx`: same renaming; history cells; BAU rows of wastewater variable costs;
  LTS scaling after 2035 (factor at the limit of the physical bounds, figure unreachable).
- `Ecuador/ECU_USCUSS/B1_Scenario_Config.xlsx`: NDC takes the NDCCON rows (land-change demands), NDCINC and NDCCON
  removed, LTS built from NDC; history cells; LTS scaling towards -20,547 kt net in 2050.
- `Ecuador/ECU_AGR/B1_Scenario_Config.xlsx`: Emission_Restriction rows of NDCINC and NDCCON (no limit) removed; history
  cells of NDC and LTS set to BAU; LTS cells of 2025 to 2035 set to the NDC values (LTS equals NDC through 2035); no
  other value changed.
- `Ecuador/*/A2_Output_Params/` and `B1_Output_Params/`: NDC and LTS folders from the new compile (IPPU, WASTE renamed
  from NDCcond; USCUSS LTS new); NDCcond, NDCincond, NDCINC and NDCCON folders removed with `git rm`; BAU folders
  changed only by the AGR penalty and the cost rule.
- `Ecuador/*/SelectedResults.csv`: written by the final solves of the B1 runners.

## Commit 2: scaling table and job folder

- `inputs/scenarios/sector_scaling_ecu.csv`: one row per sector model and scenario: factor, value matched, solved and
  published value, gap, ASSUMPTION sentence.
- `_LAC_HUB/sectors_ecu_20261129T231046Z/`: brief, PROGRESS, REPORT, GAPS, CHANGES, the job scripts, and the tables
  of each step (sector_targets, third_readings, sources, history_identity, cost_cells, measure_cells, scaling_cells,
  compile_diff, solve_status, sector_targets_check, names_left, gate_counts, scenario_difference_register).
