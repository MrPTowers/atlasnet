"""Check one alliances v2 output (see ALLIANCES_V2.md). Usage: python validate.py out/<id>.json"""
import json, os, re, sys
V = os.path.dirname(os.path.abspath(__file__)); A = os.path.dirname(V)
D = re.compile(r'(19|20)\d\d(-(0[1-9]|1[0-2])(-(0[1-9]|[12]\d|3[01]))?)?'); url = lambda u: str(u).startswith('http')
date = lambda s: isinstance(s, str) and bool(D.fullmatch(s))


def check(d, fname, names, ids):
    errs, warn = [], []
    if d.get('id') not in ids or fname != f"{d.get('id')}.json": errs.append('id unknown or not the file name')
    for k in ('founded', 'purpose', 'purposeSrc', 'members', 'sources', 'changes', 'gaps', 'checked'):
        if not d.get(k): errs.append(f'{k} missing')
    for k in ('founded', 'checked'):
        if d.get(k) and not date(d[k]): errs.append(f'{k}: bad date')
    if d.get('ended') and not date(d['ended']): errs.append('ended: bad date')
    if not url(d.get('purposeSrc')) or not all(map(url, d.get('sources') or [])): errs.append('purposeSrc and sources must be URLs')
    per, today = {}, []
    rows = [(r, r.get('n')) for r in d.get('members') or []] + [(r, r.get('name')) for r in d.get('unmapped') or []]
    for i, (r, n) in enumerate(rows):
        w = f'row {i} {n}'
        if 'n' in r and n not in names: errs.append(f'{w}: not in country_names.txt')
        if 'n' not in r and (not n or n in names): errs.append(f'{w}: unmapped entry needs a name that is not on the map')
        if r.get('status') not in ('member', 'observer', 'partner', 'suspended'): errs.append(f'{w}: bad status')
        if not url(r.get('src')): errs.append(f'{w}: no src')
        if 'wikipedia.org' in str(r.get('src')) and not r.get('wiki'): errs.append(f'{w}: Wikipedia source needs "wiki": true')
        if r.get('as') in names: errs.append(f"{w}: `as` names a present-day country") if r['as'] not in ('Pakistan', 'Serbia', 'Sudan', 'Ethiopia', 'Malaysia') else None
        f, t = r.get('from'), r.get('to')
        if not date(f) or (t is not None and not date(t)): errs.append(f'{w}: bad dates {f}..{t}'); continue
        if t is not None and t <= f: errs.append(f'{w}: ends before it starts')
        if d.get('ended') and (t is None or t[:4] > d['ended'][:4]): errs.append(f'{w}: runs past the end of the group')
        if d.get('founded') and f[:4] < d['founded'][:4]: errs.append(f'{w}: starts before the group was founded')
        if len(f) < 10: warn.append(f'{w}: no exact start day')
        if t and not r.get('note') and not d.get('ended'): warn.append(f'{w}: ended without a note')
        per.setdefault(n, []).append((f, t or '9999', r['status'] if r.get('status') else '?'))
        if t is None and r.get('status') == 'member': today.append(r.get('as') or n)
    for n, p in per.items():
        p.sort()
        for a, b in zip(p, p[1:]):
            if b[0] < a[1][:len(b[0])] and b[0] < a[1]: errs.append(f'{n}: periods overlap {a} / {b}')
    c, n = d.get('officialCount'), len(set(today))
    if c is None: warn.append('no officialCount')
    elif not isinstance(c, int) or not url(d.get('officialCountSrc')): errs.append('officialCount must be a number with officialCountSrc')
    elif not d.get('ended') and c != n: warn.append(f'{n} current members listed, the group states {c}')
    for s in {r.get('status') for r, _ in rows} - {'member'}:
        x = (d.get('statusDefs') or {}).get(s) or {}
        if not x.get('text') or not url(x.get('src')): errs.append(f'statusDefs[{s}] missing')
    for t in d.get('treaties') or []:
        if not t.get('name') or not date(t.get('signed')) or not url(t.get('src')) or set(t.get('partners') or []) - names: errs.append(f"treaty {t.get('name')}: needs name, signed, src and known partners")
    for p in d.get('psc') or []:
        if p.get('n') not in names or not p.get('term') or not url(p.get('src')): errs.append(f'psc {p}: needs a known n, term and src')
    if d.get('id') == 'au' and len(d.get('psc') or []) != 15: warn.append(f"{len(d.get('psc') or [])} of 15 psc seats")
    return errs, warn


if __name__ == '__main__':
    names = set(open(f'{A}/country_names.txt', encoding='utf-8').read().split('\n')) - {''}
    ids = {g['id'] for g in json.load(open(f'{A}/groups.json', encoding='utf-8'))} | {'aes', 'nam', 'alba', 'sapk', 'makkah', 'wpact', 'seato', 'cento'}
    try: d = json.load(open(sys.argv[1], encoding='utf-8'))
    except Exception as e: print('INVALID JSON:', e); sys.exit(1)
    errs, warn = check(d, os.path.basename(sys.argv[1]), names, ids)
    print('ERRORS:' if errs else 'OK', *errs[:40], sep='\n  ')
    if warn: print('WARNINGS:', *warn[:15], *([f'... {len(warn) - 15} more'] if len(warn) > 15 else []), sep='\n  ')
