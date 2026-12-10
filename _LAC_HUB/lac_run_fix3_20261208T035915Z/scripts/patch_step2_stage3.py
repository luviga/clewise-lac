"""Step 2 patch (F1 of 7 December 2026): stage3_apply.py --hold-base-builds (the NDC and LTS FINAL files take the solved
BAU new capacity through scenario_start_year, by stage4_apply.hold_base, after BAU FINAL is solved); the run order:
lac_tables.py solver-runs takes an optional list of scenarios and stage3_run_all.bat passes its arguments to it, so
BAU FINAL is solved first. Applied once to the tracked files."""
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
    ("""    py stage3_apply.py --root . --clean
\"\"\"""", """    py stage3_apply.py --root . --clean
    py stage3_apply.py --root . --hold-base-builds   (after the BAU FINAL files are solved, before NDC and LTS)

Rule 8 of stage4_apply.py, hold_base (decision F1 of 7 December 2026): with --hold-base-builds, the FINAL file of every
scenario other than the base keeps the solved new capacity of the base FINAL run through scenario_start_year (maximum
and minimum investment of every technology); the solved BAU FINAL output must be on disk.
\"\"\""""),
    ("""    parser.add_argument("--clean", action="store_true",
                        help="Remove all existing _FINAL_0 folders before running")
    args = parser.parse_args()

    root = Path(args.root).resolve()
    if not root.exists():
        print(f"ERROR: root dir not found: {root}")
        sys.exit(1)
""", """    parser.add_argument("--clean", action="store_true",
                        help="Remove all existing _FINAL_0 folders before running")
    parser.add_argument("--hold-base-builds", action="store_true",
                        help="only rule 8 (F1): the FINAL files of the scenarios other than the base take the solved "
                             "base new capacity through scenario_start_year (the base FINAL output is read)")
    args = parser.parse_args()

    root = Path(args.root).resolve()
    if not root.exists():
        print(f"ERROR: root dir not found: {root}")
        sys.exit(1)
    if args.hold_base_builds:
        sys.exit(hold_base_builds(root, args.countries or list(COUNTRY_CONFIG.keys()), args.scenarios))
"""),
    ("""def capacity_target_techs(country, scenario):""", """def hold_base_builds(root, countries, scenarios):
    \"\"\"Rule 8 of stage4_apply.py on the FINAL files (decision F1 of 7 December 2026): every scenario other than the
    base keeps the solved new capacity of the base FINAL run through scenario_start_year. Returns the exit code (1 when
    a solved base output is missing).\"\"\"
    import stage4_apply as S4
    base = LT.scenario("base")
    bad = 0
    for country in countries:
        cfg = COUNTRY_CONFIG.get(country)
        if cfg is None:
            continue
        exe = root / country / cfg["model_dir"] / "Executables"
        out = exe / f"{base}_FINAL_0" / f"{base}_FINAL_0_output.txt"
        if not out.exists():
            print(f"[ERROR] {country}: no solved {base} FINAL output; solve {base} FINAL first")
            bad += 1
            continue
        newcap = S4.base_new_capacity(out)
        for scenario in scenarios:
            if scenario == base:
                continue
            f = exe / f"{scenario}_FINAL_0" / f"{scenario}_FINAL_0.txt"
            if not f.exists():
                print(f"[SKIP] {country}/{scenario}: no FINAL file")
                continue
            df = S4.DataFile(f)
            rows = S4.hold_base(df, newcap, root=root)
            df.write(f)
            ch = sum(1 for p, k, v, n in rows if v is None or abs(n - v) > 1e-12)
            print(f"{country}/{scenario}: rule 8, {len(rows)} build limit cells up to the start year from the solved "
                  f"{base} FINAL output, {ch} changed")
    return 1 if bad else 0


def capacity_target_techs(country, scenario):"""),
])

patch('lac_tables.py', [
    ("""  python lac_tables.py solver-runs <S0|FINAL>   one line per solver run: label|model|data|output""",
     """  python lac_tables.py solver-runs <S0|FINAL> [scenario ...]   one line per solver run: label|model|data|output
                                                (only the named scenarios when some are given)"""),
    ("""def solver_runs(tag):
    \"\"\"(label, model file, data file, output file) of every solver run of a stage (S0 or FINAL), relative to the
    repository root with the operating system's separator, for the countries and scenarios of the tables whose
    data file exists.\"\"\"
    runs = []
    for c in countries():
        mdir = Path(*model_path(c).split('/'))
        model = mdir / country(c)['osemosys_file']
        for s in scenarios():""", """def solver_runs(tag, only=None):
    \"\"\"(label, model file, data file, output file) of every solver run of a stage (S0 or FINAL), relative to the
    repository root with the operating system's separator, for the countries and scenarios of the tables whose
    data file exists (only the scenarios of only, when given: BAU FINAL is solved before the NDC and LTS FINAL files
    take its builds, LAC_RUN_FIX2).\"\"\"
    runs = []
    for c in countries():
        mdir = Path(*model_path(c).split('/'))
        model = mdir / country(c)['osemosys_file']
        for s in scenarios():
            if only and s not in only:
                continue"""),
    ("""    if len(argv) == 3 and argv[1] == 'solver-runs':
        for r in solver_runs(argv[2]):""", """    if len(argv) >= 3 and argv[1] == 'solver-runs':
        for r in solver_runs(argv[2], argv[3:]):"""),
])

patch('stage3_run_all.bat', [
    ("""REM config/preparation/Config_country_codes.yaml and config/scenarios/scenario_catalogue.csv.
cd /d "%~dp0"

for /f "usebackq tokens=1-4 delims=|" %%a in (`py lac_tables.py solver-runs FINAL`) do (""",
     """REM config/preparation/Config_country_codes.yaml and config/scenarios/scenario_catalogue.csv.
REM Arguments: the scenarios to solve (all when none). Order (LAC_RUN_FIX2): stage3_run_all.bat BAU, then
REM stage3_apply.py --root . --hold-base-builds, then stage3_run_all.bat NDC LTS.
cd /d "%~dp0"

for /f "usebackq tokens=1-4 delims=|" %%a in (`py lac_tables.py solver-runs FINAL %*`) do ("""),
])
