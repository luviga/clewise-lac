"""Wood per household from printed tables only.
A. Guatemala, INAB/IARNA/FAO 2012: Tabla 2 (m3 per person a year), Tabla 9 (t dry by department), density 0.563586594 t/m3 (p.26),
   persons per household 4.55 urban and 5.50 rural (Tabla 1), 1,992,430 wood-using households (p.42).
B. Guatemala and Honduras, Pachauri et al. 2018 Table 4."""
import csv, pathlib
J = pathlib.Path(__file__).resolve().parents[1]
D = 0.563586594
u = {"Guatemala":(.7,2.2,178755.84,322487.41),"El Progreso":(.6,2.7,12036.37,129482.59),"Sacatepequez":(1.1,3.1,96410.34,61477.04),
"Chimaltenango":(1.1,3.6,145029.84,574358.85),"Escuintla":(.9,3,76336.05,501063.40),"Santa Rosa":(1.4,2.6,51017.22,305320.86),
"Solola":(1.4,3.9,136189.65,454485.49),"Totonicapan":(1.5,3.5,126482.47,577693.50),"Quetzaltenango":(1.1,4.4,159069.14,787618.43),
"Suchitepequez":(1.1,3.6,94786.02,556626.30),"Retalhuleu":(1,3.7,36121.28,379600.30),"San Marcos":(1.3,4.2,112078.60,1765477.60),
"Huehuetenango":(2.3,4.6,233768.20,2196120.30),"Quiche":(2.3,3.5,258255.12,1343047.41),"Baja Verapaz":(.9,3.4,26555.07,362524.10),
"Alta Verapaz":(.8,2,72781.16,934889.50),"Peten":(1.9,2.4,138389.47,560911.04),"Izabal":(.4,2.1,11558.40,292447.00),
"Zacapa":(.6,2.3,16571.37,156117.47),"Chiquimula":(.7,2.6,13969.07,374984.46),"Jalapa":(1.4,2.5,54393.85,294576.08),"Jutiapa":(.8,2.4,33771.05,402598.86)}
U = sum(v[2] for v in u.values()); R = sum(v[3] for v in u.values())
hu = sum(v[2]/(v[0]*D*4.55) for v in u.values()); hr = sum(v[3]/(v[1]*D*5.50) for v in u.values())
out = [["block","item","value","unit","note"]]
def add(*a): out.append(list(a)); print(*a)
add("A","sum of departments, urban",round(U,2),"t dry","printed total 2,084,325.59")
add("A","sum of departments, rural",round(R,2),"t dry","printed total 13,333,907.99")
add("A","implied households, urban",round(hu),"households","demand / (m3 per person x density x persons per household)")
add("A","implied households, rural",round(hr),"households","same")
add("A","implied households, total",round(hu+hr),"households","printed 1,992,430")
add("A","national average",round(15418233.58/1992430,3),"t dry per wood-using household a year","15,418,233.58 / 1,992,430")
add("A","national average, energy",round(15418233.58/1992430*2.594,2),"BEP per wood-using household a year","x 2.594 BEP per t dry (footnote 17)")
add("A","urban average",round(U/hu,3),"t dry per wood-using household a year","urban demand / implied urban households")
add("A","rural average",round(R/hr,3),"t dry per wood-using household a year","rural demand / implied rural households")
# B: income group: persons per household, population share %, purchasers MJ/person/day, purchasers %, collectors MJ/person/day, collectors %
T = {
"Guatemala rural 2006": [(6.4,26,37.5,32,37.3,68),(5.7,34,38.2,43,44.3,55),(4.8,40,35.7,46,43.6,40)],
"Guatemala urban 2006": [(5.9,4,28.9,53,38.5,41),(5.2,16,31.0,56,36.3,24),(4.2,80,26.5,27,35.1,8)],
"Honduras rural 2011": [(6.6,40,50.1,41,43.6,53),(4.7,43,55.3,44,66.0,37),(3.3,17,58.1,33,75.2,16)],
"Honduras urban 2011": [(6.2,23,43.1,51,49.8,22),(4.6,48,52.6,34,54.6,16),(3.3,28,82.8,29,73.0,7)]}
GJ_BOE = 1000/172.22   # GJ per boe, OLADE factor printed in Vallejo and Caicedo 2020 p.412
add("B","GJ per boe",round(GJ_BOE,4),"GJ/boe","172.22 boe per TJ")
add("A","national average, energy in GJ",round(15418233.58/1992430*2.594*GJ_BOE,1),"GJ per wood-using household a year","")
add("A","urban average, energy in GJ",round(U/hu*2.594*GJ_BOE,1),"GJ per wood-using household a year","")
add("A","rural average, energy in GJ",round(R/hr*2.594*GJ_BOE,1),"GJ per wood-using household a year","")
for k, g in T.items():
    E = H = P = 0; per = []
    for hh, pop, pm, ps, cm, cs in g:
        w = pop*(ps+cs); e = pop*(ps*pm+cs*cm)
        E += e; P += w; H += w/hh; per.append(round(e/w*hh*365/1000,1))
    add("B",k+", income groups 0-2, 2-5, >5",str(per),"GJ per wood-using household a year","user-weighted")
    add("B",k+", average",round(E/H*365/1000,1),"GJ per wood-using household a year","households as weights")
    add("B",k+", average per person",round(E/P,1),"MJ per wood-using person a day","persons as weights")
add("C","Ecuador 3,532 kg in GJ",round(3.532*2.59*GJ_BOE,1),"GJ per wood-using household a year","2.59 boe/t")
for n,m in (("4 to 6 persons",5.12),("7 to 9 persons",10.87)): add("C","Ecuador "+n,round(m*3532/6.48),"kg per household a year",f"{m} m3 x 3,532/6.48")
for n,t_ in (("traditional",2.689),("improved stove",1.476),("dry forest zone, traditional",3.212)): add("C","Dominican Republic, "+n,round(t_*2.59*GJ_BOE,1),"GJ per household a year",f"{t_} t x 2.59 boe/t")
for n,t_ in (("0.4",.4),("0.5",.5),("0.74",.74)): add("C",f"UNFCCC {n} t per person a year",round(t_*2.59*GJ_BOE,2),"GJ per person a year","2.59 boe/t")
with open(J/"firewood_calc.csv","w",newline="",encoding="utf-8") as f: csv.writer(f,lineterminator="\n").writerows(out)
