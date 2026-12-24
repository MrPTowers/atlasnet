"""Check bases outputs (see BASES.md). Usage: python3 pipelines/bases/validate.py out/B01.json [...]   exit 1 on errors"""
import json, math, os, re, sys
B = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(B, '..', '..')
NAMES = set(open(f'{R}/pipelines/alliances/country_names.txt', encoding='utf-8').read().split('\n')) - {''}
CONF = {l.split('  ')[0] for l in open(f'{B}/conflict_ids.txt', encoding='utf-8') if l.strip()}
KEYS = {'id', 'name', 'owner', 'host', 'place', 'lat', 'lng', 'type', 'status', 'since', 'until', 'ended', 'troops', 'use', 'src', 'srcName', 'wiki', 'resistance', 'harm', 'wars', 'note'}
OPT = {'sinceSrc', 'endedSrc', 'more'}  # own source of the opening year and the closure, a second sentence on the use; added by build.py
STATE = re.compile(r'^https?://([\w-]+\.)*(tass\.(com|ru)|rt\.com|sputnik\w*\.\w+|xinhuanet\.com|news\.cn|globaltimes\.cn|cgtn\.com|trtworld\.com|presstv\.\w+|telesur\w*\.net|kcna\.\w+|aa\.com\.tr|voanews\.com|voaafrica\.com|rferl\.org|europalibera\.org|svoboda\.org|azattyq\.org)/')
TALK = re.compile(r'\b(the|this|that) (page|article|source|text)\b|\blist id\b|\bsnippet\b|\(page\b|\bper Wikipedia', re.I)  # helper talk, not for readers
url = lambda u: isinstance(u, str) and re.match(r'https?://\S+$', u) is not None
G = {}


def geo():
    if not G:
        for f in json.load(open(f'{R}/site/data/countries.json', encoding='utf-8'))['features']:
            g = f['geometry']; G[f['properties']['n']] = [p[0] for p in ([g['coordinates']] if g['type'] == 'Polygon' else g['coordinates'])]
    return G


def dist(host, x, y):
    """degrees from a point to the host's land (0 = inside)"""
    best, k = 999, math.cos(math.radians(y))
    for r in geo().get(host, []):
        for L in (x, x + 360, x - 360):
            c = False
            for i in range(len(r)):
                a, b = r[i], r[i - 1]
                if (a[1] > y) != (b[1] > y) and L < (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1]) + a[0]: c = not c
                ax, ay, dx, dy = (a[0] - L) * k, a[1] - y, (b[0] - a[0]) * k, b[1] - a[1]
                u = max(0, min(1, -(ax * dx + ay * dy) / ((dx * dx + dy * dy) or 1))); best = min(best, math.hypot(ax + u * dx, ay + u * dy))
            if c: return 0
    return best


def check(rows):
    E, W, ids = [], [], set()
    for i, b in enumerate(rows):
        w = f"{i} {b.get('id')}"; e = lambda m: E.append(f'{w}: {m}')
        if set(b) - OPT != KEYS: e(f'keys: missing {sorted(KEYS - set(b))}, extra {sorted(set(b) - KEYS - OPT)}'); continue
        for k in OPT & set(b):
            if not url(b[k].get('src')) or not b[k].get('srcName'): e(f'{k} needs src and srcName')
        if not re.fullmatch(r'[a-z]{2,3}(-[a-z0-9]+)+', str(b['id'])) or b['id'] in ids: e('bad or repeated id')
        ids.add(b['id'])
        for k in ('owner', 'host'):
            if b[k] not in NAMES: e(f'{k} {b[k]!r} not in country_names.txt')
        if b['owner'] == b['host']: e('owner is the host')
        if b['type'] not in ('permanent', 'rotating', 'access', 'imposed'): e('bad type')
        if b['status'] not in ('active', 'closed'): e('bad status')
        for k in ('since', 'until'):
            if b[k] is not None and not re.fullmatch(r'(1[5-9]|20)\d\d', str(b[k])): e(f'{k} must be a year')
        if b['status'] == 'closed' and (not b['until'] or not b['ended'] or str(b['until']) < '2000'): e('closed needs `until` (2000 or later) and `ended`')
        if b['status'] == 'active' and (b['until'] or b['ended']): e('active with `until` or `ended`')
        if not (isinstance(b['lat'], (int, float)) and isinstance(b['lng'], (int, float))): e('no coordinates')
        elif b['host'] in NAMES:
            d = dist(b['host'], b['lng'], b['lat'])
            if d > .35 and b['id'] != 'ae-abd-al-kuri': e(f"point lies {d:.1f} degrees outside {b['host']}")
        for k in ('name', 'place', 'use', 'srcName'):
            if not isinstance(b[k], str) or not b[k].strip(): e(f'{k} missing')
            elif TALK.search(b[k]): e(f'{k} talks about the page: state the fact itself (remarks go in `note`)')
        if not url(b['src']): e('no src')
        S = [b['src']]
        t = b['troops']
        if t is not None:
            if not isinstance(t, dict) or not t.get('text') or not isinstance(t.get('year'), int) or not url(t.get('src')): e('troops needs text, year (number), src')
            else: S.append(t['src'])
            if TALK.search(str(t)): e('troops talks about the page')
        for k in ('resistance', 'harm', 'wars'):
            if not isinstance(b[k], list): e(f'{k} must be a list'); continue
            for r in b[k]:
                if not r.get('text') or not url(r.get('src')) or not r.get('srcName'): e(f'{k}: needs text, src, srcName')
                else: S.append(r['src'])
                if TALK.search(str(r.get('text'))): e(f'{k} talks about the page: write "Protesters ...", or name who claims it, not "the page says"')
                if k == 'wars' and r.get('id') is not None and r['id'] not in CONF: e(f"wars: unknown id {r['id']}")
        if 'wikipedia.org' in str(b['src']) and not b['wiki']: e('Wikipedia source needs "wiki": true')
        if any(STATE.match(u) for u in S if isinstance(u, str)): W.append(f'{w}: state media source, only as "the X government says"')
        if b['status'] == 'active' and b['type'] == 'permanent' and not (b['resistance'] or b['harm'] or b['wars']): W.append(f'{w}: permanent base without any resistance, harm or wars row: did you look?')
        if b['status'] == 'active' and b['type'] in ('permanent', 'rotating') and not b['troops']: W.append(f'{w}: no troops figure')
        if b['status'] == 'active' and not b['since']: W.append(f'{w}: no opening year')
    return E, W


if __name__ == '__main__':
    bad = 0
    for f in sys.argv[1:]:
        try: rows = json.load(open(f, encoding='utf-8'))
        except Exception as x: print(f, 'INVALID JSON', x); bad = 1; continue
        E, W = check(rows); bad |= bool(E); print(f'{f}: {len(rows)} bases, {len(E)} errors, {len(W)} warnings'); [print('  ERROR', x) for x in E]; [print('  warning', x) for x in W]
    sys.exit(bad)
