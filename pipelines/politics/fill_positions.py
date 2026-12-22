"""Fill null party positions from academic scores (decided 2026-12-21).

Only parties whose position is still null after the helper pass get one.
CHES 2024 lrgen first (linked through ParlGov's `chess` column), ParlGov
left_right when CHES lacks the party. Scores (0-10) become labels:
<1.5 far-left, 1.5-3 left, 3-4.5 centre-left, 4.5-5.5 centre,
5.5-7 centre-right, 7-8.5 right, >8.5 far-right.

Matching is by country, then the party's short name or its normalised
English name; nothing fuzzy. Writes v2/positions_fill.json:
{country: {party name: {position, score, dataset, positionSource}}}, which
build_v2.py applies. Prints what matched and what didn't.

usage: python3 pipelines/politics/fill_positions.py [raw/pos]
"""
import csv, glob, json, os, re, sys, unicodedata

ROOT = os.path.dirname(os.path.abspath(__file__))
POS = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, '..', '..', 'raw', 'pos')
CHES_URL = 'https://www.chesdata.eu/ches-europe'
PG_URL = 'https://www.parlgov.org/data-info/'
BANDS = [(1.5, 'far-left'), (3, 'left'), (4.5, 'centre-left'), (5.5, 'centre'),
         (7, 'centre-right'), (8.5, 'right'), (10.01, 'far-right')]
# our country names -> ParlGov country_name where they differ
CNAME = {'Czechia': 'Czech Republic', 'North Macedonia': 'Macedonia', 'Türkiye': 'Turkey'}


def band(x):
    for hi, lab in BANDS:
        if x < hi:
            return lab


def norm(s):
    s = unicodedata.normalize('NFKD', s or '').encode('ascii', 'ignore').decode().lower()
    s = re.sub(r'\(.*?\)', ' ', s)
    s = re.sub(r'^the ', '', s.strip())
    return re.sub(r'[^a-z0-9]+', ' ', s).strip()


def num(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


ches = {}
with open(os.path.join(POS, 'CHES_2024_final_v2.csv'), newline='', encoding='utf-8') as f:
    for r in csv.DictReader(f):
        x = num(r.get('lrgen'))
        if x is not None:
            ches[r['party_id']] = (x, r['party'])

pg = {}  # country -> list of rows
with open(os.path.join(POS, 'parlgov_party.csv'), newline='', encoding='utf-8') as f:
    for r in csv.DictReader(f):
        pg.setdefault(r['country_name'], []).append(r)


def lookup(country, name, short):
    rows = pg.get(CNAME.get(country, country), [])
    keys = {norm(name)}
    if short:
        keys.add(norm(short))
    for r in rows:
        if norm(r['party_name_english']) in keys or norm(r['party_name_short']) in keys \
                or norm(r['party_name_ascii']) in keys:
            c = ches.get((r.get('chess') or '').strip())
            if c:
                return c[0], 'CHES 2024 lrgen', CHES_URL
            x = num(r['left_right'])
            if x is not None:
                return x, 'ParlGov left_right', PG_URL
            return None
    return None


sys.path.insert(0, ROOT)
from check_out import NONPARTY  # noqa: E402

latest = {}
for fn in sorted(glob.glob(os.path.join(ROOT, 'v2', 'out', '*.json'))):  # P*, R*, S*: later wins
    for c in json.load(open(fn)):
        latest[c['country']] = c
fill, miss = {}, 0
if True:
    for c in latest.values():
        for ch in c.get('chambers') or []:
            for p in ch.get('parties') or []:
                n = p.get('name') or ''
                if p.get('position') or NONPARTY.search(n) or n in fill.get(c['country'], {}):
                    continue
                hit = lookup(c['country'], n, p.get('short'))
                if not hit:
                    miss += 1
                    continue
                x, ds, url = hit
                fill.setdefault(c['country'], {})[n] = {
                    'position': band(x), 'score': round(x, 2), 'dataset': ds, 'positionSource': url}
                print(f"{c['country']} / {n}: {round(x, 2)} -> {band(x)} ({ds})")

json.dump(fill, open(os.path.join(ROOT, 'v2', 'positions_fill.json'), 'w'), ensure_ascii=False, indent=1)
print(f'filled {sum(len(v) for v in fill.values())}, unmatched {miss}')
