"""Step 2 patch of stage4_apply.py (F1 of 7 December 2026): one function, hold_base, holds the solved new capacity
of the base scenario through scenario_start_year (maximum investment = solved_ceiling, minimum investment = rounded
down at the sixth significant digit less solver_abs_tol, not below 0) for every technology of a file; used by OPT and
LTSOPT (rule 8), by the cases on BAU, NDC and LTS, and by stage3_apply.py for the NDC and LTS FINAL files.
base-check also checks the NDC and LTS FINAL files and every case file through the start year against the solved
BAU. Applied once to the tracked file."""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402

p = M.ROOT / 'stage4_apply.py'
s = p.read_bytes().decode('utf-8')
assert '\r\n' not in s
R = []
# --- docstring
R.append(("""  py stage4_apply.py base-check [--out FILE]  feasibility gate before the Stage 4 solves: every limit of each OPT and
                                              LTSOPT file is met by the solved values of its base scenario (BAU for OPT,
                                              LTS for LTSOPT) within rel_tol and solver_abs_tol; exit 1 on a failure
""", """  py stage4_apply.py base-check [--out FILE]  feasibility gate before the Stage 4 solves: every limit of each OPT and
                                              LTSOPT file is met by the solved values of its base scenario (BAU for OPT,
                                              LTS for LTSOPT) within rel_tol and solver_abs_tol; every limit of a year up
                                              to scenario_start_year of the NDC and LTS FINAL files and of every case
                                              file on BAU, NDC and LTS is met by the solved BAU (LAC_RUN_FIX2, F1);
                                              exit 1 on a failure
"""))
R.append(("""release_years N): through s the file equals its base scenario, except the build limits of power plants, which hold
the solved builds of the base scenario of those years (rule 8, no building in the past). After s a limit key of class""",
          """release_years N): through s the file equals its base scenario, except the build limits, which hold the solved
builds of the base scenario of those years (rule 8, no building in the past: hold_base). After s a limit key of class"""))
R.append(("""A model without Stage 3 (JAM_TRANSPORT) has no FINAL file; its compiled <scenario>_0 file is the base.
\"\"\"""", """A model without Stage 3 (JAM_TRANSPORT) has no FINAL file; its compiled <scenario>_0 file is the base.

Rule 8 (hold_base; decision F1 of 7 December 2026): every scenario and case keeps the solved new capacity of BAU
through scenario_start_year. For every technology of the file and every year up to s, TotalAnnualMaxCapacityInvestment
is the solved new capacity of the base raised by solved_ceiling and TotalAnnualMinCapacityInvestment is it rounded
down at the sixth significant digit less solver_abs_tol (not below 0). The base is the solved BAU for OPT, for the NDC
and LTS FINAL files (stage3_apply.py --hold-base-builds) and for the cases on BAU, NDC and LTS; the solved LTS (equal
to BAU through s) for LTSOPT.
\"\"\""""))
# --- floor_sig and hold_base
R.append(("""def solved_ceiling(v, digits=6, root=None):""", """def floor_sig(v, digits=6):
    \"\"\"v rounded down at its sixth significant digit (0 stays 0).\"\"\"
    if v <= 0:
        return 0.0 if v == 0 else -ceil_sig(-v, digits)
    e = math.floor(math.log10(v)) - digits + 1
    q = 10.0 ** e
    return round(math.floor(round(v / q, 6)) * q, max(0, -e) + 1)


def solved_floor(v, digits=6, root=None):
    \"\"\"A solved value as a lower limit the solved run meets: rounded down at the sixth significant digit, less
    solver_abs_tol (config/gates/thresholds.csv), not below 0 (rule 8, F1 of 7 December 2026).\"\"\"
    tol = float(thresholds(root or ROOT)["solver_abs_tol"])
    return max(0.0, floor_sig(v, digits) - tol) if v > 0 else 0.0


def solved_ceiling(v, digits=6, root=None):"""))
R.append(("""def is_upper(param):""", """HOLD_BUILD = ("TotalAnnualMaxCapacityInvestment", "TotalAnnualMinCapacityInvestment")


def base_new_capacity(output):
    \"\"\"{(tech, year): GW} of NewCapacity of a solved output.\"\"\"
    sol = solved(output, ["NewCapacity"])
    return {(k[1], int(k[2])): v for k, v in sol["NewCapacity"].items()}


def hold_base(df, newcap, s=None, root=None, techs=None):
    \"\"\"Rule 8, no building in the past (decision F1 of 7 December 2026): for every technology of the data file (or of
    techs) and every year up to s (scenario_start_year), TotalAnnualMaxCapacityInvestment = solved_ceiling of the
    solved new capacity of the base and TotalAnnualMinCapacityInvestment = solved_floor of it (newcap:
    {(tech, year): GW}; a technology the output does not list built 0). Writes the cells that change and returns one
    row (parameter, key, value before, value after) per cell of the rule.\"\"\"
    s = start_year() if s is None else s
    techs = sorted(techs if techs is not None else technologies(df))
    out = []
    for p in HOLD_BUILD:
        if p not in df.blocks:
            continue
        cells = df.cells(p)
        for t in techs:
            for y in df.years:
                if int(y) > s:
                    continue
                key = (df.region, t, y)
                v = value_of(df, cells, p, key)
                b = newcap.get((t, int(y)), 0.0)
                new = solved_ceiling(b, root=root) if p == HOLD_BUILD[0] else solved_floor(b, root=root)
                out.append((p, key, v, new))
    write_values(df, [(p, k, n) for p, k, v, n in out if v is None or abs(n - v) > 1e-12])
    return out


def is_upper(param):"""))
# --- OPT rule 8 through hold_base
R.append(("""    # rule 8: no building in the past
    mi_p, ma_p = "TotalAnnualMinCapacityInvestment", "TotalAnnualMaxCapacityInvestment"
    if newcap is not None and ma_p in df.blocks:
        for t in sorted(t for t in technologies(df) if is_power_plant(t)):
            for y in df.years:
                if int(y) > s:
                    continue
                key = (df.region, t, y)
                v = value_of(df, cells(ma_p), ma_p, key)
                mi = value_of(df, cells(mi_p), mi_p, key) or 0.0
                new = max(solved_ceiling(newcap.get((t, int(y)), 0.0)), mi)
                rows.append(dict(model=m["model"], parameter=ma_p, technology=t, year=y, key="|".join(key), value=v,
                                 cls="past", basis="rule 8: solved new capacity of the base scenario up to the start "
                                 "year (no building in the past)", rule="OPT8", opt_value=new, traced="yes",
                                 selection="computed", in_base_file="yes" if key in cells(ma_p) else "no",
                                 guard="", release_factor=""))
    write_values(df, [(r["parameter"], tuple(r["key"].split("|")), r["opt_value"]) for r in rows
                      if abs(r["opt_value"] - r["value"]) > 1e-12])
    return rows, dict(sets, _plant_limits=plant_lim)
""", """    write_values(df, [(r["parameter"], tuple(r["key"].split("|")), r["opt_value"]) for r in rows
                      if abs(r["opt_value"] - r["value"]) > 1e-12])
    # rule 8: no building in the past (every technology, maximum and minimum investment; F1 of 7 December 2026)
    if newcap is not None:
        before = {p: dict(cells(p)) for p in HOLD_BUILD if p in df.blocks}
        for p, key, v, new in hold_base(df, newcap, s, root):
            rows.append(dict(model=m["model"], parameter=p, technology=key[1], year=key[2], key="|".join(key),
                             value=v if v is not None else 0.0, cls="past",
                             basis="rule 8: solved new capacity of the base scenario up to the start year (no "
                                   "building in the past)", rule="OPT8", opt_value=new, traced="yes",
                             selection="computed", in_base_file="yes" if key in before.get(p, {}) else "no",
                             guard="", release_factor=""))
    return rows, dict(sets, _plant_limits=plant_lim)
"""))
# --- base_check with a last year
R.append(("""def base_check(root, m, scen, data, base_data, base_output, thr):""",
          """def base_check(root, m, scen, data, base_data, base_output, thr, last_year=None):"""))
R.append(("""    file is written; the others are counted.\"\"\"
    rel, ab = float(thr["rel_tol"]), float(thr["solver_abs_tol"])""", """    file is written; the others are counted. With last_year, only the keys of a year up to last_year (F1: a file
    that holds the solved BAU through the start year).\"\"\"
    rel, ab = float(thr["rel_tol"]), float(thr["solver_abs_tol"])"""))
R.append(("""        for key, (_, _, lim) in df.cells(p).items():
            if side == "max" and lim >= min(nolim, float(thr["no_limit_at_or_above"])):
                continue
            n += 1""", """        for key, (_, _, lim) in df.cells(p).items():
            if side == "max" and lim >= min(nolim, float(thr["no_limit_at_or_above"])):
                continue
            if last_year is not None and not (key[-1].isdigit() and int(key[-1]) <= last_year):
                continue
            n += 1"""))
# --- base-check over NDC, LTS and the cases
R.append(("""                print(out[-1], flush=True)
        if a.out:
            with open(a.out, "w", newline="", encoding="utf-8") as fh:
                w = csv.DictWriter(fh, fieldnames=["model", "scenario", "parameter", "key", "limit", "base_value",""",
          """                print(out[-1], flush=True)
        # F1 (LAC_RUN_FIX2): the NDC and LTS FINAL files and every case on BAU, NDC and LTS, through the start year,
        # against the solved BAU
        s = start_year()
        held = [LT.scenario("ndc"), LT.scenario("lts")]
        for m in ms:
            bdata = data_path(root, m, base)
            outp = bdata.with_name(bdata.stem + "_output.txt")
            names = [x for x in held if m.get("stage3") == "yes"]
            names += [f"{sc}_{c}" for sc in [base] + held for c in case_table(root)]
            for name in names:
                data = data_path(root, m, name) if name in held else out_path(root, m, name)
                if not data.exists():
                    continue
                if not outp.exists():
                    out.append(dict(command="base-check", model=m["model"], scenario=name, file="", changed=0,
                                    note="no solved base output"))
                    bad += 1
                    continue
                rows, n, nfail = base_check(root, m, name, data, bdata, outp, thr, last_year=s)
                allrows += rows
                bad += nfail
                out.append(dict(command="base-check", model=m["model"], scenario=name,
                                file=data.relative_to(root).as_posix(), changed=nfail,
                                note=f"{n} limits up to {s} checked against the solved {base}, {nfail} not met"))
                print(out[-1], flush=True)
        if a.out:
            with open(a.out, "w", newline="", encoding="utf-8") as fh:
                w = csv.DictWriter(fh, fieldnames=["model", "scenario", "parameter", "key", "limit", "base_value","""))
# --- cases hold the solved BAU builds through the start year
R.append(("""        case = a.case
        if case not in case_table(root):
            raise SystemExit(f"unknown case {case}")
        cells_rows = []
        for m in ms:
            for sc in a.scenarios:""", """        case = a.case
        if case not in case_table(root):
            raise SystemExit(f"unknown case {case}")
        cells_rows = []
        held = {base, LT.scenario("ndc"), LT.scenario("lts")}
        for m in ms:
            bdata = data_path(root, m, base)
            bout = bdata.with_name(bdata.stem + "_output.txt")
            newcap = None
            for sc in a.scenarios:"""))
R.append(("""                dst = out_path(root, m, f"{sc}_{case}")
                df.write(dst)
                out.append(dict(command=f"case {case}", model=m["model"], scenario=f"{sc}_{case}",
                                file=dst.relative_to(root).as_posix(), changed=n, note=note))""",
          """                if sc in held:  # rule 8 (F1 of 7 December 2026): the solved BAU builds through the start year
                    if not bout.exists():
                        raise SystemExit(f"{m['model']}: no solved {base} output {bout.name}; BAU is solved first")
                    if newcap is None:
                        newcap = base_new_capacity(bout)
                    h = hold_base(df, newcap, root=root)
                    note = (note + "; " if note else "") + f"rule 8: {len(h)} build limit cells from the solved {base}"
                dst = out_path(root, m, f"{sc}_{case}")
                df.write(dst)
                out.append(dict(command=f"case {case}", model=m["model"], scenario=f"{sc}_{case}",
                                file=dst.relative_to(root).as_posix(), changed=n, note=note))"""))
for a, b in R:
    assert s.count(a) == 1, a[:100]
    s = s.replace(a, b)
p.write_bytes(s.encode('utf-8'))
print('patched stage4_apply.py')
