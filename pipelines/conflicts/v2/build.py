"""Build the site's conflict files from v2/entries/<id>.json (one file per conflict, the source of truth since 2026-12-22).

Usage: python -m pipelines.conflicts.v2.build <work dir> <site dir> [month YYYY-MM]
Before it: python -m pipelines.conflicts.ucdp_fetch <work dir> <site dir>/data/countries.json
Adds the counted parts to each entry: UCDP battle deaths (summed over the entry's records) and the tier they give, and
UNHCR's displacement totals. Writes data/conflicts.json, data/conflicts/control.json and this month's archive snapshot only
when the checks pass. Prints what a weekly run needs: UCDP conflicts in scope without an entry, entries out of scope, and
the entries checked longest ago.
"""
import copy, datetime, glob, json, os, sys
from collections import Counter

from pipelines.conflicts.build import TIER_DEFS, archive_append
from pipelines.conflicts.ucdp_fetch import tier_for
from pipelines.conflicts.unhcr_fetch import attach_displacement, fetch as unhcr_fetch
from pipelines.conflicts.validate import validate

V = os.path.dirname(os.path.abspath(__file__))
INTERNAL = ('frozenBasis', 'notes', 'aliases')
EDITORIAL = {'cambodia-thailand-border-conflict'}  # sides set by a left-wing analysis, the owner's exception to the UN/court rule
RANK = {'war': 0, 'minor': 1, 'frozen': 2}
rd = lambda p: json.load(open(p, encoding='utf-8'))


def counted(e, cands):
    """(tier, tierBasis, records) from the entry's UCDP records: deaths summed within the latest full year and within the
    trailing 12 months, the larger sum counts (records never share events, so the sum is safe)."""
    recs = [cands[str(u)] for u in e.get('ucdp') or [] if str(u) in cands]
    year = [(r['annual']['deaths'], r['annual']['year'], r) for r in recs if r.get('annual')]
    trail = [r for r in recs if r.get('trailing') is not None]
    y = sum(d for d, _, _ in year)
    t = sum(r['trailing'] for r in trail)
    window = next((r['period'] for r in cands.values() if '–' in str(r.get('period') or '')), None)
    deaths, period = (y, year[0][1]) if year and y >= t else (t, window)
    tier = tier_for(deaths) if recs else None
    records = [{'id': r['ucdp'], 'deaths': (r.get('annual') or {}).get('deaths', 0) if period and '–' not in period else r.get('trailing') or 0, 'src': r['src']} for r in recs]
    if tier:
        return tier, {'deaths': deaths, 'period': period, 'src': recs[0]['src']}, records
    if (e.get('frozenBasis') or {}).get('src'):
        return 'frozen', {'deaths': None, 'period': None, 'text': e['frozenBasis'].get('text'), 'src': e['frozenBasis']['src']}, records
    return None, None, records


def merge(entries, cands, regions, prev, month):
    out, ctl, ended, aliases = [], {'q': 100}, [dict(x) for x in (prev or {}).get('ended', [])], {}
    for e in entries:
        tier, basis, records = counted(e, cands)
        for a in e.get('aliases') or []:
            aliases[a] = e['id']
        if not tier:
            if not any(x['id'] == e['id'] for x in ended):
                ended.append({'id': e['id'], 'name': e['name'], 'ucdp': (e.get('ucdp') or [None])[0], 'endedMonth': month,
                              'reason': 'No longer meets the scope rule (below 25 battle-related deaths, no occupation or UN-monitored ceasefire basis).',
                              'src': f"https://ucdp.uu.se/conflict/{e['ucdp'][0]}" if e.get('ucdp') else e['sources'][0]})
            continue
        c = {k: copy.deepcopy(v) for k, v in e.items() if k not in INTERNAL}
        c.update(ucdp=(e.get('ucdp') or [None])[0], tier=tier, tierBasis=basis)
        if len(records) > 1:
            c['records'] = records
        if basis.get('deaths') is not None:
            c['casualties'] = [{'type': 'battle_deaths', 'value': basis['deaths'], 'low': None, 'high': None, 'period': basis['period'], 'asOf': None,
                                'srcName': 'UCDP' + (f' ({len(records)} records added up)' if len(records) > 1 else ''), 'src': basis['src']}] + c['casualties']
        ct = c.get('control') or {'method': 'none'}
        areas = ct.pop('areas', None) or []
        ct['shares'] = []
        if ct.get('method') == 'none' or not areas:
            ct.update(method='none', rest=None)
        else:
            left, files = {r for a in areas for r in a.get('regions') or []}, []
            while left:  # fewest region files that hold every id
                k = max(sorted(regions), key=lambda k: len(left & regions[k]))
                if not left & regions[k]:
                    break
                files.append(k); left -= regions[k]
            ctl[c['id']] = {'asOf': ct.get('asOf'), 'src': ct.get('src'), 'areas': areas, 'regionFiles': sorted(files)}
        c['control'] = ct
        out.append(c)
    out.sort(key=lambda c: (RANK[c['tier']], -(c['tierBasis'].get('deaths') or 0), c['name']))
    ended = [x for x in ended if x['id'] not in {c['id'] for c in out} | set(aliases)]
    return {'updated': datetime.date.today().isoformat(), 'month': month, 'tierDefs': TIER_DEFS, 'aliases': aliases, 'conflicts': out, 'ended': ended}, ctl


def check_entries(entries):
    """Rules on the entry files themselves, on top of validate()'s rules for the finished data."""
    E, owner = [], {}
    for e in entries:
        for u in e.get('ucdp') or []:
            if u in owner:
                E.append(f"{e['id']}: UCDP {u} is already in {owner[u]}")
            owner[u] = e['id']
        roles = [s.get('role') for s in e.get('sides') or []]
        if ('red' in roles) != ('blue' in roles):
            E.append(f"{e['id']}: red and blue come together (roles {roles})")
        if len(set(p['n'] for s in e['sides'] for p in s['parties'] if p.get('n'))) != sum(len({p['n'] for p in s['parties'] if p.get('n')}) for s in e['sides']):
            E.append(f"{e['id']}: the same country is on two sides")
        for k in ('start', 'roots', 'phase', 'summarySrc'):
            if 'wikipedia' in json.dumps(e.get(k)):
                E.append(f"{e['id']}: {k} cites Wikipedia")
        try:
            datetime.date.fromisoformat(e.get('checked') or '')
        except ValueError:
            E.append(f"{e['id']}: checked must be a date")
        if any(s.get('editorial') for s in e['sides']) and e['id'] not in EDITORIAL:
            E.append(f"{e['id']}: editorial colours need the owner's decision (DECISIONS.md)")
        if not e.get('summary') or not e.get('summarySrc'):
            E.append(f"{e['id']}: no summary or summarySrc")
    return E


def main(argv):
    work, site = argv[1], argv[2]
    month = argv[3] if len(argv) > 3 else datetime.date.today().strftime('%Y-%m')
    cands = rd(f'{work}/ucdp/candidates.json')['conflicts']
    entries = [rd(p) for p in sorted(glob.glob(f'{V}/entries/*.json'))]
    regions = {os.path.basename(p)[:-5]: {f['properties']['id'] for f in rd(p)['features']} for p in glob.glob(f'{site}/data/regions/*.json')}
    cpath, kpath = f'{site}/data/conflicts.json', f'{site}/data/conflicts/control.json'
    prev = rd(cpath) if os.path.exists(cpath) else None
    D, C = merge(entries, cands, regions, prev, month)
    year = int(month[:4]) - 1
    iso3 = {n: v['iso3'] for n, v in rd(f'{site}/data/economy.json')['countries'].items() if v.get('iso3')}
    try:
        attach_displacement(D['conflicts'], unhcr_fetch(year), iso3, year)
    except Exception as x:  # keep the last build's rows rather than drop them
        print(f'UNHCR fetch failed, keeping the previous rows: {x}')
        old = {c['id']: [r for r in c['casualties'] if 'api.unhcr.org' in r['src']] for c in (prev or {}).get('conflicts', [])}
        for c in D['conflicts']:
            c['casualties'] += old.get(c['id'], [])
    names = {f['properties']['n'] for f in rd(f'{site}/data/countries.json')['features']}
    prev_ids = {c['id'] for c in prev['conflicts']} | {x['id'] for x in prev.get('ended', [])} if prev else None
    E = check_entries(entries) + validate(D, names, regions, prev_ids, None, C)
    print(*E, sep='\n')
    have = {u for e in entries for u in e.get('ucdp') or []}
    unknown = lambda c: any(str(c.get(k) or '').startswith('XXX') for k in ('side_a', 'side_b'))
    print('NEW in UCDP, no entry:', [(c['ucdp'], c['side_a'], c['side_b'], c['tier'], c['deaths']) for c in cands.values() if c.get('tier') and c['ucdp'] not in have and not unknown(c)])
    print('OUT OF SCOPE:', [x['id'] for x in D['ended'] if x['endedMonth'] == month])
    tier = {c['id']: c['tier'] for c in D['conflicts']}
    due = sorted((e for e in entries if e['id'] in tier), key=lambda e: (e['checked'], RANK[tier[e['id']]], next(i for i, c in enumerate(D['conflicts']) if c['id'] == e['id'])))
    print('NEXT 8 TO CHECK:', [(e['id'], e['checked']) for e in due[:8]])
    if E:
        print(f'{len(E)} errors: nothing written'); return 1
    os.makedirs(f'{site}/data/conflicts', exist_ok=True)
    ap = f'{site}/data/conflicts/archive-{month[:4]}.json'
    for p, o in ((cpath, D), (kpath, C), (ap, archive_append(rd(ap) if os.path.exists(ap) else {}, month, D, C))):
        json.dump(o, open(p, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print('0 errors', dict(Counter(tier.values())), 'with control map', len(C) - 1)
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
