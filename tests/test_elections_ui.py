"""Results maps from site/data/elections: every country's Legislative / Senate / Presidential / Referendum map opens without page errors, is painted,
names its source with a link, and shows its warning (pipelines/elections/v2/caveats.json).
Needs the local server: python -m http.server 8765 --directory site."""
import json
import os

import pytest

from tests.test_conf_ui import browser  # noqa: F401  (fixture)
from tests import test_conf_ui as T

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IDX = json.load(open(os.path.join(ROOT, 'site/data/elections/index.json')))
CAV = json.load(open(os.path.join(ROOT, 'pipelines/elections/v2/caveats.json')))
SHOTS = os.path.join(ROOT, 'tests', 'shots')


def boot(browser, w, h):  # noqa: F811
    ctx = browser.new_context(viewport={'width': w, 'height': h})
    pg = ctx.new_page()
    pg.errors = []
    pg.on('pageerror', lambda e: pg.errors.append(str(e)))
    pg.goto(T.URL)
    pg.wait_for_function('document.querySelector("#boot")&&document.querySelector("#boot").classList.contains("gone")', timeout=90000)
    return ctx, pg


def show(pg, country, kind):
    pg.evaluate('n=>{__atlas.S.ctab="politics";__atlas.openCountry(n,false)}', country)
    pg.wait_for_selector(f'#card [data-elmap="{kind}"]', timeout=30000, state='attached')
    pg.evaluate('k=>document.querySelector(`#card [data-elmap="${k}"]`).click()', kind)
    pg.wait_for_function('([c,k])=>{const E=__atlas.S.el;return E&&E.country===c&&E.kind===k&&E.regs}', arg=[country, kind], timeout=30000)


SHARDS = 6  # independent parts, one process each, all at once: pytest -k "maps and 0-6" ... "maps and 5-6"


@pytest.mark.parametrize('part', range(SHARDS), ids=lambda i: f'{i}-{SHARDS}')
def test_every_results_maps(browser, part):  # noqa: F811
    ctx, pg = boot(browser, 1440, 900)
    bad = []
    for country, ix in list(IDX.items())[part::SHARDS]:
        d = json.load(open(os.path.join(ROOT, f"site/data/elections/{ix['iso3']}.json")))
        for kind in ('legislative', 'senate', 'presidential', 'referendum'):
            if kind not in d:
                continue
            show(pg, country, kind)
            r = pg.evaluate('''()=>({painted:__atlas.S.el.regs.filter(g=>g.col).length,n:Object.keys(__atlas.S.el.el.regions||{}).length,
              others:__atlas.S.el.regs.filter(g=>g.w&&g.w.short==="Others"&&g.r.results.some(p=>p.short!=="Others")).map(g=>g.f.properties.id),cav:document.querySelector(".ell .elcav")?.innerText||"",src:document.querySelector(".ell .elsrc a")?.href||""})''')
            if r['painted'] != (r['n'] or 1):
                bad.append(f"{country} {kind}: painted {r['painted']} of {r['n'] or 1}")
            if set(r['others']) - set(d[kind].get('leaderUnknown', [])):
                bad.append(f"{country} {kind}: Others shown as leader in {r['others'][:4]}")
            if not r['src'].startswith('http'):
                bad.append(f'{country} {kind}: no source link')
            want = d[kind].get('caveat', '')
            if CAV.get(ix['iso3'], {}).get(kind, '') not in want:
                bad.append(f'{country} {kind}: caveats.json warning missing from the data')
            if want not in r['cav'] or bool(want) != bool(r['cav']):
                bad.append(f"{country} {kind}: warning {r['cav']!r}")
            pg.evaluate('()=>document.querySelector("[data-elexit]").click()')
    ctx.close()
    assert not bad, bad[:20]
    assert pg.errors == [], pg.errors[:5]


@pytest.mark.parametrize('name,w,h', [('desktop', 1440, 900), ('phone', 390, 844)])
def test_legend_fits(browser, name, w, h):  # noqa: F811
    ctx, pg = boot(browser, w, h)
    for country, kind in (('Venezuela', 'legislative'), ('Switzerland', 'senate'), ('Argentina', 'senate'),
                          ('Turkey', 'referendum'), ('Bulgaria', 'referendum'), ('Puerto Rico', 'referendum')):
        show(pg, country, kind)
        if w < 760:
            pg.evaluate('()=>__atlas.closeSide&&__atlas.closeSide()')
        pg.wait_for_timeout(2500)
        os.makedirs(SHOTS, exist_ok=True)
        pg.screenshot(path=os.path.join(SHOTS, f'el_{name}_{country}_{kind}.png'))
        b = pg.evaluate('()=>{const r=document.querySelector(".ell")?.getBoundingClientRect();return r&&[r.left,r.top,r.right,r.bottom]}')
        assert b and b[0] >= 0 and b[1] >= 0 and b[2] <= w and b[3] <= h, b
    assert pg.errors == []
    ctx.close()
