"""Votes to have (or drop) a union in Puerto Rico, 2010 on -> boriken/data/unionvotes.json.

Source: National Labor Relations Board, recent election results, filtered to state PR:
https://www.nlrb.gov/reports/graphs-data/recent-election-results?f%5B0%5D=state%3APR&page=<n> , saved as raw/boriken/work/rerPR.html, rerPR1.html ...
Private sector only. A revised tally replaces the first one. Left out: polls on taking the union-security clause out (UD) and tallies without a count.
Result: a majority of the valid votes; where the board names a union to certify that the count doesn't bear out (or the reverse), the result is 'unk'. Usage: python3 -m pipelines.boriken.votes"""
import glob
import html
import json
import re
import unicodedata
from collections import Counter
from datetime import datetime

plain = lambda s: ''.join(c for c in unicodedata.normalize('NFD', s) if unicodedata.category(c) != 'Mn').lower().strip()
MUN = {plain(m): m for m in json.load(open('boriken/data/map.json'))['mun']}
PLACE = {'hato rey': 'San Juan', 'rio piedras': 'San Juan', 'santurce': 'San Juan', 'san juan puerto rico': 'San Juan', 'old san juan': 'San Juan', 'puerto nuevo': 'San Juan', 'isla verde': 'Carolina', 'mercedita': 'Ponce', 'castaner': 'Lares', 'saint just': 'Trujillo Alto', 'punta santiago': 'Humacao', 'aguirre': 'Salinas', 'palmer': 'Río Grande', 'catano': 'Cataño'}


def parse():
    out = []
    for f in sorted(glob.glob('raw/boriken/work/rerPR*.html')):
        for b in re.split(r"<div class='rer-content'>", open(f).read())[1:]:
            t = lambda s: re.sub(r'\s+', ' ', html.unescape(re.sub('<[^>]+>', '', s))).strip()
            d = {t(k).rstrip(':'): t(v) for k, v in re.findall(r"<div class='rer-style-\d'>\s*<b>(.*?)</b>:?(.*?)</div>", b, re.S)}
            d = {k: v.lstrip(': ') for k, v in d.items()}
            d['emp'] = t(re.search(r'<h3>(.*?)</h3>', b, re.S)[1])
            out.append(d)
    return out


def main():
    rows, seen, skip = parse(), {}, Counter()
    print(len(rows), 'tallies;', Counter(r.get('Tally Type') for r in rows), Counter(r.get('Ballot Type') for r in rows))
    for r in rows:
        n = lambda k: int(r[k]) if (r.get(k) or '').isdigit() else None
        day = datetime.strptime(r['Tally Issued Date'], '%d %B %Y').date().isoformat()
        unions = [(r.get(f'Labor Union{i}'), n(f'Votes for Labor Union{i}')) for i in range(1, 5) if r.get(f'Labor Union{i}')]
        ag, el, cert = n('Votes Against'), n('No. of Eligible Voters'), r.get('Union to Certify') or ''
        if not unions or ag is None or any(v is None for _, v in unions) or not (ag + sum(v for _, v in unions)):
            skip['no usable count'] += 1
            continue
        if r['Case Number'].split('-')[1] == 'UD':
            skip['union-security poll'] += 1
            continue
        unions.sort(key=lambda u: -u[1])
        cast = ag + sum(v for _, v in unions)
        res = 'won' if unions[0][1] * 2 > cast else 'lost' if ag * 2 >= cast else 'open'       # a majority of the valid votes decides
        named = cert.lower() not in ('', 'none', 'no union', 'n/a')
        if named and res == 'lost':
            res = 'unk'
        city = plain(r.get('Unit Location', '').split(',')[0])
        k = (r['Case Number'], r.get('Unit ID'))
        rank = (day, r.get('Tally Type') != 'Initial')
        x = {'d': day, 'e': r['emp'], 'm': MUN.get(city) or PLACE.get(city), 'c': r['Case Number'], 'u': [list(u) for u in unions], 'a': ag, 'n': el, 'o': res, 't': r['Case Number'].split('-')[1], 'city': r.get('Unit Location'), 'cert': cert, 'named': named}
        if k in seen:
            skip['earlier tally of the same unit'] += 1
        if k not in seen or rank > seen[k][0]:
            seen[k] = (rank, x)
    v = sorted((x for _, x in seen.values()), key=lambda x: x['d'], reverse=True)
    print(len(v), 'votes', dict(skip), Counter(x['o'] for x in v), Counter(x['t'] for x in v), v[-1]['d'])
    print('no municipality:', Counter(x['city'] for x in v if not x['m']))
    print(Counter(plain(u[0])[:45] for x in v for u in x['u']).most_common(25))
    for x in v:
        x.pop('city'), x.pop('cert'), x.pop('named')
    s = json.dumps({'asOf': '2026-12-26', 'votes': v}, ensure_ascii=False, separators=(',', ':'))
    open('boriken/data/unionvotes.json', 'w').write(s)
    print(len(s) // 1024, 'KB')


if __name__ == '__main__':
    main()
