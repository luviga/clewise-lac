"""Steps 2 and 5: patch the A2 compilers and B1 runners of GUA_IPPU and GUA_WASTE (idempotent; a patched file is left).
A2 compiler: the policy tables (a copy of the base tables) go to one folder per activated policy scenario of
B1_Scenario_Config.xlsx (sheet Scenarios, Activated YES and Base not YES) instead of the fixed names NDP, NDPhigh and
NDPlow; a policy folder gets the header-only tables of A2_Output_Params/Default that the compiler never writes.
B1 runner: before printing, every value of a non-base scenario in a year up to history_end_year (stage controller,
read through lac_tables.py) takes the base value of the same key; a key the base scenario lacks takes the parameter
default of B1_Default_Param.xlsx. Each value set is logged to Executables/history_identity_log.csv. The runner also
creates B1_Output_Params/<scenario> for every scenario it prints (it skipped missing folders without a message).
Usage: python -I gua_patch_code.py"""
import sys as _s, os as _o  # noqa: E401
_s.path.insert(0, _o.path.dirname(_o.path.abspath(__file__)))
import machine as M  # noqa: E402

A2_OLD = """list_dicts = list( overall_param_df_dict_ndp.keys() )
for d in range( len( list_dicts ) ):
    df_to_print = overall_param_df_dict_ndp[ list_dicts[d] ]
    df_to_print = df_to_print.replace( { 'Scenario':{ other_setup_params[ 'Main_Scenario' ]:"NDP"} } )
    df_to_print.to_csv( './A2_Output_Params/NDP/' + list_dicts[d] + '.csv', index=False, header=True)
    df_to_print = df_to_print.replace( { 'Scenario':{"NDP":"NDPhigh"} } )
    df_to_print.to_csv( './A2_Output_Params/NDPhigh/' + list_dicts[d] + '.csv', index=False, header=True)
    df_to_print = df_to_print.replace( { 'Scenario':{"NDPhigh":"NDPlow"} } )
    df_to_print.to_csv( './A2_Output_Params/NDPlow/' + list_dicts[d] + '.csv', index=False, header=True)
"""
A2_NEW = """# LAC_SECTORS_GUA: the policy tables go to one folder per policy scenario that B1_Scenario_Config.xlsx activates
# (sheet Scenarios, rows with Activated YES and Base not YES), named by the Reference column the B1 runner reads. A
# policy folder also gets the header-only tables of A2_Output_Params/Default that this compiler never writes.
import os as _os
import shutil as _shutil
_scen_sheet = pd.read_excel( './B1_Scenario_Config.xlsx', sheet_name='Scenarios' )
_policy_scenarios = [ str( r ) for r, a, b in zip( _scen_sheet['Reference'], _scen_sheet['Activated'], _scen_sheet['Base'] )
                      if str( a ).strip().upper() == 'YES' and str( b ).strip().upper() != 'YES' ]
list_dicts = list( overall_param_df_dict_ndp.keys() )
for _scen in _policy_scenarios:
    _os.makedirs( './A2_Output_Params/' + _scen, exist_ok=True )
    for d in range( len( list_dicts ) ):
        df_to_print = overall_param_df_dict_ndp[ list_dicts[d] ].replace( { 'Scenario':{ other_setup_params[ 'Main_Scenario' ]:_scen } } )
        df_to_print.to_csv( './A2_Output_Params/' + _scen + '/' + list_dicts[d] + '.csv', index=False, header=True)
    for _f in _os.listdir( './A2_Output_Params/Default' ):
        if not _os.path.exists( './A2_Output_Params/' + _scen + '/' + _f ):
            _shutil.copy2( './A2_Output_Params/Default/' + _f, './A2_Output_Params/' + _scen + '/' + _f )
"""

B1_ANCHOR = "    print('  finished, now to processing')\n"
B1_NEW = """    #########################################################################################
    ''' HISTORY RULE (LAC_SECTORS_GUA): every value of a non-base scenario in a year up to the last history year equals
    the value of the base scenario for the same parameter and indices, so that history is the same in every scenario.
    The scenario rows above round what they write to 4 decimals, so a policy row cannot reproduce an unrounded base
    value; this rule removes that residue. A key the base scenario lacks takes the parameter default of
    B1_Default_Param.xlsx (the value the base scenario holds without the row). The last history year is
    history_end_year of config/scenarios/rules/stage_controller.csv, read through lac_tables.py at the repository root
    (the value the check suite uses). Every value set is logged to Executables/history_identity_log.csv. '''
    sys.path.insert( 0, os.path.abspath( os.path.join( os.path.dirname( os.path.abspath( __file__ ) ), '..', '..' ) ) )
    import lac_tables as LT
    history_end_year = int( LT.controller( 'history_end_year' ) )
    _history_log = [ [ 'scenario', 'parameter', 'key', 'year', 'before', 'after', 'source' ] ]
    for this_scen in stable_scenarios.keys():
        if this_scen == ref_scenario:
            continue
        for this_param in stable_scenarios[ this_scen ].keys():
            pol_dict = stable_scenarios[ this_scen ][ this_param ]
            if 'y' not in pol_dict:
                continue
            base_dict = stable_scenarios[ ref_scenario ].get( this_param, { 'value': [] } )
            idx_names = [ k for k in pol_dict.keys() if k != 'value' ]
            base_map = {}
            if all( len( base_dict.get( k, [] ) ) == len( base_dict[ 'value' ] ) for k in idx_names ):
                for i in range( len( base_dict[ 'value' ] ) ):
                    base_map[ tuple( str( base_dict[ k ][ i ] ) for k in idx_names ) ] = base_dict[ 'value' ][ i ]
            default = None
            if this_param in list_param_default_value_params:
                default = list_param_default_value_value[ list_param_default_value_params.index( this_param ) ]
            for i in range( len( pol_dict[ 'value' ] ) ):
                try:
                    this_year = int( float( pol_dict[ 'y' ][ i ] ) )
                except ( ValueError, IndexError ):
                    continue
                if this_year > history_end_year:
                    continue
                this_key = tuple( str( pol_dict[ k ][ i ] ) for k in idx_names )
                before = pol_dict[ 'value' ][ i ]
                if this_key in base_map:
                    after, source = base_map[ this_key ], 'base value'
                elif default is not None:
                    after, source = default, 'parameter default'
                else:
                    continue
                try:
                    changed = float( before ) != float( after )
                except ( TypeError, ValueError ):
                    changed = str( before ) != str( after )
                if changed:
                    pol_dict[ 'value' ][ i ] = after
                    _history_log.append( [ this_scen, this_param, ';'.join( k + '=' + v for k, v in zip( idx_names, this_key ) if k != 'y' ),
                                           this_year, before, after, source ] )
    os.makedirs( './Executables', exist_ok=True )
    with open( './Executables/history_identity_log.csv', 'w', newline='' ) as _fh:
        csv.writer( _fh ).writerows( _history_log )
    for this_scen in stable_scenarios.keys():
        os.makedirs( './B1_Output_Params/' + str( this_scen ), exist_ok=True )

"""


def patch(path, old, new, marker, anchor=False):
    t = path.read_bytes().decode('utf-8')
    if marker in t:
        print(path.name, 'already patched')
        return
    eol = '\r\n' if '\r\n' in t else '\n'   # keep the file's own line ends
    old, new = old.replace('\n', eol), new.replace('\n', eol)
    if t.count(old) != 1:
        raise SystemExit(f'{path}: anchor found {t.count(old)} times')
    t = t.replace(old, (new + old) if anchor else new)
    path.write_bytes(t.encode('utf-8'))
    print(path.name, 'patched')


for m, (rel, a2, b1) in M.B1_MODELS.items():
    d = M.ROOT / rel
    patch(d / a2, A2_OLD, A2_NEW, 'LAC_SECTORS_GUA: the policy tables')
    patch(d / b1, B1_ANCHOR, B1_NEW, 'HISTORY RULE (LAC_SECTORS_GUA)', anchor=True)
