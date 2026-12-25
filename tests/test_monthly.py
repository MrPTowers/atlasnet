"""Monthly runs: what watch.py reports, the safety limits, and the carried-over indicators. No network."""
import copy
import json
import pathlib
import sys

R = pathlib.Path(__file__).resolve().parents[1]
for p in ('pipelines/monthly', 'pipelines/economy'):
    sys.path.insert(0, str(R / p))
import check as C  # noqa: E402
import economy as E  # noqa: E402
import people_build as B  # noqa: E402
import watch as T  # noqa: E402

POL = json.load(open(R / 'site/data/politics.json', encoding='utf-8'))['countries']
CAL = json.load(open(R / 'site/data/election-calendar.json', encoding='utf-8'))['countries']
ECO = json.load(open(R / 'site/data/economy.json', encoding='utf-8'))
PPL = json.load(open(R / 'site/data/people.json', encoding='utf-8'))


def test_names_match_across_spellings():
    assert T.named('Keir Starmer', T.norm('Prime Minister Sir Keir STARMER'))
    assert T.named('Bárður á Steig Nielsen', T.norm('Bardur a Steig Nielsen'))
    assert T.named('Abdulla bin Hasan AlNuaimi', T.norm('Abdulla Hasan'))
    assert not T.named('Keir Starmer', T.norm('Rishi Sunak'))


def test_list_rows_go_to_the_right_country():
    t = '{|\n|-\n! {{flag|Czech Republic}}\n| [[Petr Pavel]]\n|-\n| {{flagcountry|Republic of the Congo}} || [[Denis Sassou Nguesso]]\n|-\n| [[Democratic Republic of the Congo]] || [[Félix Tshisekedi]]\n|}'
    r = T.rows_of(t, POL)
    assert 'pavel' in r['Czechia'] and 'sassou' in r['Congo'] and 'tshisekedi' in r['DR Congo']


def test_a_known_difference_is_reported_once():
    e = {'office': {}, 'source': {}, 'chamber': {}, 'vote': {}, 'dates': {}}
    old = {**e, 'office': {'Peru|Defence': ['A', 'row']}, 'source': {'Peru|Health|B|u': True, 'Chad|Health|D|u': False}, 'chamber': {'Peru|Senate': ['X (3)']}, 'vote': {'Peru|a|b|c|AWAIT_CERT': ''}}
    assert T.differences(old, old) == {}
    now = {'office': {'Peru|Defence': ['A', 'new row']}, 'source': {'Peru|Health|B|u': False, 'Chad|Health|D|u': False},
           'chamber': {'Peru|Senate': ['X (2)'], 'Chad|Senate': ['Y (1)']}, 'vote': {'Peru|a|b|c|REFRESH_POLITICS': 'held'}}
    d = T.differences(now, old)
    assert list(d) == ['Peru'] and [x.split(':')[0] for x in d['Peru']] == ['office', 'source', 'chamber', 'vote']


def changed(f):
    n = copy.deepcopy(POL); f(n); return C.politics(POL, n, None, {'Spain': {'text': 'The minister ' + POL['Spain']['cabinet'][0]['name'] + ' and the workers.'}})


def test_politics_checks():
    assert C.politics(POL, POL, set(), {}) == ([], [], [], [])

    def minister(n): n['Spain']['cabinet'][0]['name'] = 'Someone Else'
    err, stop, L, stale = changed(minister)
    assert not err and not stop and len(L) == 1 and 'Someone Else' in L[0] and 'Spain' in stale[0]

    def seat(n):
        h = n['Spain']['chambers'][0]; h['parties'][0]['seats'] += 1; h['sourceType'] = 'wikipedia'
    assert 'official source' in changed(seat)[0][0]

    def official(n):
        h = n['Spain']['chambers'][0]; h['parties'][0]['seats'] += 1; h['sourceType'] = 'official'
    assert changed(official)[0] == []

    def empty(n): n['Spain']['leaders']['headOfGovernment']['name'] = None
    assert 'empty' in changed(empty)[0][0]

    def many(n):
        for c in list(n)[:C.MAX_POLITICS + 1]: n[c]['ruling'] = 'x'
    assert changed(many)[1]

    def gone(n): del n['Spain']
    assert changed(gone)[1]
    n = copy.deepcopy(POL); minister(n)
    assert C.politics(POL, n, {'France'}, {})[0]  # not on the watch list


def test_calendar_check():
    assert C.calendar(CAL, CAL) == ([], [])
    n = copy.deepcopy(CAL); k = next(c for c in n if n[c]['elections'] and n[c]['elections'][0].get('last')); n[k]['elections'][0]['last']['certified'] = '2030-01-01'
    stop, L = C.calendar(CAL, n)
    assert not stop and 'certified 2030-01-01' in L[0]
    del n[k]
    assert C.calendar(CAL, n)[0]


def test_ship_traffic(monkeypatch, tmp_path):
    old = json.load(open(R / 'site/data/trade-traffic.json', encoding='utf-8'))
    new = copy.deepcopy(old); new['points']['suez']['now'] = old['points']['suez']['now'] / 2
    assert len(E.compare_traffic(old, old)) == 1 and 'suez' in E.compare_traffic(old, new)[1]
    monkeypatch.setattr(E, 'W', tmp_path)
    monkeypatch.setattr(E, 'run', lambda name, *a: (tmp_path / 'traffic.log').write_text('PortWatch: down') and False)
    ok, lines = E.traffic()  # a failure keeps the published file and is reported
    assert not ok and 'PortWatch: down' in lines[0]


def test_economy_limits():
    assert E.compare(ECO, ECO)[0] == [] and E.compare_people(PPL, PPL)[0] == []
    n = copy.deepcopy(ECO); names = [c for c in n['countries'] if 'gdp' in n['countries'][c]['s']]
    n['countries'][names[0]]['s']['gdp']['v'][0] *= 1000
    stop, L = E.compare(ECO, n)
    assert not stop and any(names[0] + ' gdp' in x for x in L)
    for c in names[:15]: del n['countries'][c]['s']['gdp']
    assert any('gdp lost 15' in s for s in E.compare(ECO, n)[0])
    n = copy.deepcopy(ECO)
    for c in n['countries'].values():
        for s in c['s'].values(): s['v'] = [v and v * 10 for v in s['v']]
    assert E.compare(ECO, n)[0]
    p = copy.deepcopy(PPL)
    for c in p['countries'].values():
        if 'gini' in c: c['gini']['l'][0] *= 2
    assert any(s.startswith('gini') for s in E.compare_people(PPL, p)[0])


def test_a_new_year_shifts_the_window():
    n = copy.deepcopy(ECO); n['years'] = [y + 1 for y in n['years']]
    for c in n['countries'].values():
        for s in c['s'].values(): s['v'] = s['v'][1:]
    n['agg'] = {r: {k: v[1:] for k, v in a.items()} for r, a in n['agg'].items()}
    stop, L = E.compare(ECO, n)
    assert not stop and any(x.startswith('- past values: 0 of') for x in L)


def test_hand_made_indicators_are_kept():
    old = {'y0': 2016, 'countries': {'A': {'wtop1': {'l': [30, 2022, 1], 'v': [20, None, 22, 23]}}, 'B': {'wtop1': {'l': [31, 2020, 0]}}}}
    assert B.kept(old, 'wtop1', 2017, 2026) == {'A': {'l': [30, 2022, 1], 'v': [None, 22, 23]}, 'B': {'l': [31, 2020, 0]}}


def test_infobox_groups():
    import infobox as I
    t = """{{Infobox legislature
| name = X
| political_groups1 = '''Government (12)'''
* {{Color box|#FF0000}} [[Labour Party (X)|Labour]] (12)<ref>{{cite|a=(99)}}</ref>
'''Opposition (3)'''
* {{Party legend|Greens|3}}
{{X Parliament political groups}}
| last_election = 2025 (7)
}}"""
    assert I.templates(I.field(t)) == ['X Parliament political groups']
    g = I.groups(t, {'Template:X Parliament political groups': '* [[Vacant]] (1)<noinclude>(88)</noinclude>'})
    assert g[0] == 'Government (12)' and 'Labour (12)' in g[1] and g[2] == 'Opposition (3)' and g[3].endswith('Greens 3') and g[4] == 'Vacant (1)' and len(g) == 5


def test_election_dates():
    t = '==January==\n* 16 January: [[Elections in Nigeria|Nigeria]], [[a|President]]<ref>x</ref>\n* 25 January:\n** [[Elections in Niger|Niger]], [[b|Parliament]]\n==Unknown==\n* [[Elections in Ivory Coast|Ivory Coast]], Senate'
    assert T.election_dates(t, POL) == {'Nigeria': ['16 January: Nigeria, President'], 'Niger': ['25 January: Niger, Parliament'], "Côte d'Ivoire": ['Unknown: Ivory Coast, Senate']}


def test_overseas_figures_survive_an_outage(tmp_path, monkeypatch, capsys):
    import overseas_merge as O
    calls = []

    def down(u, **k):
        calls.append(u); raise OSError('HTTP Error 500')
    monkeypatch.setattr(O.urllib.request, 'urlopen', down); monkeypatch.setattr(O.time, 'sleep', lambda s: None)
    n = copy.deepcopy(ECO)
    for t in [*O.FR, *O.NL]: del n['countries'][t]
    f = tmp_path / 'e.json'; f.write_text(json.dumps(n), encoding='utf-8')
    O.main(f)
    assert json.loads(f.read_text(encoding='utf-8'))['countries'] == ECO['countries']
    assert capsys.readouterr().out.count('KEPT') == 8 and len(calls) == 10
    v = ECO['countries']['Réunion']['s']['gdp']['v']
    assert O.kept(ECO, 'Réunion', ECO['years'][0] + 1)['s']['gdp']['v'] == v[1:]


def test_a_call_is_tried_again(monkeypatch):
    import io
    import overseas_merge as O
    r = [OSError('500'), OSError('500'), io.BytesIO(b'{"a": 1}')]

    def flaky(u, **k):
        x = r.pop(0)
        if isinstance(x, Exception): raise x
        return x
    monkeypatch.setattr(O.urllib.request, 'urlopen', flaky); monkeypatch.setattr(O.time, 'sleep', lambda s: None)
    assert O.get('x') == {'a': 1}


def test_report_names_new_trade_figures():
    n = copy.deepcopy(ECO); p = n['countries']['Germany']['partners']; p['year'] += 1; p['totX'] *= 3
    stop, L = E.compare(ECO, n)
    assert not stop and any('newer figures for 1 countries' in x and 'Germany totX' in x for x in L)
