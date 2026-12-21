"""City labels (site/data/cities.json) and the country name list (site/data/country-names.json).

Usage: python build_places_lists.py <ne_10m_populated_places_simple.geojson> <site dir>
Source: Natural Earth 1:10m populated places (public domain).
cities.json = [[name, lat, lng, tier], ...]: tier 1 names show from mid zoom, tier 0 only close in (the page drops overlapping labels).
  tier 1: national capitals, scalerank <= 3, or scalerank 4 with pop_max >= 400,000
  tier 0: other scalerank <= 4 places with pop_max >= 150,000
country-names.json = the sorted names of <site>/data/countries.json.
"""
import json
import sys

SRC, SITE = sys.argv[1:3]
P = [f['properties'] for f in json.load(open(SRC, encoding='utf-8'))['features']]
rows, seen = [], set()
for tier, test in ((1, lambda p: p['adm0cap'] == 1 or p['scalerank'] <= 3 or (p['scalerank'] <= 4 and p['pop_max'] >= 400000)),
                   (0, lambda p: p['scalerank'] <= 4 and p['pop_max'] >= 150000)):
    for p in sorted(P, key=lambda p: -p['pop_max']):
        k = (p['name'], round(p['latitude'], 2), round(p['longitude'], 2))
        if k in seen or not test(p):
            continue
        seen.add(k)
        rows.append([p['name'], round(p['latitude'], 2), round(p['longitude'], 2), tier])
json.dump(rows, open(f'{SITE}/data/cities.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
names = sorted(f['properties']['n'] for f in json.load(open(f'{SITE}/data/countries.json', encoding='utf-8'))['features'])
json.dump(names, open(f'{SITE}/data/country-names.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print(len(rows), 'cities:', sum(r[3] for r in rows), 'tier 1;', len(names), 'country names')
