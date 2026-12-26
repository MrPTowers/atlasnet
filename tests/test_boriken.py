"""ATLAS - Borikén: data checks (no browser: -k data) and the page (-k desktop, -k phone; serves boriken/ itself)."""
import functools
import http.server
import json
import re
import threading
from pathlib import Path

import pytest

B = Path(__file__).resolve().parent.parent / 'boriken'
MODES = ('gov', 'status', 'mayors', 'leg', 'power', 'econ', 'debt', 'land')
load = lambda f: json.loads((B / 'data' / f).read_text())


def both(o, where=''):
    """every {es, en} pair must hold both languages"""
    if isinstance(o, dict):
        if 'es' in o or 'en' in o:
            assert o.get('es') and o.get('en') and type(o['es']) is type(o['en']), where
        for k, v in o.items():
            both(v, f'{where}/{k}')
    elif isinstance(o, list):
        for i, v in enumerate(o):
            both(v, f'{where}/{i}')


def test_data_votes_add_up():
    v, m = load('votes.json'), load('map.json')
    assert len(m['mun']) == 78 and len(m['senate']) == 8 and len(m['house']) == 40
    assert [g['y'] for g in v['governor']] == list(range(1952, 2025, 4))
    for g in v['governor']:
        assert set(g['mun']) | set(g['missing']) == set(m['mun']), g['y']
        assert [sum(c) for c in zip(*g['mun'].values(), *g.get('special', {}).values())] == g['total'], g['y']
    assert [s['id'] for s in v['status']] == ['1967', '1993', '1998', '2012', '2017', '2020', '2024']
    for s in v['status']:
        for q in s['q']:
            assert all(len(x) == len(q['opts']) for x in q['mun'].values())
    s24 = v['status'][-1]['q'][0]                                # the Commission's certified figures
    assert dict(zip(s24['opts'], s24['total']))['est'] == 620782


def test_data_2024_matches_atlas_red():
    r = json.loads((B.parent / 'site/data/elections/PRI.json').read_text())['presidential']['national']
    g = load('votes.json')['governor'][-1]
    got = {w[0]: n for w, n in zip(g['who'], g['total'])}
    for x in r:
        if x['short'] in ('PNP', 'PPD', 'PIP', 'PD'):
            assert got[x['short']] == x['votes']


def test_data_offices():
    o = load('offices.json')
    assert len(o['mayors']['races']) == 78 and len(o['senate']['races']) == 8 and len(o['house']['races']) == 40
    assert len(o['atlarge']['senate']) == 12 and len(o['atlarge']['house']) == 13
    for k in ('mayors', 'senate', 'house'):
        for p, c in o[k]['now'].items():
            for x in ([c] if k == 'mayors' else c.values()):
                assert x['in'] and x['party'] and x['from'] and x['src']['url'].startswith('https://')
    both(o)


def test_data_texts():
    t = load('texts.json')
    both(t)
    for k, c in t['commentary'].items():
        a, b = (set(map(int, re.findall(r'\[(\d+)\]', c['text'][l]))) for l in ('es', 'en'))
        assert a == b == set(range(1, len(c['sources']) + 1)), (k, a ^ b)
    ids = [b['id'] for x in t['power']['tiers'] for b in x['boxes']]
    assert len(ids) == len(set(ids)) > 6
    assert set(t['status']) == {'1967', '1993', '1998', '2012', '2017', '2020', '2024'}


def test_data_economy():
    e, m = load('economy.json'), load('map.json')['mun']
    assert set(e['mun']) == set(e['pop']['mun']) == set(e['power']['dist']) == set(m)
    for i, total in enumerate(e['pop']['total']):                # every census adds up to the island
        assert sum(p[i] or 0 for p in e['pop']['mun'].values()) == total, e['pop']['years'][i]
    assert e['ref']['PR']['poverty'][0] == 40.5 and e['ref']['US']['income'][0] == 80734
    for n, x in e['mun'].items():
        for k, v in x.items():
            assert v is None or v[0] >= 0 and (k in ('income', 'rent') or v[0] <= 100), (n, k)
    assert len(e['power']['customers']) == 16 and set(e['power']['dist'].values()) == set(e['power']['customers'])
    assert sorted(len(v) for v in e['tax']['mun'].values()) == [10, 10]


def test_data_economy_texts():
    t = load('texts.json')
    app = (B / 'app.js').read_text()
    assert set(t['measures']) == set(re.findall(r"'(\w+)'", re.search(r'const GROUPS = (.*);', app)[1]))
    assert [x['d'] for x in t['timeline']] == sorted(x['d'] for x in t['timeline'])
    for x in [*t['timeline'], *t['charts'].values(), *t['measures'].values()]:
        assert x['src'] and all(s['url'].startswith('https://') for s in x['src'])
    c, e = t['charts']['law22'], load('economy.json')
    assert '26,297' in c['text']['es'] and e['ref']['PR']['income'][0] == 26297      # the numbers written into texts are the ones on the map
    assert '40.5%' in t['commentary']['econ']['text']['en']


def test_data_land():
    d, t, m = load('land.json'), load('texts.json')['land'], load('map.json')
    W, H = m['size']
    assert set(d['farm']) == set(d['share']) == set(m['mun']) == set(d['vets']) - {'PR', 'US', 'MS'}
    assert sum(x[0] for x in d['farm'].values()) == d['farmPR'][0] == 7602
    assert all(x[1] is None or 0 <= x[2] <= 100 for x in d['farm'].values())
    assert sum(d['vets'][n][2] for n in m['mun']) == d['vets']['PR'][2]
    assert all(0 <= b <= a <= 100 for a, b in d['share'].values()) and d['sharePR'] == [16.2, 9.0]
    assert len(d['toxic']) == 26 and {x['id'] for x in d['toxic']} == set(t['toxic'])
    ids = [x['id'] for x in t['bases'] + t['coast'] + d['toxic']]
    assert len(ids) == len(set(ids))                             # one id space: a dot is picked by its id
    for x in t['bases'] + t['coast'] + d['toxic']:
        assert x['m'] in m['mun'] and 0 < x['p'][0] < W and 0 < x['p'][1] < H, x['id']
    for x in t['bases'] + t['coast'] + list(t['toxic'].values()):
        assert x['src'] and all(s['url'].startswith('https://') for s in x['src'])
    for x in t['bases']:
        assert all(z is None or a < z for a, z in x['on']) and x['on'] == sorted(x['on'], key=lambda s: s[0]), x['id']
    for k, l in t['time'].items():
        assert [x['d'] for x in l] == sorted(x['d'] for x in l) and all(x['src'] for x in l), k
    es = json.dumps(t, ensure_ascii=False)
    assert '16.2%' in load('texts.json')['explain']['protected'][0]['a']['es'] and '26 lugares' in es


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


@pytest.fixture(scope='module')
def site():
    s = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Quiet, directory=str(B)))
    threading.Thread(target=s.serve_forever, daemon=True).start()
    yield f'http://127.0.0.1:{s.server_port}/'
    s.shutdown()


@pytest.fixture(scope='module')
def browser():
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path='/opt/pw-browsers/chromium') if Path('/opt/pw-browsers/chromium').exists() else p.chromium.launch()
        yield b
        b.close()


def boot(browser, site, w, h, touch=False, hash='', locale='es'):
    c = browser.new_context(viewport={'width': w, 'height': h}, has_touch=touch, is_mobile=touch)
    c.route('**/fonts.g*/**', lambda r: r.abort())
    p = c.new_page()
    p.errs = []
    p.on('pageerror', lambda e: p.errs.append(str(e)))
    p.goto(site + hash)
    p.wait_for_function('window.__bor && __bor.M.relief && __bor.D().land')
    return p


VIEWS = {'desktop': (1440, 860, False), 'phone': (390, 844, True)}


@pytest.fixture(params=VIEWS)
def page(request, browser, site):
    p = boot(browser, site, *VIEWS[request.param])
    yield p
    assert not p.errs
    p.context.close()


def panel(p):
    return p.inner_text('#panel')


def centre(p, n):
    return p.evaluate("""n => { const M = __bor.M, a = __bor.areas()[n], r = document.getElementById('mapbox').getBoundingClientRect(); return [r.left + M.x + a.c[0] * M.k, r.top + M.y + a.c[1] * M.k]; }""", n)


def test_every_mode_in_both_languages(page):
    for lang in ('es', 'en'):
        page.click('#' + lang)
        assert page.evaluate('document.documentElement.lang') == lang
        for m in MODES:
            page.click(f'[data-mode={m}]')
            t = panel(page)
            assert 'undefined' not in t and 'NaN' not in t and '[object' not in t and len(t) > 200, (lang, m)
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'), (lang, m)
            assert page.locator('#panel .cmt').count() >= 1, (lang, m)
    assert page.evaluate("localStorage.getItem('boriken-lang')") == 'en'


def test_every_year_and_vote(page):
    for m in ('gov', 'status'):
        page.click(f'[data-mode={m}]')
        for y in page.eval_on_selector_all('#time button', 'b => b.map(x => x.dataset.y)'):
            page.click(f'#time [data-y="{y}"]')
            n, k = page.evaluate('[Object.keys(__bor.M.fill).length, Object.values(__bor.M.count).reduce((a, b) => a + b, 0)]')
            assert n == k == (76 if y < '1970' else 78), (m, y)
            assert 'NaN' not in panel(page) and 'undefined' not in panel(page), (m, y)


def test_every_municipality_can_be_picked(page):
    """a tap on its centre at the first view finds each of the 78"""
    miss = [n for n in page.evaluate('Object.keys(__bor.areas())') if page.evaluate("""n => { const M = __bor.M, a = __bor.areas()[n]; return __bor.at(M.x + a.c[0] * M.k, M.y + a.c[1] * M.k, 16); }""", n) != n]
    assert not miss
    x, y = centre(page, 'Ponce')
    (page.touchscreen.tap if page.evaluate("'ontouchstart' in window") else page.mouse.click)(x, y)
    assert page.inner_text('#panel h2') == 'Ponce'
    assert '37.6%' in panel(page) and 'Marlese Sifre' in panel(page)
    page.click('[data-do=back]')
    assert '2024' in page.inner_text('#panel h2')


def test_offices(page):
    page.click('[data-mode=mayors]')
    page.select_option('#find', 'Cataño')
    assert 'Hiram Torres Montalvo' in panel(page) and 'Julio Alicea Vasallo' in panel(page)
    page.click('[data-dist][data-c=senate]')
    assert page.evaluate('__bor.S.mode') == 'leg'
    page.click('[data-do=back]')
    assert page.locator('#panel svg circle').count() == 28
    assert page.evaluate("Object.keys(__bor.M.two)") == ['5']
    page.click('[data-ch=house]')
    assert page.locator('#panel svg circle').count() == 53
    page.click('[data-dist="31"]')
    assert 'Roberto López Román' in panel(page)


def test_search_box_in_every_mode(page):
    for m in MODES:
        page.click(f'[data-mode={m}]')
        page.select_option('#find', 'Lares')
        assert 'Lares' in panel(page), m
        page.click('[data-mode=gov]')


def test_open_tab_in_view_and_sources_once(page):
    for m in MODES:
        page.click(f'[data-mode={m}]')
        assert page.evaluate("(() => { const r = document.querySelector('nav [aria-selected=true]').getBoundingClientRect(); return r.left >= 0 && r.right <= innerWidth + 1; })()"), m
        for u in page.eval_on_selector_all('#panel .src', 'p => p.map(x => [...x.querySelectorAll("a")].map(a => a.href))'):
            assert len(u) == len(set(u)), m
    page.click('[data-mode=power]')
    page.wait_for_function("(() => { const a = document.querySelector('.big b').getBoundingClientRect(), b = document.querySelector('.big span').getBoundingClientRect(); return a.right <= b.left; })()")


def test_every_measure(page):
    page.click('[data-mode=econ]')
    for k in page.eval_on_selector_all('#measure option', 'o => o.map(x => x.value)'):
        page.select_option('#measure', k)
        years = page.eval_on_selector_all('#time button', 'b => b.map(x => x.dataset.y)')
        assert len(years) == {'pop': 11, 'out': 5, 'tax': 2}.get(k, 0), k
        for y in years or [None]:
            if y:
                page.click(f'#time [data-y="{y}"]')
            n = page.evaluate('Object.keys(__bor.M.fill).length')
            assert n == (10 if k == 'tax' else 78) or k in ('pop', 'out') and n >= 70, (k, y, n)
            assert 'NaN' not in panel(page) and 'undefined' not in panel(page) + page.inner_text('#legend'), (k, y)
        assert page.locator('#panel .cmt').count() == 1, k
        page.select_option('#find', 'Culebra')
        assert 'NaN' not in panel(page) and 'undefined' not in panel(page) and '1,7' in panel(page), k
        page.click('[data-do=back]')


def test_economy_card(page):
    page.click('[data-mode=econ]')
    page.select_option('#find', 'Lares')
    assert page.inner_text('#panel h2') == 'Lares' and '67.6%' in panel(page)
    page.click('[data-m=out]')
    assert page.evaluate('__bor.S.m') == 'out' and 'todo el distrito de Aguadilla' in panel(page) and '28.2' in panel(page)
    page.click('[data-do=back]')
    page.click('#time [data-y="2022"]')
    assert 'No hay información' in page.inner_text('#legend')          # Toa Baja's district has no figures that year


def test_debt_board(page):
    page.click('[data-mode=debt]')
    where = '#power' if page.viewport_size['width'] > 820 else '#panel'
    assert page.is_hidden('#mapbox') and page.locator(f'{where} .tml li').count() == len(load('texts.json')['timeline'])
    assert page.locator(f'{where} .ch').count() == 5 and page.locator('.tml').count() == 1
    assert page.locator('#panel .cmt').count() == 2 and '$1,975 millones' in page.inner_text(where)
    page.select_option('#find', 'Lares')
    assert page.evaluate('__bor.S.mode') == 'gov' and page.is_visible('#mapbox')


def tap(p, x, y):
    (p.touchscreen.tap if p.evaluate("'ontouchstart' in window") else p.mouse.click)(x, y)


def test_land_topics(page):
    for lang in ('es', 'en'):
        page.click('#' + lang)
        page.click('[data-mode=land]')
        for v, n in (('mil', 4), ('soil', 3)):
            page.click(f'[data-v={v}]')
            ks = page.eval_on_selector_all('#topic option', 'o => o.map(x => x.value)')
            assert len(ks) == n
            for k in ks:
                page.select_option('#topic', k)
                t = panel(page) + page.inner_text('#legend')
                assert 'NaN' not in t and 'undefined' not in t and '[object' not in t and page.inner_text('#legend'), (lang, k)
                assert page.locator('#panel .cmt').count() == 1 and page.locator('#panel .src a').count() > 0, (lang, k)
                assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'), (lang, k)
                assert page.evaluate('Object.keys(__bor.M.fill).length') == {'wars': 78, 'farms': 76}.get(k, 0), k


def test_land_dots(page):
    page.click('[data-mode=land]')
    for k, n in (('bases', 9), ('vieques', 2), ('toxic', 26), ('coast', 11)):
        page.evaluate('k => __bor.topic(k)', k)
        page.wait_for_function('!__bor.M.gl')
        got = page.evaluate("__bor.spots().map(([x, y, p]) => [p.id, __bor.dotAt(x, y, 11)])")
        assert len(got) == n and all(b == '•' + a for a, b in got), k          # each one can be hit, also where they crowd
    page.evaluate("__bor.topic('bases')")
    page.wait_for_function('!__bor.M.gl')
    x, y = page.evaluate("(() => { const s = __bor.spots().find(a => a[2].id === 'roosevelt'), r = document.getElementById('mapbox').getBoundingClientRect(); return [r.left + s[0], r.top + s[1]]; })()")
    tap(page, x, y)
    assert page.inner_text('#panel h2') == 'Roosevelt Roads' and '1943–2004, 2025–hoy' in panel(page)
    page.click('[data-do=back]')
    page.click('#time [data-y="2005"]')
    assert page.evaluate("__bor.spots().find(a => a[2].id === 'roosevelt')[2].hollow") is True
    page.click('#time [data-y="1901"]')
    assert page.inner_text('#panel h2') == '1 instalación en uso en 1901'


def test_land_municipality(page):
    page.click('[data-mode=land]')
    page.select_option('#find', 'Ceiba')
    assert 'Dato oculto por el censo' in panel(page) and 'Roosevelt Roads' in panel(page)
    page.click('[data-pt=roosevelt]')
    assert page.inner_text('#panel h2') == 'Roosevelt Roads'
    page.select_option('#find', 'Peñuelas')
    page.click('#panel [data-at=toxic]')
    assert page.inner_text('#panel h2') == 'PROTECO' and page.evaluate('__bor.S.tp') == 'toxic'
    for n in page.eval_on_selector_all('#find option', 'o => o.map(x => x.value).filter(Boolean)'):
        page.evaluate("n => { __bor.S.mun = n; __bor.S.pt = null; __bor.render(); }", n)
        t = panel(page)
        assert 'NaN' not in t and 'undefined' not in t and 'null' not in t, n


def test_missing_before_1970(page):
    page.select_option('#find', 'Canóvanas')
    page.click('#time [data-y="1952"]')
    assert 'No hay información' in panel(page)


def test_power(page):
    page.click('[data-mode=power]')
    assert page.is_hidden('#mapbox') and page.is_visible('#power')
    for i in page.eval_on_selector_all('[data-pow]', 'b => b.map(x => x.dataset.pow)'):
        page.click(f'[data-pow="{i}"]')
        assert page.locator('#panel .src a').count() >= 1, i
    page.click('[data-mode=gov]')
    assert page.is_visible('#mapbox')


def test_desktop_drag_zoom_hash(browser, site):
    p = boot(browser, site, 1440, 860, hash='#estatus')
    assert p.evaluate('__bor.S.mode') == 'status'
    x0, k0 = p.evaluate('[__bor.M.x, __bor.M.k]')
    p.mouse.move(900, 400); p.mouse.down(); p.mouse.move(960, 420, steps=5); p.mouse.up()
    assert abs(p.evaluate('__bor.M.x') - x0 - 60) < 14
    assert p.evaluate('__bor.S.mun') is None                     # a drag is no tap
    p.mouse.wheel(0, -300)
    p.wait_for_function(f'__bor.M.k > {k0 * 1.2}')
    p.wait_for_function('!__bor.M.dirty && __bor.M.bv.k === __bor.M.k')      # sharp again after the hand stops
    p.click('[data-mode=mayors]')
    assert p.evaluate('location.hash') == '#alcaldias'
    assert not p.errs


def test_desktop_uncited_commentary_is_hidden(browser, site):
    p = boot(browser, site, 1200, 800)
    assert p.locator('.cmt').count() >= 1
    p.evaluate("() => { __bor.D().texts.commentary.gov.text.es += ' [99]'; __bor.render(); }")
    assert p.locator('.cmt').count() == 0
