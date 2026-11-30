# CHANGES LAC_SECTORS_DR (stamp 20261129T231051Z)

Dominican Republic sector models (RD_AFOLU, RD_IPPU, RD_WASTE) carry three scenarios, BAU, NDC and LTS, following the
NDC 3.0 (2025) sector figures and measures, with history identical in every scenario, the same cost in every
scenario, and no FAIL of the #20 check suite at the b1 point. Built on #20. Energy models untouched.

## Model folders

`DominicanRepublic/RD_AFOLU/B1_Scenario_Config.xlsx`, `RD_IPPU/B1_Scenario_Config.xlsx`, `RD_WASTE/B1_Scenario_Config.xlsx`
: Sheet Scenarios holds BAU, NDC (the old NDCcond) and LTS. Rows of NDCincond, LTSNZ and the deactivated old LTS
  are removed; every NDC row has an LTS copy. NDC rows are scaled by the factor of each model (rule 1c); LTS rows
  after 2035 continue the 2030 to 2035 NDC line (rule 4). Rule 6: BAU rows added where only a policy scenario held a
  cost; policy cost rows removed where both held different costs. Written through `ao_safe_save.py`.

`DominicanRepublic/RD_*/A2_Compiler*.py`
: Write one policy folder per activated scenario of `B1_Scenario_Config.xlsx` instead of fixed names, and copy the
  header-only templates of `A2_Output_Params/Default` into a policy folder that lacks them.

`DominicanRepublic/RD_*/B1_Base_Scenarios_Adj_Parallel*.py`
: History rule before printing: every policy value up to `history_end_year` (stage controller) takes the BAU value.
  RD_AFOLU also gets the maximum capacity floor (a maximum below the residual capacity is raised to it, decision h).

`DominicanRepublic/RD_*/A2_Output_Params/` and `B1_Output_Params/`
: Recompiled. NDCcond renamed to NDC (git mv); NDCincond and RD_AFOLU LTSNZ removed (git rm); LTS written by the
  compile (RD_AFOLU's old LTS folder is replaced; RD_IPPU and RD_WASTE get a new one).

## Inputs

`inputs/scenarios/sector_scaling_dr.csv`
: New. One row per sector model and target year: the factor of rule 1c, the value matched, the solved and published
  values, the gap and the ASSUMPTION sentence.

## Job folder `_LAC_HUB/sectors_dr_20261129T231051Z/`

: Brief, PROGRESS, REPORT, GAPS, CHANGES; `scripts/` (this job's scripts, and the scripts of the gates and align jobs
  in `scripts/gates` and `scripts/align`); tables of every step (listed in REPORT); `scenario_difference_register.csv`
  (the register the suite reads: LAC_ALIGN's rows unchanged plus the rows of these models).
