"""Economic blocs mode: made-up data on desktop and phone, plus the shipped file. Needs the local server on :8765 (tests/run.sh starts it).
Run `-k desktop`, `-k phone`, `-k "missing or shipped"` as separate processes."""
import json
import pytest
from playwright.sync_api import sync_playwright

URL = 'http://localhost:8765/index.html'
ARGS = ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist']


def m(n, a, b=None, status='member', **k):
    return {'n': n, 'status': status, 'from': a, 'to': b, 'src': 'https://s', **k}


def g(id, set_, name, members, colour='#ff7a3d', **k):
    return {'id': id, 'set': set_, 'name': name, 'full': name + ' full', 'colour': colour, 'founded': '1960', 'purpose': 'P.', 'purposeSrc': 'https://p',
            'sources': ['https://s'], 'gaps': 'One gap.', 'members': members, **k}


FIX = {'updated': '2026-12-26', 'statusDefs': {'member': 'Org member.', 'observer': 'Org observer.', 'partner': 'Org partner.', 'suspended': 'x'}, 'groups': [
    g('brics', 'south', 'BRICS', [m('Brazil', '2009'), m('Russia', '2009'), m('China', '2009'), m('Kazakhstan', '2025', status='partner')], founded='2009'),
    g('g77', 'south', 'G77', [m('Brazil', '1964'), m('Angola', '2026', undated=True, note='Unknown year.')], '#c9a04a', undatedNote='Joining years unknown.'),
    g('imf', 'finance', 'IMF', [m('United States', '1945'), m('France', '1945'), m('Argentina', '1956'), m('Denmark', '1946'), m('Cuba', '1946', '1964')], '#6fa8ff',
      votes={'asOf': '2026-11', 'src': 'https://v', 'rows': {'United States': 16.5, 'France': 4.0, 'Argentina': .66}},
      credit={'asOf': '2026-11', 'src': 'https://c', 'rows': {'Argentina': 57e9, 'France': 1e6}}),
    g('wto', 'finance', 'WTO', [m('France', '1995'), m('Algeria', '1995', status='observer')], '#8f7dff', founded='1995', outsiders=['North Korea']),
    g('g7', 'finance', 'G7', [m('France', '1975'), m('United States', '1975'), m('Russia', '1998', '2014')], '#3d8bff', founded='1975'),
    g('old', 'south', 'Old', [m('Poland', '1949', '1991-06-28'), m('Russia', '1949', '1991-06-28', **{'as': 'Soviet Union'}), m('Ukraine', '1949', '1991-06-28', **{'as': 'Soviet Union'})], ended='1991-06-28', founded='1949',
      unmapped=[{'name': 'East Germany', 'status': 'member', 'from': '1950', 'to': '1990'}])]}


@pytest.fixture(scope='module')
def browser():
    with sync_playwright() as p:
        b = p.chromium.launch(args=ARGS)
        yield b
        b.close()


def boot(browser, vp=None, data=FIX, status=200, **k):
    pg = browser.new_context(viewport=vp or {'width': 1440, 'height': 900}, **k).new_page()
    if data:
        pg.route('**/data/orgs.json', lambda r: r.fulfill(status=status, body=json.dumps(data), content_type='application/json'))
    pg.errors = []
    pg.on('pageerror', lambda e: pg.errors.append(str(e)))
    pg.goto(URL)
    pg.wait_for_function('window.__atlas&&__atlas.S.booted', timeout=90000)
    pg.select_option('#mode', 'org')
    pg.wait_for_function('__atlas.org.loaded()')
    return pg


@pytest.fixture(scope='module')
def shared(browser):
    pg = boot(browser)
    yield pg
    assert pg.errors == [], pg.errors
    pg.context.close()


@pytest.fixture
def page(shared):
    shared.evaluate('''()=>{const A=__atlas;A.closeSide();A.S.org.shown=new Set(["brics","g7"]);A.S.org.debt=false;A.setMode("org");A.org.setYear(2026)}''')
    return shared


def shown(p):
    return p.evaluate('[...__atlas.S.org.shown]')


def test_desktop_first_view(page):
    assert page.locator('#list .grp').count() == 6
    assert page.locator('#list .tg[aria-pressed=true]').count() == 2
    assert 'ECONOMIC BLOCS' in page.inner_text('#brief')
    assert page.evaluate('__atlas.org.state("Kazakhstan",2026)') == {'full': [], 'dim': ['brics']}
    assert page.evaluate('__atlas.ARC.list.length') == 0


def test_desktop_territories_do_not_inherit(page):
    page.evaluate('__atlas.org.toggle("imf")')
    page.wait_for_function('__atlas.ally.allyGroup("nato")')
    assert page.evaluate('__atlas.org.state("Denmark",2026).full') == ['imf']
    assert page.evaluate('__atlas.org.state("Greenland",2026).full') == []


def test_desktop_solo_groups(page):
    page.click('[data-org-t=imf]')
    assert shown(page) == ['imf']
    page.click('[data-org-t=wto]')
    assert shown(page) == ['wto'] and 'outside' in page.inner_text('#legend')
    page.click('[data-org-t=g7]')
    page.click('[data-org-t=brics]')
    assert sorted(shown(page)) == ['brics', 'g7']


def test_desktop_voting_map_and_debt_switch(page):
    page.click('[data-org-g=imf]')
    card = page.inner_text('#card')
    assert '16.5%' in card and '20.5%' in card and 'WHO OWES THE IMF' in card
    assert page.evaluate('__atlas.org.shade().debt') is False
    page.click('#legend [data-org-debt="1"]')
    assert page.evaluate('__atlas.org.shade().debt') is True
    assert page.locator('#card [data-org-debt="1"][aria-pressed=true]').count() == 1
    c = page.inner_text('#card')
    assert c.index('WHO OWES') < c.index('WHO HOLDS')
    assert '$57B' in page.evaluate('__atlas.org.tip("Argentina")') and 'Owes nothing' in page.evaluate('__atlas.org.tip("United States")')
    assert 'No information' not in page.inner_text('#legend')


def test_desktop_past_years_are_plain(page):
    page.evaluate('__atlas.org.open("imf");__atlas.org.setYear(1960)')
    assert page.evaluate('__atlas.org.shade()') is None
    assert 'current year only' in page.inner_text('#legend')
    assert page.evaluate('__atlas.org.state("Cuba",1960).full') == ['imf'] and page.evaluate('__atlas.org.state("Cuba",1970).full') == []
    assert page.inner_text('#ogMem') == '5'
    page.click('#card [data-org-debt="1"]')
    assert page.evaluate('__atlas.S.org.year') == 2026


def test_desktop_undated_members(page):
    page.evaluate('__atlas.org.open("g77")')
    c = page.inner_text('#card')
    assert 'Joining years unknown.' in c and 'JOINING YEAR UNKNOWN' in c
    assert 'Angola' not in ' '.join(page.locator('#card .yrrow').all_inner_texts())
    assert page.inner_text('#ogMem') == '2'
    page.evaluate('__atlas.org.setYear(2025)')
    assert page.inner_text('#ogMem') == '1'


def test_desktop_ended_group(page):
    page.evaluate('__atlas.org.open("old")')
    assert 'COMBINED' not in page.inner_text('#card')
    page.click('#card [data-org-y]')
    assert page.evaluate('__atlas.S.org.year') == 1990
    assert page.inner_text('#ogMem') == '2'      # Poland and the Soviet Union, East Germany had left
    assert 'East Germany' in page.inner_text('#card')


def test_desktop_country_tab_in_both_modes(page):
    page.evaluate('__atlas.openCountry("France",false)')
    t = page.inner_text('#card')
    assert t.index('ECONOMIC ORGANISATIONS') < t.index('ALLIANCES ·') and 'Share of the votes: 4.0%' in t
    page.evaluate('__atlas.setMode("ally")')
    page.wait_for_function('document.querySelector("#card .allytab")')
    t = page.inner_text('#card')
    assert t.index('MEMBERSHIPS ·') < t.index('ECONOMIC ORGANISATIONS')
    page.click('#card [data-org-g=g7]')
    assert page.evaluate('__atlas.S.mode') == 'org' and shown(page) == ['g7'] and page.inner_text('#card h2') == 'G7'


def test_desktop_year_step_patches(page):
    page.evaluate('__atlas.org.setYear(2013)')
    n = page.evaluate('__atlas.org._stats.full')
    page.evaluate('__atlas.org.setYear(2014)')
    assert page.evaluate('__atlas.org._stats.last') == ['Russia'] and page.evaluate('__atlas.org._stats.full') == n


def test_desktop_play_and_leave(page):
    page.evaluate('__atlas.org.setYear(2023)')
    page.click('#orgPlay')
    page.wait_for_function('__atlas.S.org.year===2026&&!__atlas.S.org.playing', timeout=20000)
    page.evaluate('__atlas.org.open("g7")')
    page.select_option('#mode', 'econ')
    assert page.evaluate('__atlas.S.org.sel') is None and not page.evaluate('__atlas.sideOn()')


def test_phone(browser):
    pg = boot(browser, {'width': 390, 'height': 844}, has_touch=True, is_mobile=True)
    assert pg.locator('#orgYear').is_visible()
    pg.evaluate('__atlas.org.toggle("imf")')
    assert pg.locator('#legend .elr span').first.is_visible()
    pg.evaluate('__atlas.org.open("imf")')
    assert not pg.locator('#legend').is_visible() and pg.locator('#card h2').is_visible()
    assert pg.evaluate('document.documentElement.scrollWidth') <= 390
    assert pg.errors == []
    pg.context.close()


def test_missing_file(browser):
    pg = boot(browser, status=404)
    assert 'no information' in pg.inner_text('#list').lower()
    assert pg.errors == []
    pg.context.close()


def test_shipped_file(browser):
    pg = boot(browser, data=None)
    gs = pg.evaluate('__atlas.org.data().groups.map(g=>g.id)')
    assert len(gs) == 33 and shown(pg) == ['brics', 'g7']
    unknown = pg.evaluate('__atlas.org.data().groups.flatMap(g=>[...g.members.map(m=>m.n),...(g.outsiders||[]),...Object.keys(g.votes?g.votes.rows:{}),...Object.keys(g.credit?g.credit.rows:{})]).filter(n=>!__atlas.S.byName[n])')
    assert unknown == []
    for i in gs:
        pg.evaluate('i=>__atlas.org.open(i)', i)
        t = pg.inner_text('#card')
        assert 'undefined' not in t and 'NaN' not in t and 'null' not in t, i
        assert pg.locator('#card .src a').count(), i
    assert pg.errors == []
    pg.context.close()
