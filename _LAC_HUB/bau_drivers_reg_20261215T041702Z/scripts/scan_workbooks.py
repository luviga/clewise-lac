"""Leads only: find the shared occupancy and load values in the model workbooks, with neighbouring text and comments."""
import sys, pathlib, openpyxl, zipfile
sys.stdout.reconfigure(encoding="utf-8")
root = pathlib.Path(__file__).resolve().parents[3]
targets = [4.6365, 11.16, 1.86, 14.3]
kw = ("ocupa","occupan","load factor","factor de carga","pasajeros por","elasticid","km/a","recorrido")
for f in sorted((root/"areas").rglob("*.xlsx")):
    if f.stat().st_size > 30e6: continue
    try: wb = openpyxl.load_workbook(f, data_only=True)
    except Exception as e: print("ERR", f.name, e); continue
    for ws in wb:
        n = 0; txt = 0
        for row in ws.iter_rows():
            for c in row:
                v = c.value
                if c.comment and txt < 8:
                    print("COMMENT", f.relative_to(root), ws.title, c.coordinate, c.comment.text[:200].replace("\n"," ")); txt += 1
                if isinstance(v,(int,float)) and any(abs(v-t) < 5e-4 for t in targets[:2]) and n < 2:
                    print("VAL", f.relative_to(root), ws.title, c.coordinate, v, [str(x.value)[:60] for x in row if isinstance(x.value,str)][:8]); n += 1
                if isinstance(v,str) and txt < 8 and any(k in v.lower() for k in kw):
                    print("TXT", f.relative_to(root), ws.title, c.coordinate, v[:220].replace("\n"," ")); txt += 1
