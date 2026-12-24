"""Second step after build_countries.py: finer shapes for small countries, and overseas departments and special
municipalities as territories of their own (decided by MrPTowers, 2026-12-24).

Usage: python refine_small.py <countries.json> <ne_10m_admin_0_countries.geojson> <ne_10m_admin_1_states_provinces.geojson> <out countries.json>
- SPLIT: Natural Earth counts these as part of France and the Netherlands; they are cut out of them.
- Every country smaller than SMALL square degrees takes its outline from the 1:10m map (about 400 m precise): the 1:50m
  outlines, simplified, miss whole islands (Bequia, Carriacou) and most of others (Anguilla), which made them unclickable.
"""
import json, sys
from shapely import set_precision
from shapely.geometry import shape, mapping, MultiPolygon
from shapely.ops import unary_union
SMALL = 1.6
SPLIT = {'Guadeloupe': ('France', '312', 'FR-GP'), 'Martinique': ('France', '474', 'FR-MQ'), 'French Guiana': ('France', '254', 'FR-GF'),
         'Réunion': ('France', '638', 'FR-RE'), 'Mayotte': ('France', '175', 'FR-YT'),
         'Bonaire': ('Netherlands', None, 'NL-BQ1'), 'Saba': ('Netherlands', None, 'NL-BQ2'), 'St. Eustatius': ('Netherlands', None, 'NL-BQ3')}
polys = lambda g: list(g.geoms) if hasattr(g, 'geoms') else [g]


def fine(g, tol=0.004):
    s = set_precision(g.simplify(tol, preserve_topology=True), 0.001)
    p = [x for x in polys(s) if x.geom_type == 'Polygon' and not x.is_empty]
    return MultiPolygon(p) if len(p) > 1 else p[0]


def main(src, ten, adm, out):
    from build_names import REN
    d = json.load(open(src, encoding='utf-8'))
    F = {f['properties']['n']: f for f in d['features']}
    T = {}
    for f in json.load(open(ten, encoding='utf-8'))['features']:
        n = f['properties'].get('NAME'); T[REN.get(n, n)] = shape(f['geometry']).buffer(0)
    A = {}
    for f in json.load(open(adm, encoding='utf-8'))['features']:
        p = f['properties']; A.setdefault(p.get('iso_3166_2'), []).append(shape(f['geometry']).buffer(0)); A.setdefault((p.get('admin'), p.get('name')), []).append(shape(f['geometry']).buffer(0))
    for n, (own, iso, code) in SPLIT.items():
        g = A.get(code) or A.get((own, n)) or A.get((own, n.replace('St.', 'St'))) or A.get((own, n.replace('St.', 'Sint')))
        if not g: raise SystemExit(f'{n}: no shape for {code}')
        g = unary_union(g)
        o = shape(F[own]['geometry']); keep = [p for p in polys(o) if not p.intersects(g.buffer(0.05))]
        assert 0 < len(keep) < len(polys(o)) or n in ('Saba', 'St. Eustatius'), n
        F[own]['geometry'] = mapping(MultiPolygon(keep))
        big = g.area > SMALL
        s = set_precision(g.simplify(0.03), 0.01) if big else fine(g)
        c = max(polys(s), key=lambda p: p.area).representative_point()
        F[n] = {'type': 'Feature', 'properties': {'n': n, 'id': iso, 'c': [round(c.x, 2), round(c.y, 2)]}, 'geometry': mapping(s)}
    done = []
    for n, f in F.items():
        if n in SPLIT: continue
        g = shape(f['geometry'])
        if g.area >= SMALL: continue
        t = T.get(n)
        if t is None or t.bounds[2] - t.bounds[0] > 300: print('kept (no usable 1:10m shape):', n); continue
        f['geometry'] = mapping(fine(t)); done.append(n)
        c = f['properties']['c']
    d['features'] = list(F.values())
    s = json.dumps(d, ensure_ascii=False, separators=(',', ':')); open(out, 'w', encoding='utf-8').write(s)
    print(len(F), 'shapes,', len(done), 'refined,', len(s) // 1024, 'KB')


if __name__ == '__main__': main(*sys.argv[1:5])
