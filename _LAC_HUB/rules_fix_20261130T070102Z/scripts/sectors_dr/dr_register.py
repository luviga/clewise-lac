"""Step 7, rule 7: scenario_difference_register.csv of this job = every row of LAC_ALIGN's register unchanged, plus
one row per policy measure of the Dominican sector models: every group (model, parameter, scenario, technology, fuel,
emission) whose compiled input differs from BAU (B1_Output_Params, keys missing on one side read as the parameter
default, as the suite reads the data file), with its years, an example, the measure and the rule or value id.
The measure of a group is named from measure_map below (parameter and technology prefix of each model).
Usage: python -I dr_register.py"""
import sys as _s, os as _o  # noqa: E401
_s.path.insert(0, _o.path.dirname(_o.path.abspath(__file__)))
import dr_machine as M  # noqa: E402
import dr_lib as L  # noqa: E402
import csv
from collections import defaultdict

ALIGN = M.ROOT / '_LAC_HUB' / 'align_20261124T021708Z' / 'scenario_difference_register.csv'
OUT = M.JOB / 'scenario_difference_register.csv'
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
    if model == 'RD_WASTE':
        what = {'SpecifiedAnnualDemand': 'waste and wastewater demand of the NDC (generation reduction, landfill gas '
                                         'to electricity, wastewater treated)',
                'TotalTechnologyAnnualActivityLowerLimit': 'waste and wastewater routes of the NDC (recycling, sanitary '
                                                           'landfill with methane capture, sewer treatment)',
                'TotalTechnologyAnnualActivityUpperLimit': 'waste and wastewater routes of the NDC (upper limits)'}
        m = what.get(par, f'NDC waste measure on {par}')
        rid = 'rule 1c factor of RD_WASTE in inputs/scenarios/sector_scaling_dr.csv (DR-SF-WASTE)'
    elif model == 'RD_IPPU':
        m = 'HFC consumption of the NDC (PAM 14, HFC imports at least 5 percent below BAU in 2030)'
        rid = 'rule 1c factor of RD_IPPU in inputs/scenarios/sector_scaling_dr.csv (DR-SF-IPPU, DR-SM-01)'
    else:
        if t.startswith(('LU_', 'CAM')):
            m = 'land use measures of the NDC (forest, wetland and other land areas and their removal factors)'
        elif t.startswith(('AG_', 'AGR', 'GA_', 'IMP', 'T5', 'E5AGR')):
            m = 'agriculture and livestock measures of the NDC (yields, livestock emission factors, trade)'
        elif t.startswith(('TR', 'Techs_', 'E6')):
            m = 'transport measures of the NDC model scenario (electric vehicles, mass transit, mode shift)'
        elif t.startswith(('PP', 'ELE_')):
            m = 'power measures of the NDC model scenario (plant limits, grid losses)'
        else:
            m = 'demand and efficiency measures of the NDC model scenario'
        rid = 'rule 1c factor of RD_AFOLU in inputs/scenarios/sector_scaling_dr.csv (DR-SF-AFOLU)'
    if scen == 'LTS':
        rid += '; after 2035 rule 4 continuation (LTS equals NDC through 2035)'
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
            if a >= 99999 and b >= 99999:
                continue
            if abs(a - b) <= 1e-6 * max(abs(a), abs(b)) + 1e-7:
                continue
            grp[(par, L.kget(k, 'TECHNOLOGY'), L.kget(k, 'FUEL'), L.kget(k, 'EMISSION'))].append((L.year_of(k), a, b))
        for (par, t, f, e), items in sorted(grp.items()):
            items.sort(key=lambda x: (x[0] or 0))
            ys = [i[0] for i in items if i[0] is not None]
            ex = items[len(items) // 2]
            m, rid = measure(name, par, t, f, e, scen)
            rows.append([rel, par, scen, t, f, e, 'projection' if not ys or min(ys) > 2024 else 'history',
                         len(items), min(ys) if ys else '', max(ys) if ys else '', ex[0] or '', ex[1], ex[2], m, rid])
base = ALIGN.read_bytes().decode('utf-8').replace('\r\n', '\n')   # carried byte for byte (line ends LF)
if not base.endswith('\n'):
    base += '\n'
with open(OUT, 'w', newline='', encoding='utf-8') as fh:
    fh.write(base)
    csv.writer(fh, lineterminator='\n').writerows(rows)
print(base.count('\n') - 1, 'rows carried,', len(rows), 'rows added')
