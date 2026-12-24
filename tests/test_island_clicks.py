"""Clicks on small islands: every Caribbean island below opens its own country, at several zooms and just beside the shore.
Needs the local server on :8765. Run `-k desktop` and `-k phone` as separate processes."""
import json
import os

import pytest

from tests.test_conf_ui import browser  # noqa: F401  (fixture)
from tests import test_conf_ui as T

I = {'Guadeloupe': [(-61.68, 16.15), (-61.4, 16.35), (-61.27, 15.94)], 'Martinique': [(-61.0, 14.65)], 'Bonaire': [(-68.27, 12.18)], 'Saba': [(-63.235, 17.635)],
     'St. Eustatius': [(-62.97, 17.49)], 'St. Kitts and Nevis': [(-62.76, 17.33), (-62.585, 17.155)], 'Antigua and Barbuda': [(-61.8, 17.07), (-61.79, 17.64)],
     'Montserrat': [(-62.19, 16.74)], 'Dominica': [(-61.35, 15.42)], 'Saint Lucia': [(-60.97, 13.9)], 'St. Vincent and the Grenadines': [(-61.19, 13.25), (-61.24, 13.0)],
     'Grenada': [(-61.68, 12.11), (-61.45, 12.48)], 'Barbados': [(-59.56, 13.17)], 'Trinidad and Tobago': [(-61.25, 10.45), (-60.69, 11.25)], 'Anguilla': [(-63.05, 18.22)],
     'St-Martin': [(-63.05, 18.09)], 'Sint Maarten': [(-63.06, 18.035)], 'St-Barthélemy': [(-62.83, 17.9)], 'U.S. Virgin Islands': [(-64.77, 17.73), (-64.93, 18.345)],
     'British Virgin Islands': [(-64.62, 18.43)], 'Puerto Rico': [(-65.44, 18.12), (-65.29, 18.315)], 'Aruba': [(-69.97, 12.51)], 'Curaçao': [(-68.97, 12.17)],
     'French Guiana': [(-53, 4)], 'Réunion': [(55.53, -21.13)], 'Mayotte': [(45.15, -12.82)]}


@pytest.fixture(scope='module', params=[(1440, 900), (390, 844)], ids=['desktop', 'phone'])
def page(browser, request):  # noqa: F811
    w, h = request.param
    ctx = browser.new_context(viewport={'width': w, 'height': h}, has_touch=w < 700, is_mobile=w < 700)
    pg = ctx.new_page(); pg.errors, pg.w = [], w
    pg.on('pageerror', lambda e: pg.errors.append(str(e)))
    pg.goto(T.URL)
    pg.wait_for_function('document.querySelector("#boot")&&document.querySelector("#boot").classList.contains("gone")', timeout=90000)
    pg.select_option('#mode', 'econ')  # no story markers in the way
    pg.evaluate('()=>{const c=__atlas.world.controls();c.autoRotate=c.enableDamping=false}')  # the idle spin's inertia would move the island away
    yield pg
    ctx.close()


# what a click dx pixels beside the point opens: the same two lookups as the globe's click handler
AT = '''async([lng,lat,alt,dx])=>{const w=__atlas.world,fr=()=>new Promise(requestAnimationFrame);w.pointOfView({lat,lng,altitude:alt},0);await fr();await fr();const p=w.getScreenCoords(lat,lng,0);
 const ll=screenLL(p.x+dx,p.y),f=(ll&&countryAt(ll.lat,ll.lng))||countryNear(p.x+dx,p.y);return f&&f.properties.n}'''


def test_every_island(page):
    bad = [(n, alt, dx, r) for n, pts in I.items() for x, y in pts for alt, dx in ((.15, 0), (.5, 0)) if (r := page.evaluate(AT, [x, y, alt, dx])) != n]
    assert not bad, bad
    assert not page.errors


def test_margin_and_open_sea(page):
    assert page.evaluate(AT, [-59.56, 13.17, 2.2, 6]) == 'Barbados'  # a few pixels wide, clicked beside it
    assert page.evaluate(AT, [-45, 25, 1.5, 0]) is None               # open Atlantic
    assert page.evaluate(AT, [-34.4, -8, 1.5, 2]) is None             # just off Brazil: a big country needs a direct hit


# the point's place on screen once the view has settled: a boot flight still running moves the camera again, and getScreenCoords is old until a frame is drawn
AIM = '''([lng,lat])=>{const w=__atlas.world,v=w.pointOfView(),q=w.getScreenCoords(lat,lng,0),k=q.x.toFixed(1)+q.y.toFixed(1);
 if(Math.abs(v.lat-lat)+Math.abs(v.lng-lng)+Math.abs(v.altitude-.4)>.01){w.pointOfView({lat,lng,altitude:.4},0);window._n=0;return false}
 const t=performance.now(),slow=t-(window._t||0)>1500;window._t=t;  // right after a selection one frame can take seconds without a GPU
 window._n=window._k===k&&!slow?window._n+1:0;window._k=k;return window._n>7&&[q.x,q.y]}'''


def test_real_click(page):
    for n in ('Anguilla', 'Guadeloupe'):
        x, y = I[n][0]
        page.evaluate('()=>{window._k=null;window._n=0}')
        px, py = page.wait_for_function(AIM, arg=[x, y], polling='raf', timeout=60000).json_value()
        if page.w > 700:
            page.mouse.move(px - 3, py); page.wait_for_timeout(400); page.mouse.move(px, py); page.wait_for_timeout(400)
        (page.touchscreen.tap if page.w < 700 else page.mouse.click)(px, py)
        page.wait_for_function('n=>__atlas.S.country===n', arg=n, timeout=15000)
        page.evaluate('closeSide()')
        page.wait_for_timeout(1600)  # closing flies the globe back
