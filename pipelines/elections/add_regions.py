"""Region shapes that Natural Earth lacks, merged into site/data/regions/ and v2/regions_index.json (issues #6 and #17).

Usage: python3 pipelines/elections/add_regions.py <raw dir> [site dir]      (needs shapely; downloads into <raw dir> once)
  Tunisia: Ariana (cut out of Manouba); Tanzania: Songwe (cut out of Mbeya); Seychelles: Ile Perseverance; Åland: five municipalities
    -> geoBoundaries (gbOpen), pinned to one snapshot
  Guadeloupe, Martinique, French Guiana, Réunion: communes -> geo.api.gouv.fr (IGN), Etalab licence
Run it after pipelines.map.build_regions_all, which rewrites the four older files without these shapes. Running it twice changes nothing.
`credit` in a region file is shown in the results legend (OpenStreetMap's licence asks for it).
"""
import json, os, sys, urllib.request
from shapely import coverage_simplify, set_precision
from shapely.geometry import MultiPolygon, mapping, shape
from shapely.geometry.polygon import orient

RAW = sys.argv[1]; HERE = os.path.dirname(os.path.abspath(__file__))
SITE = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, '..', '..', 'site')
IDX = f'{HERE}/v2/regions_index.json'
GB = 'https://www.geoboundaries.org/data/snapshots/1c423398df24ddf6e730b116567d2181c9782778d0459c3f3b76ca2f9f12b6bc/gbOpen/{0}/{1}/geoBoundaries-{0}-{1}.geojson'
FR = 'https://geo.api.gouv.fr/departements/{}/communes?format=geojson&geometry=contour&fields=nom,code'
OSM = '© OpenStreetMap contributors (ODbL), via geoBoundaries'
ADD = {  # file: (source, level, tolerance, credit, {name in the source: (region id, name, region it is cut out of)})
    'TUN': ('TUN', 'ADM1', .01, 'Ariana: ' + OSM, {'Ariana': ('TN-12', 'Ariana', 'TN-14')}),
    'TZA': ('TZA', 'ADM1', .02, 'Songwe: National Bureau of Statistics of Tanzania (CC BY 4.0), via geoBoundaries', {'Songwe': ('TZ-31', 'Songwe', 'TZ-14')}),
    'SYC': ('SYC', 'ADM3', .0005, 'Ile Persévérance: National Bureau of Statistics of Seychelles (CC BY 4.0), via geoBoundaries', {'Perseverance Island': ('SC-26', 'Ile Persévérance', None)}),
    'ALA': ('FIN', 'ADM3', .003, 'Finström, Geta, Hammarland, Saltvik, Sund: ' + OSM, {n: (f'ALA-{12 + i}', n, None) for i, n in enumerate(['Finström', 'Geta', 'Hammarland', 'Saltvik', 'Sund'])})}
FRENCH = {'GLP': ('Guadeloupe', '971'), 'MTQ': ('Martinique', '972'), 'GUF': ('French Guiana', '973'), 'REU': ('Réunion', '974')}


def load(url, name):
    f = os.path.join(RAW, name)
    if not os.path.exists(f):
        os.makedirs(RAW, exist_ok=True); urllib.request.urlretrieve(url, f)
    return json.load(open(f, encoding='utf-8'))['features']


def polys(g):
    """The polygons of a geometry, slivers left out."""
    p = [x for x in (g.geoms if hasattr(g, 'geoms') else [g]) if x.geom_type == 'Polygon' and not x.is_empty]
    big = max(x.area for x in p)
    return [orient(x, sign=-1.0) for x in p if x.area > big / 500]


def feature(rid, name, g, digits):
    p = polys(set_precision(g.buffer(0), 10 ** -digits)); g = MultiPolygon(p) if len(p) > 1 else p[0]; c = g.representative_point()
    return {'type': 'Feature', 'properties': {'id': rid, 'n': name, 'c': [round(c.x, 3), round(c.y, 3)]},
            'geometry': json.loads(json.dumps(mapping(g)), parse_float=lambda s: round(float(s), digits))}


def save(a3, d):
    d['features'] = [f for f in d['features'] if shape(f['geometry']).area > 0]
    json.dump(d, open(f'{SITE}/data/regions/{a3}.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print(a3, len(d['features']), 'regions', os.path.getsize(f'{SITE}/data/regions/{a3}.json') // 1024, 'KB')


def main():
    idx = json.load(open(IDX, encoding='utf-8'))
    for a3, (src, level, tol, credit, new) in ADD.items():
        d = json.load(open(f'{SITE}/data/regions/{a3}.json', encoding='utf-8')); by = {f['properties']['id']: f for f in d['features']}
        G = {f['properties']['shapeName']: shape(f['geometry']).buffer(0) for f in load(GB.format(src, level), f'{src}-{level}.geojson') if f['properties']['shapeName'] in new}
        for (n, g) in zip(G, coverage_simplify([G[n] for n in G], tol)):
            rid, name, host = new[n]
            if rid in by: continue  # already merged
            for q, f in by.items():
                if q != host: g = g.difference(shape(f['geometry']).buffer(0))
            by[rid] = feature(rid, name, g, 4 if a3 == 'SYC' else 3)
            if host:
                p = by[host]['properties']; by[host] = feature(host, p['n'], shape(by[host]['geometry']).buffer(0).difference(g), 3)
            idx[a3]['regions'] = [r for r in idx[a3]['regions'] if r['id'] != rid] + [{'id': rid, 'name': name, 'also': []}]
        d['features'] = list(by.values()); d['credit'] = credit
        save(a3, d)
    for a3, (country, dep) in FRENCH.items():
        fs = sorted(load(FR.format(dep), f'com{dep}.json'), key=lambda f: f['properties']['code'])
        gs = coverage_simplify([shape(f['geometry']).buffer(0) for f in fs], .01 if a3 == 'GUF' else .0015)
        save(a3, {'type': 'FeatureCollection', 'country': country, 'credit': 'Communes: IGN, via geo.api.gouv.fr (Licence Ouverte)',
                  'features': [feature(f['properties']['code'], f['properties']['nom'], g, 3) for f, g in zip(fs, gs)]})
        idx[a3] = {'country': country, 'iso3': a3, 'regions': [{'id': f['properties']['code'], 'name': f['properties']['nom'], 'also': []} for f in fs]}
    for a3, country in (('MYT', 'Mayotte'), ('BES-BON', 'Bonaire'), ('BES-SAB', 'Saba'), ('BES-EUX', 'St. Eustatius')):
        idx[a3] = {'country': country, 'iso3': a3, 'regions': []}  # national results only
    json.dump(idx, open(IDX, 'w', encoding='utf-8'), ensure_ascii=False, indent=IND)


IND = 1 if open(IDX, encoding='utf-8').read(3)[1] == '\n' else None
if __name__ == '__main__':
    main()
