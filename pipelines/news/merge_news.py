"""Validate one day of news (pipelines/news/work/<date>.json) against NEWS.md and merge it into site/data/news.json.

Usage: python pipelines/news/merge_news.py <day.json> [--news site/data/news.json] [--check]
--check validates only. Nothing is written if any problem is found (exit 1).
"""
import argparse
import json
import re
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[2]
SITE = ROOT / 'site'
CATS = {'conflict', 'diplomacy', 'trade', 'elections', 'labour', 'climate', 'other'}
QUOTA_CATS = {'labour', 'climate'}
QUOTA = 5
MAX_AGE = 3        # days between a story's newest source and the day's date
OLD_AGE = 7        # for the older stories that fill a quiet day up to its minimum
FULL = (24, 32)    # stories a day; fewer needs a shortDay reason
MIN_STORIES = 8
STATE_MEDIA = {'granma.cu', 'xinhuanet.com', 'news.cn', 'globaltimes.cn', 'chinadaily.com.cn', 'cgtn.com', 'kcna.kp',
               'rt.com', 'tass.com', 'tass.ru', 'sputnikglobe.com', 'presstv.ir', 'irna.ir', 'sana.sy', 'telesurtv.net',
               'prensa-latina.cu'}
ATTRIB = re.compile(r'\b(says?|said|claims?|claimed|according to|states?|stated|insists?|insisted|alleges?|alleged|accuses?|accused|maintains?|asserts?|asserted|argues?|argued)\b', re.I)
NOTE = 'Summaries written by Claude from the linked reporting. Socialist commentary blocks are this site\'s editorial opinion.'
AST = timezone(timedelta(hours=-4))


def host(url):
    h = (urlparse(url).hostname or '').lower()
    return h[4:] if h.startswith('www.') else h


def is_state(url):
    h = host(url)
    return any(h == d or h.endswith('.' + d) for d in STATE_MEDIA)


def good_url(u):
    return isinstance(u, str) and re.match(r'^https?://[^\s/]+\.[^\s]+$', u) is not None


def check_sources(src, where, errs):
    if not isinstance(src, list) or not src:
        errs.append(f'{where}: needs at least one source')
        return []
    for i, x in enumerate(src):
        if not isinstance(x, dict) or not x.get('name') or not good_url(x.get('url')):
            errs.append(f'{where}: source {i + 1} needs a name and an http(s) url')
    return src


def check_dates(src, where, today, errs):
    ages = []
    for i, x in enumerate(src):
        try:
            ages.append((today - datetime.strptime(x['date'], '%Y-%m-%d').date()).days)
        except (KeyError, TypeError, ValueError):
            errs.append(f'{where}: source {i + 1} needs its publication date (YYYY-MM-DD)')
    if ages and min(ages) < -1:
        errs.append(f'{where}: a source is dated after the day')
    elif ages and min(ages) > OLD_AGE:
        errs.append(f'{where}: newest source is {min(ages)} days old (at most {OLD_AGE}, and over {MAX_AGE} only to fill a quiet day)')



def check_fill(stories, today, full, errs):
    """stories 4 to 7 days old may only fill a quiet day up to its minimum"""
    old = []
    for s in stories:
        try:
            if min((today - datetime.strptime(x['date'], '%Y-%m-%d').date()).days for x in s['sources']) > MAX_AGE:
                old.append(s.get('id'))
        except (KeyError, TypeError, ValueError):
            pass
    if old and len(stories) > full:
        errs.append(f'day: stories over {MAX_AGE} days old only fill a quiet day up to {full} stories; this day has {len(stories)}, drop {len(stories) - full} or more of {old}')


def sentences(text):
    return re.split(r'(?<=[.!?])\s+(?=[A-Z"“‘(])', text)


def check_commentary(c, where, errs):
    if not isinstance(c, dict) or not isinstance(c.get('text'), str) or not c['text'].strip():
        errs.append(f'{where}: commentary needs text')
        return
    src = check_sources(c.get('sources'), where + ' commentary', errs)
    if not 3 <= len(src) <= 6:
        errs.append(f'{where}: commentary needs 3 to 6 sources, has {len(src)}')
    text = c['text']
    paras = [p for p in re.split(r'\n\s*\n', text.strip()) if p.strip()]
    if len(paras) != 2:
        errs.append(f'{where}: commentary needs 2 paragraphs, has {len(paras)}')
    words = len(re.sub(r'\[\d+\]', '', text).split())
    if not 110 <= words <= 230:
        errs.append(f'{where}: commentary is {words} words (110-230)')
    refs = [int(m) for m in re.findall(r'\[(\d+)\]', text)]
    if not refs:
        errs.append(f'{where}: commentary cites nothing')
    for r in refs:
        if not 1 <= r <= len(src):
            errs.append(f'{where}: commentary marker [{r}] has no source')
    for i in range(1, len(src) + 1):
        if i not in refs:
            errs.append(f'{where}: commentary source {i} is never cited')
    for sent in sentences(text):
        for r in map(int, re.findall(r'\[(\d+)\]', sent)):
            if 1 <= r <= len(src) and is_state(src[r - 1].get('url', '')) and not ATTRIB.search(sent):
                errs.append(f'{where}: state media [{r}] must be quoted as a government view (says/claims/according to): "{sent[:80]}"')
    if c.get('date') is not None and not re.match(r'^\d{4}-\d{2}-\d{2}$', str(c['date'])):
        errs.append(f'{where}: commentary date must be YYYY-MM-DD')


def check_watch(day, errs):
    """the standing question of NEWS.md, "Never miss": is there a new step towards war or intervention in the Caribbean or Latin America?"""
    if day['date'] < '2026-12-26':
        return
    w = day.get('watch') or {}
    ids, none = w.get('stories') or [], w.get('none')
    if set(ids) - {s.get('id') for s in day['stories']}:
        errs.append(f'day: watch names a story that is not in the day: {ids}')
    if not ids and not (isinstance(none, str) and len(none.split()) >= 8):
        errs.append('day: watch is empty: name the story on war or intervention in the Caribbean and Latin America, or say in `none` what was looked at and why there is no story')


def validate(day, names, conflicts):
    errs = []
    date = day.get('date')
    if not isinstance(date, str) or not re.match(r'^\d{4}-\d{2}-\d{2}$', date):
        return ['day: date must be YYYY-MM-DD']
    st = day.get('stories')
    if not isinstance(st, list) or not st:
        return ['day: no stories']
    try:
        today = datetime.strptime(date, '%Y-%m-%d').date()
    except ValueError:
        return ['day: date is not a real date']
    short = isinstance(day.get('shortDay'), str) and day['shortDay'].strip()
    if not (MIN_STORIES if short else FULL[0]) <= len(st) <= FULL[1]:
        errs.append(f'day: {len(st)} stories ({FULL[0]}-{FULL[1]}; {MIN_STORIES}-{FULL[0] - 1} only with a shortDay reason)')
    check_fill(st, today, FULL[0], errs)
    ids = set()
    for k, s in enumerate(st):
        w = f'story {k + 1} ({s.get("id", "?")})'
        sid = s.get('id')
        if not isinstance(sid, str) or not re.match(r'^[a-z0-9]+(-[a-z0-9]+)*$', sid):
            errs.append(f'{w}: id must be kebab-case')
        elif sid in ids:
            errs.append(f'{w}: duplicate id')
        ids.add(sid)
        if s.get('cat') not in CATS:
            errs.append(f'{w}: unknown cat {s.get("cat")!r}')
        if s.get('level') not in (1, 2, 3):
            errs.append(f'{w}: level must be 1, 2 or 3')
        for f in ('place', 'headline', 'summary', 'why'):
            if not isinstance(s.get(f), str) or not s[f].strip():
                errs.append(f'{w}: {f} is empty')
        lat, lng = s.get('lat'), s.get('lng')
        if not (isinstance(lat, (int, float)) and -90 <= lat <= 90 and isinstance(lng, (int, float)) and -180 <= lng <= 180):
            errs.append(f'{w}: lat/lng out of range')
        cs = s.get('countries')
        if not isinstance(cs, list) or not cs:
            errs.append(f'{w}: needs countries')
            cs = []
        for c in cs:
            if c not in names:
                errs.append(f'{w}: unknown country {c!r} (use countries.json names)')
        src = check_sources(s.get('sources'), w, errs)
        if src and all(is_state(x.get('url', '')) for x in src):
            errs.append(f'{w}: every source is state media; add an independent one')
        check_dates(src, w, today, errs)
        if s.get('level') in (2, 3) and src and len({host(x.get('url', '')) for x in src if isinstance(x, dict)}) < 2:
            errs.append(f'{w}: level {s["level"]} story needs sources from 2 different outlets')
        for cid in s.get('conflict') or []:
            c = conflicts.get(cid)
            if c is None:
                errs.append(f'{w}: unknown conflict id {cid!r}')
            elif not set(c.get('countries') or []) & set(cs):
                errs.append(f'{w}: conflict {cid!r} shares no country with the story')
        for t in s.get('thread') or []:
            if not isinstance(t, dict) or not re.match(r'^\d{4}-\d{2}-\d{2}$', str(t.get('date'))) or not t.get('id'):
                errs.append(f'{w}: thread entries need date and id')
        if s.get('level') in (2, 3):
            if 'commentary' not in s:
                errs.append(f'{w}: level {s["level"]} story needs commentary')
            else:
                check_commentary(s['commentary'], w, errs)
        elif s.get('commentary') is not None:
            errs.append(f'{w}: only level 2-3 stories get commentary')
    q = sum(1 for s in st if s.get('cat') in QUOTA_CATS)
    if q < QUOTA and not (isinstance(day.get('quotaShort'), str) and day['quotaShort'].strip()):
        errs.append(f'day: {q} labour/climate stories, quota is {QUOTA} (or explain in quotaShort)')
    check_watch(day, errs)
    return errs


def merge(news, day, now=None):
    now = now or datetime.now(AST)
    by = {d['date']: d for d in news.get('days', [])}
    out = {k: v for k, v in day.items() if k not in ('quotaShort', 'shortDay', 'watch')}
    for s in out['stories']:
        s.setdefault('space', False)
        s.setdefault('thread', [])
    by[day['date']] = out
    days = sorted(by.values(), key=lambda d: d['date'], reverse=True)[:7]
    return {'updated': now.isoformat(timespec='seconds'), 'note': NOTE, 'days': days}


def thread_errors(news):
    have = {(d['date'], s['id']) for d in news['days'] for s in d['stories']}
    errs = []
    for d in news['days']:
        for s in d['stories']:
            for t in s.get('thread') or []:
                if (t.get('date'), t.get('id')) not in have:
                    errs.append(f'{d["date"]} {s["id"]}: thread points at {t.get("date")} {t.get("id")}, not in the last 7 days')
    return errs


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('day')
    ap.add_argument('--news', default=str(SITE / 'data/news.json'))
    ap.add_argument('--check', action='store_true')
    a = ap.parse_args(argv)
    day = json.loads(Path(a.day).read_text())
    names = {f['properties']['n'] for f in json.loads((SITE / 'data/countries.json').read_text())['features']}
    cj = SITE / 'data/conflicts.json'
    conflicts = {c['id']: c for c in json.loads(cj.read_text()).get('conflicts', [])} if cj.exists() else {}
    errs = validate(day, names, conflicts)
    news_path = Path(a.news)
    news = json.loads(news_path.read_text()) if news_path.exists() else {'days': []}
    merged = merge(news, day) if not errs else None
    if merged:
        errs += thread_errors(merged)
    if errs:
        print(f'{len(errs)} problem(s), nothing written:')
        print('\n'.join('  ' + e for e in errs))
        return 1
    q = sum(1 for s in day['stories'] if s['cat'] in QUOTA_CATS)
    print(f'{day["date"]}: {len(day["stories"])} stories, {q} labour/climate, '
          f'{sum(1 for s in day["stories"] if s.get("commentary"))} with commentary')
    if not a.check:
        news_path.write_text(json.dumps(merged, ensure_ascii=False, indent=1) + '\n')
        print(f'wrote {news_path} ({len(merged["days"])} days)')
    return 0


if __name__ == '__main__':
    sys.exit(main())
