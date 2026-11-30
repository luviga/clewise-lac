"""Step 4: the Costa Rica B1 writer prints a default block for every parameter of params_inputs_data (the yaml list
of parameters without data); a scenario that now holds data for one of them (TotalAnnualMinCapacity of the
distributed solar target) got the block twice and glpsol refused the file. The default block is skipped when the
scenario holds data for the parameter. Bytes outside the insertion are kept (CRLF file). Usage: py -I patch_cr_writer.py
"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402

f = M.ROOT / 'CostaRica/CR_ENERGY/t1_confection/B1_Base_Scenarios_Adj_Parallel_CostaRica.py'
b = f.read_bytes()
key = b"    for parm in params['params_inputs_data']:"
if b.count(key) != 1:
    raise SystemExit(f'found {b.count(key)} times')
if b"written above with its data" in b:
    raise SystemExit('already patched')
i = b.index(key)
j = b.index(b'\r\n', i)
ins = (b"\r\n        if len( this_scenario_data.get( parm, {} ).get( 'value', [] ) ) > 0:  # written above with its data"
       b"\r\n            continue")
f.write_bytes(b[:j] + ins + b[j:])
print('patched')
