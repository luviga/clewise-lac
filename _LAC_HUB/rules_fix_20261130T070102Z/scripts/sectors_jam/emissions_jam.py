"""Solved emissions of the Jamaica sector models per scenario and year, for the single CO2e label of each model
(JAM_AFOLU: CO2e; JAM_WASTE: CO2e_WASTE), from the output table each model's B1 runner writes after its solve
(Executables/<scenario>_0/<scenario>_0_Output.csv, column AnnualTechnologyEmission summed over technologies).
Also gives the livestock part of the AFOLU label (technologies T5*GAN) used by the long-term livestock figure.
Usage: python -I emissions_jam.py <root> <out.csv>"""
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import jamlib as J  # noqa: E402

LABEL = {'JAM_AFOLU': 'CO2e', 'JAM_WASTE': 'CO2e_WASTE'}
LIVESTOCK = ('T5CARBOVGAN', 'T5CARPOLGAN', 'T5CARPORGAN', 'T5LECGAN', 'T5OTRCARGAN')


def emissions(root, model, scen):
    f = Path(root) / J.MODELS[model] / 'Executables' / f'{scen}_0' / f'{scen}_0_Output.csv'
    if not f.exists():
        return None
    d = pd.read_csv(f, low_memory=False, usecols=['Technology', 'Emission', 'Year', 'AnnualTechnologyEmission'])
    d = d[d.AnnualTechnologyEmission.notna() & (d.Emission == LABEL[model])]
    tot = d.groupby('Year').AnnualTechnologyEmission.sum()
    parts = {'total': tot}
    if model == 'JAM_AFOLU':
        parts['livestock'] = d[d.Technology.isin(LIVESTOCK)].groupby('Year').AnnualTechnologyEmission.sum()
        parts['land_use'] = d[d.Technology.str.startswith('LU_')].groupby('Year').AnnualTechnologyEmission.sum()
    return parts


if __name__ == '__main__':
    root, out = Path(sys.argv[1]), Path(sys.argv[2])
    rows = []
    for m in J.MODELS:
        for s in J.SCEN:
            p = emissions(root, m, s)
            if p is None:
                continue
            for part, ser in p.items():
                for y, v in ser.items():
                    rows.append([m, s, LABEL[m], part, int(y), f'{v:.6f}', 'Mt CO2e'])
    J.write_csv(out, ['model', 'scenario', 'label', 'part', 'year', 'emissions', 'unit'], rows)
    print(len(rows), 'rows ->', out)
