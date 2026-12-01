"""Step 8.4: compile comparison with the head, data file by data file and key by key (every parameter): the compiled _0
files of the sixteen models and the 18 FINAL files of the energy chain. Each difference is tied to the step that
explains it:
  step 1  LTS of CR_ENERGY and RD_ENERGY (_0 and FINAL): TotalAnnualMaxCapacity of the eight classes whose NDC row has
          another restriction type, years up to lts_equals_ndc_until (history years of the _0 files included: the
          FINAL files equalise them);
  step 2  LTS FINAL of DominicanRepublic and Honduras: AnnualEmissionLimit, and the power plant limits Stage 3 writes
          (stage3_patched_parameters, power plant prefixes) and their build limits (TotalAnnualMaxCapacityInvestment,
          TotalAnnualMinCapacityInvestment), from cap_start_year;
  step 5  NDC and LTS of the sector models: keys whose parameter and technology or fuel (or emission) is a row of
          unscaled_cells.csv (the unscaled cells and the LTS lines that start from them);
  step 6  LTS of the sector models: keys of a row of lts_ndc_sector_cells.csv.
BAU never changes. Anything else is unexplained (compile_diff_unexplained.csv must be empty).
Usage: python -I compile_diff2.py <head root> <new root>"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import csv
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(M.ROOT))
import lac_tables as LT  # noqa: E402
from gates import config as GC  # noqa: E402
from gates import gmpl  # noqa: E402

head, new = Path(sys.argv[1]), Path(sys.argv[2])
thr = GC.thresholds(M.ROOT)
models = {m['model']: m for m in GC.models(M.ROOT)}
SIXTEEN = ['CR_ENERGY', 'RD_ENERGY', 'ECU_Energy', 'GUA_ENERGY', 'HON_ENERGY', 'JAM_ENERGY', 'JAM_TRANSPORT',
           'RD_AFOLU', 'RD_IPPU', 'RD_WASTE', 'ECU_AGR', 'ECU_IPPU', 'ECU_USCUSS', 'ECU_WASTE', 'JAM_AFOLU', 'JAM_WASTE']
finals = GC.final_folder(M.ROOT)
UNTIL = int(float(LT.controller('lts_equals_ndc_until', '1')))
CAP_START = int(float(LT.controller('cap_start_year', '3')))
LTS, NDC, BAU = LT.scenario('lts'), LT.scenario('ndc'), LT.scenario('base')
PP = tuple(p.upper() for p in LT.techs('power_plant_prefix'))
PATCHED = set(str(thr['stage3_patched_parameters']).split('|')) | {'AnnualEmissionLimit',
                                                                    'TotalAnnualMaxCapacityInvestment',
                                                                    'TotalAnnualMinCapacityInvestment'}
STEP1 = {('CR_ENERGY', t) for t in ('TRNSUVDSL', 'TRNTAXDSL')} | \
        {('RD_ENERGY', t) for t in ('TRAUTELE', 'TRSUVELE', 'TRMOTELE', 'TRBPUELE', 'TRMBSELE', 'TRYLFELE')}
CAPPED = {'DominicanRepublic', 'Honduras'}
COUNTRY = {LT.model_path(c): c for c in LT.countries()}


def cells(name):
    out = set()
    f = M.JOB / name
    if f.exists():
        for r in csv.DictReader(open(f, encoding='utf-8')):
            out.add((r['model'], r['parameter'], r['set'].strip()))
    return out


S5, S6 = cells('unscaled_cells.csv'), cells('lts_ndc_sector_cells.csv')


def explain(mname, scen, par, key, sets, final):
    yi = sets.index('YEAR') if 'YEAR' in sets else None
    y = int(key[yi]) if yi is not None else None
    items = {key[sets.index(s)].strip() for s in ('TECHNOLOGY', 'FUEL', 'EMISSION') if s in sets}
    if scen == BAU:
        return ''
    if scen == LTS and par == 'TotalAnnualMaxCapacity' and y is not None and y <= UNTIL and \
            any((mname, t) in STEP1 for t in items):
        return 'step 1'
    country = COUNTRY.get(models[mname]['path'])
    if final and scen == LTS and country in CAPPED and par in PATCHED and y is not None and y >= CAP_START and \
            (par == 'AnnualEmissionLimit' or any(t.upper().startswith(PP) for t in items)):
        return 'step 2'
    if scen in (NDC, LTS) and any((mname, par, t) in S5 for t in items):
        return 'step 5'
    if scen == LTS and any((mname, par, t) in S6 for t in items):
        return 'step 6'
    return ''


rows = []
for mname in SIXTEEN:
    m = models[mname]
    dims = gmpl.model_dims(str(M.ROOT / m['path'] / 'OSeMOSYS_Model.txt'))
    for s in m['scenarios'].split('|'):
        folders = [(f'{s}_0', False)] + ([(finals[s], True)] if m['stage3'] == 'yes' and s in finals else [])
        for folder, final in folders:
            fa = head / m['path'] / 'Executables' / folder / f'{folder}.txt'
            fb = new / m['path'] / 'Executables' / folder / f'{folder}.txt'
            if not fa.exists() or not fb.exists():
                rows.append(dict(model=mname, file=folder, scenario=s, parameter='(file)', key='',
                                 head='present' if fa.exists() else 'missing', new='present' if fb.exists() else 'missing',
                                 step=''))
                continue
            da, db = gmpl.read_data(str(fa), dims), gmpl.read_data(str(fb), dims)
            for par, sets in dims.items():
                pa, pb = da.params.get(par), db.params.get(par)
                if pa is None and pb is None:
                    continue
                dfa = pa.default if pa is not None and pa.default is not None else 0.0
                dfb = pb.default if pb is not None and pb.default is not None else dfa
                for k in set(pa.values if pa else {}) | set(pb.values if pb else {}):
                    a = pa.values.get(k, dfa) if pa else dfa
                    b = pb.values.get(k, dfb) if pb else dfb
                    if abs((a or 0.0) - (b or 0.0)) > thr['rel_tol'] * max(abs(a or 0), abs(b or 0)) + thr['abs_tol']:
                        rows.append(dict(model=mname, file=folder, scenario=s, parameter=par, key='|'.join(k), head=a,
                                         new=b, step=explain(mname, s, par, k, sets, final)))
F = ['model', 'file', 'scenario', 'parameter', 'key', 'head', 'new', 'step']
for name, rr in (('compile_diff.csv', rows), ('compile_diff_unexplained.csv', [r for r in rows if not r['step']])):
    with open(M.JOB / name, 'w', newline='', encoding='utf-8') as fh:
        w = csv.DictWriter(fh, fieldnames=F, lineterminator='\n')
        w.writeheader()
        w.writerows(sorted(rr, key=lambda r: (r['model'], r['file'], r['parameter'], r['key'])))
print(len(rows), 'differences;', sum(1 for r in rows if not r['step']), 'unexplained')
for k, n in sorted(Counter((r['model'], r['file'], r['step'] or 'UNEXPLAINED') for r in rows).items()):
    print(' ', k, n)
