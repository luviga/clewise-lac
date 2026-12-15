"""List every workbook sheet of the Ecuador energy model whose cells name GDP or PIB, with the first cells found."""
import sys, os, re, openpyxl, warnings
warnings.filterwarnings('ignore'); M = sys.argv[1]
for root, _, fs in os.walk(M):
    for f in sorted(fs):
        if not f.endswith('.xlsx') or f.startswith('~'): continue
        try: wb = openpyxl.load_workbook(os.path.join(root, f), read_only=True, data_only=True)
        except Exception as e: print('cannot read', f, e); continue
        for s in wb.sheetnames:
            hit = []
            if re.search(r'GDP|PIB|lasticit', s): hit.append('sheet name')
            for i, r in enumerate(wb[s].iter_rows(values_only=True, max_row=3000), 1):
                for x in r:
                    if isinstance(x, str) and re.search(r'\bGDP|Variation_GDP|\bPIB\b|lasticit|lasticid', x): hit.append(f'r{i}:{x[:50]}')
                if len(hit) > 5: break
            if hit: print(os.path.relpath(os.path.join(root, f), M), '|', s, '|', hit[:5])
