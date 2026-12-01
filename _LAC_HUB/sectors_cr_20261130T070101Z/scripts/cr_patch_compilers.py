"""Step 2: the A2 compilers of the Costa Rica sector models write one folder per activated policy scenario of
B1_Scenario_Config.xlsx (sheet Scenarios) instead of the fixed folders NDCincond, NDCcond and DCC, and copy into a
policy folder the header-only tables it lacks (from A2_Output_Params/Default, or the header-only tables of the BAU
folder where a model has no Default folder). Line endings (CRLF) are kept.
Usage: python -I cr_patch_compilers.py"""
import sys as _s, os as _o  # noqa: E401
_s.path.insert(0, _o.path.dirname(_o.path.abspath(__file__)))
import cr_machine as M  # noqa: E402
import re

NEW = '''# LAC_SECTORS_CR: one folder per activated policy scenario of B1_Scenario_Config.xlsx (sheet Scenarios), so the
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
# Tables this compiler does not write are copied into a policy folder that lacks them: the header-only templates of
# A2_Output_Params/Default, or, where that folder does not exist, the header-only tables of the BAU folder.
import shutil as _shutil
_tpl = './A2_Output_Params/Default' if _os.path.isdir('./A2_Output_Params/Default') else './A2_Output_Params/BAU'
for _s in _policy_scenarios:
    for _f in sorted(_os.listdir(_tpl)):
        _src = _tpl + '/' + _f
        if not _f.endswith('.csv') or _os.path.exists('./A2_Output_Params/' + _s + '/' + _f):
            continue
        with open(_src) as _fh:
            _n = sum(1 for _ in _fh)
        if _n <= 1:
            _shutil.copyfile(_src, './A2_Output_Params/' + _s + '/' + _f)
'''

for name in M.MODELS:
    rel, a2 = M.MODELS[name][0], M.MODELS[name][1]
    p = M.ROOT / rel / a2
    raw = p.read_bytes().decode('utf-8')
    t = raw.replace('\r\n', '\n')
    pat = re.compile(r"list_dicts = list\( overall_param_df_dict_ndp\.keys\(\) \)\n.*?(?=\n#?\s*\nend_2 = time\.time\(\))", re.S)
    m = pat.search(t)
    if not m:
        raise SystemExit(f'{name}: block not found')
    t = t[:m.start()] + NEW.rstrip('\n') + t[m.end():]
    p.write_bytes(t.replace('\n', '\r\n').encode('utf-8'))
    print(name, 'patched')
