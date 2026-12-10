"""Stage tests of the new rules: stage3_test T4 expects lower x free_output_upper_factor for a plant whose output costs
nothing (step 5); stage1_test_v16 tests 4 and 8 read the projection from cutoff_year for a country with normal
hydrology (the plateau rests on normal hydrology, step 4.3). Applied once."""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402


def patch(path, pairs):
    p = M.ROOT / path
    s = p.read_bytes().decode('utf-8')
    crlf = '\r\n' in s
    s = s.replace('\r\n', '\n')
    for a, b in pairs:
        assert s.count(a) == 1, (path, a[:100])
        s = s.replace(a, b)
    if crlf:
        s = s.replace('\n', '\r\n')
    p.write_bytes(s.encode('utf-8'))
    print('patched', path)


patch('stage3_test.py', [
    ("""            ctrl_lower = controller_slice(lower_df, country, scenario)
            ctrl_upper = controller_slice(upper_df, country, scenario)""",
     """            ctrl_lower = controller_slice(lower_df, country, scenario)
            ctrl_upper = controller_slice(upper_df, country, scenario)
            # plants whose output costs nothing take lower x free_output_upper_factor (LAC_RUN_FIX2 step 5)
            costly = S3A.free_output_plants(dst_txt.read_text(encoding="utf-8", errors="replace").replace("\\r\\n", "\\n"))"""),
    ("""                    elif lower_v > 1e-10:
                        expected = lower_v * LOWER_TO_UPPER_FACTOR""",
     """                    elif lower_v > 1e-10:
                        fac = S3A.FREE_UPPER_FACTOR if (costly is not None and (tech, y) not in costly) \\
                            else LOWER_TO_UPPER_FACTOR
                        expected = lower_v * fac"""),
])

patch('stage1_test_v16.py', [
    ("""        f_sub = bau[bau["Tech"].isin(fossil_techs)]
        if ANCHOR_YEAR in year_cols and 2050 in year_cols:
            f_2024 = f_sub[ANCHOR_YEAR].sum()""",
     """        f_sub = bau[bau["Tech"].isin(fossil_techs)]
        # with normal hydrology (LAC_RUN_FIX2) the projection starts from the normal shares of cutoff_year
        y0 = CUTOFF_YEAR if country in NHY.table() else ANCHOR_YEAR
        if y0 in year_cols and 2050 in year_cols:
            f_2024 = f_sub[y0].sum()"""),
    ("""        # 8a: Historical + plateau (≤2026) must be flat at anchor
        hist_plateau = [y for y in year_cols if ANCHOR_YEAR <= y <= CUTOFF_YEAR]""",
     """        # 8a: Historical + plateau (≤2026) must be flat at anchor (with normal hydrology, LAC_RUN_FIX2, the plateau
        # rests on normal hydrology and is not checked here)
        hist_plateau = [y for y in year_cols if ANCHOR_YEAR <= y <= CUTOFF_YEAR] if country not in NHY.table() else []"""),
])
p = M.ROOT / 'stage1_test_v16.py'
s = p.read_bytes().decode('utf-8')
if 'import normal_hydrology as NHY' not in s:
    nl = '\r\n' if '\r\n' in s else '\n'
    i = s.index('import lac_tables as LT')
    s = s[:i] + 'import normal_hydrology as NHY  # LAC_RUN_FIX2' + nl + s[i:]
    p.write_bytes(s.encode('utf-8'))
    print('import added')
