# GAPS LAC_STAGE4_PACE 20261203T024705Z

## Judgement calls

1. **A pathway pace of 0 is no pace.** The brief says a group with no record takes the pathway pace and a group with
   neither gets no limit. A group whose pathways need no build after the first projection year would otherwise get a
   limit of 0, which would close the group in OPT. `stage4_apply.group_limit` reads a pace of 0 (or none) as no pace,
   so such a group keeps its record, or gets no limit when it has no record. This matches the brief's expectation for
   the Dominican biogas plant ("if its pathway pace is above 0"). Six groups get no limit: Ecuador geothermal, Honduras
   natural gas, biogas and nuclear, Jamaica geothermal and biogas. None of them has a record or a build in any pathway.
2. **The pace is rounded up to the digits the data file writes.** `fmt` writes 6 decimals. A pace written with
   ordinary rounding can fall up to 0.0000005 GW below the build it was computed from. `group_limit` rounds the pace
   up to 6 decimals instead (for example Costa Rica wind 0.362086 becomes 0.362087), so the written limit is never
   below the build the pathway needs. `pathway_pace_gw` in the tables holds the unrounded pace rounded to 6 decimals.
   The constant `FILE_DIGITS` (6) now feeds both `fmt` and this rounding; it is a format setting, not a model value.
3. **Ties between scenarios.** Where two or three scenarios reach the same largest build (within `PACE_TIE`, 1e-9 GW),
   `pathway_scenario` lists them all (for example `NDC|LTS` for Ecuador solar and wind) and `pathway_year` is the
   first year in which the largest build is reached. The NDC and LTS pathways are equal through 2035 by design.
4. **Where the function lives.** The brief allows `stage4_apply.py` or a module it imports. A new module would be a
   file outside the write scope, so the functions are in `stage4_apply.py` (`build_rate_groups`, `pace_view`,
   `pathway_builds`, `pathway_pace`, `group_limit`, `build_rate_detail`). They read the FINAL files with the suite's
   own reader (`gates.gmpl`, `gates.view.View`), which is the reader the LAC_STAGE4_FIX table used, so the 4,035 rows
   of `pace_against_pathways.csv` come out the same to 1e-9 in every column.
5. **Computed set renamed.** The OPT7 row's `computed_set` was `build_rate_table`; it is now `record_or_pathway_pace`,
   so the name states the rule. No other code or table named the old set.
6. **LTSOPT wording.** The LTSOPT row of the scenario catalogue had no wording of rule 7 (it said "OPT (its seven
   rules, held in the same tables)"). The rule 7 sentence is added inside that bracket, so both rows state it.
7. **The committed build guard where the pathway pace is below the BAU commitment.** Guatemala PPNGS (no record) has a
   pathway pace of 0.570 GW (BAU, 2030) from the activity lower limits, while the BAU FINAL file commits a build of
   0.6 GW in 2030 (TotalAnnualMinCapacityInvestment). The guard of LAC_STAGE4_FIX writes 0.6 there; that is the only
   key of basis `committed build`. The other eleven keys that carried the guard at the head now sit at or below the
   pathway limit of their group, because the pace includes those BAU builds (Jamaica PPHROR 2027 needs exactly 0.0129,
   the hydro pace).
8. **Suite at `b1` not rerun.** No compiled file changed (the job rebuilds only OPT and LTSOPT from the FINAL files),
   so the `b1` counts are those of the head: 0 FAIL, 5,346 WARN. Only the suite at `final` with `--stage4` was run.
9. **Job scripts.** The scripts of LAC_STAGE4_FIX were copied into `scripts/` so they write into this job folder;
   `baseline_pace.py` is a changed copy of `baseline.py` (FINAL and Stage 4 files only); `pace_tables.py` and
   `compare_pace.py` are new. Copies not used by this job were removed before the job folder commit.

## Known-limitation candidates

1. **The first projection year.** In 2025, 32 group-years of BAU, NDC and LTS need more than the new limit (for example
   Dominican oil engines and turbines 2.77 GW against 0.502, Ecuador natural gas 0.218 against 0.146). The rule leaves
   that year out because it measures the step from the last history year, and the headroom check finds that OPT can
   still meet every BAU lower limit in 2025. Whether the 2025 step of the pathways is a real build or a calibration
   artefact of Stage 3 is not checked here.
2. **A pace from lower limits only.** The pathway pace reads the activity lower limits of the FINAL files. A pathway
   that grows a group through upper limits alone, or through committed builds without a lower limit, is not counted.
   Guatemala PPNGS (judgement 7) shows one such case; the guard covers it.
3. **The limit is per plant, the pace per group.** As at the head, the group limit is written on every plant of the
   group, so a group of several plants can grow faster than its limit in OPT. The comparison of the brief (group need
   against group limit) does not test that.
4. **A very small limit.** The Dominican biogas plant PPDBGS gets 0.000086 GW a year (0.086 MW), from a BAU build of
   0.085 MW in 2026. It is the rule as decided, but it nearly closes the plant in OPT.
5. **A limit that moves with the pathways.** The limit of OPT and LTS-OPT now changes whenever a BAU, NDC or LTS FINAL
   file changes. A rerun of Stage 3 must be followed by a rerun of `stage4_apply.py opt` and `ltsopt`, as before, but
   now the OPT build limits move too.

## Left unchecked

- No energy solve (by the brief). Feasibility of OPT and LTS-OPT under the new limits is not tested beyond
  `glpsol --check` and the static headroom check.
- The suite at `b1` was not rerun (judgement 8).

## Incidents

- The temporary folder was emptied at the end except `downloads`: the baseline copy `head` was deleted after the
  comparison of step 3.

- The first suite run at `final` with `--stage4` gave 2 FAIL of R5: the two plants that gained a limit (RD PPDBGS and
  GUA PPNGS, TotalAnnualMaxCapacityInvestment in OPT, 26 cells each) differ from BAU with no row in any scenario
  difference register. The other changed keys were covered by the register of LAC_STAGE4_FIX, which names the cells,
  not the values. This job's register (`scenario_difference_register.csv`, written by `stage4_register_pace.py`)
  lists every key in which OPT differs from BAU and LTSOPT from OPT, with the rule 7 measure reworded. The rerun gives
  0 FAIL and the same 4,726 WARN as the head.

- A heredoc patch of `test_stage4.py` failed on a backslash (a known trap of this shell); the change was made with the
  file editor instead. Nothing was written by the failed patch.
