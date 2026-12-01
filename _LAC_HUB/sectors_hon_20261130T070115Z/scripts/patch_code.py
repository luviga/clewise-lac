"""Step 2 code patches of the Honduras sector models (the same patches the Dominican wave 1 job made to the same
compiler and runner family):
  A2 compilers  write one A2_Output_Params folder per activated policy scenario of B1_Scenario_Config.xlsx (sheet
                Scenarios) instead of the fixed names NDP/NDC or NDCincond/NDCcond, and copy into a policy folder the
                header-only templates of A2_Output_Params/Default it lacks.
  B1 runners    history rule before 'finished, now to processing' is reached by the printer: every value of a
                policy scenario in a year up to history_end_year (config/scenarios/rules/stage_controller.csv, read
                through lac_tables.py) takes the BAU value of the same key, or the parameter default of
                B1_Default_Param.xlsx when BAU lacks the key; each value set is logged in
                Executables/history_rule_log.csv.
Files are CRLF; the patch keeps CRLF. Usage: python -I patch_code.py [--dry]"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import sys

import hon_lib as HL

DRY = '--dry' in sys.argv

A2_AFOLU_OLD = """list_dicts = list( overall_param_df_dict_ndp.keys() )
for d in range( len( list_dicts ) ):
    df_to_print = overall_param_df_dict_ndp[ list_dicts[d] ]
    df_to_print = df_to_print.replace( { 'Scenario':{ other_setup_params[ 'Main_Scenario' ]:other_setup_params[ 'Other_Scenarios' ] } } )
    df_to_print.to_csv( './A2_Output_Params/NDP/' + list_dicts[d] + '.csv', index=False, header=True)
    df_to_print = df_to_print.replace( { 'Scenario':{"NDP":"NDC"} } )
    df_to_print.to_csv( './A2_Output_Params/NDC/' + list_dicts[d] + '.csv', index=False, header=True)
"""
A2_SECTOR_OLD = """list_dicts = list( overall_param_df_dict_ndp.keys() )
for d in range( len( list_dicts ) ):
    df_to_print = overall_param_df_dict_ndp[ list_dicts[d] ]
    df_to_print = df_to_print.replace( { 'Scenario':{ other_setup_params[ 'Main_Scenario' ]:"NDCincond"} } )
    df_to_print.to_csv( './A2_Output_Params/NDCincond/' + list_dicts[d] + '.csv', index=False, header=True)
    df_to_print = df_to_print.replace( { 'Scenario':{"NDCincond":"NDCcond"} } )
    df_to_print.to_csv( './A2_Output_Params/NDCcond/' + list_dicts[d] + '.csv', index=False, header=True)
"""
A2_NEW = """# LAC_SECTORS_HON: one folder per activated policy scenario of B1_Scenario_Config.xlsx (sheet Scenarios), so the
# folders and labels follow the scenario names of the configuration instead of names fixed in this script.
import os as _os
_scen_cfg = pd.read_excel('./B1_Scenario_Config.xlsx', sheet_name='Scenarios')
_policy_scenarios = [str(s) for s, a, b in zip(_scen_cfg['Name'], _scen_cfg['Activated'], _scen_cfg['Base'])
                     if str(a).strip().upper() == 'YES' and str(b).strip().upper() != 'YES']
list_dicts = list(overall_param_df_dict_ndp.keys())
for d in range(len(list_dicts)):
    for _s in _policy_scenarios:
        df_to_print = overall_param_df_dict_ndp[list_dicts[d]].replace({'Scenario': {other_setup_params['Main_Scenario']: _s}})
        _os.makedirs('./A2_Output_Params/' + _s, exist_ok=True)
        df_to_print.to_csv('./A2_Output_Params/' + _s + '/' + list_dicts[d] + '.csv', index=False, header=True)
# Tables this compiler does not write (header-only templates of A2_Output_Params/Default) are copied into a
# policy folder that lacks them, when the tracked BAU folder holds them (the runner writes the others itself).
import shutil as _shutil
for _s in _policy_scenarios:
    for _f in sorted(_os.listdir('./A2_Output_Params/Default')):
        if _f.endswith('.csv') and _os.path.exists('./A2_Output_Params/BAU/' + _f) and not _os.path.exists('./A2_Output_Params/' + _s + '/' + _f):
            _shutil.copyfile('./A2_Output_Params/Default/' + _f, './A2_Output_Params/' + _s + '/' + _f)
"""

B1_ANCHOR = "    if is_this_last_update == True:\n        #\n        print('3: Let us store the inputs for later analysis.')"
B1_NEW = """    #########################################################################################
    # LAC_SECTORS_HON history rule: every input of a policy scenario for the years up to the last history year equals
    # the base scenario (BAU). The last history year is history_end_year of config/scenarios/rules/stage_controller.csv,
    # read through lac_tables.py at the repository root (found by walking up from this script's folder). Values are
    # replaced in place (the data file printer writes the tables by position): a key the base scenario holds takes its
    # value; a key it lacks takes the parameter default of B1_Default_Param.xlsx, as the base scenario then reads the
    # default.
    _here = os.path.dirname(os.path.abspath(__file__))
    _root = _here
    while not os.path.exists(os.path.join(_root, 'lac_tables.py')) and os.path.dirname(_root) != _root:
        _root = os.path.dirname(_root)
    sys.path.insert(0, _root)
    import lac_tables as _LT
    _hist_end = int(_LT.controller('history_end_year'))
    _hist_log = []
    for _sc in scenario_list:
        if _sc == ref_scenario:
            continue
        for _par, _tab in stable_scenarios[_sc].items():
            if 'y' not in _tab or _par not in stable_scenarios[ref_scenario]:
                continue
            _btab = stable_scenarios[ref_scenario][_par]
            _cols = [c for c in _tab if c != 'value']
            _bvals = {}
            for _i in range(len(_btab['value'])):
                _bvals[tuple(str(_btab[c][_i]) for c in _cols)] = _btab['value'][_i]
            _dflt = list_param_default_value_value[list_param_default_value_params.index(_par)]
            for _i in range(len(_tab['value'])):
                if int(float(_tab['y'][_i])) > _hist_end:
                    continue
                _k = tuple(str(_tab[c][_i]) for c in _cols)
                _new = _bvals.get(_k, _dflt)
                try:
                    _same = float(_new) == float(_tab['value'][_i])
                except (TypeError, ValueError):
                    _same = str(_new) == str(_tab['value'][_i])
                if not _same:
                    _hist_log.append([_sc, _par] + list(_k) + [_tab['value'][_i], _new])
                    _tab['value'][_i] = _new
    with open('./Executables/history_rule_log.csv', 'w', newline='') as _fh:
        _w = csv.writer(_fh)
        _w.writerow(['scenario', 'parameter', 'key', 'before', 'after'])
        for _r in _hist_log:
            _w.writerow([_r[0], _r[1], ';'.join(str(x) for x in _r[2:-2]), _r[-2], _r[-1]])
    print('history rule: values set to the base scenario', len(_hist_log))
"""


def patch(path, old, new):
    raw = open(path, 'rb').read()
    crlf = b'\r\n' in raw
    text = raw.decode('utf-8')
    o = old.replace('\n', '\r\n') if crlf else old
    n = new.replace('\n', '\r\n') if crlf else new
    marker = '# LAC_SECTORS_HON history rule' if 'history rule' in new else '# LAC_SECTORS_HON: one folder per'
    if n in text or marker in text:
        return 'already patched'
    if text.count(o) != 1:
        return f'anchor found {text.count(o)} times: not patched'
    text = text.replace(o, n)
    if not DRY:
        open(path, 'wb').write(text.encode('utf-8'))
    return 'patched'


for m in HL.MODELS:
    d = HL.mdir(M.ROOT, m)
    a2, b1, _ = HL.SCRIPTS[m]
    print(m, a2, patch(d / a2, A2_AFOLU_OLD if m == 'HON_AFOLU' else A2_SECTOR_OLD, A2_NEW))
    print(m, b1, patch(d / b1, B1_ANCHOR, B1_NEW + B1_ANCHOR))
