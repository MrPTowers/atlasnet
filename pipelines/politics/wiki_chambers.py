"""Script half of the politics redo: chambers, seats and party positions from Wikipedia infoboxes.

For every country in the job files (pipelines/politics/v2/jobs/*.json):
  1. the country's (or territory's) English Wikipedia infobox gives the legislature and its upper/lower houses;
  2. each chamber's infobox gives total seats and the "Political groups" (wiki_sync.parse_groups), with
     Wikipedia's own government/opposition headings kept as `wikiBloc` (a hint for the helpers, not the side);
  3. each party's infobox gives its "Political position" (wikitext, 50 party pages a request: positions()).
Every value carries a permanent link to the revision it was read from (oldid).

python pipelines/politics/wiki_chambers.py [--only Portugal India]   -> pipelines/politics/v2/script/chambers.json
Pages are cached by wiki_sync.fetch (24 h) and requests are paced (1.5 s).
Helpers (RESEARCH.md) then do leaders, cabinet, sides and elections, and check these seats against an official page.
"""
import argparse, glob, json, os, re, sys, time, urllib.error, urllib.parse, urllib.request
from bs4 import BeautifulSoup

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import wiki_sync as W

ROOT = W.ROOT
OUT = os.path.join(ROOT, 'pipelines/politics/v2/script/chambers.json')
# ATLAS name -> Wikipedia article, where the name alone is ambiguous or differs
TITLES = {
    'Georgia': 'Georgia (country)', 'St-Martin': 'Collectivity of Saint Martin', 'St-Barthélemy': 'Saint Barthélemy',
    'Pitcairn Is.': 'Pitcairn Islands', 'St. Pierre and Miquelon': 'Saint Pierre and Miquelon',
    'Saint Helena': 'Saint Helena, Ascension and Tristan da Cunha', 'Congo': 'Republic of the Congo',
    'DR Congo': 'Democratic Republic of the Congo', 'Macao': 'Macau', 'Micronesia': 'Federated States of Micronesia',
    'Wallis and Futuna': 'Wallis and Futuna', 'Åland': 'Åland', 'U.S. Virgin Islands': 'United States Virgin Islands',
    'Palestine': 'State of Palestine', 'Ireland': 'Republic of Ireland', 'Gambia': 'The Gambia', 'Bahamas': 'The Bahamas',
}
POS = [('far-left', r'far[- ]left'), ('far-right', r'far[- ]right'), ('centre-left', r'cent(re|er)[- ]left'),
       ('centre-right', r'cent(re|er)[- ]right'), ('left', r'left'), ('right', r'right'),
       ('big-tent', r'big[- ]tent|syncretic|catch[- ]all'), ('centre', r'cent(re|er)|radical cent')]


def permalink(r):
    return f"https://en.wikipedia.org/w/index.php?title={urllib.parse.quote(r['title'].replace(' ', '_'))}&oldid={r['revid']}"


def infobox_rows(html):
    S = BeautifulSoup(html, 'lxml')
    for th in S.select('table.infobox th'):
        td = th.find_next_sibling('td')
        if td: yield th.get_text(' ', strip=True), td


def wiki_link(td):
    a = td.find('a', href=re.compile(r'^/wiki/[^:]+$'))
    return urllib.parse.unquote(a['href'][6:]).replace('_', ' ') if a else None


def chambers_of(country):
    r = W.fetch(TITLES.get(country, country))
    if 'error' in r: return None, f"country article: {r['error']}"
    leg, up, lo = None, None, None
    for th, td in infobox_rows(r['html']):
        t = th.lower().lstrip('• ').strip()
        if t.startswith('legislature') and not leg: leg = wiki_link(td)
        elif t.startswith('upper house') and not up: up = wiki_link(td)
        elif t.startswith('lower house') and not lo: lo = wiki_link(td)
    out = [(up, 'upper'), (lo, 'lower')] if up and lo else [(leg, 'unicameral')] if leg else []
    return {'country': permalink(r), 'list': [(t, k) for t, k in out if t]}, None


def position(title):
    r = W.fetch(title)
    if 'error' in r: return None, None
    for th, td in infobox_rows(r['html']):
        if re.search(r'political\s+position|^position$', th, re.I):
            txt = W.clean(td.get_text(' ')).lower()
            first = re.split(r'\bto\b|,|/|\(|\[', txt)[0]  # "Centre-left to left-wing" -> first value
            for lab, rx in POS:
                if re.search(rx, first): return lab, permalink(r)
            return None, permalink(r)
    return None, None


POSF = os.path.join(ROOT, 'pipelines/politics/v2/script/positions.json')


def param_value(txt, names):
    """The raw value of an infobox parameter, up to the next top-level '|' line (templates and links balanced)."""
    m = re.search(r'\n\s*\|\s*(?:%s)\s*=' % '|'.join(names), txt)
    if not m: return None
    i, depth, out = m.end(), 0, []
    while i < len(txt):
        two = txt[i:i + 2]
        if two in ('{{', '[['): depth += 1; out.append(two); i += 2; continue
        if two in ('}}', ']]'):
            if depth == 0: break  # end of the infobox
            depth -= 1; out.append(two); i += 2; continue
        if txt[i] == '|' and depth == 0: break
        out.append(txt[i]); i += 1
    return ''.join(out)


def wikitext_position(txt):
    v = param_value(txt, ['political_position', 'position'])
    if v is None: return None, False
    if re.search(r"'''\s*(social|fiscal|economic|economically|socially|cultural)", v, re.I): return None, True  # split positions: no single placement
    v = re.sub(r'<ref[^>]*/>|<ref[^>]*>.*?</ref>|<!--.*?-->', '', v, flags=re.S)
    for _ in range(4): v = re.sub(r'\{\{\s*(?:cite|sfn|efn|citation|refn|rp|nbsp|wikidata)[^{}]*\}\}', '', v, flags=re.I)
    v = re.sub(r'\[\[(?:[^|\]]*\|)?([^\]]*)\]\]', r'\1', v)
    v = re.sub(r'\{\{\s*(?:nowrap|nobr|ubl|unbulleted list|plainlist|plain list|hlist|flatlist|enum|tree list|small)\s*', '', v, flags=re.I)
    v = re.sub(r'class\s*=\s*\w+', '', v).replace('{{', '').replace('}}', '')
    parts = [x.strip() for x in re.split(r'\bto\b|,|/|\(|\n|\*|<br\s*/?>|\|', v.lower()) if x.strip()]
    if not parts: return None, False  # empty or built elsewhere (e.g. from Wikidata): read the rendered page
    for lab, rx in POS:
        if re.search(rx, parts[0]): return lab, True
    return None, True


def positions(res):
    """Party positions from each party article's infobox wikitext, 50 titles a request; cached in positions.json."""
    cache = json.load(open(POSF)) if os.path.exists(POSF) else {}
    want = sorted({p['article'] for v in res.values() for c in v.get('chambers', []) for p in c.get('parties', [])
                   if p.get('article') and p['article'] not in cache and not W.IND.search(p['short']) and not W.VAC.search(p['short'])})
    print('party pages to read:', len(want), flush=True)
    for i in range(0, len(want), 50):
        chunk = want[i:i + 50]
        q = urllib.parse.urlencode({'action': 'query', 'prop': 'revisions', 'rvprop': 'content|ids', 'rvslots': 'main',
                                    'titles': '|'.join(chunk), 'redirects': 1, 'format': 'json', 'formatversion': 2, 'maxlag': 5})
        J = None
        for attempt in range(6):
            time.sleep(max(0, W._last[0] + 1.5 - time.time())); W._last[0] = time.time()
            try:
                J = json.load(urllib.request.urlopen(urllib.request.Request(W.API + '?' + q, headers=W.UA), timeout=60)); break
            except urllib.error.HTTPError as e:
                if e.code in (429, 503): time.sleep(int(e.headers.get('Retry-After') or 0) or 20 * (attempt + 1)); continue
                raise
        if not J: print('gave up on a chunk', flush=True); continue
        back = {}
        for x in J['query'].get('normalized', []) + J['query'].get('redirects', []): back.setdefault(x['to'], []).append(x['from'])
        def origins(t):
            out, todo = [], [t]
            while todo:
                u = todo.pop(); out.append(u); todo += back.get(u, [])
            return out
        for pg in J['query']['pages']:
            if pg.get('missing') or not pg.get('revisions'): val = [None, None]
            else:
                rv = pg['revisions'][0]
                lab, found = wikitext_position(rv['slots']['main']['content'])
                link = f"https://en.wikipedia.org/w/index.php?title={urllib.parse.quote(pg['title'].replace(' ', '_'))}&oldid={rv['revid']}"
                val = [lab, link] if found else list(position(pg['title']))  # rendered infobox (one request)
            for t in origins(pg['title']):
                if t in chunk: cache[t] = val
        for t in chunk: cache.setdefault(t, [None, None])
        json.dump(cache, open(POSF, 'w'), ensure_ascii=False, indent=0)
        print(f'  {min(i + 50, len(want))}/{len(want)}', flush=True)
    for v in res.values():
        for c in v.get('chambers', []):
            for p in c.get('parties', []):
                if p.get('article') in cache and not W.IND.search(p['short']) and not W.VAC.search(p['short']):
                    p['position'], p['positionSource'] = cache[p['article']]


def total_seats(html):
    for th, td in infobox_rows(html):
        if re.fullmatch(r'seats', th.strip(), re.I):
            m = re.search(r'\d[\d,]*', td.get_text(' '))
            if m: return int(m.group().replace(',', ''))
    return None


def chamber(title, kind):
    r = W.fetch(title)
    if 'error' in r: return {'title': title, 'type': kind, 'error': r['error']}
    g = W.parse_groups(r['html'])
    S = BeautifulSoup(r['html'], 'lxml')
    name = r['title']
    c = {'name': re.sub(r'\s*\(.*\)$', '', name), 'article': name, 'type': kind, 'total': total_seats(r['html']),
         'source': permalink(r), 'sourceType': 'wikipedia', 'parties': [], 'flags': []}
    if not g:
        c['flags'].append('no political groups in the infobox'); return c
    ents = [e for e in g['entries'] if not e['group']]
    top = min((e['depth'] for e in ents), default=0)
    rows = [e for e in ents if e['depth'] == top]
    s = sum(e['seats'] for e in rows)
    if c['total'] and s != c['total']:
        alt = sum(e['seats'] for e in ents)  # sub-rows only (e.g. a list nested under every heading)
        if alt == c['total']: rows, s = ents, alt
        else: c['flags'].append(f'groups add to {s}, infobox seats {c["total"]}')
    for e in rows:
        link = e['links'][0] if e['links'] else None
        pos, psrc = None, None  # filled by positions(), 50 party pages a request
        full = re.sub(r'\s*\(.*\)$', '', link) if link and not W.IND.search(e['name']) and not W.VAC.search(e['name']) else e['name']
        c['parties'].append({'name': full, 'short': e['name'], 'seats': e['seats'], 'article': link, 'wikiBloc': e['bloc'],
                             'wikiHeading': e['head'], 'position': pos, 'positionSource': psrc})
    if not c['total']: c['total'] = s
    return c


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--only', nargs='*')
    a = ap.parse_args()
    names = []
    for f in sorted(glob.glob(os.path.join(ROOT, 'pipelines/politics/v2/jobs/*.json'))):
        names += [c['country'] for c in json.load(open(f))['countries']]
    if a.only: names = [n for n in names if n in a.only]
    res = json.load(open(OUT)) if os.path.exists(OUT) else {}
    for i, n in enumerate(names):
        if n in res and 'error' not in res[n] and not a.only: continue  # resume
        cs, err = chambers_of(n)
        if err: res[n] = {'error': err}; print(n, err, flush=True); continue
        res[n] = {'countrySource': cs['country'], 'chambers': [chamber(t, k) for t, k in cs['list']]}
        fl = [f"{c.get('name', c.get('title'))}: {x}" for c in res[n]['chambers'] for x in c.get('flags', []) + ([c['error']] if 'error' in c else [])]
        print(f"{i + 1}/{len(names)} {n}: {len(res[n]['chambers'])} chambers" + (f"; {'; '.join(fl)}" if fl else ''), flush=True)
        if i % 5 == 4: json.dump(res, open(OUT, 'w'), ensure_ascii=False, indent=1)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    json.dump(res, open(OUT, 'w'), ensure_ascii=False, indent=1)
    positions(res)
    json.dump(res, open(OUT, 'w'), ensure_ascii=False, indent=1)


if __name__ == '__main__':
    main()
