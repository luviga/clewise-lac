import openpyxl,sys
f=sys.argv[1]; sheets=sys.argv[2].split('|') if len(sys.argv)>2 else None
n=int(sys.argv[3]) if len(sys.argv)>3 else 60
wb=openpyxl.load_workbook(f,data_only=True,read_only=True)
for ws in wb:
    if sheets and sheets!=[''] and ws.title not in sheets: print('##',ws.title,ws.max_row,ws.max_column); continue
    print('#####',ws.title,ws.max_row,ws.max_column)
    for i,r in enumerate(ws.iter_rows(values_only=True)):
        if i>=n: break
        print(i+1,[x for x in r[:26]])
