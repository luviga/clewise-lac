"""Factor search aid for RD_AFOLU (rule 1c), on scratch copies only: the compiled NDC data file is scaled at factor f
key by key (NDC value = BAU value + f x (NDC value - BAU value)) for the AFOLU sector keys (technologies LU_, CAM,
AG_, AGR_, GA_, IMP, T5..AGR, T5..GAN; fuels E5AGR, E5CAM, E3_), with the same physical bounds and no-limit rule as
dr_scale.py, solved with glpsol, and the solved CO2e_AFOLU emission of the target year is read from the solver
output, which is then deleted. Nothing in the repository changes; the factor found is then written into the
workbook with dr_scale.py and checked by a full compile and solve.
Usage: python -I dr_afolu_scratch.py <f> <tag> [year]
Appends to work/afolu_scratch.csv (tag, f, status, objective, CO2e_AFOLU in the year in Mt)."""
import sys as _s, os as _o  # noqa: E401
_s.path.insert(0, _o.path.dirname(_o.path.abspath(__file__)))
import dr_machine as M  # noqa: E402
import csv
import re
import subprocess
import sys
import time

sys.path.insert(0, str(M.ROOT))
from gates import gmpl  # noqa: E402

f, tag = float(sys.argv[1]), sys.argv[2]
year = sys.argv[3] if len(sys.argv) > 3 else '2030'
mdir = M.ROOT / M.MODELS['RD_AFOLU'][0]
model = str(mdir / 'OSeMOSYS_Model.txt')
dims = gmpl.model_dims(model)
B = gmpl.read_data(str(mdir / 'Executables' / 'BAU_0' / 'BAU_0.txt'), dims)
N = gmpl.read_data(str(mdir / 'Executables' / 'NDC_0' / 'NDC_0.txt'), dims)
TECH = re.compile(r'^(LU_|CAM|AG_|AGR_|GA_|IMP|T5\w*(AGR|GAN))')
FUEL = re.compile(r'^(E5AGR|E5CAM|E3_)')
UPPER = {'TotalTechnologyAnnualActivityUpperLimit', 'TotalAnnualMaxCapacity', 'TotalAnnualMaxCapacityInvestment',
         'TotalTechnologyModelPeriodActivityUpperLimit'}
SHARE = {'CapacityFactor', 'AvailabilityFactor'}
COST = {'CapitalCost', 'VariableCost', 'FixedCost'}
KEEP = {}
with open(M.JOB / 'work' / 'measure_rows_RD_AFOLU.csv', encoding='utf-8') as _fh:
    for _r in csv.DictReader(_fh):
        KEEP.setdefault(_r['parameter'], set()).add(_r['set'])


def afolu_key(name, key):
    sets = dims[name]
    for s, v in zip(sets, key):
        if s == 'TECHNOLOGY' and TECH.match(v):
            return True
        if s == 'FUEL' and name == 'SpecifiedAnnualDemand' and FUEL.match(v):
            return True
    return False


def yr(name, key):
    sets = dims[name]
    return int(key[sets.index('YEAR')]) if 'YEAR' in sets else None


out = mdir / 'Executables' / f'_scratch_{tag}'
out.mkdir(exist_ok=True)
dat = out / 'scratch.txt'
changed = 0
with open(dat, 'w', newline='\n') as fh:
    for s, mem in N.sets.items():
        fh.write(f"set {s} := {' '.join(mem)} ;\n")
    for name, pn in N.params.items():
        pb = B.params.get(name)
        vals = dict(pn.values)
        keys = set(vals) | (set(pb.values) if pb else set())
        for k in keys:
            if not afolu_key(name, k) or name in COST:
                continue
            if name in KEEP and k[dims[name].index('TECHNOLOGY')] in KEEP[name]:
                continue   # rows of a published measure loaded first (rule 1a), not scaled
            y = yr(name, k)
            if y is not None and y <= 2024:
                continue
            nv = pn.get(k, 0.0)
            bv = pb.get(k, 0.0) if pb else (pn.default or 0.0)
            if bv is None or nv is None or abs(nv - bv) <= 1e-9 * max(1, abs(bv)):
                continue
            if name in UPPER and bv >= 99999:
                continue
            v = bv + f * (nv - bv)
            if name in SHARE:
                v = min(1.0, max(0.0, v))
            elif name != 'EmissionActivityRatio':
                v = max(0.0, v)
            vals[k] = v
            changed += 1
        dflt = pn.default if pn.default is not None else 0
        fh.write(f'param {name} default {dflt} :=\n')
        for k, v in vals.items():
            fh.write(' '.join(k) + f' {v!r}\n')
        fh.write(';\n')
    fh.write('end;\n')
o = out / 'scratch_output.txt'
t0 = time.time()
subprocess.run([M.GLPSOL, '-m', model, '-d', str(dat), '-o', str(o)], capture_output=True)
st = obj = em = ''
if o.exists():
    pat = f'AnnualEmissions[RD,CO2e_AFOLU,{year}]'
    with open(o, errors='replace') as fh:
        prev = ''
        for line in fh:
            if line.startswith('Status:'):
                st = line.split(':', 1)[1].strip()
            elif line.startswith('Objective:'):
                obj = line.split('=', 1)[1].split('(')[0].strip()
            elif pat in prev and re.match(r'^\s*\d+\s+' + re.escape(pat), prev):
                toks = (prev.split(pat, 1)[1] + ' ' + line).split()
                nums = [x for x in toks if re.match(r'^-?[\d.]+(e[-+]?\d+)?$', x)]
                em = nums[0] if nums else ''
                break
            prev = line
    o.unlink()
dat.unlink()
out.rmdir()
row = [tag, f, changed, st, obj, year, em, round(time.time() - t0)]
log = M.JOB / 'work' / 'afolu_scratch.csv'
new = not log.exists()
with open(log, 'a', newline='', encoding='utf-8') as fh:
    w = csv.writer(fh, lineterminator='\n')
    if new:
        w.writerow(['tag', 'factor', 'keys_scaled', 'status', 'objective', 'year', 'CO2e_AFOLU_Mt', 'seconds'])
    w.writerow(row)
print(row)
