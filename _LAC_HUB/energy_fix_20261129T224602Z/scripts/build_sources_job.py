"""sources.csv of this job: every source behind a value this job writes, with its local copy in downloads/ (gitignored)
and the SHA-256 computed here. Files from earlier jobs are copied from the scout and source archives (read only).
Usage: py -I build_sources_job.py"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import csv
import hashlib
import shutil
from pathlib import Path

D = M.JOB / 'downloads'
SC = Path(M.SCOUT) / 'ndc_scout_20261121T204620Z' / 'downloads'
AR = Path(M.ARCHIVE)
TODAY = '2026-11-29'


def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as fh:
        for b in iter(lambda: fh.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def copy(src, sub):
    dst = D / sub / Path(src).name
    dst.parent.mkdir(parents=True, exist_ok=True)
    if not dst.exists():
        shutil.copy2(src, dst)
    return dst


rows = []


def add(i, title, pub, year, url, local, supports, retrieved=TODAY):
    p = Path(local)
    rows.append(dict(id=i, title=title, publisher=pub, year=year, url=url, retrieval_date=retrieved,
                     local_copy=str(p.relative_to(M.JOB)).replace('\\', '/'), sha256=sha(p), supports=supports))


add('CR-01', 'Contribucion Nacionalmente Determinada de Costa Rica 2025-2035 (NDC 3.0)', 'MINAE, Costa Rica', 2025,
    'https://unfccc.int/sites/default/files/2025-11/CND-2025-2035.pdf', copy(SC / 'CR' / 'CR-01_NDC3_2025-2035.pdf', 'ndc'),
    'Tech_Adoption NDC values (CR-T012 to CR-T028); ethanol blend CR-T020 and CR-T021 (p.41); distributed capacity CR-T042, CR-T043 and storage CR-T044 (p.50)')
add('CR-02', 'National Decarbonization Plan 2018-2050 (English version)', 'Government of Costa Rica, MINAE', 2019,
    'https://unfccc.int/sites/default/files/resource/NationalDecarbonizationPlan.pdf',
    copy(SC / 'CR' / 'CR-02_LTS_PND_2018-2050_EN.pdf', 'ndc'),
    'LTS fleet shares CR-T083 (p.41) and CR-T086 (p.46); CR-T084, CR-T085, CR-T087 overruled (dated 2035 or earlier)')
add('GUA-01', 'Contribucion Nacionalmente Determinada de Guatemala (NDC 3.0)', 'MARN, Guatemala', 2026,
    'https://unfccc.int/sites/default/files/2026-11/NDC%203.0.pdf', copy(SC / 'GUA' / 'GUA_NDC3_2026.pdf', 'ndc'),
    'E10 blend from 2026 to 2035, GUA-T014 (p.27, p.46, p.106)')
add('HON-01', 'Contribucion Determinada a Nivel Nacional (NDC 3.0) de Honduras 2021-2035', 'SERNA, Honduras', 2026,
    'https://unfccc.int/sites/default/files/2026-01/HON%20NDC%203.0%202026%20Oficial.pdf',
    copy(SC / 'HON' / 'HON_NDC3_2026.pdf', 'ndc'),
    'fleet shares HON-T026 to HON-T029 and biofuel share HON-T024 (p.27); status of the long-term strategy (p.14)')
add('HON-08', 'Plan Indicativo de Expansion de la Generacion 2026-2035 (PIEG 2026-2035)', 'ENEE / ODS, Honduras', 2026,
    'https://cnd.enee.hn/wp-content/uploads/2026/09/Informe-PIEG-2026-2035.pdf',
    copy(SC / 'HON' / 'HON_PIEG_2026-2035_final.pdf', 'ndc'), 'storage HON-T093, 215 MW in 2026-2035 (p.12, p.89, p.93)')
add('JAM-07', '2022 Jamaica Integrated Resource Plan (IRP-2)', 'MSETT, Jamaica', 2022,
    'https://gpe.gov.jm/wp-content/uploads/2024/11/2022-Jamaica-Integrated-Resource-Plan.pdf',
    copy(SC / 'JAM' / 'JAM_IRP_2022_gpe.pdf', 'ndc'), 'battery storage JAM-T120, 493 MW by 2041 (p.15, p.62)')
add('HON-ENME', 'Estrategia Nacional de Movilidad Electrica de Honduras (version oficial)', 'Secretaria de Energia (SEN), Honduras', 2023,
    'https://sen.hn/wp-content/uploads/2024/05/ENME_VERSION-OFICIAL_Estrategia-Nacional-de-Movilidad-Electrica-de-Honduras_2023.pdf',
    D / 'lts' / 'HON_SEN_ENME_2023.pdf', 'LTS electric fleet share 0.15 in 2050 (PDF p.24, annex p.38): HON-LTS-ENME-2050')
add('GEN-104', 'Plan Estrategico Nacional de Movilidad Electrica, Republica Dominicana', 'INTRANT and BID; copy hosted by MEM', 2020,
    'https://mem.gob.do/wp-content/uploads/documentos-transicion/11.%20Plan%20Estrategico%20Nacional%20de%20Movilidad%20Electrica%20%202020.pdf',
    copy(AR / 'cost_sources_20261122T234333Z' / 'GEN_vehicles' / 'Plan_Estrategico_Nacional_Movilidad_Electrica_2020.pdf', 'distances'),
    'vehicle distances: buses 44,000 km and cargo vehicles 9,000 km a year (PDF p.78, Tabla 4)')
add('JAM-002', 'Proposals for a Regulatory Framework to Facilitate the Penetration of EV in Jamaica, Consultation Document 2021', 'Office of Utilities Regulation (OUR), Jamaica', 2021,
    'https://our.org.jm/wp-content/uploads/2021/05/OURs-EV-Stakeholders-Consultation-Document-2021-May-12.pdf',
    copy(AR / 'cost_sources_20261122T234333Z' / 'JAM' / 'OUR_EV_Stakeholders_Consultation_2021.pdf', 'distances'),
    'car and SUV distance 20,000 km a year (printed p.82)')
add('DOM-MEPYD-2022', 'Precios sociales en Republica Dominicana 2022', 'Ministerio de Economia, Planificacion y Desarrollo (MEPyD)', 2022,
    'https://mepyd.gob.do/download/4152/informe-de-ejecucion-inversion-publica/372854/precios-sociales-republica-dominicana-2022.pdf (Wayback 20260521)',
    D / 'discount' / 'DOM_MEPyD_PreciosSociales_2022.pdf', 'Dominican social discount rate 8.1 percent (p.5 Tabla 1)')
add('CRI-MIDEPLAN-2019', 'Precios Sociales: Guia para su aplicacion (AINVP/UIP 2019)', 'MIDEPLAN, Costa Rica', 2019,
    'https://documentos.mideplan.go.cr/share/s/1sF54s7zTGuUDlVZVUJQmA', D / 'discount' / 'CRI_MIDEPLAN_PreciosSociales.pdf',
    'Costa Rica social discount rate 8.31 percent (PDF p.33)')
add('HND-SEFIN-2015', 'Guia Metodologica General para la Formulacion y Evaluacion de Programas y Proyectos de Inversion Publica (2a ed.)', 'SEFIN DGIP, Honduras', 2015,
    'https://fondohondurasespana.bcie.org/fileadmin/fhe/espanol/archivos/publicaciones/documentos_del_programa/SEFIN_Guia_Metodologica_II-Edicion-2015.pdf (Wayback 20220408)',
    D / 'discount' / 'HND_SEFIN_GuiaMetodologica_2015.pdf', 'Honduras social discount rate 12 percent (PDF p.51)')
add('JAM-MOF-PIMS-2016', 'PIMS Guidelines', 'Ministry of Finance and the Public Service, Jamaica', 2016,
    'https://www.mof.gov.jm/wp-content/uploads/PIMS-Guidelines-2016.pdf', D / 'discount' / 'JAM_MOF_PIMS_Guidelines_2016.pdf',
    'no social discount rate stated (Jamaica keeps the mean of the five)')
add('OC_MEM2024', 'Memoria Anual 2024', 'Organismo Coordinador del SENI (OC), Dominican Republic', 2025,
    'https://www.oc.do (memoria anual; copy from the LAC sources archive)', D / 'builds' / 'DR_OC_Memoria_Anual_2024.pdf',
    'Dominican installed capacity by technology 2000-2024 (Tablas 35-36 pp.124-126): build_rate_limits.csv')
add('CEPAL_SICA2024', 'Estadisticas del subsector electrico de los paises del SICA 2024 (LC/MEX/TS.2026/7)', 'CEPAL', 2026,
    'https://repositorio.cepal.org/server/api/core/bitstreams/0bbc262b-0653-4db6-b643-0f64a8eea6e8/content',
    D / 'builds' / 'CEPAL_Estadisticas_subsector_electrico_SICA_2024.pdf',
    'Honduras installed capacity 2016-2024 from the ENEE bulletins (Cuadro 53 p.71): build_rate_limits.csv')
add('CEPAL_SICA2023', 'Estadisticas del subsector electrico de los paises del SICA 2023', 'CEPAL', 2025,
    'https://repositorio.cepal.org/bitstreams/2d5e14f7-b7e2-433b-b2b9-5432ea9f49cb/download',
    D / 'builds' / 'CEPAL_Estadisticas_subsector_electrico_SICA_2023.pdf', 'Honduras installed capacity 2015-2023 (Cuadro 53 p.71)')
add('OECDFAO_AO2025_DATA', 'OECD-FAO Agricultural Outlook 2025-2034 dataset: world ethanol and biodiesel prices', 'OECD and FAO', 2025,
    'https://sdmx.oecd.org/public/rest/data/OECD.TAD.ATM,DSD_AGR@DF_OUTLOOK_2025_2034,/W+WLD.A.CPC_EX_35492+CPC_35491.WP+PP+PRCS..?format=csvfilewithlabels',
    D / 'biofuel' / 'OECD_FAO_Outlook_2025_2034_world_biofuel_prices.csv', 'biofuel_prices.csv (world prices 2018-2034)')
add('OECDFAO_AO2025_PDF', 'OECD-FAO Agricultural Outlook 2025-2034', 'OECD and FAO', 2025,
    'https://www.oecd.org/content/dam/oecd/en/publications/reports/2025/07/oecd-fao-agricultural-outlook-2025-2034_3eb15914/601276cd-en.pdf',
    D / 'biofuel' / 'OECD_FAO_AgOutlook_2025-2034.pdf', 'price definitions and unit (Figure 8.6 note, p.127)')
add('AFDC_FUELPROP', 'Alternative Fuels Data Center Fuel Properties Comparison (DOE/GO-102024-6212)', 'US Department of Energy', 2024,
    'https://afdc.energy.gov/files/u/publication/fuel_comparison_chart.pdf', D / 'biofuel' / 'AFDC_fuel_properties_comparison.pdf',
    'lower heating values of ethanol and B100 (p.1)')
add('ATB2024_DATA', 'NREL Annual Technology Baseline 2024, ATBe v4.0.0', 'NREL', 2024,
    'https://oedi-data-lake.s3.amazonaws.com/ATB/electricity/parquet/2024/v4.0.0/ATBe.parquet', D / 'storage' / 'ATBe_2024_v4.0.0.parquet',
    'Costa Rica battery STOELE: capital cost and fixed O and M by year (2-hour, Moderate, Market)')
add('ATB2024_BATT', 'ATB 2024 Utility-Scale Battery Storage', 'NREL', 2024,
    'https://atb.nlr.gov/electricity/2024/utility-scale_battery_storage', D / 'storage' / 'ATB2024_utility-scale_battery_storage.html',
    'round-trip efficiency 85 percent, 15-year life, 2-hour capacity factor 8.3 percent, 2022 dollars')
add('ECU-03', 'Plan Nacional de Mitigacion del Cambio Climatico del Ecuador (PLANMICC 2024-2070)', 'MAATE, Ecuador', 2024,
    'see LAC_NDC_VERIFY sources.csv (ECU-03)', copy(SC / 'ECU' / 'ECU_PLANMICC_2024.pdf', 'ndc'),
    'Ecuador renewable share 0.89 in 2050 (ECU-T028 plus ECU-T030, p.104) used under rule E part 6')
out = M.JOB / 'sources.csv'
with open(out, 'w', newline='', encoding='utf-8') as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0]), lineterminator='\n')
    w.writeheader()
    w.writerows(rows)
print(len(rows), 'sources')
