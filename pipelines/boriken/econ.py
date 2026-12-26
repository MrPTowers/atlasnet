"""ATLAS - Borikén, step 2: the measures by municipality -> boriken/data/economy.json (`.venv/bin/python -m pipelines.boriken.econ`).
Reads git-ignored raw/boriken/: acs/ (Census ACS 2020-2024 table files b*.dat, cph2-2010.pdf = CPH-2-53, prm-pop.xlsx = estimates to 2025, wp/ = the
Wikipedia pages used only for 1920-1960) and luma/ (q1.xlsx = FY2027-Q1_SAIDI_SAIFI from the Energy Bureau's docket NEPR-MI-2019-0007).
Every sum is checked against the printed island or district total; the build stops when one is off."""
import html
import json
import re
import subprocess
from pathlib import Path

import openpyxl

R, OUT = Path('raw/boriken'), Path('boriken/data/economy.json')
MUN = list(json.load(open('boriken/data/map.json'))['mun'])
A = R / 'acs'
num = lambda s: int(s.replace(',', ''))

# --- Census ACS 2020-2024 -------------------------------------------------------------------------------------------------------------------------------
pop25 = openpyxl.load_workbook(A / 'prm-pop.xlsx').active
est = {re.sub(r'^\.| Municipio, Puerto Rico$', '', r[0]): r[2:8] for r in pop25.iter_rows(min_row=5, values_only=True) if r[0] and isinstance(r[1], int)}
assert set(MUN) <= set(est), set(MUN) - set(est)
codes = {n: v['id'] for n, v in json.load(open('boriken/data/map.json'))['mun'].items()}


def table(t):
    L = [l.rstrip('\n').split('|') for l in open(A / f'{t}.dat')]
    h = L[0]
    return {r[0]: {k.split('_')[1]: (float(v) if v not in ('', '.') else None) for k, v in zip(h[1:], r[1:])} for r in L[1:]}


GEO = {**{n: '0500000US' + codes[n] for n in MUN}, 'PR': '0400000US72', 'US': '0100000US', 'MS': '0400000US28'}
T = {t: table(t) for t in ('b17001', 'b19013', 'b19083', 'b25002', 'b25004', 'b25064', 'b25070', 'b25071', 'b22010', 'b23025', 'b01002')}


def share(t, top, base):
    """percentage and its margin of error (Census formula for proportions)"""
    o = {}
    for n, g in GEO.items():
        r = T[t][g]
        x, y = sum(r[f'E{c:03d}'] for c in top), sum(r[f'E{c:03d}'] for c in base)
        mx, my = sum(r[f'M{c:03d}'] ** 2 for c in top if (r[f'M{c:03d}'] or 0) > 0) ** .5, sum(r[f'M{c:03d}'] ** 2 for c in base if (r[f'M{c:03d}'] or 0) > 0) ** .5
        p = x / y
        d = mx ** 2 - p * p * my ** 2
        o[n] = [round(100 * p, 1), round(100 * (d if d > 0 else mx ** 2 + p * p * my ** 2) ** .5 / y, 1)]
    return o


def value(t, k=1):
    o = {}
    for n, g in GEO.items():
        e, m = T[t][g]['E001'], T[t][g]['M001']
        o[n] = None if e is None or e < 0 else [round(e * k, 1), round(m * k, 1) if m and m > 0 else None]     # negative = the Census's code for "no estimate"
    return o


KID = [*range(4, 10), *range(18, 24)]                                                      # under 18, below the poverty line
M = {
    'poverty': share('b17001', [2], [1]), 'childpov': share('b17001', KID, KID + [c + 29 for c in KID]),
    'income': value('b19013'), 'gini': value('b19083', 100), 'food': share('b22010', [2], [1]),
    'work': share('b23025', [2], [1]), 'unemp': share('b23025', [5], [3]),
    'vacant': share('b25002', [3], [1]), 'season': share('b25004', [6], [1]),
    'rent': value('b25064'), 'burden': share('b25070', [7, 8, 9, 10], range(2, 11)), 'age': value('b01002'),
}
h = {n: T['b25002'][GEO[n]]['E001'] for n in GEO}
M['season'] = {n: [round(100 * T['b25004'][GEO[n]]['E006'] / h[n], 1), round(100 * T['b25004'][GEO[n]]['M006'] / h[n], 1)] for n in GEO}       # of all homes

# --- population 1920-2025 ----------------------------------------------------------------------------------------------------------------------------------
ISLAND = {1920: 1299809, 1930: 1543913, 1940: 1869255, 1950: 2210703, 1960: 2349544, 1970: 2712033, 1980: 3196520, 1990: 3522037, 2000: 3808603, 2010: 3725789, 2020: 3285874}
P = {n: {} for n in MUN}
txt = subprocess.run(['pdftotext', '-layout', str(A / 'cph2-2010.pdf'), '-'], capture_output=True, text=True).stdout
cell = r'(?:[\d,]+|\(X\))'
for l in txt.split('\n'):
    m = re.match(rf'^(.+?) Municipio[ .]+({cell}(?: r)?\s+(?:{cell}(?: r)?\s+){{8}}{cell})\s*$', l)
    if m and m[1] in P and not P[m[1]]:
        for y, x in zip((2010, 2000, 1990, 1980, 1970), re.findall(cell, m[2])):
            if x != '(X)':
                P[m[1]][y] = num(x)
FIX = {('San Juan', 1950): 224767 + 143989}          # Río Piedras 1950: 143,989 in the 1960 census volume (page 53-12, footnote); Wikipedia prints 134,989
RIO = {1920: 24745, 1930: 40853, 1940: 68290}        # Río Piedras joined San Juan in 1951: added to it before
for n in MUN:
    o = (A / f'wp/{n}.html').read_text()
    t = re.sub(r'\s+', ' ', html.unescape(re.sub('<[^>]*>', ' ', re.sub(r'<(style|script).*?</\1>', '', o, flags=re.S))))
    for y in (1920, 1930, 1940, 1950, 1960):
        for m in re.finditer(rf'(?:\b{y - 10}|\b{y - 20}|(?<=± )|(?<=± ))(?:(?! \d{{4}} ).){{0,40}}? {y} ([\d,]{{3,8}}) [−\-+—\d]|%± {y} ([\d,]{{3,8}}) —', t):
            P[n].setdefault(y, num(m[1] or m[2]))
            break
    if n == 'San Juan':
        for y, a in RIO.items():
            P[n][y] += a
for (n, y), v in FIX.items():
    P[n][y] = v
base = {re.sub(r'^\.| Municipio, Puerto Rico$', '', r[0]): r[1] for r in pop25.iter_rows(min_row=5, values_only=True) if r[0] and isinstance(r[1], int)}
for n in MUN:
    P[n][2020], P[n][2025] = base[n], est[n][5]
ISLAND[2025] = est['Puerto Rico'][5]
for y, s in ISLAND.items():
    d = s - sum(P[n].get(y) or 0 for n in MUN)
    assert d == 0, (y, d, [n for n in MUN if y not in P[n]])

# --- outages: LUMA's 16 districts ------------------------------------------------------------------------------------------------------------------------------
DIST = {        # municipalities with their customers, from LUMA's map "Operational Regions, Districts and Customer Counts" (2024-02-01, filed Oct 2025)
    'Mayagüez': (112597, {'Rincón': 9733, 'Añasco': 7193, 'Mayagüez': 41574, 'Maricao': 3963, 'Hormigueros': 14513, 'San Germán': 13232, 'Cabo Rojo': 22864}),
    'Aguadilla': (105249, {'Aguadilla': 28711, 'Isabela': 20228, 'Moca': 10462, 'Aguada': 9849, 'San Sebastián': 20227, 'Lares': 11835, 'Las Marías': 3462}),
    'Utuado': (25579, {'Utuado': 11952, 'Adjuntas': 7419, 'Jayuya': 6208}),
    'Arecibo': (96061, {'Quebradillas': 14153, 'Camuy': 8029, 'Hatillo': 12659, 'Arecibo': 44595, 'Barceloneta': 10517, 'Florida': 6108}),
    'Vega Baja': (76449, {'Manatí': 19001, 'Vega Baja': 24384, 'Vega Alta': 16388, 'Ciales': 6514, 'Morovis': 10162}),
    'Yauco': (62389, {'Lajas': 9667, 'Sabana Grande': 9320, 'Yauco': 17933, 'Guánica': 7809, 'Guayanilla': 8497, 'Peñuelas': 8572}),
    'Ponce': (92076, {'Ponce': 70584, 'Juana Díaz': 13767, 'Villalba': 8316}),
    'Guayama': (76854, {'Coamo': 15299, 'Santa Isabel': 9736, 'Salinas': 11892, 'Guayama': 19094, 'Arroyo': 7542, 'Patillas': 7452, 'Maunabo': 5839}),
    'Barranquitas': (86584, {'Orocovis': 8007, 'Barranquitas': 15025, 'Comerío': 5097, 'Aguas Buenas': 6830, 'Cidra': 17475, 'Aibonito': 12126, 'Cayey': 21476}),
    'Caguas': (99846, {'Caguas': 53713, 'Gurabo': 17068, 'Juncos': 16193, 'San Lorenzo': 13420}),
    'Humacao': (64084, {'Naguabo': 8063, 'Las Piedras': 19533, 'Humacao': 25952, 'Yabucoa': 10536}),
    'Toa Baja': (95361, {'Dorado': 11660, 'Toa Baja': 37310, 'Cataño': 3667, 'Toa Alta': 17740, 'Corozal': 15551, 'Naranjito': 9433}),
    'Bayamón': (116339, {'Bayamón': 80363, 'Guaynabo': 35976}),
    'San Juan': (211688, {'San Juan': 176128, 'Trujillo Alto': 35560}),
    'Canóvanas': (108376, {'Loíza': 3080, 'Carolina': 54312, 'Canóvanas': 26194, 'Río Grande': 24790}),
    'Fajardo': (38691, {'Luquillo': 6080, 'Fajardo': 21056, 'Ceiba': 5054, 'Culebra': 1508, 'Vieques': 4993}),
}
REG = {'Mayagüez': 'Mayagüez Aguadilla', 'Arecibo': 'Utuado Arecibo Vega_Baja', 'Ponce': 'Yauco Ponce Guayama', 'Caguas': 'Barranquitas Caguas Humacao', 'Bayamón': 'Toa_Baja Bayamón', 'San Juan': 'San_Juan Canóvanas Fajardo'}
for ds in REG.values():        # the printed totals add up exactly by region; between neighbouring districts of a region up to 591 customers move (lines that cross a boundary)
    x = [DIST[d.replace('_', ' ')] for d in ds.split()]
    assert sum(t for t, _ in x) == sum(sum(m.values()) for _, m in x), ds
    assert all(abs(t - sum(m.values())) < .01 * t for t, m in x), ds
assert sorted(n for _, m in DIST.values() for n in m) == sorted(MUN)
for f, sheet in (('system', 'SAIDI_SAIFI_SYSTEM'), ('district', 'SAIDI_SAIFI_DISTRICT')):       # the workbook has 73 MB: its two small sheets are kept as JSON
    if not (R / f'luma/{f}.json').exists():
        w = openpyxl.load_workbook(R / 'luma/q1.xlsx', data_only=True, read_only=True)
        json.dump([list(r) for r in w[sheet].iter_rows(values_only=True)], open(R / f'luma/{f}.json', 'w'), default=str)
D = json.load(open(R / 'luma/district.json'))
head = D[2]
blocks = [i for i, x in enumerate(head) if x == 'Area']
SAI = {'saidi': {}, 'saifi': {}}
for r in D:
    if r[0] in ('SAIDI (T&D)', 'SAIFI (T&D)'):
        for b, y in zip(blocks, range(2022, 2027)):
            v = [x for x in r[b + 1:b + 13]]
            if all(isinstance(x, (int, float)) for x in v):
                SAI['saidi' if 'SAIDI' in r[0] else 'saifi'].setdefault(r[1].strip(), {})[y] = round(sum(v), 2)
SYS = {}
S = json.load(open(R / 'luma/system.json'))
y = None
for r in S:
    if str(r[0]).startswith('FY'):
        y = int(r[0][2:])
    for k in ('SAIDI', 'SAIFI'):
        v = [x for x in r if isinstance(x, (int, float))]
        if str(r[1]).startswith(k) and len(v) == 12:
            SYS.setdefault(k.lower(), {})[y] = round(v[-1], 2)          # the second row of a year is the running total, so the last one stays
assert SYS['saidi'][2025] == 1579.57 and SYS['saidi'][2026] == 1656.34, SYS                  # 2025 as printed by Metro on 2026-07-22; LUMA revised 2026 from 1,705.61 (July filing) to 1,656.34 (October)

# --- tax exempted, ten largest municipalities (DDEC, Informe Anual de Incentivos, tables 6) ---------------------------------------------------------------------
TAX = json.load(open('pipelines/boriken/tax.json'))
assert all(set(v) <= set(MUN) for v in TAX['mun'].values())

json.dump({
    'mun': {n: {k: M[k][n] for k in M} for n in MUN}, 'ref': {g: {k: M[k][g] for k in M} for g in ('PR', 'US', 'MS')},
    'pop': {'years': sorted(ISLAND), 'mun': {n: [P[n].get(y) for y in sorted(ISLAND)] for n in MUN}, 'total': [ISLAND[y] for y in sorted(ISLAND)]},
    'power': {'dist': {n: d for d, (_, m) in DIST.items() for n in m}, 'customers': {d: t for d, (t, _) in DIST.items()}, **SAI, 'system': SYS}, 'tax': TAX,
}, open(OUT, 'w'), ensure_ascii=False, separators=(',', ':'))
print(OUT, OUT.stat().st_size // 1024, 'KB', SYS, {d: SAI['saidi'].get(d) for d in DIST})
print({k: (M[k]['PR'], M[k]['US'], M[k]['MS'], min((v[k][0], n) for n, v in ((n, {k: M[k][n]}) for n in MUN) if v[k]), max((v[k][0], n) for n, v in ((n, {k: M[k][n]}) for n in MUN) if v[k])) for k in M})
