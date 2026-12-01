"""Step 1, second patch of the five runners (after compile round 1): a year whose restriction type does not write a
maximum (or an activity upper limit) and for which the technology has no earlier row takes the default the runner
declares for that parameter in the data file (B1_Default_Param.xlsx), which is what the NDC data file holds for an
absent key, instead of the runner's open value (9999, below the default 99999999999 of the Dominican runner, so R12
found the four Dominican classes without an NDC maximum different up to 2035). Keeps each file's line ends.
Usage: python -I patch_runner_n4b.py"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402

RUNNERS = {
    'CostaRica/CR_ENERGY/t1_confection/B1_Base_Scenarios_Adj_Parallel_CostaRica.py':
        ("params['top_maxcap']", "params['default_val_params'][ {p} ]"),
    'DominicanRepublic/RD_ENERGY/B1_Base_Scenarios_Adj_Parallel_DominicanRepublic.py': None,
    'Guatemala/GUA_ENERGY/B1_Base_Scenarios_Adj_Parallel_Guatemala.py': None,
    'Honduras/HON_ENERGY/B1_Base_Scenarios_Adj_Parallel_Honduras.py': None,
    'Jamaica/JAM_TRANSPORT/B1_Base_Scenarios_Adj_Parallel.py': None,
}
DEFAULT = ("_TB1['max_capacity_open']",
           "float( list_param_default_value_value[ list_param_default_value_params.index( {p} ) ] )")
for rel, v in RUNNERS.items():
    openv, dflt = v or DEFAULT
    p = M.ROOT / rel
    raw = p.read_bytes()
    crlf = b'\r\n' in raw
    t = raw.decode('utf-8').replace('\r\n', '\n')
    reps = [
        ("# this row (the earlier row of the technology; else 0 for a lower limit and the no-limit value for a maximum);",
         "# this row (the earlier row of the technology; else 0 for a lower limit and, for a maximum, the default the data\n"
         "# file declares for the parameter, as for an absent key);"),
        (f"                new_value_list_rounded[ _n4_y ] = {openv}\n",
         f"                new_value_list_rounded[ _n4_y ] = {dflt.format(p='cap_vars[cp]')}\n"),
        (f"            _n4_mc['value'].append( {openv} if _n4_fill[ _n4_tech ][ _n4_y ] else _n4_v[ _n4_y ] )\n",
         f"            _n4_mc['value'].append( {dflt.format(p=chr(39) + 'TotalAnnualMaxCapacity' + chr(39))} "
         f"if _n4_fill[ _n4_tech ][ _n4_y ] else _n4_v[ _n4_y ] )\n"),
    ]
    for a, b in reps:
        n = t.count(a)
        if n != 1:
            raise SystemExit(f'{rel}: anchor found {n} times: {a[:70]!r}')
        t = t.replace(a, b)
    p.write_bytes((t.replace('\n', '\r\n') if crlf else t).encode('utf-8'))
    print(rel, 'patched')
