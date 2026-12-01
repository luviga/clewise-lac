"""Step 1 (rule N4, restriction type by period): patch the five runners that turn Tech_Adoption rows into limits.

When the LTS scenario is compiled, a Tech_Adoption row takes the restriction type of the NDC row of the same Tech_Set
for every year up to lts_equals_ndc_until and its own type for the years after; a technology with no NDC row keeps its
own type. The year and the scenario names are read through lac_tables. Six insertions per runner, the same code and
comment wording in all five (only the names each runner already uses for the types, the sectors and the no-limit
value differ):
  1. _N4_UNTIL from the stage controller, after the execution values (_TB1);
  2. _n4_fill = {} at the start of each scenario of the main loop;
  3. in BLOCK 7, after the restriction-type chain: the type of every year and the limits of both types;
  4. in BLOCK 7, before a limit row is written: the years whose type does not write this limit keep the value the
     limit has without the row (the earlier row of the technology; 0 for a lower limit; the no-limit value), and a
     maximum written for part of the years only is recorded in _n4_fill;
  5. before the runner's own rule for technologies with no maximum: those maxima are taken out, so that rule writes
     the other years as it does for the NDC row;
  6. after that rule: the years of the row are put back.
The files keep their line ends (bytes). Usage: python -I patch_runner_n4.py [--check]"""
import sys as _Msys, os as _Mos  # noqa: E401
_Msys.path.insert(0, _Mos.path.dirname(_Mos.path.abspath(__file__)))
import machine as M  # noqa: E402
import sys

RUNNERS = {
    'CostaRica/CR_ENERGY/t1_confection/B1_Base_Scenarios_Adj_Parallel_CostaRica.py':
        dict(minmax="params['min__max']", mn="params['min']", mx="params['max']", trans="params['trans']",
             indus="params['indus']", open="params['top_maxcap']"),
    'DominicanRepublic/RD_ENERGY/B1_Base_Scenarios_Adj_Parallel_DominicanRepublic.py': {},
    'Guatemala/GUA_ENERGY/B1_Base_Scenarios_Adj_Parallel_Guatemala.py': {},
    'Honduras/HON_ENERGY/B1_Base_Scenarios_Adj_Parallel_Honduras.py': {},
    'Jamaica/JAM_TRANSPORT/B1_Base_Scenarios_Adj_Parallel.py': {},
}
DEFAULT = dict(minmax="'Min/Max'", mn="'Min'", mx="'Max'", trans="'Transport'", indus="'Industry'",
               open="_TB1['max_capacity_open']")
TAG = 'LAC_RULES_FIX2 rule N4'


def block(lines, ind):
    return ''.join(ind + ln + '\n' if ln else '\n' for ln in lines)


def patch(text, v):
    if TAG in text:
        raise SystemExit('already patched')
    out = text

    def once(anchor, new, before=False):
        nonlocal out
        n = out.count(anchor)
        if n != 1:
            raise SystemExit(f'anchor found {n} times: {anchor[:90]!r}')
        out = out.replace(anchor, (new + anchor) if before else (anchor + new))

    # 1. the last year of the NDC restriction type
    once("_TB1 = LT.stage_values('execution', _TC)\n",
         f"_N4_UNTIL = int( float( LT.controller( 'lts_equals_ndc_until', '1' ) ) )  # {TAG}: last year of the NDC type\n")
    # 2. reset per scenario (main loop of the runner, the one whose body starts with this_set_type_initial)
    anchor2 = "    for s in range( len( scenario_list ) ):\n        #\n        this_set_type_initial = "
    n = out.count(anchor2)
    if n != 1:
        raise SystemExit(f'loop anchor found {n} times')
    out = out.replace(anchor2, "    for s in range( len( scenario_list ) ):\n"
                      f"        _n4_fill = {{}}  # {TAG}: maxima that BLOCK 7 writes for part of the years only\n"
                      "        #\n        this_set_type_initial = ")
    # 3. the restriction type of every year, after the chain of BLOCK 7
    chain_end = (f"if this_param == {v['mx']} and this_sector == {v['indus']}:\n")
    i = out.index(chain_end)
    ind = out[out.rindex('\n', 0, i) + 1:i]
    anchor3 = f"{ind}{chain_end}{ind}    cap_vars = [ 'TotalTechnologyAnnualActivityUpperLimit']\n"
    lines3 = [
        f"# {TAG} (restriction type by period): when the LTS scenario is compiled, its row takes the restriction",
        "# type of the NDC row of the same Tech_Set for every year up to lts_equals_ndc_until and its own type for the",
        "# years after; a technology with no NDC row keeps its own type in every year. A limit that the type of a year",
        "# does not write keeps, in that year, the value it has without this row.",
        "def _n4_cap_vars_of( _n4_rt ):",
        f"    if _n4_rt == {v['minmax']} and this_sector == {v['trans']}:",
        "        return [ 'TotalAnnualMaxCapacity', 'TotalTechnologyAnnualActivityLowerLimit' ]",
        f"    if _n4_rt == {v['minmax']} and this_sector == {v['indus']}:",
        "        return [ 'TotalTechnologyAnnualActivityUpperLimit', 'TotalTechnologyAnnualActivityLowerLimit' ]",
        f"    if _n4_rt == {v['mn']}:",
        "        return [ 'TotalTechnologyAnnualActivityLowerLimit' ]",
        f"    if _n4_rt == {v['mx']} and this_sector == {v['trans']}:",
        "        return [ 'TotalAnnualMaxCapacity' ]",
        f"    if _n4_rt == {v['mx']} and this_sector == {v['indus']}:",
        "        return [ 'TotalTechnologyAnnualActivityUpperLimit' ]",
        "    return []",
        "_n4_types = [ this_param for _n4_y in time_range_vector ]",
        "if scenario_list[s] == LT.scenario('lts') and this_set in adoption_params.get( LT.scenario('ndc'), {} ):",
        "    _n4_ndc_type = adoption_params[ LT.scenario('ndc') ][ this_set ][ 'Restriction_Type' ]",
        "    _n4_types = [ _n4_ndc_type if int( float( _n4_y ) ) <= _N4_UNTIL else this_param for _n4_y in time_range_vector ]",
        "if len( set( _n4_types ) ) > 1:",
        f"    _n4_all = _n4_cap_vars_of( {v['minmax']} ) + _n4_cap_vars_of( {v['mx']} ) + _n4_cap_vars_of( {v['mn']} )",
        "    cap_vars = [ _v for _i, _v in enumerate( _n4_all ) if _v not in _n4_all[ :_i ] and any( _v in _n4_cap_vars_of( _t ) for _t in set( _n4_types ) ) ]",
    ]
    once(anchor3, block(lines3, ind))
    # 4. the years whose type does not write the limit, before the row is written
    a4 = "this_set_range_indices = [ i for i, x in enumerate( stable_scenarios[ scenario_list[ s ] ][ cap_vars[cp] ][ 't' ] ) if x == str( this_set ) ]\n"
    i = out.index(a4)
    ind4 = out[out.rindex('\n', 0, i) + 1:i]
    lines4 = [
        f"# {TAG}: the years whose restriction type does not write this limit keep the value the limit has without",
        "# this row (the earlier row of the technology; else 0 for a lower limit and the no-limit value for a maximum);",
        "# a maximum written for part of the years only is completed by the runner's rule for technologies with no",
        "# maximum, further down",
        "_n4_off = [ cap_vars[cp] not in _n4_cap_vars_of( _n4_t ) for _n4_t in _n4_types ]",
        "if any( _n4_off ):",
        "    _n4_idx = [ i for i, x in enumerate( stable_scenarios[ scenario_list[ s ] ][ cap_vars[cp] ][ 't' ] ) if x == str( this_set ) ]",
        "    for _n4_y in range( len( time_range_vector ) ):",
        "        if _n4_off[ _n4_y ]:",
        "            if len( _n4_idx ) != 0:",
        "                new_value_list_rounded[ _n4_y ] = stable_scenarios[ scenario_list[ s ] ][ cap_vars[cp] ]['value'][ _n4_idx[ _n4_y ] ]",
        "            elif cap_vars[cp] == 'TotalTechnologyAnnualActivityLowerLimit':",
        "                new_value_list_rounded[ _n4_y ] = 0",
        "            else:",
        f"                new_value_list_rounded[ _n4_y ] = {v['open']}",
        "    if len( _n4_idx ) == 0 and cap_vars[cp] == 'TotalAnnualMaxCapacity':",
        "        _n4_fill[ this_set ] = _n4_off",
    ]
    once(ind4 + a4, block(lines4, ind4), before=True)
    # 5. before the runner's rule for technologies with no maximum
    a5 = "        unique_residual_cap_techs = list( set( stable_scenarios[ scenario_list[s] ][ 'ResidualCapacity' ][ 't' ] ) )\n"
    lines5 = [
        f"# {TAG} (end): a maximum that BLOCK 7 wrote for part of the years only is taken out here, so the rule below",
        "# writes the other years as it does for a technology with no maximum; the years of the row are put back after it",
        "_n4_saved = {}",
        "for _n4_tech in _n4_fill:",
        "    _n4_mc = stable_scenarios[ scenario_list[s] ][ 'TotalAnnualMaxCapacity' ]",
        "    _n4_idx = [ i for i, x in enumerate( _n4_mc['t'] ) if x == str( _n4_tech ) ]",
        "    _n4_saved[ _n4_tech ] = ( [ _n4_mc['r'][ i ] for i in _n4_idx ], [ _n4_mc['value'][ i ] for i in _n4_idx ] )",
        "    _n4_keep = [ i not in set( _n4_idx ) for i in range( len( _n4_mc['t'] ) ) ]",
        "    for _n4_k in ( 'r', 't', 'y', 'value' ):",
        "        _n4_mc[ _n4_k ] = [ x for x, k in zip( _n4_mc[ _n4_k ], _n4_keep ) if k ]",
    ]
    once(a5, block(lines5, '        '), before=True)
    # 6. after it
    a6s = [ln for ln in out.split('\n') if ln.startswith('        unique_min_cap_techs = ')]
    if len(a6s) != 1:
        raise SystemExit('min cap anchor')
    a6 = a6s[0] + '\n'
    lines6 = [
        f"# {TAG} (end): the years of the rows taken out above are put back",
        "for _n4_tech in _n4_saved:",
        "    _n4_mc = stable_scenarios[ scenario_list[s] ][ 'TotalAnnualMaxCapacity' ]",
        "    _n4_idx = [ i for i, x in enumerate( _n4_mc['t'] ) if x == str( _n4_tech ) ]",
        "    _n4_r, _n4_v = _n4_saved[ _n4_tech ]",
        "    for _n4_y in range( len( time_range_vector ) ):",
        "        if len( _n4_idx ) == 0:",
        "            _n4_mc['r'].append( _n4_r[ _n4_y ] )",
        "            _n4_mc['t'].append( _n4_tech )",
        "            _n4_mc['y'].append( str( time_range_vector[ _n4_y ] ) )",
        f"            _n4_mc['value'].append( {v['open']} if _n4_fill[ _n4_tech ][ _n4_y ] else _n4_v[ _n4_y ] )",
        "        elif not _n4_fill[ _n4_tech ][ _n4_y ]:",
        "            _n4_mc['value'][ _n4_idx[ _n4_y ] ] = _n4_v[ _n4_y ]",
    ]
    once(a6, block(lines6, '        '), before=True)
    return out


check = '--check' in sys.argv
for rel, over in RUNNERS.items():
    v = dict(DEFAULT, **over)
    p = M.ROOT / rel
    raw = p.read_bytes()
    crlf = b'\r\n' in raw
    text = raw.decode('utf-8').replace('\r\n', '\n')
    new = patch(text, v)
    added = new.count('\n') - text.count('\n')
    if not check:
        data = new.replace('\n', '\r\n') if crlf else new
        p.write_bytes(data.encode('utf-8'))
    print(rel, 'CRLF' if crlf else 'LF', '+', added, 'lines', '(check only)' if check else 'written')
