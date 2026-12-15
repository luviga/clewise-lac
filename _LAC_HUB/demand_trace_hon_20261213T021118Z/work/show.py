import sys, pandas as pd
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
pd.set_option('display.width',320,'display.max_columns',30,'display.max_rows',200)
d=pd.read_csv(sys.argv[1])
for p,g in d.groupby('pdf_page'):
    t=g.pivot_table(index='row',columns='column',values='value',aggfunc='first',sort=False)
    print(t.to_string())
