# REPORT LAC_STAGE4_INPUTS 20261201T233530Z

Pull request: #30 (draft), "LAC_STAGE4_INPUTS: check fixes D1 to D4, OPT, LTS-OPT, fuel price and dry hydro cases (no
energy solve)". No energy model was solved; every energy data file was checked with `glpsol --check` only.

## Summary

| Item | Result |
|---|---|
| Step 0 baseline (head code, this job's compile) | `b1` 0 FAIL, 5,346 WARN; `final` 0 FAIL, 970 WARN; equal to the LAC_MERGE_CHECK counts in all 96 rows |
| Compile | 72 `_0` files of 24 models and 18 FINAL files written, all translated by `glpsol --check`; tracked tables the compile rewrote equal the head by key (47 of 47) |
| Suite after Part A (step 6) | `b1` 0 FAIL, 5,346 WARN; `final` 0 FAIL, 970 WARN; no count moved |
| Suite now (step 11) | `b1` 0 FAIL, 5,346 WARN; `final` with `--stage4` 0 FAIL, 1,017 WARN on the base files (47 of them JAM_TRANSPORT, newly read) and 3,715 WARN on the 77 Stage 4 files |
| Tests | `test_gates.py` 46, `test_ao_safe_save.py` 5, `test_ao_cost_repair_manager.py` 4 (now under `py -I`), `test_stage4.py` 5; all pass |
| D1 | 264 CR_IPPU keys now compared (132 for NDC, 132 for LTS: the 132 of the brief per policy scenario), all covered by the Costa Rica register (HFC measure PIUP-1); no key of any other model becomes visible |
| D2 | 1,230 register rows that named an old scenario and a model parameter: unchecked before; now 450 checked under their new name (0 stale) and 780 retired |
| D3 | no Dominican pair of values at or above 99,999 differs; R5 reports no Dominican key |
| D4 | `published_totals_comparison_all.csv` 86 rows = 55 + 10 + 11 + 10 |
| OPT | 35,654 limit keys after 2024 classed (16,710 `pin`, 18,944 `physical`), 0 without a traced origin; OPT differs from BAU in exactly the 13,797 released pin keys |
| LTS-OPT | placeholder limits on the `energy_cap` labels in all six energy models; the limit rule tested on a synthetic GLPK output |
| Fuel cases | 1,969 central rows, each with a high and a low row; 0 rows out of order |
| Dry hydro | factors 0.53 to 0.80 (Ember 2000 to 2024) |
| Static feasibility | 0 findings in any case file (P1 to P4 and B1 to B8) |
| `glpsol --check` | 95 of 95 energy-chain files translated (18 base FINAL, 14 OPT and LTSOPT, 63 case files) |

## Step 0. Tests and baseline

Tests at the head: `test_gates.py` 41 pass, `test_ao_safe_save.py` 5 pass, `test_ao_cost_repair_manager.py` 4 pass
(without `-I`; under `-I` it stopped at import).

Compile (`scripts/compile_check.py`, the #28 job's wrapper in check mode): the seven energy-chain models (A2, then B1)
and the seventeen sector models, `glpsol --check` instead of every solve the runners call (`compile_energy.csv`,
`compile_other.csv`: every data file written after the start and translated). `scripts/stage3_build2.py` then ran
`scenario_rules.py`, `stage3_apply.py --clean --uncap-pp-maxcap` and checked the 18 FINAL files (`compile_final.csv`,
18 translated; no emission cap written: `scenario_values.csv` holds none). The 90 files are kept in the temporary
folder `head`. The tracked tables the compile rewrote (47 CSV files, mostly row order) equal the head by key
(`compile_diff.csv`); two pickles changed bytes; all were restored from git.

The suite of the head (a temporary worktree of `origin/main`, so the head's own code and tables) on these files:
`b1` 0 FAIL, 5,346 WARN; `final` 0 FAIL, 970 WARN. Every row of `gate_counts.csv` (`count_head`) equals
`count_now` of `_LAC_HUB/merge_check_20261201T063558Z/gate_counts.csv`.

## Part A. The check suite

### Step 1. D1, the no-limit reading

`config/gates/no_limit_values.csv`: 276 rows. For each of the 24 models the declared default of each of the 11 limit
parameters, taken from the source the B1 runner reads (`B1_Default_Param.xlsx` sheet Default_Values for 22 runners;
`config_main_files/MOMF_B1_exp_manager.yaml` for CR_AFOLU and CR_ENERGY), and the Stage 3 open value 99999
(`uncapped_value`, `stage3_apply.py`) for TotalAnnualMaxCapacity and activity upper limits of the six Stage 3 models.
Upper-type defaults are 99999 (11 models), 9999999999 (8) or 99999999999 (5).

R4, R5 and R12 now count two values as equal only within the tolerance or when both are declared no-limit values of
the model's limit parameter; an absent key reads as the file's declared default, then the table's, then 0. No
parameter was read as 0 for lack of a declared default in any run (`no_default_read_as_0` never printed).

Rerun at `b1`: the keys the new reading makes visible, by model (`cr_ippu_d1_keys.csv`):

| Model | Scenario | Parameter | Keys | Technologies | Years | Covered by |
|---|---|---|---|---|---|---|
| CR_IPPU | NDC and LTS each | SpecifiedAnnualDemand | 44 | E5IPPUREFR_AC_HFC125, E5IPPUREFR_AC_HFC134a | 2029-2050 | `sectors_cr_20261130T070101Z` register, measure "HFC demand of refrigeration, air conditioning, fire protection, aerosols and foams of the NDC (PIUP-1)" |
| CR_IPPU | NDC and LTS each | TotalTechnologyAnnualActivityLowerLimit | 44 | REFR_AC_HFC125, REFR_AC_HFC134a | 2029-2050 | same |
| CR_IPPU | NDC and LTS each | TotalTechnologyAnnualActivityUpperLimit | 44 | REFR_AC_HFC125, REFR_AC_HFC134a | 2029-2050 | same |

So 132 keys per policy scenario, 264 in all; values 150,000 to 400,000 kg. Every key lies within a register row of
the Costa Rica job that names the measure (the rows cover 2029 to 2050 for these technologies), so R5 reports none and
no covering row had to be written. No other model gains a visible key.

### Step 2. D2, old scenario names

`config/gates/scenario_renames.csv`, 14 rows: ECU_WASTE NDCcond to NDC and NDCincond retired (#23); GUA_WASTE NDP to
NDC, NDPhigh and NDPlow retired (#25); HON_WASTE NDCcond to NDC, NDCincond retired (#27); RD_AFOLU LTSNZ retired (#24,
found in the align register beyond the brief's list); JAM_TRANSPORT NDCNEW to NDC and LTSNEW to LTS (#19), NDP and
LTS-OPT retired (#22); GUA_ENERGY LTSOPT retired (#19); CR_ENERGY LTS-OPT retired (#22).

| Model | Rows | Register rows | Before | After: renamed | After: retired |
|---|---|---|---|---|---|
| ECU_WASTE | name a model parameter | 240 | unchecked | 120, checked, 0 stale | 120 |
| GUA_WASTE | name a model parameter | 495 | unchecked | 165, checked, 0 stale | 330 |
| HON_WASTE | name a model parameter | 330 | unchecked | 165, checked, 0 stale | 165 |
| RD_AFOLU | name a model parameter | 165 | unchecked | 0 | 165 |
| GUA_ENERGY | name no model parameter | 36 | not counted | 0 | 36 |
| JAM_TRANSPORT | name no model parameter | 293 | not counted | 124 | 169 |
| CR_ENERGY | name no model parameter | 1 | not counted | 0 | 1 |

R1 unchecked counts at `b1`, head (one mixed count) against now (register rows; scenario-years; retired rows):

| Model | Head | Rows | Scenario-years | Retired |
|---|---|---|---|---|
| CR_ENERGY | 1,591 | 1,591 | 0 | 0 |
| CR_WASTE | 3 | 1 | 3 | 0 |
| RD_AFOLU | 915 | 750 | 750 | 165 |
| RD_ENERGY | 304 | 206 | 99 | 0 |
| RD_WASTE | 2 | 2 | 2 | 0 |
| ECU_Energy | 56 | 44 | 20 | 0 |
| ECU_IPPU | 101 | 101 | 101 | 0 |
| ECU_USCUSS | 416 | 416 | 416 | 0 |
| ECU_WASTE | 240 | 0 | 0 | 120 |
| GUA_ENERGY | 173 | 173 | 0 | 0 |
| GUA_WASTE | 495 | 0 | 0 | 330 |
| HON_ENERGY | 130 | 130 | 0 | 0 |
| HON_WASTE | 336 | 2 | 6 | 165 |
| JAM_ENERGY | 447 | 343 | 229 | 0 |
| other 10 models | 0 | 0 | 0 | 0 |

The renamed rows of ECU_WASTE, GUA_WASTE and HON_WASTE now find their after value in the compiled NDC file (no R1
FAIL). D2 rows at the head were 1,230 of the 5,209 unchecked items (1,065 found by LAC_MERGE_CHECK plus the 165
RD_AFOLU LTSNZ rows); none is left unchecked.

### Step 3. D3, the Dominican register

With D1 in place R5 runs on RD_AFOLU, RD_IPPU, RD_WASTE and RD_ENERGY and reports nothing. No key of these models holds
two different values both at or above 99,999 in BAU and NDC or LTS, so the skip of `dr_register.py` dropped no key on
this tree. No covering row was needed; no finding. `dr_register.py` was not edited (GAPS).

### Step 4. The merge check limitations

R7 now reports one FAIL "cannot trace: folder missing" per model and scenario whose `A2_Output_Params/<scenario>` is
missing, and no UNTRACED rows for it (test `test_R7_folder_missing_is_one_fail`). The R1 counts are printed and written
to `gate_summary.csv` by name (`r1_unchecked_register_rows`, `r1_unchecked_scenario_years`,
`r1_retired_register_rows`). `test_ao_cost_repair_manager.py` runs under `py -I` (4 pass). `PIPELINE_WORKFLOW.md`
lists the commands and the new tables.

### Step 5. D4, one comparison table

`published_totals_comparison_all.csv`: 86 rows, equal to 55 (`rules_fix2`) + 10 (`sectors_cr_fix`) + 11
(`sectors_gua_fix`) + 10 (`sectors_hon_fix`). Scope: 49 `same scope`, 4 `measure beside sector total` (DR-T038,
DR-SF-AGR, DR-T040, DR-T042), 33 without a modelled value in the origin table (scope empty). DR-SF-AGR is 29.24 kt
against the RD_AFOLU cut of 4,107.98 kt, marked beside the sector total and given no percentage.

### Step 6. Suite after Part A

`b1` 0 FAIL, 5,346 WARN; `final` 0 FAIL, 970 WARN; every count of `gate_counts.csv` equal to the head
(`count_after_part_a`). The first run gave 10 R11 FAIL on description cells this job had written (file names `.py`
and `.csv` in `emission_labels.csv`, `scenario_catalogue.csv` and `thresholds.csv`); they were reworded and the rerun
is clean. No FAIL from steps 1.5 or 3 remains.

## Part B. Stage 4 inputs

### Step 7. Design

`stage4_apply.py` holds rules only and reads `scenario_catalogue.csv` (OPT, LTSOPT, group `stage4`),
`stage4_cases.csv`, `opt_limit_classes.csv`, `no_limit_values.csv`, `fuel_prices_cases.csv`, `dry_hydro_factors.csv`
and the Stage 2 sheet FLOOR_LOWER. Base files: BAU FINAL for OPT, OPT for LTSOPT, the scenario's FINAL file for a case;
JAM_TRANSPORT (no Stage 3) starts from its compiled `_0` files. The LTS-OPT limit function reads a GLPK output with
`stage3_results.parse_glpk_output` (as `stage3_emission_cap.py`); it was tested on a synthetic output only.

### Step 8. OPT and LTS-OPT

Classification (`opt_limit_classes.csv`, 21 rules, first match; `opt_classes.csv` holds every key):

| Model | Keys after 2024 | pin | physical | pin keys changed by the release | without traced origin |
|---|---|---|---|---|---|
| CR_ENERGY | 5,590 | 3,146 | 2,444 | 2,377 | 0 |
| RD_ENERGY | 6,370 | 3,614 | 2,756 | 3,026 | 0 |
| ECU_Energy | 6,838 | 1,586 | 5,252 | 1,107 | 0 |
| GUA_ENERGY | 5,902 | 2,938 | 2,964 | 2,389 | 0 |
| HON_ENERGY | 4,940 | 2,574 | 2,366 | 2,316 | 0 |
| JAM_ENERGY | 3,193 | 620 | 2,573 | 516 | 0 |
| JAM_TRANSPORT | 2,821 | 2,232 | 589 | 2,066 | 0 |

Keys by rule: R01 residual capacity 8,147 physical; R02 and R02b hydrogen out 1,989 physical; R03 committed builds
2,053 physical; R04 build or resource limits on new capacity 26 physical; R05 frozen output of locked plants (biomass,
biogas, bagasse, geothermal) 561 physical; R06 power plant lower limits 2,692 pin (released to the Stage 2
FLOOR_LOWER, frozen output and committed builds); R07 power plant upper limits 2,764 pin (released to the declared
default); R08 power plant maximum capacity 1,913 physical; R09 fleet and adoption limits of vehicle classes 11,254 pin;
R10 other supply, refining, import, network and storage bounds 4,255 physical. A pin key already at its release
value is not changed (for example a power plant maximum capacity of 99999). The classes were checked against the
suite's provenance of the BAU FINAL values: power plant pins come from the Stage 3 controller rule, vehicle pins from
Tech_Adoption, the B1 runner adoption rules and the A2 fleet tables, physical keys from A2 tables, registers, the
workbook Electrical sheet and the hydrogen rule. No key of any of the seven models has an UNTRACED origin.

Gates (`opt_gates.csv`, `ltsopt_gates.csv`): in all seven models OPT history keys equal BAU (0 differ), the keys that
differ from BAU are exactly the released pin keys (0 extra, 0 missing), EmissionsPenalty 0 everywhere. LTSOPT differs
from OPT only in AnnualEmissionLimit keys, which exist for every `energy_cap` label and year after 2024 (CR 78 on three
labels, the other five energy models 26 each; JAM_TRANSPORT none, it has no energy label) and hold the no-limit
default with a comment line marking them as written by the run; EmissionsPenalty 0.

Cost completeness (`opt_cost_completeness.csv`, findings for Luis, nothing fixed): 64 technologies that OPT frees,
with CapitalCost, FixedCost and VariableCost all 0 or absent after 2024, that produce a fuel reaching a demand.

| Kind | Count | Technologies |
|---|---|---|
| no input fuel: a free source once released | 4 | CR_ENERGY PP_WNDOFS, PP_WND_OF_H2, PP_WND_US_H2, PP_SPV_US_H2 (the last three also new R8 warnings in OPT and LTSOPT) |
| takes an input fuel (costs sit upstream) | 60 | vehicle group and class technologies: CR_ENERGY 12 (TRNBUS, TRNMIC, TRNSED and others), RD_ENERGY 13, GUA_ENERGY 10, HON_ENERGY 9 (Techs_*), ECU_Energy 2 (TRXTRAIELE, Techs_Rail), JAM_TRANSPORT 17 |

### Step 9. Fuel prices high and low

Where the central prices live (by values): the six LAC_COST_SRC jobs of 10 November built them
(`_LAC_HUB/cost_src_*/fuel_prices.csv`, rules F1 to F6; local history `_LAC_HUB/local_prices_20261109T085226Z/local_history.csv`;
ratio r per country, fuel and price point in each `fuel_prices.csv`); the LAC_OVERNIGHT_COST_RUN job (#10) wrote the
STEPS rows into `A1_Outputs/A-O_Parametrization.xlsx` sheet Primary Techs, VariableCost mode 1, with D4 (Dominican
EXTT_CRU and PRO_COA on the DIST_CRU and DIST_COA paths) and D6 (Ecuador coal on the European Union series); LAC_FIX_RUN
(#11) wrote rule R3 for Ecuador crude. The compiled values (`B1_Output_Params/BAU/VariableCost.csv`) follow the STEPS
path of their benchmark in every projected year (`fuel_case_checks.csv`), except the cells that cost write kept:
Dominican DIST_COA 2030 and DIST_FOI 2029 (and PRO_COA, which copies DIST_COA). JAM_TRANSPORT is not priced by this
build, so its cases change nothing.

WEO 2025 Table 2.3 (page 109, USD 2024 MER), three readings equal (`weo_readings.csv`):

| Benchmark | 2024 | CPS 2035 | CPS 2050 | STEPS 2035 | STEPS 2050 | NZE 2035 | NZE 2050 |
|---|---|---|---|---|---|---|---|
| IEA crude oil (USD/barrel) | 79 | 89 | 106 | 80 | 76 | 33 | 25 |
| Natural gas United States (USD/MBtu) | 2.2 | 4.5 | 5.0 | 3.9 | 4.6 | 2.1 | 2.2 |
| Steam coal European Union (USD/tonne) | 112 | 92 | 82 | 78 | 66 | 47 | 39 |

Rule: a projected year takes the central value times WEO case over WEO STEPS of the row's benchmark (linear between
2024, 2035 and 2050, flat after 2050), which is the central method with the same ratio; history and other years keep
the central value. `fuel_prices_cases.csv`: 5,907 rows (1,969 central, 1,969 high, 1,969 low; CR 270, RD 363, ECU 390,
GUA 297, HON 264, JAM 385 per case). Example 2050 diesel (USD/GJ): CR IMPPURDSL 20.49 central, 28.58 high, 6.74 low;
HON DIST_DSL 18.82, 26.25, 6.19.

Gates (`fuel_gates.csv`): every central row has a high and a low row; 398 history or unprojected rows equal central;
1,571 projected rows ordered high at or above central at or above low; 0 rows out of order
(`fuel_rows_out_of_order.csv` empty); Ecuador DIST_CRU, EXTT_CRU and T5CRUEXP on one crude factor per year and case and
T5CRUEXP equal to minus EXTT_CRU in every case (R3); the blended NDC and LTS cells (Guatemala gasoline, Honduras diesel
and gasoline) equal the blend rule on the central value, and the case files re-blend with the same shares. Join step
(`fuel_join_steps.csv`): the first projected year (2025 for 16 rows, 2026 for 44) moves by +1.0 to +4.3 percent
(high) and -2.6 to -13.0 percent (low) against central; not smoothed. Ecuador DIST_NGS has no benchmark and keeps its
central value in both cases.

Case files: `<scenario>_fuel_high_FINAL_0` and `<scenario>_fuel_low_FINAL_0` for BAU, NDC and LTS of the seven
models; only the VariableCost cells of the table differ from the base (`case_gates.csv`).

### Step 10. Dry hydro year

Dataset: Ember yearly electricity data (`release_generation_yearly_global.csv`, downloaded 1 December 2026), chosen
because it gives hydro generation and installed hydro capacity for all six countries in every year 2000 to 2024 in one
file, so no country needed the EIA data. Capacity factor = generation / (capacity x 8,760 h).

| Country | Years | Mean CF | Lowest CF | Lowest year | Factor |
|---|---|---|---|---|---|
| Costa Rica | 2000-2024 (25) | 0.4753 | 0.3781 | 2019 | 0.7955 |
| Dominican Republic | 2000-2024 (25) | 0.2980 | 0.1665 | 2001 | 0.5586 |
| Ecuador | 2000-2024 (25) | 0.5154 | 0.4022 | 2016 | 0.7805 |
| Guatemala | 2000-2024 (25) | 0.4621 | 0.3230 | 2019 | 0.6989 |
| Honduras | 2000-2024 (25) | 0.4814 | 0.3238 | 2004 | 0.6726 |
| Jamaica | 2000-2024 (25) | 0.6446 | 0.3425 | 2001 | 0.5313 |

No country has fewer than 10 years. Two lows are not only rainfall: Ecuador 2016 is the year Coca Codo Sinclair entered
(capacity 2.41 to 4.45 GW at year end), and Jamaica's capacity is printed to two decimals (0.02 to 0.03 GW), so its
yearly factors are coarse (GAPS, Known-limitation candidates).

Rule: the CapacityFactor of every hydro power plant, every time slice, every year after 2024, times the factor. Hydro
plants: CR PWRHYDDAM, PWRHYDROR; RD PPHDAM, PPHROR, PPDHYD; ECU PPHD, PPIHD and the ten PPHDAM* and PPHROR* plants; GUA,
HON and JAM PPHDAM, PPHROR. Every one has CapacityFactor rows, so none took the parameter default. JAM_TRANSPORT has no
hydro plant. Gates (`case_gates.csv`): only hydro CapacityFactor cells after 2024 differ from the base.

Static feasibility (step 10.5): the suite at `final --stage4` ran S, B and P checks (P1 to P4 and B1 to B8) on every
case file: no B or P row in any file, base or case. Findings per case: fuel_high 0, fuel_low 0, dry_hydro 0. The
hydro lower limits stay reachable under the dry factor because hydro capacity can still be added (maximum capacity
open in Stage 3), which the static check counts; whether the run builds it is a cost result for LAC_RUN.

### Step 11. Suite and tests

`py -I gates --point final --stage4`: 0 FAIL. On the base files 1,017 WARN (970 of the six Stage 3 models as before,
47 of JAM_TRANSPORT, whose compiled files the suite now reads at `final`: S3 32, R8 11, S6 4). On the 81 Stage 4 files
3,715 WARN, the structural S3, S6 and R8 warnings their base files already carry, plus 3 R8 in OPT and 3 in LTSOPT
(the Costa Rica plants above). R5 finds every Stage 4 difference in the job's register rows (988 rows written from
the Stage 4 rules), R4 finds no history difference, R7 no UNTRACED value. `b1`: 0 FAIL, 5,346 WARN. Tests: 46, 5, 4 and
5 pass. `py -I gates/models_table.py --check` exits 0 (no B1 configuration changed).

## `glpsol --check` per file

Every file was translated and its problem generated by `glpsol --check` (no solve), through the check-mode wrapper; per file in `glpsol_check_all.csv` (rows, columns and seconds in the detail column).

| Model | Base FINAL translated | Stage 4 files translated | Not translated |
|---|---|---|---|
| CR_ENERGY | 3 | 11 | 0 |
| ECU_Energy | 3 | 11 | 0 |
| GUA_ENERGY | 3 | 11 | 0 |
| HON_ENERGY | 3 | 11 | 0 |
| JAM_ENERGY | 3 | 11 | 0 |
| JAM_TRANSPORT | 0 | 11 | 0 |
| RD_ENERGY | 3 | 11 | 0 |

Total: 95 files, 95 translated: the 18 base FINAL files (BAU, NDC, LTS of the six Stage 3 models) and 77 Stage 4 files (OPT, LTSOPT and the nine case files of BAU, NDC and LTS for each of the seven energy-chain models). The 72 compiled `_0` files of step 0 were translated by the compile itself (`compile_energy.csv`, `compile_other.csv`).
