# REPORT LAC_SECTORS_DR (stamp 20261129T231051Z)

The scaling results of this report are superseded by `_LAC_HUB/rules_fix2_20261130T212454Z/`: since 30 November 2026 no input is scaled to a published total and no scenario carries an emissions cap.

Pull request: #24 (draft), branch `job/sectors-dr`, from `main` at #20 (start check: tree as the brief names it; main
had not moved when the branch was pushed). Energy models untouched and never solved.

## 1. Outcome

- RD_AFOLU, RD_IPPU and RD_WASTE carry BAU, NDC and LTS only. Every scenario of every model solves OPTIMAL.
- Each model's NDC meets its published NDC 3.0 sector figure within 1 percent: AFOLU 0.65 percent, IPPU 0.005 percent,
  waste 0.06 percent above or below (table in section 4). The loaded measures hold (HFC demand 6.41 percent below
  BAU in 2030 against at least 5; valorisation 14.5 percent in 2035 against at least 7; wetland area with no net loss
  after 2030).
- History (years up to 2024) is identical in every scenario of every model; LTS equals NDC in every value through 2035.
- The same cost in every scenario: 75 RD_AFOLU cells and 100 RD_IPPU cells took the policy cost into BAU; 382 RD_AFOLU
  cells where both held different costs keep the BAU value in both.
- Suite at b1 (`scripts/dr_gates.py`): 0 FAIL in the three models (section 6). The plain command reads the old names
  from `config/gates/models.csv` and reports S7 only (Decisions for Luis, item 1).
- No published Dominican long-term strategy exists (`lts_search.csv`): LTS after 2035 continues the NDC measures at
  their 2030 to 2035 pace. No published economy-wide 2050 figure exists either (the only net-zero 2050 mention in the
  NDC, p.110, is a banking association initiative), so no gap to a 2050 figure can be given.

## 2. Scenarios before and after

| model | before (activated) | after | removed |
|---|---|---|---|
| RD_AFOLU | BAU, NDCcond, NDCincond (and deactivated LTS, LTSNZ with tracked folders) | BAU, NDC, LTS | NDCincond, LTSNZ, old LTS content |
| RD_IPPU | BAU, NDCincond, NDCcond | BAU, NDC, LTS | NDCincond (identical to NDCcond) |
| RD_WASTE | BAU, NDCincond, NDCcond | BAU, NDC, LTS | NDCincond (identical to NDCcond) |

What the removed scenarios held is in GAPS section 4.

## 3. Repairs

- **RD_AFOLU B5.** The maximum capacity of TRAUTELE (2018 to 2027) and TRMOTELE (2018 to 2025) was below the existing
  fleet in every scenario; a floor rule in the RD_AFOLU runner raises it to the residual capacity (ASSUMPTION, decision
  h; 18 cells per scenario, `afolu_repair.csv`). With that change alone RD_AFOLU went from UNDEFINED (infeasible) in all
  three scenarios to OPTIMAL in all three; no other group had to be relaxed.
- **RD_AFOLU R1.** Cause: SmartGrid rows of NDCcond and NDCincond overwrote the VariableCost of AG_RIC, AG_COC and AG_CAF
  with flat values (660, 872.07, 1,139.38) after LAC_ALIGN had replaced the values in `A-O_Parametrization.xlsx`, which
  only BAU reads. Rule 6 (case B) removed those policy cost rows, so the compiled NDC and LTS now hold the register
  values in 2018: AG_RIC 984.13, AG_COC 328.48, AG_CAF 273.79 (checked in `B1_Output_Params/NDC/VariableCost.csv`).

## 4. Published figures and solved values (kt CO2e, single CO2e label of each model)

| value | model, label | published 2030 cut | NDC 2030 cut | LTS 2030 cut | gap | factor |
|---|---|---|---|---|---|---|
| DR-SF-AFOLU = DR-T038 (2,010) + DR-SF-AGR (29.24) | RD_AFOLU, CO2e_AFOLU | 2,039.24 | 2,052.49 | 2,052.49 | +0.65 % | 0.4947 |
| DR-SF-IPPU | RD_IPPU, CO2e_IPPU | 191.71 | 191.70 | 191.70 | -0.005 % | 1 |
| DR-SF-WASTE = DR-T040 (138.55) + DR-T042 (150.65) | RD_WASTE, CO2e_WASTE | 289.2 | 289.38 | 289.38 | +0.06 % | 0.9458 |

Solved emissions (kt CO2e):

| model | year | BAU | NDC | LTS |
|---|---|---|---|---|
| RD_AFOLU | 2024 | 2,854.7 | 2,851.2 | 2,854.7 |
| RD_AFOLU | 2030 | 1,481.2 | -571.3 | -571.3 |
| RD_AFOLU | 2035 | 2,003.9 | -1,248.8 | -1,248.8 |
| RD_AFOLU | 2040 | 2,530.3 | -1,458.8 | -1,953.8 |
| RD_AFOLU | 2050 | 3,583.7 | -1,921.3 | -3,278.6 |
| RD_IPPU | 2030 | 6,439.0 | 6,247.3 | 6,247.3 |
| RD_IPPU | 2035 | 7,392.0 | 7,008.5 | 7,008.5 |
| RD_IPPU | 2050 | 10,440.0 | 10,056.5 | 9,481.1 |
| RD_WASTE | 2030 | 6,117.4 | 5,828.0 | 5,828.0 |
| RD_WASTE | 2035 | 6,610.9 | 5,880.7 | 5,880.7 |
| RD_WASTE | 2050 | 7,486.2 | 5,733.4 | 5,372.6 |

History inputs are identical; the RD_AFOLU NDC solve still reports 3.5 kt less in 2024 than BAU (an equally cheap
solution of the solver, not an input difference; the results point X3 of the suite would show it).

Factor search (`work/secant_RD_WASTE.csv`, `work/secant_RD_AFOLU.csv`): RD_WASTE 2 solves (1.0, then 0.9458);
RD_IPPU none needed (the model's own NDC already gives 191.70); RD_AFOLU 1.0 (cut 4,107.98), a scratch solve at 0.5
(2,061.03), then 0.4947 (2,052.49), 5 solves in all including two failed compiles (GAPS section 7).

Measures (`sector_targets_check.csv`): DR-SM-01 HFC demand 6.41 percent below BAU in 2030 (at least 5); DR-SM-02
valorisation 14.49 percent in 2035, NDC and LTS (at least 7); DR-T037 wetland area 0.0256 Mha, never below its 2030
value after 2030. Seven measures have no lever (GAPS section 3).

## 5. Solve status and objectives (final runs)

| model | BAU | NDC | LTS |
|---|---|---|---|
| RD_AFOLU | OPTIMAL 711,494.2 | OPTIMAL 644,807.9 | OPTIMAL 643,672.5 |
| RD_IPPU | OPTIMAL 214.11 | OPTIMAL 195.55 | OPTIMAL 187.70 |
| RD_WASTE | OPTIMAL 6,216.04 | OPTIMAL 6,730.25 | OPTIMAL 7,135.46 |

Baseline (`sector_baseline.csv`): RD_AFOLU UNDEFINED in all three scenarios, as LAC_ALIGN found; RD_WASTE BAU 6,216.04
and NDCcond 6,759.72 (LAC_ALIGN's step 0, before #19 and #20, had 6,329.86 and 7,126.85); RD_IPPU BAU 0 (no cost in
BAU before rule 6), NDCcond 195.55. RD_IPPU's BAU objective rises to 214.11 because BAU now carries the HFC equipment
cost.

## 6. Gates (`gate_counts.csv`)

| check | baseline (#20 counts) | final |
|---|---|---|
| RD_AFOLU B5 FAIL | 6 | 0 |
| RD_AFOLU R1 FAIL | 6 | 0 |
| RD_AFOLU R4 FAIL | 348 | 0 |
| RD_AFOLU R5 FAIL | 552 | 0 |
| RD_IPPU R5 FAIL | 32 | 0 |
| RD_WASTE R4 FAIL | 2 | 0 |
| RD_WASTE R5 FAIL | 46 | 0 |

The baseline counts equal the #20 counts exactly. Remaining WARN groups (final): R7 UNTRACED values (RD_AFOLU 458,
RD_WASTE 27, RD_IPPU 2: values the runners compute from workbook parameters, and the scaled cells); R8 free unlimited
sources (RD_AFOLU 32, RD_IPPU 6, RD_WASTE 6); S3 fuels produced but not used (RD_AFOLU 55, RD_WASTE 18, RD_IPPU 3); S6
OperationalLife or CapacityToActivityUnit by default (RD_AFOLU 418). All were present at the baseline.

Other gates of step 8: `compile_diff_unexplained.csv` empty (10,242 compiled cells differ from the baseline compile,
each explained in `compile_diff.csv`); `history_identity_check.csv` empty (1,582 values set by the history rule in
`history_identity.csv`); `lts_ndc_check.csv` empty; `names_left.csv` empty; `solve_status.csv` all OPTIMAL. No
`OSeMOSYS_Model.txt` in the diff; changes only in the three model folders, `inputs/scenarios/sector_scaling_dr.csv`
and this folder; the three test files pass (33, 5 and 4 tests); no file above 50 MB; no em dash in the files written.
`git diff --check` reports only the CR at the line end of the CSV files the pipeline writes (CRLF); with
`-c core.whitespace=cr-at-eol` it is clean.

## 7. Decisions for Luis

1. `config/gates/models.csv` still lists `BAU|NDCcond|NDCincond` for RD_AFOLU, RD_IPPU and RD_WASTE (outside this job's
   scope). Change the three `scenarios` cells to `BAU|NDC|LTS`; until then a plain suite run reports S7 (4 rows per
   model) and checks none of the new scenarios.
2. RD_AFOLU factor scope: the factor scales the AFOLU rows only; the model's own energy, transport, waste and IPPU rows
   keep their old NDC values (GAPS item 8). Scaling them too would follow rule 1c literally but tie those sectors to
   the AFOLU figure.
3. The reforestation measure (4,500 km2, PAM 19) has no lever: the NDC books it mainly as Forest Land Remaining Forest
   Land, and the model's forest technology is an area. A removal rate for restored forest would be needed to load it.
4. No figure was unreachable.

## 8. Files of this folder

`sector_baseline.csv`, `emissions_baseline.csv`, `gate_counts.csv`, `gates_base/` and `gates_final/` (suite output),
`sector_targets.csv`, `third_readings.csv`, `sources.csv`, `lts_search.csv`, `history_identity.csv`,
`history_identity_check.csv`, `afolu_repair.csv`, `cost_cells.csv`, `scaling_cells.csv`, `sector_targets_check.csv`,
`solve_status.csv`, `emissions_final.csv`, `lts_ndc_check.csv`, `names_left.csv`, `compile_diff.csv`,
`compile_diff_unexplained.csv`, `scenario_difference_register.csv`, `work/` (intermediate tables), `scripts/`.
