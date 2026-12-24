"""Look-ups for the bases helpers. Prints plain text; nothing is saved.
  python3 pipelines/bases/look.py wiki "Kadena Air Base" [lang]   article: coordinates, infobox lines (built, used, garrison, ...), first paragraphs, section titles
  python3 pipelines/bases/look.py section "Kadena Air Base" "Incidents" [lang]   one section's text
  python3 pipelines/bases/look.py find "US base Kure Japan" [lang]   article titles for a search
  python3 pipelines/bases/look.py have "Puerto Rico"   articles already on this disk that name a word early on: start here, `wiki` and `section` on them answer at once
  python3 pipelines/bases/look.py crs "Kadena"   paragraphs of the US Congress research report R48123 that name a word
  python3 pipelines/bases/look.py page https://... "word1|word2"   a page's text around the words (whole beginning without words)
"""
import fcntl, hashlib, html, json, os, re, subprocess, sys, time, urllib.parse
A = 'https://{}.wikipedia.org/w/api.php?format=json&formatversion=2&redirects=1&{}'


C = 'raw/cache/look'  # answers kept for two days; one request at a time per site for all helpers together (Wikipedia limits by network)


def get(u):
    os.makedirs(C, exist_ok=True); f = f'{C}/{hashlib.sha1(u.encode()).hexdigest()}'; host = re.sub(r'\W', '_', urllib.parse.urlsplit(u).netloc)
    if 'wikipedia.org' in host.replace('_', '.'): host = 'wikipedia_api' if 'api.php' in u else 'wikipedia'
    fresh = lambda: os.path.exists(f) and time.time() - os.path.getmtime(f) < 172800
    if fresh(): return open(f, encoding='utf-8').read(), '200'
    with open(f'{C}/{host}.lock', 'a+') as l:
        fcntl.flock(l, fcntl.LOCK_EX)
        if fresh(): return open(f, encoding='utf-8').read(), '200'
        for k in range(4):
            r = subprocess.run(['curl', '-sL', '--compressed', '--max-time', '25', '-w', '\n%{http_code} %header{retry-after}', u], capture_output=True, stdin=subprocess.DEVNULL)
            b, _, c = r.stdout.decode('utf-8', 'replace').rpartition('\n'); c, _, wait = c.partition(' ')
            if c not in ('429', '503') and '"code":"maxlag"' not in b[:400]: break
            time.sleep(min(60, int(wait) if wait.strip().isdigit() else 10 * (k + 1)))
        time.sleep(3 if host == 'wikipedia_api' else 1 if host == 'wikipedia' else .3)
        if c == '200' and '"error"' not in b[:200]: open(f, 'w', encoding='utf-8').write(b)
    return b, c


def api(lang, **q):
    b, c = get(A.format(lang, urllib.parse.urlencode(q)))
    if c != '200': sys.exit(f'Wikipedia answers HTTP {c}: wait two minutes, then repeat this command')
    return json.loads(b)


ART = 'raw/cache/articles.json'  # many articles fetched at once: look.py bulk titles.txt


def key(lang, t): return lang + ':' + t.replace('_', ' ').strip().lower()


def local(lang, t, D=None):
    D = D or json.load(open(ART, encoding='utf-8')) if os.path.exists(ART) else {'pages': {}, 'alias': {}}
    k = key(lang, t); return D['pages'].get(D['alias'].get(k, k))


def dms(t):
    """coordinates from a {{coord|...}} template"""
    m = re.search(r'\{\{\s*coord\s*\|([^{}]*)', t, re.I)
    if not m: return []
    P = [x.strip() for x in m.group(1).split('|')]; v, out = [], []
    for x in P:
        if re.fullmatch(r'-?\d+(\.\d+)?', x): v.append(float(x))
        elif x.upper() in 'NSEWO' and v: out.append(sum(n / 60 ** i for i, n in enumerate(v)) * (-1 if x.upper() in 'SWO' else 1)); v = []
        if len(out) == 2: break
    if not out and len(v) >= 2: out = v[:2]
    return [{'lat': out[0], 'lon': out[1]}] if len(out) == 2 else []


def raw(lang, t):
    """one article's text as a normal page view (the API is only for searches and bulk)"""
    for _ in range(3):
        u = f'https://{lang}.wikipedia.org/wiki/' + urllib.parse.quote(t.replace(' ', '_')); b, c = get(f'https://{lang}.wikipedia.org/w/index.php?action=raw&title=' + urllib.parse.quote(t.replace(' ', '_')))
        m = re.match(r'\s*#\w+[^\[]*\[\[([^\]|#]+)', b)
        if c == '404' or not b.strip(): return {'missing': True}
        if c != '200': sys.exit(f'Wikipedia answers HTTP {c}: wait two minutes, then repeat this command')
        if not m: return {'fullurl': u, 'title': t, 'coordinates': dms(b), 'revisions': [{'slots': {'main': {'content': b}}}]}
        t = m.group(1)
    return {'missing': True}


def bulk(f, lang='en'):
    D = json.load(open(ART, encoding='utf-8')) if os.path.exists(ART) else {'pages': {}, 'alias': {}}
    T = [t.strip() for t in open(f, encoding='utf-8') if t.strip() and not local(lang, t, D)]
    for i in range(0, len(T), 40):
        cont = {}
        while True:
            r = api(lang, action='query', titles='|'.join(T[i:i + 40]), prop='coordinates|revisions|info', rvprop='content', rvslots='main', inprop='url', colimit=500, **cont); q = r['query']
            for m in q.get('normalized', []) + q.get('redirects', []): D['alias'][key(lang, m['from'])] = key(lang, m['to'])
            for p in q['pages']:
                if p.get('missing'): print('missing:', p['title']); continue
                D['pages'].setdefault(key(lang, p['title']), {}).update(p)
            if 'continue' not in r: break
            cont = r['continue']
        for k, v in list(D['alias'].items()): D['alias'][k] = D['alias'].get(v, v)
        json.dump(D, open(ART + '.new', 'w', encoding='utf-8'), ensure_ascii=False); os.replace(ART + '.new', ART)
    print(len(D['pages']), 'articles held')


def clean(w):
    w = re.sub(r'<ref[^>]*?/>|<ref.*?</ref>|<!--.*?-->', '', w, flags=re.S); w = re.sub(r'\[\[(?:[^|\]]*\|)?([^\]]*)\]\]', r'\1', w)
    for _ in range(3): w = re.sub(r'\{\{(?!Infobox)[^{}]*\}\}', lambda m: ' '.join(x for x in m.group(0)[2:-2].split('|')[1:] if '=' not in x)[:120], w)
    return re.sub(r"'''?|<[^>]+>", '', w)


def main(a):
    if a[0] == 'bulk': bulk(*a[1:3])
    elif a[0] == 'find':
        for r in api(a[2] if len(a) > 2 else 'en', action='query', list='search', srsearch=a[1], srlimit=8)['query']['search']: print(r['title'])
    elif a[0] == 'have':  # titles held locally that contain a word
        D = json.load(open(ART, encoding='utf-8')); print('\n'.join(sorted(p['title'] for p in D['pages'].values() if re.search(a[1], p['title'] + ' ' + p['revisions'][0]['slots']['main']['content'][:3000], re.I))))
    elif a[0] in ('wiki', 'section'):
        lang = a[2 if a[0] == 'wiki' else 3] if len(a) > (2 if a[0] == 'wiki' else 3) else 'en'
        p = local(lang, a[1]) or raw(lang, a[1])
        if p.get('missing'): print('no such article; try: look.py find'); return
        t = p['revisions'][0]['slots']['main']['content']; S = re.split(r'\n(==+)\s*(.+?)\s*\1\s*\n', '\n' + t)
        if a[0] == 'section':
            for i in range(2, len(S), 3):
                if a[2].lower() in S[i].lower(): print('##', S[i]); print(clean(S[i + 1])[:6000])
            return
        print(p['fullurl'], '| coordinates:', [(round(c['lat'], 4), round(c['lon'], 4)) for c in p.get('coordinates', [])])
        for l in re.findall(r'\n\s*\|\s*((?:built|used|open|garrison|occup|ownership|owner|controlled|condition|fate|battles|events|past_comm|coordinates|established|date|population)[\w ]*=\s*[^\n]+)', S[0]): print('  ', clean(l)[:300])
        i = S[0].find("'''"); print(clean(S[0][max(0, i):])[:3500]); print('SECTIONS:', ' | '.join(clean(S[i]) for i in range(2, len(S), 3)))
    elif a[0] == 'crs':
        t = open('raw/bases/crs_R48123.txt', encoding='utf-8').read(); n = 0
        for m in re.finditer(re.escape(a[1]), t, re.I):
            if m.start() < n: continue
            print('...', re.sub(r'\s+', ' ', t[max(0, m.start() - 500):m.end() + 900])); n = m.end() + 900
    elif a[0] == 'page':
        b, c = get(a[1]); t = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', re.sub(r'(?s)<(script|style|nav|footer).*?</\1>', ' ', b))))
        m = re.search(r'(?is)<title[^>]*>(.*?)</title>', b); print('HTTP', c, '|', html.unescape(m.group(1)).strip()[:200] if m else '')
        if len(a) < 3: print(t[:4000]); return
        n = out = 0
        for x in re.finditer(a[2], t, re.I):
            if x.start() < n or out > 11: continue
            print('...', t[max(0, x.start() - 250):x.end() + 450]); n = x.end() + 450; out += 1


if __name__ == '__main__': main(sys.argv[1:]) if len(sys.argv) > 2 else print(__doc__)
