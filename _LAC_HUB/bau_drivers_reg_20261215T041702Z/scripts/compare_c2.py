"""Growth factor of passenger and freight demand 2025 to 2050 with each model's typed elasticities and GDP, beside the
sourced elasticity with the same GDP. With demand per capita = GDP per capita ^ e, the elasticity to total GDP lies between
1 (all growth is population) and e (no population growth); both ends are shown. Reads the model files, changes nothing."""
import glob, openpyxl, pathlib
R = pathlib.Path(__file__).resolve().parents[3]
M = {"GUA":"areas/Guatemala/GUA_ENERGY","HON":"areas/Honduras/HON_ENERGY","DR":"areas/DominicanRepublic/RD_ENERGY","CR":"areas/CostaRica/CR_ENERGY","JAM transport":"areas/Jamaica/JAM_TRANSPORT"}
for k, p in M.items():
    f = [x for x in (R/p).rglob("A-Xtra_Projections.xlsx") if "reference" not in str(x)][0]
    rows = list(openpyxl.load_workbook(f, data_only=True)["Projections"].iter_rows(values_only=True))[1:]
    d = {r[0]: r for r in rows if isinstance(r[0], int)}
    for n, c in (("passenger", 2), ("freight", 3)):
        ys = range(2026, 2051); empty = [y for y in ys if d[y][c] is None]
        line = f"{k:14s}{n:10s} e2025 {d[2025][c]} e2050 {d[2050][c]} "
        if empty: print(line, "empty years", empty); continue
        m = lo = hi = 1
        for y in ys:
            g = d[y][1]/100; m *= 1+d[y][c]*g; lo *= 1+g; hi *= 1+1.07*g
        print(line, f"model x{m:.2f}  sourced x{lo:.2f} to x{hi:.2f}  mean e {sum(d[y][c] for y in ys)/25:.2f}")
