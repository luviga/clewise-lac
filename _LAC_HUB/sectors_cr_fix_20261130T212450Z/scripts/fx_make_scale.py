"""Writes scripts/fx_scale.py from the original job's cr_scale2.py with every factor fixed at 1 (rule N1 of
30 November 2026). Changes, and nothing else:
- the factor of every year is 1 (f_of_year returns 1; the NDC 2035 factor F35 is 1 and no longer read from
  inputs/scenarios/sector_scaling_cr.csv, which this job deletes);
- the original NDC values, the DCC values and the measure rows are read from the original job's work folder;
- the table of written cells goes to this job's work folder (work/fx_scaled_<model>_<mode>.csv);
- workbook writes take the shared Excel lock under this job's name (fx_wb.py).
Usage: python -I fx_make_scale.py"""
from pathlib import Path

HERE = Path(__file__).resolve().parent
src = HERE.parents[1] / 'sectors_cr_20261130T070101Z' / 'scripts' / 'cr_scale2.py'
t = src.read_bytes().decode('utf-8')
nl = '\r\n' if '\r\n' in t else '\n'
t = t.replace('\r\n', '\n')
reps = [
    ('import cr_wb  # noqa: E402', 'import fx_wb as cr_wb  # noqa: E402'),
    ("work = M.JOB / 'work'\nwork.mkdir(exist_ok=True)\nof, df = work / f'ndc_original_{name}.csv', work / f'dcc_{name}.csv'",
     "work = M.JOB / 'work'\nwork.mkdir(exist_ok=True)\nsrc_work = M.ROOT / '_LAC_HUB' / 'sectors_cr_20261130T070101Z' / 'work'\n"
     "of, df = src_work / f'ndc_original_{name}.csv', src_work / f'dcc_{name}.csv'"),
    ("mf = work / f'measure_rows_{name}.csv'", "mf = src_work / f'measure_rows_{name}.csv'"),
    ("def f_of_year(y):\n", "def f_of_year(y):\n    return 1.0   # rule N1: no factor\n"),
    ("F35 = 1.0\n_st = M.ROOT / 'inputs' / 'scenarios' / 'sector_scaling_cr.csv'\nif _st.exists():",
     "F35 = 1.0   # rule N1: no factor; the scaling table is not read\n_st = M.ROOT / 'inputs' / 'scenarios' / 'sector_scaling_cr.csv'\nif False:"),
    ("'rule 1c' if mode == 'ndc' else 'rule 4a and 4c'", "'rule 1c at factor 1' if mode == 'ndc' else 'rule 4a'"),
    ("with open(work / f'scaled_{name}_{mode}.csv', 'w'", "with open(work / f'fx_scaled_{name}_{mode}.csv', 'w'"),
]
for a, b in reps:
    if t.count(a) != 1:
        raise SystemExit(f'pattern found {t.count(a)} times: {a[:60]}')
    t = t.replace(a, b)
head = ('"""fx_scale.py: cr_scale2.py of the original job with every factor fixed at 1 (written by fx_make_scale.py;\n'
        'see that file for the changes). The original docstring follows.\n\n')
t = head + t[3:]
(HERE / 'fx_scale.py').write_bytes(t.replace('\n', nl).encode('utf-8'))
print('fx_scale.py written')
