"""pipelines/elections/build_regions_world.py: Crimea (UA-43) and Sevastopol (UA-40) end up in UKR.json even though Natural Earth files
them under Russia (Conflict mode's control areas use those ids; issue #18). Runs the builder on a tiny synthetic admin-1 file."""
import json, subprocess, sys, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
SCRIPT = ROOT / 'pipelines' / 'elections' / 'build_regions_world.py'


def sq(x, y, d=1.0):
    return {'type': 'Polygon', 'coordinates': [[[x, y], [x, y + d], [x + d, y + d], [x + d, y], [x, y]]]}


def feat(a3, iso, name, geom):
    return {'type': 'Feature', 'geometry': geom, 'properties': {'adm0_a3': a3, 'iso_3166_2': iso, 'name': name}}


def run(tmp_path):
    ne = tmp_path / 'admin1.geojson'
    ne.write_text(json.dumps({'type': 'FeatureCollection', 'features': [
        feat('UKR', 'UA-30', 'Kiev City', sq(30, 50)),
        feat('UKR', 'UA-65', 'Kherson', sq(33, 46)),
        feat('RUS', 'UA-43', 'Crimea', sq(34, 44.5)),
        feat('RUS', 'UA-40', 'Sevastopol', sq(33.4, 44.4, 0.3)),
        feat('RUS', 'RU-MOS', 'Moskovskaya', sq(37, 55)),
        feat('RUS', 'RU-TVE', "Tver'", sq(35, 57))]}), encoding='utf-8')
    site, work = tmp_path / 'site', tmp_path / 'work'
    (site / 'data' / 'regions').mkdir(parents=True)
    (site / 'data' / 'elections').mkdir()
    work.mkdir()
    pres = [{'direct': True, 'type': 'presidential'}]
    (site / 'data' / 'election-calendar.json').write_text(json.dumps({'countries': {
        'Ukraine': {'iso3': 'UKR', 'elections': pres}, 'Russia': {'iso3': 'RUS', 'elections': pres}}}), encoding='utf-8')
    (site / 'data' / 'economy.json').write_text(json.dumps({'countries': {}}), encoding='utf-8')
    (site / 'data' / 'elections' / 'index.json').write_text('{}', encoding='utf-8')
    r = subprocess.run([sys.executable, str(SCRIPT), str(ne), str(work), str(site)], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    load = lambda a3: json.loads((site / 'data' / 'regions' / f'{a3}.json').read_text(encoding='utf-8'))
    return load('UKR'), load('RUS'), json.loads((work / 'regions_index.json').read_text(encoding='utf-8'))


def test_crimea_and_sevastopol_in_ukraine(tmp_path):
    ukr, rus, index = run(tmp_path)
    ids = {f['properties']['id']: f['properties']['n'] for f in ukr['features']}
    assert ids == {'UA-30': 'Kiev City', 'UA-65': 'Kherson', 'UA-43': 'Crimea', 'UA-40': 'Sevastopol'}
    assert {r['id'] for r in index['UKR']['regions']} == set(ids)


def test_other_countries_unchanged(tmp_path):
    ukr, rus, index = run(tmp_path)
    # Russia's own file is untouched by the Ukraine rule (it still holds what Natural Earth lists under it)
    assert {f['properties']['id'] for f in rus['features']} == {'UA-43', 'UA-40', 'RU-MOS', 'RU-TVE'}
