"""Build site/data/commentary/{conflicts,alliances,politics,economy}.json entries from pipelines/commentary/texts/*.txt.
A text file holds blocks: '## conflicts|alliances <id>' or '## politics <country name>' (facts/gov-<country-name>.json) or '## economy <topic>' (facts/eco-<topic>.json) or '## bases <overview | owner>' (facts/bases-<owner>.json) or '## sanctions <overview | sender id>' (facts/sanc-<id>.json) or '## unvotes <overview | cuba | palestine | veto>' (facts/un-<id>.json) then paragraphs. Citations: {n} = entry n of facts/<id>.json,
{other-id:n} = entry n of another fact file, {t:key} = theory.json. They are numbered in order of first use.
Usage: python3 pipelines/commentary/build.py [--date YYYY-MM-DD]"""
import glob
import json
import os
import re
import sys
from datetime import date

P = 'pipelines/commentary/'
KINDS = ('conflicts', 'alliances', 'politics', 'economy', 'bases', 'sanctions', 'unvotes', 'orgs')
SLUG = {'politics': 'gov-', 'economy': 'eco-', 'bases': 'bases-', 'sanctions': 'sanc-', 'unvotes': 'un-'}
D = sys.argv[sys.argv.index('--date') + 1] if '--date' in sys.argv else date.today().isoformat()
TH = json.load(open(P + 'theory.json'))
FC = {}


def fact(i, n):
    FC.setdefault(i, json.load(open(f'{P}facts/{i}.json')))
    r = FC[i][n]
    d = r['date'] or ''
    # an access date is not a publication date: leave it out
    return r['name'] + ('' if d.startswith('2026-12-23') or not d or d[:4] in r['name'] else f' ({d})'), r['url']


def build(i, body):
    src, num = [], {}

    def cite(m):
        k = m.group(1)
        if k.startswith('t:'):
            s = (TH[k[2:]]['name'], TH[k[2:]]['url'])
        elif ':' in k:
            a, n = k.rsplit(':', 1)
            s = fact(a, int(n))
        else:
            s = fact(i, int(k))
        if s[1] not in num:
            src.append({'name': s[0], 'url': s[1]})
            num[s[1]] = len(src)
        return f'[{num[s[1]]}]'
    text = re.sub(r'\{([^}]+)\}', cite, body.strip())
    text = re.sub(r'(\[\d+\])(?:\1)+', r'\1', text)
    text = re.sub(r'(?<!\n)\n(?!\n)', ' ', text)
    return {'date': D, 'text': text, 'sources': src}


def main():
    out = {k: json.load(open(f)) if os.path.exists(f := f'site/data/commentary/{k}.json') else {'updated': D, 'items': {}} for k in KINDS}
    ids = {'conflicts': {c['id'] for c in json.load(open('site/data/conflicts.json'))['conflicts']},
           'alliances': {g['id'] for g in json.load(open('site/data/alliances.json'))['groups']},
           'politics': set(json.load(open('site/data/politics.json'))['countries']),
           'sanctions': {'overview'} | {s['id'] for s in json.load(open('site/data/sanctions.json'))['senders']},
           'unvotes': {'overview', 'cuba', 'palestine', 'veto'},
           'economy': {'ineq', 'labour', 'social', 'climate'},
           'bases': {'overview'} | (set(json.load(open(B))['owners']) if os.path.exists(B := 'site/data/bases.json') else set())}
    for f in sorted(glob.glob(P + 'texts/*.txt')):
        for b in re.split(r'(?m)^## ', open(f).read())[1:]:
            head, body = b.split('\n', 1)
            kind, i = head.split(' ', 1)
            i = i.strip()
            assert i in ids[kind], i
            e = build(SLUG[kind] + i.lower().replace(' ', '-') if kind in SLUG else i, body)
            old = out[kind]['items'].get(i)
            if old and old['text'] == e['text'] and old['sources'] == e['sources']:
                e['date'] = old['date']
            out[kind]['items'][i] = e
            w = len(e['text'].split())
            print(f'{i}: {w} words, {len(e["sources"])} sources' + ('  <-- length' if not 150 <= w <= 330 else ''))
    for k, d in out.items():
        d['updated'] = max(e['date'] for e in d['items'].values()) if d['items'] else d['updated']
        open(f'site/data/commentary/{k}.json', 'w').write(json.dumps(d, ensure_ascii=False, indent=1) + '\n')


if __name__ == '__main__':
    main()
