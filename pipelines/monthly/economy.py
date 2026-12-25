"""Monthly economy refresh: site/data/economy.json, people.json and trade-traffic.json, from the official databases, no research needed.

  python3 pipelines/monthly/economy.py [--minutes 12] [--no-fetch] [--dry]

Downloads into raw/monthly/ (git-ignored), builds the files next to the published ones, compares them and writes
raw/monthly/economy.md. Exit 0 = the new files are in site/data; 3 = a safety limit was passed, the new files are
in raw/monthly/ only (open a pull request, see ECONOMY.md); 1 = a source or a step failed, nothing changed.
--minutes = time for UN Comtrade, which throttles; reporters it doesn't reach keep their published figures.
The World Inequality Database (987 MB) and three ILOSTAT files need a browser or a big download: those five
indicators are kept as published.
Ship traffic (IMF PortWatch) never stops the run: if it fails, the published file stays and economy.md says so.
"""
import argparse
import json
import os
import pathlib
import shutil
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor

ROOT = pathlib.Path(__file__).resolve().parents[2]
W = ROOT / 'raw/monthly'
SITE = ROOT / 'site/data'
PCT = {'growth', 'infl', 'unemp', 'debt', 'balance', 'ca', 'milGdp'}  # compared in points, the rest in percent
# safety limits
MAX_LOST = .05    # share of a series' countries that may disappear
MAX_JUMP = .04    # share of all past yearly values that may change by a quarter (or 5 points)
MAX_WORLD = 2     # points the world average may move for a past year


def run(name, *args, **env):
    t = time.time()
    r = subprocess.run([sys.executable, *map(str, args)], cwd=ROOT, env={**os.environ, **{k: str(v) for k, v in env.items()}}, capture_output=True, text=True)
    (W / f'{name}.log').write_text(r.stdout + r.stderr, encoding='utf-8')
    print(f'{name}: {"ok" if r.returncode == 0 else "FAILED"}, {time.time() - t:.0f} s', flush=True)
    if r.returncode:
        print('\n'.join((r.stdout + r.stderr).splitlines()[-8:]))
    return r.returncode == 0


def series(d):
    y0 = d['years'][0]
    return {(n, k, y0 + i): v for n, e in d['countries'].items() for k, s in e['s'].items() for i, v in enumerate(s['v']) if v is not None}


def jumped(k, a, b):
    return abs(a - b) > 5 if k in PCT else abs(a - b) > .25 * max(abs(a), abs(b)) and abs(a - b) > .01


def compare(old, new):
    """(reasons to stop, report lines) for two economy.json files."""
    stop, L = [], []
    gone = sorted(set(old['countries']) - set(new['countries']))
    if gone:
        stop.append('countries missing: ' + ', '.join(gone))
    count = lambda d, f: {k: n for k in {k for e in d['countries'].values() for k in f(e)} for n in [sum(k in f(e) for e in d['countries'].values())]}
    extra = lambda e: [k for k in ('wage', 'policy', 'rating', 'partners', 'priceLevel', 'fxNow') if e.get(k) and not (k == 'policy' and e[k].get('rate') is None)]
    P = [(n, o['partners'], e['partners']) for n, e in new['countries'].items() if e.get('partners') and (o := old['countries'].get(n, {})).get('partners') not in (None, e['partners'])]
    if P:
        big = [f'{n} {k} {x[k]} -> {y[k]}' for n, x, y in P for k in ('totX', 'totM') if x.get(k) and y.get(k) and not .5 <= y[k] / x[k] <= 2]
        L.append(f'- trade partners: newer figures for {len(P)} countries' + (', totals halved or doubled: ' + ', '.join(big[:15]) if big else ''))
    for f in (lambda e: e['s'], extra):
        a, b = count(old, f), count(new, f)
        for k in sorted(a):
            if a[k] != b.get(k, 0):
                L.append(f'- {k}: {a[k]} -> {b.get(k, 0)} countries')
            if a[k] - b.get(k, 0) > max(3, MAX_LOST * a[k]):
                stop.append(f'{k} lost {a[k] - b.get(k, 0)} of {a[k]} countries')
    A, B, last = series(old), series(new), min(old['years'][1], new['years'][1])
    both = [x for x in A if x in B and x[2] <= last]
    changed = [x for x in both if A[x] != B[x]]
    J = sorted((x for x in changed if jumped(x[1], A[x], B[x])), key=lambda x: (x[1], x[0], x[2]))
    L.append(f'- past values: {len(changed)} of {len(both)} changed, {len(J)} of them strongly')
    if len(J) > MAX_JUMP * len(both):
        stop.append(f'{len(J)} of {len(both)} past values changed strongly')
    L += [f'  - {n} {k} {y}: {A[n, k, y]} -> {B[n, k, y]}' for n, k, y in J[:60]] + ([f'  - ... {len(J) - 60} more'] if len(J) > 60 else [])
    for k, v in old['agg']['World'].items():
        for i, x in enumerate(v):
            y = old['years'][0] + i
            j = y - new['years'][0]
            z = new['agg']['World'][k][j] if 0 <= j < len(new['agg']['World'][k]) else None
            if y <= last and None not in (x, z) and (abs(x - z) > MAX_WORLD if k in PCT else abs(x - z) > .1 * abs(x)):
                stop.append(f'world {k} {y}: {x} -> {z}')
    for n, e in sorted(new['countries'].items()):
        o = old['countries'].get(n) or {}
        p, q = (o.get('policy') or {}), (e.get('policy') or {})
        if p.get('rate') != q.get('rate') and not q.get('note'):
            L.append(f'- {n} policy rate: {p.get("rate")} -> {q.get("rate")} ({q.get("asOf")})')
        r, s = ({a: x['r'] for a, x in (d.get('rating') or {}).items()} for d in (o, e))
        if r != s:
            L.append(f'- {n} credit ratings: {r or "none"} -> {s or "none"}')
        f, g = (o.get('fxNow') or {}).get('rate'), (e.get('fxNow') or {}).get('rate')
        if f and g and not .7 < g / f < 1.4:
            L.append(f'- {n} exchange rate: {f} -> {g} per dollar')
    return stop, L


def compare_people(old, new):
    stop, L = [], []
    for k, i in old['ind'].items():
        a = {n: c[k]['l'] for n, c in old['countries'].items() if k in c}
        b = {n: c[k]['l'] for n, c in new['countries'].items() if k in c}
        ch = [n for n in a if n in b and a[n] != b[n]]
        big = [n for n in ch if abs(a[n][0] - b[n][0]) > max(3, .25 * abs(a[n][0]))]
        if ch or len(a) != len(b):
            L.append(f'- {k}: {len(a)} -> {len(b)} countries, {len(ch)} latest figures changed' + (', strongly: ' + ', '.join(f'{n} {a[n][0]} ({a[n][1]}) -> {b[n][0]} ({b[n][1]})' for n in big[:12]) if big else ''))
        if len(a) - len(b) > max(3, MAX_LOST * len(a)):
            stop.append(f'{k} lost {len(a) - len(b)} of {len(a)} countries')
        if len(big) > .15 * len(a):
            stop.append(f'{k}: {len(big)} of {len(a)} latest figures changed strongly')
    return stop, L


def compare_traffic(old, new):
    """Report lines for two trade-traffic.json files."""
    L = [f'- ships counted up to {old["asOf"]} -> {new["asOf"]}']
    for k, q in new['points'].items():
        p = old['points'].get(k)
        if p and p['now'] and not .67 <= q['now'] / p['now'] <= 1.5:
            L.append(f'- {k}: {p["now"]} -> {q["now"]} ships a day (2023: {q["base"]})')
    return L


def traffic():
    """Ship traffic into raw/monthly/trade-traffic.json: (refreshed?, report lines)."""
    new = W / 'trade-traffic.json'
    shutil.copy(SITE / 'trade-traffic.json', new)  # traffic.py takes the 2023 averages from the file it replaces
    if not run('traffic', ROOT / 'pipelines/trade/traffic.py', '--out', new):
        return False, ['- **not refreshed**, the published figures stay: ' + ((W / 'traffic.log').read_text(encoding='utf-8').strip().splitlines() or ['no message'])[-1]]
    return True, compare_traffic(*(json.loads(p.read_text(encoding='utf-8')) for p in (SITE / 'trade-traffic.json', new)))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--minutes', type=float, default=12); ap.add_argument('--no-fetch', action='store_true'); ap.add_argument('--dry', action='store_true')
    a = ap.parse_args()
    W.mkdir(parents=True, exist_ok=True)
    E, P, eco, ppl = W / 'econ', W / 'people', W / 'economy.json', W / 'people.json'
    (E / 'raw').mkdir(parents=True, exist_ok=True); P.mkdir(exist_ok=True)
    env = {'ECON_HOME': E, 'ECON_PREV': SITE / 'economy.json', 'ECON_OUT': eco, 'PEOPLE_RAW': P, 'COMTRADE_MIN': a.minutes}
    X = ROOT / 'pipelines/economy'
    if not a.no_fetch:
        with ThreadPoolExecutor(3) as p:
            ok = list(p.map(lambda f: f(), [lambda: run('imf', X / 'imf_fetch.py', **env),
                                            lambda: run('fetch', X / 'econ_fetch.py', **env) and run('comtrade', X / 'comtrade.py', **env),
                                            lambda: run('people-fetch', X / 'people_build.py', 'fetch', **env)]))
        if not all(ok):
            return 1
    if not (run('build', X / 'econ_build.py', **env) and run('military', X / 'mil_merge.py', eco) and run('overseas', X / 'overseas_merge.py', eco)):
        return 1
    code = f'import sys; sys.path.insert(0, {str(X)!r}); import people_build as b; b.build({str(ppl)!r}, True, {str(eco)!r})'
    if not run('people', '-c', code, **env):
        return 1
    L = lambda p: json.loads(p.read_text(encoding='utf-8'))
    held = [l[5:] for l in (W / 'overseas.log').read_text(encoding='utf-8').splitlines() if l.startswith('KEPT ')]
    s1, r1 = compare(L(SITE / 'economy.json'), L(eco))
    s2, r2 = compare_people(L(SITE / 'people.json'), L(ppl))
    stop = s1 + s2
    ships, r3 = traffic()
    r1 += [f'- not refreshed, the published figures stay: {x}' for x in held]
    (W / 'economy.md').write_text('\n'.join(['## Safety limits', *(['**Passed, not applied:**', *('- ' + s for s in stop)] if stop else ['None passed.']),
                                             '', '## Economy', *r1, '', '## People & planet', *r2, '', '## Ship traffic', *r3, '']), encoding='utf-8')
    print((W / 'economy.md').read_text(encoding='utf-8')[:6000])
    if stop:
        print('STOP: a safety limit was passed; nothing was written to site/')
        return 3
    if not a.dry:
        shutil.copy(eco, SITE / 'economy.json'); shutil.copy(ppl, SITE / 'people.json')
        if ships:
            shutil.copy(W / 'trade-traffic.json', SITE / 'trade-traffic.json')
        print('written to site/data')
    return 0


if __name__ == '__main__':
    sys.exit(main())
