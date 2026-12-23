"""The rebuilt site/data/politics.json in the Politics tab: every country opens without page errors,
a chamber with seats draws a seat chart, and the Party / Governing Bloc / Overlay switches work.
Run the six parts of the every-country test as separate processes (-k 'tab and 0' ...).
Needs the local server: python -m http.server 8765 --directory site."""
import json
import os

import pytest

from tests.test_conf_ui import browser  # noqa: F401  (fixture)
from tests import test_conf_ui as T

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
POL = json.load(open(os.path.join(ROOT, 'site', 'data', 'politics.json')))['countries']


@pytest.fixture(scope='module')
def page(browser):  # noqa: F811
    ctx = browser.new_context(viewport={'width': 1440, 'height': 900})
    pg = ctx.new_page()
    pg.errors = []
    pg.on('pageerror', lambda e: pg.errors.append(str(e)))
    pg.goto(T.URL)
    pg.wait_for_function('document.querySelector("#boot")&&document.querySelector("#boot").classList.contains("gone")', timeout=90000)
    yield pg
    ctx.close()


def test_no_working_notes_in_the_site_files():
    """Helpers' notes stay in pipelines/politics/v2/out; the site file is public (issue #12)."""
    bad = [n for n, d in POL.items() if 'notes' in d or any('note' in c for c in d.get('cabinet') or [])]
    assert bad == []
    d = os.path.join(ROOT, 'site', 'data', 'elections')
    assert [f for f in os.listdir(d) if '"notes"' in open(os.path.join(d, f), encoding='utf-8').read()] == []


@pytest.mark.parametrize('part', range(6))
def test_every_country_politics_tab(page, part):
    # politics.json loads on demand: wait for it once, or the first country is checked before its data arrives
    n0, d0 = next((n, d) for n, d in POL.items() if ((d.get('leaders') or {}).get('headOfState') or {}).get('name'))
    page.evaluate('n=>{__atlas.S.ctab="politics";__atlas.openCountry(n,false)}', n0)
    page.wait_for_function('t=>(document.querySelector("#card")?.innerText||"").includes(t)', arg=d0['leaders']['headOfState']['name'], timeout=20000)
    bad = []
    for n, d in list(POL.items())[part::6]:
        page.evaluate('n=>{__atlas.S.ctab="politics";__atlas.openCountry(n,false)}', n)
        page.wait_for_timeout(60)
        r = page.evaluate('()=>({svg:document.querySelectorAll("#card svg.hemi").length,txt:document.querySelector("#card")?.innerText||""})')
        seated = [c for c in d.get('chambers') or [] if sum(p.get('seats') or 0 for p in c.get('parties') or [])]
        if seated and not r['svg']:
            bad.append(f'{n}: {len(seated)} seated chambers but no seat chart')
        hos = ((d.get('leaders') or {}).get('headOfState') or {}).get('name')
        if hos and hos not in r['txt']:
            bad.append(f'{n}: head of state {hos!r} not shown')
    assert page.errors == [], page.errors[:5]
    assert bad == [], bad[:20]


@pytest.mark.parametrize('name', ['Germany', 'Brazil', 'Hong Kong', 'Mexico'])
def test_seat_modes(page, name):
    page.evaluate('n=>{__atlas.S.ctab="politics";__atlas.openCountry(n,false)}', name)
    page.wait_for_timeout(300)
    for sel in ('[data-polmode=party]', '[data-polmode=bloc]', '[data-ovl]', '[data-polmode=party]', '[data-ovl]'):
        page.click('#card ' + sel)
        page.wait_for_timeout(1500)
    assert page.evaluate('document.querySelectorAll("#card svg.hemi").length') > 0
    assert page.errors == [], page.errors[:5]
