"""PIPELINE_WORKFLOW.md text of LAC_RUN_FIX2 (step 7, commit 2). Applied once."""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402

p = M.ROOT / 'PIPELINE_WORKFLOW.md'
s = p.read_bytes().decode('utf-8')
crlf = '\r\n' in s
s = s.replace('\r\n', '\n')
R = [
    ("""py stage3_apply.py --root . --clean --uncap-pp-maxcap
py stage3_test.py --root .
stage3_run_all.bat
py stage3_emission_cap.py --root .
py stage3_results.py --root .
```
""", """py stage3_apply.py --root . --clean --uncap-pp-maxcap
py stage3_test.py --root .
stage3_run_all.bat BAU
py stage3_apply.py --root . --hold-base-builds
py -I gates --point final
stage3_run_all.bat NDC LTS
py stage3_emission_cap.py --root .
py stage3_results.py --root .
```

Run order (LAC_RUN_FIX2, decision F1 of 7 December 2026): BAU FINAL is solved first; `--hold-base-builds` then gives
the NDC and LTS FINAL files the solved BAU new capacity of every technology through `scenario_start_year` (rule 8 of
`stage4_apply.py`, `hold_base`); the check suite at the final point runs before the NDC and LTS solves.
`stage3_run_all.bat` solves only the scenarios it is given (all without arguments).
"""),
    ("""its anchor-year share; columns of `STAGE0_DENOMINATORS.xlsx`); `stage2_apply_v2.py` gives the plants the lower limits
that deliver that need with the controller shares: one factor for every plant of a year, so the shares and the renewable share targets are kept exactly.
""", """its anchor-year share; columns of `STAGE0_DENOMINATORS.xlsx`); `stage2_apply_v2.py` gives the plants the lower limits
that deliver that need with the controller shares: one factor for every plant of a year, so the shares and the renewable share targets are kept exactly.

## Normal hydrology, rule 8 in every scenario, routes, free output (LAC_RUN_FIX2, December 2026)

Decisions of 7 December 2026: F1, every scenario and case keeps the solved BAU new capacity through
`scenario_start_year`; F2, BAU shares rest on normal hydrology and drought belongs only to the dry hydro case; F3,
normal hydrology is the mean of the last ten history years from each country's grid operator or regulator; no
backstop in any solved file.

- Normal hydrology (`normal_hydrology.py`, tables in `inputs/history`): the operator records by plant group and the
  installed hydro capacity per year (`normal_hydrology_records.csv`, sources in `normal_hydrology_sources.csv`, record
  groups that cover several plant groups in `normal_hydrology_groups.csv`) give the normal hydro capacity factor (mean
  over `normal_hydrology_first_year` to `normal_hydrology_last_year` of the stage controller) and the normal share of
  each other plant group in the non-hydro generation (`normal_hydrology.csv`, written by `py normal_hydrology.py`,
  which also writes the operator columns and the factor used of `inputs/scenarios/dry_hydro_factors.csv`: lowest hydro
  capacity factor of the record over the normal one). Stage 1 and Stage 2 use them in every year after
  `history_end_year`: the hydro freeze of existing plants is the normal capacity factor times the hydro capacity in
  service in `anchor_year` times `capacity_pj_per_gw_year`; the other plants take the normal shares of their groups,
  split by their anchor-year proportions; the fossil decline starts from these shares. A BAU row of the Stage 2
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
"""),
]
for a, b in R:
    assert s.count(a) == 1, a[:80]
    s = s.replace(a, b)
if crlf:
    s = s.replace('\n', '\r\n')
p.write_bytes(s.encode('utf-8'))
print('workflow patched')
