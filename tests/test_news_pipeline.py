"""merge_news.py: validation rules from pipelines/news/NEWS.md and the 7-day merge."""
import copy
import json

from pipelines.news import merge_news as M

NAMES = {'France', 'Ukraine', 'Russia', 'Brazil'}
CONF = {'russia-ukraine': {'id': 'russia-ukraine', 'countries': ['Ukraine', 'Russia']}}
U = 'https://example.org/'
WORDS = ' '.join(['word'] * 70)
CMT = {'text': f'Workers struck [1] and wages fell [2]. {WORDS}.\n\nThe ministry said otherwise [3]. {WORDS}.', 'date': '2026-12-21',
       'sources': [{'name': 'A', 'url': U + 'a'}, {'name': 'B', 'url': U + 'b'}, {'name': 'C', 'url': U + 'c'}]}


def story(i, cat='other', level=1, **kw):
    s = {'id': f's{i}', 'cat': cat, 'level': level, 'place': 'Paris, France', 'lat': 48.85, 'lng': 2.35, 'countries': ['France'],
         'headline': 'h', 'summary': 's', 'why': 'w', 'sources': [{'name': 'Src', 'url': U, 'date': '2026-12-20'}]}
    if level > 1:
        s['sources'].append({'name': 'Two', 'url': 'https://example.com/', 'date': '2026-12-10'})
        s['commentary'] = copy.deepcopy(CMT)
    s.update(kw)
    return s


def day(n=26, quota=5, **kw):
    st = [story(i, 'labour' if i < quota else 'other') for i in range(n)]
    d = {'date': '2026-12-21', 'stories': st}
    d.update(kw)
    return d


def errs(d):
    return M.validate(d, NAMES, CONF)


def test_valid_day():
    assert errs(day()) == []


def test_quota_and_reason():
    assert any('quota' in e for e in errs(day(quota=4)))
    assert errs(day(quota=4, quotaShort='Slow news day: only four sourced labour or climate stories.')) == []


def test_unknown_cat_country_and_count():
    d = day()
    d['stories'][0]['cat'] = 'sports'
    d['stories'][1]['countries'] = ['Gaul']
    e = errs(d)
    assert any('unknown cat' in x for x in e) and any("'Gaul'" in x for x in e)
    assert any('stories (24-32' in x for x in errs(day(n=10, quota=5)))


def test_short_day_needs_a_reason():
    assert any('shortDay' in e for e in errs(day(n=10)))
    assert errs(day(n=10, shortDay='Holiday: few fresh, checkable stories.')) == []
    assert any('stories (24-32' in e for e in errs(day(n=7, shortDay='x')))
    assert 'shortDay' not in M.merge({'days': []}, day(n=10, shortDay='x'))['days'][0]


def test_sources_are_dated_and_fresh():
    d = day()
    src = d['stories'][0]['sources'][0]
    src['date'] = '2026-12-18'
    assert errs(d) == []
    src['date'] = '2026-12-17'
    assert any('only fill a quiet day' in e for e in errs(d))        # 4 days old, on a full day
    src['date'] = '2026-12-25'
    assert any('dated after the day' in e for e in errs(d))
    del src['date']
    assert any('publication date' in e for e in errs(d))


def test_major_stories_need_two_outlets():
    d = day()
    d['stories'][6] = story(6, level=2)
    assert errs(d) == []
    d['stories'][6]['sources'][1]['url'] = U + 'other-page'
    assert any('2 different outlets' in e for e in errs(d))


def test_commentary_required_for_major_only():
    d = day()
    d['stories'][6] = story(6, level=2)
    assert errs(d) == []
    del d['stories'][6]['commentary']
    assert any('needs commentary' in x for x in errs(d))
    d['stories'][7] = story(7)
    d['stories'][7]['commentary'] = copy.deepcopy(CMT)
    assert any('only level 2-3' in x for x in errs(d))


def test_commentary_citations():
    d = day()
    s = story(6, level=3)
    s['commentary']['text'] = s['commentary']['text'].replace('[3]', '[4]')
    d['stories'][6] = s
    e = errs(d)
    assert any('[4] has no source' in x for x in e) and any('source 3 is never cited' in x for x in e)


def test_state_media_must_be_attributed():
    d = day()
    s = story(6, level=2)
    s['commentary']['sources'][0]['url'] = 'https://www.xinhuanet.com/x'
    d['stories'][6] = s
    assert any('state media [1]' in x for x in errs(d))
    s['commentary']['text'] = s['commentary']['text'].replace('Workers struck [1]', 'Beijing says workers struck [1]')
    assert errs(d) == []
    s['sources'] = [{'name': 'TASS', 'url': 'https://tass.com/x', 'date': '2026-12-21'}]
    assert any('every source is state media' in x for x in errs(d))


def test_conflict_tags():
    d = day()
    d['stories'][0]['conflict'] = ['russia-ukraine']
    assert any('shares no country' in x for x in errs(d))
    d['stories'][0]['countries'] = ['Ukraine']
    assert errs(d) == []
    d['stories'][0]['conflict'] = ['gone']
    assert any("unknown conflict id 'gone'" in x for x in errs(d))


def test_merge_keeps_seven_days_and_threads(tmp_path):
    old = {'days': [{'date': f'2026-12-{k:02d}', 'stories': [story(0)]} for k in range(10, 20)]}
    d = day()
    d['stories'][0]['thread'] = [{'date': '2026-12-19', 'id': 's0'}]
    m = M.merge(old, d)
    assert [x['date'] for x in m['days']] == ['2026-12-21'] + [f'2026-12-{k}' for k in range(19, 13, -1)]
    assert M.thread_errors(m) == []
    d['stories'][0]['thread'] = [{'date': '2026-12-10', 'id': 's0'}]
    assert M.thread_errors(M.merge(old, d))
    assert 'quotaShort' not in M.merge(old, day(quotaShort='x'))['days'][0]


def test_cli_writes_nothing_on_error(tmp_path):
    news = tmp_path / 'news.json'
    news.write_text(json.dumps({'updated': 'x', 'note': '', 'days': []}))
    bad = tmp_path / 'bad.json'
    bad.write_text(json.dumps(day(quota=0)))
    assert M.main([str(bad), '--news', str(news)]) == 1
    assert json.loads(news.read_text())['days'] == []
    good = tmp_path / 'good.json'
    good.write_text(json.dumps(day()))
    assert M.main([str(good), '--news', str(news)]) == 0
    assert json.loads(news.read_text())['days'][0]['date'] == '2026-12-21'


def test_watch_is_answered():
    d = day()
    d['date'] = '2026-12-26'
    for s in d['stories']:
        s['sources'][0]['date'] = '2026-12-26'
    e = lambda **w: [x for x in errs({**d, **w}) if 'watch' in x]
    assert e() and e(watch={'stories': []}) and e(watch={'stories': [], 'none': 'nothing'}) and e(watch={'stories': ['not-there']})
    assert not e(watch={'stories': [d['stories'][0]['id']]})
    assert not e(watch={'stories': [], 'none': 'Checked the look war list, AP and EFE: no new step in the last three days.'})
    assert 'watch' not in M.merge({'days': []}, {**d, 'watch': {'stories': ['s0']}})['days'][0]


def test_older_stories_only_fill_a_quiet_day():
    def aged(n, when):
        d = day(n=n)
        d['stories'][-1]['sources'][0]['date'] = when
        return errs(d)
    assert aged(24, '2026-12-15') == []                                  # 6 days old, on a day filled to its minimum
    assert any('only fill a quiet day' in e for e in aged(25, '2026-12-15'))
    assert any('days old' in e for e in aged(24, '2026-12-13'))
