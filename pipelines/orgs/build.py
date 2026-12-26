"""Merges out/<id>.json with fix.py into site/data/orgs.json (Economic blocs mode). Usage, from the repo root:
python3 -m pipelines.orgs.build [--partial] [--write-checked DIR]     --partial: groups without a file are left out; --write-checked: also writes the corrected files (with quotes) for check.py"""
import copy
import datetime
import json
import pathlib
import sys

from .fix import FIX, GAPS, KEEP, MUTE
from .validate import check, NAMES

ROOT = pathlib.Path(__file__).resolve().parents[2]
HERE = ROOT / 'pipelines/orgs'
PART = ('founded', 'ended', 'endedNote', 'hq', 'purpose', 'purposeSrc', 'predecessor', 'predecessorSrc', 'statusDefs', 'unmapped', 'votes', 'credit', 'outsiders', 'undatedNote', 'sources', 'gaps')
STATUS_DEFS = {'member': 'Full member, with the rights and duties of the treaty or the group.', 'observer': 'Attends meetings without a vote.', 'partner': 'Associated with the group on chosen matters, without a say in its decisions.',
               'suspended': 'Still a member on paper, but shut out of the group’s decisions.'}
BAD = ('the job', 'this file', 'the page', 'in this run', 'see gaps', 'per wikipedia', '(wikipedia', 'next row')


def apply(d, fx):
    d = copy.deepcopy(d)
    if d['id'] in MUTE:
        keep = KEEP.get(d['id'], {})
        for m in d['members']:
            m['note'] = keep.get((m['n'], m['from']), keep.get((m['n'], None)))
    if fx.get('drop') == '*':
        d['members'] = []
    else:
        for k in fx.get('drop', []):
            hit = [m for m in d['members'] if (m['n'], m['from']) == k]
            assert hit, f"{d['id']}: drop {k} not found"
            d['members'].remove(hit[0])
    for k, v in fx.get('set', {}).items():
        hit = [m for m in d['members'] if (m['n'], m['from']) == k]
        assert hit, f"{d['id']}: set {k} not found"
        hit[0].update(v)
    for r in fx.get('add', []):
        assert not any((m['n'], m['from'], m['status']) == (r['n'], r['from'], r['status']) for m in d['members']), f"{d['id']}: {r['n']} {r['from']} is there already"
        d['members'].append(dict(r))
    d.update(fx.get('meta', {}))
    if d['id'] in GAPS:
        d['gaps'] = GAPS[d['id']]
    return d


def outsiders(wto):
    """UN members (plus Kosovo and Palestine) that are neither members nor observers of the WTO"""
    un = json.loads((ROOT / 'site/data/unvotes/meta.json').read_text(encoding='utf-8'))
    inside = {m['n'] for m in wto['members'] if not m['to']}
    return sorted((current_un(un) | {'Kosovo', 'Palestine'}) - inside)


def current_un(meta):
    """members = [name on our map or None, UN name], in vote-string order; the newest roll call says who is still in"""
    return {m[1] for m in meta['members'] if m[1] in NAMES} | {m[0] for m in meta['members'] if m[0] in NAMES}


def clean(r):
    o = {'n': r['n'], 'status': r['status'], 'from': str(r['from']), 'to': r['to'], 'src': r['src']}
    for k in ('as', 'note', 'undated', 'wiki'):
        if r.get(k):
            o[k] = r[k]
    return o


if __name__ == '__main__':
    meta = json.loads((HERE / 'groups.json').read_text(encoding='utf-8'))
    groups, bad = [], 0
    out = pathlib.Path(sys.argv[sys.argv.index('--write-checked') + 1]) if '--write-checked' in sys.argv else None
    now = datetime.date.today().isoformat()
    for m in meta:
        p = HERE / 'out' / f"{m['id']}.json"
        if not p.exists():
            print(m['id'], 'NO FILE')
            bad += '--partial' not in sys.argv
            continue
        d = apply(json.loads(p.read_text(encoding='utf-8')), FIX.get(m['id'], {}))
        errs, warn = check(d, p.name)
        for r in d['members']:
            if any(b in (r.get('note') or '').lower() for b in BAD):
                errs.append(f"{r['n']} {r['from']}: note speaks to the editor: {r['note']}")
        if any(b in (d.get('gaps') or '').lower() for b in BAD):
            warn.append('gaps speak to the editor: ' + d['gaps'])
        if m['id'] == 'wto':
            d['outsiders'] = outsiders(d)
        cur = {r.get('as') or r['n'] for r in d['members'] if r['status'] == 'member' and str(r['from']) <= now and (not r['to'] or str(r['to']) > now)}
        cur |= {r['name'] for r in d.get('unmapped') or [] if r['status'] == 'member' and not r.get('to')}
        print(f"{m['id']:9} members {len(cur):3} (stated {d.get('officialCount')})  rows {len(d['members']):3}  wikipedia {sum(bool(r.get('wiki')) for r in d['members']):3}")
        if errs:
            bad += 1
            print('   ', '\n    '.join(errs))
        if '-v' in sys.argv and warn:
            print('   ~', '\n   ~ '.join(warn))
        if out:
            out.mkdir(parents=True, exist_ok=True)
            (out / p.name).write_text(json.dumps(d, ensure_ascii=False), encoding='utf-8')
        g = {**m, **{k: d[k] for k in PART if d.get(k)}}
        for k, v in (g.get('statusDefs') or {}).items():
            g['statusDefs'][k] = v if isinstance(v, dict) else {'text': v}
        g['members'] = [clean(r) for r in d['members']]
        groups.append(g)
    if bad:
        sys.exit(f'{bad} groups need work; nothing written')
    f = ROOT / 'site/data/orgs.json'
    f.write_text(json.dumps({'updated': now, 'statusDefs': STATUS_DEFS, 'groups': groups}, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
    print('wrote', f.relative_to(ROOT), f.stat().st_size // 1024, 'KB,', len(groups), 'groups')
