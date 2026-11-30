# REPORT LAC_ENERGY_FIX (stamp 20261129T224602Z)

Pull request #22 (draft), on main after #20. The inputs of CR_ENERGY, RD_ENERGY, ECU_Energy, GUA_ENERGY, HON_ENERGY,
JAM_ENERGY and JAM_TRANSPORT now follow rule E of 29 November. The #20 check suite reports 0 FAIL for the seven
models at b1 and at final, and R4 is 0 at final. Nothing was solved: every data file was only translated with
`glpsol --check` through the check-mode wrapper.

## Result

| Point | FAIL before | FAIL after | WARN before | WARN after |
|---|---|---|---|---|
| b1 | 383 | 0 | 2956 | 1499 |
| final | 104 | 0 | 1714 | 970 |

Before is the suite on unchanged main (it equals the #20 counts for these seven models at both points); after is
this branch. `gate_counts.csv` holds the counts by point, check, class and model.

- FAIL before at b1: R5 300, R6 42, R4 11, R1 10, B5 8, B8 8, S7 4; at final: R5 104. All are gone.
- WARN after: R4 473 at b1 (history differences of the `_0` files, which `scenario_rules.py` removes before
  Stage 0 and Stage 3; R4 is 0 at final), S3 dead-end fuels, S6 unit and factor notes, R8 free unlimited sources.
  R7 untraced values fell from 1418 (b1) and 747 (final) to 0. S2 fell from 3 to 0.

Gates of step 12:

| Gate | Result |
|---|---|
| Compile diff (`compile_diff.csv`) | 35592 differences, each tied to a step; `compile_diff_unexplained.csv` is empty |
| History identical in the FINAL files (`history_identity.csv`) | 0 differences |
| LTS equals NDC through 2035 for every published lever (`lts_ndc_check.csv`) | 0 differences; the 637 rows listed are classes without a published value (GAPS) |
| Tests | test_gates.py 35 pass, test_ao_safe_save.py 5 pass, test_ao_cost_repair_manager.py 4 pass |
| `git diff --check` (CR at end of line allowed) | clean |
| Files over 50 MB | none |
| Em dashes in written files, attribution lines | none |
| `OSeMOSYS_Model.txt` and sector model folders | not touched |

Compile differences by step: Tech_Adoption 6008 (2), blends 4196 (3), storage and distributed solar 1876 (4),
distances 17634 (5), history 460 (6), discount rates and emission factors 4860 (7), scenario files 3 (8), emission
caps and build limits 555 (9). BAU changes only under steps 3 to 8.

## Rule E by country and lever

| Country | Lever | Published values loaded (value id, year, value) | NDC | LTS |
|---|---|---|---|---|
| Costa Rica | Fleet shares (Tech_Adoption) | CR-T012, T013, T015, T016, T019, T027 and others, 2030 and 2035 | exact in own-year columns, lines between, held after | equal to NDC through 2035; CR-T086 (0.95 light vehicles) and CR-T083 (0.85 buses) in 2050 |
| Costa Rica | Ethanol blend | CR-T020 0.10 (2027), CR-T021 0.15 (2030) | exact | equal to NDC |
| Costa Rica | Distributed solar | CR-T042 250 MW (2030), CR-T043 300 MW (2035) | minimum = maximum capacity | equal to NDC through 2035, 450 MW in 2050 continuing the NDC pace between CR-T042 and CR-T043 (10 MW a year) |
| Costa Rica | Storage | CR-T044 15 MW (2035), new battery technology | minimum = maximum capacity | equal to NDC |
| Costa Rica | Long-term values dated 2035 | CR-T084, CR-T085 | | not used (rule E part 5) |
| Honduras | Fleet shares | HON-T026 0.03 (2030), HON-T027 0.075, T028 0.20, T029 0.15 (2035) | exact, 2035 values in a new `v_2035` column | equal to NDC through 2035; 0.10 (2040) and 0.15 (2050) on the electric classes from the SEN electromobility strategy |
| Honduras | Biofuel blend | HON-T024 0.05 (2030) | exact | equal to NDC |
| Honduras | Storage | HON-T093 215 MW (2035) | minimum = maximum capacity | equal to NDC |
| Guatemala | Ethanol blend | GUA-T014 0.10 (from 2026, held to 2035) | exact | equal to NDC |
| Jamaica | Storage | JAM-T120 493 MW (2041) | minimum = maximum capacity, line from 2024 | equal to NDC |
| Jamaica | Renewable share | JAM-T028 0.50 (2030), JAM-T029 0.63 (2035) | 0.63 held after 2035 (rule E part 6) | 0.90, 0.95 and 1.0 (2040 to 2050) from the long-term strategy |
| Ecuador | Renewable share | ECU-T028, ECU-T030 (0.89 as published), ECU-T069, T070 (capacity) | 0.89 from 2032 (rule E part 6) | 0.89 |
| Dominican Republic | Renewable capacity | DR-T014 to T016 (2030) | as on main | as on main |
| Ecuador, Jamaica | Blend numbers | none published | ASSUMPTION rows in `blend_shares.csv`, no model technology uses them | same |

Values more ambitious than the published ones that were not used (rule E part 6):

| Country, scenario | Published share used | Capacity rule | Where |
|---|---|---|---|
| Ecuador NDC and LTS | 0.89 from 2032 (ECU-T028, ECU-T030) | reaches the cap of 1.0 (max_target_share) | `_STAGE1_OUTPUT/RENEWABLE_TARGETS.csv` |
| Jamaica NDC | 0.63 held after 2035 (JAM-T029) | a larger share in 2041 from JAM-T117 to T119 | `_STAGE1_OUTPUT/RENEWABLE_TARGETS.csv` |

The capacity-rule shares rest on Stage 0 generation, so this report names the file that holds them instead of
quoting them.

## What changed, step by step

0. Baseline: the seven models compiled on unchanged main (42 data files) and the suite run from a clean worktree
   of main; counts equal #20.
1. Long-term documents: `lts_search.csv` (Honduras and the Dominican Republic) and `third_readings.csv`. The SEN
   electromobility strategy (Honduras, 2023, official version) gives 15 percent of the fleet electric in 2050 and is
   loaded. The INTRANT plan (Dominican Republic, 2020) passes both tests but is not loaded (Decisions for Luis).
2. Tech_Adoption: Honduras 2035 values move from `v_2040` to a new `v_2035` column (the runner reads milestone
   columns from the configuration); Costa Rica LTS 2050 values from its long-term plan. 110 stored Electrical rows
   "History 2018-2024 equal to BAU" (Costa Rica 36, Guatemala 54, Honduras 20) were removed: they held road transport
   limits from an earlier compile and overrode the Tech_Adoption and distance rules.
3. Blends: one table `inputs/scenarios/blend_shares.csv` (101 rows) and one rule `lac_tables.apply_blend_rules`
   used by the five runners: mixer input ratios (1 - b, b), emission factors of the blended fuel times (1 - b),
   supply cost (1 - b) x fossil cost + b x biofuel price (`biofuel_prices.csv`, OECD-FAO). Costa Rica's diesel mixer
   took one unit of biodiesel per unit of diesel; it now takes none.
4. Storage and distributed solar: STOELE targets in Honduras and Jamaica, a 2-hour battery STOELE added to Costa
   Rica (ATB 2024 costs), PP_SPV_DG for Costa Rica. Stage 3 keeps plants with a capacity target out of the orphan
   rule.
5. Distances: Dominican buses 44000 km, Guatemala heavy freight 9000 km, Honduras tourism buses 44000 km, JAM_TRANSPORT
   cars and SUVs 20000 km (decision d).
6. History: Costa Rica PWRGEO, PWRSPVTRN, PWRWNONS and PWRFOI take the BAU limits through 2024 (6.1); the LAC_ALIGN
   history build cases are listed in GAPS with the reason no record settles each one (6.2); Jamaica T4ELE_HEA ratios
   0 to 1, so E4ELE_HEA has a producer (6.3).
7. Values that did not reach the solver: Costa Rica reads DiscountRate from `B1_Default_Param.xlsx`; Ecuador emission
   factors keep 12 digits (4 digits erased CH4 and N2O factors); Dominican discount rate 0.081 (MEPyD 2022) and
   Jamaica 0.09482 (mean of the other five).
8. Scenario folders: Costa Rica LTSOPT and JAM_TRANSPORT NDP and LTSOPT deactivated, their stray compiled data
   removed; JAM_TRANSPORT writes its B1 folder and keeps policy-only activity ratios at the BAU default in history.
9. Caps, build limits, register: Honduras r = 0.40 (below); build rate limits in released scenarios from
   `config/scenarios/rules/build_rate_limits.csv` (largest single-year additions in the national records: Dominican
   solar 269.6 MW, wind 187 MW; Honduras solar 59.9 MW, wind 50 MW, hydro 110.8 MW); locked plants after release per
   country (decision b); `scenario_difference_register.csv` (2079 groups, every one with a measure).
10. Checks: R6 rewritten for rule E, R9 (every loaded value equals the compiled value in its own year) and R10 (LTS
    never below NDC), each with a flagged and a passing test. R9 on the baseline flags the Honduras 2035 values
    placed in 2040 (49 rows; `replay_check.csv`).
11. Origins: the B1 runner rules in `config/gates/runner_rules.csv` count as origins for R7; untraced values 0.
12. Gates: the table above.

## Decision (i): what the build limits do in released scenarios

In released LTS scenarios Stage 3 frees the plant activity limits after 2035. For the Dominican Republic the sum of
the plant activity lower limits falls in 2036 to under a twentieth of its 2035 level, and 20 of 29 upper limits are
open; for Honduras the sum falls to under a third, and 13 of 20 upper limits are open. The build rate limits bound
only new capacity, one record-sized addition per technology and year; they do not bound how much of the capacity
already built runs. The dispatch of existing plants after release is left to the cost minimisation under the
emission cap.

## How Honduras r = 0.40 was reached

The brief set r = 0.47. With it, P2 (least emissions of the tightened activities against the cap) fails in 2047 to
2050: with the published fleet shares, the SEN 2050 share and the 5 percent biofuel share, the least emissions are
above the cap. `scripts/hon_r_search.py` rebuilt the cap in steps of 0.01 from 0.47 down and ran P2 on each: 0.40 is
the largest value with no P2 row (`work/hon_r_search.csv`). It is written in `scenario_values.csv` with its
ASSUMPTION sentence. P2 reads one technology at a time, so a solve may still find the cap out of reach.

## Tests run

- `py -I test_gates.py`: 35 pass (new and rewritten: R6, R9, R10).
- `py -I test_ao_safe_save.py`: 5 pass.
- `test_ao_cost_repair_manager.py` (with the temporary folder as TMP): 4 tests, OK.
- The suite at b1 and final on the baseline and on this branch, and the R9 replay on the baseline.

## Decisions for Luis

1. Honduras r = 0.40 instead of 0.47 (P2 proves 0.47 unreachable with the published transport targets).
2. The Dominican INTRANT plan of 2020 (proposed 2050 fleet targets) is not loaded: the Dominican model has no
   published NDC fleet value to start a rule E line from. Load it as the LTS fleet path, or leave it out.
3. Jamaica's discount rate is the mean of the other five by decision (e): 0.09482 after the Dominican change, not
   the 0.10262 quoted with the decision.
4. The Stage 1 and Stage 2 controller was regenerated without a solve so that rule E part 6 applies (Ecuador NDC
   and LTS, Jamaica NDC). LAC_RUN recomputes it after new Stage 0 solves.
5. Blend shares are applied as published (volume for Costa Rica and Guatemala) to energy flows; 10 percent by
   volume is about 7 percent of the energy. Keep, or convert to energy shares.
6. Fleet classes without a published value keep their stylised LTS rows, which differ from NDC through 2035.
   Set them equal to NDC through 2035, or keep.

GAPS lists every judgement call, the known-limitation candidates, what was not checked and the incidents. CHANGES
lists the changes file by file.
