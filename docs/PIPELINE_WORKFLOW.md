# MODELS_LAC_4 Pipeline Workflow

**Updated**: 2026-05-16
**Status**: Stage 0 ✓ → Stage 1 v15 ✓ → Stage 2 v7 ✓ → Stage 3 ✓ → Stage 4 (next)

---

## Pipeline Overview

```
Stage 0 (done)     Relaxed OSeMOSYS runs → empirical generation denominators + recommended shares
    ↓
Stage 1 v15 (done) Controller: shares (100%), lower/upper limits, policy curves
    ↓
Stage 2 v7 (done)  Research-corrected historical shares + rules-based forward rebase → final controller
    ↓
Stage 3 (done)     Patch .txt files + orphan capping + ReserveMargin + GLPK runs + results extraction
    ↓
Stage 4 (inputs)   OPT, LTS-OPT, fuel prices high and low, dry hydro year (stage4_apply.py; solved by LAC_RUN)
```

Input gates (LAC_INPUT_GATES, `FEASIBILITY_PROTOCOL.md`): run `py -I run.py check --point b1` after the A2 and B1 compile of every model, before any solve.
Run `py -I run.py check --point final` after `scenario_rules.py`, `stage3_apply.py` and the emission cap write the FINAL data files, before `clewise/pipeline/stage3_run_all.bat`.
Run `py -I run.py check --point results` after results extraction; inputs change until the b1 and final points report no FAIL, and the chain is solved once at the end.

---

## Stage 0 — Empirical Denominators (DONE)

**Purpose**: Run each country's OSeMOSYS model with relaxed electricity constraints to measure actual generation totals and historical shares.

**Scripts** (run from `MODELS_LAC_4/`):
```
py clewise/pipeline/stage0_clean.py --confirm
py clewise/pipeline/stage0_run.py
clewise/pipeline/stage0_run_all.bat
py clewise/pipeline/stage0_collect_outputs.py
py clewise/pipeline/stage0_capacity_check.py
py clewise/pipeline/stage0_recommend_shares.py
```

**Key outputs** (`results/stages/stage0/`):
- `STAGE0_RECOMMENDED_SHARES_EDITED.csv` — per-tech/year shares (column E), summing to 100%
- `EMPIRICAL_GEN__{Country}__{Scenario}_S0.csv` — total generation per year (the denominator)
- `STAGE0_CAPACITY_CEILING.csv` — production potential ceiling per tech/year
- `STAGE0_DENOMINATORS.xlsx` — empirical vs analytical comparison; **this is the authoritative demand source for Stage 2** (not sum of lower limits, which are ceiling-capped)

**Key decisions**:
- Column E (proportional capacity-based) used for all 6 countries
- Anchor year = 2024, cutoff year = 2026
- Mode = zero (lower limits zeroed 2025+, upper limits set to 9999)
- All 18 runs feasible
- Demand grows for every country (e.g., Honduras +132%, Guatemala +212% by 2050)

**Known issue**: Stage 0 NDC/LTS unconstrained runs produce inflated generation denominators due to orphan tech overproduction (e.g., Guatemala NDC 71 PJ in 2030 vs BAU 59 PJ). Stage 3 applies one rule to all six countries (orphan plants capped at 0 from 2025, zero-lower plants given upper 0); the Guatemala exception (`--skip-orphan-cap`) was removed in LAC_CLEANUP (November 2026). The row `orphan_cap_exempt_scenarios` was removed in LAC_ALIGN (November 2026): every power plant without a controller row is capped at 0 from 2025 in every country and scenario.

---

## Stage 1 v15 — Controller (DONE)

**Purpose**: Compute shares, lower limits, and upper limits for all (country, scenario, tech, year) from Stage 0 data. Single unified script.

**Scripts**:
```
py clewise/pipeline/stage1_share_analyzer_v16.py
py tests/stage1_test_v16.py
py tests/stage1_test_v16.py --skip-run
```

**Output** (`results/stages/stage1/`):
- `CONTROLLER_NEW_SCENARIOS.xlsx` — 7 sheets: README, CURRENT_SHARES, TARGET_SHARES, CURRENT_LOWER, CURRENT_UPPER, TECH_MAP, AUDIT

**Rules**:
- Historical (2018–2024): actual per-year recommended shares from Stage 0
- Plateau (2025–2026): frozen at 2024 anchor
- BAU 2027+: fossil 1%/yr decline (CR: 0%), hydro PJ freeze, NH-renewable gap-fill
- Policy: `T = max(target, BAU_RE)`, solar/wind absorb increment, biomass/geo locked at BAU
- Mincap floor: MinCapInvest × CF × AF × 31.536 from B1_Output_Params
- Targets: published values only (`inputs/scenarios/scenario_values.csv`): renewable shares as published, and published new capacity turned into a share by the capacity rule of `renewable_targets.py` (capacity x anchor-year capacity factor x 31.536, added to the anchor-year renewable generation, over the Stage 0 generation of the target year). The last target is held after its year; a country and scenario without a target takes the BAU shares. Stage 1 writes the built targets to `results/stages/stage1/RENEWABLE_TARGETS.csv`, which Stage 2, the Stage 3 results and the tests read.

**13 tests all passing.**

---

## Stage 2 v7 — Research Corrections + Forward Rebase (DONE)

**Purpose**: Apply research-corrected historical shares from per-country CSVs, then re-derive forward projections using Stage 1 rules from the corrected base. Produces the **authoritative final controller**.

### How it works

**Historical (≤2026):**
- Per-country CSVs correct shares where provided (full replacement if all techs sum to 100%, group renormalization if partial)
- Freeze propagation: if CSV ends at ≤2024, copy corrected 2024 to 2025–2026
- Years without CSV data: keep Stage 1 values

**Forward (2027+) — all from rules, all countries identical:**

| Category | Rule | Behavior |
|----------|------|----------|
| Fossil | 1%/yr decline (CR: 0%) | Share shrinks, freeing capacity |
| Hydro | PJ freeze | Absolute PJ locked at boundary; share declines as demand grows |
| Biomass/geo/biogas | PJ freeze | Same as hydro — no new plants assumed |
| Solar/wind | Gap-fill | Absorb all remaining capacity after fossil + hydro + biomass |
| Mincap floor | MinCapInvest × CF × AF × 31.536 | Per-tech minimum from B1 committed capacity; overrides rule if higher |
| Policy (NDC/LTS) | RE = max(target, BAU_RE) | Fossil compressed, solar/wind expanded to hit exact target |

**Solar/wind split**: determined by mincap floors (B1 committed capacity) where available; falls back to proportional from boundary (2026) shares where MinCapInvest = 0.

**Total generation**: read from `STAGE0_DENOMINATORS.xlsx` (Empirical_Gen_PJ). NOT from sum of lower limits (those are ceiling-capped and underestimate demand).

### Scripts

```
py clewise/pipeline/stage2_apply_v2.py --root . --stage0-denom results/stages/stage0\STAGE0_DENOMINATORS.xlsx
py tests/stage2_test_v2.py --stage0-denom results/stages/stage0\STAGE0_DENOMINATORS.xlsx
```

### Output

`results/stages/stage2/CONTROLLER_NEW_SCENARIOS.xlsx`: same 7-sheet format as Stage 1, source column = "s2v2"

### Test results (7/7 hard PASS)

### RE trajectory (final — matches Stage 3 solver output)

```
             Country Scenario   2024   2030   2035   2050
           CostaRica      BAU  89.4%  89.4%  89.4%  89.4%
           CostaRica   NDC  89.4%  89.7%  90.0%  90.0%
           CostaRica   LTS  89.4%  93.7%  99.0%  99.0%
   DominicanRepublic      BAU  15.9%  19.2%  23.1%  33.9%
   DominicanRepublic   NDC  15.9%  42.1%  75.0%  75.0%
   DominicanRepublic   LTS  15.9%  42.1%  75.0%  99.0%
             Ecuador      BAU  75.7%  76.6%  77.8%  80.9%
             Ecuador   NDC  75.7%  77.6%  80.0%  80.9%
             Ecuador   LTS  75.7%  77.6%  80.0%  99.0%
           Guatemala      BAU  63.4%  52.3%  57.1%  64.0%
           Guatemala   NDC  63.4%  68.6%  75.0%  75.0%
           Guatemala   LTS  63.4%  68.6%  75.0%  99.0%
            Honduras      BAU  59.6%  56.9%  59.0%  64.7%
            Honduras   NDC  59.6%  64.7%  75.0%  75.0%
            Honduras   LTS  59.6%  64.7%  75.0%  99.0%
             Jamaica      BAU  10.0%  13.5%  17.8%  29.3%
             Jamaica   NDC  10.0%  38.9%  75.0%  75.0%
             Jamaica   LTS  10.0%  38.9%  75.0%  99.0%
```

---

## Stage 3 — Patch .txt + GLPK Runs + Results Extraction (DONE)

**Purpose**: Patch GLPK .txt data files with Stage 2 controller values (lower/upper activity limits, ReserveMargin), solve all 18 scenarios, extract and validate results.

### Exact reproduction command

```batch
REM From MODELS_LAC_4/ in Anaconda prompt:
py clewise/pipeline/stage3_apply.py --root . --clean --uncap-pp-maxcap
py tests/stage3_test.py --root .
clewise/pipeline/stage3_run_all.bat BAU
py clewise/pipeline/stage3_apply.py --root . --hold-base-builds
py -I run.py check --point final
clewise/pipeline/stage3_run_all.bat NDC LTS
py clewise/pipeline/stage3_emission_cap.py --root .
py clewise/pipeline/stage3_results.py --root .
```

Run order (LAC_RUN_FIX2, decision F1 of 7 December 2026): BAU FINAL is solved first; `--hold-base-builds` then gives
the NDC and LTS FINAL files the solved BAU new capacity of every technology through `scenario_start_year` (rule 8 of
`stage4_apply.py`, `hold_base`); the check suite at the final point runs before the NDC and LTS solves.
`clewise/pipeline/stage3_run_all.bat` solves only the scenarios it is given (all without arguments).

### What stage3_apply.py does

For each (country, scenario): copies `{scenario}_0/` → `{scenario}_FINAL_0/`, renames .txt, then patches:

1. **LowerLimit**: PP/PWR techs from 2025+ replaced with controller CURRENT_LOWER values
2. **UpperLimit**: always lower × 1.05 (controller uppers ignored as stale Stage 1 values); zero-lower techs get upper=0
3. **Orphan PP techs** (in model but not in controller): detected via comprehensive scan of all param blocks; lower=0, upper=0 from 2025+, in every country and scenario.
4. **TotalAnnualMaxCapacity**: PP techs set to 99999 (`--uncap-pp-maxcap`)
5. **ReserveMargin**: 1.15 flat, plain tuple format
6. **ReserveMarginTagFuel**: generation electricity fuel tagged=1
7. **ReserveMarginTagTechnology**: all firm generators tagged=1; solar/wind excluded

Preserves CRLF line endings, historical years (≤2024), non-PP techs.

### Key flags

| Flag | Effect | Why |
|------|--------|-----|
| `--clean` | Deletes and recreates _FINAL_0 folders from untouched _0 originals | Fresh slate on re-runs |
| `--uncap-pp-maxcap` | Sets TotalAnnualMaxCapacity to 99999 for PP techs | Prevents capacity ceilings conflicting with new activity limits |

### Guatemala exception: what remains and its history

Stage 3 applies one rule to all six countries (orphan plants capped at 0 from 2025, zero-lower plants given upper 0); the Guatemala exception (`--skip-orphan-cap`) was removed in LAC_CLEANUP (November 2026). The row `orphan_cap_exempt_scenarios` was removed in LAC_ALIGN (November 2026): every power plant without a controller row is capped at 0 from 2025 in every country and scenario. The history of the exception follows.

Stage 0 unconstrained NDC/LTS runs for Guatemala produced inflated generation (orphan distributed techs overproduced), yielding denominators 20–47% above BAU:

| Year | BAU gen (PJ) | NDC gen (PJ) | LTS gen (PJ) |
|------|------|------|------|
| 2030 | 59.0 | 71.1 (+20%) | 71.0 |
| 2040 | 92.4 | 135.5 (+47%) | 168.9 |
| 2050 | 135.7 | 171.9 | 281.3 (+107%) |

Stage 2 used these inflated denominators for NDC/LTS lower limits, so lower_sum > BAU generation capacity → infeasible when orphans are capped. The `--skip-orphan-cap` flag restores Guatemala's freedom. Share validation for Guatemala is slightly looser (~1pp) as a result.

### Orphan techs detected per country

| Country | Orphans | Notes |
|---------|---------|-------|
| CostaRica | PP_SPV_DG, PP_SPV_US_H2, PP_WNDOFS, PP_WND_OF_H2, PP_WND_US_H2, PWRSPVDTR (6) | All capped to 0 |
| DominicanRepublic | PPBGS, PPGEO, PPHROR, PPPVTHYD, PPPVTS, PPWNDOFF (6) | All capped to 0 |
| Ecuador | PPWNDOFF, PPWNDONS (2) | PPPVDS was 40% overproducer; caught by zero-lower→zero-upper rule |
| Guatemala | PPPVT2 (1) | Capped to 0 in every scenario |
| Honduras | PPPVDS, PPPVT2, PPPVTS, PPWNDS (4) | All capped to 0 |
| Jamaica | PPBGS, PPGEO, PPPVD, PPPVDS, PPPVTS, PPWNDOFF, PPWNDONS (7) | PPPVD was 3.5% late-year leaker |

### Solver results: 18/18 OPTIMAL

| Country | BAU | NDC | LTS |
|---|---|---|---|
| CostaRica | ✓ 13.7s | ✓ 14.6s | ✓ 13.3s |
| DominicanRepublic | ✓ 21.2s | ✓ 22.4s | ✓ 22.4s |
| Ecuador | ✓ 12.9s | ✓ 11.7s | ✓ 11.5s |
| Guatemala | ✓ 7.5s | ✓ 10.7s | ✓ 9.2s |
| Honduras | ✓ 15.7s | ✓ 21.4s | ✓ 18.9s |
| Jamaica | ✓ 11.1s | ✓ 8.5s | ✓ 8.5s |

### Emissions divergence (MtCO2e) — confirmed working

| Country | 2050 BAU | 2050 NDC | 2050 LTS | LTS reduction |
|---------|----------|-------------|-------------|------------------|
| CostaRica | 34.0 | 27.9 | 8.4 | -75% |
| DominicanRepublic | 112.5 | 60.9 | 17.4 | -85% |
| Ecuador | 182.6 | 165.3 | 117.7 | -36% |
| Guatemala | 156.4 | 125.2 | 66.5 | -57% |
| Honduras | 59.0 | 52.5 | 23.7 | -60% |
| Jamaica | 15.3 | 11.4 | 4.7 | -69% |

### RE target validation: 24/24 PASS

| Milestone | Target | Result |
|-----------|--------|--------|
| NDC 2035 | ≥75% RE | ✓ All 6 countries (CR exceeds at 90%) |
| NDC 2050 | ≥75% RE | ✓ All 6 countries |
| LTS 2035 | ≥75% RE | ✓ All 6 countries (CR exceeds at 99%) |
| LTS 2050 | ≥99% RE | ✓ All 6 countries at exactly 99.0% |

### Share validation: 7789 pass, 189 warn, 20 fail

Thresholds: PASS ≤0.3pp, WARN 0.3–1pp, FAIL >1pp. All 20 failures are 1.0–1.2pp — Jamaica PPPVT mid-years (solver favoring cheap solar within 5% headroom) and Guatemala PPHDAM/PPPVD (orphan-skip tradeoff). Acceptable for publication — total RE share hits targets exactly.

### Scripts

| Script | Purpose | Command |
|--------|---------|---------|
| `stage3_apply.py` | Patch .txt files with controller values | `py clewise/pipeline/stage3_apply.py --root . --clean --uncap-pp-maxcap` |
| `stage3_test.py` | 11-test validation suite (lower/upper/RM/orphans) | `py tests/stage3_test.py --root .` |
| `clewise/pipeline/stage3_run_all.bat` | GLPK batch solver for all 18 scenarios | `clewise/pipeline/stage3_run_all.bat` |
| `stage3_results.py` | Parse GLPK output, extract variables, validate shares + RE targets | `py clewise/pipeline/stage3_results.py --root .` |

### Output

- `results/stages/stage3/stage3_results.xlsx`: 7 sheets: TotalTechnologyAnnualActivity, AnnualEmissions, AnnualTechnologyEmission, NewCapacity, TotalCapacityAnnual, ProductionByTechnologyAnnual, ShareValidation
- `{Country}/{ModelDir}/Executables/{Scenario}_FINAL_0/` — patched .txt + GLPK output

---

## Stage 4: OPT, LTS-OPT and stress cases (inputs written, solved by LAC_RUN)

Since LAC_STAGE4_INPUTS (December 2026) Stage 4 is written as data and rules; `HANDOFF_STAGE4.md` describes an
older plan and is not used. `stage4_apply.py` writes data files from the FINAL files of Stage 3 (the compiled `_0`
file for JAM_TRANSPORT, which Stage 3 does not patch) and never solves:

```
py clewise/pipeline/stage4_apply.py opt                                   # OPT_FINAL_0 from BAU_FINAL_0 and the solved BAU
py clewise/pipeline/stage4_apply.py ltsopt                                # LTSOPT_FINAL_0 from LTS_FINAL_0 and the solved LTS
py clewise/pipeline/stage4_apply.py case fuel_high --scenarios BAU NDC LTS OPT   # <scenario>_fuel_high_FINAL_0
py clewise/pipeline/stage4_apply.py case fuel_low --scenarios BAU NDC LTS OPT
py clewise/pipeline/stage4_apply.py case dry_hydro --scenarios BAU NDC LTS OPT
py clewise/pipeline/stage4_apply.py base-check --out <folder>/base_feasibility_check.csv   # the solved base meets every limit
py -I run.py check --point final --stage4                       # the suite on the base FINAL files and every Stage 4 file
```

| Table | What it holds |
|---|---|
| `config/scenarios/scenario_catalogue.csv` | OPT (role `opt`) and LTSOPT (role `lts_optimal`), group `stage4`, folders `OPT_FINAL_0`, `LTSOPT_FINAL_0` |
| `config/scenarios/opt_limit_classes.csv` | class `pin`, `physical` or `kept` of every limit key of the BAU FINAL file after `history_end_year`, by model, parameter and technology selection, with its basis; the first matching row decides. Column `selection`: `pattern` (the technology pattern decides) or `computed` (the set is computed every run; `computed_set` names the computation, `technology_pattern` its candidates: `group:<group>` and `rule:<rule id>` joined by `+`). OPT releases the `pin` keys (upper limits to the declared default, lower limits to 0, power plant lower limits to the Stage 2 FLOOR_LOWER) and keeps `physical` and `kept` keys, except the computed values of rows OPT2 and OPT7 |
| `config/gates/thresholds.csv` key `placeholder_cost_at_or_below` | the capital cost at or below which a cost is a placeholder (OPT rule 3 and suite check R13) |
| `config/scenarios/rules/build_rate_limits.csv` | per country and plant group the largest single-year addition of installed capacity, 2000 to 2024, with its source and locator (OPT rule 7) |
| `config/scenarios/stage4_cases.csv` | the cases `fuel_high`, `fuel_low`, `dry_hydro` (three rows, one per change): parameter, technologies and value table |
| `inputs/scenarios/fuel_prices_cases.csv` | central, high (WEO 2025 Current Policies) and low (WEO 2025 Net Zero) fuel prices of every row of the central build |
| `inputs/scenarios/dry_hydro_factors.csv` | per country the lowest annual hydro capacity factor over the mean, each year on mid-year capacity: Ember yearly data (2001 to 2024) and the grid operator's record; column `factor` is the operator's where its record has at least `dry_factor_min_operator_years` years, else Ember's |
| `config/scenarios/emission_labels.csv` group `energy_cap` | the labels of the LTS-OPT limit for each country |

OPT definition (decisions of 1 and 2 December 2026, rule 4 replaced and rule 8 added on 6 December 2026): OPT is the
least-cost way to meet the BAU demand with the technologies the country's BAU model offers, released from BAU little
by little. LTS-OPT is the LTS with its measures (demands, end-use inputs and measures of LTS), released from LTS by
the same rules until it is almost free and never fully free, plus an emission limit: it is written from the LTS FINAL
file and the solved LTS as OPT is written from the BAU FINAL file and the solved BAU (rule 2 reads the compiled LTS,
rule 5 the Stage 2 frozen outputs of LTS, rules 7 and 8 the solved LTS builds). Every rule below holds for both; "the
base" is BAU for OPT and LTS for LTS-OPT.

1. Same as the base: demands, history, costs, existing plants and their retirement; through `scenario_start_year`
   (stage controller) every key equals the base, except the build limits of rule 8.
2. Menu of power plants: a power plant whose maximum capacity is 0 in every year after `history_end_year` in the
   compiled base (the file before Stage 3) keeps 0 after `scenario_start_year`, but never less than its capacity in
   the solved base (raised by the solver tolerance (solver_abs_tol) and rounded up at the sixth significant digit), so the solved base stays a solution; hydrogen stays
   out. Rows `OPT2` (computed) and `R02`, `R02b`.
3. Cost: a power plant or vehicle type with no capital cost above `placeholder_cost_at_or_below` in any year after
   `history_end_year` keeps every limit it has in BAU. Row `OPT3` (computed); suite check R13 fails when an OPT or
   LTSOPT file leaves such a technology open.
4. Released little by little (decisions D2 to D4 of 6 December 2026): the Stage 3 share limits of power plants and
   the limits of vehicle types inside a vehicle class (rows `R06`, `R07`, `R09`). With s = `scenario_start_year` and N
   = `release_years` of the stage controller, f(y) = 1 up to s and max(0, 1 - (y - s) / N) after: a lower limit or
   minimum capacity is the released value plus f(y) times (base value minus released value), never above the base
   value, so the floors that hold the scenario on its base fall in N equal yearly steps and are gone from the Nth year
   after s; an upper limit or maximum capacity keeps the base value up to s and takes its released value after s.
5. Kept: the frozen output of existing hydro as a floor (row `R06`, released to the Stage 2 sheet FLOOR_LOWER); the
   BAU upper limit of biomass, bagasse, biogas and geothermal plants (`R05`); residual capacity (`R01`); committed
   builds (`R03`, `R03b`).
6. Transport structure: the limits of vehicle class and mode technologies stay as in BAU (row `OPT6a`, computed: a
   technology with `R09` keys whose output fuel carries a demand), so OPT chooses the vehicle type inside each class
   and never moves travel between classes or modes. JAM_TRANSPORT keeps every BAU limit (row `OPT6b`).
7. Pace (decisions of 2 and 6 December 2026): the group limit is the larger of the country's largest single-year
   addition on record, 2000 to 2024, and the group's pathway pace (row `OPT7`, computed set `record_or_pathway_pace`).
   The pathway pace of a group is the largest yearly build it needs in the FINAL files of the `in_use` scenarios of
   the catalogue, over every year after `scenario_start_year`: the increase of the capacity that produces the sum of
   its activity lower limits, where that increase exceeds the fall of its residual capacity
   (`stage4_apply.pathway_pace`, computed every run, stored in no table). A group with no record takes the pathway
   pace; a group with neither gets no limit. Each plant of the group gets, as TotalAnnualMaxCapacityInvestment in every
   year after `scenario_start_year`, the larger of the group limit divided by the number of plants of the group on the
   menu of the scenario (ASSUMPTION: a group's yearly additions are shared equally among its plant types) and the
   largest new capacity of the plant in any year after `scenario_start_year` in the solved base; a larger committed
   build of the base FINAL file or a smaller maximum it already holds stays.
8. No building in the past (6 December 2026): in every year up to `scenario_start_year` every power plant gets, as
   TotalAnnualMaxCapacityInvestment, its solved new capacity of that year in the base, raised by the solver tolerance (solver_abs_tol) and rounded up at the sixth
   significant digit and never below the committed build.

Feasibility gate (`stage4_apply.py base-check`, before any Stage 4 solve): every limit of each OPT and LTSOPT file
(the limit parameters of the thresholds table and the emission limits) is met by the solved values of its base within
`rel_tol` and `solver_abs_tol`, so the solved base is a solution of the new file; a failure exits 1 and the rule that
wrote the limit is fixed, not the limit.

A case differs from its base scenario only after `scenario_start_year`: the fuel price rows and the dry hydro
factors of the years up to it keep the base values.

Dry hydro case (`stage4_cases.csv`, three rows), in every year after `scenario_start_year`, on any base file: the
CapacityFactor of every hydro plant times the country factor; the activity lower and upper limits of every hydro plant
times the same factor (a limit at or above the declared no-limit value stays); the activity upper limit of every
fossil power plant released to the declared no-limit value, while its lower limit stays. A fossil plant held at
capacity 0 by OPT rule 2 keeps its limits; every other technology keeps its limits. On BAU, NDC and LTS it scales the
Stage 3 pins; on OPT it scales the hydro floor and finds the fossil upper limits already released.

LTS-OPT limit: AnnualEmissionLimit of each `energy_cap` label in every year (through `scenario_start_year` too, so the
least-cost solve cannot move emissions into the years before the limit; LAC_RUN_FIX) equals the
solved LTS energy emissions of the label and year of the same run (read with `stage3_results.parse_glpk_output`),
raised by the solver tolerance (solver_abs_tol) and rounded up at the sixth significant digit; `stage4_apply.py ltsopt` writes them with the file, from the solved LTS
output beside the LTS FINAL file.

### Stage 4 run order (LAC_RUN, December 2026)

The cases run on BAU, NDC, LTS and OPT, never on LTS-OPT (decision of 2 to 5 December 2026). OPT and LTS-OPT are
written from the solved base, so Stage 3 (and the JAM_TRANSPORT base solves) come first (LAC_RUN_FIX, 6 December
2026):

```
py -I clewise/pipeline/stage4_run.py --steps base --log <folder>/stage4_solves.csv          # JAM_TRANSPORT BAU, NDC, LTS
py clewise/pipeline/stage4_apply.py opt
py clewise/pipeline/stage4_apply.py ltsopt
py clewise/pipeline/stage4_apply.py case fuel_high --scenarios BAU NDC LTS OPT
py clewise/pipeline/stage4_apply.py case fuel_low --scenarios BAU NDC LTS OPT
py clewise/pipeline/stage4_apply.py case dry_hydro --scenarios BAU NDC LTS OPT
py clewise/pipeline/stage4_apply.py base-check --out <folder>/base_feasibility_check.csv
py -I run.py check --point final --stage4
py -I clewise/pipeline/stage4_run.py --steps opt ltsopt cases --jobs 3 --log <folder>/stage4_solves.csv
```

`stage4_run.py` solves through `solve.py`, one step after the other, writing each output beside its data file as
Stage 3 does (`<folder>_output.txt`). The models are the energy-chain models of `config/gates/models.csv`; the folders
and the order come from `scenario_catalogue.csv` and `stage4_cases.csv`:

1. `base`: the `in_use` scenarios of the models without Stage 3 (JAM_TRANSPORT), from their compiled `_0` files;
2. `opt`: OPT of every model;
3. `ltsopt-limits`: `stage4_apply.py ltsopt-limits` for each country with an energy model, from the solved LTS output
   of the run (writes again the limits `stage4_apply.py ltsopt` already wrote; not needed in the order above);
4. `ltsopt`: LTSOPT of every model; JAM_TRANSPORT has no `energy_cap` label and keeps the no-limit value;
5. `cases`: every case of `stage4_cases.csv` on the `in_use` scenarios and OPT, every model.

`--steps` runs named steps only, `--files` named data files only. A solve that is not OPTIMAL is recorded and the run
goes on with every solve that does not depend on it.

---

## Solver (LAC_RUN, December 2026)

Every solve of Stages 0, 3 and 4 goes through one entry point, `solve.py`, and the solver is one cell of a table:

```
py -I clewise/pipeline/solve.py -m <model> -d <data> -o <output>
```

| Key of `config/execution/solver.csv` | What it holds |
|---|---|
| `solver` | `cplex` or `glpk`: the solver of every solve of a run |
| `cplex_threads`, `cplex_random_seed` | the CPLEX settings of the OSTRAM recipe (Climate-Lead-Group/OSTRAM, LAC execution settings) |
| `two_solver_objective_rel_tol` | the share by which two solvers of the same linear problem may differ on the objective |

- `glpk`: `glpsol -m <model> -d <data> -o <output>` and nothing else.
- `cplex` (the OSTRAM recipe): `glpsol --wlp <output>.lp --check` writes the problem, `cplex -c` solves it (logfile,
  read, threads, randomseed, parallel 1 for a deterministic solve, optimize, write `<output>.sol`), and `solve.py`
  writes `<output>` in the layout of a GLPK `-o` file: the header lines (`Status:` and `Objective:` with GLPK's words
  and digits) and the column section with every variable under its MathProg name and its values on the next line, so
  `stage3_results.parse_glpk_output`, `stage0_collect_outputs.py` and `stage4_apply.py ltsopt-limits` read it
  unchanged. The columns follow CPLEX's order and the row section is not written. A problem CPLEX finds infeasible
  gets the status glpsol prints for it (`UNDEFINED`, objective 0) and a conflict from CPLEX's conflict refiner in
  `<output>.conflict.txt`. The problem file is deleted after the solve; a solution file over 500 MB after its
  conversion. With `cplex`, the model's own post-solve tables (`SelectedResults.csv`) are not written.
- The environment variable `LAC_SOLVE_LOG` names a CSV file to which every solve appends one row (time, data file,
  solver, status, objective, seconds, CPLEX log file).
- Both solvers are found by name on PATH. `clewise/pipeline/stage0_run_all.bat`, `clewise/pipeline/stage0_run_all.sh` and `clewise/pipeline/stage3_run_all.bat` call
  `solve.py`; `stage0_run.py` writes the Stage 0 batch and shell files again with the same text, so a run without a
  harness follows the solver table. The batch files end without `pause`. The B1 runners keep their own `glpsol`
  call: no later step reads a B1 solve output.
- Two-solver gate: before a run with `cplex`, one model is solved with both solvers through `solve.py`; CPLEX must be
  found, OPTIMAL and within `two_solver_objective_rel_tol` of GLPK on the objective. Otherwise the cell is set to
  `glpk` and the whole run uses GLPK. Switching the solver is the one cell `solver`.
- Tests: `py tests/test_solve.py` (the small model of `tests/solve/`; a test that needs CPLEX is skipped when `cplex` is not
  on PATH).

---

## Result tables (LAC_RUN, December 2026)

```
py -I clewise/results/results_tables.py <folder> --pace <folder>/pace_limits_by_group.csv
py -I run.py check --point results --results-file <folder>/results_summary.csv --out <folder>/gates_results
```

`results_tables.py` reads the outputs of Stage 3 (BAU, NDC and LTS from the FINAL files), of the models without
Stage 3 (their compiled files) and of Stage 4 (OPT, LTSOPT and the cases), and writes in the named folder:

| File | What it holds |
|---|---|
| `results_summary.csv` | one row per model, scenario, case (empty for the base scenarios) and year: total discounted cost, energy emissions per `energy_report` label and their total, renewable share of power plant generation, generation and new capacity by plant group; the format the `results` point reads |
| `paper_indicators.csv` | long format (country, model, scenario, case, year, indicator, value, unit): energy emissions by label and in total, generation, new capacity, renewable share, final fuel use by fuel, total and cumulative discounted cost and its parts (capital net of salvage, fixed, variable, fuel, emission penalty) by cost group; every indicator also as its difference from BAU of the same model and case; rows of model `country total` |
| `technology_activity.csv` | activity and capital cost of every power plant, every year (read by X5) |
| `build_limit_binding.csv` | OPT, LTSOPT and the cases on OPT: every power plant and year where new capacity reaches TotalAnnualMaxCapacityInvestment, with its plant group and the basis of the OPT rule 7 limit |
| `fuel_balance.csv` | every fuel that power plants produce, every run and year: production, use by technologies and demand (read by X9) |
| `capacity_left_out.csv` | the power plants left out of the new capacity columns and indicators (capital cost absent or at or below `placeholder_cost_at_or_below` after `history_end_year`, the plants X5 reads), with their new capacity and activity |
| `smoothness.csv` | per model and scenario without a case, the three largest year-to-year changes of energy emissions and of generation by plant group whose later year is after `history_end_year` |

Groups come from `config/scenarios/technology_types.csv`: `plant_group` (plant groups by name token, first matching
row in table order, else `other`), `cost_group` (power plants, fuel supply and imports, vehicles, other, by name
prefix, first matching row, else `other`), and the renewable share from `hydro_token` and `renewable_token`. Final
fuel use is the use of a fuel that a fuel supply or import technology, or a transmission or distribution technology,
produces, by every technology outside those groups and the power plants. Each output read is kept beside it as
`<output>.extract.pkl` and used again while the output is unchanged.

Country totals: `config/results/country_totals.csv` says which models enter the total of their country (column
`in_country_total`). Jamaica's energy, emissions and costs come from JAM_ENERGY alone; JAM_TRANSPORT is reported in
its own rows (country Jamaica, model JAM_TRANSPORT) and never summed into a Jamaica total (decision of 5 December
2026).

Results point: X1 to X4 read `results_summary.csv` keyed by country, model and scenario label (the scenario, or
`<scenario>_<case>` for a case), so two models of one country and the cases stay apart. X5 (FAIL): every power plant
whose capital cost is absent from the solved data file or at or below `placeholder_cost_at_or_below` in any year after
`history_end_year` has zero activity, within `abs_tol`, in every year after `history_end_year` of every solved
scenario and case (`technology_activity.csv` beside the results summary).

LAC_RUN_FIX (decisions D1, D2 and D5 of 6 December 2026) adds five FAIL checks: X6, through `scenario_start_year` every
scenario and case has the energy emissions and renewable share of BAU within `x6_identity_rel_tol` (labels of the start
year exceptions left out); X7, after it NDC and LTS emit at most BAU plus `x3_tolerance`; X8, in BAU, NDC, LTS, OPT
and LTSOPT no year-to-year change of energy emissions above `x1_emissions_jump` whose later year is after the start
year (X1 lists the other pairs); X9, no fuel that power plants produce is produced beyond demand plus use by more than
`x9_unused_share` (`fuel_balance.csv`); X10, no result at or above `no_limit_at_or_above`, money left out.

## Start year and the plant generation a year needs (LAC_RUN_FIX, December 2026)

Start year (decision D1 of 6 December 2026): through `scenario_start_year` of the stage controller every scenario
equals BAU; scenarios differ from the year after. A value of NDC or LTS stays different before then only where a
published document dates it there and the start year exceptions table (`config/scenarios/rules`) lists the key. The
rule acts at the origin: the B1 runners copy the BAU values of those years into every other scenario before they print
(`lac_tables.apply_start_year_rule`), the measures of a policy scenario move away from BAU after the start year at the
earliest (`lac_tables.policy_start_year` on the initial year of the measures and on the linear adoption and mode shift
lines), a biofuel blend line starts at the start year from the BAU share (`lac_tables.blend_shares`), and
`scenario_rules.py` and `stage3_apply.py` hold the same rule on the compiled and the FINAL files. Suite check R14
proves it on every file, the Stage 4 files included.

Plant generation (decision D2): the generation the controller shares multiply in a year after `history_end_year` is
the generation the demand of that year needs with the controller's mix. `stage0_collect_outputs.py` measures in each
Stage 0 solve the electricity delivered after transmission and distribution (delivery factor of each plant's output
fuel, `STAGE0_DELIVERY.csv`) and the plant need (delivered electricity less the non-plant supply, such as imports, at
its anchor-year share; columns of `STAGE0_DENOMINATORS.xlsx`); `stage2_apply_v2.py` gives the plants the lower limits
that deliver that need with the controller shares: one factor for every plant of a year, so the shares and the renewable share targets are kept exactly.

## Normal hydrology, rule 8 in every scenario, routes, free output (LAC_RUN_FIX2, December 2026)

Decisions of 7 December 2026: F1, every scenario and case keeps the solved BAU new capacity through
`scenario_start_year`; F2, BAU shares rest on normal hydrology and drought belongs only to the dry hydro case; F3,
normal hydrology is the mean of the last ten history years from each country's grid operator or regulator; no
backstop in any solved file.

- Normal hydrology (`normal_hydrology.py`, tables in `inputs/history`): the operator records by plant group and the
  installed hydro capacity per year (`normal_hydrology_records.csv`, sources in `normal_hydrology_sources.csv`, record
  groups that cover several plant groups in `normal_hydrology_groups.csv`) give the normal hydro capacity factor (mean
  over `normal_hydrology_first_year` to `normal_hydrology_last_year` of the stage controller) and the lowest hydro
  capacity factor of the record (`normal_hydrology.csv`, written by `py clewise/pipeline/normal_hydrology.py`,
  which also writes the operator columns and the factor used of `inputs/scenarios/dry_hydro_factors.csv`: lowest hydro
  capacity factor of the record over the normal one). Stage 1 and Stage 2 use them in every year after
  `history_end_year`: the hydro freeze of existing plants is the normal capacity factor times the hydro capacity in
  service in `anchor_year` times `capacity_pj_per_gw_year`; the other plants take the normal shares of their groups,
  split by their anchor-year proportions; the fossil decline starts from these shares (rule A replaces this in the
  plateau years since LAC_RUN_FIX3, below). A BAU row of the Stage 2
  correction files after the history years stays only with a published source; the others are comment lines.
- Plant need (`stage0_collect_outputs.py`): the non-plant supply (imports) is counted at its anchor-year share only up
  to what its activity and capacity limits let it give, and a backstop (a technology with a cost at or above
  `backstop_cost_at_or_above`) is never counted as supply.
- Rule 8 (`stage4_apply.hold_base`): every technology, every year up to the start year: maximum investment the solved
  ceiling of the base new capacity, minimum investment the solved new capacity rounded down at the sixth significant
  digit less `solver_abs_tol`. Used by OPT and LTSOPT, by the cases on BAU, NDC and LTS (`stage4_apply.py case`) and by
  `stage3_apply.py --hold-base-builds`. `base-check` also proves that the solved BAU meets every limit of the NDC and
  LTS FINAL files and of every case through the start year. R4 and R14 leave these build limits out.
- Routes (`scenario_rules.py`, rule B of `config/scenarios/rules/route_rules.csv`): a domestic production route of a
  fuel (group `domestic_production_prefix` of `config/scenarios/technology_types.csv`) that the national energy
  balance shows with no production in any history year gets an activity upper limit of 0 in every year of every
  scenario. Two routes that make one fuel with equal combustion factors would be booked on one label (rule A); no pair
  of the models needs it.
- Free output (`stage3_apply.py`): a power plant whose output costs nothing in the year (no variable cost and no input
  fuel) gets the upper activity limit lower limit times `free_output_upper_factor`, every other plant lower limit
  times `lower_to_upper_factor`, so that output the solver is indifferent to cannot leave electricity unused (X9).
- Results: `results_tables.py` writes `backstop_activity.csv` (every backstop, every run and year); X11 (FAIL) requires
  zero backstop activity in every solved file. X8 reads `config/gates/published_steps.csv`: a pair of years listed
  there (a step that a published value dates) is a WARN.

## Rule A for the plateau years, check X12, dry factors (LAC_RUN_FIX3, December 2026)

Decision of 7 December 2026 (option A): for BAU in 2025 and 2026, and so for every scenario through
`scenario_start_year`, each power plant keeps its anchor-year share of plant generation; hydro goes to its normal
output, split among the hydro plants by their anchor-year output; the fossil plants take the difference in proportion to
their anchor-year output, and the other non-hydro plants take what the fossil plants cannot give. The ten-year mean is
used for hydro only. This replaces the normal shares of the plant groups of LAC_RUN_FIX2 in the plateau years.

- Anchor activity (`normal_hydrology.anchor_activity`): the activity the inputs fix for `anchor_year`
  (`TotalTechnologyAnnualActivityLowerLimit` of `B1_Output_Params/<BAU>` where the same folder gives an upper limit
  within `lower_to_upper_factor` of it), else the output of the Stage 0 BAU solve of the same run in `anchor_year`
  (`results/stages/stage0/STAGE0_SHARES.csv`). The recommended shares of Stage 0 still give the history years.
- Stage 1 (`stage1_share_analyzer_v16.py`): the plateau years take `normal_hydrology.rule_a_shares` on the Stage 0 BAU
  generation of the year; the projection after `cutoff_year` starts from the rule A shares of `cutoff_year`; the hydro
  freeze of every later year is the normal hydro output split by the anchor-year output (`hydro_split`).
- Stage 2 (`stage2_apply_v2.py`): the same hydro freeze; a correction row of a plateau year before `cutoff_year` does
  not move the start of the forward rule; a partial correction row of a plateau year (Guatemala hydro 2025, observed)
  sets its plants and gives the difference to the fossil plants (`normal_hydrology.rule_a_fixed`).
- Check X12 (`gates/results.py`): at the results point, every model, scenario and case, years `anchor_year` + 1 to
  `scenario_start_year`: each non-hydro, non-fossil plant with at least `join_min_pj` in `anchor_year` follows the change
  of total plant generation within `join_ratio_tolerance`; the fossil plants together pass the same test once the
  departure of hydro from the change of total generation is added back; new capacity of each plant group of
  `config/scenarios/rules/build_rate_limits.csv` is at most its record year of additions, or the committed builds of
  `config/gates/join_committed_builds.csv` where they need more; the step from `scenario_start_year` to the next year
  takes the X8 limit. At the final point the input form compares the Stage 2 BAU shares of the plateau years with rule A
  within `join_share_tolerance`. `results_tables.py` writes the new capacity of every plant in `technology_activity.csv`.
- `stage3_test.py` T3 and T4 compare the years up to `scenario_start_year` of every scenario other than the base with
  the base controller rows (the start year rule).
- Dry factors (`normal_hydrology.write_dry_factors`): the operator's factor where its record has at least
  `dry_factor_min_operator_years` years (stage controller), else the Ember factor.

## Rule K, the plant need of plants without output, check X13 (LAC_RUN_FIX4, December 2026)

- Rule K (`normal_hydrology.fossil_capacity_factor_floor`, switched on by the row `fossil_capacity_factor_floor` =
  `anchor_year` of `config/scenarios/rules/stage_controller.csv`): a fossil plant whose anchor-year output is above the
  output its capacity in service gives at a plateau year's capacity factor gets, in every year after `anchor_year` and
  every time slice, a capacity factor of at least its `anchor_year` value. The condition is tested with the capacity
  factors before the rule; the values come from `B1_Output_Params/<BAU>` and the Stage 0 BAU solve of the same run,
  every run. A plant that can still give its own anchor-year output keeps its factors, even where its anchor share of
  a grown generation asks for more: a higher factor applies to new capacity of the plant too and makes it cheaper per
  PJ in every later year.
  `output_potential` uses the capacity factors after the rule (`rule_a_inputs`), so rule A, the hydro freeze and the
  fill see the potential the solver gets; `stage3_apply.py` writes the same capacity factors into every FINAL data file
  (`write_capacity_factor_floor`) and the Stage 4 files inherit them. The `B1_Output_Params` tables and the Stage 0
  files keep their values.
- Plant need (`stage2_apply_v2.needed_lower`): in a year whose Stage 0 solve gives delivery factors, a plant without
  one (it produces none of the fuels the plant need counts, as the emission-only plants of Ecuador) delivers nothing
  to the need; the plants that deliver meet it. Before, such a plant counted with factor 1 and the plants that deliver
  were scaled short of the need, so the solver bought a lossless route around the grid losses.
- Check X13 (`gates/results.py`, WARN, results point): `results_tables.py` writes `capacity_use.csv` (every model, the
  base scenario without a case, every technology, years `history_end_year` to `scenario_start_year`: capacity, new
  capacity, activity, capital cost and required investment of the data file, cost group). For each year after
  `history_end_year` up to `scenario_start_year`, the new capacity less the required investment and the committed
  builds of `config/gates/join_committed_builds.csv`, times the capital cost, is read when it is at least
  `join_capital_min_musd`; a row is written when the capacity or the activity of the year before is zero, or the
  capacity grows faster than the activity by more than `join_capacity_use_tolerance`.

---

## Check suite commands and tables (LAC_STAGE4_INPUTS, December 2026)

From the repository root:

```
py -I run.py check --point b1 [--models ...] --out <folder>
py -I run.py check --point final [--stage4] [--models ...] --out <folder>
py -I clewise/gates/models_table.py            # and --check
py tests/test_gates.py
py tests/test_ao_safe_save.py
py tests/test_ao_cost_repair_manager.py
py tests/test_stage4.py
```

- `config/gates/no_limit_values.csv`: every value a runner or compiler declares as "no limit" for a limit parameter
  (the defaults of each model's B1 runner, from `B1_Default_Param.xlsx` or the runner's yaml, and the Stage 3 open
  value), with the file and line that declare it. R4, R5 and R12 count two values as equal only within the suite's
  tolerance or when both are declared no-limit values of the model; a key absent from a file reads as the declared
  default of its parameter.
- `config/gates/scenario_renames.csv`: old scenario names of the merged registers and their new name or `retired`;
  R1 maps a register row through it, counts rows of retired scenarios apart and reports two unchecked counts per
  model (register rows and scenario-years) in the printed line and in `gate_summary.csv`.
- R7 reports one FAIL per model and scenario whose `A2_Output_Params/<scenario>` folder is missing ("cannot trace:
  folder missing") instead of one WARN per untraced value.

---

## Directory Structure

```
MODELS_LAC_4/
├── results/stages/stage0/              # Stage 0 artifacts (read-only)
│   ├── STAGE0_RECOMMENDED_SHARES_EDITED.csv
│   ├── STAGE0_CAPACITY_CEILING.csv
│   ├── STAGE0_DENOMINATORS.xlsx       ← authoritative demand source
│   └── {Country}/EMPIRICAL_GEN__*.csv
├── results/stages/stage1/              # Stage 1 artifacts (read-only after Stage 2)
│   └── CONTROLLER_NEW_SCENARIOS.xlsx
├── inputs/stage2_corrections/              # Per-country correction CSVs
│   └── STAGE2_OVERWRITES_*.csv
├── results/stages/stage2/              # Stage 2 artifacts
│   └── CONTROLLER_NEW_SCENARIOS.xlsx  ← authoritative final controller
├── results/stages/stage3/             # Stage 3 results
│   └── stage3_results.xlsx            ← extracted variables + share validation
├── stage0_*.py                  # Stage 0 scripts
├── stage1_share_analyzer_v16.py # Stage 1 main script
├── stage1_test_v16.py           # Stage 1 test harness
├── stage2_apply_v2.py           # Stage 2 apply script
├── stage2_test_v2.py            # Stage 2 test suite
├── stage3_apply.py              # Stage 3 patching script
├── stage3_test.py               # Stage 3 test suite (11 tests)
├── stage3_results.py            # Stage 3 results extractor + validator
├── clewise/pipeline/stage3_run_all.bat           # GLPK batch runner
├── PIPELINE_WORKFLOW.md         # This file
├── {Country}/                   # Country model directories
│   └── {MODEL_DIR}/
│       ├── B1_Output_Params/{Scenario}/   # Protected input CSVs
│       ├── Executables/{Scenario}_0/      # Original solver input (never modified)
│       ├── Executables/{Scenario}_FINAL_0/ # Patched solver input + GLPK output
│       └── OSeMOSYS_Model.txt
└── ...
```

---

## Key Parameters

| Parameter | Value | Notes |
|-----------|-------|-------|
| ANCHOR_YEAR | 2024 | Starting composition for all scenarios |
| CUTOFF_YEAR | 2026 | Forward rules begin at 2027 |
| FOSSIL_DECLINE_RATE | 0.01 | 1%/yr from 2027 (BAU); CR = 0% |
| CAU | 31.536 | CapacityToActivityUnit (PJ/GW/yr) |
| UPPER_FACTOR | 1.05 | Upper = lower × 1.05 (Stage 3) |
| RESERVE_MARGIN | 1.15 | 15% reserve margin |
| PP_PREFIXES | PP, PWR | Electricity-sector tech filter |
| VARIABLE_RE_KEYS | SPV, PVD, PVT, PVS, WND, WNO | Solar/wind excluded from RM tags |

| Scenario | Target | Milestones |
|----------|--------|------------|
| BAU | organic | 1%/yr fossil decline, gap-fill with solar/wind |
| NDC | 75% RE by 2035 | CR: 90%, Ecuador: 80% |
| LTS | 99% RE by 2050 | CR: 99% by 2035, Ecuador: 80% by 2035 → 99% by 2050 |

---

## Country Model Directories

| Country | Model Dir | Region | Notes |
|---------|-----------|--------|-------|
| Costa Rica | `CR_ENERGY/t1_confection` | CR | One level deeper |
| Dominican Republic | `RD_ENERGY` | RD | |
| Ecuador | `ECU_Energy` | ECU | Lowercase 'e' |
| Guatemala | `GUA_ENERGY` | GUA | |
| Honduras | `HON_ENERGY` | HON | |
| Jamaica | `JAM_ENERGY` | JAM | Model horizon to 2055 |

---

## Rules added by LAC_ALIGN (November 2026)

- **Scenario rules step** (`py clewise/pipeline/scenario_rules.py --root .`, after the B1 runs and `stage0_clean.py`, before `stage0_run.py`): every
  `Executables/{scenario}_0/{scenario}_0.txt` gets the hydrogen rule (technologies of group `hydrogen` in
  `config/scenarios/technology_types.csv` at activity upper limit 0, no lower limit) and the history rule (every
  value of a policy scenario up to `history_end_year` equals the BAU value). Log: `results/stages/stage0/SCENARIO_RULES_LOG.csv`.
- **Stage 2 overflow**: frozen output (hydro, bagasse, geothermal and other locked renewables) and committed builds
  are kept; when they and the fossil path overflow the total, the non-committed fossil part gives way. Stage 2
  writes the sheets FROZEN (frozen plants and the override row behind each value) and FLOOR_LOWER (PJ kept as a
  lower limit when share pins are released).
- **Energy emission cap** (`py clewise/pipeline/stage3_emission_cap.py --root .`, after `clewise/pipeline/stage3_run_all.bat`): for a scenario with
  an `energy_emission_reduction_vs_bau` row in `inputs/scenarios/scenario_values.csv`, the yearly limits from
  `cap_start_year` to `cap_target_year` run on a straight line from the solved NDC energy emissions of
  `cap_from_year` to the solved BAU emissions of `cap_target_year` times (1 - r), on the labels of group
  `energy_cap` of `config/scenarios/emission_labels.csv`; the scenario is solved again. Stage 3 apply has
  released its power plant share pins from `cap_start_year` (upper limits open, lower limits = FLOOR_LOWER;
  the locked plants of Stage 1, biomass, biogas, bagasse and geothermal, keep the controller upper limit).
  Since 30 November 2026 no scenario carries an energy emission cap: `scenario_values.csv` holds no
  `energy_emission_reduction_vs_bau` row, so this step writes no limit and releases no share pin. The cap code
  (`stage3_emission_cap.py`, the release in `stage3_apply.py`), the controller rows `cap_start_year`,
  `cap_from_year`, `cap_target_year` and `locked_upper_after_release` and `config/scenarios/rules/build_rate_limits.csv`
  are unused; after 2035 every LTS runs on its published measures, the continued NDC pace and the power plant limits
  of the controller.
- **Restriction type by period** (B1 runners of CR, RD, GUA, HON and JAM_TRANSPORT, from 30 November 2026): when the
  LTS scenario is compiled, a Tech_Adoption row takes the restriction type of the NDC row of the same `Tech_Set` for
  every year up to `lts_equals_ndc_until` and its own type for the years after; a technology with no NDC row keeps its
  own type. A limit the type of a year does not write keeps the value it has without the row.
- **Models table** (`py -I clewise/gates/models_table.py` from the root): run it after every merge that changes a model's
  scenarios, and commit the regenerated `config/gates/models.csv` (the check suite reads its scenario lists;
  `test_gates.py` fails while the tracked table differs from the builder's output).
