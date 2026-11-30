"""fx_register.py: cr_register.py of the original job with the changes listed in fx_make_register.py.
The original docstring follows.

Step 7, rule 7: scenario_difference_register.csv of this job, for the Costa Rica sector models only: one row per
policy measure, every group (model, parameter, scenario, technology, fuel, emission) whose compiled input differs
from BAU (B1_Output_Params, keys missing on one side read as the parameter default, as the suite reads the data
file), with its years, an example, the measure and the rule or value id. The measure of a group is named by
measure() below (parameter and technology prefix of each model). Rows of other models are not carried: the suite
reads every job folder's register.
Usage: python -I cr_register.py"""
import sys as _s, os as _o  # noqa: E401
_s.path.insert(0, _o.path.dirname(_o.path.abspath(__file__)))
import cr_machine as M  # noqa: E402
import cr_lib as L  # noqa: E402
import csv
from collections import defaultdict

OUT = M.ROOT / '_LAC_HUB' / 'sectors_cr_20261130T070101Z' / 'scenario_difference_register.csv'
DEFAULTS = {}


def defaults(mdir):
    import openpyxl
    wb = openpyxl.load_workbook(mdir / 'B1_Default_Param.xlsx', read_only=True)
    rows = list(wb.worksheets[0].iter_rows(values_only=True))
    h = rows[0]
    return {r[h.index('Parameter')]: float(r[h.index('Default_Value')]) for r in rows[1:] if r[0]}


def measure(model, par, tech, fuel, emi, scen):
    """Plain-words measure and rule id of a group."""
    t = tech or fuel or emi
    if model == 'CR_WASTE':
        what = {'SpecifiedAnnualDemand': 'solid waste generated in the NDC (generation per person below 1.3 kg a day, RE-1)',
                'TotalTechnologyAnnualActivityLowerLimit': 'solid waste and wastewater routes of the NDC (valorisation, '
                                                           'composting and organic treatment, sewer treatment; RE-1 to RE-3)',
                'TotalTechnologyAnnualActivityUpperLimit': 'solid waste and wastewater routes of the NDC (upper limits; '
                                                           'RE-1 to RE-3)',
                'EmissionActivityRatio': 'waste emission factors of the NDC'}
        m = what.get(par, f'NDC waste measure on {par}')
        rid = 'the model NDC measures at their own level, no factor (NDC 3.0 contributions RE-1 to RE-3; CR-SF-WASTE-2030 and CR-SF-WASTE-2035 compared in published_totals_comparison.csv)'
    elif model == 'CR_IPPU':
        if par == 'InputActivityRatio':
            m = 'clinker per unit of cement 0.66 in 2030 and 0.62 in 2035 (PIUP-2), with raw materials as the rest'
            rid = 'CR-SM-CLK-2030; CR-SM-CLK-2035 (measure_cells.csv)'
        elif par == 'CapitalCost':
            m = 'HFC equipment capital cost (the same in every scenario)'
            rid = 'rule 6 (cost_cells.csv)'
        elif t == 'PROD_CLK_TRAD':
            m = 'clinker production limit of the NDC (clinker ratio times cement demand; PIUP-2)'
            rid = 'the model NDC limit at its own level, no factor: clinker ratio times cement demand (PIUP-2)'
        else:
            m = 'HFC demand of refrigeration, air conditioning, fire protection, aerosols and foams of the NDC (PIUP-1)'
            rid = 'the model NDC measures at their own level, no factor (NDC 3.0 contribution PIUP-1)'
    else:
        if t.startswith(('BOSMAN', 'DEF', 'CAM', 'DEG', 'NOST', 'E5BOSMAN', 'E5DEF', 'E5PAS', 'E5OTL', 'E5NOST', 'E5FORCOV',
                         'T5', 'E5COV', 'AGRWOD')):
            m = 'forest and land measures of the NDC (forest area kept, deforestation near zero, forest cover and urban cover; FOLU-1 to FOLU-4)'
        elif t.startswith(('HRD', 'PRO', 'LNDGAN', 'GAN')):
            m = 'livestock measures of the NDC (emission factors of cattle and pigs, compensation in agroforestry; AG-6)'
        else:
            m = 'crop measures of the NDC (fertiliser, rice and liming emission factors, yields; AG-1 to AG-5, AG-7)'
        rid = 'the model NDC measures at their own level, no factor (NDC 3.0 contributions AG-1 to AG-7 and FOLU-1 to FOLU-4)'
    if scen == 'LTS':
        rid += ('; LTS equals NDC through 2035; after 2035 a straight line from the NDC value of 2035 to the 2050 value of the '
                'model own long-term scenario, no factor (where that scenario holds the NDC value, as for the HFC rows, LTS equals NDC)')
    return m, rid


rows = []
for name, (rel, *_rest) in M.MODELS.items():
    mdir = M.ROOT / rel
    dflt = defaults(mdir)
    for scen in ('NDC', 'LTS'):
        grp = defaultdict(list)
        for par, k, vb, vp in L.diff_folders(mdir / 'B1_Output_Params' / 'BAU', mdir / 'B1_Output_Params' / scen):
            d = dflt.get(par, 0.0)
            a = L.num(vb) if vb is not None else d
            b = L.num(vp) if vp is not None else d
            if a is None or b is None:
                continue
            if abs(a - b) <= 1e-6 * max(abs(a), abs(b)) + 1e-7:
                continue
            grp[(par, L.kget(k, 'TECHNOLOGY').strip(), L.kget(k, 'FUEL').strip(), L.kget(k, 'EMISSION').strip())].append((L.year_of(k), a, b))
        for (par, t, f, e), items in sorted(grp.items()):
            items.sort(key=lambda x: (x[0] or 0))
            ys = [i[0] for i in items if i[0] is not None]
            ex = items[len(items) // 2]
            m, rid = measure(name, par, t, f, e, scen)
            rows.append([rel, par, scen, t, f, e, 'projection' if not ys or min(ys) > 2024 else 'history',
                         len(items), min(ys) if ys else '', max(ys) if ys else '', ex[0] or '', ex[1], ex[2], m, rid])
HEAD = ['model', 'parameter', 'scenario', 'technology', 'fuel', 'emission', 'year_group', 'cells', 'first_year',
        'last_year', 'example_year', 'bau_value', 'policy_value', 'policy_measure', 'source']
with open(OUT, 'w', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh, lineterminator='\n')
    w.writerow(HEAD)
    w.writerows(rows)
print(len(rows), 'rows')
