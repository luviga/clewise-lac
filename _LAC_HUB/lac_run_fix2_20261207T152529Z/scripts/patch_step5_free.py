"""Step 5 patch (X9): stage3_apply.py writes the activity upper limit of a power plant whose output costs nothing in
the year (no VariableCost above 0 and no input fuel: solar, wind, hydro) as its lower limit x free_output_upper_factor
(stage controller, new row) instead of lower_to_upper_factor: the solver is indifferent to such output, so it may run
the plant to its upper limit and leave the electricity unused; the room left to it stays below x9_unused_share.
Applied once to the tracked files."""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402


def patch(path, pairs):
    p = M.ROOT / path
    s = p.read_bytes().decode('utf-8')
    crlf = '\r\n' in s
    if crlf:
        s = s.replace('\r\n', '\n')
    for a, b in pairs:
        assert s.count(a) == 1, (path, a[:100])
        s = s.replace(a, b)
    if crlf:
        s = s.replace('\n', '\r\n')
    p.write_bytes(s.encode('utf-8'))
    print('patched', path)


patch('stage3_apply.py', [
    ("""LOWER_TO_UPPER_FACTOR = LT.controller("lower_to_upper_factor", "3")""",
     """LOWER_TO_UPPER_FACTOR = LT.controller("lower_to_upper_factor", "3")
# LAC_RUN_FIX2 step 5 (check X9): a plant whose output costs nothing in the year (no VariableCost above 0, no input
# fuel) gets upper = lower x this smaller factor: the solver is indifferent to its output and may otherwise run it to
# its upper limit and leave the electricity unused
FREE_UPPER_FACTOR = LT.controller("free_output_upper_factor", "3")"""),
    ("""def capacity_target_techs(country, scenario):""", """def free_output_plants(content):
    \"\"\"{(tech, year)} of the technologies whose output costs nothing in the year: no VariableCost above 0 in any mode
    and no InputActivityRatio above 0 (the block defaults counted). Read from the data file text.\"\"\"
    bl = SR.blocks(content)
    costly = set()
    for par in ("VariableCost", "InputActivityRatio"):
        if par not in bl:
            continue
        start, end, default = bl[par]
        if default > 0:
            return None  # every technology carries a cost or an input by default
        for sl, years, rows in SR.parse_block(content[start:end]):
            tech = sl.strip("[]:").split(",")[1] if sl else None
            for key, vals in rows.items():
                t = tech or key
                for y, v in zip(years, vals):
                    if float(v) > 0:
                        costly.add((t, y))
    return costly


def capacity_target_techs(country, scenario):"""),
    ("""                zero_lower_upper = 0.0
                tight_upper = {}
                for tech, yr_vals in ctrl_lower.items():
                    if is_pp_tech(tech):
                        def _upper(y, v):
                            if released and y >= CAP_START_YEAR:
                                if not (is_locked_tech(tech) and keeps_locked_upper(country)):
                                    return LT.controller("uncapped_value", "3")
                                v = pre_release_lower[tech].get(y, 0.0)
                            return v * LOWER_TO_UPPER_FACTOR if v > LT.controller("change_tolerance") else zero_lower_upper""",
     """                zero_lower_upper = 0.0
                tight_upper = {}
                costly = free_output_plants(content)
                for tech, yr_vals in ctrl_lower.items():
                    if is_pp_tech(tech):
                        def _upper(y, v):
                            if released and y >= CAP_START_YEAR:
                                if not (is_locked_tech(tech) and keeps_locked_upper(country)):
                                    return LT.controller("uncapped_value", "3")
                                v = pre_release_lower[tech].get(y, 0.0)
                            fac = FREE_UPPER_FACTOR if (costly is not None and (tech, y) not in costly) \\
                                else LOWER_TO_UPPER_FACTOR
                            return v * fac if v > LT.controller("change_tolerance") else zero_lower_upper"""),
    ("""                log.append(f"  Patched UpperLimit: {n_upper} values changed (always lower x {LOWER_TO_UPPER_FACTOR})")""",
     """                log.append(f"  Patched UpperLimit: {n_upper} values changed (lower x {LOWER_TO_UPPER_FACTOR}; plants whose "
                           f"output costs nothing: lower x {FREE_UPPER_FACTOR})")"""),
])

p = M.ROOT / 'config' / 'scenarios' / 'rules' / 'stage_controller.csv'
s = p.read_text(encoding='utf-8')
if 'free_output_upper_factor' not in s:
    s = s.rstrip('\n') + '\n' + (
        '3,free_output_upper_factor,all,1.005,ratio,stage3_apply.py,"ASSUMPTION: upper activity limit = lower limit '
        'times this factor for a power plant whose output costs nothing in the year (no variable cost, no input '
        'fuel): the solver is indifferent to such output and runs the plant to its upper limit, so the room above the '
        'floor stays below half of x9_unused_share and the unused electricity of check X9 with it (LAC_RUN_FIX2 step '
        '5); every other plant keeps lower_to_upper_factor"\n')
    p.write_bytes(s.encode('utf-8'))
    print('stage_controller.csv: free_output_upper_factor')
