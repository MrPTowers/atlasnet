"""data/orgs.json: shape, dates and agreement between the files. No network."""
import json
import re

D = json.load(open('site/data/orgs.json'))
G = {g['id']: g for g in D['groups']}
MAP = {f['properties']['n'] for f in json.load(open('site/data/countries.json'))['features']}


def now(g):
    return {m['n'] for m in g['members'] if m['status'] == 'member' and not m['to']}


def test_groups_and_order():
    assert [g['id'] for g in D['groups']] == [g['id'] for g in json.load(open('pipelines/orgs/groups.json'))]


def test_rows():
    for g in D['groups']:
        for m in g['members']:
            assert m['n'] in MAP and m['src'].startswith('http') and m['status'] in ('member', 'observer', 'partner', 'suspended'), (g['id'], m)
            assert re.fullmatch(r'\d{4}(-\d\d){0,2}', m['from']) and (not m['to'] or m['to'] >= m['from']), (g['id'], m)
            assert 'quote' not in m
        cur = [m['n'] for m in g['members'] if not m['to']]
        assert len(cur) == len(set(cur)), g['id']


def test_votes_belong_to_members_and_add_up():
    for i in ('imf', 'wb', 'aiib', 'ndb'):
        r = G[i]['votes']['rows']
        assert set(r) <= now(G[i]) and 99.5 < sum(r.values()) < 100.5, i
    assert set(G['imf']['credit']['rows']) <= now(G['imf'])


def test_owner_decisions():
    assert {'Saudi Arabia', 'Indonesia'} <= now(G['brics']) and len(now(G['brics'])) == 11
    assert not any(m['n'] == 'Greenland' for m in G['imf']['members'])
    assert all(m['from'] == D['updated'][:4] for m in G['g77']['members'] if m.get('undated'))
    assert not set(G['wto']['outsiders']) & {m['n'] for m in G['wto']['members']}
