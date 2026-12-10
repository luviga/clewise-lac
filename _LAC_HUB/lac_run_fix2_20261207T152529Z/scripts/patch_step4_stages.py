"""Step 4.3 patch (F2, F3 of 7 December 2026): Stage 1 and Stage 2 anchor every year after history_end_year on normal
hydrology (normal_hydrology.py): the hydro PJ freeze of existing plants is the normal hydro capacity factor x the hydro
capacity in service in anchor_year x capacity_pj_per_gw_year; the anchor shares of the other plants are the normal
shares; the fossil decline starts from them. History years and the published values keep their rules. Two new rows
of the stage controller (the window of normal hydrology). Applied once to the tracked files."""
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


patch('stage1_share_analyzer_v16.py', [
    ("""import renewable_targets as RT""", """import renewable_targets as RT
import normal_hydrology as NHY  # LAC_RUN_FIX2 (F2, F3): normal hydrology after history_end_year"""),
    ("""    anchor_eg = emp_gen[BAU_SCENARIO].get(ANCHOR_YEAR, 0.0)
    hydro_pj_floor = {}  # tech -> PJ (frozen absolute value)
    for t in hydro_techs:
        hydro_pj_floor[t] = anchor_shares[t] * anchor_eg
""", """    anchor_eg = emp_gen[BAU_SCENARIO].get(ANCHOR_YEAR, 0.0)
    hydro_pj_floor = {}  # tech -> PJ (frozen absolute value)
    for t in hydro_techs:
        hydro_pj_floor[t] = anchor_shares[t] * anchor_eg

    # LAC_RUN_FIX2 (decisions F2 and F3 of 7 December 2026): after history_end_year the shares rest on normal
    # hydrology (normal_hydrology.py, inputs/history): the hydro freeze is the normal hydro capacity factor x the hydro
    # capacity in service in anchor_year; the other plants take the normal shares of their groups, split by their
    # anchor-year proportions; the fossil decline starts from these shares. A country without normal hydrology keeps
    # the anchor-year shares.
    nh_tab = NHY.table()
    normal_of = None
    proj_anchor = anchor_shares
    if country in nh_tab:
        hydro_pj_floor = NHY.hydro_freeze_pj(country, b1_dir / BAU_SCENARIO, hydro_techs, nh_tab)
        nh_log = []

        def normal_of(year):
            return NHY.normal_shares(country, emp_gen[BAU_SCENARIO].get(year, 0.0), hydro_pj_floor, anchor_shares,
                                     historical_shares, nh_tab, nh_log)
        proj_anchor = {t: normal_of(CUTOFF_YEAR).get(t, 0.0) for t in all_techs}
        for msg in sorted(set(nh_log)):
            audit_log.append({"Country": country, "Scenario": BAU_SCENARIO, "Year": "", "Event": "NORMAL_HYDROLOGY",
                              "Note": msg})
        print(f"  [Normal hydrology] hydro freeze {sum(hydro_pj_floor.values()):.3f} PJ; shares after "
              f"{ANCHOR_YEAR} from the normal shares")
"""),
    ("""        # Plateau (2025-2026): frozen at 2024 anchor
        if year in PLATEAU_YEARS:
            for t in all_techs:
                bau_shares[(t, year)] = anchor_shares[t]
            continue
""", """        # Plateau (2025-2026): frozen at 2024 anchor (normal hydrology when the country has it, LAC_RUN_FIX2)
        if year in PLATEAU_YEARS:
            ys = normal_of(year) if normal_of is not None else anchor_shares
            for t in all_techs:
                bau_shares[(t, year)] = ys.get(t, 0.0)
            continue
"""),
    ("""        for t in fossil_techs:
            base = anchor_shares[t] * (1.0 - FOSSIL_DECLINE_RATE) ** decline_exp""",
     """        for t in fossil_techs:
            base = proj_anchor[t] * (1.0 - FOSSIL_DECLINE_RATE) ** decline_exp"""),
    ("""            else:
                bau_shares[(t, year)] = anchor_shares[t]

        # Non-hydro renewables: gap-fill to 100%""", """            else:
                bau_shares[(t, year)] = proj_anchor[t]

        # Non-hydro renewables: gap-fill to 100%"""),
    ("""        unknown_sum = sum(anchor_shares.get(t, 0) for t in all_techs if cat[t] == "UNKNOWN")
        nh_target = 1.0 - fossil_sum - hydro_sum - unknown_sum

        nh_anchor_sum = sum(anchor_shares.get(t, 0) for t in nh_renew_techs)
        if nh_anchor_sum > LT.controller("zero_tolerance") and nh_target > 0:
            scale = nh_target / nh_anchor_sum
            for t in nh_renew_techs:
                raw = anchor_shares[t] * scale""", """        unknown_sum = sum(proj_anchor.get(t, 0) for t in all_techs if cat[t] == "UNKNOWN")
        nh_target = 1.0 - fossil_sum - hydro_sum - unknown_sum

        nh_anchor_sum = sum(proj_anchor.get(t, 0) for t in nh_renew_techs)
        if nh_anchor_sum > LT.controller("zero_tolerance") and nh_target > 0:
            scale = nh_target / nh_anchor_sum
            for t in nh_renew_techs:
                raw = proj_anchor[t] * scale"""),
    ("""        else:
            for t in nh_renew_techs:
                bau_shares[(t, year)] = anchor_shares.get(t, 0.0)

        # UNKNOWN techs: hold at anchor
        for t in all_techs:
            if cat[t] == "UNKNOWN":
                bau_shares[(t, year)] = anchor_shares[t]""", """        else:
            for t in nh_renew_techs:
                bau_shares[(t, year)] = proj_anchor.get(t, 0.0)

        # UNKNOWN techs: hold at anchor
        for t in all_techs:
            if cat[t] == "UNKNOWN":
                bau_shares[(t, year)] = proj_anchor[t]"""),
])

patch('stage2_apply_v2.py', [
    ("""import renewable_targets as RT""", """import renewable_targets as RT
import normal_hydrology as NHY  # LAC_RUN_FIX2 (F2, F3): normal hydrology after history_end_year
NORMAL_FREEZE = {}  # (country, scenario) -> {hydro tech: PJ}, filled in main (normal_hydrology.hydro_freeze_pj)"""),
    ("""            elif y in PLATEAU_YEARS and last_ov_year is not None and last_ov_year <= ANCHOR_YEAR:
                # Freeze propagation: 2025/2026 = corrected 2024
                src = ANCHOR_YEAR""", """            elif y in PLATEAU_YEARS and (c, s) in NORMAL_FREEZE:
                # LAC_RUN_FIX2 (F2, F3): after history_end_year the plateau years take the Stage 1 shares, which
                # rest on normal hydrology, not the corrected anchor year
                for t in techs:
                    s2_shares[(c, s, t)][y] = s1_data[(c, s, t)]["shares"][y]

            elif y in PLATEAU_YEARS and last_ov_year is not None and last_ov_year <= ANCHOR_YEAR:
                # Freeze propagation: 2025/2026 = corrected 2024
                src = ANCHOR_YEAR"""),
    ("""        hydro_pj_floor = {}
        for t in hydro_techs:
            hydro_pj_floor[t] = boundary_shares[t] * tg_boundary
""", """        hydro_pj_floor = {}
        for t in hydro_techs:
            hydro_pj_floor[t] = boundary_shares[t] * tg_boundary
        if (c, s) in NORMAL_FREEZE:  # LAC_RUN_FIX2 (F2, F3): the normal hydro freeze in every year after the boundary
            for t in hydro_techs:
                hydro_pj_floor[t] = NORMAL_FREEZE[(c, s)].get(t, 0.0)
"""),
    ("""    b1_data, cum_mci = load_all_b1(args.root.resolve(), years)""", """    b1_data, cum_mci = load_all_b1(args.root.resolve(), years)
    nh_tab = NHY.table()
    for (c, s, t) in s1_data:
        if c in nh_tab and (c, s) not in NORMAL_FREEZE and COUNTRY_MODEL_DIR.get(c):
            hyd = sorted({tt for (cc, ss, tt) in s1_data if cc == c and ss == s and classify_tech(tt) == "HYDRO"})
            NORMAL_FREEZE[(c, s)] = NHY.hydro_freeze_pj(
                c, args.root.resolve() / c / COUNTRY_MODEL_DIR[c] / "B1_Output_Params" / LT.scenario("base"), hyd,
                nh_tab)"""),
])

p = M.ROOT / 'config' / 'scenarios' / 'rules' / 'stage_controller.csv'
s = p.read_text(encoding='utf-8')
if 'normal_hydrology_first_year' not in s:
    s = s.rstrip('\n') + '\n' + (
        'all,normal_hydrology_first_year,all,2015,year,normal_hydrology.py; stage1_share_analyzer_v16.py; '
        'stage2_apply_v2.py,"first year of the window of normal hydrology: the last ten history years, drought years '
        'included (decision F3 of 7 December 2026)"\n'
        'all,normal_hydrology_last_year,all,2024,year,normal_hydrology.py; stage1_share_analyzer_v16.py; '
        'stage2_apply_v2.py,"last year of the window of normal hydrology: the last history year (decision F3 of 7 '
        'December 2026)"\n')
    p.write_bytes(s.encode('utf-8'))
    print('stage_controller.csv: two rows')
