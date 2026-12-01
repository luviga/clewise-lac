"""Step 3: the B1 runners read biofuel blend shares from inputs/scenarios/blend_shares.csv through
lac_tables.apply_blend_rules instead of the numbers of Config_MOMF_T1_AB.yaml.

  Ecuador, Jamaica, Guatemala, Honduras: BLOCK 10 (between its header and the line that prints 'finished the
      standard adjustment') becomes one call of the rule; the Blend_Shares record of the output tables is kept.
  Costa Rica: the same call after the disabled BLOCK 10 (it sets the BLEND_GSL and BLEND_DSL input ratios and the
      end-use emission factors of gasoline and diesel).
  config/scenarios/technology_types.csv and emission_labels.csv: the technology and emission rows the rule reads.
  config/execution/Config_MOMF_T1_AB.yaml: the blend numbers removed; Honduras milestone years 2030, 2035, 2040,
      2050 and the milestone column name.
Usage: py -I patch_blends.py
"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import csv

R = M.ROOT
NEW_BLOCK = '''        ### BLOCK 10: biofuel blends, rule lac_tables.apply_blend_rules on inputs/scenarios/blend_shares.csv (shares by
        ### country, scenario, fuel and year) and inputs/scenarios/biofuel_prices.csv; a year with share 0 is left as compiled.
        _blend_used = LT.apply_blend_rules( _TC, scenario_list[s], stable_scenarios[ scenario_list[s] ], _TB1['rounding_digits'] )
        for _grp, _fuel in ( ( 'gasoline_blend', 'ethanol' ), ( 'diesel_blend', 'biodiesel' ) ):
            if _fuel not in _blend_used:
                continue
            _shares = [ round( _blend_used[ _fuel ].get( int( _y ), 0.0 ), _TB1['rounding_digits'] ) for _y in time_range_vector ]
            for _tech, _emis in LT.emission_map( _grp, _TC ).items():
                Blend_Shares[ scenario_list[s] ].setdefault( _tech, {} )
                for _e in _emis:
                    Blend_Shares[ scenario_list[s] ][ _tech ][ _e ] = _shares

'''


def patch_runner(rel):
    f = R / rel
    t = f.read_text(encoding='utf-8')
    crlf = '\r\n' in t
    t = t.replace('\r\n', '\n')
    lines = t.split('\n')
    a = [i for i, ln in enumerate(lines) if '### BLOCK 10:' in ln]
    b = [i for i, ln in enumerate(lines) if "finished the standard adjustment" in ln]
    if len(a) != 1 or len(b) != 1 or b[0] < a[0]:
        raise SystemExit(f'{rel}: block 10 not found once ({a}, {b})')
    lines = lines[:a[0]] + NEW_BLOCK.rstrip('\n').split('\n') + [''] + lines[b[0]:]
    t = '\n'.join(lines)
    if "_TB1['ethanol_blend" in t or "_TB1['biodiesel_blend" in t:
        raise SystemExit(f'{rel}: blend numbers still read')
    if crlf:
        t = t.replace('\n', '\r\n')
    f.write_text(t, encoding='utf-8', newline='')
    print('patched', rel)


import sys
SKIP_DONE = '--tables-only' in sys.argv
for rel in ([] if SKIP_DONE else ['Ecuador/ECU_Energy/B1_Base_Scenarios_Adj_Parallel.py',
            'Jamaica/JAM_ENERGY/B1_Base_Scenarios_Adj_Parallel_Jamaica.py',
            'Guatemala/GUA_ENERGY/B1_Base_Scenarios_Adj_Parallel_Guatemala.py',
            'Honduras/HON_ENERGY/B1_Base_Scenarios_Adj_Parallel_Honduras.py']):
    patch_runner(rel)

# Costa Rica: after the disabled block 10 (the closing quotes before the emission restriction block)
f = R / 'CostaRica/CR_ENERGY/t1_confection/B1_Base_Scenarios_Adj_Parallel_CostaRica.py'
t = f.read_text(encoding='utf-8')
crlf = '\r\n' in t
t = t.replace('\r\n', '\n')
anchor = ("                        Blend_Shares[ scenario_list[s] ][  Gasoline_Techs[n] ].update( { Gasoline_Techs_Emissions[ Gasoline_Techs[n] ][n2]:biofuel_shares } )\n"
          "        '''\n")
cr_block = NEW_BLOCK.replace("Blend_Shares[ scenario_list[s] ].setdefault", "Blend_Shares.setdefault( scenario_list[s], {} ).setdefault")
if 'BLOCK 10: biofuel blends' not in t:
    if t.count(anchor) != 1:
        raise SystemExit('Costa Rica anchor not found once')
    t = t.replace(anchor, anchor + cr_block)
    if crlf:
        t = t.replace('\n', '\r\n')
    f.write_text(t, encoding='utf-8', newline='')
    print('patched Costa Rica runner')

# tables the rule reads
tt = R / 'config/scenarios/technology_types.csv'
rows = list(csv.DictReader(open(tt, encoding='utf-8', newline='')))
fields = list(rows[0])
U = 'B1 runner (lac_tables.apply_blend_rules)'
add = [
    dict(group='blend_mixer', technology='BLEND_GSL', match='name', country='CostaRica', value='ethanol|E1_PURGSL|E1_ETA',
         used_by=U, description='gasoline mixer: takes 1 - b of pure gasoline and b of ethanol per unit of blended gasoline (b: ethanol share of blend_shares.csv)'),
    dict(group='blend_mixer', technology='BLEND_DSL', match='name', country='CostaRica', value='biodiesel|E1_PURDSL|E1_BIODSL',
         used_by=U, description='diesel mixer: takes 1 - b of pure diesel and b of biodiesel per unit of blended diesel'),
    dict(group='blend_supply', technology='DIST_GSL', match='name', country='Honduras', value='ethanol', used_by=U,
         description='gasoline supply whose variable cost is (1 - b) x its cost + b x the ethanol import-parity price'),
    dict(group='blend_supply', technology='DIST_DSL', match='name', country='Honduras', value='biodiesel', used_by=U,
         description='diesel supply whose variable cost is (1 - b) x its cost + b x the biodiesel import-parity price'),
    dict(group='blend_supply', technology='DIST_GSL', match='name', country='Guatemala', value='ethanol', used_by=U,
         description='gasoline supply whose variable cost is (1 - b) x its cost + b x the ethanol import-parity price'),
]
for t_ in ('T4DSL_HEA', 'T4DSL_LIG', 'T4DSL_PRI', 'T4DSL_PUB', 'T4DSL_TUR', 'DIST_DSL'):
    add.append(dict(group='diesel_blend', technology=t_, match='name', country='Honduras', value='', used_by='B1 runner',
                    description='diesel technologies whose emission factors follow the biodiesel blend'))
for t_ in ('T4GSL_LIG', 'T4GSL_PRI', 'T4GSL_PUB', 'T5GSLIND'):
    add.append(dict(group='gasoline_blend', technology=t_, match='name', country='CostaRica', value='', used_by='B1 runner',
                    description='gasoline technologies whose fossil emission factors follow the ethanol blend'))
for t_ in ('T4DSL_HEA', 'T4DSL_LIG', 'T4DSL_PRI', 'T4DSL_PUB', 'T5DSLAGR', 'T5DSLIND'):
    add.append(dict(group='diesel_blend', technology=t_, match='name', country='CostaRica', value='', used_by='B1 runner',
                    description='diesel technologies whose fossil emission factors follow the biodiesel blend'))
have = {(r['group'], r['technology'], r['country']) for r in rows}
rows += [r for r in add if (r['group'], r['technology'], r['country']) not in have]
with open(tt, 'w', newline='', encoding='utf-8') as fh:
    w = csv.DictWriter(fh, fieldnames=fields, lineterminator='\n')
    w.writeheader()
    w.writerows(rows)

el = R / 'config/scenarios/emission_labels.csv'
erows = list(csv.DictReader(open(el, encoding='utf-8', newline='')))
efields = list(erows[0])
eadd = []
n = 0
for t_ in ('T4DSL_HEA', 'T4DSL_LIG', 'T4DSL_PRI', 'T4DSL_PUB', 'T4DSL_TUR'):
    for e in ('CO2e', 'CO2', 'CH4', 'N2O'):
        n += 1
        eadd.append(dict(group='diesel_blend', item=n, technology=t_, emission=e, country='Honduras', used_by='B1 runner',
                         description='emissions of the diesel technologies scaled by the biodiesel blend'))
n += 1
eadd.append(dict(group='diesel_blend', item=n, technology='DIST_DSL', emission='CO2e_sources', country='Honduras',
                 used_by='B1 runner', description='emissions of the diesel technologies scaled by the biodiesel blend'))
for grp, techs in (('gasoline_blend', ('T4GSL_LIG', 'T4GSL_PRI', 'T4GSL_PUB', 'T5GSLIND')),
                   ('diesel_blend', ('T4DSL_HEA', 'T4DSL_LIG', 'T4DSL_PRI', 'T4DSL_PUB', 'T5DSLAGR', 'T5DSLIND'))):
    n = 0
    for t_ in techs:
        suf = '_TRN' if t_.startswith('T4') else '_DE'
        for e in ('CO2', 'CO2e'):
            n += 1
            eadd.append(dict(group=grp, item=n, technology=t_, emission=e + suf, country='CostaRica', used_by='B1 runner',
                             description='fossil carbon dioxide of the end-use technology scaled by the fossil share of the blended fuel'))
ehave = {(r['group'], r['technology'], r['emission'], r['country']) for r in erows}
# appended: three existing rows hold an unquoted comma in their description, so the file is not rewritten
with open(el, 'a', newline='', encoding='utf-8') as fh:
    w = csv.DictWriter(fh, fieldnames=efields, lineterminator='\n')
    w.writerows([r for r in eadd if (r['group'], r['technology'], r['emission'], r['country']) not in ehave])

# execution yaml: blend numbers out; Honduras milestones from the configuration
y = R / 'config/execution/Config_MOMF_T1_AB.yaml'
lines = y.read_text(encoding='utf-8').split('\n')
out = []
for ln in lines:
    if '_blend_' in ln.split(':')[0]:
        continue
    out.append(ln)
txt = '\n'.join(out)
old = "    milestone_years: [2030, 2040, 2050]\n    upper_security_factor_special"
new = ("    milestone_years: [2030, 2035, 2040, 2050]   # years of the Mode_Shift and Tech_Adoption milestone columns\n"
       "    milestone_column: 'v_{year}'          # name of the milestone column of a year in those sheets\n"
       "    upper_security_factor_special")
if txt.count(old) != 1:
    raise SystemExit('Honduras milestone line not found once')
txt = txt.replace(old, new)
txt = txt.replace("# Numbers of the B1 runners", "# Numbers of the B1 runners (biofuel blend shares: inputs/scenarios/blend_shares.csv)", 1)
y.write_text(txt, encoding='utf-8', newline='\n')
print('tables and yaml written')
