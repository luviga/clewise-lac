# REPORT LAC_RUN_FIX 20261207T045249Z

Pull request luviga/clewise-lac#32 (draft, branch `job/lac-run`), four commits on top of LAC_RUN:

1. LAC_RUN_FIX: start year, plant need, gradual release of OPT and LTS-OPT (rules and tables)
2. LAC_RUN_FIX: checks R14 and X6 to X10, result tables, workflow
3. LAC_RUN_FIX: tracked stage outputs of the rerun
4. LAC_RUN_FIX: job folder (brief copy, REPORT, GAPS, CHANGES, PROGRESS, tables, gate folders, scripts)

## Outcome

- Every solve of the final chain is OPTIMAL: 21 B1 (GLPK, the runners' own call), 18 Stage 0, 18 Stage 3, 3
  JAM_TRANSPORT base, OPT 7, LTSOPT 7 (Costa Rica, Ecuador and Jamaica included, infeasible in LAC_RUN), cases 84
  (`solve_log.csv`). Two OPT solves of a run that was stopped came back infeasible before the rounding fix (GAPS,
  Incidents).
- Suite: b1 0 FAIL, final (base scenarios) 0 FAIL, final `--stage4` 0 FAIL, base-check 0 failures. Results point
  65 FAIL (X6 53, X9 10, X8 2), each with a cause outside the rules of steps 2 to 6 (below and GAPS); X7 (NDC and LTS
  above BAU after 2026) and X10 have no finding.
- Tests: test_gates 61 (51 at the start), test_stage4 21 (13), test_ao_safe_save 5, test_ao_cost_repair_manager 4,
  test_solve 7: all pass. `models_table --check` exits 0; `git diff --check` clean with `core.whitespace=cr-at-eol`
  (the pipeline tables are CRLF); no em dash in the files of this job.

## Step 2: start year (D1)

`start_year_differences.csv` (LAC_RUN files, before any change): 2,426 groups, 4,148 keys of NDC and LTS that differed
from BAU in a year up to 2026, all in 2025 and 2026 (history was already equal). By the first measure their register
rows name: transport measures (adoption, mode shift) 1,284 groups and 1,920 keys; power plant limits of the controller
and the published renewable lines 878 and 1,712; biofuel blend lines 216 and 432; published storage or distributed
capacity lines 34 and 68; other register rows 14 and 16.

Decision by the rule of step 2.2: one group kept, Guatemala NDC and LTS ethanol E10 of 2026 (GUA-T014, NDC 3.0 p.46):
8 rows of `start_year_exceptions.csv` on the 2026 keys the blend rule writes (gasoline supply cost and emission
factors). Every other difference was removed: the scenario takes the BAU value through 2026 (the 2025 point of the
Guatemala blend line too). The rule acts in the B1 runners before they print, in `scenario_rules.py` and in
`stage3_apply.py`; measure lines start at 2026 from the BAU value (adoption, mode shift, blend); LTS takes NDC through
2035. R14 finds 3,157 groups on the LAC_RUN files and none on this run's files at b1, final and final `--stage4`.

`compile_vs_before.csv` (against the LAC_RUN compiled files, both with the pipeline rules): no BAU key and no history
key differs. NDC and LTS keys differ in 2025 and 2026 (start year: CR 87, RD 155, ECU 220, GUA 199, HON 288, JAM 133,
JAM_TRANSPORT 46 keys each) and after 2026 where a line restarts (up to the next published value) or LTS now equals
NDC through 2035 (ECU and JAM power plant limits that Stage 3 writes again).

## Step 3: the join of history and projection (E5, E6)

`excess_production_before.csv` (X9 on the LAC_RUN outputs): 137 rows. ECU BAU 2030 to 2050 and NDC, LTS 2029 to 2050
(up to 6.7 percent of production), HON BAU 2035 to 2050 and NDC, LTS 2029 to 2050 (up to 2.0 percent), RD BAU 2049 and
2050 (1.1 percent), JAM NDC 2034 to 2046 and LTS 2034 (up to 2.25 percent). In ECU, HON and RD the activity floors force
exactly the unused production (`forced_above_need` equals the excess): the controller multiplied the anchor-year
plant mix (more distributed generation than the Stage 0 solve chose, so fewer network losses) by the plant generation
of the Stage 0 solve. Guatemala has no unused production: there the 2025 step comes from the Stage 0 solve dropping
electricity imports from 6.2 PJ (2024, history) to 0, so the plants were asked for 51.7 PJ in 2025 against 43.5 PJ in
2024 (fact E6). In Jamaica the floors do not force the excess (Stage 3 renewable target; GAPS).

Rule changed (step 3.3): `stage0_collect_outputs.py` measures in each Stage 0 solve the electricity delivered after
transmission and distribution (delivery factor of each plant's output fuel, `STAGE0_DELIVERY.csv`) and the plant need
(delivered electricity less the non-plant supply at its anchor-year share, in `STAGE0_DENOMINATORS.xlsx`);
`stage2_apply_v2.py` gives the plants of each year after 2024 the lower limits that deliver that need with the
controller shares (one factor per year). `join_generation.csv` lists per model, scenario and year the Stage 0
generation, the plant need, the controller generation and the solved generation and unused production before and
after. Guatemala BAU plants 2024 to 2025: 43.5 to 51.7 PJ in LAC_RUN, 43.5 to 46.6 PJ now (imports keep supplying).
After the rerun X9 finds only Jamaica NDC and LTS. `join_steps.csv`: the remaining 2024 to 2026 steps by plant group
are the history shares of 2024 applied to 2025 (or Stage 2 frozen output overrides), left as they are.

## Step 4: OPT and LTS-OPT (D2, D3, D4)

Release factors (`release_factors.csv`): 1.0 through 2026, 0.9333 in 2027, 0.6667 in 2031, 0.3333 in 2036, 0.0667 in
2040, 0 from 2041. Keys they touch (`release_key_counts.csv`, sums over the seven models): OPT pin keys changed 5,042
in the release years 2027 to 2040 and 3,635 after (2,319 kept as base where the release changes nothing); LTSOPT 5,387
and 3,879. Rule 8 wrote 948 build limits of power plants up to 2026 in each of OPT and LTSOPT.

`opt_build_limits.csv` (rule 7): 43 plant groups in each of OPT and LTSOPT, 2,633 plant-years after 2026. The solved
base build (term b) is larger than the shared group limit (term a) in 663 OPT and 716 LTSOPT plant-years; the sum of
the plant limits of a group passes the group limit in 524 OPT and 500 LTSOPT group-years (largest 8.4 and 9.2 times),
where one plant's own solved build is larger than the whole group limit.

`base_feasibility_check.csv`: every limit of the 14 files checked against the solved base, 0 not met (OPT: CR 3,582,
RD 5,386, ECU 6,080, GUA 4,416, HON 4,193, JAM 2,996, JAM_TRANSPORT 2,695 limits; LTSOPT: CR 3,828, RD 5,656, ECU
6,218, GUA 4,563, HON 4,583, JAM 3,485, JAM_TRANSPORT 2,765). The file lists the 14,609 keys that differ from the base
file, all met. `ltsopt_limits_check.csv`: 197 label-years after 2026 equal to the solved LTS raised and rounded up;
JAM_TRANSPORT has no energy_cap label.

## Every solve that is not OPTIMAL

None in the final chain. In the Stage 4 run stopped for the rounding fix: CR_ENERGY OPT and RD_ENERGY OPT UNDEFINED
(CPLEX conflict: PWRDSL 2026 and PPICEGASFOI 2024, an activity floor 0.00002 PJ above what the build limits allowed).

## Suite and test counts at every point

| point | FAIL | WARN | LAC_RUN FAIL | LAC_RUN WARN |
|---|---|---|---|---|
| start (tests) | test_gates 51, test_stage4 13, safe_save 5, cost_repair 4, test_solve 7 pass | | | |
| b1 (seven models) | 0 | 1,020 | 0 | 1,496 |
| final, base scenarios (between Stage 3 apply and solve) | 0 | 966 | 0 | 970 |
| base-check | 0 of 14 files | | | |
| final `--stage4` | 0 | 5,701 | 0 | 5,713 |
| results | 65 | 781 | 0 | 918 |
| end (tests) | test_gates 61, test_stage4 21, safe_save 5, cost_repair 4, test_solve 7 pass | | | |

Changes against LAC_RUN (`gate_counts.csv`): R4 WARN at b1 470 to 0 (history now equal in the compile); X1 WARN 736 to
662 (the X8 pairs left out); X3 WARN 182 to 119.

## Results point (X rows)

- X1 WARN 662, X3 WARN 119 (lists).
- X2, X4, X5, X7, X10: no finding.
- X6 FAIL 53: RD 30 (NDC, LTS, OPT, LTSOPT and their cases: renewable share 2025 and 2026 about one percent above BAU,
  LTSOPT also emissions), ECU 13 (NDC, LTS and their cases: +284 kt in 2025 and +280 kt in 2026; BAU_dry_hydro 1),
  JAM 10 (OPT, LTSOPT and the OPT cases: renewable share 0.100 against 0.101 in 2025 and 2026). Inputs through 2026
  are equal (R14); the solve sees the later years (perfect foresight).
- X8 FAIL 2: CR LTS 2035 to 2036 (9,742.3 to 8,054.9 kt, the emission cap release of Stage 3) and CR LTSOPT 2026 to
  2027 (11,214.4 to 9,195.0 kt: the LTS step of 2027 from the published renewable share 0.95, 14.8 percent in LTS,
  plus the first release year).
- X9 FAIL 10: JAM NDC 2034 and 2039 to 2046, LTS 2034, E1ELE unused 1.2 to 2.25 percent of production.

## Seconds per stage

| stage | seconds |
|---|---|
| compile A2 and B1, six energy models (final round of four) | 1,270 |
| compile A2 and B1, JAM_TRANSPORT | 66 |
| Stage 0 | 1,913 |
| Stage 1 | 8 |
| Stage 2 | 10 |
| Stage 3 | 1,936 |
| Stage 4 base (JAM_TRANSPORT) | 150 |
| Stage 4 apply and gates | 290 |
| Stage 4 solves (OPT, LTSOPT, cases) | 4,059 |
| LTS-OPT solved again | 318 |
| total | 10,020 |

## Per country: energy emissions, renewable share, discounted cost (this run / LAC_RUN)

One table per model and quantity; n/a where LAC_RUN had no OPTIMAL solve (LTSOPT of CR, ECU and JAM).

### Energy emissions, kt CO2 eq (this run / LAC_RUN)

**CR_ENERGY**

| scenario | 2024 | 2025 | 2026 | 2027 | 2028 | 2029 | 2030 | 2035 | 2041 | 2050 |
|---|---|---|---|---|---|---|---|---|---|---|
| BAU | 10,886.5 / 10,886.5 | 10,982.3 / 10,982.1 | 11,214.9 / 11,214.8 | 11,400.6 / 11,400.4 | 11,598.4 / 11,598.3 | 11,788.2 / 11,788.1 | 11,973.4 / 11,973.2 | 12,946.3 / 12,946.3 | 14,453.5 / 14,453.5 | 17,182.9 / 17,183.8 |
| NDC | 10,886.5 / 10,886.3 | 10,982.3 / 10,933.0 | 11,214.9 / 11,084.0 | 9,554.9 / 9,453.2 | 9,568.0 / 9,500.2 | 9,573.6 / 9,539.9 | 9,573.9 / 9,574.1 | 9,742.2 / 9,742.5 | 10,884.1 / 10,884.4 | 12,838.0 / 12,828.4 |
| LTS | 10,886.5 / 10,886.3 | 10,982.3 / 10,933.0 | 11,214.9 / 11,084.0 | 9,555.0 / 9,453.2 | 9,568.2 / 9,500.4 | 9,573.9 / 9,540.2 | 9,574.2 / 9,574.4 | 9,742.3 / 9,742.5 | 7,570.2 / 7,570.6 | 6,415.4 / 6,415.9 |
| OPT | 10,886.5 / 10,546.6 | 10,982.3 / 8,597.0 | 11,214.9 / 7,238.3 | 10,827.3 / 7,103.8 | 10,440.8 / 6,985.0 | 10,055.3 / 6,840.2 | 9,668.5 / 6,696.1 | 7,890.3 / 5,959.4 | 5,324.8 / 4,801.2 | 3,267.0 / 3,277.2 |
| LTSOPT | 10,886.5 / n/a | 10,982.3 / n/a | 11,214.4 / n/a | 9,195.0 / n/a | 8,844.5 / n/a | 8,517.7 / n/a | 8,188.2 / n/a | 6,868.7 / n/a | 4,956.9 / n/a | 2,934.4 / n/a |

**ECU_Energy**

| scenario | 2024 | 2025 | 2026 | 2027 | 2028 | 2029 | 2030 | 2035 | 2041 | 2050 |
|---|---|---|---|---|---|---|---|---|---|---|
| BAU | 30,748.6 / 30,807.6 | 33,674.6 / 33,622.0 | 31,088.4 / 31,050.9 | 31,376.7 / 31,356.7 | 30,871.7 / 30,883.6 | 32,430.4 / 32,465.6 | 32,653.7 / 32,738.6 | 37,534.7 / 37,723.7 | 42,251.8 / 42,487.8 | 49,019.8 / 49,307.3 |
| NDC | 30,736.0 / 30,736.0 | 33,959.0 / 33,877.0 | 31,368.2 / 31,101.9 | 30,716.1 / 30,757.5 | 29,619.8 / 29,722.9 | 30,425.8 / 30,522.7 | 30,028.2 / 30,119.7 | 30,958.1 / 31,047.0 | 35,318.8 / 35,444.7 | 41,663.4 / 41,839.8 |
| LTS | 30,736.0 / 30,736.0 | 33,959.0 / 33,877.0 | 31,368.2 / 31,101.9 | 30,716.1 / 30,757.5 | 29,619.8 / 29,722.9 | 30,425.8 / 30,522.7 | 30,028.2 / 30,119.7 | 30,958.1 / 31,047.0 | 31,616.4 / 31,746.8 | 33,162.8 / 33,347.8 |
| OPT | 30,748.4 / 30,735.8 | 33,694.7 / 30,699.6 | 31,103.5 / 27,892.1 | 30,977.0 / 28,357.8 | 30,324.8 / 28,368.3 | 31,583.8 / 30,237.2 | 31,522.2 / 30,970.3 | 35,273.2 / 37,995.2 | 39,932.6 / 42,789.8 | 47,358.0 / 47,214.1 |
| LTSOPT | 30,735.8 / n/a | 33,694.7 / n/a | 31,103.9 / n/a | 30,227.5 / n/a | 29,084.2 / n/a | 29,806.0 / n/a | 29,269.8 / n/a | 29,669.4 / n/a | 29,701.4 / n/a | 30,377.6 / n/a |

**GUA_ENERGY**

| scenario | 2024 | 2025 | 2026 | 2027 | 2028 | 2029 | 2030 | 2035 | 2041 | 2050 |
|---|---|---|---|---|---|---|---|---|---|---|
| BAU | 21,726.6 / 21,726.6 | 23,474.6 / 24,268.9 | 25,183.0 / 25,991.1 | 26,614.2 / 27,225.3 | 28,021.3 / 28,936.9 | 29,444.6 / 30,096.1 | 28,939.0 / 29,629.1 | 37,671.2 / 38,700.3 | 48,848.0 / 50,318.7 | 68,607.6 / 68,609.7 |
| NDC | 21,726.6 / 21,726.6 | 23,474.6 / 24,538.1 | 24,627.4 / 26,048.7 | 25,844.8 / 26,707.0 | 26,905.4 / 27,814.1 | 27,706.4 / 28,492.4 | 27,482.5 / 28,127.6 | 30,503.6 / 30,938.4 | 37,078.6 / 38,005.0 | 52,510.2 / 53,774.2 |
| LTS | 21,726.6 / 21,726.6 | 23,474.6 / 24,538.1 | 24,627.7 / 25,961.6 | 25,701.5 / 26,507.8 | 26,588.6 / 27,478.5 | 27,185.3 / 27,995.7 | 26,726.7 / 27,443.9 | 30,524.9 / 30,967.2 | 34,152.4 / 35,358.3 | 43,463.4 / 44,777.1 |
| OPT | 21,726.6 / 21,726.6 | 23,474.6 / 16,460.1 | 25,258.7 / 16,965.9 | 25,458.2 / 17,445.9 | 25,709.3 / 17,941.3 | 25,854.9 / 18,283.8 | 24,821.4 / 19,423.0 | 26,766.0 / 21,774.1 | 28,612.3 / 27,466.7 | 41,682.5 / 41,682.6 |
| LTSOPT | 21,726.6 / 21,726.6 | 23,474.6 / 16,460.1 | 24,627.8 / 16,965.9 | 24,717.2 / 17,445.9 | 24,658.3 / 17,941.3 | 24,228.2 / 18,283.8 | 23,194.0 / 19,423.0 | 22,733.3 / 21,774.1 | 24,781.5 / 27,466.7 | 34,659.1 / 41,682.6 |

**HON_ENERGY**

| scenario | 2024 | 2025 | 2026 | 2027 | 2028 | 2029 | 2030 | 2035 | 2041 | 2050 |
|---|---|---|---|---|---|---|---|---|---|---|
| BAU | 11,157.4 / 11,157.4 | 11,020.2 / 11,089.6 | 11,510.0 / 11,575.8 | 11,784.8 / 11,855.3 | 12,081.4 / 12,157.4 | 12,380.9 / 12,462.3 | 12,670.8 / 12,757.4 | 14,182.7 / 14,294.3 | 16,076.7 / 16,221.9 | 19,078.0 / 19,279.5 |
| NDC | 11,157.4 / 11,157.4 | 11,020.2 / 11,168.5 | 11,532.3 / 11,552.7 | 11,546.0 / 11,466.9 | 11,421.6 / 11,384.7 | 11,285.3 / 11,278.7 | 11,119.4 / 11,151.2 | 12,421.5 / 12,484.5 | 14,554.5 / 14,678.0 | 18,376.5 / 18,553.0 |
| LTS | 11,157.4 / 11,157.4 | 11,020.2 / 11,168.6 | 11,532.3 / 11,552.8 | 11,546.0 / 11,466.9 | 11,421.6 / 11,384.7 | 11,285.3 / 11,278.8 | 11,119.4 / 11,151.2 | 12,420.5 / 12,483.8 | 14,102.3 / 14,223.3 | 16,990.3 / 17,160.5 |
| OPT | 11,157.4 / 11,157.4 | 11,020.3 / 10,690.2 | 11,510.6 / 10,764.5 | 11,624.2 / 9,966.6 | 11,440.3 / 9,352.3 | 11,393.1 / 8,746.0 | 11,328.2 / 8,549.4 | 10,735.3 / 8,739.8 | 9,810.4 / 9,013.2 | 10,506.6 / 9,825.1 |
| LTSOPT | 11,157.4 / 11,157.4 | 11,020.3 / 10,690.2 | 11,513.9 / 10,764.5 | 11,324.3 / 9,966.6 | 11,025.9 / 9,352.3 | 10,736.9 / 8,746.0 | 10,386.5 / 8,549.4 | 10,338.6 / 8,739.8 | 9,831.2 / 9,013.2 | 11,213.3 / 9,825.1 |

**JAM_ENERGY**

| scenario | 2024 | 2025 | 2026 | 2027 | 2028 | 2029 | 2030 | 2035 | 2041 | 2050 |
|---|---|---|---|---|---|---|---|---|---|---|
| BAU | 5,351.5 / 5,351.5 | 5,470.0 / 5,470.0 | 5,646.7 / 5,646.7 | 5,709.6 / 5,709.6 | 5,567.8 / 5,567.8 | 5,625.2 / 5,625.2 | 5,705.6 / 5,705.6 | 6,133.7 / 6,133.7 | 6,740.0 / 6,740.0 | 7,698.4 / 7,698.1 |
| NDC | 5,351.5 / 5,351.5 | 5,470.0 / 5,470.0 | 5,646.7 / 5,610.1 | 5,497.4 / 5,497.4 | 5,273.7 / 5,273.7 | 5,059.0 / 5,059.0 | 4,826.8 / 4,826.8 | 4,522.7 / 4,522.7 | 4,834.2 / 4,834.2 | 5,754.8 / 5,754.5 |
| LTS | 5,351.5 / 5,351.5 | 5,470.0 / 5,470.0 | 5,646.7 / 5,610.1 | 5,497.4 / 5,497.4 | 5,273.7 / 5,273.7 | 5,059.0 / 5,059.0 | 4,826.8 / 4,826.8 | 4,522.7 / 4,522.7 | 3,181.2 / 3,181.2 | 1,915.5 / 1,915.5 |
| OPT | 5,351.5 / 5,340.5 | 5,470.0 / 4,998.4 | 5,646.7 / 4,852.8 | 5,573.9 / 4,725.5 | 5,429.4 / 4,530.5 | 5,258.8 / 4,345.4 | 5,206.0 / 4,180.3 | 4,927.2 / 4,122.8 | 4,569.7 / 4,569.7 | 5,467.3 / 5,467.3 |
| LTSOPT | 5,351.5 / n/a | 5,470.0 / n/a | 5,646.7 / n/a | 5,369.2 / n/a | 5,045.4 / n/a | 4,760.6 / n/a | 4,489.5 / n/a | 3,904.0 / n/a | 2,853.4 / n/a | 1,915.5 / n/a |

**JAM_TRANSPORT**

| scenario | 2024 | 2025 | 2026 | 2027 | 2028 | 2029 | 2030 | 2035 | 2041 | 2050 |
|---|---|---|---|---|---|---|---|---|---|---|
| BAU | n/a / n/a | n/a / n/a | n/a / n/a | n/a / n/a | n/a / n/a | n/a / n/a | n/a / n/a | n/a / n/a | n/a / n/a | n/a / n/a |
| NDC | n/a / n/a | n/a / n/a | n/a / n/a | n/a / n/a | n/a / n/a | n/a / n/a | n/a / n/a | n/a / n/a | n/a / n/a | n/a / n/a |
| LTS | n/a / n/a | n/a / n/a | n/a / n/a | n/a / n/a | n/a / n/a | n/a / n/a | n/a / n/a | n/a / n/a | n/a / n/a | n/a / n/a |
| OPT | n/a / n/a | n/a / n/a | n/a / n/a | n/a / n/a | n/a / n/a | n/a / n/a | n/a / n/a | n/a / n/a | n/a / n/a | n/a / n/a |
| LTSOPT | n/a / n/a | n/a / n/a | n/a / n/a | n/a / n/a | n/a / n/a | n/a / n/a | n/a / n/a | n/a / n/a | n/a / n/a | n/a / n/a |

**RD_ENERGY**

| scenario | 2024 | 2025 | 2026 | 2027 | 2028 | 2029 | 2030 | 2035 | 2041 | 2050 |
|---|---|---|---|---|---|---|---|---|---|---|
| BAU | 25,224.1 / 25,224.1 | 29,044.9 / 29,047.5 | 30,100.8 / 30,106.4 | 30,976.2 / 30,986.9 | 31,866.7 / 31,886.6 | 32,755.0 / 32,784.5 | 33,958.9 / 33,998.2 | 38,591.3 / 38,684.9 | 44,024.5 / 44,193.7 | 53,069.7 / 53,426.4 |
| NDC | 25,236.7 / 25,236.8 | 29,030.3 / 29,083.4 | 30,091.3 / 29,872.3 | 30,311.4 / 30,330.7 | 30,786.9 / 30,809.6 | 31,247.0 / 31,275.1 | 32,002.2 / 32,039.6 | 36,397.2 / 36,469.8 | 41,438.1 / 41,583.9 | 49,852.4 / 50,168.5 |
| LTS | 25,232.6 / 25,231.0 | 29,021.2 / 29,059.8 | 30,068.6 / 29,866.6 | 30,316.0 / 30,338.7 | 30,792.7 / 30,815.2 | 31,248.7 / 31,276.8 | 32,002.4 / 32,039.8 | 36,397.4 / 36,470.0 | 40,990.3 / 41,145.0 | 48,115.5 / 48,454.0 |
| OPT | 25,233.2 / 25,232.1 | 29,033.8 / 19,925.7 | 30,079.3 / 20,579.7 | 30,477.3 / 20,985.8 | 30,589.8 / 21,168.4 | 30,685.0 / 21,342.5 | 30,781.8 / 21,529.3 | 31,104.7 / 22,666.6 | 30,217.2 / 23,191.5 | 41,771.7 / 35,648.9 |
| LTSOPT | 25,232.7 / 25,530.0 | 29,021.3 / 19,925.7 | 30,068.7 / 20,579.7 | 29,659.2 / 20,687.9 | 29,476.8 / 20,870.5 | 29,290.8 / 21,044.6 | 29,121.9 / 21,231.4 | 29,010.7 / 22,666.6 | 27,769.3 / 23,489.5 | 34,509.5 / 35,946.8 |

### Renewable share of power plant generation (this run / LAC_RUN)

**CR_ENERGY**

| scenario | 2024 | 2025 | 2026 | 2027 | 2028 | 2029 | 2030 | 2035 | 2041 | 2050 |
|---|---|---|---|---|---|---|---|---|---|---|
| BAU | 0.884 / 0.884 | 0.894 / 0.894 | 0.894 / 0.894 | 0.894 / 0.894 | 0.894 / 0.894 | 0.894 / 0.894 | 0.894 / 0.894 | 0.894 / 0.894 | 0.894 / 0.894 | 0.894 / 0.894 |
| NDC | 0.884 / 0.884 | 0.894 / 0.894 | 0.894 / 0.894 | 0.950 / 0.950 | 0.950 / 0.950 | 0.950 / 0.950 | 0.950 / 0.950 | 0.950 / 0.950 | 0.950 / 0.950 | 0.950 / 0.950 |
| LTS | 0.884 / 0.884 | 0.894 / 0.894 | 0.894 / 0.894 | 0.950 / 0.950 | 0.950 / 0.950 | 0.950 / 0.950 | 0.950 / 0.950 | 0.950 / 0.950 | 1.000 / 1.000 | 1.000 / 1.000 |
| OPT | 0.884 / 0.900 | 0.894 / 0.960 | 0.894 / 1.000 | 0.903 / 1.000 | 0.911 / 1.000 | 0.919 / 1.000 | 0.926 / 1.000 | 0.962 / 1.000 | 1.000 / 1.000 | 1.000 / 1.000 |
| LTSOPT | 0.884 / n/a | 0.894 / n/a | 0.894 / n/a | 0.954 / n/a | 0.958 / n/a | 0.961 / n/a | 0.965 / n/a | 0.981 / n/a | 1.000 / n/a | 1.000 / n/a |

**ECU_Energy**

| scenario | 2024 | 2025 | 2026 | 2027 | 2028 | 2029 | 2030 | 2035 | 2041 | 2050 |
|---|---|---|---|---|---|---|---|---|---|---|
| BAU | 0.782 / 0.780 | 0.757 / 0.761 | 0.758 / 0.760 | 0.761 / 0.763 | 0.765 / 0.765 | 0.768 / 0.768 | 0.772 / 0.770 | 0.785 / 0.781 | 0.798 / 0.794 | 0.816 / 0.812 |
| NDC | 0.784 / 0.786 | 0.756 / 0.761 | 0.758 / 0.761 | 0.783 / 0.782 | 0.807 / 0.804 | 0.828 / 0.825 | 0.849 / 0.846 | 0.892 / 0.889 | 0.891 / 0.889 | 0.891 / 0.889 |
| LTS | 0.784 / 0.786 | 0.756 / 0.761 | 0.758 / 0.761 | 0.783 / 0.782 | 0.807 / 0.804 | 0.828 / 0.825 | 0.849 / 0.846 | 0.892 / 0.889 | 0.891 / 0.889 | 0.891 / 0.889 |
| OPT | 0.782 / 0.792 | 0.756 / 0.839 | 0.757 / 0.851 | 0.773 / 0.845 | 0.779 / 0.826 | 0.785 / 0.816 | 0.792 / 0.799 | 0.818 / 0.734 | 0.833 / 0.752 | 0.831 / 0.844 |
| LTSOPT | 0.784 / n/a | 0.756 / n/a | 0.758 / n/a | 0.796 / n/a | 0.821 / n/a | 0.837 / n/a | 0.851 / n/a | 0.866 / n/a | 0.893 / n/a | 0.919 / n/a |

**GUA_ENERGY**

| scenario | 2024 | 2025 | 2026 | 2027 | 2028 | 2029 | 2030 | 2035 | 2041 | 2050 |
|---|---|---|---|---|---|---|---|---|---|---|
| BAU | 0.677 / 0.677 | 0.643 / 0.632 | 0.626 / 0.618 | 0.629 / 0.629 | 0.634 / 0.623 | 0.638 / 0.637 | 0.667 / 0.656 | 0.625 / 0.614 | 0.575 / 0.564 | 0.623 / 0.623 |
| NDC | 0.677 / 0.677 | 0.643 / 0.602 | 0.626 / 0.583 | 0.628 / 0.621 | 0.642 / 0.632 | 0.662 / 0.660 | 0.690 / 0.680 | 0.802 / 0.800 | 0.808 / 0.800 | 0.808 / 0.800 |
| LTS | 0.677 / 0.677 | 0.643 / 0.602 | 0.626 / 0.583 | 0.628 / 0.621 | 0.642 / 0.632 | 0.662 / 0.660 | 0.690 / 0.680 | 0.802 / 0.800 | 0.808 / 0.800 | 0.800 / 0.800 |
| OPT | 0.677 / 0.677 | 0.643 / 1.000 | 0.626 / 1.000 | 0.714 / 1.000 | 0.754 / 1.000 | 0.780 / 1.000 | 0.808 / 0.918 | 0.874 / 0.941 | 0.937 / 0.936 | 0.951 / 0.951 |
| LTSOPT | 0.677 / 0.677 | 0.643 / 1.000 | 0.626 / 1.000 | 0.707 / 1.000 | 0.747 / 1.000 | 0.781 / 1.000 | 0.808 / 0.918 | 0.925 / 0.941 | 0.976 / 0.936 | 0.978 / 0.951 |

**HON_ENERGY**

| scenario | 2024 | 2025 | 2026 | 2027 | 2028 | 2029 | 2030 | 2035 | 2041 | 2050 |
|---|---|---|---|---|---|---|---|---|---|---|
| BAU | 0.539 / 0.539 | 0.579 / 0.573 | 0.556 / 0.551 | 0.561 / 0.555 | 0.565 / 0.560 | 0.570 / 0.564 | 0.574 / 0.569 | 0.595 / 0.590 | 0.618 / 0.614 | 0.651 / 0.647 |
| NDC | 0.539 / 0.539 | 0.579 / 0.580 | 0.556 / 0.565 | 0.601 / 0.598 | 0.634 / 0.632 | 0.668 / 0.666 | 0.702 / 0.700 | 0.702 / 0.700 | 0.704 / 0.700 | 0.704 / 0.700 |
| LTS | 0.539 / 0.539 | 0.579 / 0.580 | 0.556 / 0.565 | 0.601 / 0.598 | 0.634 / 0.632 | 0.668 / 0.666 | 0.702 / 0.700 | 0.702 / 0.700 | 0.704 / 0.700 | 0.704 / 0.700 |
| OPT | 0.539 / 0.539 | 0.579 / 0.609 | 0.556 / 0.625 | 0.574 / 0.735 | 0.622 / 0.820 | 0.653 / 0.900 | 0.682 / 0.933 | 0.820 / 0.960 | 0.930 / 0.967 | 0.963 / 0.974 |
| LTSOPT | 0.539 / 0.539 | 0.579 / 0.609 | 0.556 / 0.625 | 0.620 / 0.735 | 0.670 / 0.820 | 0.717 / 0.900 | 0.761 / 0.933 | 0.851 / 0.960 | 0.959 / 0.967 | 0.972 / 0.974 |

**JAM_ENERGY**

| scenario | 2024 | 2025 | 2026 | 2027 | 2028 | 2029 | 2030 | 2035 | 2041 | 2050 |
|---|---|---|---|---|---|---|---|---|---|---|
| BAU | 0.131 / 0.131 | 0.101 / 0.101 | 0.101 / 0.101 | 0.146 / 0.146 | 0.234 / 0.234 | 0.243 / 0.243 | 0.241 / 0.241 | 0.231 / 0.231 | 0.232 / 0.232 | 0.293 / 0.293 |
| NDC | 0.131 / 0.131 | 0.101 / 0.102 | 0.101 / 0.102 | 0.201 / 0.201 | 0.301 / 0.301 | 0.400 / 0.400 | 0.500 / 0.500 | 0.632 / 0.632 | 0.638 / 0.638 | 0.630 / 0.630 |
| LTS | 0.131 / 0.131 | 0.101 / 0.102 | 0.101 / 0.102 | 0.201 / 0.201 | 0.301 / 0.301 | 0.400 / 0.400 | 0.500 / 0.500 | 0.632 / 0.632 | 0.910 / 0.910 | 1.000 / 1.000 |
| OPT | 0.131 / 0.135 | 0.100 / 0.263 | 0.100 / 0.377 | 0.200 / 0.502 | 0.294 / 0.618 | 0.389 / 0.736 | 0.439 / 0.840 | 0.690 / 1.000 | 1.000 / 1.000 | 1.000 / 1.000 |
| LTSOPT | 0.131 / n/a | 0.100 / n/a | 0.100 / n/a | 0.253 / n/a | 0.393 / n/a | 0.520 / n/a | 0.633 / n/a | 0.852 / n/a | 1.000 / n/a | 1.000 / n/a |

**JAM_TRANSPORT**

| scenario | 2024 | 2025 | 2026 | 2027 | 2028 | 2029 | 2030 | 2035 | 2041 | 2050 |
|---|---|---|---|---|---|---|---|---|---|---|
| BAU | n/a / n/a | n/a / n/a | n/a / n/a | n/a / n/a | n/a / n/a | n/a / n/a | n/a / n/a | n/a / n/a | n/a / n/a | n/a / n/a |
| NDC | n/a / n/a | n/a / n/a | n/a / n/a | n/a / n/a | n/a / n/a | n/a / n/a | n/a / n/a | n/a / n/a | n/a / n/a | n/a / n/a |
| LTS | n/a / n/a | n/a / n/a | n/a / n/a | n/a / n/a | n/a / n/a | n/a / n/a | n/a / n/a | n/a / n/a | n/a / n/a | n/a / n/a |
| OPT | n/a / n/a | n/a / n/a | n/a / n/a | n/a / n/a | n/a / n/a | n/a / n/a | n/a / n/a | n/a / n/a | n/a / n/a | n/a / n/a |
| LTSOPT | n/a / n/a | n/a / n/a | n/a / n/a | n/a / n/a | n/a / n/a | n/a / n/a | n/a / n/a | n/a / n/a | n/a / n/a | n/a / n/a |

**RD_ENERGY**

| scenario | 2024 | 2025 | 2026 | 2027 | 2028 | 2029 | 2030 | 2035 | 2041 | 2050 |
|---|---|---|---|---|---|---|---|---|---|---|
| BAU | 0.185 / 0.185 | 0.176 / 0.176 | 0.176 / 0.176 | 0.184 / 0.184 | 0.192 / 0.192 | 0.200 / 0.200 | 0.208 / 0.208 | 0.247 / 0.247 | 0.291 / 0.291 | 0.352 / 0.352 |
| NDC | 0.185 / 0.185 | 0.178 / 0.176 | 0.178 / 0.176 | 0.190 / 0.190 | 0.204 / 0.204 | 0.217 / 0.217 | 0.231 / 0.231 | 0.247 / 0.247 | 0.291 / 0.291 | 0.352 / 0.352 |
| LTS | 0.185 / 0.185 | 0.179 / 0.177 | 0.178 / 0.176 | 0.190 / 0.190 | 0.204 / 0.204 | 0.217 / 0.217 | 0.231 / 0.231 | 0.247 / 0.247 | 0.291 / 0.291 | 0.352 / 0.352 |
| OPT | 0.185 / 0.184 | 0.177 / 0.424 | 0.178 / 0.419 | 0.194 / 0.449 | 0.210 / 0.476 | 0.223 / 0.501 | 0.233 / 0.523 | 0.262 / 0.584 | 0.324 / 0.652 | 0.385 / 0.589 |
| LTSOPT | 0.185 / 0.184 | 0.177 / 0.424 | 0.177 / 0.419 | 0.202 / 0.449 | 0.224 / 0.476 | 0.244 / 0.501 | 0.260 / 0.523 | 0.296 / 0.584 | 0.375 / 0.652 | 0.465 / 0.589 |

### Discounted cost of the year, M US$ (this run / LAC_RUN)

**CR_ENERGY**

| scenario | 2024 | 2025 | 2026 | 2027 | 2028 | 2029 | 2030 | 2035 | 2041 | 2050 |
|---|---|---|---|---|---|---|---|---|---|---|
| BAU | 5,667.7 / 5,667.7 | 5,835.5 / 5,834.9 | 5,132.9 / 5,132.9 | 4,505.3 / 4,505.3 | 4,270.6 / 4,270.5 | 4,015.6 / 4,015.6 | 3,747.2 / 3,747.2 | 2,743.7 / 2,743.7 | 2,009.3 / 2,009.3 | 962.2 / 962.3 |
| NDC | 5,667.7 / 5,667.6 | 5,835.5 / 6,619.1 | 5,132.9 / 5,375.0 | 4,873.5 / 4,464.0 | 4,228.9 / 4,014.6 | 3,928.3 / 3,779.5 | 3,623.3 / 3,570.4 | 2,505.2 / 2,504.3 | 1,779.6 / 1,888.9 | 829.0 / 829.1 |
| LTS | 5,667.7 / 5,667.6 | 5,835.5 / 6,619.1 | 5,132.9 / 5,375.0 | 4,873.4 / 4,464.0 | 4,228.8 / 4,014.3 | 3,927.1 / 3,778.4 | 3,624.3 / 3,571.5 | 2,505.4 / 2,504.5 | 1,659.5 / 1,769.0 | 612.4 / 613.0 |
| OPT | 5,667.8 / 5,560.8 | 5,835.5 / 5,560.7 | 5,132.9 / 4,831.6 | 4,754.4 / 4,833.7 | 4,444.6 / 3,778.5 | 4,025.4 / 3,542.5 | 3,651.2 / 3,234.8 | 2,289.2 / 2,099.7 | 1,410.3 / 1,431.1 | 363.2 / 369.3 |
| LTSOPT | 5,667.8 / n/a | 5,835.5 / n/a | 5,135.7 / n/a | 5,042.6 / n/a | 4,375.3 / n/a | 3,933.1 / n/a | 3,566.3 / n/a | 2,201.4 / n/a | 1,370.3 / n/a | 352.2 / n/a |

**ECU_Energy**

| scenario | 2024 | 2025 | 2026 | 2027 | 2028 | 2029 | 2030 | 2035 | 2041 | 2050 |
|---|---|---|---|---|---|---|---|---|---|---|
| BAU | 9,703.3 / 9,712.5 | 7,656.9 / 7,793.5 | 7,718.5 / 7,722.6 | 7,267.2 / 7,283.7 | 6,697.0 / 6,705.7 | 6,021.0 / 6,030.8 | 5,467.2 / 5,478.5 | 3,359.8 / 3,374.7 | 1,797.3 / 1,807.4 | 685.7 / 689.7 |
| NDC | 9,703.5 / 9,697.1 | 7,652.6 / 7,798.7 | 7,731.5 / 7,658.2 | 7,478.4 / 7,418.8 | 6,729.4 / 6,755.8 | 6,001.0 / 6,023.9 | 5,385.0 / 5,400.1 | 3,026.4 / 3,036.0 | 1,620.8 / 1,628.0 | 619.5 / 622.3 |
| LTS | 9,703.5 / 9,697.1 | 7,652.6 / 7,798.7 | 7,731.5 / 7,658.2 | 7,478.4 / 7,418.8 | 6,729.4 / 6,755.8 | 6,001.0 / 6,023.9 | 5,385.0 / 5,400.1 | 3,026.4 / 3,036.0 | 1,524.3 / 1,531.8 | 539.4 / 542.3 |
| OPT | 9,703.3 / 9,940.9 | 7,644.1 / 7,255.1 | 7,723.3 / 7,355.8 | 7,226.6 / 6,788.9 | 6,593.9 / 6,071.6 | 5,908.8 / 5,577.0 | 5,319.9 / 5,013.7 | 3,218.3 / 3,141.9 | 1,693.3 / 1,702.0 | 651.3 / 650.0 |
| LTSOPT | 9,710.4 / n/a | 7,652.1 / n/a | 7,729.5 / n/a | 7,405.2 / n/a | 6,620.3 / n/a | 5,844.1 / n/a | 5,202.1 / n/a | 2,933.0 / n/a | 1,461.2 / n/a | 514.5 / n/a |

**GUA_ENERGY**

| scenario | 2024 | 2025 | 2026 | 2027 | 2028 | 2029 | 2030 | 2035 | 2041 | 2050 |
|---|---|---|---|---|---|---|---|---|---|---|
| BAU | 10,484.5 / 10,484.5 | 11,333.1 / 11,518.1 | 12,607.7 / 12,600.3 | 12,490.1 / 12,445.9 | 12,007.5 / 12,039.9 | 11,550.7 / 11,501.9 | 11,963.5 / 11,947.0 | 8,879.6 / 8,882.8 | 6,386.1 / 6,380.2 | 3,504.8 / 3,504.4 |
| NDC | 10,484.5 / 10,484.5 | 11,333.1 / 11,675.3 | 12,608.9 / 13,377.3 | 13,269.8 / 12,876.0 | 12,367.2 / 12,117.3 | 11,839.2 / 11,710.7 | 12,147.0 / 12,021.6 | 8,587.6 / 8,573.4 | 5,516.4 / 5,488.8 | 2,962.6 / 2,944.5 |
| LTS | 10,484.5 / 10,484.5 | 11,333.1 / 11,675.2 | 12,608.1 / 13,455.7 | 13,391.0 / 12,964.3 | 12,492.8 / 12,208.9 | 11,967.8 / 11,806.5 | 12,275.2 / 12,118.9 | 8,471.7 / 8,497.8 | 6,188.4 / 6,172.7 | 6,955,760.0 / 2,371.0 |
| OPT | 10,484.5 / 10,517.2 | 11,333.1 / 11,329.0 | 12,619.7 / 12,474.1 | 12,678.2 / 11,950.0 | 11,406.2 / 10,686.8 | 10,648.4 / 9,844.5 | 10,802.6 / 10,021.3 | 7,127.7 / 6,553.4 | 4,623.0 / 4,284.1 | 2,164.9 / 2,122.2 |
| LTSOPT | 10,484.5 / 10,517.2 | 11,333.1 / 11,329.0 | 12,608.9 / 12,474.1 | 13,159.3 / 11,950.0 | 11,860.5 / 10,686.8 | 10,930.1 / 9,844.5 | 10,942.2 / 10,021.3 | 6,877.4 / 6,553.4 | 4,382.3 / 4,284.1 | 2,008.2 / 2,122.2 |

**HON_ENERGY**

| scenario | 2024 | 2025 | 2026 | 2027 | 2028 | 2029 | 2030 | 2035 | 2041 | 2050 |
|---|---|---|---|---|---|---|---|---|---|---|
| BAU | 2,623.8 / 2,623.8 | 2,498.7 / 2,520.8 | 2,232.7 / 2,248.2 | 2,003.6 / 1,999.3 | 1,824.5 / 1,827.1 | 1,755.6 / 1,765.2 | 1,573.0 / 1,577.6 | 972.1 / 975.8 | 623.7 / 625.7 | 170.5 / 171.4 |
| NDC | 2,623.8 / 2,623.8 | 2,498.7 / 2,563.4 | 2,238.4 / 2,386.1 | 2,238.0 / 2,174.4 | 1,971.0 / 1,973.4 | 1,825.8 / 1,823.5 | 1,666.2 / 1,657.3 | 1,004.3 / 1,004.6 | 603.8 / 606.6 | 170.5 / 171.3 |
| LTS | 2,623.8 / 2,623.8 | 2,498.7 / 2,563.4 | 2,238.4 / 2,386.0 | 2,238.0 / 2,174.5 | 1,971.0 / 1,973.4 | 1,825.8 / 1,823.5 | 1,666.2 / 1,657.3 | 1,004.3 / 1,004.6 | 597.2 / 599.5 | 158.2 / 159.0 |
| OPT | 2,623.8 / 2,623.8 | 2,498.7 / 2,421.3 | 2,232.9 / 2,383.9 | 2,034.8 / 2,295.9 | 1,927.8 / 1,942.0 | 1,738.2 / 1,695.6 | 1,567.1 / 1,431.3 | 921.8 / 875.3 | 549.5 / 526.4 | 126.3 / 119.4 |
| LTSOPT | 2,623.8 / 2,623.8 | 2,498.7 / 2,421.3 | 2,234.4 / 2,383.9 | 2,280.2 / 2,295.9 | 1,978.7 / 1,942.0 | 1,751.9 / 1,695.6 | 1,642.1 / 1,431.3 | 908.3 / 875.3 | 544.7 / 526.4 | 128.6 / 119.4 |

**JAM_ENERGY**

| scenario | 2024 | 2025 | 2026 | 2027 | 2028 | 2029 | 2030 | 2035 | 2041 | 2050 |
|---|---|---|---|---|---|---|---|---|---|---|
| BAU | 1,897.9 / 1,897.9 | 2,051.2 / 2,051.2 | 1,876.6 / 1,876.6 | 1,782.6 / 1,782.6 | 1,566.0 / 1,566.0 | 1,363.8 / 1,363.8 | 1,249.0 / 1,249.0 | 794.5 / 794.5 | 1,568.8 / 1,568.8 | 464.3 / 464.3 |
| NDC | 1,897.9 / 1,897.9 | 2,051.2 / 2,067.2 | 1,876.6 / 1,885.1 | 1,854.2 / 1,829.2 | 1,607.5 / 1,607.9 | 1,439.4 / 1,439.3 | 1,261.2 / 1,261.2 | 693.9 / 693.9 | 1,532.1 / 1,531.9 | 439.7 / 439.7 |
| LTS | 1,897.9 / 1,897.9 | 2,051.2 / 2,067.2 | 1,876.6 / 1,885.1 | 1,854.2 / 1,829.2 | 1,607.5 / 1,607.9 | 1,439.4 / 1,439.3 | 1,261.2 / 1,261.2 | 693.9 / 693.9 | 1,487.0 / 1,486.8 | 387.1 / 387.1 |
| OPT | 1,897.9 / 1,921.4 | 2,051.2 / 2,057.0 | 1,876.6 / 1,992.8 | 1,757.0 / 1,701.7 | 1,560.6 / 1,522.6 | 1,428.4 / 1,385.7 | 1,261.5 / 1,239.0 | 750.8 / 679.4 | 1,506.6 / 1,493.0 | 427.9 / 429.7 |
| LTSOPT | 1,897.9 / n/a | 2,051.2 / n/a | 1,876.6 / n/a | 1,858.3 / n/a | 1,617.0 / n/a | 1,451.3 / n/a | 1,262.4 / n/a | 681.5 / n/a | 1,469.9 / n/a | 380.2 / n/a |

**JAM_TRANSPORT**

| scenario | 2024 | 2025 | 2026 | 2027 | 2028 | 2029 | 2030 | 2035 | 2041 | 2050 |
|---|---|---|---|---|---|---|---|---|---|---|
| BAU | 2,680.2 / 2,680.2 | 2,703.1 / 2,703.1 | 2,566.8 / 2,566.8 | 2,471.2 / 2,471.2 | 2,378.1 / 2,378.1 | 2,291.7 / 2,291.7 | 2,275.0 / 2,275.0 | 1,929.4 / 1,929.4 | 1,899.7 / 1,899.7 | 1,248.9 / 1,248.9 |
| NDC | 2,680.2 / 2,680.2 | 2,703.1 / 2,703.1 | 2,566.8 / 2,577.8 | 2,502.9 / 2,446.9 | 2,372.1 / 2,319.8 | 2,247.0 / 2,199.3 | 2,185.4 / 2,147.8 | 1,672.1 / 1,669.3 | 1,530.3 / 1,540.0 | 963.7 / 964.7 |
| LTS | 2,680.2 / 2,680.2 | 2,703.1 / 2,703.1 | 2,566.8 / 2,582.7 | 2,509.4 / 2,453.1 | 2,375.5 / 2,316.9 | 2,242.8 / 2,211.2 | 2,195.7 / 2,137.0 | 1,690.1 / 1,686.8 | 1,456.4 / 1,473.3 | 606.5 / 604.5 |
| OPT | 2,680.2 / 2,680.2 | 2,703.1 / 2,703.1 | 2,566.8 / 2,566.8 | 2,471.2 / 2,471.2 | 2,378.1 / 2,378.1 | 2,291.7 / 2,291.7 | 2,275.0 / 2,275.0 | 1,929.4 / 1,929.4 | 1,899.7 / 1,899.7 | 1,248.9 / 1,248.9 |
| LTSOPT | 2,680.2 / 2,680.2 | 2,703.1 / 2,703.1 | 2,566.8 / 2,566.8 | 2,509.4 / 2,471.2 | 2,375.5 / 2,378.1 | 2,242.8 / 2,291.7 | 2,195.7 / 2,275.0 | 1,690.1 / 1,929.4 | 1,456.4 / 1,899.7 | 606.5 / 1,248.9 |

**RD_ENERGY**

| scenario | 2024 | 2025 | 2026 | 2027 | 2028 | 2029 | 2030 | 2035 | 2041 | 2050 |
|---|---|---|---|---|---|---|---|---|---|---|
| BAU | 6,945.4 / 6,945.4 | 6,261.5 / 6,261.7 | 6,259.9 / 6,262.5 | 6,168.8 / 6,171.9 | 6,004.0 / 6,008.6 | 5,789.6 / 5,794.5 | 5,527.8 / 5,533.1 | 4,129.6 / 4,135.7 | 2,931.8 / 2,937.5 | 1,280.6 / 1,285.2 |
| NDC | 6,948.2 / 6,948.5 | 6,258.9 / 6,259.5 | 6,264.8 / 6,514.0 | 6,487.2 / 6,386.8 | 6,237.7 / 6,171.2 | 5,898.3 / 5,856.8 | 5,567.8 / 5,538.1 | 4,082.4 / 4,087.3 | 2,698.8 / 2,717.5 | 1,141.3 / 1,145.2 |
| LTS | 6,950.0 / 6,955.6 | 6,286.6 / 6,321.6 | 6,289.4 / 6,467.6 | 6,430.0 / 6,353.8 | 6,231.9 / 6,174.1 | 5,901.5 / 5,859.7 | 5,568.7 / 5,538.9 | 4,084.7 / 4,089.5 | 2,703.5 / 2,720.3 | 1,003.7 / 1,007.7 |
| OPT | 6,950.9 / 10,146.8 | 6,257.4 / 5,336.8 | 6,212.7 / 5,091.4 | 5,964.9 / 5,199.3 | 5,648.2 / 4,973.0 | 5,358.5 / 4,755.3 | 5,023.5 / 4,471.5 | 3,550.2 / 3,167.7 | 2,347.5 / 2,132.5 | 939.9 / 849.9 |
| LTSOPT | 6,949.4 / 10,146.8 | 6,263.9 / 5,336.8 | 6,221.8 / 5,091.4 | 6,353.2 / 5,199.3 | 5,919.7 / 4,973.0 | 5,515.8 / 4,755.3 | 5,086.6 / 4,471.5 | 3,434.9 / 3,167.7 | 2,222.3 / 2,132.5 | 881.0 / 849.9 |

### smoothness.csv, BAU and OPT

| model | scenario | series | rank | from | to | from value | to value | change share |
|---|---|---|---|---|---|---|---|---|
| CR_ENERGY | BAU | energy_emissions_kt | 1 | 2025 | 2026 | 1.098e+04 | 1.121e+04 | 0.02118 |
| CR_ENERGY | BAU | energy_emissions_kt | 2 | 2040 | 2041 | 1.417e+04 | 1.445e+04 | 0.019798 |
| CR_ENERGY | BAU | energy_emissions_kt | 3 | 2041 | 2042 | 1.445e+04 | 1.474e+04 | 0.019601 |
| CR_ENERGY | BAU | gen_pj_geothermal | 1 | 2024 | 2025 | 5.326 | 6.114 | 0.147994 |
| CR_ENERGY | BAU | gen_pj_geothermal | 2 | 2025 | 2026 | 6.114 | 6.283 | 0.027625 |
| CR_ENERGY | BAU | gen_pj_geothermal | 3 | 2041 | 2042 | 6.282 | 6.282 | -0.000159 |
| CR_ENERGY | BAU | gen_pj_hydro | 1 | 2024 | 2025 | 31.56 | 34.34 | 0.087843 |
| CR_ENERGY | BAU | gen_pj_hydro | 2 | 2025 | 2026 | 34.34 | 35.28 | 0.027613 |
| CR_ENERGY | BAU | gen_pj_hydro | 3 | 2026 | 2027 | 35.28 | 35.3 | 0.000329 |
| CR_ENERGY | BAU | gen_pj_oil products | 1 | 2024 | 2025 | 5.647 | 5.432 | -0.038159 |
| CR_ENERGY | BAU | gen_pj_oil products | 2 | 2027 | 2028 | 5.723 | 5.883 | 0.027958 |
| CR_ENERGY | BAU | gen_pj_oil products | 3 | 2025 | 2026 | 5.432 | 5.582 | 0.027615 |
| CR_ENERGY | BAU | gen_pj_wind | 1 | 2026 | 2027 | 5.208 | 6.362 | 0.22152 |
| CR_ENERGY | BAU | gen_pj_wind | 2 | 2027 | 2028 | 6.362 | 7.685 | 0.20796 |
| CR_ENERGY | BAU | gen_pj_wind | 3 | 2028 | 2029 | 7.685 | 8.914 | 0.159965 |
| CR_ENERGY | OPT | energy_emissions_kt | 1 | 2040 | 2041 | 5863 | 5325 | -0.091811 |
| CR_ENERGY | OPT | energy_emissions_kt | 2 | 2041 | 2042 | 5325 | 4857 | -0.087816 |
| CR_ENERGY | OPT | energy_emissions_kt | 3 | 2042 | 2043 | 4857 | 4461 | -0.08159 |
| CR_ENERGY | OPT | gen_pj_geothermal | 1 | 2024 | 2025 | 5.326 | 6.114 | 0.147994 |
| CR_ENERGY | OPT | gen_pj_geothermal | 2 | 2025 | 2026 | 6.114 | 6.283 | 0.027625 |
| CR_ENERGY | OPT | gen_pj_geothermal | 3 | 2027 | 2028 | 6.305 | 6.333 | 0.004409 |
| CR_ENERGY | OPT | gen_pj_hydro | 1 | 2024 | 2025 | 31.56 | 34.34 | 0.087833 |
| CR_ENERGY | OPT | gen_pj_hydro | 2 | 2025 | 2026 | 34.34 | 35.28 | 0.027613 |
| CR_ENERGY | OPT | gen_pj_hydro | 3 | 2026 | 2027 | 35.28 | 36.08 | 0.022651 |
| CR_ENERGY | OPT | gen_pj_oil products | 1 | 2038 | 2039 | 1.427 | 0.9628 | -0.325109 |
| CR_ENERGY | OPT | gen_pj_oil products | 2 | 2037 | 2038 | 1.877 | 1.427 | -0.240119 |
| CR_ENERGY | OPT | gen_pj_oil products | 3 | 2036 | 2037 | 2.312 | 1.877 | -0.187941 |
| CR_ENERGY | OPT | gen_pj_wind | 1 | 2027 | 2028 | 6.433 | 8.979 | 0.395828 |
| CR_ENERGY | OPT | gen_pj_wind | 2 | 2028 | 2029 | 8.979 | 11.52 | 0.282432 |
| CR_ENERGY | OPT | gen_pj_wind | 3 | 2026 | 2027 | 5.208 | 6.433 | 0.235211 |
| RD_ENERGY | BAU | energy_emissions_kt | 1 | 2024 | 2025 | 2.522e+04 | 2.904e+04 | 0.151474 |
| RD_ENERGY | BAU | energy_emissions_kt | 2 | 2029 | 2030 | 3.276e+04 | 3.396e+04 | 0.036755 |
| RD_ENERGY | BAU | energy_emissions_kt | 3 | 2025 | 2026 | 2.904e+04 | 3.01e+04 | 0.036354 |
| RD_ENERGY | BAU | gen_pj_bioenergy | 1 | 2025 | 2026 | 1.07 | 1.107 | 0.033919 |
| RD_ENERGY | BAU | gen_pj_bioenergy | 2 | 2024 | 2025 | 1.056 | 1.07 | 0.013063 |
| RD_ENERGY | BAU | gen_pj_bioenergy | 3 | 2048 | 2049 | 1.097 | 1.096 | -0.000729 |
| RD_ENERGY | BAU | gen_pj_coal and petcoke | 1 | 2025 | 2026 | 26.26 | 27.16 | 0.033924 |
| RD_ENERGY | BAU | gen_pj_coal and petcoke | 2 | 2049 | 2050 | 46.14 | 47.23 | 0.023576 |
| RD_ENERGY | BAU | gen_pj_coal and petcoke | 3 | 2048 | 2049 | 45.08 | 46.14 | 0.023566 |
| RD_ENERGY | BAU | gen_pj_hydro | 1 | 2025 | 2026 | 4.125 | 4.264 | 0.033674 |
| RD_ENERGY | BAU | gen_pj_hydro | 2 | 2024 | 2025 | 4.192 | 4.125 | -0.015984 |
| RD_ENERGY | BAU | gen_pj_hydro | 3 | 2048 | 2049 | 4.226 | 4.223 | -0.00071 |
| RD_ENERGY | BAU | gen_pj_natural gas | 1 | 2025 | 2026 | 30.56 | 31.6 | 0.033921 |
| RD_ENERGY | BAU | gen_pj_natural gas | 2 | 2049 | 2050 | 53.7 | 54.97 | 0.023577 |
| RD_ENERGY | BAU | gen_pj_natural gas | 3 | 2048 | 2049 | 52.46 | 53.7 | 0.023567 |
| RD_ENERGY | BAU | gen_pj_oil products | 1 | 2024 | 2025 | 19.62 | 24.08 | 0.227471 |
| RD_ENERGY | BAU | gen_pj_oil products | 2 | 2025 | 2026 | 24.08 | 24.9 | 0.033918 |
| RD_ENERGY | BAU | gen_pj_oil products | 3 | 2049 | 2050 | 42.31 | 43.31 | 0.023576 |
| RD_ENERGY | BAU | gen_pj_solar | 1 | 2026 | 2027 | 8.375 | 9.346 | 0.115916 |
| RD_ENERGY | BAU | gen_pj_solar | 2 | 2027 | 2028 | 9.346 | 10.36 | 0.108059 |
| RD_ENERGY | BAU | gen_pj_solar | 3 | 2028 | 2029 | 10.36 | 11.41 | 0.102108 |
| RD_ENERGY | BAU | gen_pj_wind | 1 | 2026 | 2027 | 4.132 | 4.611 | 0.115909 |
| RD_ENERGY | BAU | gen_pj_wind | 2 | 2027 | 2028 | 4.611 | 5.109 | 0.108055 |
| RD_ENERGY | BAU | gen_pj_wind | 3 | 2028 | 2029 | 5.109 | 5.63 | 0.102098 |
| RD_ENERGY | OPT | energy_emissions_kt | 1 | 2024 | 2025 | 2.523e+04 | 2.903e+04 | 0.150619 |
| RD_ENERGY | OPT | energy_emissions_kt | 2 | 2044 | 2045 | 3.305e+04 | 3.529e+04 | 0.067827 |
| RD_ENERGY | OPT | energy_emissions_kt | 3 | 2043 | 2044 | 3.124e+04 | 3.305e+04 | 0.057802 |
| RD_ENERGY | OPT | gen_pj_bioenergy | 1 | 2025 | 2026 | 1.07 | 1.107 | 0.033919 |
| RD_ENERGY | OPT | gen_pj_bioenergy | 2 | 2026 | 2027 | 1.107 | 1.123 | 0.014822 |
| RD_ENERGY | OPT | gen_pj_bioenergy | 3 | 2024 | 2025 | 1.072 | 1.07 | -0.001306 |
| RD_ENERGY | OPT | gen_pj_coal and petcoke | 1 | 2044 | 2045 | 39.4 | 48.52 | 0.231479 |
| RD_ENERGY | OPT | gen_pj_coal and petcoke | 2 | 2043 | 2044 | 33.23 | 39.4 | 0.185416 |
| RD_ENERGY | OPT | gen_pj_coal and petcoke | 3 | 2040 | 2041 | 27.16 | 30.66 | 0.128962 |
| RD_ENERGY | OPT | gen_pj_hydro | 1 | 2026 | 2027 | 4.264 | 4.908 | 0.151109 |
| RD_ENERGY | OPT | gen_pj_hydro | 2 | 2027 | 2028 | 4.908 | 5.552 | 0.131252 |
| RD_ENERGY | OPT | gen_pj_hydro | 3 | 2028 | 2029 | 5.552 | 6.197 | 0.116042 |
| RD_ENERGY | OPT | gen_pj_natural gas | 1 | 2033 | 2034 | 59.17 | 66.37 | 0.121574 |
| RD_ENERGY | OPT | gen_pj_natural gas | 2 | 2032 | 2033 | 53.15 | 59.17 | 0.113372 |
| RD_ENERGY | OPT | gen_pj_natural gas | 3 | 2029 | 2030 | 41.12 | 44.94 | 0.092936 |
| RD_ENERGY | OPT | gen_pj_oil products | 1 | 2040 | 2041 | 2.288 | 0 | -1.0 |
| RD_ENERGY | OPT | gen_pj_oil products | 2 | 2039 | 2040 | 4.471 | 2.288 | -0.488246 |
| RD_ENERGY | OPT | gen_pj_oil products | 3 | 2038 | 2039 | 6.552 | 4.471 | -0.317648 |
| RD_ENERGY | OPT | gen_pj_solar | 1 | 2026 | 2027 | 8.63 | 10.28 | 0.191191 |
| RD_ENERGY | OPT | gen_pj_solar | 2 | 2027 | 2028 | 10.28 | 12.07 | 0.173734 |
| RD_ENERGY | OPT | gen_pj_solar | 3 | 2028 | 2029 | 12.07 | 13.82 | 0.145142 |
| RD_ENERGY | OPT | gen_pj_wind | 1 | 2038 | 2039 | 4.529 | 7.384 | 0.63033 |
| RD_ENERGY | OPT | gen_pj_wind | 2 | 2039 | 2040 | 7.384 | 10.24 | 0.386627 |
| RD_ENERGY | OPT | gen_pj_wind | 3 | 2040 | 2041 | 10.24 | 13.09 | 0.278826 |
| ECU_Energy | BAU | energy_emissions_kt | 1 | 2024 | 2025 | 3.075e+04 | 3.367e+04 | 0.095159 |
| ECU_Energy | BAU | energy_emissions_kt | 2 | 2025 | 2026 | 3.367e+04 | 3.109e+04 | -0.0768 |
| ECU_Energy | BAU | energy_emissions_kt | 3 | 2028 | 2029 | 3.087e+04 | 3.243e+04 | 0.05049 |
| ECU_Energy | BAU | gen_pj_bioenergy | 1 | 2024 | 2025 | 1.815 | 5.968 | 2.288714 |
| ECU_Energy | BAU | gen_pj_bioenergy | 2 | 2049 | 2050 | 5.756 | 5.695 | -0.01065 |
| ECU_Energy | BAU | gen_pj_bioenergy | 3 | 2037 | 2038 | 5.89 | 5.838 | -0.008829 |
| ECU_Energy | BAU | gen_pj_hydro | 1 | 2024 | 2025 | 96.96 | 91.05 | -0.060984 |
| ECU_Energy | BAU | gen_pj_hydro | 2 | 2026 | 2027 | 91.03 | 92.18 | 0.012653 |
| ECU_Energy | BAU | gen_pj_hydro | 3 | 2035 | 2036 | 91.65 | 91.09 | -0.006052 |
| ECU_Energy | BAU | gen_pj_natural gas | 1 | 2024 | 2025 | 4.001 | 6.7 | 0.674874 |
| ECU_Energy | BAU | gen_pj_natural gas | 2 | 2035 | 2036 | 7.263 | 7.458 | 0.026863 |
| ECU_Energy | BAU | gen_pj_natural gas | 3 | 2027 | 2028 | 6.835 | 6.933 | 0.014383 |
| ECU_Energy | BAU | gen_pj_oil products | 1 | 2024 | 2025 | 23.79 | 24.65 | 0.036039 |
| ECU_Energy | BAU | gen_pj_oil products | 2 | 2035 | 2036 | 26.1 | 26.38 | 0.010967 |
| ECU_Energy | BAU | gen_pj_oil products | 3 | 2033 | 2034 | 25.67 | 25.95 | 0.010909 |
| ECU_Energy | BAU | gen_pj_solar | 1 | 2025 | 2026 | 0.5144 | 1.211 | 1.354782 |
| ECU_Energy | BAU | gen_pj_solar | 2 | 2027 | 2028 | 2.041 | 3.979 | 0.950017 |
| ECU_Energy | BAU | gen_pj_solar | 3 | 2026 | 2027 | 1.211 | 2.041 | 0.684719 |
| ECU_Energy | BAU | gen_pj_wind | 1 | 2027 | 2028 | 1.134 | 2.21 | 0.949369 |
| ECU_Energy | BAU | gen_pj_wind | 2 | 2026 | 2027 | 0.682 | 1.134 | 0.662317 |
| ECU_Energy | BAU | gen_pj_wind | 3 | 2029 | 2030 | 2.895 | 3.976 | 0.373398 |
| ECU_Energy | OPT | energy_emissions_kt | 1 | 2024 | 2025 | 3.075e+04 | 3.369e+04 | 0.09582 |
| ECU_Energy | OPT | energy_emissions_kt | 2 | 2025 | 2026 | 3.369e+04 | 3.11e+04 | -0.076902 |
| ECU_Energy | OPT | energy_emissions_kt | 3 | 2028 | 2029 | 3.032e+04 | 3.158e+04 | 0.041517 |
| ECU_Energy | OPT | gen_pj_bioenergy | 1 | 2024 | 2025 | 1.815 | 5.931 | 2.268213 |
| ECU_Energy | OPT | gen_pj_bioenergy | 2 | 2035 | 2036 | 5.867 | 5.701 | -0.028411 |
| ECU_Energy | OPT | gen_pj_bioenergy | 3 | 2036 | 2037 | 5.701 | 5.854 | 0.026856 |
| ECU_Energy | OPT | gen_pj_hydro | 1 | 2024 | 2025 | 96.96 | 90.92 | -0.062334 |
| ECU_Energy | OPT | gen_pj_hydro | 2 | 2026 | 2027 | 90.9 | 94.06 | 0.034742 |
| ECU_Energy | OPT | gen_pj_hydro | 3 | 2035 | 2036 | 101.4 | 103.7 | 0.022734 |
| ECU_Energy | OPT | gen_pj_natural gas | 1 | 2024 | 2025 | 4.001 | 6.7 | 0.674874 |
| ECU_Energy | OPT | gen_pj_natural gas | 2 | 2027 | 2028 | 7.62 | 8.799 | 0.154672 |
| ECU_Energy | OPT | gen_pj_natural gas | 3 | 2028 | 2029 | 8.799 | 9.956 | 0.13151 |
| ECU_Energy | OPT | gen_pj_oil products | 1 | 2040 | 2041 | 2.352 | 0.6695 | -0.715373 |
| ECU_Energy | OPT | gen_pj_oil products | 2 | 2039 | 2040 | 3.594 | 2.352 | -0.345575 |
| ECU_Energy | OPT | gen_pj_oil products | 3 | 2038 | 2039 | 5.355 | 3.594 | -0.328846 |
| ECU_Energy | OPT | gen_pj_solar | 1 | 2025 | 2026 | 0.5144 | 1.211 | 1.354977 |
| ECU_Energy | OPT | gen_pj_solar | 2 | 2027 | 2028 | 1.821 | 3.3 | 0.812799 |
| ECU_Energy | OPT | gen_pj_solar | 3 | 2026 | 2027 | 1.211 | 1.821 | 0.502807 |
| ECU_Energy | OPT | gen_pj_wind | 1 | 2027 | 2028 | 1.068 | 1.925 | 0.802772 |
| ECU_Energy | OPT | gen_pj_wind | 2 | 2026 | 2027 | 0.6821 | 1.068 | 0.56546 |
| ECU_Energy | OPT | gen_pj_wind | 3 | 2029 | 2030 | 2.326 | 2.889 | 0.242057 |
| GUA_ENERGY | BAU | energy_emissions_kt | 1 | 2024 | 2025 | 2.173e+04 | 2.347e+04 | 0.080454 |
| GUA_ENERGY | BAU | energy_emissions_kt | 2 | 2025 | 2026 | 2.347e+04 | 2.518e+04 | 0.072777 |
| GUA_ENERGY | BAU | energy_emissions_kt | 3 | 2030 | 2031 | 2.894e+04 | 3.098e+04 | 0.070358 |
| GUA_ENERGY | BAU | gen_pj_bioenergy | 1 | 2025 | 2026 | 6.162 | 6.698 | 0.087023 |
| GUA_ENERGY | BAU | gen_pj_bioenergy | 2 | 2024 | 2025 | 6.728 | 6.162 | -0.084226 |
| GUA_ENERGY | BAU | gen_pj_bioenergy | 3 | 2045 | 2046 | 6.639 | 6.901 | 0.039434 |
| GUA_ENERGY | BAU | gen_pj_coal and petcoke | 1 | 2029 | 2030 | 16.44 | 10.34 | -0.370946 |
| GUA_ENERGY | BAU | gen_pj_coal and petcoke | 2 | 2030 | 2031 | 10.34 | 12.19 | 0.17923 |
| GUA_ENERGY | BAU | gen_pj_coal and petcoke | 3 | 2024 | 2025 | 12.1 | 13.86 | 0.145387 |
| GUA_ENERGY | BAU | gen_pj_geothermal | 1 | 2029 | 2030 | 1.118 | 3.049 | 1.726744 |
| GUA_ENERGY | BAU | gen_pj_geothermal | 2 | 2039 | 2040 | 5.252 | 9.764 | 0.859033 |
| GUA_ENERGY | BAU | gen_pj_geothermal | 3 | 2033 | 2034 | 3.046 | 5.253 | 0.724491 |
| GUA_ENERGY | BAU | gen_pj_hydro | 1 | 2029 | 2030 | 21.3 | 22.62 | 0.062042 |
| GUA_ENERGY | BAU | gen_pj_hydro | 2 | 2024 | 2025 | 19.34 | 20.36 | 0.052693 |
| GUA_ENERGY | BAU | gen_pj_hydro | 3 | 2028 | 2029 | 20.48 | 21.3 | 0.039949 |
| GUA_ENERGY | BAU | gen_pj_natural gas | 1 | 2029 | 2030 | 0.8041 | 7.019 | 7.729138 |
| GUA_ENERGY | BAU | gen_pj_natural gas | 2 | 2039 | 2040 | 7.297 | 10.03 | 0.374585 |
| GUA_ENERGY | BAU | gen_pj_natural gas | 3 | 2045 | 2046 | 10.03 | 10.43 | 0.039434 |
| GUA_ENERGY | BAU | gen_pj_oil products | 1 | 2029 | 2030 | 2.504 | 1.575 | -0.370937 |
| GUA_ENERGY | BAU | gen_pj_oil products | 2 | 2030 | 2031 | 1.575 | 1.857 | 0.17914 |
| GUA_ENERGY | BAU | gen_pj_oil products | 3 | 2034 | 2035 | 2.136 | 2.465 | 0.154213 |
| GUA_ENERGY | BAU | gen_pj_solar | 1 | 2027 | 2028 | 1.456 | 3.244 | 1.228672 |
| GUA_ENERGY | BAU | gen_pj_solar | 2 | 2032 | 2033 | 4.562 | 6.216 | 0.362606 |
| GUA_ENERGY | BAU | gen_pj_solar | 3 | 2039 | 2040 | 8.367 | 6.268 | -0.250869 |
| GUA_ENERGY | BAU | gen_pj_wind | 1 | 2040 | 2041 | 2.226 | 3.481 | 0.564207 |
| GUA_ENERGY | BAU | gen_pj_wind | 2 | 2031 | 2032 | 1.432 | 2.227 | 0.554741 |
| GUA_ENERGY | BAU | gen_pj_wind | 3 | 2037 | 2038 | 2.268 | 3.486 | 0.537213 |
| GUA_ENERGY | OPT | energy_emissions_kt | 1 | 2024 | 2025 | 2.173e+04 | 2.347e+04 | 0.080454 |
| GUA_ENERGY | OPT | energy_emissions_kt | 2 | 2025 | 2026 | 2.347e+04 | 2.526e+04 | 0.076001 |
| GUA_ENERGY | OPT | energy_emissions_kt | 3 | 2042 | 2043 | 2.982e+04 | 3.173e+04 | 0.063975 |
| GUA_ENERGY | OPT | gen_pj_bioenergy | 1 | 2025 | 2026 | 6.162 | 6.696 | 0.086698 |
| GUA_ENERGY | OPT | gen_pj_bioenergy | 2 | 2024 | 2025 | 6.728 | 6.162 | -0.084226 |
| GUA_ENERGY | OPT | gen_pj_bioenergy | 3 | 2047 | 2048 | 7.16 | 7.442 | 0.039327 |
| GUA_ENERGY | OPT | gen_pj_coal and petcoke | 1 | 2041 | 2042 | 0 | 1.302 | from 0 |
| GUA_ENERGY | OPT | gen_pj_coal and petcoke | 2 | 2042 | 2043 | 1.302 | 4.555 | 2.497697 |
| GUA_ENERGY | OPT | gen_pj_coal and petcoke | 3 | 2040 | 2041 | 1.491 | 0 | -1.0 |
| GUA_ENERGY | OPT | gen_pj_geothermal | 1 | 2029 | 2030 | 1.118 | 3.049 | 1.726744 |
| GUA_ENERGY | OPT | gen_pj_geothermal | 2 | 2039 | 2040 | 5.252 | 9.764 | 0.859033 |
| GUA_ENERGY | OPT | gen_pj_geothermal | 3 | 2033 | 2034 | 3.046 | 5.253 | 0.724491 |
| GUA_ENERGY | OPT | gen_pj_hydro | 1 | 2026 | 2027 | 19.87 | 25 | 0.258088 |
| GUA_ENERGY | OPT | gen_pj_hydro | 2 | 2029 | 2030 | 25.83 | 28.16 | 0.090131 |
| GUA_ENERGY | OPT | gen_pj_hydro | 3 | 2024 | 2025 | 19.34 | 20.36 | 0.052693 |
| GUA_ENERGY | OPT | gen_pj_natural gas | 1 | 2029 | 2030 | 0.6433 | 7.019 | 9.911083 |
| GUA_ENERGY | OPT | gen_pj_natural gas | 2 | 2039 | 2040 | 7.297 | 10.03 | 0.374585 |
| GUA_ENERGY | OPT | gen_pj_natural gas | 3 | 2045 | 2046 | 10.03 | 10.43 | 0.039434 |
| GUA_ENERGY | OPT | gen_pj_oil products | 1 | 2029 | 2030 | 2.003 | 1.155 | -0.42338 |
| GUA_ENERGY | OPT | gen_pj_oil products | 2 | 2033 | 2034 | 1.116 | 0.9968 | -0.10713 |
| GUA_ENERGY | OPT | gen_pj_oil products | 3 | 2024 | 2025 | 1.929 | 2.111 | 0.094307 |
| GUA_ENERGY | OPT | gen_pj_solar | 1 | 2026 | 2027 | 1.241 | 6.09 | 3.905986 |
| GUA_ENERGY | OPT | gen_pj_solar | 2 | 2027 | 2028 | 6.09 | 10.58 | 0.737381 |
| GUA_ENERGY | OPT | gen_pj_solar | 3 | 2028 | 2029 | 10.58 | 15.07 | 0.424421 |
| GUA_ENERGY | OPT | gen_pj_wind | 1 | 2026 | 2027 | 1.444 | 4.261 | 1.950966 |
| GUA_ENERGY | OPT | gen_pj_wind | 2 | 2027 | 2028 | 4.261 | 6.729 | 0.579291 |
| GUA_ENERGY | OPT | gen_pj_wind | 3 | 2031 | 2032 | 8.133 | 9.748 | 0.19865 |
| HON_ENERGY | BAU | energy_emissions_kt | 1 | 2025 | 2026 | 1.102e+04 | 1.151e+04 | 0.044446 |
| HON_ENERGY | BAU | energy_emissions_kt | 2 | 2027 | 2028 | 1.178e+04 | 1.208e+04 | 0.025168 |
| HON_ENERGY | BAU | energy_emissions_kt | 3 | 2028 | 2029 | 1.208e+04 | 1.238e+04 | 0.02479 |
| HON_ENERGY | BAU | gen_pj_bioenergy | 1 | 2024 | 2025 | 2.49 | 3.225 | 0.295441 |
| HON_ENERGY | BAU | gen_pj_bioenergy | 2 | 2026 | 2027 | 3.213 | 3.295 | 0.025394 |
| HON_ENERGY | BAU | gen_pj_bioenergy | 3 | 2038 | 2039 | 3.295 | 3.311 | 0.004704 |
| HON_ENERGY | BAU | gen_pj_coal and petcoke | 1 | 2025 | 2026 | 2.93 | 3.131 | 0.06871 |
| HON_ENERGY | BAU | gen_pj_coal and petcoke | 2 | 2024 | 2025 | 3.139 | 2.93 | -0.066618 |
| HON_ENERGY | BAU | gen_pj_coal and petcoke | 3 | 2027 | 2028 | 3.199 | 3.282 | 0.025944 |
| HON_ENERGY | BAU | gen_pj_geothermal | 1 | 2024 | 2025 | 1.097 | 1.347 | 0.227517 |
| HON_ENERGY | BAU | gen_pj_geothermal | 2 | 2025 | 2026 | 1.347 | 1.366 | 0.013658 |
| HON_ENERGY | BAU | gen_pj_geothermal | 3 | 2026 | 2027 | 1.366 | 1.366 | 0.0 |
| HON_ENERGY | BAU | gen_pj_hydro | 1 | 2025 | 2026 | 14 | 13.68 | -0.022851 |
| HON_ENERGY | BAU | gen_pj_hydro | 2 | 2024 | 2025 | 13.8 | 14 | 0.013903 |
| HON_ENERGY | BAU | gen_pj_hydro | 3 | 2046 | 2047 | 13.67 | 13.67 | -0.000263 |
| HON_ENERGY | BAU | gen_pj_oil products | 1 | 2025 | 2026 | 16.75 | 18.24 | 0.088996 |
| HON_ENERGY | BAU | gen_pj_oil products | 2 | 2024 | 2025 | 17.28 | 16.75 | -0.030482 |
| HON_ENERGY | BAU | gen_pj_oil products | 3 | 2027 | 2028 | 18.64 | 19.12 | 0.025948 |
| HON_ENERGY | BAU | gen_pj_solar | 1 | 2024 | 2025 | 4.133 | 5.215 | 0.261771 |
| HON_ENERGY | BAU | gen_pj_solar | 2 | 2027 | 2028 | 5.813 | 6.574 | 0.130825 |
| HON_ENERGY | BAU | gen_pj_solar | 3 | 2028 | 2029 | 6.574 | 7.341 | 0.116694 |
| HON_ENERGY | BAU | gen_pj_wind | 1 | 2024 | 2025 | 2.4 | 3.271 | 0.363186 |
| HON_ENERGY | BAU | gen_pj_wind | 2 | 2027 | 2028 | 3.744 | 4.237 | 0.131765 |
| HON_ENERGY | BAU | gen_pj_wind | 3 | 2026 | 2027 | 3.312 | 3.744 | 0.130204 |
| HON_ENERGY | OPT | energy_emissions_kt | 1 | 2025 | 2026 | 1.102e+04 | 1.151e+04 | 0.044491 |
| HON_ENERGY | OPT | energy_emissions_kt | 2 | 2049 | 2050 | 1.03e+04 | 1.051e+04 | 0.020108 |
| HON_ENERGY | OPT | energy_emissions_kt | 3 | 2047 | 2048 | 9973 | 1.014e+04 | 0.017206 |
| HON_ENERGY | OPT | gen_pj_bioenergy | 1 | 2024 | 2025 | 2.49 | 3.225 | 0.295441 |
| HON_ENERGY | OPT | gen_pj_bioenergy | 2 | 2026 | 2027 | 3.213 | 3.322 | 0.033734 |
| HON_ENERGY | OPT | gen_pj_bioenergy | 3 | 2025 | 2026 | 3.225 | 3.213 | -0.003597 |
| HON_ENERGY | OPT | gen_pj_coal and petcoke | 1 | 2049 | 2050 | 3.131 | 2.85 | -0.089652 |
| HON_ENERGY | OPT | gen_pj_coal and petcoke | 2 | 2025 | 2026 | 2.93 | 3.131 | 0.06871 |
| HON_ENERGY | OPT | gen_pj_coal and petcoke | 3 | 2024 | 2025 | 3.139 | 2.93 | -0.066618 |
| HON_ENERGY | OPT | gen_pj_geothermal | 1 | 2024 | 2025 | 1.097 | 1.347 | 0.227517 |
| HON_ENERGY | OPT | gen_pj_geothermal | 2 | 2025 | 2026 | 1.347 | 1.366 | 0.013658 |
| HON_ENERGY | OPT | gen_pj_geothermal | 3 | 2026 | 2027 | 1.366 | 1.366 | 0.0 |
| HON_ENERGY | OPT | gen_pj_hydro | 1 | 2025 | 2026 | 14.19 | 13.68 | -0.036605 |
| HON_ENERGY | OPT | gen_pj_hydro | 2 | 2024 | 2025 | 13.8 | 14.19 | 0.028377 |
| HON_ENERGY | OPT | gen_pj_hydro | 3 | 2026 | 2027 | 13.68 | 13.68 | 0.0 |
| HON_ENERGY | OPT | gen_pj_natural gas | 1 | 2049 | 2050 | 0.1189 | 1.292 | 9.86291 |
| HON_ENERGY | OPT | gen_pj_natural gas | 2 | 2039 | 2040 | 0.6333 | 1.522 | 1.403758 |
| HON_ENERGY | OPT | gen_pj_natural gas | 3 | 2040 | 2041 | 1.522 | 2.627 | 0.72535 |
| HON_ENERGY | OPT | gen_pj_oil products | 1 | 2040 | 2041 | 1.645 | 0 | -1.0 |
| HON_ENERGY | OPT | gen_pj_oil products | 2 | 2039 | 2040 | 3.341 | 1.645 | -0.507543 |
| HON_ENERGY | OPT | gen_pj_oil products | 3 | 2038 | 2039 | 5.108 | 3.341 | -0.345993 |
| HON_ENERGY | OPT | gen_pj_solar | 1 | 2027 | 2028 | 5.718 | 7.982 | 0.395838 |
| HON_ENERGY | OPT | gen_pj_solar | 2 | 2024 | 2025 | 4.133 | 5.015 | 0.213429 |
| HON_ENERGY | OPT | gen_pj_solar | 3 | 2028 | 2029 | 7.982 | 9.494 | 0.189436 |
| HON_ENERGY | OPT | gen_pj_wind | 1 | 2026 | 2027 | 3.312 | 4.714 | 0.423094 |
| HON_ENERGY | OPT | gen_pj_wind | 2 | 2024 | 2025 | 2.4 | 3.271 | 0.363186 |
| HON_ENERGY | OPT | gen_pj_wind | 3 | 2027 | 2028 | 4.714 | 6.115 | 0.297306 |
| JAM_ENERGY | BAU | energy_emissions_kt | 1 | 2025 | 2026 | 5470 | 5647 | 0.032303 |
| JAM_ENERGY | BAU | energy_emissions_kt | 2 | 2027 | 2028 | 5710 | 5568 | -0.024835 |
| JAM_ENERGY | BAU | energy_emissions_kt | 3 | 2024 | 2025 | 5352 | 5470 | 0.022143 |
| JAM_ENERGY | BAU | gen_pj_hydro | 1 | 2032 | 2033 | 0.9812 | 1.001 | 0.020077 |
| JAM_ENERGY | BAU | gen_pj_hydro | 2 | 2042 | 2043 | 0.9812 | 1.001 | 0.020077 |
| JAM_ENERGY | BAU | gen_pj_hydro | 3 | 2041 | 2042 | 1.001 | 0.9812 | -0.019682 |
| JAM_ENERGY | BAU | gen_pj_natural gas | 1 | 2027 | 2028 | 8.789 | 7.997 | -0.090121 |
| JAM_ENERGY | BAU | gen_pj_natural gas | 2 | 2026 | 2027 | 9.136 | 8.789 | -0.03797 |
| JAM_ENERGY | BAU | gen_pj_natural gas | 3 | 2024 | 2025 | 9.38 | 9.039 | -0.036375 |
| JAM_ENERGY | BAU | gen_pj_oil products | 1 | 2024 | 2025 | 4.021 | 4.987 | 0.240146 |
| JAM_ENERGY | BAU | gen_pj_oil products | 2 | 2027 | 2028 | 4.849 | 4.412 | -0.090116 |
| JAM_ENERGY | BAU | gen_pj_oil products | 3 | 2026 | 2027 | 5.041 | 4.849 | -0.037952 |
| JAM_ENERGY | BAU | gen_pj_solar | 1 | 2027 | 2028 | 1.005 | 2.345 | 1.332637 |
| JAM_ENERGY | BAU | gen_pj_solar | 2 | 2026 | 2027 | 0.4962 | 1.005 | 1.025998 |
| JAM_ENERGY | BAU | gen_pj_solar | 3 | 2040 | 2041 | 2.443 | 2.608 | 0.067289 |
| JAM_ENERGY | BAU | gen_pj_wind | 1 | 2045 | 2046 | 1.038 | 1.12 | 0.079013 |
| JAM_ENERGY | BAU | gen_pj_wind | 2 | 2046 | 2047 | 1.12 | 1.206 | 0.077067 |
| JAM_ENERGY | BAU | gen_pj_wind | 3 | 2044 | 2045 | 0.9641 | 1.038 | 0.076444 |
| JAM_ENERGY | OPT | energy_emissions_kt | 1 | 2025 | 2026 | 5470 | 5647 | 0.032303 |
| JAM_ENERGY | OPT | energy_emissions_kt | 2 | 2028 | 2029 | 5429 | 5259 | -0.031422 |
| JAM_ENERGY | OPT | energy_emissions_kt | 3 | 2027 | 2028 | 5574 | 5429 | -0.025924 |
| JAM_ENERGY | OPT | gen_pj_hydro | 1 | 2028 | 2029 | 0.8404 | 1.03 | 0.226202 |
| JAM_ENERGY | OPT | gen_pj_hydro | 2 | 2030 | 2031 | 1.03 | 1.067 | 0.034934 |
| JAM_ENERGY | OPT | gen_pj_hydro | 3 | 2031 | 2032 | 1.067 | 1.085 | 0.017628 |
| JAM_ENERGY | OPT | gen_pj_natural gas | 1 | 2039 | 2040 | 1.234 | 0.6224 | -0.495583 |
| JAM_ENERGY | OPT | gen_pj_natural gas | 2 | 2038 | 2039 | 1.819 | 1.234 | -0.321772 |
| JAM_ENERGY | OPT | gen_pj_natural gas | 3 | 2037 | 2038 | 2.389 | 1.819 | -0.238309 |
| JAM_ENERGY | OPT | gen_pj_oil products | 1 | 2038 | 2039 | 1.004 | 0.6807 | -0.321877 |
| JAM_ENERGY | OPT | gen_pj_oil products | 2 | 2024 | 2025 | 4.021 | 4.987 | 0.240146 |
| JAM_ENERGY | OPT | gen_pj_oil products | 3 | 2037 | 2038 | 1.318 | 1.004 | -0.238276 |
| JAM_ENERGY | OPT | gen_pj_solar | 1 | 2026 | 2027 | 0.4726 | 1.504 | 2.182818 |
| JAM_ENERGY | OPT | gen_pj_solar | 2 | 2027 | 2028 | 1.504 | 2.911 | 0.935381 |
| JAM_ENERGY | OPT | gen_pj_solar | 3 | 2028 | 2029 | 2.911 | 4.318 | 0.483306 |
| JAM_TRANSPORT | BAU | energy_emissions_kt | 1 | 2024 | 2025 | 0 | 0 | 0.0 |
| JAM_TRANSPORT | BAU | energy_emissions_kt | 2 | 2025 | 2026 | 0 | 0 | 0.0 |
| JAM_TRANSPORT | BAU | energy_emissions_kt | 3 | 2026 | 2027 | 0 | 0 | 0.0 |
| JAM_TRANSPORT | OPT | energy_emissions_kt | 1 | 2024 | 2025 | 0 | 0 | 0.0 |
| JAM_TRANSPORT | OPT | energy_emissions_kt | 2 | 2025 | 2026 | 0 | 0 | 0.0 |
| JAM_TRANSPORT | OPT | energy_emissions_kt | 3 | 2026 | 2027 | 0 | 0 | 0.0 |

### Results point by check, class and model

| check | class | model | rows |
|---|---|---|---|
| X1 | WARN | CR_ENERGY | 76 |
| X1 | WARN | ECU_Energy | 126 |
| X1 | WARN | GUA_ENERGY | 193 |
| X1 | WARN | HON_ENERGY | 55 |
| X1 | WARN | JAM_ENERGY | 61 |
| X1 | WARN | RD_ENERGY | 151 |
| X3 | WARN | CR_ENERGY | 10 |
| X3 | WARN | ECU_Energy | 35 |
| X3 | WARN | RD_ENERGY | 74 |
| X6 | FAIL | ECU_Energy | 13 |
| X6 | FAIL | JAM_ENERGY | 10 |
| X6 | FAIL | RD_ENERGY | 30 |
| X8 | FAIL | CR_ENERGY | 2 |
| X9 | FAIL | JAM_ENERGY | 10 |
