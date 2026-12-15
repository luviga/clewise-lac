"""CNE balance values for the Dominican Republic demand trace (used by build_tables.py and gates.py).

2018-2022: Series de oferta y demanda (sieDO export), TJ, aggregate rows.
2023-2024: Consumo por sectores (sieDO exports), physical units, summed over the sector rows that make up the aggregate
and converted with the CNE's own TJ per unit, which is one constant per fuel in every sector and year 2018-2022 of the
same exports. The sector sums reproduce the series aggregates in every year 2018-2022 (work/cne_sector_vs_series.csv).
Inputs: work/cne_balance_long.csv and work/cne_sector_long.csv (scripts/read_cne.py).
"""
import csv
import os
from collections import defaultdict

import pandas as pd

CNE_SERIES_ID = "DR-CNE-SIEDO-SERIES"
CNE_SECTOR_ID = {"Electrico": "DR-CNE-SIEDO-ELE", "Hidrocarburos": "DR-CNE-SIEDO-HC", "Coke": "DR-CNE-SIEDO-COAL",
                 "Renovables": "DR-CNE-SIEDO-REN"}
CNE_AGG = {
    "residencial": ["urbano", "rural"],
    "comercial, servicios y publico": ["comercios", "hoteles", "bares y restaurantes", "hospitales",
                                       "administracion publica y defensa", "agua y saneamiento", "alumbrado publico",
                                       "otros servicios", "resto de otros servicios"],
    "industrial": ["ingenios azucareros", "resto de industria alimenticia y tabaco", "tabaco", "resto de industria",
                   "textiles y cueros", "papel e imprenta", "quimicos y plasticos", "mineria metalica",
                   "mineria no metalica (cemento y ceramica)", "zonas francas"],
    "construccion y otros": ["otros construccion", "construccion"],
    "transporte carretero": ["transporte carretero"],
    "agro y pesca": ["agropecuario", "pesca", "otros agro y pesca"],
    "exportacion": ["exportacion"],
}
CNE_ROW_LABEL = {"residencial": "Residencial", "comercial, servicios y publico": "Comercial, servicios y publico",
                 "industrial": "Industrial", "construccion y otros": "Construccion y otros",
                 "transporte carretero": "Transporte carretero", "agro y pesca": "Agro y pesca",
                 "exportacion": "Exportacion"}
# model row: (CNE row, [CNE columns]); None: the CNE balance has no such line (the model row is zero)
CNE_MAP = {
    "E5RESELE": ("residencial", ["electricidad"]), "E5RESKER": ("residencial", ["querosene"]),
    "E5RESFIR": ("residencial", ["lena"]), "E5RESBIM": ("residencial", ["carbon vegetal"]),
    "E5RESLPG": ("residencial", ["gas licuado de petroleo"]),
    "E5COMELE": ("comercial, servicios y publico", ["electricidad"]),
    "E5COMDSL": ("comercial, servicios y publico", ["diesel"]),
    "E5COMFIR": ("comercial, servicios y publico", ["lena"]),
    "E5COMBIM": ("comercial, servicios y publico", ["carbon vegetal"]),
    "E5COMNGS": ("comercial, servicios y publico", ["gas natural"]),
    "E5COMLPG": ("comercial, servicios y publico", ["gas licuado de petroleo"]),
    "E5COMGSL": ("comercial, servicios y publico", ["gasolinas"]),
    "E5INDELE": ("industrial", ["electricidad"]), "E5INDDSL": ("industrial", ["diesel"]),
    "E5INDCOK": ("industrial", ["coque de petroleo"]), "E5INDCOA": ("industrial", ["carbon mineral"]),
    "E5INDBIM": ("industrial", ["lena", "bagazo de cana"]), "E5INDNGS": ("industrial", ["gas natural"]),
    "E5INDLPG": ("industrial", ["gas licuado de petroleo"]), "E5INDGSL": ("industrial", ["gasolinas"]),
    "E5INDFOI": ("industrial", ["fuel oil"]),
    "E5CONLPG": ("construccion y otros", ["gas licuado de petroleo"]),
    "E5CONGSL": ("construccion y otros", ["gasolinas"]),
    "E5AGRDSL": ("agro y pesca", ["diesel"]), "E5AGRLPG": ("agro y pesca", ["gas licuado de petroleo"]),
    "E5AGRELE": ("agro y pesca", ["electricidad"]),
    "E5EXPNGS": ("exportacion", ["gas natural"]), "E5EXPBIM": ("exportacion", ["carbon vegetal"]),
    "E5EXPKER": ("exportacion", ["querosene", "avtur"]),
    "E5TOTDSL": None, "E5TOTGSL": None, "E5TOTELE": None, "E5INDHYD": None,
}
ROAD_FUELS = {"DSL": "diesel", "GSL": "gasolinas", "LPG": "gas licuado de petroleo", "NGS": "gas natural"}


class CNE:
    def __init__(self, work):
        ser = pd.read_csv(os.path.join(work, "cne_balance_long.csv"))
        sec = pd.read_csv(os.path.join(work, "cne_sector_long.csv"))
        self.sv = {(int(r.year), r.row, r.column): float(r.tj) for r in ser.itertuples()}
        self.fac, self.units, self.topic = {}, {}, {}
        cons = sec[~sec.sector.isin(["perdidas", "consumo propio", "exportacion"])]
        for fuel, g in cons[cons.year <= 2022].groupby("fuel"):
            f = [self.sv[(int(r.year), r.sector, r.fuel)] / r.value for r in g.itertuples()
                 if (int(r.year), r.sector, r.fuel) in self.sv and r.value]
            self.fac[fuel] = sum(f) / len(f)
            self.units[fuel] = g.unit.iloc[0]
            assert max(f) - min(f) < 1e-6 * self.fac[fuel], fuel
        for r in sec[(sec.sector == "exportacion") & (sec.year <= 2022)].itertuples():
            f = self.sv[(int(r.year), "exportacion", r.fuel)] / r.value
            assert abs(f - self.fac[r.fuel]) < 1e-6 * f, ("export factor", r.fuel)
        self.phys = defaultdict(float)
        self.present = set()
        for r in sec.itertuples():
            self.phys[(int(r.year), r.sector, r.fuel)] += float(r.value)
            self.present.add((int(r.year), r.sector, r.fuel))
            self.topic[r.fuel] = r.topic
        self.loss_gwh = {int(r.year): float(r.value) for r in sec[sec.sector == "perdidas"].itertuples()}
        self.own_gwh = {int(r.year): float(r.value) for r in sec[sec.sector == "consumo propio"].itertuples()}
        self._check(work)

    def sector_sum(self, y, row, col):
        hits = [self.phys[(y, s, col)] for s in CNE_AGG[row] if (y, s, col) in self.present]
        if not hits:
            return None
        return sum(hits) * self.fac[col], sum(hits)

    def _check(self, work):
        rows = []
        for row in CNE_AGG:
            for y in range(2018, 2023):
                cols = sorted({c for (yy, s, c) in self.present if yy == y and s in CNE_AGG[row]})
                for col in cols:
                    a = self.sector_sum(y, row, col)[0]
                    b = self.sv.get((y, row, col), 0.0)
                    rows.append([row, col, y, round(a, 4), round(b, 4), round(a - b, 6),
                                 "equal" if abs(a - b) <= 1e-6 * max(1.0, abs(b)) else "different"])
        with open(os.path.join(work, "cne_sector_vs_series.csv"), "w", newline="\n", encoding="utf-8") as fh:
            wr = csv.writer(fh, lineterminator="\n")
            wr.writerow(["cne_row", "fuel", "year", "sector_exports_tj", "series_tj", "difference_tj", "result"])
            wr.writerows(rows)
        bad = [r for r in rows if r[6] != "equal"]
        assert not bad, bad[:5]
        self.n_checked = len(rows)

    def src_id(self, row, c):
        t = self.topic.get(c, "Hidrocarburos")
        if row == "exportacion":
            return "DR-CNE-SIEDO-HCEXP" if t == "Hidrocarburos" else "DR-CNE-SIEDO-RENEXP"
        return CNE_SECTOR_ID[t]

    def value(self, y, row, cols):
        """(TJ or None, cell text, source ids, conversion text)"""
        lab = CNE_ROW_LABEL[row]
        if y <= 2022:
            v = sum(self.sv.get((y, row, c), 0.0) for c in cols)
            return v, f"{lab} / " + " + ".join(cols) + f": {v:.1f} TJ", CNE_SERIES_ID, "TJ / 1000"
        tot, parts, ids, conv, missing = 0.0, [], set(), [], []
        for c in cols:
            s = self.sector_sum(y, row, c)
            if s is None:
                if self.sv.get((2022, row, c), 0.0) > 0:
                    missing.append(c)
                continue
            tot += s[0]
            parts.append(f"{c} {s[1]:.3f} {self.units[c]}")
            ids.add(self.src_id(row, c))
            conv.append(f"{self.fac[c]:.6f} TJ per {self.units[c]} of {c}")
        if missing and not parts:
            return None, f"{lab} / " + " + ".join(missing) + ": no value in the sector export", \
                ";".join(sorted({self.src_id(row, c) for c in cols})), ""
        txt = (f"{lab} (annual total of the export report) / " if row == "exportacion" else f"{lab} (sum of its sector rows) / ") + ("; ".join(parts) if parts else "nothing booked")
        if missing:
            txt += "; not in the export: " + ", ".join(missing)
        if not ids:
            ids = {self.src_id(row, c) for c in cols}
        return tot, txt, ";".join(sorted(ids)), ("; ".join(conv) + "; then / 1000") if conv else "zero"

    def elec_final_tj(self, y):
        if y <= 2022:
            return self.sv[(y, "consumo final", "electricidad")]
        tot = sum(v for (yy, s, c), v in self.phys.items() if yy == y and c == "electricidad"
                  and s not in ("perdidas", "consumo propio"))
        return tot * self.fac["electricidad"]
