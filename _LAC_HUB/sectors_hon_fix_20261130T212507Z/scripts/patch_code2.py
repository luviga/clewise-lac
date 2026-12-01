"""Second patch of the history rule of the three Honduras runners (after patch_code.py): a key the base scenario
(BAU) holds in the history years that a policy scenario lacks entirely (for example the maximum capacity of the
hydrogen bus and truck, 0 in BAU, absent in the policy scenarios, which then read the default 99999) is appended to
the policy table with the BAU value in every year up to history_end_year and the parameter default after it, so
history is identical and the later years read the same value as before (the default). The data file printer writes
each key's row from all its entries in order, so a key is appended with every year of its BAU row.
Usage: python -I patch_code2.py [--dry]"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import sys

import hon_lib as HL

DRY = '--dry' in sys.argv
ANCHOR = "    with open('./Executables/history_rule_log.csv', 'w', newline='') as _fh:\n"
NEW = """        # keys BAU holds that the policy table lacks: appended with the BAU history and the default after it
        for _par, _btab in stable_scenarios[ref_scenario].items():
            if 'y' not in _btab or _par not in stable_scenarios[_sc]:
                continue
            _tab = stable_scenarios[_sc][_par]
            _cols = [c for c in _btab if c != 'value']
            if sorted(_cols) != sorted(c for c in _tab if c != 'value'):
                continue
            _gcols = [c for c in _cols if c != 'y']
            _have = {tuple(str(_tab[c][_i]) for c in _gcols) for _i in range(len(_tab['value']))}
            _dflt = list_param_default_value_value[list_param_default_value_params.index(_par)]
            _groups = {}
            for _i in range(len(_btab['value'])):
                _g = tuple(str(_btab[c][_i]) for c in _gcols)
                if _g not in _have:
                    _groups.setdefault(_g, []).append(_i)
            for _g, _idx in _groups.items():
                _hist = [_i for _i in _idx if int(float(_btab['y'][_i])) <= _hist_end]
                if not any(float(_btab['value'][_i]) != float(_dflt) for _i in _hist):
                    continue
                for _i in _idx:
                    _new = _btab['value'][_i] if int(float(_btab['y'][_i])) <= _hist_end else _dflt
                    for c in _cols:
                        _tab[c].append(_btab[c][_i])
                    _tab['value'].append(_new)
                    if int(float(_btab['y'][_i])) <= _hist_end:
                        _hist_log.append([_sc, _par] + [str(_btab[c][_i]) for c in _cols] + ['absent', _new])
"""


def patch(path):
    raw = open(path, 'rb').read()
    crlf = b'\r\n' in raw
    text = raw.decode('utf-8')
    a = ANCHOR.replace('\n', '\r\n') if crlf else ANCHOR
    n = NEW.replace('\n', '\r\n') if crlf else NEW
    if n in text:
        return 'already patched'
    if text.count(a) != 1:
        return f'anchor found {text.count(a)} times'
    text = text.replace(a, n + a)
    if not DRY:
        open(path, 'wb').write(text.encode('utf-8'))
    return 'patched'


for m in HL.MODELS:
    print(m, patch(HL.mdir(M.ROOT, m) / HL.SCRIPTS[m][1]))
