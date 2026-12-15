import sys,openpyxl
p=sys.argv[1]; sheets=sys.argv[2].split(',') if len(sys.argv)>2 and sys.argv[2] else None
mr=int(sys.argv[3]) if len(sys.argv)>3 else 200; mc=int(sys.argv[4]) if len(sys.argv)>4 else 20
wb=openpyxl.load_workbook(p,data_only=True)
for ws in wb.worksheets:
    if sheets and ws.title not in sheets: continue
    print('##',ws.title,ws.dimensions)
    for r in ws.iter_rows(min_row=1,max_row=mr,max_col=mc,values_only=True):
        if any(v is not None for v in r): print('|'.join('' if v is None else (f'{v:.5g}' if isinstance(v,float) else str(v)) for v in r))
