"""Step 2, rule 5: the B1 runners of the Costa Rica sector models set every policy value of a year up to the last
history year to the BAU value of the same key before printing (a key BAU lacks takes the parameter default of
B1_Default_Param.xlsx). The last history year is history_end_year of config/scenarios/rules/stage_controller.csv,
read through lac_tables.py (found by walking up from the runner's folder). The block goes right before the line
'    if is_this_last_update == True:' of the main program. Line endings (CRLF) are kept.
Usage: python -I cr_patch_runners.py"""
import sys as _s, os as _o  # noqa: E401
_s.path.insert(0, _o.path.dirname(_o.path.abspath(__file__)))
import cr_machine as M  # noqa: E402

BLOCK = '''    #########################################################################################
    # LAC_SECTORS_CR history rule: every input of a policy scenario for the years up to the last history year equals
    # the base scenario (BAU). The last history year is history_end_year of config/scenarios/rules/stage_controller.csv,
    # read through lac_tables.py. Values are replaced in place (the data file printer writes the tables by position):
    # a key the base scenario holds takes its value; a key it lacks takes the parameter default of B1_Default_Param.xlsx,
    # as the base scenario then reads the default.
    _d = os.path.dirname(os.path.abspath(__file__))
    while not os.path.exists(os.path.join(_d, 'lac_tables.py')) and os.path.dirname(_d) != _d:
        _d = os.path.dirname(_d)
    sys.path.insert(0, _d)
    import lac_tables as _lt
    _hist_end = int(_lt.controller('history_end_year'))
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
            _w.writerow([_r[0], _r[1], ';'.join(_r[2:-2]), _r[-2], _r[-1]])
    print('history rule: values set to the base scenario', len(_hist_log))
'''
ANCHOR = '    if is_this_last_update == True:\n'

for name in M.MODELS:
    rel, b1 = M.MODELS[name][0], M.MODELS[name][2]
    p = M.ROOT / rel / b1
    t = p.read_bytes().decode('utf-8').replace('\r\n', '\n')
    if 'LAC_SECTORS_CR history rule' in t:
        print(name, 'already patched')
        continue
    i = t.rfind(ANCHOR)
    if t.count(ANCHOR) != 1:
        raise SystemExit(f'{name}: anchor found {t.count(ANCHOR)} times')
    t = t[:i] + BLOCK + t[i:]
    p.write_bytes(t.replace('\n', '\r\n').encode('utf-8'))
    print(name, 'patched')
