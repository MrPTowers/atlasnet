"""Land data of ATLAS - Borikén -> boriken/data/land.json

    .venv/bin/python -m pipelines.boriken.land

Needs git-ignored raw/boriken/land/:
  t88.pdf      USDA Census of Agriculture 2022, Puerto Rico, table 88 (www.nass.usda.gov/sites/default/files/publications/agcensus/2022/Full_Report/Outlying_Areas/Puerto_Rico/st72_4_088_088.pdf)
  anp.geojson  protected areas on land, December 2018 (PACAT), Planning Board: sigejp.pr.gov/server/rest/services/Advisory_Maps/Datos_Generales/MapServer/5 (query, f=geojson)
  tl.zip       US Census, military land 2024 (www2.census.gov/geo/tiger/TIGER2024/MIL/tl_2024_us_mil.zip)
  npl.json     toxic sites on the EPA's National Priorities List (ArcGIS layer Superfund_National_Priorities_List_(NPL)_Sites_with_Status_Information, where=State='Puerto Rico')
  ../acs/b21001.dat  US Census ACS 2020-2024, veterans among adults (cut down to Puerto Rico, its municipalities, the US and Mississippi)
Farms are counted where most of their produce is sold from, and their land with them, so a small municipality can show more farmland than it has."""
import html
import io
import json
import re
import subprocess
import unicodedata
import zipfile
from pathlib import Path

import shapefile
from shapely import clip_by_rect, make_valid
from shapely.geometry import shape
from shapely.ops import unary_union

from pipelines.boriken.map import KX, polys, px, read

R, OUT = Path('raw/boriken/land'), Path('boriken/data/land.json')
KM2 = 111.32 * 110.68          # square degrees (longitude x cos) -> km2 at this latitude
CUERDA = .0039304              # km2

mun = {r['NAME']: (g, r['ALAND'] / 1e6) for r, g in read('cb_2024_us_county_500k', lambda r: r['STATEFP'] == '72')}


def table88():
    """municipality -> {row: number}; a dash is zero, (D) is withheld by the USDA"""
    out, cols, last = {}, None, ''
    text = subprocess.run(['pdftotext', '-layout', str(R / 't88.pdf'), '-'], capture_output=True, text=True, check=True).stdout
    names = sorted(mun, key=len, reverse=True)
    for ln in text.splitlines():
        if re.match(r'\s+Item\s', ln):
            head = ln.split('Item', 1)[1]
            cols = [m.group(0) for m in re.finditer('Puerto Rico|' + '|'.join(map(re.escape, names)), head)]
            assert not re.sub('Puerto Rico|' + '|'.join(map(re.escape, names)), '', head).strip(), head
            if 'Sabana Grande' not in cols and 'Río Grande' in cols:        # printed over two lines
                cols.insert(cols.index('Río Grande') + 1, 'Sabana Grande')
        for key, pat in (('farms', r' Farms \.+number'), ('land', r' Land in farms \.+ *cuerdas'), ('sales', None)):
            if pat and cols and re.match(pat, ln):
                v = re.findall(r'\(D\)|[\d,]+(?:\.\d+)?|(?<= )-(?= |$)', re.split(r'number|cuerdas', ln, maxsplit=1)[1])
                assert len(v) == len(cols), (ln, cols)
                for c, x in zip(cols, v):
                    out.setdefault(c, {})[key] = None if x == '(D)' else 0 if x == '-' else int(x.replace(',', ''))
    return out


def veterans():
    L = [l.rstrip('\n').split('|') for l in open('raw/boriken/acs/b21001.dat')]
    T = {r[0]: dict(zip(L[0][1:], map(lambda v: float(v) if v else 0, r[1:]))) for r in L[1:]}
    ids = {n: '0500000US' + v['id'] for n, v in json.load(open('boriken/data/map.json'))['mun'].items()}
    o = {}
    for n, g in {**ids, 'PR': '0400000US72', 'US': '0100000US', 'MS': '0400000US28'}.items():
        r = T[g]
        b, v, mb, mv = r['B21001_E001'], r['B21001_E002'], max(0, r['B21001_M001']), max(0, r['B21001_M002'])
        d = mv ** 2 - (v / b * mb) ** 2
        o[n] = [round(100 * v / b, 1), round(100 * (d if d > 0 else mv ** 2 + (v / b * mb) ** 2) ** .5 / b, 1), int(v)]
    assert sum(o[n][2] for n in ids) == o['PR'][2]
    return o


def plain(s):
    return unicodedata.normalize('NFD', html.unescape(s)).encode('ascii', 'ignore').decode().lower()


def iso(d):
    return f'{d[6:]}-{d[:2]}-{d[3:5]}' if d else None


def main():
    farm = table88()
    pr = farm.pop('Puerto Rico')
    assert len(farm) == 78 and sum(x['farms'] for x in farm.values()) == pr['farms']
    areas = []
    for f in json.load(open(R / 'anp.geojson'))['features']:
        p = f['properties']
        areas.append((p['NAME'].strip(), (re.match(r'\d{4}', p['YEAR_ESTAB'] or '') or [None])[0], p['Shape.STArea()'] / 1e6, make_valid(shape(f['geometry']))))
    karst = lambda n: n.startswith('Zona de Conservación del Carso')
    allp, strict = unary_union([a[3] for a in areas]), unary_union([a[3] for a in areas if not karst(a[0])])
    hit = {k: {n: clip_by_rect(u, *g.bounds).intersection(g).area for n, (g, _) in mun.items()} for k, u in (('all', allp), ('strict', strict))}      # clipped first: 50 times faster
    whole = sum(g.area for g, _ in mun.values())

    def flat(g):
        return [g] if g.geom_type == 'Polygon' else [q for p in getattr(g, 'geoms', []) for q in flat(p)]

    def simple(g, t=.0004):
        return [r for p in flat(g.simplify(t)) for r in polys(p) if len(r) > 6]
    out = {
        'farm': {n: [x['farms'], x['land'], None if x['land'] is None else round(100 * x['land'] * CUERDA / mun[n][1], 1)] for n, x in sorted(farm.items())},
        'farmPR': [pr['farms'], pr['land'], 21.9],                        # 21.9% is the census's own share
        'vets': veterans(),
        'share': {n: [round(100 * hit[k][n] / g.area, 1) for k in hit] for n, (g, _) in sorted(mun.items())}, 'sharePR': [round(100 * sum(v.values()) / whole, 1) for v in hit.values()],
        'areas': [{'n': n, 'y': y, 'km': round(km, 1), **({'k': 1} if karst(n) else {}), 'r': simple(g)} for n, y, km, g in sorted(areas, key=lambda a: -a[2]) if km > .02],
        'toxic': [], 'mil': [],
    }
    for f in json.load(open(R / 'npl.json'))['features']:
        a = f['attributes']
        here = next(n for n in mun if plain(n) == plain(a['County']))
        out['toxic'].append({'id': a['Site_EPA_ID'], 'n': html.unescape(a['Site_Name']), 'm': here, 'p': px(a['Longitude'], a['Latitude']), 'l': iso(a['Listing_Date']), 'd': iso(a['Deletion_Date']),
                             'u': f"https://cumulis.epa.gov/supercpad/cursites/csitinfo.cfm?id={a['SEMS_ID']:07d}"})
    with zipfile.ZipFile(R / 'tl.zip') as z:
        base = next(x for x in z.namelist() if x.endswith('.shp'))[:-4]
        rd = shapefile.Reader(shp=io.BytesIO(z.read(base + '.shp')), dbf=io.BytesIO(z.read(base + '.dbf')), encoding='utf-8')
        for x in rd.iterShapeRecords():
            b = x.shape.bbox
            if -68 < b[0] < -65 and 17.5 < b[1] < 18.7:
                out['mil'].append({'n': x.record['FULLNAME'], 'km': round(x.record['ALAND'] / 1e6, 1), 'r': simple(shape(x.shape.__geo_interface__), .0002)})
    json.dump(out, open(OUT, 'w'), ensure_ascii=False, separators=(',', ':'))
    print(OUT.stat().st_size // 1024, 'KB; protected', out['sharePR'], 'areas', len(out['areas']), 'veterans', out['vets']['PR'], out['vets']['US'], sorted(((v[0], n) for n, v in out['vets'].items()), reverse=True)[:4], 'mil', [(m['n'], m['km']) for m in out['mil']])


if __name__ == '__main__':
    main()
