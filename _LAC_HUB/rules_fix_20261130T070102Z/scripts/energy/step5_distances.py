"""Step 5: the four sourced vehicle distances (decision d) in A1_Outputs/A-O_Demand.xlsx, sheet Demand_Projection,
column Ref.km.BY (km per vehicle per year in the base year). The A2 compilers derive each fleet group's transport
demand from fleet x distance x occupancy, and the runners derive the class limits from it.
  Dominican Republic  Techs_Buses_Pub and Techs_Buses_Tur 33,000 to 44,000 km (GEN-104, PDF p.78 Tabla 4)
  Guatemala           Techs_He_Freight 50,400 to 9,000 km (GEN-104, PDF p.78 Tabla 4, cargo vehicles)
  Honduras            Techs_Buses_Tur 7,500 to 44,000 km (GEN-104, PDF p.78 Tabla 4, buses)
  Jamaica             JAM_TRANSPORT Techs_Auto and Techs_SUV 12,000 to 20,000 km (JAM-002, printed p.82)
The workbooks are staged after the save (the compile driver restores A1_Outputs from the index).
Usage: py -I step5_distances.py [--dry-run]
"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import subprocess
import sys
from wb_edit import Book

dry = '--dry-run' in sys.argv
STEP = '5 distances'
G = 'GEN-104'
P = 'PDF p.78, Tabla 4, column Intensidad de uso (km/ano)'
EDITS = {
    'DominicanRepublic/RD_ENERGY': [('Techs_Buses_Pub', 33000, 44000, G, P, 'national figure: buses (autobuses) 44,000 km a year in the national electric mobility plan'),
                                    ('Techs_Buses_Tur', 33000, 44000, G, P, 'national figure: buses (autobuses) 44,000 km a year in the national electric mobility plan')],
    'Guatemala/GUA_ENERGY': [('Techs_He_Freight', 50400, 9000, G, P, 'class value of a cited source: cargo vehicles (carga) 9,000 km a year in the Dominican national electric mobility plan, the figure behind the heavy-truck distance of the Dominican and Honduran models')],
    'Honduras/HON_ENERGY': [('Techs_Buses_Tur', 7500, 44000, G, P, 'class value of a cited source: buses (autobuses) 44,000 km a year in the Dominican national electric mobility plan; replaces 7,500 (the car distance)')],
    'Jamaica/JAM_TRANSPORT': [('Techs_Auto', 12000, 20000, 'JAM-002', 'printed p.82', 'national figure: the Office of Utilities Regulation consultation document (2021) states 20,000 km as the annual average distance'),
                              ('Techs_SUV', 12000, 20000, 'JAM-002', 'printed p.82', 'national figure for private light vehicles: 20,000 km a year (Office of Utilities Regulation 2021), applied to pick-ups and jeeps in private use as to cars')],
}
for model, edits in EDITS.items():
    b = Book(model, 'A1_Outputs/A-O_Demand.xlsx')
    for tech, before, after, src, page, text in edits:
        b.set('Demand_Projection', {'Fuel/Tech': tech}, 'Ref.km.BY', before, after,
              dict(year='', parameter='Ref.km.BY', unit='km per vehicle per year (base year)', source_id=src,
                   page=page, derivation=text, step=STEP))
    b.save(dry)
    if not dry:
        subprocess.run(['git', 'add', '--', f'{model}/A1_Outputs/A-O_Demand.xlsx'], cwd=M.ROOT, check=True)
