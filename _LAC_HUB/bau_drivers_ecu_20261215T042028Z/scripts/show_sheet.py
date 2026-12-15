"""Print rows of one sheet: file sheet [maxrow] [maxchar]."""
import sys, openpyxl
wb = openpyxl.load_workbook(sys.argv[1], read_only=True, data_only=True)
m = int(sys.argv[3]) if len(sys.argv) > 3 else 80; c = int(sys.argv[4]) if len(sys.argv) > 4 else 28
for s in sys.argv[2].split(','):
    print('== ', sys.argv[1], s)
    for i, r in enumerate(wb[s].iter_rows(values_only=True, max_row=m), 1):
        v = [str(x).replace('\n', ' ')[:c] for x in r if x is not None]
        if v: print(i, '|'.join(v))
