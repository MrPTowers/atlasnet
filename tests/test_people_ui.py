"""PEOPLE & PLANET: the inequality, labour, social and climate indicators (site/data/people.json) in Economy mode.
Needs the local server: python -m http.server 8765 --directory site. Run `-k desktop`, `-k phone`, `-k "data or missing"` as separate processes."""
import json
import os

import pytest

from tests.test_conf_ui import browser  # noqa: F401  (fixture)
from tests import test_conf_ui as T

SITE = os.path.join(os.path.dirname(__file__), '..', 'site', 'data')
PP = json.load(open(os.path.join(SITE, 'people.json'), encoding='utf-8'))
ECO = json.load(open(os.path.join(SITE, 'economy.json'), encoding='utf-8'))
CMT = json.load(open(os.path.join(SITE, 'commentary', 'economy.json'), encoding='utf-8'))
LOW_IS_WORSE = {'labsh', 'union', 'barg', 'health', 'edu', 'socprot', 'relec'}


def test_data_file():
    assert len(PP['ind']) == 18 and set(PP['countries']) <= set(ECO['countries'])
    for n, c in PP['countries'].items():
        for k, x in c.items():
            v, y, est = x['l']
            assert k in PP['ind'] and PP['since'] <= y <= ECO['years'][1] and est in (0, 1), (n, k)
            assert len(x.get('v', [])) <= ECO['years'][1] - ECO['years'][0] + 1, (n, k)
            if x.get('v') and y >= PP['y0']:
                assert x['v'][y - PP['y0']] == v, (n, k)
    assert not {'Cuba', 'North Korea'} & {n for n, c in PP['countries'].items() if 'itop10' in c}  # no national data: never a regional guess
    assert set(CMT['items']) == {'ineq', 'labour', 'social', 'climate'}


def open_page(browser, w, h, broken=False):  # noqa: F811
    ctx = browser.new_context(viewport={'width': w, 'height': h}, has_touch=w < 700, is_mobile=w < 700)
    pg = ctx.new_page()
    pg.errors, pg.w = [], w
    pg.on('pageerror', lambda e: pg.errors.append(str(e)))
    if broken:
        pg.route('**/data/people.json', lambda r: r.fulfill(status=404, body='no'))
    pg.goto(T.URL)
    pg.wait_for_function('document.querySelector("#boot")&&document.querySelector("#boot").classList.contains("gone")', timeout=90000)
    pg.select_option('#mode', 'econ')
    pg.wait_for_selector('#list .item.er', state='attached', timeout=20000)
    return ctx, pg


@pytest.fixture(scope='module', params=[(1440, 900), (390, 844)], ids=['desktop', 'phone'])
def page(browser, request):  # noqa: F811
    ctx, pg = open_page(browser, *request.param)
    yield pg
    assert pg.errors == []
    ctx.close()


def test_every_indicator_lists_worst_first(page):
    groups = page.eval_on_selector_all('#ind optgroup', 'a=>a.map(g=>[g.label,g.children.length])')
    assert groups == [['Inequality', 4], ['Labour', 6], ['Social', 4], ['Climate', 4], ['Economy', 13]]
    for k in PP['ind']:
        page.select_option('#ind', k)
        page.wait_for_selector('#list .ppc .cmt', state='attached')
        rows = page.eval_on_selector_all('#list .item.er', 'a=>a.map(b=>[b.dataset.country,b.querySelector("small").textContent,b.style.getPropertyValue("--c"),+b.querySelector(".ern").textContent])')
        vals = [PP['countries'][n][k]['l'] for n, *_ in rows]
        nums = [v[0] for v in vals]
        assert len(rows) >= 80 and nums == sorted(nums, reverse=k not in LOW_IS_WORSE), k
        assert [r[1] for r in rows] == [f'{v[1]}{" est." if v[2] else ""}' for v in vals], k
        assert all(nums[i] != nums[i - 1] or rows[i][3] == rows[i - 1][3] for i in range(1, len(rows))), k
        assert rows[0][2] == '#ff6b5e' and rows[-1][2] != rows[0][2], k  # the worst is the brightest red
        assert 'worse' in page.text_content('#legend') and page.eval_on_selector('#list .ppi .s a', 'a=>a.href.startsWith("https://")')
        t = page.text_content('#list')
        assert 'undefined' not in t and 'NaN' not in t
    page.select_option('#ind', 'wtop1')
    if page.w < 700:
        assert page.evaluate('!document.querySelector("#list .ppc").open')  # the list comes first on a phone
    page.select_option('#ind', 'gdppc')
    assert page.query_selector('#list .ppi') is None and 'worse' not in page.text_content('#legend')


def test_header_and_list_are_usable(page):
    page.select_option('#ind', 'wtop1')
    page.wait_for_selector('#list .ppc .cmt', state='attached')
    r = page.evaluate('''[...document.querySelectorAll("header .ctrl>*")].filter(e=>!e.hidden&&getComputedStyle(e).position!=="fixed").map(e=>{const r=e.getBoundingClientRect();return [e.id||e.className,r.left,r.right]})''')
    assert all(b - a >= 34 for _, a, b in r) and all(r[i][1] >= r[i - 1][2] - .5 for i in range(1, len(r))) and r[-1][2] <= page.w, r
    if page.w > 700:  # the ranked list starts within the panel, below the commentary
        assert page.evaluate('document.querySelector("#list .item.er").getBoundingClientRect().bottom<document.querySelector("#list").getBoundingClientRect().bottom')


def test_country_tab_puts_people_first(page):
    page.evaluate('__atlas.S.ctab="economy";__atlas.openCountry("South Africa",false)')
    page.wait_for_selector('#card .tl.pp')
    assert page.eval_on_selector_all('#card .lbl', 'a=>a[0].textContent') == 'PEOPLE & PLANET'
    assert len(page.query_selector_all('#card .tl.pp')) == 18
    t = page.text_content('#card [data-ppind=wtop1]')
    assert '54.8%' in t and '2017' in t and '#1 worst of 155' in t
    assert page.evaluate('[...document.querySelectorAll("#card .tl.pp")].every(e=>e.scrollWidth<=e.clientWidth+1)')
    page.evaluate('()=>Promise.all(document.querySelector("#side").getAnimations().map(a=>a.finished))')  # the panel may still be sliding in
    # after a selection the software renderer uploads the colour layer: one frame of several seconds, during which no click gets through
    page.wait_for_function('()=>{const n=performance.now();window._q=n-(window._l||0)<900?(window._q||0)+1:0;window._l=n;return window._q>7}', timeout=90000)
    page.click('#card .ppt summary')
    assert len(page.query_selector_all('#card .ppt svg.lc')) == 4
    page.click('#card [data-ppind=oop]')
    assert page.evaluate('__atlas.S.ind') == 'oop' and page.input_value('#ind') == 'oop'
    assert page.evaluate('__atlas.S.country') == 'South Africa'


def test_country_without_figures(page):
    page.evaluate('__atlas.S.ctab="economy";__atlas.openCountry("Cuba",false)')
    page.wait_for_selector('#card .tl.pp')
    assert 'No information' in page.text_content('#card [data-ppind=wtop1]')


def test_missing_file_keeps_the_economy_tab(browser):  # noqa: F811
    ctx, pg = open_page(browser, 1440, 900, broken=True)
    pg.evaluate('__atlas.S.ctab="economy";__atlas.openCountry("France",false)')
    pg.wait_for_selector('#card .tiles')
    assert pg.query_selector('#card .tl.pp') is None and 'GDP' in pg.text_content('#card')
    pg.select_option('#ind', 'gini')
    assert 'No information' in pg.text_content('#list')
    assert pg.errors == []
    ctx.close()
