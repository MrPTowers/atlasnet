"""Socialist commentary blocks (story card, Politics tab, conflict dossier) and the About note.
Needs the local server: python -m http.server 8765 --directory site."""
import json
import os

import pytest

from tests.test_conf_ui import FIX, CTL, NEWS, NEWS_STORY, S, FRAME, browser, mode  # noqa: F401  (browser is a fixture)
from tests import test_conf_ui as T

CITED = {'text': 'First paragraph [1].\n\nSecond paragraph [2].', 'date': '2026-12-20',
         'sources': [{'name': 'One', 'url': S + 'c1'}, {'name': 'Two', 'url': S + 'c2'}]}
UNCITED = {'text': 'Claim with a missing source [3].', 'sources': [{'name': 'One', 'url': S + 'c1'}]}
POL_CMT = {'updated': '2026-12-21', 'items': {'Ukraine': CITED, 'Brazil': UNCITED}}
CONF_CMT = {'updated': '2026-12-21', 'items': {'russia-ukraine': CITED}}
NEWS_C = {**NEWS, 'days': [{'date': '2026-12-03', 'stories': [dict(NEWS_STORY, commentary=CITED),
                                                              dict(NEWS_STORY, id='bad', headline='Bad', commentary=UNCITED)]}]}


@pytest.fixture(scope='module')
def page(browser):  # noqa: F811
    orig = T.URL
    ctx = browser.new_context(viewport={'width': 1440, 'height': 900})
    pg = ctx.new_page()
    body = lambda d: (lambda r: r.fulfill(body=json.dumps(d), content_type='application/json'))
    pg.route('**/data/commentary/politics.json', body(POL_CMT))
    pg.route('**/data/commentary/conflicts.json', body(CONF_CMT))
    pg.route('**/data/conflicts.json', body(FIX))
    pg.route('**/data/conflicts/control.json', body(CTL))
    pg.route('**/data/news.json', body(NEWS_C))
    pg.errors = []
    pg.on('pageerror', lambda e: pg.errors.append(str(e)))
    pg.goto(orig)
    pg.wait_for_function('document.querySelector("#boot")&&document.querySelector("#boot").classList.contains("gone")', timeout=90000)
    yield pg
    assert pg.errors == [], pg.errors
    ctx.close()


def cmt(pg):
    return pg.evaluate('()=>[...document.querySelectorAll("#card .cmt")].map(e=>({t:e.innerText,links:[...e.querySelectorAll("sup a")].map(a=>a.href)}))')


def test_about_note(page):
    t = page.evaluate('document.querySelector("#about").textContent')
    assert 'SOCIALIST COMMENTARY' in t and 'editorial opinion' in t


def test_story_commentary(page):
    if not page.evaluate('__atlas.S.news.days[0].stories.some(s=>s.id==="kyiv-strikes")'):
        pytest.skip('news comes from the artifact database here, not data/news.json')
    page.evaluate('__atlas.openStory(__atlas.S.news.days[0].stories.find(s=>s.id==="kyiv-strikes"),false)')
    c = cmt(page)
    assert len(c) == 1 and 'SOCIALIST COMMENTARY' in c[0]['t'].upper()
    assert c[0]['links'] == [S + 'c1', S + 'c2']
    page.evaluate('__atlas.openStory(__atlas.S.news.days[0].stories.find(s=>s.id==="bad"),false)')
    assert cmt(page) == []  # a marker with no source is not shown


def test_politics_commentary(page):
    page.evaluate('()=>{__atlas.S.ctab="politics";__atlas.openCountry("Ukraine",false)}')
    page.wait_for_function('document.querySelector("#card .cmt")', timeout=15000)
    c = cmt(page)
    assert len(c) == 1 and 'Second paragraph' in c[0]['t']
    page.evaluate('()=>__atlas.openCountry("Brazil",false)')
    page.evaluate(FRAME)
    assert cmt(page) == []


def test_conflict_commentary(page):
    mode(page, 'conf')
    page.evaluate('__atlas.conf.open("russia-ukraine",false)')
    page.wait_for_function('document.querySelector("#card .cmt")', timeout=15000)
    assert len(cmt(page)) == 1
    page.evaluate('__atlas.conf.open("sudan-war",false)')
    page.evaluate(FRAME)
    assert cmt(page) == []


CAT_NEWS = {**NEWS, 'days': [{'date': '2026-12-03', 'stories': [
    dict(NEWS_STORY, id='strike', cat='labour', headline='Dock strike', lat=48.85, lng=2.35, countries=['France']),
    dict(NEWS_STORY, id='flood', cat='climate', headline='Floods', lat=-3.1, lng=-60.0, countries=['Brazil']),
    dict(NEWS_STORY, id='odd', cat='sports', headline='Odd category', lat=40.4, lng=-3.7, countries=['Spain'])]}]}


@pytest.mark.parametrize('vp', [{'width': 1440, 'height': 900}, {'width': 390, 'height': 844}])
def test_labour_climate_categories(browser, vp):  # noqa: F811
    ctx = browser.new_context(viewport=vp)
    pg = ctx.new_page()
    pg.route('**/data/news.json', lambda r: r.fulfill(body=json.dumps(CAT_NEWS), content_type='application/json'))
    errors = []
    pg.on('pageerror', lambda e: errors.append(str(e)))
    pg.goto(T.URL)
    pg.wait_for_function('document.querySelector("#boot")&&document.querySelector("#boot").classList.contains("gone")', timeout=90000)
    chips = pg.evaluate('[...document.querySelectorAll("#filters .chip")].map(c=>c.dataset.k+":"+c.querySelector("small").textContent)')
    assert chips == ['conflict:0', 'diplomacy:0', 'trade:0', 'elections:0', 'labour:1', 'climate:1', 'other:1']
    assert pg.evaluate('__atlas.S.news.days[0].stories.find(s=>s.id==="odd").cat') == 'other'
    pg.evaluate('__atlas.openStory(__atlas.S.news.days[0].stories.find(s=>s.id==="strike"),false)')
    assert 'Labour & social' in pg.evaluate('document.querySelector("#card .cat").textContent')
    if os.environ.get('SHOT_DIR'):
        pg.screenshot(path=f'{os.environ["SHOT_DIR"]}/cats-{vp["width"]}.png')
    assert errors == []
    ctx.close()
