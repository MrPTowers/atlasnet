"""Conflict pipeline v2: one entry file per conflict (pipelines/conflicts/v2)."""
import copy
import glob
import json
import pathlib

from pipelines.conflicts.v2.build import check_entries, counted, merge

V = pathlib.Path(__file__).resolve().parents[1] / 'pipelines/conflicts/v2'
rec = lambda u, year, trail: {'ucdp': u, 'annual': {'year': '2025', 'deaths': year}, 'trailing': trail, 'period': 'Dec 2025–Nov 2026' if trail > year else '2025', 'src': f'https://ucdp.uu.se/conflict/{u}'}
CANDS = {'1': rec(1, 900, 100), '2': rec(2, 200, 50), '3': rec(3, 5, 30), '4': rec(4, 1, 2)}


def entry(i, ucdp, roles=('grey1', 'grey2'), **kw):
    side = lambda s, r: {'id': s, 'role': r, 'basis': 'x', 'basisSrc': 'https://b', 'parties': [{'name': s, 'n': None, 'kind': 'armed group', 'src': 'https://a'}]}
    return {'id': i, 'aliases': [], 'ucdp': ucdp, 'name': i, 'type': 'intrastate', 'countries': ['Mali'], 'centre': [0, 0], 'start': None, 'roots': None, 'phase': None, 'summary': 's',
            'summarySrc': ['https://a'], 'sides': [side('a', roles[0]), side('b', roles[1])], 'backers': [], 'support': [], 'casualties': [],
            'control': {'method': 'none', 'areas': []}, 'sources': ['https://a'], 'frozenBasis': None, 'checked': '2026-12-05', 'notes': None, **kw}


def test_deaths_are_summed_and_set_the_tier():
    tier, basis, records = counted(entry('m', [1, 2]), CANDS)
    assert (tier, basis['deaths'], basis['period']) == ('war', 1100, '2025')
    assert [r['deaths'] for r in records] == [900, 200]
    tier, basis, _ = counted(entry('m', [3]), CANDS)
    assert (tier, basis['deaths'], basis['period']) == ('minor', 30, 'Dec 2025–Nov 2026')


def test_out_of_scope_ends_unless_frozen():
    es = [entry('low', [4]), entry('occ', [4], frozenBasis={'text': 't', 'src': 'https://un'}), entry('big', [1, 2], aliases=['old'])]
    D, _ = merge(es, CANDS, {}, {'conflicts': [], 'ended': [{'id': 'old', 'endedMonth': '2026-01'}]}, '2026-12')
    assert [(c['id'], c['tier']) for c in D['conflicts']] == [('big', 'war'), ('occ', 'frozen')]
    assert [e['id'] for e in D['ended']] == ['low'] and D['aliases'] == {'old': 'big'}


def test_entry_checks():
    assert check_entries([entry('a', [1])]) == []
    assert any('already in' in e for e in check_entries([entry('a', [1]), entry('b', [1])]))
    assert any('come together' in e for e in check_entries([entry('a', [1], roles=('red', 'grey2'))]))
    two = copy.deepcopy(entry('a', [1]))
    for s in two['sides']:
        s['parties'][0]['n'] = 'Mali'
    assert any('two sides' in e for e in check_entries([two]))
    assert any('Wikipedia' in e for e in check_entries([entry('a', [1], start={'date': '2020', 'label': 'x', 'src': 'https://en.wikipedia.org/x'})]))


def test_entry_files():
    es = [json.load(open(p, encoding='utf-8')) for p in glob.glob(str(V / 'entries/*.json'))]
    assert len(es) >= 60 and check_entries(es) == []
    assert all(pathlib.Path(p).stem == json.load(open(p, encoding='utf-8'))['id'] for p in glob.glob(str(V / 'entries/*.json')))
