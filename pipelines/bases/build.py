"""Merge out/B*.json into site/data/bases.json. Usage: python3 pipelines/bases/build.py [--partial] [--out file]
Stops on checker errors and (without --partial) on a missing job. fix.json = orchestrator corrections:
{"drop": {id: reason}, "set": {id: {field: value, "_": reason}}, "add": [entries]}."""
import glob, json, os, re, sys
from datetime import date
import validate as V
B, R = V.B, V.R
COL = {'United States': '#4d9dff', 'United Kingdom': '#ff6fae', 'France': '#a78bfa', 'Russia': '#ff5a4d', 'Turkey': '#ff9a3c', 'China': '#ffd23f', 'Israel': '#6fe0e8',
       'India': '#5fd38a', 'United Arab Emirates': '#c8e05a', 'Saudi Arabia': '#3fae6a', 'Iran': '#d98cff', 'Italy': '#8fd0b0', 'Germany': '#d8b98a', 'Netherlands': '#ffb38a',
       'Canada': '#ff9a9a', 'Japan': '#e8a0c8', 'Australia': '#7fc8ff', 'Singapore': '#b0e0a0', 'Pakistan': '#7fbf5a'}
REST = ['#c9ced6', '#b8a8d8', '#d8c8a0', '#9ac0c8', '#d0a8a8', '#a8c890', '#c0b0a0']
# World BEYOND War's own counts, read 2026-12-24 (sites, countries)
WBW = {'United States': (861, 95), 'United Kingdom': (118, 38), 'India': (19, 11), 'Russia': (35, 11), 'Turkey': (131, 9), 'Singapore': (11, 7), 'China': (6, 6), 'United Arab Emirates': (12, 5),
       'France': (7, 4), 'Canada': (4, 4), 'Netherlands': (4, 3), 'Saudi Arabia': (2, 2), 'Australia': (2, 2), 'Italy': (2, 2), 'Israel': (14, 1), 'Iran': (1, 1), 'Bangladesh': (1, 1)}


def tidy(t):
    """helpers' remarks about where they read something: the source link already says it"""
    if not isinstance(t, str): return t
    t = re.sub(r'\s*\((?:Wikipedia|the page|page|article|CRS|en withdrawal article|the MUOS page|[^()]*(?:Wikipedia|search snippets?|\barticle\b|CRS)[^()]*)\)', '', t)
    t = re.sub(r'^(?:Wikipedia|VOA|RFI|CRS|Stars and Stripes): *', '', t)
    t = re.sub(r',? (?:according to|per|as reported by) (?:the )?Wikipedia(?: article(?: on the base)?)?|, Wikipedia reports|,? listed by CRS among the persistent US (?:bases|sites) in (?:Japan|South Korea)', '', t)
    t = re.sub(r'\b(?:Wikipedia|CRS) says (?:that )?', '', t)
    t = re.sub(r',? per (?:an? |the )?[A-ZÀ-Ý][^.;]*?(?: \(\d{4}\))?\.$', '.', t)  # ", per Stars and Stripes.": the link says it
    t = re.sub(r'\s+([.,;])', r'\1', t).strip()
    return t[:1].upper() + t[1:]


def merge(files):
    fix = json.load(open(f'{B}/fix.json', encoding='utf-8')) if os.path.exists(f'{B}/fix.json') else {}
    rows = [b for f in files for b in json.load(open(f, encoding='utf-8'))] + fix.get('add', [])
    ids = {b['id'] for b in rows}
    for k in (*fix.get('drop', {}), *fix.get('set', {})):
        if k not in ids: print('fix.json: no entry', k)
    rows = [b for b in rows if b['id'] not in fix.get('drop', {})]
    for b in rows:
        for k in ('use', 'ended', 'place'): b[k] = tidy(b[k])
        b['srcName'] = b['srcName'].replace('%C3%A8', 'è')
        for k in ('resistance', 'harm', 'wars'):
            for r in b[k]: r['text'] = tidy(r['text'])
        for r in b['wars']: r.setdefault('id', None)
    for b in rows: b['note'] = None  # helper remarks stay in out/; a note for readers comes from fix.json
    for b in rows: b.update({k: v for k, v in fix.get('set', {}).get(b['id'], {}).items() if k != '_'})
    return rows


def second(rows):
    """src2/ = the second source pass (SOURCES2.md): better sources, and the details they added. src2/fix.json {id: {field: value, "_": reason}}
    replaces fields of a patch ("drop_old" = {list: [beginnings of Wikipedia rows a sourced row now covers]}). What a patch leaves on the old source keeps that source by name (sinceSrc, endedSrc)."""
    P = {k: v for f in sorted(glob.glob(f'{B}/src2/out/S*.json')) for k, v in json.load(open(f, encoding='utf-8')).items()}
    X = f'{B}/src2/fix.json'; fix = json.load(open(X, encoding='utf-8')) if os.path.exists(X) else {}
    cite = lambda c: {'src': c['src'], 'srcName': c['srcName']}
    for b in rows:
        p = {**P.pop(b['id'], {}), **fix.pop(b['id'], {})}; m = p.get('main'); old = cite(b)
        if m: b.update(use=tidy(m['text']), wiki=False, **cite(m))
        if p.get('detail'): b['more'] = {'text': tidy(p['detail']['text']), **cite(p['detail'])}
        for k in ('since', 'ended'):
            if p.get(k): b[k] = tidy(p[k]['text']); b[k + 'Src'] = cite(p[k])
            elif m and b[k]: b[k + 'Src'] = old
            if b.get(k + 'Src', {}).get('src') == b['src']: del b[k + 'Src']
        if p.get('troops'): b['troops'] = {k: p['troops'][k] for k in ('text', 'year', 'src')}
        for k in ('resistance', 'harm', 'wars'):
            cut = (p.get('drop_old') or {}).get(k, [])  # Wikipedia rows that a sourced row now covers: beginnings of their text, "" = all
            b[k] = [r for r in b[k] if 'wikipedia.org' not in r['src'] or not any(r['text'].startswith(c) for c in cut)]
            b[k] = (b[k] + [{'text': tidy(r['text']), **cite(r), **({'id': r.get('id')} if k == 'wars' else {})} for r in p.get(k) or []])[:5]
    if P or fix: print('src2: no entry for', sorted({*P, *fix}))
    return rows


def main(a):
    files = sorted(glob.glob(f'{B}/out/B*.json')); jobs = {os.path.basename(f) for f in glob.glob(f'{B}/jobs/B*.json')}
    miss = sorted(jobs - {os.path.basename(f) for f in files})
    if miss and '--partial' not in a: sys.exit(f'missing: {miss}')
    rows = second(merge(files)); E, W = V.check(rows)
    if E and '--partial' not in a: sys.exit('\n'.join(E))
    if E: bad = {e.split(' ')[1].rstrip(':') for e in E}; rows = [b for b in rows if b['id'] not in bad]; print('left out:', bad)
    T = json.load(open(f'{R}/pipelines/alliances/territories.json', encoding='utf-8'))
    out = [{**b, 'own': T.get(b['host']) == b['owner']} for b in sorted(rows, key=lambda b: (b['owner'], b['host'], b['name']))]
    names = sorted({b['owner'] for b in out}); rest = iter(REST * 9)
    O = {n: {'col': COL.get(n) or next(rest), **({'wbw': dict(zip(('bases', 'countries'), WBW[n]))} if n in WBW else {})} for n in names}
    f = a[a.index('--out') + 1] if '--out' in a else f'{R}/site/data/bases.json'
    json.dump({'updated': date.today().isoformat(), 'wbwSrc': 'https://worldbeyondwar.org/no-bases/', 'owners': O, 'bases': out}, open(f, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    act = [b for b in out if b['status'] == 'active']
    for n in names: print(f"{n}: {sum(b['owner'] == n and not b['own'] for b in act)} abroad in {len({b['host'] for b in act if b['owner'] == n and not b['own']})}, {sum(b['owner'] == n and b['own'] for b in act)} own, {sum(b['owner'] == n and b['status'] == 'closed' for b in out)} closed")
    print(len(out), 'entries;', len(W), 'warnings; missing jobs', miss)


if __name__ == '__main__': main(sys.argv[1:])
