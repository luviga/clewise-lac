"""Step 4 of the fix (rule N1): the published totals of the NDC 3.0 compared with the solved values, never used as
inputs. One row per published total and year of the original job's sector_targets.csv (HON-T010 to HON-T017,
HON-T043, HON-T036). The model quantity is the one the document defines: a cut against BAU (model BAU minus the
scenario, in kt CO2e), a share of BAU, or a cumulative cut over the years the document states.
The NDC's own reference values (Tabla 2, p.24, read as the original job read them: work/targets_model.csv of that
job) are copied beside each figure. Model units: HON_AFOLU Mt CO2e (x 1000 to kt), HON_IPPU and HON_WASTE kt CO2e.
Usage: python -I published_totals.py <emissions.csv> [<emissions.csv> ...]
Writes published_totals_comparison.csv in the job folder."""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import csv
import sys

import hon_lib as L
import n2_check as N

OLD = M.JOB.parent / 'sectors_hon_20261130T070115Z'
AGRI = sorted(N.AGRI)
LIVESTOCK = ['CO2e_LULUCF_FERMEN', 'CO2e_LULUCF_GESTI', 'CO2e_LULUCF_GESTI_N2O']
TO_KT = {'HON_AFOLU': 1000.0, 'HON_IPPU': 1.0, 'HON_WASTE': 1.0}
GROUP = {'HON-T010': ('HON_AFOLU', AGRI), 'HON-T011': ('HON_AFOLU', AGRI),
         'HON-T012': ('HON_IPPU', ['CO2e_IPPU']), 'HON-T013': ('HON_IPPU', ['CO2e_IPPU']),
         'HON-T014': ('HON_WASTE', ['CO2e_WASTE']), 'HON-T015': ('HON_WASTE', ['CO2e_WASTE']),
         'HON-T016': ('HON_AFOLU', [N.LAND]), 'HON-T017': ('HON_AFOLU', [N.LAND]),
         'HON-T043': ('HON_AFOLU', [N.LAND]), 'HON-T036': ('HON_AFOLU', LIVESTOCK)}
PRINTED = {
    'HON-T010': '4,534.3 Gg CO2e (agriculture, 9 percent below the BAU in 2030)',
    'HON-T011': '6,801.5 Gg CO2e (agriculture, 10.4 percent below the BAU in 2035)',
    'HON-T012': '503.8 Gg CO2e (PIUP, 1 percent below the BAU in 2030)',
    'HON-T013': '755.7 Gg CO2e (PIUP, 1.2 percent reduction against the BAU, 2035 scenario column)',
    'HON-T014': '503.8 Gg CO2e (Residuos, 1 percent below the BAU in 2030)',
    'HON-T015': '755.7 Gg CO2e (Residuos, 1.2 percent reduction against the BAU, 2035 scenario column)',
    'HON-T016': '503.8 Gg CO2e (UTCUTS, 1 percent below the BAU in 2030)',
    'HON-T017': '755.7 Gg CO2e (UTCUTS, 1.2 percent reduction against the BAU, 2035 scenario column)',
    'HON-T043': '1 percent (UTCUTS net emissions below the BAU in 2030)',
    'HON-T036': '2,100 Gg CO2e (livestock actions, cumulative reduction to 2035)'}
BASIS_P25 = ('The document gives each sector cut as a share of the national BAU (50,381.3 Gg CO2e in 2030, 65,616.6 '
             'in 2035, p.23), a BAU projected linearly from the 2011-2020 reference period (p.23), calls the cut the '
             'mitigation of the implementation period 2021-{y} and the percentages indicative (p.25).')
BASIS = {
    'HON-T043': ('The document states a cut of UTCUTS net emissions of 1 percent against the BAU in 2030 (p.30) and '
                 'prints its own UTCUTS net BAU in Tabla 2 (p.24), a linear projection of the 2011-2020 reference '
                 'period (p.23).'),
    'HON-T036': ('The document gives a cumulative reduction to 2035 for livestock actions on 20 percent of farms '
                 '(p.29) without a start year or a baseline; the implementation period of the NDC is 2021-2035 '
                 '(p.23). The model value is the cumulative cut of the livestock labels from 2021 to 2035.')}
REF_PAGE = 'HON-01 p.24 (Tabla 2)'


def main(files):
    em = N.labels(N.read(files))

    def val(m, s, labs, y):
        return sum(em.get((m, s, lab, y), 0.0) for lab in labs) * TO_KT[m]
    tm = {r['value_id']: r for r in csv.DictReader(open(OLD / 'work' / 'targets_model.csv', encoding='utf-8'))}
    tg = {r['value_id']: r for r in csv.DictReader(open(OLD / 'sector_targets.csv', encoding='utf-8'))}
    rows = []
    for vid in ['HON-T010', 'HON-T011', 'HON-T012', 'HON-T013', 'HON-T014', 'HON-T015', 'HON-T016', 'HON-T017',
                'HON-T043', 'HON-T036']:
        t = tg[vid]
        y = int(t['year'])
        m, labs = GROUP[vid]
        out = {}
        for s in ('NDC', 'LTS'):
            if vid == 'HON-T036':
                q = sum(val(m, 'BAU', labs, yy) - val(m, s, labs, yy) for yy in range(2021, y + 1))
            elif vid == 'HON-T043':
                b = val(m, 'BAU', labs, y)
                q = (b - val(m, s, labs, y)) / abs(b)
            else:
                q = val(m, 'BAU', labs, y) - val(m, s, labs, y)
            out[s] = q
        pub = float(t['value'])
        if vid == 'HON-T043':
            quantity, unit = 'cut of net emissions against BAU, share of the model BAU', 'fraction'
            ref = tm['HON-T016']['ndc_sector_bau_kt']
            ref_txt = f'UTCUTS net BAU {float(ref):,.0f} Gg CO2e (2030)'
        elif vid == 'HON-T036':
            quantity, unit = 'cumulative cut against BAU 2021-2035', 'kt CO2e'
            ref_txt = 'none printed'
        else:
            quantity, unit = 'cut against BAU', 'kt CO2e'
            ref_txt = (f"{t['sector']} BAU {float(tm[vid]['ndc_sector_bau_kt']):,.0f} Gg CO2e ({y})"
                       + (' (UTCUTS net)' if t['sector'] == 'LULUCF' else ''))
        basis = BASIS.get(vid, BASIS_P25.format(y=y))
        row = [vid, 'HON-01 NDC 3.0 (SERNA, 2026)', t['page'], PRINTED[vid], ref_txt,
               '' if ref_txt == 'none printed' else REF_PAGE, m, '+'.join(labs), y, quantity, unit, pub]
        for s in ('NDC', 'LTS'):
            d = out[s] - pub
            row += [round(out[s], 6 if unit == 'fraction' else 2), round(d, 6 if unit == 'fraction' else 2),
                    round(100 * d / abs(pub), 2)]
        rows.append(row + [basis])
    L.write_csv(M.JOB / 'published_totals_comparison.csv',
                ['value_id', 'document', 'page', 'printed', 'document_reference_value', 'reference_page', 'model',
                 'model_labels', 'year', 'quantity', 'unit', 'published', 'ndc_model', 'ndc_difference',
                 'ndc_difference_percent', 'lts_model', 'lts_difference', 'lts_difference_percent',
                 'document_basis'], rows)
    for r in rows:
        print(r[0], r[8], r[11], r[12:18])


if __name__ == '__main__':
    main(sys.argv[1:])
