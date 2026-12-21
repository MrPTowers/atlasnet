"""Rebuild every region file (site/data/regions/<ISO3>.json) from public sources with the three region builders.

Usage: python -m pipelines.map.build_regions_all <ne_10m_admin_1_states_provinces.geojson> <us_counties_fips.geojson> <out site dir> <ISO3,ISO3,...>
  pilot countries      -> pipelines/elections/build_regions.py (Puerto Rico from the US county file)
  conflict-only files  -> pipelines/conflicts/regions.py (conflicts/generated_regions.json)
  everything else      -> pipelines/elections/build_regions_world.py
Names for the world builder come from <out site dir>/data/election-calendar.json if present, else site/data/election-calendar.json.
"""
import json
import os
import shutil
import subprocess
import sys
from collections import defaultdict

from pipelines.conflicts.regions import ne_codes, region_file

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
PILOT = ['USA', 'PRI', 'CAN', 'MEX', 'BRA', 'ARG', 'COL', 'CHL', 'PER', 'GBR', 'FRA', 'DEU', 'ITA', 'ESP', 'PRT', 'NLD', 'POL', 'SWE',
         'TUR', 'RUS', 'ZAF', 'NGA', 'KEN', 'IND', 'IDN', 'PHL', 'JPN', 'KOR', 'TWN', 'AUS']


def main(adm1, counties, site, wanted):
    out = os.path.join(site, 'data', 'regions')
    os.makedirs(out, exist_ok=True)
    work = os.path.join(site, '..', 'regions-work')
    os.makedirs(work, exist_ok=True)
    generated = set(json.load(open(os.path.join(ROOT, 'pipelines/conflicts/generated_regions.json'))))
    iso = os.path.join(ROOT, 'pipelines/economy/countries_iso.json')
    py = sys.executable
    pilot = [a for a in wanted if a in PILOT]
    gen = [a for a in wanted if a in generated and a not in PILOT]
    world = [a for a in wanted if a not in PILOT and a not in gen]
    if pilot:
        subprocess.run([py, os.path.join(ROOT, 'pipelines/elections/build_regions.py'), adm1, counties, iso, out, work, ','.join(pilot)], check=True)
    if world:
        cal = os.path.join(site, 'data', 'election-calendar.json')
        if not os.path.exists(cal):
            shutil.copy(os.path.join(ROOT, 'site/data/election-calendar.json'), cal)
        for f in ('economy.json', 'elections/index.json'):
            dst = os.path.join(site, 'data', f)
            if not os.path.exists(dst):
                os.makedirs(os.path.dirname(dst), exist_ok=True)
                shutil.copy(os.path.join(ROOT, 'site/data', f), dst)
        subprocess.run([py, os.path.join(ROOT, 'pipelines/elections/build_regions_world.py'), adm1, work, site, ','.join(world)], check=True)
    if gen:
        names = {r['iso3']: r['name'] for r in json.load(open(iso, encoding='utf-8')) if r.get('iso3')}
        by = defaultdict(list)
        for f in json.load(open(adm1, encoding='utf-8'))['features']:
            by[f['properties']['adm0_a3']].append(f)
        for a3 in gen:
            fs = [f for c in ne_codes(a3) for f in by.get(c, [])]
            d = region_file(fs, a3, names.get(a3, a3))
            json.dump(d, open(os.path.join(out, f'{a3}.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    kept = keep_ids(out, os.path.join(ROOT, 'site', 'data', 'regions'), wanted)
    print(f'pilot {len(pilot)}, world {len(world)}, conflict {len(gen)}; fallback ids kept from the previous files: {kept}')


def keep_ids(out, prev_dir, wanted):
    """Fallback ids (<ISO3>-<n>) depend on feature order, which changes between Natural Earth releases: a region whose name
    matches one in the previous file keeps that file's fallback id, so election and conflict data that point at it still work."""
    kept = 0
    for a3 in wanted:
        new_p, old_p = os.path.join(out, f'{a3}.json'), os.path.join(prev_dir, f'{a3}.json')
        if not (os.path.exists(new_p) and os.path.exists(old_p)) or os.path.samefile(new_p, old_p):
            continue
        new, old = json.load(open(new_p, encoding='utf-8')), json.load(open(old_p, encoding='utf-8'))
        by_name = {f['properties']['n']: f['properties']['id'] for f in old['features'] if f['properties']['id'].startswith(a3 + '-')}
        used = {f['properties']['id'] for f in new['features']}
        ch = False
        for f in new['features']:
            pid, want = f['properties']['id'], by_name.get(f['properties']['n'])
            if pid.startswith(a3 + '-') and want and want != pid and want not in used:
                used.discard(pid); used.add(want); f['properties']['id'] = want; ch = True; kept += 1
        if ch:
            json.dump(new, open(new_p, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    return kept


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4].split(','))
