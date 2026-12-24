"""Safety check of the monthly politics and calendar run, before anything is committed.

  python3 pipelines/monthly/check.py [--base HEAD]     compares site/data with the committed files, writes raw/monthly/politics.md

Exit 0 = may go straight to main; 2 = errors to fix first; 3 = a safety limit was passed: open a pull request instead.
"""
import argparse
import glob
import json
import subprocess
import sys

import watch as T

sys.path.insert(0, str(T.ROOT / 'pipelines/politics'))
from check_out import check_country  # noqa: E402

MAX_POLITICS, MAX_CALENDAR = 25, 40  # countries that may change in one run


def seats(c):
    return {h['name']: (h['total'], sorted((p['name'], p['seats']) for p in h['parties'])) for h in c['chambers']}


def politics(old, new, allowed, comment):
    """(errors, stops, report lines, outdated commentary) for two politics.json 'countries' dicts."""
    err, stop, L, stale = [], [], [], []
    if set(old) - set(new):
        stop.append('countries missing: ' + ', '.join(sorted(set(old) - set(new))))
    ch = [n for n in sorted(new) if new[n] != old.get(n)]
    if len(ch) > MAX_POLITICS:
        stop.append(f'{len(ch)} countries changed (limit {MAX_POLITICS})')
    for n in ch:
        o, c, S, left = old.get(n), new[n], [], []
        if not o:
            err.append(f'{n}: new country'); continue
        if allowed is not None and n not in allowed:
            err.append(f'{n}: changed, but watch.py did not ask for it')
        for k in sorted(set(o['leaders']) | set(c['leaders'])):
            a, b = (x['leaders'].get(k) or {} for x in (o, c))
            if a.get('name') != b.get('name'):
                S.append(f'{b.get("title") or a.get("title")}: {a.get("name")} -> {b.get("name")}'); left.append(a.get('name'))
                if a.get('name') and not b.get('name'):
                    err.append(f'{n}: {k} is empty now')
        A, B = ({x['role']: x['name'] for x in d['cabinet']} for d in (o, c))
        for r in sorted(set(A) | set(B)):
            if A.get(r) != B.get(r):
                S.append(f'{r}: {A.get(r)} -> {B.get(r)}'); left.append(A.get(r))
        if o['ruling'] != c['ruling']:
            S.append(f'government: {o["ruling"]} -> {c["ruling"]}')
        sa, sb = seats(o), seats(c)
        if set(sa) - set(sb):
            S.append('chamber gone: ' + ', '.join(sorted(set(sa) - set(sb))))
        for h in c['chambers']:
            if sa.get(h['name']) != sb[h['name']]:
                S.append(f'seats of the {h["name"]}, from {h["source"]} ({h["sourceType"]})')
                if h['sourceType'] != 'official':
                    err.append(f'{n}: seats of the {h["name"]} changed without an official source')
            was = {p['name']: p.get('side') for x in o['chambers'] if x['name'] == h['name'] for p in x['parties']}
            for p in h['parties']:
                if p['name'] in was and was[p['name']] != p.get('side'):
                    S.append(f'{p["name"]}: {was[p["name"]]} -> {p.get("side")}')
        L.append(f'- **{n}**: ' + ('; '.join(S) or 'sources, dates or spelling only'))
        text = (comment.get(n) or {}).get('text', '')
        gone = [x for x in left if x and T.named(x, T.norm(text))]
        head = any((o['leaders'].get(k) or {}).get('name') != (c['leaders'].get(k) or {}).get('name') for k in ('headOfState', 'headOfGovernment')) or o['ruling'] != c['ruling']
        if text and (gone or head):
            stale.append(f'- **{n}**: ' + (f'names {", ".join(gone)}, no longer in office' if gone else 'the leader or government changed'))
    return err, stop, L, stale


def calendar(old, new):
    stop, L = [], []
    if set(old) - set(new):
        stop.append('calendar: countries missing: ' + ', '.join(sorted(set(old) - set(new))))
    ch = [n for n in sorted(new) if new[n] != old.get(n)]
    if len(ch) > MAX_CALENDAR:
        stop.append(f'calendar: {len(ch)} countries changed (limit {MAX_CALENDAR})')
    w = lambda e: (e.get('next') or {}).get('date') or 'by ' + str((e.get('next') or {}).get('latest')) if any((e.get('next') or {}).get(k) for k in ('date', 'latest')) else 'no date'
    for n in ch:
        a, b = ({(e['type'], e['body']): e for e in (d.get(n) or {}).get('elections', [])} for d in (old, new))
        S = [f'{k[0]} ({k[1]}) removed' for k in a if k not in b]
        for k, e in b.items():
            o = a.get(k)
            if not o:
                S.append(f'{k[0]} ({k[1]}) added, next {w(e)}'); continue
            la, lb = o.get('last') or {}, e.get('last') or {}
            if la.get('date') != lb.get('date'):
                S.append(f'{k[0]}: held {lb.get("date")}')
            if la.get('certified') != lb.get('certified'):
                S.append(f'{k[0]}: certified {lb.get("certified")}')
            if w(o) != w(e):
                S.append(f'{k[0]}: next {w(o)} -> {w(e)}')
        L.append(f'- **{n}**: ' + ('; '.join(S) or 'sources or notes only'))
    return stop, L


def new_flags():
    """Problems check_out.py finds in this run's files that the country's earlier record didn't have."""
    files = sorted(glob.glob(str(T.ROOT / 'pipelines/politics/v2/out/*.json')))
    fresh = set(subprocess.run(['git', 'ls-files', '--others', '--modified', '--exclude-standard', '--full-name', 'pipelines/politics/v2/out'], cwd=T.ROOT, capture_output=True, text=True).stdout.split())
    before, now = {}, {}
    for f in files:
        for c in json.load(open(f, encoding='utf-8')):
            (now if any(f.endswith(x) for x in fresh) else before)[c['country']] = c
    return [f'{n}: {x}' for n, c in now.items() for x in check_country(c)[1] if n not in before or x not in check_country(before[n])[1]]


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--base', default='HEAD')
    a = ap.parse_args()
    old = lambda p: json.loads(subprocess.run(['git', 'show', f'{a.base}:{p}'], cwd=T.ROOT, capture_output=True, text=True, check=True).stdout)
    new = lambda p: json.load(open(T.ROOT / p, encoding='utf-8'))
    P, K = 'site/data/politics.json', 'site/data/election-calendar.json'
    w = T.W / 'watch.json'
    err, stop, L, stale = politics(old(P)['countries'], new(P)['countries'], set(json.load(open(w, encoding='utf-8'))) if w.exists() else None, new('site/data/commentary/politics.json')['items'])
    err += new_flags()
    s2, L2 = calendar(old(K)['countries'], new(K)['countries'])
    stop += s2
    md = ['## Politics', *(L or ['No change.']), '', '## Election calendar', *(L2 or ['No change.']), '', '## Commentary that needs a new text', *(stale or ['None.']), '']
    if stop:
        md = ['## Safety limits passed', *('- ' + s for s in stop), '', *md]
    T.W.mkdir(parents=True, exist_ok=True)
    (T.W / 'politics.md').write_text('\n'.join(md), encoding='utf-8')
    print('\n'.join(md))
    for e in err:
        print('ERROR', e)
    if stop:
        print('STOP: a safety limit was passed: pull request, not main')
    return 2 if err else 3 if stop else 0


if __name__ == '__main__':
    sys.exit(main())
