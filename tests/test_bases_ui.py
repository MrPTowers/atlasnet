"""Bases mode with a small made-up data set, on desktop and phone, plus the shipped site/data/bases.json.
Needs the local server on :8765. Run `-k desktop`, `-k phone` and `-k "data or missing"` as separate processes."""
import json
import os

import pytest

from tests.test_conf_ui import browser  # noqa: F401  (fixture)
from tests import test_conf_ui as T

R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
SRC = 'https://example.org/a'


def base(i, owner, host, lat, lng, **k):
    b = dict(id=i, name=f'Base {i}', owner=owner, host=host, place='Somewhere', lat=lat, lng=lng, type='permanent', status='active', since='1950', until=None, ended=None,
             troops=None, use=f'Use of {i}.', src=SRC, srcName='Example', wiki=False, resistance=[], harm=[], wars=[], note=None, own=False)
    b.update(k)
    return b


ROW = lambda t, **k: dict(text=t, src=SRC, srcName='Example', **k)
DATA = {'updated': '2026-12-24', 'wbwSrc': SRC, 'owners': {'United States': {'col': '#4d9dff', 'wbw': {'bases': 861, 'countries': 95}}, 'Russia': {'col': '#ff5a4d'}, 'France': {'col': '#a78bfa'}}, 'bases': [
    base('us-a', 'United States', 'Italy', 45.5, 11.5, troops={'text': 'about 3,000', 'year': 2024, 'src': SRC}, resistance=[ROW('Mass march.')], harm=[ROW('Polluted water.')], wars=[ROW('Flights to Iraq.', id=None)]),
    base('us-b', 'United States', 'Italy', 45.5, 11.5, type='rotating'),
    base('us-c', 'United States', 'Germany', 50.0, 8.0, type='access'),
    base('us-pr', 'United States', 'Puerto Rico', 18.25, -65.63, own=True),
    base('us-old', 'United States', 'Kyrgyzstan', 43.06, 74.47, status='closed', since='2001', until='2014', ended='The parliament voted to end the lease.'),
    base('ru-x', 'Russia', 'Ukraine', 45.0, 34.1, type='imposed', since='2014', wars=[ROW('Held since 2014.', id='UKRAINE')])]}
CMT = {'updated': 'x', 'items': {k: {'text': f'Commentary on {k} [1].', 'sources': [{'name': 'S', 'url': SRC}], 'date': '2026-12-24'} for k in ('overview', 'United States')}}


def open_page(browser, w, h, data=DATA, abort=False):  # noqa: F811
    ctx = browser.new_context(viewport={'width': w, 'height': h}, has_touch=w < 700, is_mobile=w < 700)
    pg = ctx.new_page(); pg.errors, pg.w, pg.ctx = [], w, ctx
    pg.on('pageerror', lambda e: pg.errors.append(str(e)))
    ids = [c['id'] for c in json.load(open(f'{R}/site/data/conflicts.json', encoding='utf-8'))['conflicts']]
    d = json.loads(json.dumps(data).replace('"UKRAINE"', json.dumps(next(i for i in ids if 'ukraine' in i))))
    pg.route('**/data/bases.json', lambda r: r.abort() if abort else r.fulfill(json=d))
    pg.route('**/data/commentary/bases.json', lambda r: r.fulfill(json=CMT))
    pg.goto(T.URL)
    pg.wait_for_function('document.querySelector("#boot")&&document.querySelector("#boot").classList.contains("gone")', timeout=90000)
    pg.evaluate('()=>{const c=__atlas.world.controls();c.autoRotate=c.enableDamping=false}')
    pg.select_option('#mode', 'bases')
    return pg


@pytest.fixture(scope='module', params=[(1440, 900), (390, 844)], ids=['desktop', 'phone'])
def page(browser, request):  # noqa: F811
    pg = open_page(browser, *request.param)
    pg.wait_for_selector('#list .item.bo', state='attached')
    yield pg
    pg.ctx.close()


MESH = '()=>{const m=__atlas.bases.mesh();return m&&m.visible?m.geometry.attributes.position.count/4:0}'


def test_list_and_dots(page):
    rows = page.eval_on_selector_all('#list .item.bo', 'L=>L.map(e=>e.innerText.replace(/\\s+/g," ").trim())')
    assert rows == ['United States 3 in 2 countries', 'Russia 1 in 1 country'] or rows == ['United States 3 in 2 countries', 'Russia 1 in 1 countries']
    assert '5 SITES' in page.inner_text('#bdate')
    page.wait_for_function(MESH, timeout=20000)
    assert page.evaluate(MESH) == 5  # the closed one has no dot
    assert 'Commentary on overview' in page.text_content('#list')
    if page.w > 700:
        L, B = page.locator('#legend').bounding_box(), page.locator('#brief').bounding_box()
        assert L['x'] >= B['x'] + B['width'] and L['x'] + L['width'] <= page.w
    assert page.locator('.blg').is_visible()


def test_owner_panel(page):
    page.evaluate("__atlas.bases.owner('United States')")
    page.wait_for_function("document.querySelector('#card h2')&&document.querySelector('#card h2').textContent==='United States'")
    t = page.inner_text('#card')
    for s in ('3 in 2 countries', '1 more in its own territories', '861 in 95 countries', 'IN OTHER COUNTRIES', 'IN ITS OWN COLONIES AND TERRITORIES', 'CLOSED OR EXPELLED SINCE 2000', '2001–2014', 'Commentary on United States'):
        assert s in t, s
    assert page.evaluate(MESH) == 4
    assert page.evaluate('__atlas.world.arcsData().length') == 3
    assert 'ZZ' not in t and 'undefined' not in t and 'null' not in t


def test_base_card_from_a_click(page):
    page.evaluate("()=>{__atlas.world.pointOfView({lat:45.5,lng:11.5,altitude:.6},0)}")
    page.wait_for_timeout(900)
    # one spot, two sites: clicking again steps to the other
    got = []
    for _ in range(2):
        p = page.evaluate('()=>{const p=__atlas.world.getScreenCoords(45.5,11.5,0.0035);return [p.x,p.y]}')
        assert page.evaluate('p=>__atlas.bases.at(p[0],p[1]).length', p) == 2
        page.evaluate('p=>baseTap(p[0],p[1])', p)
        page.wait_for_function('g=>__atlas.S.base.sel&&!g.includes(__atlas.S.base.sel)', arg=got)
        page.wait_for_timeout(200)
        got.append(page.evaluate('__atlas.S.base.sel'))
    assert sorted(got) == ['us-a', 'us-b']
    page.evaluate("__atlas.bases.open('us-a',false)")
    page.wait_for_function("document.querySelector('#card h2').textContent==='Base us-a'")
    t = page.inner_text('#card')
    for s in ('PERMANENT BASE', 'about 3,000', 'Mass march.', 'Polluted water.', 'Flights to Iraq.', 'LOCAL RESISTANCE', 'WARS IT SERVED'):
        assert s in t, s
    page.evaluate("__atlas.bases.open('us-old',false)")
    page.wait_for_function("document.querySelector('#card h2').textContent==='Base us-old'")
    assert 'HOW IT ENDED' in page.inner_text('#card') and page.evaluate(MESH) == 5  # 4 active + the picked closed one


def test_country_tab_and_links(page):
    page.evaluate("openCountry('Italy',true)")
    page.wait_for_function("document.querySelector('#card')&&document.querySelector('#card').innerText.includes('FOREIGN BASES HERE')")
    assert page.get_attribute('#card [data-tab=bases]', 'aria-selected') == 'true'
    assert page.evaluate('__atlas.S.base.own') is None and page.evaluate('__atlas.world.arcsData().length') == 0
    page.wait_for_function("()=>{const r=document.querySelector('#side').getBoundingClientRect();return r.right<=innerWidth+1&&r.top<innerHeight}")  # the panel has slid in
    tabs = page.eval_on_selector_all('#card .tab', 'L=>L.map(e=>{const r=e.getBoundingClientRect();return [r.left,r.right,r.top]})')
    box = page.locator('#card').bounding_box()
    assert page.evaluate('[...document.querySelectorAll("#card .tab")].every(e=>e.scrollWidth<=e.clientWidth+1)')  # no name wider than its tab
    assert len(tabs) == 9 and max(x[1] for x in tabs) <= box['x'] + box['width'] + 1 and len({x[2] for x in tabs}) == 2   # two rows of five
    page.evaluate("document.querySelector('#card [data-base=us-a]').click()")
    page.wait_for_function("document.querySelector('#card h2').textContent==='Base us-a'")
    page.evaluate("document.querySelector('#card [data-owner]').click()")
    page.wait_for_function("__atlas.S.base.own==='United States'")
    page.evaluate("document.querySelector('#card [data-country=Germany]').click()")
    page.wait_for_function("__atlas.S.country==='Germany'")
    page.evaluate("openCountry('Norway',true)")
    page.wait_for_function("document.querySelector('#card h2').textContent==='Norway'")
    assert 'No foreign base in Norway is listed here' in page.inner_text('#card')


def test_conflict_link_and_leaving(page):
    page.evaluate("__atlas.bases.open('ru-x',false)")
    page.wait_for_selector('#card [data-conf-go]', state='attached')
    page.evaluate("document.querySelector('#card [data-conf-go]').click()")
    page.wait_for_function("__atlas.S.mode==='conf'&&__atlas.S.conf.sel&&__atlas.S.conf.sel.includes('ukraine')", timeout=20000)
    assert page.evaluate(MESH) == 0 and page.evaluate('__atlas.S.base.sel') is None
    page.select_option('#mode', 'news')
    page.select_option('#mode', 'bases')
    page.wait_for_function(MESH)
    page.evaluate("__atlas.bases.owner('Russia')")
    page.wait_for_function("__atlas.S.base.own==='Russia'")
    page.select_option('#mode', 'news')
    assert page.evaluate("[__atlas.S.base.own,document.querySelector('#side').classList.contains('open'),__atlas.S.ctab]") == [None, False, 'news']
    assert page.evaluate(MESH) == 0
    assert not page.errors


def test_missing_file(browser):  # noqa: F811
    pg = open_page(browser, 1440, 900, abort=True)
    pg.wait_for_function("document.querySelector('#list').innerText.toUpperCase().includes('NO INFORMATION')")
    pg.evaluate("openCountry('Italy',true)")
    pg.wait_for_function("document.querySelector('#card').innerText.toUpperCase().includes('NO INFORMATION')")
    assert not pg.errors
    pg.ctx.close()


@pytest.mark.skipif(not os.path.exists(f'{R}/site/data/bases.json'), reason='not built yet')
def test_shipped_data():
    d = json.load(open(f'{R}/site/data/bases.json', encoding='utf-8'))
    names = {f['properties']['n'] for f in json.load(open(f'{R}/site/data/countries.json', encoding='utf-8'))['features']}
    ids = {c['id'] for c in json.load(open(f'{R}/site/data/conflicts.json', encoding='utf-8'))['conflicts']}
    assert len({b['id'] for b in d['bases']}) == len(d['bases']) > 200
    for b in d['bases']:
        assert b['owner'] in names and b['host'] in names and b['owner'] in d['owners'] and b['src'].startswith('http'), b['id']
        assert all(w['id'] is None or w['id'] in ids for w in b['wars']), b['id']
        assert all(r['src'].startswith('http') for k in ('resistance', 'harm', 'wars') for r in b[k]), b['id']
