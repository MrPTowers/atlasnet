"""Live news: the page against a stand-in artifact database (window.claude.use('db')), as pipelines/news/PUBLISH_PLAN.md describes.
Needs the local server: python -m http.server 8765 --directory site. Run `-k "quick"` and `-k "fault"` as separate processes."""
import copy
import json
import os

import pytest

from tests.test_conf_ui import browser  # noqa: F401  (fixture)
from tests import test_conf_ui as T

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FEED = json.load(open(os.path.join(ROOT, 'site', 'data', 'news.json'), encoding='utf-8'))
STORY = FEED['days'][0]['stories'][0]

STUB = """(()=>{const C=%s,later=(v,ms)=>new Promise(r=>setTimeout(()=>r(v),ms||20));
 const snap=d=>({exists:d!=null,id:'x',data:()=>d&&Object.freeze(d)});
 const q=n=>({orderBy:(f,o)=>({limit:k=>({get:()=>C.mode==='refuse'?Promise.reject(new Error('refused')):C.mode==='hang'?new Promise(()=>{}):
   later({docs:(n==='news'?C.docs:[]).slice().sort((a,b)=>o==='desc'?((a&&a.date)<(b&&b.date)?1:-1):0).slice(0,k).map(snap)})})})});
 const db={collection:q,doc:p=>({get:()=>C.metaFails?Promise.reject(new Error('no')):later(snap(p==='news_meta/feed'?C.meta:null))})};
 window.claude={use:n=>C.mode==='null'?later(null):C.mode==='silent'?new Promise(()=>{}):later(n==='db'?db:null)}})()"""


def day(date, headline, **kw):
    s = copy.deepcopy(STORY)
    s.update(id=f't-{date}', headline=headline, **kw)
    return {'date': date, 'stories': [s]}


def load(browser, docs=(), meta=None, mode='ok', size=(1440, 900), **kw):  # noqa: F811
    ctx = browser.new_context(viewport={'width': size[0], 'height': size[1]}, has_touch=size[0] < 700, is_mobile=size[0] < 700)
    pg = ctx.new_page()
    pg.errors = []
    pg.on('pageerror', lambda e: pg.errors.append(str(e)))
    pg.add_init_script(STUB % json.dumps({'docs': list(docs), 'meta': meta, 'mode': mode, **kw}))
    pg.goto(T.URL)
    pg.wait_for_function('document.querySelector("#boot")&&document.querySelector("#boot").classList.contains("gone")', timeout=60000)
    pg.wait_for_timeout(300)
    r = {'days': pg.evaluate('__atlas.S.news.days.map(d=>d.date)'), 'list': pg.inner_text('#brief'), 'day': pg.inner_text('#day'),
         'boot': pg.evaluate('document.querySelector("#boot").textContent'), 'upd': pg.evaluate('document.querySelector("#upd").textContent'), 'errors': pg.errors,
         'x': pg.evaluate('window.__x===undefined')}
    ctx.close()
    return r


SAVED = [d['date'] for d in FEED['days']]


@pytest.mark.parametrize('size', [(1440, 900), (390, 844)], ids=['desktop', 'phone'])
def test_quick_new_day_and_replaced_day(browser, size):  # noqa: F811
    r = load(browser, [day('2027-01-05', 'A brand new day'), day(SAVED[0], 'A corrected story')], {'updated': '2027-01-06T00:15:00Z'}, size=size)
    assert r['errors'] == [] and r['days'] == ['2027-01-05'] + SAVED and 'JAN 5' in r['day']
    assert 'A brand new day' in r['list'] and r['upd'].startswith('8:15') and 'Live feed · 2 days' in r['boot']


def test_quick_newest_seven_days_and_unknown_category(browser):  # noqa: F811
    r = load(browser, [day(f'2027-01-{i:02}', f'Day {i}', cat='sports') for i in range(1, 10)])
    assert r['errors'] == [] and r['days'] == [f'2027-01-{i:02}' for i in range(9, 2, -1)] + SAVED and 'Day 9' in r['list']


def test_quick_markup_in_a_story_is_text(browser):  # noqa: F811
    r = load(browser, [day('2027-01-05', '<img src=x onerror="window.__x=1">Headline')])
    assert r['errors'] == [] and r['x'] and '<img src=x' in r['list']


@pytest.mark.parametrize('mode', ['null', 'refuse', 'silent', 'hang'])
def test_fault_database_missing_or_slow(browser, mode):  # noqa: F811
    r = load(browser, mode=mode)
    assert r['errors'] == [] and r['days'] == SAVED and 'using saved feed' in r['boot']


def test_fault_empty_database_and_no_feed_document(browser):  # noqa: F811
    r = load(browser, [], metaFails=True)
    assert r['errors'] == [] and r['days'] == SAVED


def test_fault_broken_documents_do_not_stop_the_page(browser):  # noqa: F811
    broken = copy.deepcopy(STORY)
    for k in ('countries', 'headline'):
        broken.pop(k, None)
    link = day('2027-01-06', 'Bad link')['stories'][0]
    link['sources'] = [{'name': 'x', 'url': 'javascript:alert(1)'}]
    docs = [{'date': '2027-01-07', 'stories': 'none'}, {'date': 'tomorrow', 'stories': []}, {'stories': []},
            {'date': '2027-01-06', 'stories': [None, {'id': 'only-an-id'}, broken, link, day('2027-01-06', 'The good one')['stories'][0]]}]
    r = load(browser, docs, {'updated': 'not a date'})
    assert r['errors'] == [] and r['days'] == ['2027-01-06'] + SAVED and 'The good one' in r['list'] and 'Bad link' not in r['list']


def test_fault_day_without_any_usable_story_is_skipped(browser):  # noqa: F811
    r = load(browser, [{'date': '2027-01-06', 'stories': []}, {'date': SAVED[0], 'stories': []}])
    assert r['errors'] == [] and r['days'] == SAVED


@pytest.mark.parametrize('size', [(1440, 900), (390, 844)], ids=['desktop', 'phone'])
def test_quick_a_full_day_and_an_older_story(browser, size):  # noqa: F811
    d = {'date': '2027-01-05', 'stories': []}
    for i in range(32):
        s = day('2027-01-05', f'Story number {i}')['stories'][0]
        s.update(id=f's{i}', sources=[{'name': 'Src', 'url': 'https://example.org/a', 'date': '2026-12-31' if i == 7 else '2027-01-04'}])
        d['stories'].append(s)
    r = load(browser, [d], size=size)
    assert r['errors'] == [] and all(f'Story number {i}' in r['list'] for i in range(32))
    assert r['list'].upper().count('STORY FROM 2026-12-31') == 1 == r['list'].upper().count('STORY FROM')
