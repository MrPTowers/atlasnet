"""Which countries' politics moved since the last monthly run? No agent involved.

  python3 pipelines/monthly/watch.py                       -> raw/monthly/watch.json + watch.md: countries and why
  python3 pipelines/monthly/watch.py --accept [--except X Y]   after the new politics.json is built: read again and
                                                           remember it (not for X, Y, which stay open)

Four signals, each compared with state.json so that a known difference is reported once and not every month:
  office   the country's row in Wikipedia's lists of current office holders changed and doesn't name ours (the minister
           lists are often months behind: never copy a name from them)
  source   a name has disappeared from the page we cite for it (covers all posts, the strongest signal)
  chamber  the political groups in the chamber's Wikipedia infobox changed (parties, seats or blocs); to compare them
           with ours run pipelines/politics/wiki_sync.py --only "<country>" ...
  vote     election-calendar.json has a vote certified since, or one whose result needs checking
  dates    (for the calendar, in dates.json) Wikipedia's lists of this and next year's elections added or moved a vote
A signal only says where to look. What goes into the data comes from RESEARCH.md's sources, official first.
Not covered: a change of labour, health or environment minister whose cited page is a Wikipedia article on an old cabinet.
"""
import argparse
import glob
import html
import json
import pathlib
import re
import subprocess
import sys
import time
import unicodedata
import urllib.parse
from concurrent.futures import ThreadPoolExecutor

import infobox

ROOT = pathlib.Path(__file__).resolve().parents[2]
W = ROOT / 'raw/monthly'
STATE = ROOT / 'pipelines/monthly/state.json'
UA = 'atlas-wiki-sync/1.0 (static site data check)'
LISTS = {'List of current heads of state and government': ('headOfState', 'headOfGovernment'), 'List of current foreign ministers': ('Foreign affairs',),
         'List of current defence ministers': ('Defence',), 'List of current finance ministers': ('Finance',), 'List of current interior ministers': ('Interior',)}
AKA = {'DR Congo': ['Democratic Republic of the Congo'], 'Congo': ['Republic of the Congo'], "Côte d'Ivoire": ['Ivory Coast'], 'Czechia': ['Czech Republic'], 'Timor-Leste': ['East Timor'],
       'Cabo Verde': ['Cape Verde'], 'Palestine': ['State of Palestine'], 'Micronesia': ['Federated States of Micronesia'], 'Turkey': ['Türkiye'], 'Bahamas': ['The Bahamas'], 'Gambia': ['The Gambia'],
       'St. Kitts and Nevis': ['Saint Kitts and Nevis'], 'St. Lucia': ['Saint Lucia'], 'St. Vincent and the Grenadines': ['Saint Vincent and the Grenadines'], 'Vatican': ['Vatican City'], 'Ireland': ['Republic of Ireland']}


def norm(s):
    s = unicodedata.normalize('NFKD', html.unescape(s or '').translate(str.maketrans('ıøłđßæœð', 'iolds' + 'aod'))).encode('ascii', 'ignore').decode().lower()
    return ' ' + re.sub(r'[^a-z0-9]+', ' ', s) + ' '


def named(name, text):
    """Is this person in the text? Spelling and name order differ between pages, so half of the name's words are enough."""
    w = [x for x in norm(name).split() if len(x) > 2] or norm(name).split()
    return sum(f' {x} ' in text for x in w) >= max(1, len(w) / 2)


def wiki(titles):
    """{title asked for: wikitext} in batches of 25."""
    out = {}
    for i in range(0, len(titles), 25):
        T, cont = titles[i:i + 25], {}
        got, back = {}, {}
        while True:
            q = {'action': 'query', 'prop': 'revisions', 'rvprop': 'content', 'rvslots': 'main', 'redirects': 1, 'format': 'json', 'formatversion': 2, 'maxlag': 5, 'titles': '|'.join(T), **cont}
            for n in range(6):
                r = subprocess.run(['curl', '-s', '--compressed', '--max-time', '60', '-A', UA, '--data', urllib.parse.urlencode(q), 'https://en.wikipedia.org/w/api.php'], capture_output=True, text=True).stdout
                try:
                    J = json.loads(r); assert 'query' in J; break
                except (ValueError, AssertionError):
                    J = None; time.sleep(8 * (n + 1))
            if not J:
                raise SystemExit('Wikipedia does not answer: ' + r[:200])
            for m in J['query'].get('normalized', []) + J['query'].get('redirects', []):
                back[m['from']] = m['to']
            for p in J['query']['pages']:
                if p.get('revisions'):
                    got[p['title']] = p['revisions'][0]['slots']['main']['content']
            if 'continue' not in J:
                break
            cont = J['continue']; time.sleep(1)
        for t in T:
            k = t
            for _ in range(3):
                k = back.get(k, k)
            if k in got:
                out[t] = got[k]
        time.sleep(1)
    return out


def rows_of(text, names):
    """{country: normalised text of its rows} of a wikitable whose rows name the country with a flag template or a link."""
    out, cur = {}, None
    lead = {norm(a): n for n in names for a in [n, *AKA.get(n, [])]}
    for row in re.split(r'\n\|-', text)[1:]:
        m = re.search(r'\{\{\s*(?:flag|flagcountry|flagdeco|flag\+link|flagu|flagicon)[^|}]*\|\s*([^|}]+)', row, re.I)
        c = lead.get(norm(m.group(1))) if m else None
        if not c:
            c = next((lead[norm(x)] for x in re.findall(r'\[\[(?:[^|\]]*\|)?([^\]|]+)\]\]', row[:400]) if norm(x) in lead), None)
        cur = c or cur
        if cur:
            out[cur] = out.get(cur, '') + norm(re.sub(r'<ref.*?(/>|</ref>)', ' ', row, flags=re.S))
    return out


def election_dates(text, names):
    """{country: ['16 January: President, Senate', ...]} of a 'national electoral calendar' article."""
    lead = {norm(a): n for n in names for a in [n, *AKA.get(n, [])]}
    out, day, month = {}, '', ''
    for x in re.sub(r'(?s)<!--.*?-->|<ref[^>/]*/>|<ref.*?</ref>', '', text).split('\n'):
        if h := re.match(r'==+\s*(.*?)\s*==+', x):
            month = h.group(1); continue
        if not x.startswith('*'):
            continue
        t = ' '.join(re.sub(r'\[\[(?:[^|\]]*\|)?([^\]]*)\]\]', r'\1', x).lstrip('* ').split())
        if m := re.match(r'(\d{1,2} \w+|\w+ \d{1,2}|\w+)\s*:\s*(.*)', t):
            day, t = m.group(1), m.group(2)
        elif not x.startswith('**'):
            day = month
        c = next((n for a, n in sorted(lead.items(), key=lambda q: -len(q[0])) if norm(t).startswith(a)), None)
        if c:
            out.setdefault(c, []).append(f'{day}: {t}'[:160])
    return out


def current():
    rows = {}
    for f in sorted(glob.glob(str(ROOT / 'pipelines/politics/v2/out/*.json'))):
        for c in json.load(open(f, encoding='utf-8')):
            rows[c['country']] = c
    return rows


def people(c):
    for k, v in (c.get('leaders') or {}).items():
        if v and v.get('name'):
            yield k, v['name'], v.get('source')
    for x in c.get('cabinet') or []:
        if x.get('name'):
            yield x['role'], x['name'], x.get('source')


def title(u):
    m = re.search(r'//en\.(?:m\.)?wikipedia\.org/wiki/([^#?]+)', u or '') or re.search(r'//en\.wikipedia\.org/w/index\.php\?(?:.*&)?title=([^&#]+)', u or '')
    return urllib.parse.unquote(m.group(1)).replace('_', ' ') if m else None


def page(u):
    r = subprocess.run(['curl', '-sL', '--compressed', '--max-time', '30', '-w', '\n%{http_code}', u], capture_output=True)
    body, _, code = r.stdout.rpartition(b'\n')
    t = norm(re.sub(r'<[^>]+>', ' ', re.sub(r'(?s)<(script|style)\b.*?</\1>', ' ', body.decode('utf-8', 'ignore'))))
    return t if code == b'200' and len(t) > 400 else None  # blocked or empty: says nothing


def read_now():
    C = current()
    now = {'date': time.strftime('%Y-%m-%d'), 'office': {}, 'source': {}, 'chamber': {}, 'vote': {}, 'dates': {}}
    who = [(n, k, p, u) for n, c in C.items() for k, p, u in people(c)]
    W1 = wiki(sorted(set(LISTS) | {t for *_, u in who if (t := title(u))}))
    for lst, keys in LISTS.items():
        R = rows_of(W1[lst], C)
        print(f'{lst}: {len(R)} countries read')
        if len(R) < 120:
            raise SystemExit('the list has changed its layout: fix rows_of()')
        for n, k, p, _ in who:
            if k in keys and n in R and not named(p, R[n]):
                now['office'][f'{n}|{k}'] = [p, ' '.join(R[n].split())[:300]]
    urls = sorted({u for *_, u in who if u and not title(u)})
    with ThreadPoolExecutor(24) as ex:
        T = dict(zip(urls, ex.map(page, urls)))
    print(f'{sum(t is not None for t in T.values())} of {len(urls)} official and other pages opened')
    for n, k, p, u in who:
        t = norm(W1[title(u)]) if title(u) in W1 else T.get(u)
        if t is not None:
            now['source'][f'{n}|{k}|{p}|{u}'] = named(p, t)
    CH = {f'{r["country"]}|{r["chamber"]}': r['title'] for r in json.load(open(ROOT / 'pipelines/politics/wiki_sync/report.json', encoding='utf-8'))['chambers'] if r.get('title')}
    CH |= {f'{n}|{h["name"]}': t for n, c in C.items() for h in c.get('chambers') or [] if (t := title(h.get('source'))) and f'{n}|{h["name"]}' not in CH}
    W2 = wiki(sorted(set(CH.values())))
    W3 = wiki(sorted({'Template:' + t for x in W2.values() for t in infobox.templates(infobox.field(x))}))
    now['chamber'] = {k: g for k, t in CH.items() if (g := infobox.groups(W2.get(t, ''), W3))}
    print(f'{len(now["chamber"])} of {len(CH)} chambers read')
    J = subprocess.run([sys.executable, 'pipelines/calendar/calendar_status.py', 'site/data/election-calendar.json', 'site/data/elections/index.json', '--json'], cwd=ROOT, capture_output=True, text=True, check=True).stdout
    for r in json.loads(J):
        if r['state'] in ('REFRESH_POLITICS', 'CHECK_RESULT', 'AWAIT_CERT', 'UPDATE_MAP'):
            now['vote'][f'{r["country"]}|{r["type"]}|{r["body"]}|{r["last"] if r["state"] != "CHECK_RESULT" else r["next"]}|{r["state"]}'] = r['why']
    y = int(time.strftime('%Y'))
    A = [f'{a} national electoral calendar' for a in (y, y + 1)]
    W4 = wiki(A)
    for a in A:
        d = election_dates(W4.get(a, ''), C)
        print(f'{a}: {len(d)} countries')
        for n, L in d.items():
            now['dates'][f'{n}|{a[:4]}'] = L
    return now


def differences(now, old):
    out = {}
    add = lambda n, s: out.setdefault(n, []).append(s)
    for k, (p, row) in now['office'].items():
        if old['office'].get(k) != [p, row]:
            add(k.split('|')[0], f'office: {k.split("|")[1]} is {p} here; Wikipedia\'s list says "{row}"')
    for k, v in now['source'].items():
        if old['source'].get(k) and not v:
            n, role, p, u = k.split('|', 3)
            add(n, f'source: {p} ({role}) is no longer named on {u}')
    for k, v in now['chamber'].items():
        o = old['chamber'].get(k)
        if o is not None and o != v:
            add(k.split('|')[0], f'chamber: {k.split("|")[1]}: was {[x for x in o if x not in v]}, now {[x for x in v if x not in o]}')
    for k, why in now['vote'].items():
        if k not in old['vote']:
            n, typ, body, *_, st = k.split('|')
            add(n, f'vote: {typ} ({body}): {st}: {why}')
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--accept', action='store_true'); ap.add_argument('--except', dest='skip', nargs='*', default=[])
    a = ap.parse_args()
    W.mkdir(parents=True, exist_ok=True)
    empty = {'date': None, 'office': {}, 'source': {}, 'chamber': {}, 'vote': {}, 'dates': {}}
    old = json.load(open(STATE, encoding='utf-8')) if STATE.exists() else empty
    if a.accept:
        now = read_now()
        bad = [k for k, v in now['source'].items() if not v and k not in old['source']] if old['date'] else []
        if bad:
            print('NOT NAMED on the page cited (check the source):', *bad, sep='\n  ')
        for s in ('office', 'source', 'chamber', 'vote', 'dates'):
            keep = {k: v for k, v in old.get(s, {}).items() if k.split('|')[0] in a.skip or (s in ('source', 'chamber') and k not in now[s])}
            now[s] = dict(sorted({**{k: v for k, v in now[s].items() if k.split('|')[0] not in a.skip}, **keep}.items()))
        STATE.write_text(json.dumps(now, ensure_ascii=False, indent=0) + '\n', encoding='utf-8')
        print('state.json: readings of', now['date'], 'kept; still open:', a.skip or 'none')
        return
    now = read_now()
    (W / 'watch_now.json').write_text(json.dumps(now, ensure_ascii=False), encoding='utf-8')
    d = differences(now, old)
    (W / 'watch.json').write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding='utf-8')
    (W / 'watch.md').write_text('\n'.join(f'- **{n}**\n' + '\n'.join('  - ' + x for x in L) for n, L in sorted(d.items())) + '\n', encoding='utf-8')
    dd = {k: {'was': old.get('dates', {}).get(k), 'now': v} for k, v in now['dates'].items() if old.get('dates', {}).get(k) != v}
    (W / 'dates.json').write_text(json.dumps(dd, ensure_ascii=False, indent=1), encoding='utf-8')
    print(f'{len(d)} countries to look at (since {old["date"]}): ' + ', '.join(sorted(d)))


if __name__ == '__main__':
    main()
