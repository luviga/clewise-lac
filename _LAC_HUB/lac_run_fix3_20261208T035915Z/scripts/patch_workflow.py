"""One-off patch of PIPELINE_WORKFLOW.md for LAC_RUN_FIX (rule 4 and the LTSOPT definition in words, start year, plant
need, base-check, run order, result checks). Run once: python -I patch_workflow.py <repo root>."""
import sys
from pathlib import Path

p = Path(sys.argv[1]) / 'PIPELINE_WORKFLOW.md'
s = p.read_text(encoding='utf-8')


def rep(a, b):
    global s
    assert s.count(a) == 1, a[:90]
    s = s.replace(a, b)


rep('''```
py stage4_apply.py opt                                   # OPT_FINAL_0 from BAU_FINAL_0
py stage4_apply.py ltsopt                                # LTSOPT_FINAL_0 from OPT_FINAL_0, placeholder limits
py stage4_apply.py case fuel_high --scenarios BAU NDC LTS   # <scenario>_fuel_high_FINAL_0
py stage4_apply.py case fuel_low --scenarios BAU NDC LTS
py stage4_apply.py case dry_hydro --scenarios BAU NDC LTS
py stage4_apply.py ltsopt-limits --lts-output <solved LTS -o file> --country <Country>   # by the run, after LTS
py -I gates --point final --stage4                       # the suite on the base FINAL files and every Stage 4 file
```''', '''```
py stage4_apply.py opt                                   # OPT_FINAL_0 from BAU_FINAL_0 and the solved BAU
py stage4_apply.py ltsopt                                # LTSOPT_FINAL_0 from LTS_FINAL_0 and the solved LTS
py stage4_apply.py case fuel_high --scenarios BAU NDC LTS OPT   # <scenario>_fuel_high_FINAL_0
py stage4_apply.py case fuel_low --scenarios BAU NDC LTS OPT
py stage4_apply.py case dry_hydro --scenarios BAU NDC LTS OPT
py stage4_apply.py base-check --out <folder>/base_feasibility_check.csv   # the solved base meets every limit
py -I gates --point final --stage4                       # the suite on the base FINAL files and every Stage 4 file
```''')
rep('''OPT definition (decisions of 1 and 2 December 2026): OPT is the least-cost way to meet the BAU demand with the
technologies the country's BAU model offers. LTS-OPT is OPT plus the run-written emission limit, so every rule holds
for both.

1. Same as BAU: demands, history through `history_end_year`, costs, existing plants and their retirement (OPT starts
   from the BAU FINAL file and changes only keys after `history_end_year`).''', '''OPT definition (decisions of 1 and 2 December 2026, rule 4 replaced and rule 8 added on 6 December 2026): OPT is the
least-cost way to meet the BAU demand with the technologies the country's BAU model offers, released from BAU little
by little. LTS-OPT is the LTS with its measures (demands, end-use inputs and measures of LTS), released from LTS by
the same rules until it is almost free and never fully free, plus an emission limit: it is written from the LTS FINAL
file and the solved LTS as OPT is written from the BAU FINAL file and the solved BAU (rule 2 reads the compiled LTS,
rule 5 the Stage 2 frozen outputs of LTS, rules 7 and 8 the solved LTS builds). Every rule below holds for both; "the
base" is BAU for OPT and LTS for LTS-OPT.

1. Same as the base: demands, history, costs, existing plants and their retirement; through `scenario_start_year`
   (stage controller) every key equals the base, except the build limits of rule 8.''')
rep('''4. Released: the Stage 3 share limits of power plants and the limits of vehicle types inside a vehicle class. Rows
   `R06`, `R07`, `R09`.''', '''4. Released little by little (decisions D2 to D4 of 6 December 2026): the Stage 3 share limits of power plants and
   the limits of vehicle types inside a vehicle class (rows `R06`, `R07`, `R09`). With s = `scenario_start_year` and N
   = `release_years` of the stage controller, f(y) = 1 up to s and max(0, 1 - (y - s) / N) after: a lower limit or
   minimum capacity is the released value plus f(y) times (base value minus released value), never above the base
   value, so the floors that hold the scenario on its base fall in N equal yearly steps and are gone from the Nth year
   after s; an upper limit or maximum capacity keeps the base value up to s and takes its released value after s.''')
rep('''7. Pace (decision of 2 December 2026): no plant group is built faster than the country's largest single-year
   addition on record, 2000 to 2024, or than its own BAU, NDC and LTS pathways build it, whichever is larger (row
   `OPT7`, computed set `record_or_pathway_pace`). The pathway pace of a group is the largest yearly build it needs in
   the FINAL files of the `in_use` scenarios of the catalogue, over every year after the first projection year: the
   increase of the capacity that produces the sum of its activity lower limits, where that increase exceeds the fall
   of its residual capacity (`stage4_apply.pathway_pace`, computed every run, stored in no table). A group with no
   record takes the pathway pace; a group with neither gets no limit. The limit is written as
   TotalAnnualMaxCapacityInvestment on every power plant of the group in every year after `history_end_year`; a larger
   committed build of the BAU FINAL file or a smaller maximum it already holds stays.''', '''7. Pace (decisions of 2 and 6 December 2026): the group limit is the larger of the country's largest single-year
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
   TotalAnnualMaxCapacityInvestment, its solved new capacity of that year in the base, rounded up at the sixth
   significant digit and never below the committed build.

Feasibility gate (`stage4_apply.py base-check`, before any Stage 4 solve): every limit of each OPT and LTSOPT file
(the limit parameters of the thresholds table and the emission limits) is met by the solved values of its base within
`rel_tol` and `solver_abs_tol`, so the solved base is a solution of the new file; a failure exits 1 and the rule that
wrote the limit is fixed, not the limit.''')
rep('''Dry hydro case (`stage4_cases.csv`, three rows), in every year after `history_end_year`, on any base file: the''',
    '''A case differs from its base scenario only after `scenario_start_year`: the fuel price rows and the dry hydro
factors of the years up to it keep the base values.

Dry hydro case (`stage4_cases.csv`, three rows), in every year after `scenario_start_year`, on any base file: the''')
rep('''LTS-OPT limit: AnnualEmissionLimit of each `energy_cap` label in every year after `history_end_year` equals the
solved LTS energy emissions of the label and year of the same run (read with `stage3_results.parse_glpk_output`).
The LTSOPT file holds the no-limit default there, marked by a comment line, until the run writes the values.
Which scenarios each case runs on, the solver and the run order belong to LAC_RUN.''', '''LTS-OPT limit: AnnualEmissionLimit of each `energy_cap` label in every year after `scenario_start_year` equals the
solved LTS energy emissions of the label and year of the same run (read with `stage3_results.parse_glpk_output`),
rounded up at the sixth significant digit; `stage4_apply.py ltsopt` writes them with the file, from the solved LTS
output beside the LTS FINAL file.''')
rep('''The cases run on BAU, NDC, LTS and OPT, never on LTS-OPT (decision of 2 to 5 December 2026); LTS is solved before
LTS-OPT and the LTS-OPT limits are written from the solved LTS of the same run:

```
py stage4_apply.py opt
py stage4_apply.py ltsopt
py stage4_apply.py case fuel_high --scenarios BAU NDC LTS OPT
py stage4_apply.py case fuel_low --scenarios BAU NDC LTS OPT
py stage4_apply.py case dry_hydro --scenarios BAU NDC LTS OPT
py -I gates --point final --stage4
py -I stage4_run.py --jobs 3 --log <folder>/stage4_solves.csv
```''', '''The cases run on BAU, NDC, LTS and OPT, never on LTS-OPT (decision of 2 to 5 December 2026). OPT and LTS-OPT are
written from the solved base, so Stage 3 (and the JAM_TRANSPORT base solves) come first (LAC_RUN_FIX, 6 December
2026):

```
py -I stage4_run.py --steps base --log <folder>/stage4_solves.csv          # JAM_TRANSPORT BAU, NDC, LTS
py stage4_apply.py opt
py stage4_apply.py ltsopt
py stage4_apply.py case fuel_high --scenarios BAU NDC LTS OPT
py stage4_apply.py case fuel_low --scenarios BAU NDC LTS OPT
py stage4_apply.py case dry_hydro --scenarios BAU NDC LTS OPT
py stage4_apply.py base-check --out <folder>/base_feasibility_check.csv
py -I gates --point final --stage4
py -I stage4_run.py --steps opt ltsopt cases --jobs 3 --log <folder>/stage4_solves.csv
```''')
rep('''3. `ltsopt-limits`: `stage4_apply.py ltsopt-limits` for each country with an energy model, from the solved LTS output
   of the run; a country whose LTS is not OPTIMAL gets no limits and its LTSOPT is not solved;
4. `ltsopt`: LTSOPT of every model (an LTSOPT file that still holds its placeholder comment is not solved);
   JAM_TRANSPORT has no `energy_cap` label and keeps the no-limit value;''', '''3. `ltsopt-limits`: `stage4_apply.py ltsopt-limits` for each country with an energy model, from the solved LTS output
   of the run (writes again the limits `stage4_apply.py ltsopt` already wrote; not needed in the order above);
4. `ltsopt`: LTSOPT of every model; JAM_TRANSPORT has no `energy_cap` label and keeps the no-limit value;''')
rep('''- Both solvers are found by name on PATH. `stage0_run_all.bat` and `stage3_run_all.bat` call `solve.py`;
  `stage0_run.py` writes `stage0_run_all.bat` again with a direct `glpsol` line per run, so a run puts the tracked
  file back before the Stage 0 solves. The B1 runners keep their own `glpsol` call: no later step reads a B1 solve
  output.''', '''- Both solvers are found by name on PATH. `stage0_run_all.bat`, `stage0_run_all.sh` and `stage3_run_all.bat` call
  `solve.py`; `stage0_run.py` writes the Stage 0 batch and shell files again with the same text, so a run without a
  harness follows the solver table. The batch files end without `pause`. The B1 runners keep their own `glpsol`
  call: no later step reads a B1 solve output.''')
rep('''| `build_limit_binding.csv` | OPT, LTSOPT and the cases on OPT: every power plant and year where new capacity reaches TotalAnnualMaxCapacityInvestment, with its plant group and the basis of the OPT rule 7 limit |''',
    '''| `build_limit_binding.csv` | OPT, LTSOPT and the cases on OPT: every power plant and year where new capacity reaches TotalAnnualMaxCapacityInvestment, with its plant group and the basis of the OPT rule 7 limit |
| `fuel_balance.csv` | every fuel that power plants produce, every run and year: production, use by technologies and demand (read by X9) |
| `capacity_left_out.csv` | the power plants left out of the new capacity columns and indicators (capital cost absent or at or below `placeholder_cost_at_or_below` after `history_end_year`, the plants X5 reads), with their new capacity and activity |
| `smoothness.csv` | per model and scenario without a case, the three largest year-to-year changes of energy emissions and of generation by plant group whose later year is after `history_end_year` |''')
rep('''whose capital cost is absent from the solved data file or at or below `placeholder_cost_at_or_below` in any year after
`history_end_year` has zero activity, within `abs_tol`, in every year after `history_end_year` of every solved
scenario and case (`technology_activity.csv` beside the results summary).''', '''whose capital cost is absent from the solved data file or at or below `placeholder_cost_at_or_below` in any year after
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
that deliver that need with the controller shares, frozen output and committed builds kept.''')
p.write_bytes(s.encode('utf-8'))
print('patched')
