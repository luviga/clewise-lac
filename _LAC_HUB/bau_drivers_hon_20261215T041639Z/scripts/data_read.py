"""Values read on the pages of the downloaded documents, typed once and used by build_tables.py."""
YEARS = list(range(2018, 2026))
# BCH, Honduras en Cifras: vehicles in circulation by plate and type (hire plate, private plate)
BCH = {  # year: source id, page, {type: (hire, private)}
 2018: ('BCH-HC2018-2020', 'PDF p.34 (printed 25)', dict(Autobus=(19011,12205), Cabezal=(16655,2628), Camion=(32907,35449), Camioneta=(1168,175593), Furgoneta=(48,110), Grua=(154,104), Jeep=(16,8697), Panel=(109,9036), PickUp=(150,367242), Turismo=(30511,318811), Volqueta=(7049,930), Microbus=(2585,9145), Motos=757617, Remolques=24236)),
 2019: ('BCH-HC2018-2020', 'PDF p.34 (printed 25)', dict(Autobus=(19030,13461), Cabezal=(16780,3642), Camion=(32947,38995), Camioneta=(1152,194746), Furgoneta=(48,110), Grua=(154,104), Jeep=(16,8771), Panel=(129,9425), PickUp=(150,379173), Turismo=(30541,336960), Volqueta=(7052,1131), Microbus=(2585,9473), Motos=862737, Remolques=25694)),
 2020: ('BCH-HC2018-2020', 'PDF p.34 (printed 25)', dict(Autobus=(19148,17550), Cabezal=(16927,6710), Camion=(32941,48531), Camioneta=(1176,211925), Furgoneta=(48,350), Grua=(154,120), Jeep=(16,10164), Panel=(131,15416), PickUp=(149,414268), Turismo=(30216,361350), Volqueta=(7107,3578), Microbus=(2599,9461), Motos=957444, Remolques=26942)),
 2021: ('BCH-HC2021-2024', 'PDF p.103 (printed 93)', dict(Autobus=(19452,18194), Cabezal=(17104,7979), Camion=(32801,56068), Camioneta=(1158,240093), Furgoneta=(48,232), Grua=(156,121), Jeep=(15,10173), Panel=(135,16104), PickUp=(146,436714), Turismo=(29802,375273), Volqueta=(7161,4356), Microbus=(2551,9888), Motos=1084706, Remolques=28969)),
 2022: ('BCH-HC2022-2025', 'PDF p.102 (printed 93)', dict(Autobus=(19390,15905), Cabezal=(7092,7032), Camion=(32927,60618), Camioneta=(2040,276059), Furgoneta=(32,108), Grua=(49,133), Jeep=(20,8813), Panel=(156,16103), PickUp=(1735,438752), Turismo=(28792,382739), Volqueta=(6053,6051), Microbus=(2274,10717), Motos=1254762, Remolques=29178)),
 2023: ('BCH-HC2022-2025', 'PDF p.102 (printed 93)', dict(Autobus=(21832,16390), Cabezal=(18953,7901), Camion=(32257,66781), Camioneta=(1209,314338), Furgoneta=(294,263), Grua=(152,143), Jeep=(23,8714), Panel=(194,16710), PickUp=(2185,458997), Turismo=(29494,400022), Volqueta=(6185,7190), Microbus=(2140,11269), Motos=1383264, Remolques=32121)),
 2024: ('BCH-HC2022-2025', 'PDF p.102 (printed 93)', dict(Autobus=(18026,18507), Cabezal=(19709,9608), Camion=(22179,72877), Camioneta=(1013,363022), Furgoneta=(93,116), Grua=(34,157), Jeep=(14,8831), Panel=(101,11612), PickUp=(111,495907), Turismo=(28115,434758), Volqueta=(2295,8502), Microbus=(1733,12084), Motos=1589767, Remolques=49424)),
 2025: ('BCH-HC2022-2025', 'PDF p.102 (printed 93)', dict(Autobus=(17501,20965), Cabezal=(5428,13531), Camion=(7862,86965), Camioneta=(1022,412712), Furgoneta=(24,253), Grua=(32,210), Jeep=(11,10493), Panel=(95,12954), PickUp=(102,562964), Turismo=(29558,473491), Volqueta=(2116,10985), Microbus=(1659,11025), Motos=1802663, Remolques=82913)),
}
# road fuel, kBEP: gasoline, diesel, LPG; note on the row read
BAL = {
 2018: (4664, 4831, 3, 'SEN-BEN2018', 'PDF p.74 (printed 61), Cuadro 2, row Transporte', 'all transport, no road row printed'),
 2019: (5219.1, 4854.1, 52.9, 'SEN-BEN2019', 'PDF p.90 (printed 63), Cuadro 6, row Transporte (picture, read by eye)', 'all transport, no road row printed'),
 2020: (4369, 134 + 3806, 154, 'SEN-BEN2020', 'PDF p.90 (printed 72), Cuadro 9, rows Carretero and Transporte no especificado', 'road; diesel 134 road plus 3806 unspecified transport'),
 2021: (5620.52, 5045.95, 206.50, 'SEN-BEN2021', 'PDF p.122 (printed 98), Cuadro 7, row Carretero', 'road'),
 2022: (5865.08, 4975.73, 174.54, 'SEN-BEN2022', 'PDF p.123 (printed 111), Cuadro 5, row Carretero', 'road'),
 2023: (6621.61, 5658.69, 75.24, 'SEN-BEN2023', 'PDF p.116 (printed 105), Cuadro 5, row Transporte', 'all transport, no road row printed'),
 2024: (7463, 6295, 206, 'SEN-BEN2024', 'PDF p.142 (printed 131), Cuadro 7, row Carretero', 'road'),
 2025: (7844.00, 6577.60, 183.18, 'SEN-BEN2025', 'PDF p.117 (printed 103), Cuadro 8, row Carretero', 'road'),
}
WOOD = {2018: (10116, 'SEN-BEN2018', 'PDF p.74'), 2019: (9841.5, 'SEN-BEN2019', 'PDF p.90 (picture, read by eye)'), 2020: (10009, 'SEN-BEN2020', 'PDF p.89'), 2021: (9691.70, 'SEN-BEN2021', 'PDF p.121'),
        2022: (9378.45, 'SEN-BEN2022', 'PDF p.122'), 2023: (9057.81, 'SEN-BEN2023', 'PDF p.115'), 2024: (8198, 'SEN-BEN2024', 'PDF p.56'), 2025: (7925.11, 'SEN-BEN2025', 'PDF p.116')}
KBEP = 3.6 / 0.6196 / 1000  # PJ per kBEP, from 0.6196 kBEP/GWh, BEN 2025 PDF p.51
