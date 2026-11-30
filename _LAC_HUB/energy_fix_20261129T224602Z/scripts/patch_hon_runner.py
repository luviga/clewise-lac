"""Step 2.1: the Honduras B1 runner reads the milestone columns of Mode_Shift and Tech_Adoption from the configuration
(config/execution/Config_MOMF_T1_AB.yaml, Honduras: milestone_years and milestone_column) instead of the literal
columns v_2030, v_2040 and v_2050. A sheet without the column of a configured year reads 'interp' for it (the
runner interpolates that year), so Mode_Shift keeps its former paths with the 2035 year added to the list.
Each replacement must match exactly the expected number of times. Usage: py -I patch_hon_runner.py
"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402

F = M.ROOT / 'Honduras' / 'HON_ENERGY' / 'B1_Base_Scenarios_Adj_Parallel_Honduras.py'
t = F.read_text(encoding='utf-8')
crlf = '\r\n' in t
t = t.replace('\r\n', '\n')


def rep(old, new, count):
    global t
    n = t.count(old)
    if n != count:
        raise SystemExit(f'expected {count} matches, found {n}: {old[:90]!r}')
    t = t.replace(old, new)


HELPER = '''def milestone_cells(df, n):
    """Cells of row n of a configuration sheet in the milestone columns, in the order of the milestone years of the
    configuration (milestone_years, column names from milestone_column); a column the sheet does not hold reads
    'interp', so that year is interpolated."""
    out = []
    for _my in _TB1['milestone_years']:
        _col = _TB1['milestone_column'].format(year=_my)
        out.append(df.loc[n, _col] if _col in df.columns else 'interp')
    return out
#
def interpolation_blend('''
rep('def interpolation_blend(', HELPER, 1)

# reading: Mode_Shift and Tech_Adoption rows (Linear type)
for sheet, var in (('modeshift', 'base_configuration_modeshift'), ('adoption', 'base_configuration_adoption')):
    key = f"{var}_unique_scenario_list[-1] ][ {var}_group_set_list[-1] ][ 'Values' ]"
    old = (f"            {sheet}_params[ {key}.append( {var}.loc[ n ,'v_2030'] )\n"
           f"            {sheet}_params[ {key}.append( {var}.loc[ n ,'v_2040'] )\n"
           f"            {sheet}_params[ {key}.append( {var}.loc[ n ,'v_2050'] )\n")
    new = f"            {sheet}_params[ {key}.extend( milestone_cells( {var}, n ) )\n"
    rep(old, new, 1)

# use: the three mode-shift blocks and the adoption block compare each milestone cell with its configured year
old_get = ("                    v_2030 = {p}[ scenario_list[s] ][ this_set ][ 'Values' ][ 1 ]\n"
           "                    v_2040 = {p}[ scenario_list[s] ][ this_set ][ 'Values' ][ 2 ]{sp}\n"
           "                    v_2050 = {p}[ scenario_list[s] ][ this_set ][ 'Values' ][ 3 ]\n")
new_get = ("                    v_milestones = {p}[ scenario_list[s] ][ this_set ][ 'Values' ][ 1: ]\n")
rep(old_get.format(p='modeshift_params', sp='                '), new_get.format(p='modeshift_params'), 2)
rep(old_get.format(p='adoption_params', sp=''), new_get.format(p='adoption_params'), 1)

ms_float = '''                        if v_2030 != 'interp' and time_range_vector[y] == _TB1['milestone_years'][0]:
                            xp_coord_known.append( float(y) )
                            yp_coord_known.append( float(v_2030) )
                            not_known_e = False
                        if v_2040 != 'interp' and time_range_vector[y] == _TB1['milestone_years'][1]:
                            xp_coord_known.append( float(y) )
                            yp_coord_known.append( float(v_2040) )
                            not_known_e = False
                        if v_2050 != 'interp' and time_range_vector[y] == _TB1['milestone_years'][2]:
                            xp_coord_known.append( float(y) )
                            yp_coord_known.append( float(v_2050) )
                            not_known_e = False
'''
ms_float_new = '''                        for _vm, _my in zip( v_milestones, _TB1['milestone_years'] ):
                            if _vm != 'interp' and time_range_vector[y] == _my:
                                xp_coord_known.append( float(y) )
                                yp_coord_known.append( float(_vm) )
                                not_known_e = False
'''
rep(ms_float, ms_float_new, 2)  # first mode-shift block and the adoption block
ms_raw = '''                        if v_2030 != 'interp' and time_range_vector[y] == _TB1['milestone_years'][0]:
                            xp_coord_known.append( y )
                            yp_coord_known.append( v_2030 )
                            not_known_e = False
                        if v_2040 != 'interp' and time_range_vector[y] == _TB1['milestone_years'][1]:
                            xp_coord_known.append( y )
                            yp_coord_known.append( v_2040 )
                            not_known_e = False
                        if v_2050 != 'interp' and time_range_vector[y] == _TB1['milestone_years'][2]:
                            xp_coord_known.append( y )
                            yp_coord_known.append( v_2050 )
                            not_known_e = False
'''
ms_raw_new = '''                        for _vm, _my in zip( v_milestones, _TB1['milestone_years'] ):
                            if _vm != 'interp' and time_range_vector[y] == _my:
                                xp_coord_known.append( y )
                                yp_coord_known.append( _vm )
                                not_known_e = False
'''
rep(ms_raw, ms_raw_new, 1)

# adoption block: float conversion of the milestone cells and the list of known values
import re
old_f_re = re.compile(r"                    #2030\n.*?float_v2050 = 'interp'[ ]*\n", re.S)
old_f_unused = '''                    #2030
                    try:
                        float_v2030 = float(v_2030)
                    except Exception:
                        float_v2030 = 'interp'
                    #2040
                    try:
                        float_v2040 = float(v_2040)
                    except Exception:
                        float_v2040 = 'interp'
                    #2050
                    try:
                        float_v2050 = float(v_2050)
                    except Exception:
                        float_v2050 = 'interp'
'''
new_f = '''                    float_milestones = []
                    for _vm in v_milestones:
                        try:
                            float_milestones.append( float(_vm) )
                        except Exception:
                            float_milestones.append( 'interp' )
'''
n_ = len(old_f_re.findall(t))
if n_ != 1:
    raise SystemExit(f'float block found {n_} times')
t = old_f_re.sub(lambda m: new_f, t)

rep("                    known_values = known_value_ini + [float_v2030, float_v2040, float_v2050 ]\n",
    "                    known_values = known_value_ini + float_milestones\n", 1)

if 'v_2030' in t.replace('# WE MUST REMEMBER', ''):
    left = [ln for ln in t.splitlines() if 'v_2030' in ln and 'WE MUST REMEMBER' not in ln]
    if left:
        raise SystemExit('v_2030 still used: ' + left[0])
if crlf:
    t = t.replace('\n', '\r\n')
F.write_text(t, encoding='utf-8', newline='')
print('patched', F)
