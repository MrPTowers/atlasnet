"""Check second-pass outputs (SOURCES2.md): fields, kinds, and that every quote is on its page.
Usage: python3 pipelines/bases/src2/check.py S01 [...]   exit 1 on errors. PAGE = the site refuses this script, needs a reader."""
import concurrent.futures as cf, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.dirname(H), os.path.join(H, '..', '..', 'commentary')]
import look, validate as V
from check_facts import norm, squash
KIND = {'press', 'research', 'parliament', 'court', 'ngo', 'government', 'military'}
ROW = {'text', 'src', 'srcName', 'kind', 'quote'}
MIL = re.compile(r'^https?://([\w.-]+\.)?[\w-]*(\.mil(\.\w\w)?|dvidshub\.net|raf\.mod\.uk|army\.mod\.uk)(/|$)', re.I)
GENERIC = set('base bases military naval navy army force forces station camp fort airport airfield barracks training area site island near north south east west international city province district region garrison command center centre royal french british german russian turkish army facility support logistics'.split())


def page(u):
    b, c = look.get(u)
    if u.lower().split('?')[0].endswith('.pdf') or b.startswith('%PDF'): return 'pdf', ''
    b = re.sub(r'(?s)<(script|style)\b.*?</\1>', ' ', b) + ' ' + ' '.join(re.findall(r'(?s)<script[^>]*ld\+json[^>]*>(.*?)</script>', b))
    return c, squash(norm(re.sub(r'<[^>]+>', ' ', b)))


def items(p):
    """every sourced claim of one patch: (field, claim)"""
    for k in ('main', 'detail', 'since', 'ended', 'troops'):
        if p.get(k): yield k, p[k]
    for k in ('resistance', 'harm', 'wars'):
        for r in p.get(k) or []: yield k, r


def check(job):
    J = {b['id']: b for b in json.load(open(f'{H}/jobs/{job}.json', encoding='utf-8'))}; O = json.load(open(f'{H}/out/{job}.json', encoding='utf-8')); E, P, Q, N = [], [], [], []
    for i in J.keys() - O.keys(): E.append(f'{i}: missing')
    for i, p in O.items():
        if i not in J: E.append(f'{i}: not in this job'); continue
        if not p.get('main') and len(p.get('searched') or []) < 3: E.append(f'{i}: no better source, so `searched` must name three or more searches or pages')
        for k in ('since', 'troops', 'resistance', 'harm', 'wars') + (('ended',) if J[i]['status'] == 'closed' else ()):
            if not p.get(k) and not (p.get('looked') or {}).get(k): E.append(f'{i}: {k} is empty, so `looked.{k}` must say what you searched or opened for it')
        W = [x for x in re.findall(r'\w{4,}', norm(J[i]['name'] + ' ' + J[i]['place'])) if x not in GENERIC and x not in norm(J[i]['owner']) and (x not in norm(J[i]['host']) or x in norm(J[i]['name']))]
        for k, r in items(p):
            w = f'{i} {k}'
            if not ROW <= set(r): E.append(f'{w}: needs {sorted(ROW - set(r))}'); continue
            if r['kind'] not in KIND: E.append(f'{w}: bad kind')
            if not V.url(r['src']): E.append(f'{w}: bad src'); continue
            if 'wikipedia.org' in r['src'] or 'wikimedia' in r['src']: E.append(f'{w}: Wikipedia is what this pass replaces')
            if V.STATE.match(r['src']): E.append(f'{w}: state media')
            if MIL.match(r['src']) and r['kind'] != 'military': E.append(f'{w}: kind must be military')
            if r['kind'] == 'military' and k in ('resistance', 'harm', 'wars'): E.append(f'{w}: needs an independent source')
            if V.TALK.search(r['text']): E.append(f'{w}: talks about the page')
            if k in ('since',) and not re.fullmatch(r'(1[5-9]|20)\d\d', str(r['text'])): E.append(f'{w}: text must be a year')
            if k == 'troops' and not isinstance(r.get('year'), int): E.append(f'{w}: needs year')
            if k == 'wars' and r.get('id') is not None and r['id'] not in V.CONF: E.append(f'{w}: unknown war id')
            if len(str(r['quote']).split()) < 6: E.append(f'{w}: quote too short')
            else: Q.append((w, r, W if k == 'main' else []))
            n = set(re.findall(r'\d+', re.sub(r'(?<=\d)[,. \u00a0\u202f](?=\d{3})', '', str(r['text'])))) - set(re.findall(r'\d+', re.sub(r'(?<=\d)[,. \u00a0\u202f](?=\d{3})', '', str(r['quote']) + ' ' + J[i]['name'] + ' ' + str(r.get('year', '')))))
            if n - {str(y) for y in range(1990, 2027)} or (k == 'since' and n): N.append(f'{w}: {sorted(n)} not in the quote: quote the passage that holds it (written out in words is fine), or drop it')
    U = sorted({r['src'] for _, r, _ in Q})
    with cf.ThreadPoolExecutor(8) as ex: G = dict(zip(U, ex.map(page, U)))
    for w, r, site in Q:
        c, t = G[r['src']]; parts = [x for x in re.split(r'\s*(?:\.\.\.|…|\[\.\.\.\])\s*', r['quote']) if len(x.split()) > 2]
        if c == '404': E.append(f"{w}: HTTP 404 {r['src']}")
        elif not re.search('[a-z]{3}', squash(norm(r['quote']))): P.append(f"{w}: script not latin, compare by eye {r['src']}")
        elif c != '200' or len(t) < 400: P.append(f"{w}: {c} {r['src']}")
        elif not all(squash(norm(x)) in t for x in parts): E.append(f"{w}: quote not on the page {r['src']}")
        elif site and not any(squash(x) in t for x in site): E.append(f"{w}: the page names neither the site nor its town ({', '.join(site)}): not a source for this base")
    return O, E, P, N


if __name__ == '__main__':
    bad = 0
    for j in sys.argv[1:]:
        try: O, E, P, N = check(j)
        except Exception as x: print(j, 'FAILED', type(x).__name__, x); bad = 1; continue
        n = sum(1 for p in O.values() if p.get('main')); bad |= bool(E)
        print(f'{j}: {len(O)} entries, {n} with a better source, {sum(1 for p in O.values() for _ in items(p))} claims, {len(E)} errors, {len(P)} pages this script cannot open'); [print('  ERROR', x) for x in E]; [print('  PAGE', x) for x in P]; [print('  NUMBER', x) for x in N]
    sys.exit(bad)
