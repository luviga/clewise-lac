"""Writes scripts/fx_register.py from the original job's cr_register.py (step 5.2). Changes, and nothing else:
- the register is written to the original job folder (_LAC_HUB/sectors_cr_20261130T070101Z/scenario_difference_register.csv),
  which it regenerates;
- keys whose BAU and policy values are both 99999 or more are no longer skipped;
- no source names a factor or the scaling table (rule N1): NDC rows are the model's own NDC measures, LTS rows after
  2035 follow the straight line to the 2050 value of the model's own long-term scenario, with no factor; CR_IPPU HFC
  rows of LTS equal the NDC rows.
Usage: python -I fx_make_register.py"""
from pathlib import Path

HERE = Path(__file__).resolve().parent
src = HERE.parents[1] / 'sectors_cr_20261130T070101Z' / 'scripts' / 'cr_register.py'
t = src.read_bytes().decode('utf-8')
nl = '\r\n' if '\r\n' in t else '\n'
t = t.replace('\r\n', '\n')
reps = [
    ("OUT = M.JOB / 'scenario_difference_register.csv'",
     "OUT = M.ROOT / '_LAC_HUB' / 'sectors_cr_20261130T070101Z' / 'scenario_difference_register.csv'"),
    ("rid = 'factor 1 of CR_WASTE in inputs/scenarios/sector_scaling_cr.csv (CR-SF-WASTE-2030, CR-SF-WASTE-2035, unreachable)'",
     "rid = 'the model NDC measures at their own level, no factor (NDC 3.0 contributions RE-1 to RE-3; CR-SF-WASTE-2030 and CR-SF-WASTE-2035 compared in published_totals_comparison.csv)'"),
    ("rid = 'factor 1 of CR_IPPU in inputs/scenarios/sector_scaling_cr.csv (CR-SF-IPPU-2030, CR-SF-IPPU-2035)'\n        else:",
     "rid = 'the model NDC limit at its own level, no factor: clinker ratio times cement demand (PIUP-2)'\n        else:"),
    ("rid = 'factor 1 of CR_IPPU in inputs/scenarios/sector_scaling_cr.csv (CR-SF-IPPU-2030, CR-SF-IPPU-2035)'\n    else:",
     "rid = 'the model NDC measures at their own level, no factor (NDC 3.0 contribution PIUP-1)'\n    else:"),
    ("rid = 'factor 1 of CR_AFOLU in inputs/scenarios/sector_scaling_cr.csv (CR-SF-AFOLU-2030, CR-SF-AFOLU-2035, unreachable)'",
     "rid = 'the model NDC measures at their own level, no factor (NDC 3.0 contributions AG-1 to AG-7 and FOLU-1 to FOLU-4)'"),
    ("rid += '; after 2035 a straight line to the 2050 value of the higher-ambition scenario of the model (LTS equals NDC through 2035)'",
     "rid += ('; LTS equals NDC through 2035; after 2035 a straight line from the NDC value of 2035 to the 2050 value of the '\n"
     "                'model own long-term scenario, no factor (where that scenario holds the NDC value, as for the HFC rows, LTS equals NDC)')"),
    # every input that differs between BAU and a policy scenario has its row (brief step 5.2): the original skipped
    # keys where both values are at or above 99999 (read there as no limit), which dropped real HFC demands of
    # CR_IPPU (REFR_AC_HFC125 and REFR_AC_HFC134a, above 99999 kg in BAU and NDC); equal values are skipped below anyway
    ("            if a >= 99999 and b >= 99999:\n                continue\n", ""),
]
for a, b in reps:
    if t.count(a) != 1:
        raise SystemExit(f'pattern found {t.count(a)} times: {a[:70]}')
    t = t.replace(a, b)
t = ('"""fx_register.py: cr_register.py of the original job with the changes listed in fx_make_register.py.\n'
     'The original docstring follows.\n\n') + t[3:]
(HERE / 'fx_register.py').write_bytes(t.replace('\n', nl).encode('utf-8'))
print('fx_register.py written')
