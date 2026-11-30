"""Step 3: a B1 runner reads the Tech_Adoption milestone columns from the configuration
(config/execution/Config_MOMF_T1_AB.yaml, the country's adoption_milestone_years and adoption_milestone_column)
instead of the literal columns v_2030, v_2040 and v_2050, so a 2035 column can carry the NDC value of 2035 in LTS.
A sheet without the column of a configured year reads 'interp' for it, so a row whose 2035 cell is 'interp' gives
the same path as before. Only the Tech_Adoption reading and its Linear block change; Mode_Shift keeps its columns.
The runner without the lac_tables header (JAM_TRANSPORT) gets the header the other runners carry.
Each replacement must match exactly once. Line endings are kept.
Usage: py -I patch_adoption_milestones.py <runner path from the root> [output path]
"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import re
import sys
from pathlib import Path

F = M.ROOT / sys.argv[1]
OUT = Path(sys.argv[2]) if len(sys.argv) > 2 else F
t = F.read_bytes().decode('utf-8')
crlf = '\r\n' in t
t = t.replace('\r\n', '\n')


def once(pattern, repl, text, flags=0):
    n = len(re.findall(pattern, text, flags))
    if n != 1:
        raise SystemExit(f'{F.name}: expected 1 match, found {n}: {pattern[:100]!r}')
    return re.sub(pattern, lambda m: repl(m) if callable(repl) else repl, text, flags=flags)


HEADER = ('# Values and names of this script come from the tables read by lac_tables.py (repository root).\n'
          'import sys as _LTsys\n'
          'from pathlib import Path as _LTPath\n'
          "_LTsys.path.insert(0, str(next(p for p in _LTPath(__file__).resolve().parents if (p / 'lac_tables.py').exists())))\n"
          'import lac_tables as LT\n'
          '_TC = _LTPath(__file__).resolve().parents[1].name  # the country folder that holds the model folder\n'
          "_TB1 = LT.stage_values('execution', _TC)\n")
HELPER = '''
def adoption_milestone_cells(df, n):
    """Cells of row n of the Tech_Adoption sheet in the milestone columns, in the order of the configured years
    (adoption_milestone_years, column names from adoption_milestone_column); a column the sheet does not hold reads
    'interp', so that year is interpolated."""
    out = []
    for _my in _TB1['adoption_milestone_years']:
        _col = _TB1['adoption_milestone_column'].format(year=_my)
        out.append(df.loc[n, _col] if _col in df.columns else 'interp')
    return out
'''
if '_TB1 = LT.stage_values' not in t:
    t = once(r'\nimport errno\n', lambda m: '\n' + HEADER + '\nimport errno\n', t)
t = once(r"(_TB1 = LT\.stage_values\('execution', _TC\)\n)", lambda m: m.group(1) + HELPER, t)

# reading of a Linear Tech_Adoption row
key = r"adoption_params\[ base_configuration_adoption_unique_scenario_list\[-1\] \]\[ base_configuration_adoption_group_set_list\[-1\] \]\[ 'Values' \]"
pat = (r"( +)" + key + r"\.append\( base_configuration_adoption\.loc\[ n ,'v_2030'\] \)\n"
       r" +" + key + r"\.append\( base_configuration_adoption\.loc\[ n ,'v_2040'\] \)\n"
       r" +" + key + r"\.append\( base_configuration_adoption\.loc\[ n ,'v_2050'\] \)\n")
t = once(pat, lambda m: (m.group(1) + "adoption_params[ base_configuration_adoption_unique_scenario_list[-1] ][ "
                         "base_configuration_adoption_group_set_list[-1] ][ 'Values' ].extend( "
                         "adoption_milestone_cells( base_configuration_adoption, n ) )\n"), t)

# the Linear block of the adoption rule
a = t.index("v_2030 = adoption_params[ scenario_list[s] ][ this_set ][ 'Values' ][ 1 ]")
b = t.index("if this_type == 'Logistic':", a)
blk = t[a:b]
blk = once(r"v_2030 = adoption_params\[ scenario_list\[s\] \]\[ this_set \]\[ 'Values' \]\[ 1 \]\n"
           r" +v_2040 = adoption_params\[ scenario_list\[s\] \]\[ this_set \]\[ 'Values' \]\[ 2 \] *\n"
           r" +v_2050 = adoption_params\[ scenario_list\[s\] \]\[ this_set \]\[ 'Values' \]\[ 3 \] *\n",
           "v_milestones = adoption_params[ scenario_list[s] ][ this_set ][ 'Values' ][ 1: ]\n", blk)
if "known_years = known_years_ini + _TB1['milestone_years']" in blk:
    blk = once(r"known_years = known_years_ini \+ _TB1\['milestone_years'\]",
               "known_years = known_years_ini + list( _TB1['adoption_milestone_years'] )", blk)
blk = once(r"( +)#2030\n.*?float_v2050 = 'interp' *\n",
           lambda m: (m.group(1) + "float_milestones = []\n" + m.group(1) + "for _vm in v_milestones:\n"
                      + m.group(1) + "    try:\n" + m.group(1) + "        float_milestones.append( float(_vm) )\n"
                      + m.group(1) + "    except Exception:\n" + m.group(1) + "        float_milestones.append( 'interp' )\n"),
           blk, re.S)
blk = once(r"known_values = known_value_ini \+ \[float_v2030, float_v2040, float_v2050 \]",
           "known_values = known_value_ini + float_milestones", blk)
yr = r"(?:20{d}0|_TB1\['milestone_years'\]\[{i}\])"
one = (r"( +)if v_20{d}0 != 'interp' and time_range_vector\[y\] == " + yr + r":\n"
       r" +xp_coord_known\.append\( (float\(y\)|y) \)\n"
       r" +yp_coord_known\.append\( (float\(v_20{d}0\)|v_20{d}0) \)\n"
       r" +not_known_e = False\n")


def _nc(x):
    """Later blocks: the same pattern without capture groups."""
    return (x.replace('( +)', ' +').replace('(float\\(y\\)|y)', '(?:float\\(y\\)|y)')
            .replace('(float\\(v_', '(?:float\\(v_'))


pat = one.format(d=3, i=0) + _nc(one.format(d=4, i=1)) + _nc(one.format(d=5, i=2))
blk = once(pat, lambda m: (m.group(1) + "for _vm, _my in zip( v_milestones, _TB1['adoption_milestone_years'] ):\n"
                           + m.group(1) + "    if _vm != 'interp' and time_range_vector[y] == _my:\n"
                           + m.group(1) + "        xp_coord_known.append( " + m.group(2) + " )\n"
                           + m.group(1) + "        yp_coord_known.append( "
                           + ("float(_vm)" if m.group(3).startswith("float") else "_vm") + " )\n"
                           + m.group(1) + "        not_known_e = False\n"), blk)
if re.search(r'v_20[345]0\b', blk):
    raise SystemExit(f'{F.name}: a literal milestone is left in the adoption block')
t = t[:a] + blk + t[b:]
if crlf:
    t = t.replace('\n', '\r\n')
OUT.write_bytes(t.encode('utf-8'))
print('patched', F.relative_to(M.ROOT).as_posix(), '->', OUT)
