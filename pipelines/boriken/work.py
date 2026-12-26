"""Jobs and pay by municipality for the tab "Trabajo" -> boriken/data/work.json.

Source: US Bureau of Labor Statistics, Quarterly Census of Employment and Wages, one CSV per area:
https://data.bls.gov/cew/data/api/<year>/a/area/<fips>.csv and .../2026/1/area/<fips>.csv (72000 = Puerto Rico, 72054 = Florida),
saved as raw/boriken/qcew/<year>_a_area_<fips>.csv (git-ignored). Counts jobs covered by unemployment insurance where the work is
done, not where people live; self-employed people and most informal work are missing. A figure the bureau withholds stays null.

Usage: python3 -m pipelines.boriken.work
"""
import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / 'raw/boriken/qcew'
SECT = {'1011': 'nat', '1012': 'build', '1013': 'make', '1021': 'trade', '1022': 'info', '1023': 'fin', '1024': 'prof', '1025': 'care', '1026': 'food', '1027': 'other'}


def rows(when, fips):
    return list(csv.DictReader(open(RAW / f'{when}_area_{fips}.csv')))


def pick(rs, own, ind):
    for r in rs:
        if r['own_code'] == own and r['industry_code'] == ind:
            if r['disclosure_code'] == 'N':
                return None
            q = 'annual_avg_emplvl' not in r
            jobs = round(sum(int(r[f'month{i}_emplvl']) for i in (1, 2, 3)) / 3) if q else int(r['annual_avg_emplvl'])
            return jobs, int(r['avg_wkly_wage'] if q else r['annual_avg_wkly_wage'])
    return 0, None


def area(fips):
    now, old, q = rows('2025_a', fips), rows('2014_a', fips), rows('2026_1', fips)
    tot = pick(now, '0', '10')
    pub = [pick(now, o, '10') for o in '123']
    sect = {k: pick(now, '5', i) for i, k in SECT.items()}
    return {'jobs': tot[0], 'pay': tot[1], 'jobs14': pick(old, '0', '10')[0], 'q': list(pick(q, '0', '10')),
            'pub': None if None in pub else [p[0] for p in pub],
            'sect': {k: v[0] for k, v in sect.items() if v and v[0]}, 'hid': [k for k, v in sect.items() if v is None]}


def main():
    mun = json.loads((ROOT / 'boriken/data/map.json').read_text())['mun']
    d = {'mun': {n: area(a['id']) for n, a in sorted(mun.items())}, 'pr': area('72000')}
    assert len(d['mun']) == 78
    for k in ('jobs', 'jobs14'):
        s = sum(m[k] for m in d['mun'].values())
        gap = 1 - s / d['pr'][k]
        print(k, s, d['pr'][k], f'{gap:.2%} not placed in a municipality')
        assert 0 <= gap < .02, k
    pub = [m['pub'] for m in d['mun'].values()]
    assert None not in pub
    for i in range(3):
        assert abs(sum(p[i] for p in pub) / d['pr']['pub'][i] - 1) < .03, i
    for m in d['mun'].values():
        assert sum(m['sect'].values()) + sum(m['pub']) <= m['jobs'] + 12
    out = ROOT / 'boriken/data/work.json'
    out.write_text(json.dumps(d, ensure_ascii=False, separators=(',', ':')))
    print(out.stat().st_size, 'bytes')
    top = sorted(d['mun'].items(), key=lambda x: -x[1]['pay'])
    print([(n, m['pay']) for n, m in top[:4] + top[-4:]], d['pr'])
    ch = sorted(d['mun'].items(), key=lambda x: x[1]['jobs'] / x[1]['jobs14'])
    print([(n, m['jobs14'], m['jobs']) for n, m in ch[:4] + ch[-4:]])


if __name__ == '__main__':
    main()
