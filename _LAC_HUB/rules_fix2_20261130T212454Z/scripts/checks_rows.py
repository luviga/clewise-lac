"""Steps 1.5, 3 and 4.2: rows of config/gates/checks.csv. Adds R12 after R11 and X4 after X3, and corrects the R5 row
(R5 reads the registers of every dated job folder). Keeps the file's LF line ends. Usage: python -I checks_rows.py"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402

p = M.ROOT / 'config' / 'gates' / 'checks.csv'
t = p.read_bytes().decode('utf-8')
old_r5 = 'has a row in the scenario difference register of the latest merged job,'
assert t.count(old_r5) == 1
t = t.replace(old_r5, 'has a row in the scenario difference register of every dated job folder,')
r12 = ('R12,R,FAIL,"in every model with an LTS and an NDC scenario, every compiled key of a year up to '
       'lts_equals_ndc_until has the same value in LTS and NDC (two values at or above no_limit_at_or_above count as '
       'equal; an absent key counts as the default of its parameter); at the b1 point the power plant limits from '
       'first_patch_year on (Stage 3 writes them) and the history years of the models whose history the pipeline '
       'equalises later are left out; at the final point nothing is left out",'
       '"none (rule of 30 November: LTS equals NDC through 2035 in every value, restriction type by period)"\n')
x4 = ('X4,X,FAIL,"in every energy model, the energy emissions of LTS in every year after lts_equals_ndc_until are at '
      'most those of NDC, within x2_tolerance as a share of the NDC value",results\n')
lines = t.split('\n')
out = []
for ln in lines:
    out.append(ln)
    if ln.startswith('R11,'):
        out.append(r12.rstrip('\n'))
    if ln.startswith('X3,'):
        out.append(x4.rstrip('\n'))
t2 = '\n'.join(out)
assert t2.count('\nR12,') == 1 and t2.count('\nX4,') == 1
p.write_bytes(t2.encode('utf-8'))
print('checks.csv rows:', t2.count('\n'))
