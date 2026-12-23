"""Check one upper-house output (see UPPER.md). Usage: python validate.py out/<ISO3>.json"""
import json, os, re, sys
W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
errs, warn = [], []
try: d = json.load(open(sys.argv[1], encoding='utf-8'))
except Exception as e: print('INVALID JSON:', e); sys.exit(1)
idx = json.load(open(f'{W}/regions_index.json', encoding='utf-8'))
a3 = d.get('iso3'); ids = {r['id'] for r in idx.get(a3, {}).get('regions', [])}
if a3 not in idx or os.path.basename(sys.argv[1]) != f'{a3}.json': errs.append('iso3 unknown or not the file name')
if not re.fullmatch(r'2026-12-(2[2-9]|3[01])', str(d.get('checked'))): errs.append('checked must be the date you checked')
url = lambda u: str(u).startswith('http')
num = lambda x: isinstance(x, (int, float)) and not isinstance(x, bool)
e = d.get('senate')
if e is None:
    if not d.get('senate_reason'): errs.append('senate is null: add senate_reason')
    if not d.get('reason_sources') or not all(map(url, d['reason_sources'])): errs.append('senate is null: reason_sources needs URLs')
else:
    for f in ('name', 'date', 'vote', 'scope', 'certified', 'national', 'sources', 'notes'):
        if not e.get(f): errs.append(f'{f} missing')
    for f, t in (('regions', dict), ('notUp', list), ('flags', list)):
        if not isinstance(e.get(f), t): errs.append(f'{f} must be a {t.__name__}')
    if e.get('sourceType') not in ('official', 'wikipedia', 'other'): errs.append('sourceType must be official / wikipedia / other')
    if not all(map(url, e.get('sources') or [])): errs.append('sources must be URLs')
    if set(e.get('flags') or []) - {'first-round', 'multi-vote'}: errs.append('unknown flag')
    if len(e.get('vote') or '') > 48: warn.append('vote is longer than 48 characters')
    nat = e.get('national') or []; shorts = [p.get('short') for p in nat]; regs = e.get('regions') or {}; up = set(e.get('notUp') or [])
    if len(set(shorts)) != len(shorts): errs.append('duplicate shorts in national')
    def check(name, rows, total):
        for p in rows:
            if not num(p.get('pct')): errs.append(f"{name}: no numeric pct for {p.get('short')}")
        s = sum(p['pct'] for p in rows if num(p.get('pct')))
        if not 98.5 <= s <= 101.5: warn.append(f'{name}: pct sums to {s:.1f}')
        if rows and all(num(p.get('votes')) for p in rows):
            t = total or sum(p['votes'] for p in rows)
            off = [p['short'] for p in rows if num(p.get('pct')) and t and abs(p['votes'] / t * 100 - p['pct']) > .15]
            if off: warn.append(f'{name}: pct does not match votes for {off[:4]}')
    check('national', nat, None)
    if set(regs) - ids: errs.append(f'unknown region ids {sorted(set(regs) - ids)[:8]}')
    if up - ids: errs.append(f'unknown ids in notUp {sorted(up - ids)[:8]}')
    if up & set(regs): errs.append(f'regions both filled and notUp {sorted(up & set(regs))[:8]}')
    miss = ids - set(regs) - up
    if miss: warn.append(f'{len(miss)} of {len(ids)} regions missing, e.g. {sorted(miss)[:6]} (explain in notes)')
    for rid, r in regs.items():
        res = r.get('results') or []
        if not res: errs.append(f'{rid}: no results')
        check(rid, res, r.get('total'))
        u = [x.get('short') for x in res if x.get('short') not in shorts]
        if u: errs.append(f'{rid}: shorts not in national {u[:4]}')
    nv = sum(p.get('votes') or 0 for p in nat); rv = sum(r.get('total') or 0 for r in regs.values())
    if regs and nv and rv and rv > nv * 1.005: warn.append(f'regions hold {rv} votes, more than the national {nv}')
    if regs and nv and rv and rv < nv * .5: errs.append(f'regions hold only {rv / nv:.0%} of the votes: use regions {{}}')
print('ERRORS:' if errs else 'OK', *errs, sep='\n  ')
if warn: print('WARNINGS:', *warn, sep='\n  ')
