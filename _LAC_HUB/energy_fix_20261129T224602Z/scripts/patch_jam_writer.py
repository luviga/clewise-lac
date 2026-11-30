"""Step 4: the Jamaica B1 writer printed an empty TotalAnnualMinCapacity block in every scenario; a scenario with data
for it (the storage target) then held the block twice and glpsol refused the file. The empty block is written only
when the scenario holds no data for the parameter. Bytes outside the change are kept (CRLF file).
Usage: py -I patch_jam_writer.py"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402

f = M.ROOT / 'Jamaica/JAM_ENERGY/B1_Base_Scenarios_Adj_Parallel_Jamaica.py'
b = f.read_bytes()
old = b"    #if scenario_list[scen] == 'BAU':\r\n    g.write('param TotalAnnualMinCapacity default 0 :=\\n;\\n')\r\n"
new = (b"    #if scenario_list[scen] == 'BAU':\r\n"
       b"    if len( this_scenario_data.get( 'TotalAnnualMinCapacity', {} ).get( 'value', [] ) ) == 0:  # no data written above\r\n"
       b"        g.write('param TotalAnnualMinCapacity default 0 :=\\n;\\n')\r\n")
if b.count(old) != 1:
    raise SystemExit(f'found {b.count(old)} times')
f.write_bytes(b.replace(old, new))
print('patched')
