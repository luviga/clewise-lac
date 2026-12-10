"""One-off patch for LAC_RUN_FIX step 6: stage0_run.py writes the batch and shell files with the tracked text (one
solve.py call per run of lac_tables.py solver-runs S0), the Stage 0 and Stage 3 batch files end without pause, and the
shell file calls solve.py too. Run once: python -I patch_step6.py <repo root>."""
import sys
from pathlib import Path

root = Path(sys.argv[1])

BAT = """@echo off
REM Stage 0 solver runs: every _S0_0 data file of the countries and scenarios in the tables.
REM stage0_run.py writes this file again on each run, with this same text: one solve.py call per run, so the solver
REM is the one of config/execution/solver.csv. The list of runs (label, model file, data file, output file) comes from
REM lac_tables.py, which reads config/preparation/Config_country_codes.yaml and config/scenarios/scenario_catalogue.csv.
cd /d "%~dp0"

for /f "usebackq tokens=1-4 delims=|" %%a in (`py lac_tables.py solver-runs S0`) do (
    echo Running %%a...
    py -I solve.py -m "%%b" -d "%%c" -o "%%d"
    echo.
)

echo.
echo All Stage 0 runs complete!
"""

SH = """#!/bin/bash
# Stage 0 solver runs: every _S0_0 data file of the countries and scenarios in the tables.
# stage0_run.py writes this file again on each run, with this same text: one solve.py call per run, so the solver
# is the one of config/execution/solver.csv. The list of runs (label, model file, data file, output file) comes from
# lac_tables.py, which reads config/preparation/Config_country_codes.yaml and config/scenarios/scenario_catalogue.csv.
cd "$(dirname "$0")"

py lac_tables.py solver-runs S0 | while IFS='|' read -r label model data out; do
    echo "Running $label..."
    py -I solve.py -m "$model" -d "$data" -o "$out"
    echo ""
done

echo ""
echo "All Stage 0 runs complete!"
"""

(root / 'stage0_run_all.bat').write_bytes(BAT.encode('ascii'))
(root / 'stage0_run_all.sh').write_bytes(SH.encode('ascii'))

b3 = (root / 'stage3_run_all.bat').read_bytes().decode('ascii')
assert b3.rstrip('\n').endswith('pause')
b3 = b3.rstrip('\n')[:-len('pause')].rstrip('\n') + '\n'
(root / 'stage3_run_all.bat').write_bytes(b3.encode('ascii'))

p = root / 'stage0_run.py'
s = p.read_text(encoding='utf-8')


def rep(a, b):
    global s
    assert s.count(a) == 1, a[:80]
    s = s.replace(a, b)


rep('''                bat.append(f'echo Running {country_name} {scenario}{SUFFIX}...')
                bat.append(f'glpsol -m "{model_rel}" -d "{txt_rel}" -o "{output_rel}"')
                bat.append("")

                sh.append(f'echo "Running {country_name} {scenario}{SUFFIX}..."')
                sh.append(f'glpsol -m "{model_rel}" -d "{txt_rel}" -o "{output_rel}"')
                sh.append("")
''', '''                # the batch and shell files list the run through lac_tables.py solver-runs S0 (below)
                bat.append(f"{country_name} {scenario}{SUFFIX}: {model_rel} {txt_rel} {output_rel}")
''')
rep('''    # Write batch scripts
    bat.extend(["echo.", "echo All Stage 0 runs complete!", "pause"])
    sh.extend(['echo ""', 'echo "All Stage 0 runs complete!"'])

    if not args.dry_run:
        bat_path = root / "stage0_run_all.bat"
        with open(bat_path, "w") as f:
            f.write("\\n".join(bat))
        print(f"\\n[Wrote] {bat_path}")

        sh_path = root / "stage0_run_all.sh"
        with open(sh_path, "w") as f:
            f.write("\\n".join(sh))
        print(f"[Wrote] {sh_path}")
''', '''    # Write batch scripts (LAC_RUN_FIX step 6): the tracked text, one solve.py call per run of
    # lac_tables.py solver-runs S0, so a run without a harness solves with the solver of config/execution/solver.csv;
    # no pause at the end, so the file also runs without a console
    print(f"  {len(bat)} solver runs prepared (listed by lac_tables.py solver-runs S0)")
    if not args.dry_run:
        for name, text in (("stage0_run_all.bat", STAGE0_BAT), ("stage0_run_all.sh", STAGE0_SH)):
            (root / name).write_bytes(text.encode("ascii"))
            print(f"[Wrote] {root / name}")
''')
anchor = '\ndef main():'
assert s.count(anchor) == 1
s = s.replace(anchor, '\nSTAGE0_BAT = ' + repr(BAT) + '\nSTAGE0_SH = ' + repr(SH) + '\n\n' + anchor, 1)
p.write_bytes(s.encode('utf-8'))
print('patched')
