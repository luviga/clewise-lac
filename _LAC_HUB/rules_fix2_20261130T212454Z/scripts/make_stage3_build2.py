"""Write stage3_build2.py from stage3_build.py: the table of built caps is written with its header only when no
scenario carries a cap (the original takes its columns from the first built row). Usage: python -I make_stage3_build2.py"""
from pathlib import Path

here = Path(__file__).resolve().parent
t = (here / 'stage3_build.py').read_text(encoding='utf-8')
old = ('with open(JOB / "work" / "emission_caps_built.csv", "w", newline="", encoding="utf-8") as fh:\n'
       '    _w = csv.DictWriter(fh, fieldnames=list(_built[0]), lineterminator="\\n")')
new = ('(JOB / "work").mkdir(exist_ok=True)\n'
       'with open(JOB / "work" / "emission_caps_built.csv", "w", newline="", encoding="utf-8") as fh:\n'
       '    # LAC_RULES_FIX2: since 30 November no scenario carries a cap; the table then holds its header only\n'
       '    _w = csv.DictWriter(fh, fieldnames=["country", "scenario", "emission", "year", "cap", "r",\n'
       '                                        "ndc_from_year_emissions", "bau_target_year_emissions",\n'
       '                                        "target_year_cap"], lineterminator="\\n")')
assert t.count(old) == 1, 'anchor'
t = t.replace(old, new).replace('Usage: py -I stage3_build.py', 'Usage: py -I stage3_build2.py')
(here / 'stage3_build2.py').write_text(t, encoding='utf-8', newline='\n')
print('stage3_build2.py written')
