"""Check one economic-bloc file (see ORGS.md). Usage, from the repo root: python3 -m pipelines.orgs.validate pipelines/orgs/out/<id>.json"""
import json
import pathlib
import re
import sys

from pipelines.alliances.v2.validate import check as base, url

HERE = pathlib.Path(__file__).resolve().parent
NAMES = set((HERE.parent / 'alliances/country_names.txt').read_text(encoding='utf-8').split('\n')) - {''}
IDS = {g['id'] for g in json.loads((HERE / 'groups.json').read_text(encoding='utf-8'))}


def check(d, fname):
    errs, warn = base(d, fname, NAMES, IDS)
    errs = [e for e in errs if 'names a present-day country' not in e]   # territories covered as part of their sovereign
    for r in (d.get('members') or []) + (d.get('unmapped') or []):
        q = r.get('quote')
        if not d.get('table') and (not q or not 2 <= len(str(q).split()) <= 60):
            errs.append(f"{r.get('n') or r.get('name')}: `quote` must be the passage on the page")
    v = d.get('votes')
    if v:
        if not re.fullmatch(r'\d{4}(-\d\d(-\d\d)?)?', str(v.get('asOf'))) or not url(v.get('src')) or not v.get('rows'):
            errs.append('votes: needs asOf, src and rows')
        elif set(v['rows']) - NAMES:
            errs.append(f"votes: unknown names {sorted(set(v['rows']) - NAMES)}")
        elif not 95 <= sum(v['rows'].values()) <= 100.6:
            warn.append(f"votes add up to {sum(v['rows'].values()):.1f}%")
    return errs, warn


if __name__ == '__main__':
    bad = 0
    for f in sys.argv[1:]:
        p = pathlib.Path(f)
        errs, warn = check(json.loads(p.read_text(encoding='utf-8')), p.name)
        bad += bool(errs)
        print(p.name, 'ERRORS:' if errs else 'OK', *errs[:40], sep='\n  ')
        if warn:
            print('WARNINGS:', *warn[:15], *([f'... {len(warn) - 15} more'] if len(warn) > 15 else []), sep='\n  ')
    sys.exit(bool(bad))
