# REPORT LAC_STAGE4_PACE 20261203T024705Z

Building pace of OPT on #30 (branch `job/stage4-inputs`), as asked by `BRIEF_LAC_STAGE4_PACE.md` (hub 25, decision of
2 December 2026). The energy chain is not solved; the rebuilt files get `glpsol --check` only.

## Summary

- **Rule 7 as decided:** the build limit of a plant group is the larger of its record (2000 to 2024) and its pathway
  pace, the largest yearly build its BAU, NDC and LTS FINAL files need after the first projection year. The pace is
  computed every run in `stage4_apply.py` and stored in no table.
- **Limits:** 17 groups take the pathway pace: 15 rise above their record, and 2 had no record and gain a limit
  (Guatemala natural gas, Dominican biogas). 27 groups keep their record; 6 have neither and get no limit.
- **Keys:** 2,873 build limit keys in OPT and in LTSOPT (2,821 at the head plus the 52 keys of the two new plants):
  record 1,580, pathway 1,292, committed build 1, existing lower limit 0.
- **Pathways against the new limit:** 0 group-years after the first projection year need more than the new limit
  (434 needed more than the record).
- **Only the build limits moved:** the 18 FINAL files and the 63 case files are byte-identical to the head; the 12
  energy OPT and LTSOPT files differ only in TotalAnnualMaxCapacityInvestment keys (2,584 keys, all explained); the
  two JAM_TRANSPORT files are byte-identical. `compile_diff_unexplained.csv` is empty.
- **Checks:** suite at `final` with `--stage4` 0 FAIL, 4,726 WARN (no count moved); headroom 0 findings; tests 48 +
  13 + 5 + 4 pass; `gates/models_table.py --check` exits 0; `glpsol --check` translates 14 of 14 files.

## Commits added to #30

1. OPT rule 7: build limit is the larger of the record and the BAU, NDC and LTS pathway pace (rule, class row, tests, wording)
2. LAC_STAGE4_PACE job folder: report, gaps, changes, pace tables, gate results and scripts

## Step 0. Tests and baseline

- **Tests** at the head of #30: test_gates 48, test_stage4 8, test_ao_safe_save 5, test_ao_cost_repair_manager 4, all
  pass.
- **Baseline:** the 18 FINAL files and the 77 Stage 4 files, copied with SHA-256 (`baseline_files.csv`); none missing,
  none rebuilt.
- **Suite at the head** (from `gate_counts.csv` of LAC_STAGE4_FIX): at `b1` 0 FAIL, 5,346 WARN; at `final` with
  `--stage4` 0 FAIL, 4,726 WARN (1,017 on the base files, 3,709 on the Stage 4 files).

## Step 1. The rule

- `stage4_apply.py` holds the computation behind `pace_against_pathways.csv` of LAC_STAGE4_FIX:
  - `pathway_builds`: per group and year after the last history year, the capacity the group needs to produce the sum
    of its activity lower limits (lower limit over CapacityToActivityUnit x CapacityFactor x YearSplit x
    AvailabilityFactor, per plant), its increase, the fall of residual capacity, and the build needed;
  - `pathway_pace`: the largest build needed over the scenarios of group `in_use` of the scenario catalogue (roles
    `base`, `ndc`, `lts`, read from the table) and every year after the first projection year;
  - `group_limit`: the larger of record and pace; the pace alone with no record; no limit with neither. A pace is
    rounded up to the 6 decimals the file writes (GAPS, judgement 2).
- Row OPT7 of `opt_limit_classes.csv`: computed set `record_or_pathway_pace`, basis rewritten (rule and files read).
  The two guards are unchanged.
- The moved function gives the same 4,035 rows as the table of LAC_STAGE4_FIX, to 1e-9 in every column (the FINAL
  files did not change).
- **Tests** (`test_stage4.py`, 5 new, on a synthetic root with BAU, NDC and LTS FINAL files):
  `test_pace_above_record_is_written`, `test_record_above_pace_is_written`, `test_no_record_takes_pathway_pace`,
  `test_neither_record_nor_pace_no_limit`, `test_first_projection_year_left_out`.
- **Wording:** rule 7 in the OPT and LTSOPT rows of `scenario_catalogue.csv` and item 7 of the Stage 4 section of
  `PIPELINE_WORKFLOW.md`: no plant group is built faster than the country's largest single-year addition on record or
  than its own BAU, NDC and LTS pathways build it, whichever is larger.

## Step 2. Limits by group (`pace_limits_by_group.csv`)

Values in GW per year. "Limit at the head" is the record limit LAC_STAGE4_FIX wrote. Where several scenarios reach the
pace, all are named; the year is the first in which it is reached.

| Country | Group | Technologies | Record | Pathway pace | Scenario | Year | Limit written | Basis | Limit at the head |
|---|---|---|---|---|---|---|---|---|---|
| CostaRica | solar | PWRSPVTRN, PWRSPVDTR, PP_SPV_DG | 0.0101 | 0.017298 | LTS | 2036 | 0.017299 | pathway | 0.0101 |
| CostaRica | wind | PWRWNONS | 0.0816 | 0.362086 | LTS | 2036 | 0.362087 | pathway | 0.0816 |
| CostaRica | hydro | PWRHYDDAM, PWRHYDROR | 0.3927 | 0.042788 | BAU | 2026 | 0.3927 | record | 0.3927 |
| CostaRica | geothermal | PWRGEO | 0.055 | 0.014204 | BAU | 2026 | 0.055 | record | 0.055 |
| CostaRica | biomass | PWRBMS | 0.02 | 0.001066 | BAU | 2026 | 0.02 | record | 0.02 |
| CostaRica | oil engines and turbines | PWRFOI, PWRDSL | 0.2408 | 0.05219 | BAU | 2026 | 0.2408 | record | 0.2408 |
| DominicanRepublic | solar | PPPVT, PPPVD, PPPVTHYD | 0.2696 | 0.533958 | LTS | 2050 | 0.533958 | pathway | 0.2696 |
| DominicanRepublic | wind | PPWNDON | 0.187 | 0.167036 | LTS | 2050 | 0.187 | record | 0.187 |
| DominicanRepublic | hydro | PPHDAM, PPDHYD | 0.08962 | 0.020965 | BAU | 2026 | 0.08962 | record | 0.08962 |
| DominicanRepublic | biomass | PPBIM, PPDBIM | 0.03 | 0.001328 | BAU | 2026 | 0.03 | record | 0.03 |
| DominicanRepublic | coal | PPCOA | 0.782 | 0.102337 | LTS | 2036 | 0.782 | record | 0.782 |
| DominicanRepublic | oil engines and turbines | PPICEFOI, PPICEGASFOI, PPAFOI, PPADSL, PPDDSL, PPDFOI, PPDGSL, PPDGLP, PPCCFOIDSL, PPCCTDSL | 0.2252 | 0.502193 | LTS | 2036 | 0.502194 | pathway | 0.2252 |
| DominicanRepublic | natural gas | PPCCTNGS, PPCCTNGSDSL, PPANGS, PPDNGS | 0.35925 | 0.124742 | LTS | 2036 | 0.35925 | record | 0.35925 |
| DominicanRepublic | biogas | PPDBGS | none | 0.000085 | BAU | 2026 | 0.000086 | pathway | none |
| Ecuador | solar | PPPVT, PPPVTS, PPPVD, PPPVDS | 0.0225 | 0.671739 | NDC, LTS | 2032 | 0.67174 | pathway | 0.0225 |
| Ecuador | wind | PPWNDON, PPWNDONS, PPWNDOFF, PPWNDD | 0.02857 | 0.51266 | NDC, LTS | 2032 | 0.51266 | pathway | 0.02857 |
| Ecuador | hydro | PPHD, PPIHD, PPHDAMAB, PPHDAMAM, PPHDAMAS, PPHDAMPM, PPHDAMPS, PPHRORAB, PPHRORAM, PPHRORAS, PPHRORPM, PPHRORPS | 2.01666 | 0.070899 | BAU, NDC, LTS | 2027 | 2.01666 | record | 2.01666 |
| Ecuador | biomass | PPBIM, PPIBIM | 0.043 | none | - | - | 0.043 | record | 0.043 |
| Ecuador | biogas | PPBGS | 0.00474 | none | - | - | 0.00474 | record | 0.00474 |
| Ecuador | geothermal | PPGEO | none | none | - | - | no limit | no limit | none |
| Ecuador | natural gas | PPNGS, PPRNGS | 0.14575 | 0.009102 | BAU | 2028 | 0.14575 | record | 0.14575 |
| Ecuador | oil engines and turbines | PPDSL, PPFOI, PPCRU, PPRDSL, PPDFOI, PPDDSL, PPILPG | 0.24305 | 0.047314 | BAU | 2028 | 0.24305 | record | 0.24305 |
| Guatemala | solar | PPPVT, PPPVT2, PPPVTS, PPPVD, PPPVDS | 0.08 | 0.92608 | LTS | 2036 | 0.926081 | pathway | 0.08 |
| Guatemala | wind | PPWNDON | 0.0759 | 0.792718 | LTS | 2036 | 0.792719 | pathway | 0.0759 |
| Guatemala | hydro | PPHDAM, PPHROR | 0.2633 | 0.150004 | BAU | 2030 | 0.2633 | record | 0.2633 |
| Guatemala | geothermal | PPGEO | 0.015 | 0.235001 | BAU | 2040 | 0.235002 | pathway | 0.015 |
| Guatemala | biomass | PPBIM | 0.1785 | 0.04878 | NDC, LTS | 2026 | 0.1785 | record | 0.1785 |
| Guatemala | biogas | PPBGS | 0.0036 | 0.001522 | NDC, LTS | 2026 | 0.0036 | record | 0.0036 |
| Guatemala | coal | PPCOA | 0.3 | 0.179014 | LTS | 2036 | 0.3 | record | 0.3 |
| Guatemala | oil engines and turbines | PPDSL, PPFOI | 0.1135 | 0.201447 | LTS | 2036 | 0.201448 | pathway | 0.1135 |
| Guatemala | natural gas | PPNGS | none | 0.570193 | BAU | 2030 | 0.570193 | pathway | none |
| Honduras | solar | PPPVT, PPPVT2, PPPVTS, PPPVD, PPPVDS | 0.388 | 0.2709 | NDC, LTS | 2030 | 0.388 | record | 0.388 |
| Honduras | wind | PPWNDON, PPWNDS | 0.102 | 0.097898 | NDC, LTS | 2030 | 0.102 | record | 0.102 |
| Honduras | hydro | PPHDAM, PPHROR | 0.1108 | 0.135101 | BAU | 2026 | 0.135102 | pathway | 0.1108 |
| Honduras | biomass | PPBIM | 0.044 | none | - | - | 0.044 | record | 0.044 |
| Honduras | geothermal | PPGEO | 0.035 | 0.00808 | NDC, LTS | 2026 | 0.035 | record | 0.035 |
| Honduras | oil engines and turbines | PPICEDSL, PPFOI, PPGTDSL, PPGTGLP | 0.3229 | 0.808283 | BAU | 2029 | 0.808284 | pathway | 0.3229 |
| Honduras | coal | PPCOA, PPCOK | 0.06 | 0.007828 | BAU | 2026 | 0.06 | record | 0.06 |
| Honduras | natural gas | PPNGS | none | none | - | - | no limit | no limit | none |
| Honduras | biogas | PPBGS | none | none | - | - | no limit | no limit | none |
| Honduras | nuclear | PPNUC | none | none | - | - | no limit | no limit | none |
| Jamaica | solar | PPPVT, PPPVTS, PPPVD, PPPVDS | 0.0375 | 0.184046 | LTS | 2036 | 0.184047 | pathway | 0.0375 |
| Jamaica | wind | PPWNDON, PPWNDONS, PPWNDOFF | 0.0603 | 0.067881 | LTS | 2037 | 0.067882 | pathway | 0.0603 |
| Jamaica | hydro | PPHDAM, PPHROR | 0.0063 | 0.0129 | BAU, NDC, LTS | 2027 | 0.0129 | pathway | 0.0063 |
| Jamaica | biomass | PPBIM | 0.005 | none | - | - | 0.005 | record | 0.005 |
| Jamaica | geothermal | PPGEO | none | none | - | - | no limit | no limit | none |
| Jamaica | biogas | PPBGS | none | none | - | - | no limit | no limit | none |
| Jamaica | natural gas | PPNGS | 0.194 | 0.011827 | BAU | 2039 | 0.194 | record | 0.194 |
| Jamaica | oil diesel turbines and combined cycle | PPDSL | 0.114 | 0.001317 | BAU | 2039 | 0.114 | record | 0.114 |
| Jamaica | oil heavy fuel oil engines and steam | PPFOI | 0.0655 | 0.002967 | BAU | 2039 | 0.0655 | record | 0.0655 |

Groups whose limit rose: 15 (pathway above the record): Costa Rica solar and wind; Dominican solar and oil engines
and turbines; Ecuador solar and wind; Guatemala solar, wind, geothermal and oil engines and turbines; Honduras hydro
and oil engines and turbines; Jamaica solar, wind and hydro.

### Build limit keys by basis (`opt_build_limits.csv`)

| Basis | Keys |
|---|---|
| record | 1,580 |
| pathway | 1,292 |
| committed build | 1 |
| existing lower limit | 0 |
| Total | 2,873 |

By model: CR 260, RD 624, ECU 754, GUA 390, HON 442, JAM 403. The same keys are in OPT and in LTSOPT.

- The one key of basis `committed build` is Guatemala PPNGS 2030: the BAU FINAL file commits 0.6 GW, above the
  pathway pace 0.570193 (GAPS, judgement 7). The other eleven keys that carried this guard at the head now sit at or
  below the pathway limit of their group.

### Technologies that gained a limit

| Model | Technology | Group | Limit (GW) | Pathway pace from | Keys |
|---|---|---|---|---|---|
| GUA_ENERGY | PPNGS | natural gas | 0.570193 (0.6 in 2030, committed build) | BAU 2030 | 26 |
| RD_ENERGY | PPDBGS | biogas | 0.000086 | BAU 2026 | 26 |

No other technology gained a limit, and every limit written is at or above the limit of the head for the same
technology and year (`value_at_head_gw` in `opt_build_limits.csv`).

### Pathways against the new limit (`pace_against_pathways.csv`)

- 4,035 rows, the 467 rows above the record of LAC_STAGE4_FIX (BAU 122, NDC 152, LTS 193), plus `new_limit_gw`,
  `first_projection_year` and `above_new_limit`.
- **After the first projection year: 0 group-years above the new limit** (434 were above the record).
- In the first projection year (2025), left out by the rule, 32 group-years are above the new limit (GAPS,
  known-limitation candidate 1).

### Headroom (`build_rate_headroom.csv`, `build_rate_min_capacity.csv`)

**0 findings**, as at the head: in every country and year after 2024 the power plants can reach the sum of the BAU
FINAL lower limits under the new limits, and no TotalAnnualMinCapacity of BAU FINAL is above residual capacity plus
the cumulative build limit.

## Step 3. Gates

1. **Against the baseline** (`compile_diff.csv`): 83 files byte-identical (18 FINAL, 63 case files, 2 JAM_TRANSPORT
   OPT and LTSOPT); 12 OPT and LTSOPT files differ only in TotalAnnualMaxCapacityInvestment keys after 2024, each at
   the value of `opt_build_limits.csv`: CR 104, RD 364, ECU 130, GUA 260, HON 156, JAM 278 keys per file.
   `compile_diff_unexplained.csv` is empty.
2. **No limit fell:** every key is at or above the head; the two technologies that gained a limit are Guatemala PPNGS
   and the Dominican biogas plant PPDBGS, both of groups with no record and a pathway pace.
3. **Section 3 values**, pathway pace in `pace_limits_by_group.csv` (all within 0.001 GW):

   | Group | Hub value | Now | Scenario, year |
   |---|---|---|---|
   | Ecuador solar | 0.672 | 0.671739 | NDC, LTS 2032 |
   | Ecuador wind | 0.513 | 0.51266 | NDC, LTS 2032 |
   | Guatemala solar | 0.926 | 0.92608 | LTS 2036 |
   | Guatemala wind | 0.793 | 0.792718 | LTS 2036 |
   | Costa Rica wind | 0.362 | 0.362086 | LTS 2036 |
   | Costa Rica solar | 0.017 | 0.017298 | LTS 2036 |
   | Dominican solar | 0.534 | 0.533958 | LTS 2050 |
   | Jamaica solar | 0.184 | 0.184046 | LTS 2036 |
   | Jamaica wind | 0.068 | 0.067881 | LTS 2037 |
   | Guatemala geothermal | 0.235 | 0.235001 | BAU 2040 |
   | Honduras hydro | 0.135 | 0.135101 | BAU 2026 |
   | Honduras oil engines and turbines | 0.808 | 0.808283 | BAU 2029 |

4. **Checks:**
   - `glpsol --check` on the 14 rebuilt files: translates 14 of 14 files (table below).
   - Suite at `final` with `--stage4` (`gate_counts.csv`): 0 FAIL, 4,726 WARN (1,017 base, 3,709 Stage 4); no count
     moved against the head. The first run gave 2 FAIL of R5 on the two plants that gained a limit; this job's
     `scenario_difference_register.csv` lists them, and the rerun is clean (GAPS, incidents). The suite at `b1` was
     not rerun: no compiled file changed (GAPS, judgement 8).
   - Tests: test_gates 48, test_stage4 13 (5 new), test_ao_safe_save 5, test_ao_cost_repair_manager 4, all pass.
   - `py -I gates/models_table.py --check` exits 0.
5. **Final checks:** the diff touches only `stage4_apply.py`, `config/scenarios/opt_limit_classes.csv`,
   `config/scenarios/scenario_catalogue.csv`, `test_stage4.py`, `PIPELINE_WORKFLOW.md` and the job folder;
   `OSeMOSYS_Model.txt` and `build_rate_limits.csv` unchanged; `git diff --check` (cr-at-eol) clean; no em dash in the
   files this job wrote; no attribution line in the commits; generated data files stay out of git.

## `glpsol --check` per file

All 14 translate; the row and column counts equal those of the same files at the head (LAC_STAGE4_FIX REPORT): only bounds changed, not the problem's size.

| Model | File | Result | Rows | Columns |
|---|---|---|---|---|
| CR_ENERGY | OPT | translated | 2,843,282 | 2,822,927 |
| CR_ENERGY | LTSOPT | translated | 2,843,282 | 2,822,927 |
| RD_ENERGY | OPT | translated | 3,630,476 | 3,605,498 |
| RD_ENERGY | LTSOPT | translated | 3,630,476 | 3,605,498 |
| ECU_Energy | OPT | translated | 3,106,172 | 3,085,332 |
| ECU_Energy | LTSOPT | translated | 3,106,172 | 3,085,332 |
| GUA_ENERGY | OPT | translated | 2,332,713 | 2,313,175 |
| GUA_ENERGY | LTSOPT | translated | 2,332,713 | 2,313,175 |
| HON_ENERGY | OPT | translated | 2,985,802 | 2,964,283 |
| HON_ENERGY | LTSOPT | translated | 2,985,802 | 2,964,283 |
| JAM_ENERGY | OPT | translated | 4,859,689 | 4,832,548 |
| JAM_ENERGY | LTSOPT | translated | 4,859,689 | 4,832,548 |
| JAM_TRANSPORT | OPT | translated | 1,366,575 | 1,351,276 |
| JAM_TRANSPORT | LTSOPT | translated | 1,366,575 | 1,351,276 |
