from pipelines.alliances.build_territories import territory_map

NE = {'features': [
    {'properties': {'NAME': 'Greenland', 'SOVEREIGNT': 'Denmark'}},
    {'properties': {'NAME': 'Puerto Rico', 'SOVEREIGNT': 'United States of America'}},
    {'properties': {'NAME': 'Palestine', 'SOVEREIGNT': 'Israel'}},
    {'properties': {'NAME': 'Denmark', 'SOVEREIGNT': 'Denmark'}}]}
REN = {'United States of America': 'United States'}
NAMES = {'Greenland', 'Denmark', 'Puerto Rico', 'United States', 'Palestine', 'Israel'}


def test_territories_map_to_sovereign():
    assert territory_map(NE, NAMES, REN) == {'Greenland': 'Denmark', 'Puerto Rico': 'United States'}


def test_disputed_never_inherit():
    assert 'Palestine' not in territory_map(NE, NAMES, REN)


# ---------- Task 2: validate / merge ----------
import copy
from pipelines.alliances.validate import validate
from pipelines.alliances.build import merge

CN = {'Turkey', 'Russia', 'China', 'India', 'Denmark'}


def ok():
    return {'updated': '2026-12-05', 'statusDefs': {}, 'territories': {},
            'groups': [{'id': 'nato', 'set': 'western', 'name': 'NATO', 'full': 'x', 'colour': '#3d7dff', 'hub': None,
                        'founded': '1949', 'purpose': 'p', 'purposeSrc': 'https://a',
                        'members': [{'n': 'Turkey', 'status': 'member', 'from': '1952-02-18', 'to': None, 'note': None, 'src': 'https://a'}]}]}


def row(d):
    return d['groups'][0]['members'][0]


def test_valid_minimal():
    assert validate(ok(), CN) == []


def test_unknown_country():
    d = ok(); row(d)['n'] = 'Atlantis'
    assert any('Atlantis' in e for e in validate(d, CN))


def test_bad_status():
    d = ok(); row(d)['status'] = 'applicant'
    assert validate(d, CN)


def test_missing_src():
    d = ok(); row(d)['src'] = ''
    assert validate(d, CN)


def test_from_after_to():
    d = ok(); row(d)['from'] = '2010'; row(d)['to'] = '2005'
    assert validate(d, CN)


def test_overlap_same_status():
    d = ok(); r = row(d); r['n'] = 'India'; r['from'] = '2001'
    d['groups'][0]['members'].append(dict(r, **{'from': '2005'}))
    assert validate(d, CN)


def test_hub_must_be_member():
    d = ok(); d['groups'][0]['hub'] = 'Russia'
    assert validate(d, CN)


def test_merge_keeps_meta_colour():
    meta = [{'id': 'nato', 'set': 'western', 'name': 'NATO', 'full': 'North Atlantic Treaty Organization', 'colour': '#3d7dff', 'hub': None}]
    part = {'groups': {'nato': {'founded': '1949', 'colour': '#000000', 'purpose': 'p', 'purposeSrc': 'https://a',
                                'members': copy.deepcopy(ok()['groups'][0]['members']), 'sources': []}}}
    out = merge([part], meta, {}, {'member': 'm'})
    assert out['groups'][0]['colour'] == '#3d7dff'
    assert out['groups'][0]['members'][0]['n'] == 'Turkey'


def test_year_month_dates_ok():
    d = ok(); row(d)['from'] = '2013-03'; row(d)['to'] = '2016-04'
    assert validate(d, CN) == []


def test_former_states_count_once():
    """rows with the same `as` (a former state) are one member, and unmapped members count"""
    from pipelines.alliances.build import current_members
    row = lambda **k: {'status': 'member', 'from': '1955', 'to': '1991', **k}
    g = {'members': [row(n='Poland'), row(n='Russia', **{'as': 'Soviet Union'}), row(n='Ukraine', **{'as': 'Soviet Union'})], 'unmapped': [row(name='East Germany', to='1990')]}
    assert current_members(g, 1980) == ['East Germany', 'Poland', 'Soviet Union']
    assert current_members(g, 1990) == ['Poland', 'Soviet Union']


def test_v2_files_valid():
    """every researched group passes the v2 checks and has a groups.json entry"""
    import importlib.util, json, pathlib
    a = pathlib.Path(__file__).resolve().parents[1] / 'pipelines/alliances'
    sp = importlib.util.spec_from_file_location('v2val', a / 'v2/validate.py'); v = importlib.util.module_from_spec(sp); sp.loader.exec_module(v)
    names = set((a / 'country_names.txt').read_text(encoding='utf-8').split('\n')) - {''}
    ids = {g['id'] for g in json.loads((a / 'groups.json').read_text(encoding='utf-8'))}
    for p in (a / 'v2/out').glob('*.json'):
        assert v.check(json.loads(p.read_text(encoding='utf-8')), p.name, names, ids)[0] == [], p.name
