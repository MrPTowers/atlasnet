"""Check one referendum output (see REFERENDUM.md). Usage: python validate.py out/<ISO3>.json"""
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
e = d.get('referendum')
if e is None:
    if not d.get('referendum_reason'): errs.append('referendum is null: add referendum_reason')
    if not d.get('reason_sources') or not all(map(url, d['reason_sources'])): errs.append('referendum is null: reason_sources needs URLs')
else:
    for f in ('name', 'date', 'question', 'outcome', 'certified', 'national', 'sources', 'notes'):
        if not e.get(f): errs.append(f'{f} missing')
    if not re.fullmatch(r'20(1[6-9]|2[0-6])-\d\d-\d\d', str(e.get('date'))): errs.append('date must be YYYY-MM-DD, 2016 or later')
    if e.get('outcome') not in ('approved', 'rejected', 'not valid', 'advisory'): errs.append('outcome must be approved / rejected / not valid / advisory')
    if e.get('outcome') == 'not valid' and not e.get('rule'): errs.append('outcome "not valid" needs rule')
    if not num(e.get('turnout')): warn.append('no turnout (explain in notes)')
    elif not 0 < e['turnout'] <= 100: errs.append('turnout must be a percentage')
    if bool(e.get('context')) != bool(e.get('contextSource')): errs.append('context and contextSource go together')
    if e.get('contextSource') and not url(e['contextSource']): errs.append('contextSource must be a URL')
    if len(e.get('context') or '') > 90: errs.append('context is longer than 90 characters')
    if len(e.get('question') or '') > 120: errs.append('question is longer than 120 characters')
    if not isinstance(e.get('others'), list): errs.append('others must be a list')
    if not isinstance(e.get('regions'), dict): errs.append('regions must be an object')
    if e.get('sourceType') not in ('official', 'wikipedia', 'other'): errs.append('sourceType must be official / wikipedia / other')
    if not all(map(url, e.get('sources') or [])): errs.append('sources must be URLs')
    nat = e.get('national') or []; shorts = [p.get('short') for p in nat]; regs = e.get('regions') or {}
    if len(set(shorts)) != len(shorts) or len(nat) < 2: errs.append('national needs two or more different entries')
    if {str(s).lower() for s in shorts} & {'yes', 'no', 'for', 'against'} and not {'Yes', 'No'} <= set(shorts) and set(shorts) != {'Yes', 'Did not vote Yes'}: errs.append('a Yes/No vote uses the shorts "Yes" and "No" (plus any third box printed on the ballot)')
    def check(name, rows, total):
        if any(not num(p.get('pct')) for p in rows): errs.append(f'{name}: entry without numeric pct'); return
        s = sum(p['pct'] for p in rows)
        if not 99.5 <= s <= 100.5: errs.append(f'{name}: pct sums to {s:.1f}; use shares of valid votes')
        if rows and all(num(p.get('votes')) for p in rows):
            v = sum(p['votes'] for p in rows)
            if total and abs(v - total) > max(2, v * .001): errs.append(f'{name}: votes add up to {v}, total says {total}')
            if v and any(abs(p['votes'] / v * 100 - p['pct']) > .1 for p in rows): errs.append(f'{name}: pct does not match votes')
        else: warn.append(f'{name}: no vote counts')
    check('national', nat, None)
    if set(regs) - ids: errs.append(f'unknown region ids {sorted(set(regs) - ids)[:8]}')
    miss = ids - set(regs)
    if miss: warn.append(f'{len(miss)} of {len(ids)} regions missing, e.g. {sorted(miss)[:6]} (explain in notes)')
    for rid, r in regs.items():
        check(rid, r.get('results') or [], r.get('total'))
        if {x.get('short') for x in r.get('results') or []} - set(shorts) or not r.get('results'): errs.append(f'{rid}: results missing or shorts not in national')
    nv = sum(p.get('votes') or 0 for p in nat); rv = sum(r.get('total') or 0 for r in regs.values())
    if nv and rv > nv * 1.005: warn.append(f'regions hold {rv} votes, more than the national {nv}')
    if nv and rv and rv < nv * .5: errs.append(f'regions hold only {rv / nv:.0%} of the votes: use regions {{}}')
print('ERRORS:' if errs else 'OK', *errs, sep='\n  ')
if warn: print('WARNINGS:', *warn[:12], sep='\n  ')
