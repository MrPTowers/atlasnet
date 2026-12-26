"""Checks one day of ATLAS - Borikén news against NEWS.md.

    python3 -m pipelines.boriken.news.check pipelines/boriken/news/work/<date>.json [--offline]
Rules first, then every source is opened and its quote looked for on the page. Exit 1 when anything is wrong."""
import json
import re
import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import date
from pathlib import Path

from pipelines.boriken.news.look import BYFEED, article
from pipelines.boriken.web import page as web
from pipelines.news.merge_news import check_fill, check_watch, good_url, host, is_state

ROOT = Path(__file__).resolve().parents[3]
CATS = ('labour', 'land', 'colony', 'services', 'politics', 'other')
MOVE = CATS[:3]
BARRED = {'cibercuba.com'}
SAYS = re.compile(r'\b(says?|said|claims?|claimed|according to|dice|dijo|según|afirma|afirmó|sostiene|asegura|aseguró)\b', re.I)
page = lambda u: article(u) if any(d in u for d in BYFEED) else web(u)      # those two outlets offer their text in an open feed
flat = lambda s: re.sub(r'[\W_]+', '', s).lower()


def pair(o, w, errs):
    if not (isinstance(o, dict) and set(o) == {'es', 'en'} and all(isinstance(v, str) and v.strip() for v in o.values())):
        errs.append(f'{w}: needs es and en')
        return False
    return True


def sources(src, w, errs, day=None):
    if not isinstance(src, list) or not src:
        errs.append(f'{w}: needs sources')
        return []
    ages = []
    for i, s in enumerate(src, 1):
        if not (s.get('name') and good_url(s.get('url')) and s['url'].startswith('https://')):
            errs.append(f'{w}: source {i} needs a name and an https url')
            continue
        if any(host(s['url']) == b or host(s['url']).endswith('.' + b) for b in BARRED):
            errs.append(f'{w}: {host(s["url"])} is not allowed')
        n = len(str(s.get('quote') or '').split())
        if not 6 <= n <= 60:
            errs.append(f'{w}: source {i} needs a quote of 8 to 40 words, has {n}')
        if day:
            try:
                ages.append((day - date.fromisoformat(s['date'])).days)
            except (KeyError, TypeError, ValueError):
                errs.append(f'{w}: source {i} needs its publication date')
    if ages and min(ages) < -1:
        errs.append(f'{w}: a source is dated after the day')
    elif ages and min(ages) > 7:
        errs.append(f'{w}: newest source is {min(ages)} days old (at most 7, and over 3 only to fill a quiet day)')
    return src


def commentary(c, w, errs):
    if not isinstance(c, dict) or not pair(c.get('text'), w + ' commentary', errs):
        return
    src = sources(c.get('sources'), w + ' commentary', errs)
    if not 3 <= len(src) <= 6:
        errs.append(f'{w}: commentary needs 3 to 6 sources, has {len(src)}')
    for l, t in c['text'].items():
        n = len(re.sub(r'\[\d+\]', '', t).split())
        if not 90 <= n <= 190 or len(re.split(r'\n\s*\n', t.strip())) != 2:
            errs.append(f'{w}: commentary ({l}) is {n} words, needs 90 to 170 in two paragraphs')
        if set(map(int, re.findall(r'\[(\d+)\]', t))) != set(range(1, len(src) + 1)):
            errs.append(f'{w}: commentary ({l}) must cite every source and no other')
        for s in re.split(r'(?<=[.!?])\s+', t):
            for i in map(int, re.findall(r'\[(\d+)\]', s)):
                if i <= len(src) and is_state(src[i - 1].get('url', '')) and not SAYS.search(s):
                    errs.append(f'{w}: state media [{i}] only as what that government says')


def validate(d, muns, known=()):
    errs, st = [], d.get('stories')
    try:
        day = date.fromisoformat(d['date'])
    except (KeyError, TypeError, ValueError):
        return ['day: needs a real date']
    full, most = (10, 15) if d['date'] >= '2026-12-26' else (5, 8)      # the first day was made under the older numbers
    if not isinstance(st, list) or not (3 if d.get('shortDay') else full) <= len(st) <= most:
        errs.append(f'day: {len(st or [])} stories ({full} to {most}; fewer, but at least 3, only with a shortDay reason)')
    st = st or []
    if len({s.get('id') for s in st}) < len(st):
        errs.append('day: duplicate id')
    if sum(s.get('cat') in MOVE for s in st) * 2 < len(st):
        errs.append('day: at least half must be labour, land or colony')
    if sum(s.get('level') in (2, 3) for s in st) > 5:
        errs.append('day: at most 5 stories at level 2 or 3')
    for s in st:
        w = s.get('id') or '?'
        if not re.fullmatch(r'[a-z0-9]+(-[a-z0-9]+)*', w):
            errs.append(f'{w}: id must be kebab-case')
        if s.get('cat') not in CATS or s.get('level') not in (1, 2, 3):
            errs.append(f'{w}: unknown cat or level')
        for f in ('headline', 'summary', 'why'):
            pair(s.get(f), f'{w} {f}', errs)
        if not isinstance(s.get('mun'), list) or set(s['mun']) - set(muns):
            errs.append(f'{w}: mun must be a list of names from map.json, has {s.get("mun")}')
        src = sources(s.get('sources'), w, errs, day)
        if src and all(is_state(x.get('url', '')) for x in src):
            errs.append(f'{w}: every source is state media')
        if s.get('level') in (2, 3):
            if len({host(x.get('url', '')) for x in src}) < 2:
                errs.append(f'{w}: level {s["level"]} needs two outlets')
            commentary(s.get('commentary'), w, errs)
        elif s.get('commentary'):
            errs.append(f'{w}: only level 2 and 3 carry commentary')
        for t in s.get('thread') or []:
            if (t.get('date'), t.get('id')) not in known:
                errs.append(f'{w}: thread points at an unknown story {t}')
    check_fill(st, day, full, errs)
    check_watch({**d, 'stories': st}, errs)
    return errs


def quotes(d):
    todo = [(s['id'], x) for s in d['stories'] for x in s['sources'] + (s.get('commentary') or {}).get('sources', [])]
    urls = list(dict.fromkeys(x['url'] for _, x in todo))
    with ThreadPoolExecutor(8) as ex:
        P = dict(zip(urls, map(flat, ex.map(page, urls))))
    for u in urls:
        if len(P[u]) < 800:                     # a refusal or a slow answer: once more, alone
            P[u] = flat(page(u))
    return [f'{i}: quote not on the page ({len(P[x["url"]])} characters read) {x["url"]}: "{x["quote"][:70]}"' for i, x in todo if flat(x['quote']) not in P[x['url']]]


def known_stories():
    f = ROOT / 'boriken/data/news.json'
    return {(x['date'], s['id']) for x in json.loads(f.read_text())['days'] for s in x['stories']} if f.exists() else set()


def main(a):
    d = json.loads(Path(a[0]).read_text())
    errs = validate(d, json.loads((ROOT / 'boriken/data/map.json').read_text())['mun'], known_stories())
    if '--offline' not in a and not errs:
        errs = quotes(d)
    print('\n'.join(errs) or f'{d["date"]}: {len(d["stories"])} stories, no problems')
    return 1 if errs else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
