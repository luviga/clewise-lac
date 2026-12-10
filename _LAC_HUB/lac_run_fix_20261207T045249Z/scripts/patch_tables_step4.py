"""One-off update of the class table and the OPT and LTSOPT catalogue rows for LAC_RUN_FIX step 4 (wording of rule 4,
rule 7, rule 8 and the LTSOPT definition). Run once: python -I patch_tables_step4.py <repo root>."""
import csv
import io
import sys
from pathlib import Path

root = Path(sys.argv[1])


def edit(path, key, fn):
    p = root / path
    text = p.read_text(encoding='utf-8')
    rows = list(csv.DictReader(io.StringIO(text)))
    fields = list(rows[0])
    n = 0
    for r in rows:
        if key(r):
            fn(r)
            n += 1
    out = io.StringIO()
    w = csv.DictWriter(out, fields, lineterminator='\n')
    w.writeheader()
    w.writerows(rows)
    p.write_bytes(out.getvalue().encode('utf-8'))
    return n


REL = ("; released gradually after scenario_start_year (OPT rule 4 of 6 December 2026: the base value through the start "
       "year, then released value + f x (base value - released value) with f = 1 - (year - start year) / release_years, "
       "0 from the last release year; never above the base value)")
REL_UP = ("; released after scenario_start_year (OPT rule 4 of 6 December 2026: the base value through the start year, the "
          "released value after it)")


def r06(r):
    r['basis'] = r['basis'] + REL


def r07(r):
    r['basis'] = r['basis'] + REL_UP


def r09(r):
    r['basis'] = r['basis'] + (REL_UP if ('Upper' in r['parameter'] or 'Max' in r['parameter']) else REL)


def opt7(r):
    r['basis'] = ("OPT rule 7, pace: a power plant of a plant group of the build rate table of its country "
                  "(config/scenarios/rules, largest single-year addition on record, 2000 to 2024) gets, as "
                  "TotalAnnualMaxCapacityInvestment in GW in every year after scenario_start_year, the larger of (a) "
                  "the group limit divided by the number of plants of the group on the menu of the scenario (in the "
                  "data file and not held at capacity 0 by OPT rule 2; ASSUMPTION: a group's yearly additions are "
                  "shared equally among its plant types) and (b) the largest new capacity of the plant in any year "
                  "after scenario_start_year in the solved base scenario of the file; the group limit is the larger of "
                  "the group's record and its pathway pace: the largest yearly build the group needs in the FINAL data "
                  "files of the scenarios of group in_use of the scenario catalogue (BAU, NDC and LTS), over every year "
                  "after scenario_start_year (build needed: the increase of the capacity that produces the sum of the "
                  "group's activity lower limits, where that increase exceeds the fall of residual capacity), computed "
                  "every run from those files and stored in no table; a group with no record takes the pathway pace, a "
                  "group with neither gets no limit; where the base FINAL data file commits a larger build "
                  "(TotalAnnualMinCapacityInvestment) the limit is that build, and a smaller "
                  "TotalAnnualMaxCapacityInvestment of the file stays. Rule 8 (no building in the past, in the code "
                  "of the Stage 4 rule): in every year up to scenario_start_year every power plant gets, as "
                  "TotalAnnualMaxCapacityInvestment, its solved new capacity of that year in the base scenario, rounded "
                  "up at the sixth significant digit and never below the committed build")


n = edit('config/scenarios/opt_limit_classes.csv', lambda r: r['rule_id'] == 'R06', r06)
n += edit('config/scenarios/opt_limit_classes.csv', lambda r: r['rule_id'] == 'R07', r07)
n += edit('config/scenarios/opt_limit_classes.csv', lambda r: r['rule_id'] == 'R09', r09)
n += edit('config/scenarios/opt_limit_classes.csv', lambda r: r['rule_id'] == 'OPT7', opt7)
print('class rows', n)

OPT = ("least cost: the least-cost way to meet the BAU demand with the technologies the BAU model offers, released from "
       "BAU little by little; written by the Stage 4 rule from the BAU FINAL data file and the solved BAU. Through "
       "scenario_start_year the file equals BAU (decision D1 of 6 December 2026). Rule 1: demands, history, costs, "
       "existing plants and their retirement as in BAU. Rule 2: a power plant whose maximum capacity is 0 in every year "
       "after history_end_year in the compiled BAU keeps 0 after the start year, and hydrogen stays out (rows OPT2 and "
       "R02 of the OPT class table). Rule 3: a power plant or vehicle type with no capital cost above "
       "placeholder_cost_at_or_below keeps every limit it has in BAU (row OPT3; thresholds table; suite check R13). "
       "Rule 4 (decisions D2 to D4 of 6 December 2026): after the start year the Stage 3 share limits of power plants "
       "and the limits of vehicle types inside a vehicle class are released gradually over release_years: a lower "
       "limit falls from its BAU value in equal yearly steps to its released value, which it reaches release_years "
       "after the start year, so OPT is never fully free in the first years and free of these floors in the last "
       "decade; an upper limit takes its released value after the start year (rows R06, R07, R09; stage controller "
       "scenario_start_year and release_years). Rule 5: the frozen output of existing hydro as the released value of "
       "its floor, the BAU upper limit of biomass, bagasse, biogas and geothermal plants, residual capacity and "
       "committed builds are kept (rows R06 with the Stage 2 frozen outputs FLOOR_LOWER, R05, R01, R03). Rule 6: the "
       "limits of vehicle class and mode technologies stay as in BAU, so travel never moves between classes or modes, "
       "and JAM_TRANSPORT keeps every BAU limit (rows OPT6a and OPT6b). Rule 7: each plant of a plant group may add, "
       "per year after the start year, its share of the group limit (the larger of the country's largest "
       "single-year addition on record, 2000 to 2024, and the group's own BAU, NDC and LTS pathway pace) or its own "
       "largest addition in the solved BAU, whichever is larger (row OPT7). Rule 8: no plant is built in a year up to "
       "the start year beyond what the solved BAU builds. No emission limit")
LTSOPT = ("least cost under the LTS: the LTS with its measures (demands, end-use inputs and measures of LTS), released "
          "from LTS little by little until it is almost free and never fully free (decision D3 of 6 December 2026); "
          "written by the Stage 4 rule from the LTS FINAL data file and the solved LTS by the rules of OPT (held in "
          "the same tables, read on LTS: rule 2 on the compiled LTS, rule 5 with the Stage 2 frozen outputs of LTS, "
          "rule 7 with the solved LTS builds, rule 8 with the solved LTS builds up to the start year), plus a yearly "
          "energy emission limit on the energy_cap labels after scenario_start_year equal to the solved LTS energy "
          "emissions of the same run, rounded up at the sixth significant digit; the solved LTS is a solution of the "
          "file (feasibility gate base-check of the Stage 4 rule)")


def opt(r):
    r['description'] = OPT


def ltsopt(r):
    r['description'] = LTSOPT


n = edit('config/scenarios/scenario_catalogue.csv', lambda r: r['role'] == 'opt', opt)
n += edit('config/scenarios/scenario_catalogue.csv', lambda r: r['role'] == 'lts_optimal', ltsopt)
print('catalogue rows', n)
