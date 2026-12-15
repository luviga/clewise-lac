"""Writes parameters.csv, candidates.csv, sources.csv, manual_downloads.csv and page_check.csv.
Every citation carries the PDF page and the strings that must stand on it; page_check.csv records the result.
Run: python build_tables.py (needs the documents in downloads/)"""
import csv, html, pathlib, re, sys
import pymupdf
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from source_list import S, MANUAL, NO, IO, LI
sys.stdout.reconfigure(encoding="utf-8")
J = pathlib.Path(__file__).resolve().parents[1]; DL = J / "downloads"
NS, NY = "no source", "not yet sourced"

_docs, checks, used = {}, [], {}
IMG = {("NKIRIKI2022", 5)}          # Table 1 is a picture in the PDF: read on the rendered page
def norm(t): return re.sub(r"[\s ]+", "", t).replace("−", "-").replace("–", "-").replace("*", "").lower()
def text(sid, pg):
    f = DL / S[sid][5]
    if f.suffix == ".html":
        t = re.sub(r"<script.*?</script>|<style.*?</style>", "", f.read_text(encoding="utf-8", errors="ignore"), flags=re.S)
        return html.unescape(re.sub(r"<[^>]+>", " ", t))
    if sid not in _docs: _docs[sid] = pymupdf.open(f)
    p = _docs[sid][pg - 1]
    return p.get_text() + p.get_text(sort=True)
def cite(table, what, cites):
    lab = []
    for sid, pg, label, must in cites:
        used.setdefault(sid, set()).add(label)
        if (sid, pg) in IMG: ok, miss = "read on the rendered page", ""
        else:
            t = norm(text(sid, pg)); m = [x for x in must if norm(x) not in t]
            ok, miss = ("yes" if not m else "NO"), " | ".join(m)
        checks.append([table, what, sid, pg, label, " | ".join(must), ok, miss]); lab.append(f"{sid}: {label}")
    return "; ".join(dict.fromkeys(c[0] for c in cites)), "; ".join(lab)

P, C = [], []
def par(country, sector, name, period, c, lo, hi, unit, cls, cites, printed, definition, reason, assume=""):
    sid, pg = cite("parameters", f"{country} {sector} {name}", cites)
    P.append([country, sector, name, period, c, lo, hi, unit, cls, sid, pg, printed, definition, reason, assume])
def cand(step, name, value, unit, sample, what, method, cls, cites, printed, chosen, note):
    sid, pg = cite("candidates", f"{step} {name}", cites) if cites else ("", "")
    C.append([step, name, value, unit, sample, what, method, cls, sid, pg, printed, chosen, note])

T = "2025 to 2050"
FORM = "Applied as D(y) = D(y-1) x [P(y)/P(y-1)] x {[Y(y)/P(y)] / [Y(y-1)/P(y-1)]}^e, with D demand, P population and Y real GDP"

# ---------------------------------------------------------------- C1
par("LAC", "non-residential fuel (industry, commerce and services, agriculture; not road transport)", "income elasticity of fuel use per capita", T, 0.910, 0.69, 1.001, "percent per percent", IO,
 [("BALZA2024", 37, "printed p.34, Table A3, Panel B, column 1 (central)", ["0.910", "Table A3"]), ("BURKE2016", 24, "printed p.22, Table 7, Latin America and Caribbean, total excluding primary solid biofuels (low)", ["0.69", "Latin America"]), ("IZQUIERDO2026", 9, "p.9, Table 5, GDP per capita (high)", ["1.001", "0.274"])],
 "central 0.910*** (0.143); low 0.69***; high 1.001 (0.274)",
 FORM + ". Central: long-run elasticity of total final consumption per capita to GDP per capita, panel of Latin American and Caribbean countries, 1971 to 2019 (all six countries are in the sample, Table A2). It covers all final uses together and is used here for a part of them. Low: a 10-year response.",
 "It is the only long-run estimate per capita for a panel that contains all six countries, and it stands in a numbered table of a public note built on World Bank and IEA series.")
par("LAC", "electricity", "income elasticity of electricity use per capita", T, 1.084, 0.81, 1.303, "percent per percent", IO,
 [("BALZA2024", 39, "printed p.36, Table A5, Panel B, column 1 (central and standard error)", ["1.084", "(0.219)"]), ("BURKE2016", 24, "printed p.22, Table 7, Latin America and Caribbean, electricity total (low)", ["0.81"])],
 "central 1.084*** (0.219); low 0.81***; the high value is 1.084 plus the printed standard error 0.219",
 FORM + ". Central: long-run elasticity of electricity consumption per capita to GDP per capita, same panel. For years after the official electricity plan ends, or where no plan exists.",
 "It comes from the same note, panel and method as the fuel value, so one sentence explains both.")
# ---------------------------------------------------------------- C2
par("LAC", "transport, passenger", "elasticity of passenger-km per capita to GDP per capita", T, 1.07, 0.68, 1.12, "percent per percent", LI,
 [("YEH2022", 3, "printed p.2, text above Figure 1 (central)", ["1.07%increaseinonroadPDT"]), ("NKIRIKI2022", 5, "printed p.4, Table 1(a), Model 2 (low) and upper 95 percent bound of Model 1 (high)", ["0.68", "1.06 (1.00-1.12)"])],
 "central 'a 1% increase in GDP is associated with a 1.07% increase in onroad PDT'; low 0.68*** (0.64-0.72); high upper bound of 1.06*** (1.00-1.12)",
 FORM + ". Central: slope of road passenger distance per person on GDP per capita, all countries with data, 1980 to 2018, no other variables. An association across countries, not a causal estimate.",
 "It is estimated in the same per-capita form in which it is applied, for road passenger distance, and a separate regression on International Transport Forum data gives 1.06.")
par("LAC", "transport, freight", "elasticity of road tonne-km per capita to GDP per capita", T, 1.07, 0.66, 1.28, "percent per percent", IO,
 [("IEATRUCK2017", 24, "printed p.23, text above Figure 7 (central)", ["(1.07)"]), ("NKIRIKI2022", 5, "printed p.4, Table 1(b), Model 1 (low)", ["0.66 (0.61-0.71)"]), ("WBFREIGHT1992", 17, "printed p.8, text and Table 2, developed plus developing sample (high)", ["(1.28)", "1.28131"])],
 "central 'slightly above unity (1.07)'; low 0.66*** (0.61-0.71); high 1.28",
 FORM + ". Central: long-run elasticity of road freight by medium and heavy trucks, countries and regions, 1971 to 2014. Low: all land freight. High: total tonne-km against total GDP in a cross-section published in 1992.",
 "The IEA prints it for road tonne-km per capita against GDP per capita, the same form in which it is applied, with developing countries in the data.")
# ---------------------------------------------------------------- C3
B = "GJ from dry tonnes with 2.594 boe per t (INAB2012 printed p.41) and 172.22 boe per TJ (VALLEJO2020 printed p.412)"
fac = ("VALLEJO2020", 8, "printed p.412, 2.59 boe per t and 172.22 boe per TJ (conversion)", ["2.59boe", "172.22boe/TJ"])
U = "GJ per household a year"
par("GUA", "residential", "wood use per household that uses wood, national", "2010", 116.6, 79.4, 151.8, U, NO,
 [("INAB2012", 42, "printed p.41, text and footnote 17 (wood and energy factor)", ["15,418,233.58", "2,594"]), ("INAB2012", 43, "printed p.42, text (households)", ["1,992,430"]), ("PACHAURI2018", 6, "p.6, Table 4, rural Guatemala (low)", ["37.5", "44.3"]), fac],
 "15,418,233.58 t en base seca; 1,992,430 hogares (69,6%); 2,594 Bep por tonelada métrica de madera seca",
 "Dry wood used by households divided by the households that use wood for cooking, heating and hot water: 7.738 t dry, 20.07 boe. Low: rural wood users in the living conditions survey of 2006. High: the rural average of the same national study. " + B,
 "It is the only national official study read that prints both the wood and the number of households, so the ratio can be rebuilt from two printed numbers.")
par("GUA", "residential", "wood use per household that uses wood, urban", "2010", 46.9, 43.6, 71.3, U, NO,
 [("INAB2012", 26, "printed p.25, Tabla 2 (m3 per person)", ["Tabla 2", "Huehuetenango"]), ("INAB2012", 25, "printed p.24, Tabla 1 (persons per household)", ["4.55", "5.50"]), ("INAB2012", 27, "printed p.26 (density)", ["0.563586594"]), ("INAB2012", 43, "printed p.42, Tabla 9 (wood by department)", ["2,084,325.59"]), ("PACHAURI2018", 6, "p.6, Table 4, urban Guatemala (low and high)", ["26.5", "38.5"]), fac],
 "2,084,325.59 t; 0.4 to 2.3 m3 per person by department; 4.55 persons per household; 0.563586594 T/m3",
 "Urban wood divided by the urban households implied by the study's own table: 3.115 t dry. The same steps give 1,992,525 households in all, against 1,992,430 printed. Low and high: lowest and highest income group of Pachauri Table 4. " + B,
 "It uses only printed inputs of the national study and reproduces its printed number of households.")
par("GUA", "residential", "wood use per household that uses wood, rural", "2010", 151.8, 79.4, 214.8, U, NO,
 [("INAB2012", 26, "printed p.25, Tabla 2 (m3 per person; high: Huehuetenango 4.6)", ["Huehuetenango", "4.6"]), ("INAB2012", 25, "printed p.24, Tabla 1 (persons per household)", ["5.50"]), ("INAB2012", 27, "printed p.26 (density)", ["0.563586594"]), ("INAB2012", 43, "printed p.42, Tabla 9 (wood by department)", ["13,333,907.99"]), ("PACHAURI2018", 6, "p.6, Table 4, rural Guatemala (low)", ["37.5", "44.3"]), fac],
 "13,333,907.99 t; 2 to 4.6 m3 per person by department; 5.50 persons per household; 0.563586594 T/m3",
 "Rural wood divided by the implied rural households: 10.075 t dry. Low: the living conditions survey of 2006, about half. High: the department with the highest printed use, an outer bound. " + B,
 "It uses only printed inputs of the national study and reproduces its printed number of households.")
par("HON", "residential", "wood use per household that uses wood, rural", "2011", 102.1, 76.7, 111.9, U, LI,
 [("PACHAURI2018", 6, "p.6, Table 4, rural Honduras 2011", ["50.1", "66.0", "75.2"])],
 "MJ/cap/day, purchasers 50.1, 55.3, 58.1; collectors 43.6, 66.0, 75.2; household size 6.6, 4.7, 3.3",
 "Wood energy per user a day times persons per household times 365, averaged over three income groups with their population and user shares; based on the national firewood survey of 2011. Low and high: lowest and highest income group.",
 "It is the only document read that prints wood use per user for Honduras from the national survey, by area and income group.")
par("HON", "residential", "wood use per household that uses wood, urban", "2011", 94.8, 89.4, 102.1, U, LI,
 [("PACHAURI2018", 6, "p.6, Table 4, urban Honduras 2011", ["43.1", "52.6", "82.8"])],
 "MJ/cap/day, purchasers 43.1, 52.6, 82.8; collectors 49.8, 54.6, 73.0; household size 6.2, 4.6, 3.3",
 "As the rural value, for urban households.", "Same table and same steps as the rural value.")
par("DR", "residential", "wood use per household that uses wood", "2013", 40.4, 22.2, 48.3, U, LI,
 [("MAY2013", 1, "printed p.29, abstract (central and low)", ["2.689", "1.476"]), ("MAY2013", 8, "printed p.36, text (high, dry forest zone)", ["3.212toneladas"]), fac],
 "2.689 toneladas (traditional); 1.476 toneladas (improved stove); 3.212 toneladas (dry forest zone, traditional)",
 "Wood weighed for some days in 16 rural houses of Elías Piña before and after a new stove; moisture not stated; a small sample of one province. GJ with 2.59 boe per t and 172.22 boe per TJ.",
 "It is the only measured value for the country among the documents read.")
par("ECU", "residential", "wood use per household that uses wood", "2018", 53.1, 42.0, 89.1, U, LI,
 [("VALLEJO2020", 14, "printed p.418, text (central)", ["3,532kgperhouseholdperyear"]), ("VALLEJO2020", 13, "printed p.417, Table 2 (5.12 m3 low, 10.87 m3 high, 6.48 m3 mean)", ["5.12", "10.87", "6.48"]), fac],
 "3,532 kg per household per year; 5.12, 6.48 and 10.87 m3/household",
 "National average over 232,640 households that cook with wood or charcoal. Low: households of 4 to 6 persons (2,791 kg). High: households of 7 to 9 persons (5,925 kg). GJ with 2.59 boe per t and 172.22 boe per TJ.",
 "It is a national average per wood-using household in a peer-reviewed paper that also prints the number of households of the statistics institute.")
par("LAC", "residential", "wood use per person in households that use wood (for Jamaica and Costa Rica)", "default", 7.52, 6.02, 11.13, "GJ per person a year", IO,
 [("A64NOTE", 26, "p.26, paragraph 16 (central)", ["0.5tonnes/capita/year"]), ("TOOL33", 7, "p.7, paragraph 15 (low)", ["0.4tonnes/person/year"]), ("A64NOTE", 25, "p.25, paragraph 16 (high)", ["0.74tonnes/capita/year"]), fac],
 "0.5 tonnes/capita/year; 0.4 tonnes/person/year (wet basis); 0.74 tonnes/capita/year",
 "World default of the United Nations mechanisms; the high value is the mean of more than 100 projects and the low value comes from a draft version. Multiply by the persons per household of the country. GJ with 2.59 boe per t and 172.22 boe per TJ.",
 "It is a published world default that any reader can find, used only where no document read gives a value for the country.",
 "People in households that cook with wood use 0.5 t a year each, the United Nations default, because this is the default the United Nations sets for countries without their own measurement; measured use in the Dominican Republic is 0.586 t per person.")
# ---------------------------------------------------------------- C4 distance
def km(cls_, c, lo, hi, v21, row, check, extra=()):
    par("LAC", "transport, " + cls_, "km per vehicle a year (fallback)", "2018", c, lo, hi, "km a year", NO,
     [("RITEVE2018", 42, f"p.42, average kilometres, {row}", [str(c)]), ("RITEVE2021", 19, f"p.19, yearly kilometres, {row} ({'low' if lo else 'high'})", [v21])] + list(extra),
     f"{c} (2018); {v21} (2021)", "Average distance in the last year of the vehicles that went through the mandatory inspection in Costa Rica. The other end of the range is the yearbook of 2021. A value of Costa Rica, not of the region.",
     "No international official source read prints a distance for this class in Latin America, and this table is public, yearly and measured.",
     f"Vehicles of this class run {c:,} km a year, the average measured by the mandatory inspection in Costa Rica, because odometer readings from a country of the region are the closest measured evidence of use; {check}")
km("cars, jeeps and pick-ups in private use", 14773, 12095, "", "12.095", "Automóviles", "the Costa Rican transport survey of 2013 gives a higher value, 416.8 km a week by odometer.", [("SEPSE2013", 35, "p.35, Cuadro 10, automóvil (check)", ["416,8"])])
km("motorcycles", 7327, "", 7413, "7.413", "Motocicletas", "the Costa Rican transport survey of 2013 gives a higher value, 502.9 km a week by odometer.", [("SEPSE2013", 35, "p.35, Cuadro 10, motos (check)", ["502,9"])])
km("taxis", 48704, 46880, "", "46.880", "Taxis", "the Costa Rican transport survey of 2013 gives a higher value, 1,289 km a week by odometer.", [("SEPSE2013", 35, "p.35, Cuadro 10, taxis (check)", ["1289,0"])])
km("public buses", 65460, 58999, "", "58.999", "Transporte público de ruta", "the World Bank prints 60,000 to 90,000 km a year for urban buses in developing countries.", [("WBEV2026", 21, "printed p.5 (check)", ["60,000-90,000km/year"])])
km("tourism buses", 45876, 32843, "", "32.843", "Transporte de turismo", "the World Bank prints 60,000 to 90,000 km a year for urban buses, which run more.", [("WBEV2026", 21, "printed p.5 (check)", ["60,000-90,000km/year"])])
par("LAC", "transport, minibuses", "km per vehicle a year (fallback)", "2013", 37097, 25847, 62993, "km a year", NO,
 [("SEPSE2013", 35, "p.35, Cuadro 10, microbús transporte público (central)", ["713,4"]), ("RITEVE2018", 42, "p.42, transporte de estudiantes (low)", ["25847"]), ("SEPSE2013", 31, "p.31, Cuadro 8, declared distance (high)", ["1211,41"])],
 "713,4 km per week by odometer; 1211,41 km per week declared; 25847 km a year (student transport)",
 "Weekly distance of public minibuses in Costa Rica times 52. Low: inspection average of student transport. High: distance declared by drivers times 52.",
 "It is the only distance printed for the minibus class itself, and it is the odometer figure, not the driver's statement.",
 "Public minibuses run 713.4 km a week all year, as measured in Costa Rica in 2013, because an odometer survey of this class in a country of the region is the closest measured evidence; the result lies between the inspection averages of student transport (25,847 km) and tourism buses (45,876 km).")
for cl, c, lo, hi, d in (("light trucks (up to 3.5 t)", 11000, "", "", "Camión liviano"), ("medium trucks", 30000, "", "", "Camión mediano"), ("heavy trucks", 51000, 40000, 60000, "Camión pesado")):
    par("LAC", "transport, " + cl, "km per vehicle a year (fallback)", "2015", c, lo, hi, "km a year", IO,
     [("BIDTAC2020", 80, "printed p.77, Tabla 14, América Latina", ["América Latina 11 30 51"])] + ([("BIDTAC2020", 71, "printed p.68, Central America (low and high)", ["40.000 y 60.000"])] if lo else []),
     f"{c // 1000} (miles de km, {d}, América Latina)" + ("; entre 40.000 y 60.000 kilómetros (Central America)" if lo else ""),
     "Average over the life of the truck, Latin America without Mexico, from the IEA Mobility Model, printed by the Inter-American Development Bank." + (" Low and high: surveys of operators in Central America, 2016." if lo else " No range is printed."),
     "It is the only table read that prints a Latin American average by truck size.")
# ---------------------------------------------------------------- C4 occupancy
par("LAC", "transport, cars, jeeps and pick-ups", "occupancy (fallback)", "default", 2, 1.2, 2, "persons per vehicle, driver included", IO,
 [("GEFTEEMP", 60, "printed p.54, Average Occupancy, Latin America, car (central)", ["Latin America", "26.47"]), ("TOOL18", 16, "p.16, Table 4, car", ["Car", "Person (including the driver)"]), ("UNDPLAC", 29, "printed p.11, Bogotá (low)", ["1.2peoplepervehicletrip"])],
 "2 (Latin America, UITP-MCD and others); 2 Person (including the driver); 1.2 people per vehicle trip",
 "Average persons in a car. Occupancy changes passenger-km but not road fuel, which is fleet times km times fuel per km.",
 "Two international manuals print the same number, one of them for Latin America.")
par("LAC", "transport, motorcycles", "occupancy (fallback)", "default", 1.5, 1.1, 2, "persons per vehicle, driver included", IO,
 [("TOOL18", 16, "p.16, Table 4, motorcycle (central)", ["Motorcycle", "1.5"]), ("SEPSE2013", 25, "p.25, Cuadro 4, motos (low)", ["MOTOS", "1,1"]), ("GEFTEEMP", 60, "printed p.54, Latin America, two wheeler (high)", ["Latin America"])],
 "1.5 Person (including the driver); 1,1; 2", "World default. Low: Costa Rica survey of 2013. High: Latin America in the manual of the Global Environment Facility.",
 "It is a United Nations default and lies between the Costa Rican survey and the regional value of 2, which would mean that every motorcycle always carries a passenger.")
par("LAC", "transport, taxis", "occupancy (fallback)", "default", 1.1, "", "", "passengers per vehicle, driver not counted", IO,
 [("TOOL18", 16, "p.16, Table 4, taxi", ["Taxi", "1.1", "Person (excluding the driver)"])], "1.1 Person (excluding the driver)", "World default. No range is printed.",
 "It is the only value read that counts passengers without the driver, which is what a taxi transports.")
par("LAC", "transport, public buses", "occupancy (fallback)", "default", 26.47, "", "", "persons per vehicle", IO,
 [("GEFTEEMP", 60, "printed p.54, Average Occupancy, Latin America, public transport", ["Latin America", "26.47"])], "26.47 (Latin America, public transport)", "Average of public transport in Latin American cities of the UITP database. No range is printed.",
 "It is the only bus occupancy read that is printed for Latin America.")
par("LAC", "transport, minibuses", "occupancy (fallback)", "default", 6.9, "", "", "persons per vehicle", IO,
 [("TOOL18", 16, "p.16, Table 4, bus, world", ["40%", "Total capacity"]), ("SEPSE2013", 25, "p.25, Cuadro 4, seats of a public minibus", ["17,2"])], "40% of total capacity; 17,2 plazas", "United Nations default share of capacity for buses times the average seats of a public minibus in Costa Rica: 0.40 x 17.2.",
 "It applies the published bus default to a printed number of seats, so both factors stand on a public page.",
 "Public minibuses carry 40 percent of their 17.2 seats on average, 6.9 persons, because this is the share the United Nations sets as the default for buses; a full-size bus in Latin American cities carries 26.47 persons, which is in proportion to its larger capacity.")
# ---------------------------------------------------------------- C4 loads
LD = "average load, empty running included (fallback)"
par("LAC", "transport, light trucks (up to 3.5 t)", LD, "2015", 0.5, "", "", "t per vehicle", IO, [("IEATRUCK2017", 26, "printed p.25, first bullet", ["average load of 0.5 t"])], "0.5 t",
 "World assumption of the IEA for light commercial vehicles with 1 to 2 t of capacity. No range is printed.", "It is an average load with empty trips, which is what tonne-km needs, and not a capacity.")
par("LAC", "transport, medium trucks", LD, "2015", 7, 4, 10, "t per vehicle", IO, [("IEATRUCK2017", 26, "printed p.25, second bullet", ["between 4 t and 10 t"])], "between 4 t and 10 t",
 "Range of the IEA, falling with income. The central value is the middle of the range.", "It is the middle of the only range printed for the class.")
par("LAC", "transport, heavy trucks (above 15 t gross weight)", LD, "2015", 12, 12, 16, "t per vehicle", IO, [("IEATRUCK2017", 26, "printed p.25, third bullet", ["12 t to 16 t range"])], "12 t to 16 t range",
 "Range of the IEA, rising with income. The central value is the low end of the range.", "The source says the load rises with income, so the low end fits these six countries.")
# ---------------------------------------------------------------- C4 fuel per km
F = "fuel per km, fleet in circulation (fallback)"
for cl, c, lo, hi, row, ex in (
 ("cars and taxis", 7.2, "", 11.1, "Automóviles", [("GEFTEEMP", 16, "printed p.10, Table 1, cars, petrol 9 km per litre (high)", ["Cars"])]),
 ("motorcycles", 4.0, 2.5, "", "Motocicletas", [("CEPALBR2015", 87, "printed p.86, Cuadro 21, 40,0 km per litre (low)", ["40,0"])]),
 ("jeeps, pick-ups and light trucks", 10.6, "", "", "Camionetas ligeras", []),
 ("public and tourism buses", 42.5, "", 45.5, "Autobuses", [("GEFTEEMP", 16, "printed p.10, Table 1, bus, diesel 2.2 km per litre (high)", ["2.2"])]),
 ("heavy trucks", 37.9, 31.3, "", "Camiones", [("CEPALBR2015", 87, "printed p.86, Cuadro 21, heavy trucks 3,2 km per litre (low)", ["3,2"])])):
    v = f"{c:.1f}".replace(".", ",")
    par("LAC", "transport, " + cl, F, "2015", c, lo, hi, "litres per 100 km", IO, [("CEPALMX2018", 128, f"printed p.126, Gráfico VI.10, {row}, 2015", [v])] + ex, f"{v} (en litros/100 km, {row}, 2015)",
     "Weighted average of the Mexican fleet in circulation. The chart does not split by fuel: cars, motorcycles and light trucks are mostly gasoline, buses and heavy trucks mostly diesel. Convert to MJ with the heating value of each country's balance.",
     "One public chart prints all classes for a Latin American fleet in use, not for new vehicles in a test.")
par("LAC", "transport, minibuses", "fuel per km (fallback)", "default", 14.3, "", 16.7, "litres per 100 km", IO, [("GEFTEEMP", 16, "printed p.10, Table 1, Jeepney/RTV", ["Jeepney/RTV"])], "7 km/liter diesel; 6 km/liter petrol (Jeepney/RTV)",
 "World default for small collective vehicles: 100/7 diesel (central) and 100/6 gasoline (high).", "It is the only value read for a vehicle between a car and a bus.")

# ================================================================ candidates
LACS = "Latin America and the Caribbean, 1971-2019"; LS = "least squares with country trends and effects; long run from the lagged term"
def b(v, pg, lab, what, note, ch="no", sample=LACS): cand("C1", what, v, "elasticity", sample, what, LS, IO, [("BALZA2024", pg, lab, [v])], v, ch, note)
b("0.910", 37, "printed p.34, Table A3, Panel B", "total final consumption per capita, long run, linear", "central value for non-residential fuel", "central")
b("0.961", 38, "printed p.35, Table A4, Panel B", "total final consumption per capita, long run, non-linear at 2019 income", "close to the linear value, harder to explain")
b("0.574", 37, "printed p.34, Table A3, Panel A", "total final consumption per capita, short run", "short run; the projection covers 25 years")
b("0.935", 19, "printed p.16, Table 2, Panel B", "total energy supply per capita, long run, linear", "supply includes power station losses")
b("0.994", 20, "printed p.17, Table 3, Panel B", "total energy supply per capita, long run, non-linear", "supply includes power station losses")
b("1.084", 39, "printed p.36, Table A5, Panel B", "electricity per capita, long run, linear", "central value for electricity", "central")
b("1.010", 40, "printed p.37, Table A6, Panel B", "electricity per capita, long run, non-linear", "close to the linear value")
b("0.807", 39, "printed p.36, Table A5, Panel A", "electricity per capita, short run", "short run")
b("0.663", 37, "printed p.34, Table A3, Panel B, column 2", "total final consumption per capita, long run, countries outside the region", "other regions", sample="countries outside Latin America and the Caribbean, 1971-2019")
b("0.655", 37, "printed p.34, Table A3, Panel B, column 5", "total final consumption per capita, long run, middle-income countries", "all middle-income regions; the six countries belong to this group too", sample="middle-income countries, 1971-2019")
for v, w in (("0.71", "transport energy"), ("0.82", "industry energy"), ("0.78", "services energy"), ("0.59", "total energy with biofuels"), ("0.69", "total energy without primary solid biofuels"), ("0.81", "total electricity"), ("1.06", "industry electricity"), ("0.75", "services electricity"), ("0.54", "residential electricity")):
    cand("C1", w + " per capita, 10-year growth, region", v, "elasticity", "Latin America and the Caribbean, part of 126 countries, 1960-2010", w + " per capita", "10-year growth rates with regional interactions", LI, [("BURKE2016", 24, "printed p.22, Table 7, Panel B", [v])], v, "low" if v in ("0.69", "0.81") else "no", "10-year response, data end in 2010; the industry and services values lie inside the chosen range")
for v, w, pg, lab in (("0.88", "industry energy", 13, "printed p.11, Table 1"), ("1.08", "services energy", 13, "printed p.11, Table 1"), ("0.86", "transport energy", 13, "printed p.11, Table 1"), ("0.95", "total energy without primary solid biofuels", 18, "printed p.16, Table 3"), ("0.97", "industry energy without primary solid biofuels", 18, "printed p.16, Table 3"), ("0.88", "total electricity", 20, "printed p.18, Table 4")):
    cand("C1", w + " per capita, level, world", v, "elasticity", "132 countries, 2010", w + " per capita", "cross-section", LI, [("BURKE2016", pg, lab, [v])], v, "no", "world sample")
for v, w, pg, lab in (("0.48", "industry energy", 21, "printed p.19, Table 5"), ("0.83", "services energy", 21, "printed p.19, Table 5"), ("0.84", "transport energy", 21, "printed p.19, Table 5"), ("0.71", "total energy", 21, "printed p.19, Table 5"), ("1.03", "total energy without primary solid biofuels", 23, "printed p.21, Table 6"), ("0.94", "total electricity", 23, "printed p.21, Table 6")):
    cand("C1", w + " per capita, long run, world", v, "elasticity", "131 countries, 1960-2010", w + " per capita", "10-year growth rates, long-run solution", LI, [("BURKE2016", pg, lab, [v])], v, "no", "world sample")
cand("C1", "energy use per capita", "1.001", "elasticity", "10 Latin American countries, 2010-2022", "energy use per capita", "country and year effects; 95 percent interval 0.381 to 1.620", LI, [("IZQUIERDO2026", 9, "p.9, Table 5", ["1.001", "[0.381, 1.620]"])], "1.001", "high", "recent but short panel with a wide interval; energy use is supply, not final consumption")
cand("C1", "energy use per capita, 2010-2019", "0.931", "elasticity", "10 Latin American countries", "energy use per capita", "same model without the pandemic years", LI, [("IZQUIERDO2026", 13, "p.13, Table 8", ["0.931"])], "0.931", "no", "supports the central value")
cand("C1", "final energy demand", "0.52 to 0.59", "elasticity", "39 developing countries with Costa Rica and Honduras, 1989-2008", "total final energy against total GDP, population held constant", "stochastic frontier with a time trend", LI, [("HUNT2023", 10, "p.10, text on Table 5", ["0.52", "0.59"])], "varies from 0.52 in the TREM to 0.59 in the REM", "no", "data end in 2008 and the trend takes part of the growth; an outside value for the later range job")
cand("C1", "gasoline demand, long run", "0.69", "elasticity", "Latin America, mean of published studies", "gasoline against income", "meta-analysis", IO, [("GALINDO2015", 13, "PDF p.13, Table 12", ["0.69"])], "0.69", "no", "gasoline only; road fuel is now built from fleet and km")
cand("C1", "gasoline demand, long run, corrected for publication bias", "0.23", "elasticity", "many countries", "gasoline against income", "meta-analysis", LI, [("HAVRANEK", 1, "p.1, abstract", ["0.23 for the long run"])], "0.23", "no", "gasoline only")
cand("C1", "gasoline and diesel demand, long run, Honduras", "0.6903 and 1.555", "elasticity", "Honduras, annual series", "gasoline and diesel against income", "error correction", IO, [("CEPALHN2017", 39, "printed p.38, Cuadro 11", ["0,6903", "1,555"])], "0,6903; 1,555", "no", "the report prints both income values as not statistically significant")
cand("C1", "electricity, range of published long-run estimates", "0.20 to 3.74", "elasticity", "review of studies", "electricity against income", "literature review", IO, [("WBLAC2011", 184, "printed p.164, text", ["0.20 and 3.74"])], "between 0.20 and 3.74 for the long-run models", "no", "too wide to choose from")
cand("C1", "residential electricity, long run, Latin America", "0.92", "elasticity", "76 studies", "residential electricity against income", "meta-analysis", NY, [], "", "no", "Marques, Uhr and Uhr 2023: behind a paywall, not opened; see manual_downloads.csv")
# C2
cand("C2", "road passenger distance per person", "1.07", "elasticity", "countries of the iTEM database, 1980-2018", "road passenger-km per person against GDP per capita", "slope of the logarithms, no other variables", LI, [("YEH2022", 3, "printed p.2", ["1.07% increase"])], "1.07", "central, passenger", "same form as the rule")
for v, w, ch in (("1.06 (1.00-1.12)", "passenger, Model 1: GDP with population and urbanisation", "high, passenger (upper bound 1.12)"), ("0.68 (0.64-0.72)", "passenger, Model 2: GDP with population", "low, passenger"), ("0.97 (0.94-0.99)", "passenger, Model 3: GDP alone", "no"), ("0.66 (0.61-0.71)", "freight, Model 1: GDP with population and urbanisation", "low, freight"), ("0.65 (0.62-0.69)", "freight, Model 2: GDP with population", "no"), ("0.95 (0.92-0.97)", "freight, Model 3: GDP alone", "no")):
    cand("C2", w, v, "elasticity", "40 countries (passenger), 50 countries (freight), 1990-2018, International Transport Forum data", "land passenger-km or tonne-km against GDP", "log-log regression on the pooled panel", LI, [("NKIRIKI2022", 5, "printed p.4, Table 1", [v])], v, ch, "Model 1 of passenger holds urbanisation constant (coefficient -2.30), which the rule does not do")
cand("C2", "road freight per capita", "1.07", "elasticity", "countries and regions, 1971-2014", "road tonne-km per capita against GDP per capita", "regression of the logarithms", IO, [("IEATRUCK2017", 24, "printed p.23", ["(1.07)"])], "1.07", "central, freight", "same form as the rule")
cand("C2", "road freight, developed and developing countries", "1.28", "elasticity", "28 countries, one year", "road tonne-km against GDP, area held constant", "regression of the logarithms", IO, [("WBFREIGHT1992", 17, "printed p.8, Table 2", ["1.28131"])], "1.28", "high, freight", "old; the authors give 1.25 as a lower limit for developing countries")
cand("C2", "road freight, developed countries", "1.02", "elasticity", "17 countries, one year", "road tonne-km against GDP, area held constant", "regression of the logarithms", IO, [("WBFREIGHT1992", 16, "printed p.7, text", ["(1.02)"])], "1.02", "no", "developed countries")
cand("C2", "distance per car", "0.46", "elasticity", "countries with data, 2000-2017", "km per car against GDP per capita", "least squares with year effects; with country effects the sign turns negative", IO, [("WBTRANS2022", 37, "printed p.35, Table 6", ["0.466", "-0.173"])], "0.46%", "no", "use per car, not passenger-km")
cand("C2", "land passenger transport, United Kingdom 2010", "0.8", "elasticity", "United Kingdom, 1850-2010", "passenger-km against GDP per capita", "50-year moving estimates", LI, [("FOUQUET2012", 1, "p.1, abstract", ["0.8 and -0.6"])], "0.8", "no", "one high-income country")
cand("C2", "passenger and freight transport, review for the United Kingdom", "0.5 to 1.4 and 0.5 to 1.5", "elasticity", "mainly high-income countries", "review ranges", "literature review", "lead only", [], "", "no", "RAND Europe report RR888 is a consultancy report: a lead, not a source")
# C3
cand("C3", "Guatemala, average use", "2.83", "kg per person a day", "Guatemala", "fuelwood, national average; not said whether over users or over all people, nor the moisture", "household survey 2006", LI, [("PACHAURI2018", 5, "p.5, Table 3", ["2.83"])], "2.83", "no", "definition open; Table 4 is per user")
cand("C3", "Honduras, average use", "2.52", "kg per person a day", "Honduras", "as above", "national firewood survey 2011", LI, [("PACHAURI2018", 5, "p.5, Table 3", ["2.52"])], "2.52", "no", "definition open; Table 4 is per user")
cand("C3", "Nicaragua, average use", "2.54", "kg per person a day", "Nicaragua", "as above", "household survey 2006-2007", LI, [("PACHAURI2018", 5, "p.5, Table 3", ["2.54"])], "2.54", "no", "another country")
cand("C3", "Guatemala and Honduras, residential biomass per inhabitant 2010", "13 and 11", "GJ per person a year", "Guatemala, Honduras", "all inhabitants, not users", "energy balances", LI, [("PACHAURI2018", 4, "p.4, Table 2", ["13", "11"])], "13; 11", "no", "per inhabitant")
cand("C3", "Guatemala, dry wood per wood-using household", "7.738", "t dry a year", "Guatemala 2010", "cooking, heating and hot water", "study of supply and demand", NO, [("INAB2012", 42, "printed p.41", ["15,418,233.58"]), ("INAB2012", 43, "printed p.42", ["1,992,430"])], "15,418,233.58 t; 1,992,430 hogares", "central", "")
cand("C3", "Honduras, use per person, all users", "5.2", "kg per person a day", "Honduras 2011", "wood-using households", "national firewood survey, as summarised by the health organisation", IO, [("PAHOHN", 7, "p.7, summary of reference 3", ["5,2 Kg/día"])], "5,2 Kg/día", "no", "summary of a survey that was not opened; twice the value Pachauri and others print from the same survey; see manual_downloads.csv")
cand("C3 stacking", "Honduras, users of wood only and users of wood with another fuel", "5.4 and 5", "kg per person a day", "Honduras 2011", "households with wood only; households that combine wood", "as above", IO, [("PAHOHN", 7, "p.7, summary of reference 3", ["5,4 Kg/día", "5 Kg/día"])], "5,4 Kg/día; 5 Kg/día", "no", "households that combine fuels use only 7 percent less wood per person")
cand("C3 stacking", "Honduras, households that use wood and another fuel", "more than 20", "percent of households", "Honduras", "wood with at least one other fuel", "surveys", IO, [("WBCOOK2013", 14, "printed p.3", ["more than 20 percent of the households"])], "more than 20 percent", "no", "use beside another fuel")
cand("C3", "Dominican Republic, per person", "0.586", "t per person a year", "16 rural houses, Elías Piña", "traditional stove", "weighing", LI, [("MAY2013", 9, "printed p.37, Tabla 2", ["0.586"])], "0.586", "no", "the household value is used; the paper finds no link with the number of persons")
cand("C3", "Dominican Republic, per household", "2.689", "t a year", "16 rural houses, Elías Piña", "traditional stove", "weighing", LI, [("MAY2013", 1, "printed p.29, abstract", ["2.689"])], "2.689", "central", "")
cand("C3", "Ecuador, per wood-using household", "3,532", "kg a year", "Ecuador 2018", "households that cook with wood or charcoal", "consumption model with the household survey", LI, [("VALLEJO2020", 14, "printed p.418", ["3,532 kg"])], "3,532 kg", "central", "")
cand("C3", "world default", "0.5; 0.4 wet basis; mean of projects 0.74", "t per person a year", "world", "woody biomass for cooking", "United Nations default", IO, [("A64NOTE", 26, "p.26", ["0.5 tonnes/capita/year"]), ("TOOL33", 7, "p.7", ["0.4 tonnes/person/year"]), ("A64NOTE", 25, "p.25", ["0.74"])], "0.5; 0.4; 0.74", "central, low and high for Jamaica and Costa Rica", "")
cand("C3 projection", "region, share of people that use wood, no new measures", "12", "percent, 2025 to 2035", "Latin America and the Caribbean", "share held constant by assumption", "scenario", IO, [("OLACDE2025", 8, "printed p.7, hypothesis 2", ["(12%) remains constant"])], "12% remains constant", "no", "an assumption of the base scenario, not a forecast")
cand("C3 projection", "region, share of people that use wood, with replacement", "5", "percent, 2035", "Latin America and the Caribbean", "target scenario", "scenario", IO, [("OLACDE2025", 13, "printed p.12", ["38.7 million", "5%"])], "38.7 million people, 5%", "no", "target")
cand("C3 projection", "SICA countries, residential wood use 2015-2035", "2.09; 1.11; -0.35", "percent a year", "countries of the Central American Integration System", "conservative, medium and optimistic scenario", "scenario", IO, [("CEPALSICA2019", 55, "printed p.53", ["2,09%", "1,11%", "-0,35%"])], "2,09%; 1,11%; -0,35%", "no", "for the later range job")
cand("C3 projection", "Guatemala 2030, people without clean fuel or stove", "about half rural, 5 percent urban", "share", "Guatemala", "no new policy", "household choice model", LI, [("PACHAURI2018", 10, "p.10, section 5.1", ["about half of rural Guatemalans", "5 percent"])], "about half; 5 percent", "no", "for the later range job")
cand("C3 projection", "Honduras 2030, rural people without clean fuel or stove", "about two-thirds", "share", "Honduras", "no new policy", "household choice model", LI, [("PACHAURI2018", 10, "p.10, section 5.1", ["about two-thirds"])], "about two-thirds", "no", "the abstract of the same paper says 40 to 50 percent")
cand("C3 projection", "region, people without clean cooking 2030", "57", "million", "Latin America and the Caribbean", "current trend", "scenario", IO, [("IEACOOK", 1, "text of the commentary", ["57 million people without clean cooking by 2030"])], "around 57 million", "no", "for the later range job")
cand("C3 check", "Honduras, residential wood 2021 and share of households", "5.2; 49", "million m3; percent of households", "Honduras", "wood statistics and household survey", "statistics", IO, [("CEPAL2023", 56, "printed p.54", ["5,2 millones", "49%"])], "5,2 millones de metros cúbicos; 49%", "no", "a check for the Honduras run")
# C4 origin
def org(v, where, cls, cites, printed, note): cand("C4 origin", "model value " + v, v, "", where, "origin of a value that repeats across models", "search for the exact number", cls, cites, printed, "origin", note)
S4 = "p.25, Cuadro 4, "
org("1.5 persons, cars", "Guatemala, Honduras, Dominican Republic, Jamaica (Costa Rica 1.4 and 1.5)", NO, [("SEPSE2013", 25, S4 + "automóvil", ["AUTOMOVIL", "1,5"])], "1,5 ocupantes", "Costa Rica survey of 2013; persons in the vehicle at the filling station")
org("1.1 persons, motorcycles", "all five models with vehicle classes", NO, [("SEPSE2013", 25, S4 + "motos", ["1,1"])], "1,1 ocupantes", "same table")
org("1.6 persons, jeeps and pick-ups", "Honduras, Dominican Republic, Jamaica", NO, [("SEPSE2013", 25, S4 + "jeep", ["1,6"])], "1,6 ocupantes", "same table")
org("11.16 t, heavy trucks", "Guatemala, Honduras, Dominican Republic, Jamaica", NO, [("SEPSE2013", 26, "p.26, section 4.2.1", ["11,16 toneladas", "capacidad"])], "La capacidad promedio ... carga pesada el promedio es de 11,16 toneladas", "the source prints a CAPACITY; the models use it as the average LOAD")
org("1.86 t, light trucks", "Guatemala, Honduras, Dominican Republic, Jamaica", NO, [("SEPSE2013", 26, "p.26, section 4.2.1", ["1,86 toneladas", "capacidad"])], "La capacidad promedio ... carga liviana un promedio de 1,86 toneladas", "the source prints a CAPACITY; the models use it as the average LOAD")
org("7,327 km, motorcycles", "Honduras", NO, [("RITEVE2018", 42, "p.42", ["7327"])], "7327", "Costa Rica inspection yearbook of 2018")
org("58,999; 46,880; 32,843; 26,979; 15,455; 12,095; 7,413 km", "Costa Rica", NO, [("RITEVE2021", 19, "p.19", ["58.999", "46.880", "32.843", "26.979", "15.455", "12.095", "7.413"])], "58.999; 46.880; 32.843; 26.979; 15.455; 12.095; 7.413", "all seven Costa Rican distances stand in this table; the model's microbus distance is the line of tourism transport")
org("4.6365 persons, minibuses", "Honduras, Dominican Republic, Costa Rica, Jamaica", NY, [], "", "a product, 8.43 x 0.55 = 4.6365. The models attribute 8.43 to the survey of 2013, but the published report prints 1,5 occupants for a public minibus (p.25) and no 8.43; its statistical appendix is not in the public copy. 0.55 is an estimate of the share of km run with passengers")
org("14.3 persons, buses", "Honduras, Dominican Republic, Jamaica", NS, [], "", "a product of two assumptions, 26 x 0.55 = 14.3: half of a bus with 52 places, times the same 0.55")
org("0.25 persons, taxis", "Honduras, Dominican Republic, Jamaica", NS, [], "", "the survey of 2013 prints 1,2 occupants, 24,06 percent of 5,1 places (p.25). 0.25 is close to that share, which suggests that a share was entered as a number of persons; no document confirms it")
org("7,500 km cars; 9,000 km trucks; 10,500 km motorcycles; 44,000 km buses; 45,000 km taxis", "Honduras, Dominican Republic, Guatemala, Jamaica", NS, [], "", "the models attribute them to the inspection yearbook of 2018, which prints 14773 (cars), 32599 (trucks), 17413 (light load), 7327, 65460 and 48704 (p.42). None of the five values stands in the distance text or tables of the yearbooks 2014 to 2019 and 2021")
# C4 fallback candidates not chosen
cand("C4", "cars, occupancy at filling stations", "1.5", "persons", "Costa Rica 2013", "persons in the vehicle", "survey", NO, [("SEPSE2013", 25, S4 + "automóvil", ["1,5"])], "1,5", "no", "one country, at filling stations")
cand("C4", "bus, occupancy at filling stations", "1.9", "persons", "Costa Rica 2013", "bus not in service", "survey", NO, [("SEPSE2013", 25, S4 + "autobús", ["34,4", "1,9"])], "1,9", "no", "bus at the filling station, not in service")
cand("C4", "fuel use by class, Costa Rica", "51.38 cars; 44.59 jeeps; 41.58 light load; 11.00 heavy load; 74.82 motorcycles; 50.76 taxis; 30.28 minibuses", "km per gallon", "Costa Rica 2013", "odometer method", "survey", NO, [("SEPSE2013", 36, "p.36, Cuadro 11", ["51,38", "44,59", "41,58", "11,00", "74,82", "50,76", "30,28"])], "51,38; 44,59; 41,58; 11,00; 74,82; 50,76; 30,28", "no", "national value for the Costa Rica run; the bus figure was assumed equal to the minibus")
cand("C4", "fuel use by class, Brazil", "40.0 motorcycles; 9.1 light commercial; 7.6 light, 5.6 medium and 3.2 heavy trucks; 2.3 urban and 3.0 road buses", "km per litre", "Brazil 2011", "manufacturer and laboratory tests", "inventory", IO, [("CEPALBR2015", 87, "printed p.86, Cuadro 21", ["40,0", "9,1", "7,6", "5,6", "3,2", "2,3", "3,0"])], "40,0; 9,1; 7,6; 5,6; 3,2; 2,3; 3,0", "low for motorcycles and heavy trucks", "the report says test values do not always reflect traffic")
cand("C4", "fuel use, world default", "6 gasoline car; 5 diesel car; 2 motorcycle", "litres per 100 km", "world", "new vehicles", "United Nations default", IO, [("TOOL18", 11, "p.11, Table 1", ["l/100 km"])], "6; 5; 2", "no", "new vehicles")
cand("C4", "cars, fuel use, Honduras 2015", "7.14", "litres per 100 km", "Honduras", "average car", "statistics", IO, [("CEPALHN2018", 63, "printed p.62", ["7,14 litros"])], "7,14 litros por cada 100 km", "no", "supports the chosen 7.2; a value for the Honduras run")
cand("C4", "new cars, fuel use 2015", "8.8 Mexico; 8.2 Peru; 8.1 Chile; 7.7 Brazil and Argentina", "litres of gasoline equivalent per 100 km, WLTC", "Latin American countries", "new light-duty vehicles", "sales data", IO, [("IEALDV2017", 20, "printed p.18, Table 2", ["Mexico 7.8 8.8", "Peru 7.3 8.2", "Chile 7.4 8.1", "Brazil 6.8 7.7"])], "8.8; 8.2; 8.1; 7.7; 7.7", "no", "new vehicles")
cand("C4", "trucks, fuel use 2015", "6.4 to 9.9 light; 23.3 to 28.2 medium; 34.6 to 44.9 heavy", "litres of diesel equivalent per 100 km", "United States, European Union, China, India", "new trucks at average load", "model", IO, [("IEATRUCK2017", 39, "printed p.38, Table 4", ["6.4", "28.2", "44.9", "34.6"])], "6.4 to 9.9; 23.3 to 28.2; 34.6 to 44.9", "no", "no Latin American country in the table")
cand("C4", "urban bus, distance", "60,000 to 90,000", "km a year", "developing countries", "urban bus", "model input", IO, [("WBEV2026", 21, "printed p.5", ["60,000-90,000"])], "60,000-90,000 km/year", "check", "range without a central value")
cand("C4", "trucks, distance in single countries", "73,000 Mexico; 65,000 national and 22,500 urban Colombia", "km a year", "Mexico, Colombia", "truck", "statistics", IO, [("BIDTAC2020", 38, "printed p.35", ["73.000km", "65.000km", "22.500"])], "73.000km; 65.000km; 22.500", "no", "larger countries")

# ---------------------------------------------------------------- write
def w(name, head, rows):
    with open(J / name, "w", newline="", encoding="utf-8") as f:
        q = csv.writer(f, lineterminator="\n"); q.writerow(head); q.writerows(rows)
w("parameters.csv", "country sector parameter year_or_period central low high unit class source_id page_or_table value_as_printed definition choice_reason assumption_sentence".split(), P)
w("candidates.csv", "step estimate value unit sample_or_place what_it_measures method class source_id page_or_table value_as_printed chosen note".split(), C)
w("sources.csv", "source_id title issuer class_of_source year url download_file pages_or_tables_used".split(), [[k, *S[k], "; ".join(sorted(used[k]))] for k in S if k in used])
w("page_check.csv", "table item source_id pdf_page page_or_table strings_looked_for found missing".split(), checks)
w("manual_downloads.csv", ["url", "title", "what_it_would_settle"], MANUAL)
bad = [c for c in checks if c[6] == "NO"]
print("parameters", len(P), "candidates", len(C), "sources", len(used), "page checks", len(checks), "failed", len(bad))
for c in bad: print("FAIL", c[1], "|", c[2], c[3], "|", c[7])
print("unused sources", [k for k in S if k not in used])
