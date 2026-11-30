# REPORT LAC_SECTORS_CR_FIX (stamp 20261130T212450Z)

Pull request: #26 (draft), branch `job/sectors-cr`, continued from the head the brief names. Energy models untouched
and never solved. Rules of 30 November 2026: no input is scaled to a published total (N1); the solved LTS never emits
more than the solved NDC after 2035 (N2).

## 1. Outcome

- Every factor is back to 1. Only one was not: CR_IPPU LTS 2050 (3.633859). Its 450 LTS cells of 2036 to 2050 now hold
  the model's own values with the original job's other steps still applied: HFC demand and limits equal the NDC, the
  clinker ratio runs from 0.62 in 2035 to 0.60 in 2050 (was 0.5372 in 2040 and 0.3366 in 2050), and the clinker
  production limit is that ratio times the cement demand, rounded up to 4 decimals.
- `inputs/scenarios/sector_scaling_cr.csv` is deleted; no tracked code outside `_LAC_HUB/` read it.
- Rule N2 holds with no change: in 180 label-years after 2035, no CO2e label has LTS above NDC. CR_IPPU LTS in 2050
  is 2,050.4 kt CO2e against 2,078.0 kt in the NDC.
- Published totals are compared, never targeted (`published_totals_comparison.csv`, section 4).
- All nine solves OPTIMAL; suite at b1 0 FAIL with the head's WARN counts; every compile difference from the head is a
  step 1 cell.

## 2. Factors

| model | NDC 2030 | NDC 2035 | LTS 2050 | at the head | now |
|---|---|---|---|---|---|
| CR_IPPU | 1 | 1 | 3.633859 | scaled LTS after 2035 (450 cells) | 1 everywhere; table deleted |
| CR_AFOLU | 1 | 1 | 1 | no cell scaled | 1 everywhere; table deleted |
| CR_WASTE | 1 | 1 | 1 | no cell scaled | 1 everywhere; table deleted |

A rerun of the original scaling script at factor 1 reproduces every cell of CR_AFOLU and CR_WASTE and of CR_IPPU NDC
(`work/factor1_rerun.csv`). Of the 450 CR_IPPU cells (`unscaled_cells.csv`), 405 equal the `before` column of
`scaling_cells_head.csv`; the 45 clinker cells follow rule 4a, which the original job also wrote (GAPS item 3). The
published clinker measure (0.66 in 2030, 0.62 in 2035) is untouched in NDC and in LTS through 2035 (74 cells).

## 3. Solved emissions (kt CO2e), head and now

| model | label | year | BAU head | BAU now | NDC head | NDC now | LTS head | LTS now |
|---|---|---|---|---|---|---|---|---|
| CR_AFOLU | CO2E_ACCIONES | 2030 |  |  | 0.0 | 0.0 | 0.0 | 0.0 |
| CR_AFOLU | CO2E_ACCIONES | 2035 |  |  | 0.0 | 0.0 | 0.0 | 0.0 |
| CR_AFOLU | CO2E_ACCIONES | 2040 |  |  | 0.0 | 0.0 | 0.0 | 0.0 |
| CR_AFOLU | CO2E_ACCIONES | 2050 |  |  | 0.0 | 0.0 | 0.0 | 0.0 |
| CR_AFOLU | CO2E_ENCALADO_AFOLU | 2030 | 65.6 | 65.6 | 58.2 | 58.2 | 58.2 | 58.2 |
| CR_AFOLU | CO2E_ENCALADO_AFOLU | 2035 | 66.1 | 66.1 | 57.5 | 57.5 | 57.5 | 57.5 |
| CR_AFOLU | CO2E_ENCALADO_AFOLU | 2040 | 66.7 | 66.7 | 59.2 | 59.2 | 59.2 | 59.2 |
| CR_AFOLU | CO2E_ENCALADO_AFOLU | 2050 | 67.9 | 67.9 | 61.3 | 61.3 | 61.3 | 61.3 |
| CR_AFOLU | CO2E_FERMEN_AFOLU | 2030 | 2,468.1 | 2,468.1 | 2,344.7 | 2,344.7 | 2,344.7 | 2,344.7 |
| CR_AFOLU | CO2E_FERMEN_AFOLU | 2035 | 2,554.1 | 2,554.1 | 2,298.7 | 2,298.7 | 2,298.7 | 2,298.7 |
| CR_AFOLU | CO2E_FERMEN_AFOLU | 2040 | 2,560.6 | 2,560.6 | 2,176.5 | 2,176.5 | 2,133.8 | 2,133.8 |
| CR_AFOLU | CO2E_FERMEN_AFOLU | 2050 | 2,662.6 | 2,662.6 | 1,997.0 | 1,997.0 | 1,863.8 | 1,863.8 |
| CR_AFOLU | CO2E_FERTI_DIR_AFOLU | 2030 | 525.8 | 525.8 | 483.9 | 483.9 | 483.9 | 483.9 |
| CR_AFOLU | CO2E_FERTI_DIR_AFOLU | 2035 | 540.4 | 540.4 | 487.8 | 487.8 | 487.8 | 487.8 |
| CR_AFOLU | CO2E_FERTI_DIR_AFOLU | 2040 | 545.5 | 545.5 | 484.2 | 484.2 | 474.8 | 474.8 |
| CR_AFOLU | CO2E_FERTI_DIR_AFOLU | 2050 | 564.9 | 564.9 | 484.9 | 484.9 | 455.7 | 455.7 |
| CR_AFOLU | CO2E_FERTI_IND_AFOLU | 2030 | 130.8 | 130.8 | 115.6 | 115.6 | 115.6 | 115.6 |
| CR_AFOLU | CO2E_FERTI_IND_AFOLU | 2035 | 133.7 | 133.7 | 112.7 | 112.7 | 112.7 | 112.7 |
| CR_AFOLU | CO2E_FERTI_IND_AFOLU | 2040 | 136.4 | 136.4 | 111.4 | 111.4 | 107.6 | 107.6 |
| CR_AFOLU | CO2E_FERTI_IND_AFOLU | 2050 | 141.6 | 141.6 | 107.8 | 107.8 | 95.9 | 95.9 |
| CR_AFOLU | CO2E_FORESTALES | 2030 | -1,062.2 | -1,062.2 | -1,064.3 | -1,064.3 | -1,064.3 | -1,064.3 |
| CR_AFOLU | CO2E_FORESTALES | 2035 | -915.2 | -915.2 | -917.2 | -917.2 | -917.2 | -917.2 |
| CR_AFOLU | CO2E_FORESTALES | 2040 | -790.5 | -790.5 | -917.2 | -917.2 | -917.2 | -917.2 |
| CR_AFOLU | CO2E_FORESTALES | 2050 | -588.3 | -588.3 | -917.2 | -917.2 | -917.2 | -917.2 |
| CR_AFOLU | CO2E_GESTION_AFOLU | 2030 | 37.1 | 37.1 | 35.6 | 35.6 | 35.6 | 35.6 |
| CR_AFOLU | CO2E_GESTION_AFOLU | 2035 | 38.8 | 38.8 | 35.7 | 35.7 | 35.7 | 35.7 |
| CR_AFOLU | CO2E_GESTION_AFOLU | 2040 | 40.1 | 40.1 | 35.2 | 35.2 | 34.6 | 34.6 |
| CR_AFOLU | CO2E_GESTION_AFOLU | 2050 | 43.5 | 43.5 | 34.8 | 34.8 | 32.6 | 32.6 |
| CR_AFOLU | CO2E_QUEMA_AFOLU | 2030 | 30.9 | 30.9 | 30.6 | 30.6 | 30.6 | 30.6 |
| CR_AFOLU | CO2E_QUEMA_AFOLU | 2035 | 31.3 | 31.3 | 31.0 | 31.0 | 31.0 | 31.0 |
| CR_AFOLU | CO2E_QUEMA_AFOLU | 2040 | 31.5 | 31.5 | 31.4 | 31.4 | 31.4 | 31.4 |
| CR_AFOLU | CO2E_QUEMA_AFOLU | 2050 | 32.1 | 32.1 | 32.5 | 32.5 | 32.5 | 32.5 |
| CR_AFOLU | CO2E_RICE_AFOLU | 2030 | 152.8 | 152.8 | 150.4 | 150.4 | 150.4 | 150.4 |
| CR_AFOLU | CO2E_RICE_AFOLU | 2035 | 155.9 | 155.9 | 146.6 | 146.6 | 146.6 | 146.6 |
| CR_AFOLU | CO2E_RICE_AFOLU | 2040 | 158.9 | 158.9 | 150.7 | 150.7 | 147.8 | 147.8 |
| CR_AFOLU | CO2E_RICE_AFOLU | 2050 | 165.0 | 165.0 | 156.9 | 156.9 | 148.0 | 148.0 |
| CR_AFOLU | CO2E_USO_SUELO_AFOLU | 2030 | -2,482.6 | -2,482.6 | -2,891.5 | -2,891.5 | -2,891.5 | -2,891.5 |
| CR_AFOLU | CO2E_USO_SUELO_AFOLU | 2035 | -2,133.7 | -2,133.7 | -3,090.1 | -3,090.1 | -3,090.1 | -3,090.1 |
| CR_AFOLU | CO2E_USO_SUELO_AFOLU | 2040 | -1,495.5 | -1,495.5 | -3,217.4 | -3,217.4 | -3,217.4 | -3,217.4 |
| CR_AFOLU | CO2E_USO_SUELO_AFOLU | 2050 | 531.1 | 531.1 | -3,351.0 | -3,351.0 | -3,351.0 | -3,351.0 |
| CR_IPPU | CO2e_IPPU | 2030 | 2,326.3 | 2,326.3 | 2,157.9 | 2,157.9 | 2,157.9 | 2,157.9 |
| CR_IPPU | CO2e_IPPU | 2035 | 2,438.5 | 2,438.5 | 2,053.8 | 2,053.8 | 2,053.8 | 2,053.8 |
| CR_IPPU | CO2e_IPPU | 2040 | 2,517.6 | 2,517.6 | 2,069.6 | 2,069.6 | 1,659.0 | 2,060.4 |
| CR_IPPU | CO2e_IPPU | 2050 | 2,560.1 | 2,560.1 | 2,078.0 | 2,078.0 | 708.1 | 2,050.4 |
| CR_WASTE | CO2e_WASTE | 2030 | 3,200.6 | 3,200.6 | 2,529.0 | 2,529.0 | 2,529.0 | 2,529.0 |
| CR_WASTE | CO2e_WASTE | 2035 | 3,507.2 | 3,507.2 | 2,353.2 | 2,353.2 | 2,353.2 | 2,353.2 |
| CR_WASTE | CO2e_WASTE | 2040 | 3,818.5 | 3,818.5 | 2,258.0 | 2,258.0 | 2,193.9 | 2,193.9 |
| CR_WASTE | CO2e_WASTE | 2050 | 4,414.5 | 4,414.5 | 2,070.6 | 2,070.6 | 1,920.6 | 1,920.6 |

Objectives now: CR_IPPU BAU 190.07, NDC 150.49, LTS 150.49 (was 106.85); CR_WASTE 6,288.46, 7,322.28, 7,433.65;
CR_AFOLU 1,225,126.16, 1,225,342.19, 1,225,342.19 (`solve_status.csv`). Only CR_IPPU LTS changed (15 values, 2036 to
2050). CR_IPPU LTS costs the same as NDC because its HFC rows now equal the NDC rows.

## 4. What step 3 changed

Nothing, in any model. CR_AFOLU (ten CO2E_ labels), CR_IPPU (CO2e_IPPU) and CR_WASTE (CO2e_WASTE) have LTS at or below
NDC in every year from 2036 to 2050 within 1e-6 of |NDC| (`rel_tol`), before and after (`lts_ndc_emissions_check.csv`;
`lts_ndc_cells.csv` is empty).

## 5. Published totals and the models (`published_totals_comparison.csv`)

NDC totals are the sums of the estimated reductions the NDC prints per contribution (Gg CO2e avoided), compared with the
cut against the model BAU; plan values are levels of Table 4 (p.34), compared with the model level. Difference = model
minus published.

| value | year | published (kt CO2e) | model quantity | model BAU | NDC | LTS | difference NDC | difference LTS |
|---|---|---|---|---|---|---|---|---|
| CR-SF-IPPU-2030 (CR_IPPU) | 2030 | 168.0 | cut against BAU | 2,326.3 | 168.3 | 168.3 | 0.3 (+0.2 %) | 0.3 (+0.2 %) |
| CR-SF-IPPU-2035 (CR_IPPU) | 2035 | 385.0 | cut against BAU | 2,438.4 | 384.7 | 384.7 | -0.3 (-0.1 %) | -0.3 (-0.1 %) |
| CR-SF-AFOLU-2030 (CR_AFOLU) | 2030 | 2,331.0 | cut against BAU | -133.7 | 1,919.0 | 1,919.0 | -412.0 (-17.7 %) | -412.0 (-17.7 %) |
| CR-SF-AFOLU-2035 (CR_AFOLU) | 2035 | 3,426.0 | cut against BAU | 471.4 | 2,683.2 | 2,683.2 | -742.9 (-21.7 %) | -742.9 (-21.7 %) |
| CR-SF-WASTE-2030 (CR_WASTE) | 2030 | 748.0 | cut against BAU | 3,200.6 | 671.6 | 671.6 | -76.4 (-10.2 %) | -76.4 (-10.2 %) |
| CR-SF-WASTE-2035 (CR_WASTE) | 2035 | 1,298.0 | cut against BAU | 3,507.2 | 1,154.0 | 1,154.0 | -144.1 (-11.1 %) | -144.1 (-11.1 %) |
| CR-T078 (CR_IPPU) | 2050 | 390.0 | level | 2,560.1 | 2,078.0 | 2,050.4 | 1,688.0 (+432.8 %) | 1,660.4 (+425.8 %) |
| CR-T079 (CR_AFOLU) | 2050 | 1,640.0 | level | 3,677.7 | 2,875.3 | 2,690.0 | 1,235.3 (+75.3 %) | 1,050.0 (+64.0 %) |
| CR-T080 (CR_WASTE) | 2050 | 830.0 | level | 4,414.5 | 2,070.6 | 1,920.6 | 1,240.5 (+149.5 %) | 1,090.6 (+131.4 %) |
| CR-T081 (CR_AFOLU) | 2050 | -5,500.0 | level | -57.2 | -5,642.6 | -5,843.9 | -142.6 (-2.6 %) | -343.9 (-6.2 %) |

The NDC prints no sector value of its scenario without additional measures; it rests on the 1990 to 2021 inventory
(GWP AR5) and the CLEW-CR-3.0 model (p.6, p.34, p.147). Table 4 of the plan prints, per sector, the 2012 inventory, its
base case and its 2 °C and 1.5 °C scenarios for 2050 (IPPU 0,98, 1,41, 0,68, 0,39; agriculture 3,24, 5,90, 2,82, 1,64;
waste 1,86, 2,97, 1,42, 0,83; net forest area -2,05, -3,50, -3,50, -5,50; no unit printed, Figure 8 reads MtCO2eq).
CR-T078 to CR-T081 are its 1.5 °C column. Measures and checks: `sector_targets_check.csv` (clinker measure equal in NDC
and LTS; HFC demand 21.9 percent above its own 2020 to 2022 average in 2030 and 14.5 percent above in 2035, reported
only; sanitation share 38.4 percent in 2035; land labels negative in every year from 2025 to 2035).

## 6. Gates

| gate | result |
|---|---|
| 1. names | only BAU, NDC, LTS (`names_left.csv` empty) |
| 2. history | 0 keys up to 2024 where NDC or LTS differs from BAU (`history_check.csv`) |
| 3. LTS equals NDC through 2035 | 0 keys, every parameter (`lts_ndc_check.csv`) |
| 4. penalties and costs | every EmissionsPenalty 0; capital, fixed and variable cost equal in every scenario (`cost_penalty_check.csv` empty) |
| 5. measures | 74 of 74 measure cells equal (`measure_check.csv`) |
| 6. rule N1 | 450 of 450 unscaled cells compiled as written (`unscaled_check.csv`); no factor table left for the three models |
| 7. rule N2 | 0 label-years with LTS above NDC after 2035 |
| 8. solves | 9 of 9 OPTIMAL (`solve_status.csv`) |
| 9. suite at b1 | 0 FAIL; WARN counts equal to the head (CR_AFOLU P1 87, R7 159, R8 9, S3 93, S6 6; CR_IPPU R8 6, S3 39; CR_WASTE R8 6; `gate_counts.csv`) |
| 10. compile comparison | 450 keys differ from the head, all CR_IPPU LTS step 1 cells; BAU unchanged; `compile_diff_unexplained.csv` empty |
| 11. other | no `OSeMOSYS_Model.txt` in the diff; nothing outside the write scope; tests pass (35, 5, 4); `git diff --check` clean with cr-at-eol; no file above 50 MB; no em dash; wording scan 0 hits (`wording_scan.csv`) |

## 7. Decisions for Luis

1. Table 4 of the plan: CR-T078 to CR-T081 are the 1.5 °C column (total 0,00), not the 2 °C scenario that item 4 of
   the original REPORT names. Both columns are in the comparison table. Which column, if any, should the LTS be read
   against?
2. CR_IPPU LTS adds almost nothing to the NDC after 2035 (2,050.4 against 2,078.0 kt in 2050): the model's own
   long-term rows hold the NDC HFC path and move the clinker ratio only from 0.62 to 0.60. A stronger long-term IPPU
   path would need published measures with values for HFC or clinker after 2035.
3. `inputs/scenarios/sector_scaling_dr.csv`, `sector_scaling_ecu.csv` and `sector_scaling_jam.csv` still hold factors
   other than 1 for the Dominican Republic, Ecuador and Jamaica. Should rule N1 apply to them?
4. `config/gates/models.csv` still lists the old scenario names for CR_AFOLU, CR_IPPU and CR_WASTE (as in the original
   REPORT, item 1).
5. The NDC totals of CR_AFOLU and CR_WASTE stay below the published figures (17.7 and 21.7 percent, 10.2 and 11.1
   percent) with the models' own NDC measures; under rule N1 they are reported only.

## 8. Files of this folder

`BRIEF_LAC_SECTORS_CR_FIX.md`, `PROGRESS.md`, this REPORT, GAPS, CHANGES; `emissions_head.csv`,
`scaling_cells_head.csv`, `unscaled_cells.csv`, `lts_ndc_emissions_check.csv`, `lts_ndc_cells.csv`,
`published_totals_comparison.csv`, `plan_table4_p34.csv`, `published_basis.csv`, `sector_targets_check.csv`,
`emissions_final.csv`, `solve_status.csv`, `gate_counts.csv`, `gates_final/`, `history_check.csv`, `lts_ndc_check.csv`,
`names_left.csv`, `cost_penalty_check.csv`, `measure_check.csv`, `unscaled_check.csv`, `compile_diff.csv`,
`compile_diff_unexplained.csv`, `wording_scan.csv`, `work/` (factor 1 reruns, report tables), `scripts/`.
