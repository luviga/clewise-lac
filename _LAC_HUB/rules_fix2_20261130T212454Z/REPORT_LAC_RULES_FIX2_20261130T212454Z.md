# REPORT LAC_RULES_FIX2 (stamp 20261130T212454Z)

Pull request #28 (draft), branch `job/rules-fix`, new commits on top of the head that #28 had on 30 November. This job
applies the four rules Luis set on 30 November 2026 and the three record fixes. The energy chain was compiled and
checked with `glpsol --check` only; nothing of it was solved. The nine sector models were solved: 27 of 27 runs are
OPTIMAL. The check suite reports 0 FAIL at `b1` and at `final` for the sixteen models, with the new checks R12 and X4
in place. GAPS lists every judgement call and incident; CHANGES lists the files.

## Gates

| Gate | Result |
|---|---|
| Suite at `b1`, sixteen models | head: 8 FAIL (all R12), 4,447 WARN; now: 0 FAIL, 4,349 WARN |
| Suite at `final`, energy chain | head: 8 FAIL (all R12), 970 WARN; now: 0 FAIL, 970 WARN |
| R11 wording (whole repository) | 0 FAIL at both points |
| R12 LTS equals NDC through 2035 | head 8 groups (the 88 keys of the brief); now 0 at `b1` and at `final` |
| P2 emission limits | no row to test: no FINAL file holds an AnnualEmissionLimit below the no-limit value |
| Every data file translates | 48 compiled files (`compile_energy.csv`, `compile_other.csv`) and 18 FINAL files (`compile_final.csv`) |
| Compile comparison with the head (`compile_diff.csv`) | 10,907 keys, each tied to step 1, 2, 5 or 6; `compile_diff_unexplained.csv` empty; BAU unchanged in every model; Ecuador, Guatemala and Jamaica energy and JAM_TRANSPORT unchanged; Costa Rica changes only in the two classes |
| History identical (`history_identity.csv`) | 0 keys up to 2024 (FINAL files of the energy chain, compiled files of the others) |
| LTS equal to NDC through 2035 (`lts_ndc_check.csv`) | 0 keys in the sixteen models |
| Sector solves (`solve_status.csv`) | 27 of 27 OPTIMAL; EmissionsPenalty 0 everywhere; capital, fixed and variable costs identical in BAU, NDC and LTS of every sector model |
| Published measures (`sector_measures_check.csv`) | 79 rows, every compiled value equal to the published value within 0.1 percent |
| Rule N2 in the sector models (`lts_ndc_emissions_check.csv`) | 48 label-years above NDC after step 5, 0 after step 6 |
| No factor left | the three scaling tables are deleted; no tracked file of the nine models or of `inputs/` holds a factor |
| Tests | test_gates.py 41 pass (2 new), test_ao_safe_save.py 5 pass, test_ao_cost_repair_manager.py 4 pass |
| `git diff --check` (CR at end of line allowed), files above 50 MB, em dashes in written lines, attribution lines | clean, none, none, none |

Remaining WARN groups: at `b1` S6 2,394 (unit and factor notes), S3 740 (dead-end fuels), R7 592 (untraced limit
values of the sector models), R4 470 (history of the `_0` files, equalised before Stage 3; 0 at `final`), R8 157 (free
unlimited sources); at `final` S6 510, S3 387, R8 73. `gate_counts.csv` holds the counts by point, check, class and
model, head and now.

## Step 1. Restriction type by period (rule N4)

The five runners (CR, RD, GUA, HON, JAM_TRANSPORT) now compile an LTS Tech_Adoption row with the restriction type of
the NDC row of the same `Tech_Set` for every year up to `lts_equals_ndc_until` (read through `lac_tables`) and with
its own type after it. A limit that the type of a year does not write keeps the value it has without the row: the
technology's earlier row, or the runner's own rule for a technology with no maximum (the row is taken out before that
rule and put back after it), or the default the data file declares for the parameter. The Costa Rica runner did not
stop on the two rows. Lines added in each runner (line of the working file, lines added): Costa Rica 20, 2490, 3442
(+23), 3624 (+18), 3936 (+10), 3997 (+13); Dominican Republic 21, 2478, 3536 (+23), 3697 (+18), 3911 (+10), 3965
(+13); Guatemala 12, 2277, 2968 (+23), 3130 (+18), 3461 (+10), 3515 (+13); Honduras 13, 2383, 3104 (+23), 3270 (+18),
3606 (+10), 3660 (+13); JAM_TRANSPORT 12, 2445, 3250 (+23), 3413 (+18), 3763 (+10), 3817 (+13). Guatemala, Honduras
and JAM_TRANSPORT compile to the same tables as at the head.

#### Step 1: maximum capacity of the eight classes (FINAL files, GW)

| Model | Class | NDC 2030 / 2035 / 2040 (head = now) | LTS head 2030 / 2035 / 2040 | LTS now 2030 / 2035 / 2040 |
|---|---|---|---|---|
| CR_ENERGY | TRNSUVDSL | 2.7664 / 3.1508 / 3.5885 | none / none / none | 2.7664 / 3.1508 / none |
| CR_ENERGY | TRNTAXDSL | 0.2342 / 0.2380 / 0.2420 | none / none / none | 0.2342 / 0.2380 / none |
| RD_ENERGY | TRAUTELE | none / none / none | 1.0445 / 2.2176 / 4.3645 | none / none / 4.3645 |
| RD_ENERGY | TRSUVELE | none / none / none | 0.4891 / 1.0951 / 2.1997 | none / none / 2.1997 |
| RD_ENERGY | TRMOTELE | none / none / none | 3.8068 / 8.2883 / 13.5088 | none / none / 13.5088 |
| RD_ENERGY | TRBPUELE | none / none / none | 0.0320 / 0.0716 / 0.1830 | none / none / 0.1830 |
| RD_ENERGY | TRMBSELE | none / none / none | 0.6123 / 1.3709 / 3.5050 | none / none / 3.5050 |
| RD_ENERGY | TRYLFELE | none / none / none | 0.5924 / 1.3264 / 2.1801 | none / none / 2.1801 |

"none" is the runner's no-limit value or the declared default (no maximum).


Every activity limit of the eight classes is unchanged. Check R12 (new, FAIL) in `gates/standard.py` replaces the
script `lts_ndc_keys.py`; it has two cases in `test_gates.py` and rows in `config/gates/checks.csv` and
`FEASIBILITY_PROTOCOL.md`.

## Step 2. Energy emission caps removed (rule N3)

The two rows of lever `energy_emission_reduction_vs_bau` (Dominican Republic 0.56, Honduras 0.40) left
`inputs/scenarios/scenario_values.csv`; `stage3_emission_cap.py --no-solve` wrote `_STAGE3_RESULTS/EMISSION_CAPS.csv`
with its header only, and no test or check fails on it. With no capped scenario, Stage 3 releases no share pin: the
Dominican and Honduran LTS FINAL files hold the controller's lower and upper limit for every one of the 585 plant-years
from 2036 to 2050 (`released_plants_check.csv`, 0 not as the controller), no AnnualEmissionLimit and no build limit.
The cap code, the controller rows and `build_rate_limits.csv` stay and reach no scenario (GAPS, known-limitation
candidates).

#### Step 2: keys that left the LTS FINAL files of the released scenarios

| Model | Parameter | Keys changed |
|---|---|---|
| HON_ENERGY | AnnualEmissionLimit | 15 |
| HON_ENERGY | TotalAnnualMaxCapacityInvestment | 210 |
| HON_ENERGY | TotalTechnologyAnnualActivityLowerLimit | 120 |
| HON_ENERGY | TotalTechnologyAnnualActivityUpperLimit | 195 |
| RD_ENERGY | AnnualEmissionLimit | 15 |
| RD_ENERGY | TotalAnnualMaxCapacityInvestment | 330 |
| RD_ENERGY | TotalTechnologyAnnualActivityLowerLimit | 210 |
| RD_ENERGY | TotalTechnologyAnnualActivityUpperLimit | 300 |

Example plants (PJ; head = released LTS with the cap, now = controller limits):

| Country | Plant | Year | Lower head | Lower now (controller) | Upper head | Upper now |
|---|---|---|---|---|---|---|
| DominicanRepublic | PPADSL | 2040 | 0.0000 | 2.3326 | none | 2.4492 |
| DominicanRepublic | PPADSL | 2050 | 0.0000 | 3.1115 | none | 3.2671 |
| DominicanRepublic | PPAFOI | 2040 | 0.0000 | 6.2919 | none | 6.6065 |
| DominicanRepublic | PPAFOI | 2050 | 0.0000 | 8.3930 | none | 8.8127 |
| DominicanRepublic | PPANGS | 2040 | 0.0000 | 3.3915 | none | 3.5611 |
| DominicanRepublic | PPANGS | 2050 | 0.0000 | 4.5240 | none | 4.7502 |
| Honduras | PPCOK | 2040 | 0.0000 | 3.2434 | none | 3.4056 |
| Honduras | PPCOK | 2050 | 0.0000 | 4.2027 | none | 4.4128 |
| Honduras | PPFOI | 2040 | 0.0000 | 17.8236 | none | 18.7148 |
| Honduras | PPFOI | 2050 | 0.0000 | 23.0951 | none | 24.2499 |
| Honduras | PPGTDSL | 2040 | 0.0000 | 0.0203 | none | 0.0213 |
| Honduras | PPGTDSL | 2050 | 0.0000 | 0.0263 | none | 0.0276 |



The plants now held are mostly fossil plants whose controller share after 2035 is the NDC pace (for example fuel oil
plants at 8.39 PJ in the Dominican Republic and 23.10 PJ in Honduras in 2050), where the released cap scenario had them
at 0. Whether the LTS energy emissions stay at or below NDC after 2035 is read by check X4 after the next solved run.

## Step 3. Check X4

X4 (results layer, FAIL) reads the results file and emission columns of X1 and X2 and fails when LTS energy emissions
exceed NDC in a year after `lts_equals_ndc_until` by more than `x2_tolerance` of the NDC value. Two cases in
`test_gates.py`. No results file exists for this job, so it reported nothing.

## Step 4. Record defects

`lts_ndc_cells.csv` of #28 now holds the cell-by-cell difference between main and the final workbooks in Tech_Adoption,
Efficiency, Electrical and Mode_Shift of the seven energy-chain models: 738 cells, rows matched by scenario, parameter
and technology, columns by header. The abandoned Costa Rica values are gone; the Costa Rica rows of the two classes show
only their `v_2035` knots. The R5 row of `config/gates/checks.csv` now says "of every dated job folder". JAM_TRANSPORT
NDC tracks 15 tables because the runner writes only its 15 printed parameters into every scenario folder; the other 15
tables of BAU and LTS are static files of the baseline commit that no compile writes (GAPS). Nothing was added.

## Step 5. Every factor back to 1 (rule N1)

| Model | Scenario | Factor at the head | Now | Cells (`unscaled_cells.csv`) |
|---|---|---|---|---|
| RD_AFOLU | NDC (and LTS through 2035, the start of its lines) | 0.4947 | 1 | 6,425 |
| RD_IPPU | NDC | 1.0 | 1 | 0 (no scaled cell; the HFC rows are the exact measure) |
| RD_WASTE | NDC | 1.0020 | 1 | 990 |
| ECU_AGR | NDC, LTS | 1.0 | 1 | 0 |
| ECU_IPPU | LTS | 1.149421 | 1 | 641 |
| ECU_USCUSS | LTS | 1.071429 | 1 | 959 |
| ECU_WASTE | LTS | 8.489209 | 1 | 405 |
| JAM_AFOLU | NDC, LTS | 1 (six measures loaded with no factor) | 1 | 0 |
| JAM_WASTE | NDC "0", LTS 1 | NDC equal to BAU: the model held no NDC and NDC 3.0 has no waste measure; kept | same | 0 |

The wave 1 scripts were run again with every factor 1 (`dr_scale2.py`, `rd_measures2.py`, `dr_waste_lts2.py`, renamed
copies that differ only in the lock owner name); the factor 1 values of every rule 1c cell equal the `before` column of
the wave 1 `scaling_cells.csv`. For Ecuador the scaled LTS cells take the value they held before the factor
(`old_lts_value`; every one of the 2,007 cells held the wave 1 value at the head). The published measures stay exact
(`sector_measures_check.csv`).

RD_AFOLU LTS was infeasible at factor 1 (UNDEFINED; P1 from 2042): the rule 4 continuation drew a separate line for the
crop land supply and for each crop drawing on it, and for the sugar cane chain, and the lines stopped balancing. The
rows of these two chains (limits, activity ratios and demands of 15 technologies and 4 fuels) take the NDC values
after 2035, 405 cells; then all three scenarios solve.

## Step 6. LTS never above NDC after 2035 (rule N2)

| Model | Label-years above NDC after step 5 | Action | Cells (`lts_ndc_sector_cells.csv`) | After |
|---|---|---|---|---|
| RD_AFOLU | 3 (CO2e_WASTE, up to 0.026 Mt) | values (6.3, 743 cells), then 1 label-year of 0.0002 Mt left, so equal to NDC (6.4, 339 cells) | 1,082 | 0 |
| RD_IPPU | 15 (CO2e_IPPU; HFC demand rising above the NDC share) | values: demand and activity limits of each refrigerant take NDC | 180 | 0 |
| RD_WASTE | 15 (CO2e_WASTE) | values: the waste routes as one group take NDC | 150 | 0 |
| ECU_AGR | 15 (CO2e_AGF) | 6.3 found no value closer to BAU (the LTS nitrogen factors lie above both BAU and NDC), so equal to NDC (6.4) | 240 | 0 |
| ECU_IPPU, ECU_USCUSS, ECU_WASTE, JAM_AFOLU, JAM_WASTE | 0 | none | 0 | 0 |

#### Solved CO2e emissions by label, head and now (head / now)

| Model | Label | Scenario | 2030 | 2035 | 2040 | 2050 | Unit |
|---|---|---|---|---|---|---|---|
| RD_AFOLU | CO2e_AFOLU | BAU | 1.481 | 2.004 | 2.53 | 3.584 | Mt CO2e |
| RD_AFOLU | CO2e_AFOLU | NDC | -0.5713 / -2.627 | -1.249 / -4.539 | -1.459 / -5.401 | -1.921 / -7.066 | Mt CO2e |
| RD_AFOLU | CO2e_AFOLU | LTS | -0.5713 / -2.627 | -1.249 / -4.539 | -1.954 / -5.401 | -3.279 / -7.066 | Mt CO2e |
| RD_AFOLU | CO2e_AP | BAU | 1.818 | 1.818 | 1.818 | 1.818 | Mt CO2e |
| RD_AFOLU | CO2e_AP | NDC | 1.818 | 1.818 | 1.818 | 1.818 | Mt CO2e |
| RD_AFOLU | CO2e_AP | LTS | 1.818 | 1.818 | 1.818 | 1.818 | Mt CO2e |
| RD_AFOLU | CO2e_DE | BAU | 12.59 | 14.07 | 15.42 | 17.54 | Mt CO2e |
| RD_AFOLU | CO2e_DE | NDC | 11.46 | 10.93 | 10.36 | 8.132 | Mt CO2e |
| RD_AFOLU | CO2e_DE | LTS | 11.46 | 10.93 | 10.36 | 8.132 | Mt CO2e |
| RD_AFOLU | CO2e_HFC | BAU | 4.705 | 5.454 | 6.323 | 8.497 | Mt CO2e |
| RD_AFOLU | CO2e_HFC | NDC | 4.705 | 5.454 | 6.323 | 8.497 | Mt CO2e |
| RD_AFOLU | CO2e_HFC | LTS | 4.705 | 5.454 | 6.323 | 8.497 | Mt CO2e |
| RD_AFOLU | CO2e_PIUP | BAU | 4.82 | 5.488 | 6.097 | 7.051 | Mt CO2e |
| RD_AFOLU | CO2e_PIUP | NDC | 4.82 | 5.488 | 6.097 | 7.051 | Mt CO2e |
| RD_AFOLU | CO2e_PIUP | LTS | 4.82 | 5.488 | 6.097 | 7.051 | Mt CO2e |
| RD_AFOLU | CO2e_PP | BAU | 16.95 | 18.7 | 19.29 | 20.47 | Mt CO2e |
| RD_AFOLU | CO2e_PP | NDC | 13.56 | 10.45 | 7.141 | 7.415 | Mt CO2e |
| RD_AFOLU | CO2e_PP | LTS | 13.56 | 10.45 | 7.141 | 7.415 | Mt CO2e |
| RD_AFOLU | CO2e_TRN | BAU | 8.041 | 8.14 | 8.078 | 8.556 | Mt CO2e |
| RD_AFOLU | CO2e_TRN | NDC | 7.871 | 7.562 | 6.99 | 7.059 | Mt CO2e |
| RD_AFOLU | CO2e_TRN | LTS | 7.871 | 7.562 | 6.99 | 7.059 | Mt CO2e |
| RD_AFOLU | CO2e_WASTE | BAU | 9.18 | 10.16 | 11.02 | 12.34 | Mt CO2e |
| RD_AFOLU | CO2e_WASTE | NDC | 9.18 | 10.16 / 10.18 | 11.02 / 11.04 | 12.34 | Mt CO2e |
| RD_AFOLU | CO2e_WASTE | LTS | 9.18 | 10.16 / 10.18 | 11.02 / 11.04 | 12.34 | Mt CO2e |
| RD_AFOLU | CO2e_sources | BAU | 38.08 | 41.47 | 43.64 | 47.69 | Mt CO2e |
| RD_AFOLU | CO2e_sources | NDC | 32.17 | 26.65 | 20.78 | 19.58 | Mt CO2e |
| RD_AFOLU | CO2e_sources | LTS | 32.17 | 26.65 | 20.78 | 19.58 | Mt CO2e |
| RD_IPPU | CO2e_IPPU | BAU | 6.439 | 7.392 | 8.378 | 10.44 | Mt CO2e |
| RD_IPPU | CO2e_IPPU | NDC | 6.289 | 7.219 | 8.177 | 10.17 | Mt CO2e |
| RD_IPPU | CO2e_IPPU | LTS | 6.289 | 7.219 | 8.181 / 8.177 | 10.2 / 10.17 | Mt CO2e |
| RD_WASTE | CO2e_WASTE | BAU | 6.117 | 6.611 | 7.01 | 7.486 | Mt CO2e |
| RD_WASTE | CO2e_WASTE | NDC | 5.828 / 5.829 | 6.152 / 6.153 | 6.101 / 6.103 | 5.888 / 5.892 | Mt CO2e |
| RD_WASTE | CO2e_WASTE | LTS | 5.828 / 5.829 | 6.152 / 6.153 | 6.348 / 6.103 | 6.444 / 5.892 | Mt CO2e |
| ECU_AGR | CO2e_AGF | LTS | 0 | 0 | 18.82 / 0 | 18.82 / 0 | kt CO2e |
| ECU_AGR | CO2e_AGR_DIR | BAU | 2116 | 2463 | 2463 | 2463 | kt CO2e |
| ECU_AGR | CO2e_AGR_DIR | NDC | 1904 | 1601 | 1601 | 1601 | kt CO2e |
| ECU_AGR | CO2e_AGR_DIR | LTS | 1904 | 1601 | 1601 | 1601 | kt CO2e |
| ECU_AGR | CO2e_AGR_IND | BAU | 1030 | 1199 | 1199 | 1199 | kt CO2e |
| ECU_AGR | CO2e_AGR_IND | NDC | 927.1 | 959.3 | 959.3 | 959.3 | kt CO2e |
| ECU_AGR | CO2e_AGR_IND | LTS | 927.1 | 959.3 | 959.3 | 959.3 | kt CO2e |
| ECU_AGR | CO2e_ARR | BAU | 1530 | 1621 | 1621 | 1621 | kt CO2e |
| ECU_AGR | CO2e_ARR | NDC | 1377 | 1297 | 1297 | 1297 | kt CO2e |
| ECU_AGR | CO2e_ARR | LTS | 1377 | 1297 | 1297 | 1297 | kt CO2e |
| ECU_AGR | CO2e_BIO | BAU | 74.74 | 87.99 | 87.99 | 87.99 | kt CO2e |
| ECU_AGR | CO2e_BIO | NDC | 74.74 | 87.99 | 87.99 | 87.99 | kt CO2e |
| ECU_AGR | CO2e_BIO | LTS | 74.74 | 87.99 | 87.99 | 87.99 | kt CO2e |
| ECU_AGR | CO2e_ENC | BAU | 32.77 | 38.58 | 38.58 | 38.58 | kt CO2e |
| ECU_AGR | CO2e_ENC | NDC | 32.77 | 38.58 | 38.58 | 38.58 | kt CO2e |
| ECU_AGR | CO2e_ENC | LTS | 32.77 | 38.58 | 38.58 | 38.58 | kt CO2e |
| ECU_AGR | CO2e_GAN_FERM | BAU | 1.015e+04 | 1.084e+04 | 1.084e+04 | 1.084e+04 | kt CO2e |
| ECU_AGR | CO2e_GAN_FERM | NDC | 8617 | 7587 | 7587 | 7587 | kt CO2e |
| ECU_AGR | CO2e_GAN_FERM | LTS | 8617 | 7587 | 7587 | 7587 | kt CO2e |
| ECU_AGR | CO2e_GAN_GE | BAU | 364.8 | 384 | 384 | 384 | kt CO2e |
| ECU_AGR | CO2e_GAN_GE | NDC | 319.2 | 288 | 288 | 288 | kt CO2e |
| ECU_AGR | CO2e_GAN_GE | LTS | 319.2 | 288 | 288 | 288 | kt CO2e |
| ECU_AGR | CO2e_GAN_GED | BAU | 262.3 | 276.1 | 276.1 | 276.1 | kt CO2e |
| ECU_AGR | CO2e_GAN_GED | NDC | 262.3 | 276.1 | 276.1 | 276.1 | kt CO2e |
| ECU_AGR | CO2e_GAN_GED | LTS | 262.3 | 276.1 | 276.1 | 276.1 | kt CO2e |
| ECU_AGR | CO2e_GAN_GEI | BAU | 86.39 | 90.94 | 90.94 | 90.94 | kt CO2e |
| ECU_AGR | CO2e_GAN_GEI | NDC | 86.39 | 90.94 | 90.94 | 90.94 | kt CO2e |
| ECU_AGR | CO2e_GAN_GEI | LTS | 86.39 | 90.94 | 90.94 | 90.94 | kt CO2e |
| ECU_AGR | CO2e_URE | BAU | 219.3 | 258.2 | 258.2 | 258.2 | kt CO2e |
| ECU_AGR | CO2e_URE | NDC | 219.3 | 258.2 | 258.2 | 258.2 | kt CO2e |
| ECU_AGR | CO2e_URE | LTS | 219.3 | 258.2 | 258.2 | 258.2 | kt CO2e |
| ECU_IPPU | CO2e_CEM | BAU | 2.796 | 3.33 | 3.841 | 4.864 | Mt CO2e |
| ECU_IPPU | CO2e_CEM | NDC | 2.37 | 2.8 | 3.229 | 4.09 | Mt CO2e |
| ECU_IPPU | CO2e_CEM | LTS | 2.37 | 2.8 | 3.066 / 3.103 | 3.421 / 3.608 | Mt CO2e |
| ECU_IPPU | CO2e_HFC | BAU | 5.369 | 5.426 | 5.483 | 5.6 | Mt CO2e |
| ECU_IPPU | CO2e_HFC | NDC | 4.999 | 4.789 | 4.588 | 4.21 | Mt CO2e |
| ECU_IPPU | CO2e_HFC | LTS | 4.999 | 4.789 | 4.544 / 4.588 | 4.002 / 4.21 | Mt CO2e |
| ECU_IPPU | CO2e_IPPU | BAU | 0.5807 | 0.6455 | 0.717 | 0.8848 | Mt CO2e |
| ECU_IPPU | CO2e_IPPU | NDC | 0.5807 | 0.6455 | 0.7174 | 0.8866 | Mt CO2e |
| ECU_IPPU | CO2e_IPPU | LTS | 0.5807 | 0.6455 | 0.702 / 0.7027 | 0.8243 / 0.8321 | Mt CO2e |
| ECU_USCUSS | CO2e_CUT | BAU | 2.137e+04 | 2.028e+04 | 2.028e+04 | 2.028e+04 | kt CO2e |
| ECU_USCUSS | CO2e_CUT | NDC | 4806 | -6623 | -6623 | -6623 | kt CO2e |
| ECU_USCUSS | CO2e_CUT | LTS | 4806 | -6623 | -7263 / -6623 | -8539 / -6623 | kt CO2e |
| ECU_WASTE | CO2e_WASTE | BAU | 10.55 | 14.53 | 14.53 | 14.53 | Mt CO2e |
| ECU_WASTE | CO2e_WASTE | NDC | 10.44 | 14.21 | 14.21 | 14.21 | Mt CO2e |
| ECU_WASTE | CO2e_WASTE | LTS | 10.44 | 14.21 | 13.42 / 14.21 | 11.83 / 14.21 | Mt CO2e |
| JAM_AFOLU | CO2e | BAU | 2.744 | 2.857 | 2.676 | 2.712 | Mt CO2e |
| JAM_AFOLU | CO2e | NDC | 1.076 | 0.9349 | 0.6656 | 0.381 | Mt CO2e |
| JAM_AFOLU | CO2e | LTS | 1.076 | 0.9349 | 0.4912 | -0.2648 | Mt CO2e |
| JAM_AFOLU | CO2eO | BAU | 2.131 | 2.123 | 2.112 | 2.099 | Mt CO2e |
| JAM_AFOLU | CO2eO | NDC | 2.131 | 2.123 | 2.112 | 2.099 | Mt CO2e |
| JAM_AFOLU | CO2eO | LTS | 2.131 | 2.123 | 2.103 | 2.072 | Mt CO2e |
| JAM_WASTE | CO2e_WASTE | BAU | 1.164 | 1.213 | 1.255 | 1.305 | Mt CO2e |
| JAM_WASTE | CO2e_WASTE | NDC | 1.164 | 1.213 | 1.255 | 1.305 | Mt CO2e |
| JAM_WASTE | CO2e_WASTE | LTS | 1.164 | 1.213 | 1.071 | 0.775 | Mt CO2e |

A single number means head and now are equal. Labels that are 0 in every year shown are left out.


## Published totals against the models (short)

`published_totals_comparison.csv` holds 55 rows (every published total of the three wave 1 tables and year, the
Ecuador waste figure of D4 with its derivation, the Jamaica reference projection). None of the three documents prints
a sector BAU or trend value for 2030, 2035 or 2050: the Dominican NDC builds its BAU gas by gas for the whole country
from 2022, PLANMICC draws its sector trend lines without labels before 2070, and the Jamaica NDC prints only percentage
cuts against 2012 and a BAU on 2020 policies. Main rows:

| Value | Published | Model NDC | Model LTS | Difference (LTS) |
|---|---|---|---|---|
| DR-SF-AFOLU, cut 2030 | 2,039.24 kt | 4,107.98 kt | 4,107.98 kt | +101.5 percent |
| DR-SF-IPPU, cut 2030 | 191.71 kt | 149.50 kt | 149.50 kt | -22.0 percent |
| DR-SF-WASTE, cut 2030 | 289.2 kt | 288.58 kt | 288.58 kt | -0.2 percent |
| ECU-P112 agriculture 2050 | 17,257 kt | 12,484 kt | 12,484 kt | -27.7 percent |
| ECU-P117 land use 2050 | -20,547 kt | -6,623 kt | -6,623 kt | +67.8 percent |
| ECU-P122 IPPU 2050 | 4,245 kt | 4,976 kt | 4,441 kt | +4.6 percent |
| ECU-P127 waste 2050 | 2,785 kt | 14,215 kt | 14,215 kt | +410.4 percent |
| ECU-D4 waste 2050 (derived, no longer a target) | 6,948 kt | 14,215 kt | 14,215 kt | +104.6 percent |
| JAM-LTS-p89 waste reference 2050 | 1,300 kt | 1,305 kt | 775 kt | -40.4 percent |

The Dominican AFOLU cut doubles because the model's own NDC measures now enter at their own level (they were scaled by
0.4947 to meet the published figure). The Ecuador sector models hold their values flat after 2035, in BAU too.

## Decisions for Luis

1. RD_AFOLU: at the model's own level its LTS continuation (NDC pace after 2035) breaks the crop land and sugar cane
   balances, and after the fix its LTS emitted slightly more waste CO2e than NDC; RD_AFOLU now holds LTS equal to NDC
   after 2035 (rule 6.4). A long-term AFOLU path for the Dominican Republic needs a source or a rule.
2. ECU_AGR: the LTS nitrogen factors from the wave 1 LTS (2.2502 for every crop, above BAU and NDC) and an LTS-only
   land factor made LTS emit more than NDC; ECU_AGR holds LTS equal to NDC after 2035.
3. RD_IPPU and RD_WASTE: the NDC pace continued after 2035 gave LTS more HFC and more waste CO2e than NDC; the cells
   closer to BAU now take NDC, so their LTS equals NDC in solved emissions after 2035.
4. Dominican Republic and Honduras LTS after 2035: with no cap, the controller now holds the fossil plants at the NDC
   pace (fuel oil 8.39 PJ and 23.10 PJ in 2050). X4 will say after the next solved run whether LTS energy emissions
   stay at or below NDC; if not, the controller's LTS rows after 2035 need a published measure or a rule.
5. The cap code, its controller rows and `build_rate_limits.csv` reach no scenario; keep or remove them in the Stage 4
   job.
6. Ecuador waste and land use: at factor 1 their LTS equals NDC (14.2 Mt and -6.6 Mt in 2050) against PLANMICC 2.8 Mt
   and -20.5 Mt; the comparison table holds the figures, no input follows them.
