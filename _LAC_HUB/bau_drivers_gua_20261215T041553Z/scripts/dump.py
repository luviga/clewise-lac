import sys,openpyxl
p,s=sys.argv[1],sys.argv[2]; n=int(sys.argv[3]) if len(sys.argv)>3 else 60; m=int(sys.argv[4]) if len(sys.argv)>4 else 16
wb=openpyxl.load_workbook(p,data_only=True,read_only=True)
if s=='?':
    for w in wb: print(w.title,w.max_row,w.max_column)
else:
    for i,r in enumerate(wb[s].iter_rows(values_only=True)):
        if i>=n: break
        print(i+1,[ (round(x,5) if isinstance(x,float) else x) for x in r[:m]])
