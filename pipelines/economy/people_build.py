"""Builds site/data/people.json: 18 inequality, labour, social and climate indicators for the Economy mode.

  python3 pipelines/economy/people_build.py fetch    downloads the API series into raw/people/ (git-ignored)
  python3 pipelines/economy/people_build.py build    raw/people/ -> site/data/people.json, with checks
  python3 pipelines/economy/people_build.py refresh  the same without the two hand-made downloads below: the WID and ILOSTAT
                                                     indicators are kept from the published file (monthly run)

The World Inequality Database is one big archive (987 MB), downloaded by hand once per refresh:
  curl -o raw/people/wid/wid_all_data.zip https://wid.world/bulk_download/wid_all_data.zip

ILOSTAT refuses scripts, so three files are saved by hand from a browser into raw/people/ilo/ (the newest of each is read):
  https://rplumber.ilo.org/data/indicator/?id=<ILR_TUMT_NOC_RT_A | ILR_CBCT_NOC_RT_A | SDG_1041_NOC_RT_A>&format=.csv

Rules (MrPTowers, 2026-12-24): the latest figure since 2015 is used, with its year; estimates are marked;
older figures count as "No information". World values are the source's own, never computed here
(none for WID: its world shares are of all people on earth, not comparable with one country's).
WID scores its own data from 0 to 5; 0 for income means the country has no data and the figure is copied from its
region, so both WID figures of that country are left out. The latest real figure goes before a newer estimate.
Wealth scored 0 or 1 (and income scored 1) is marked as an estimate.
"""
import csv
import datetime
import io
import json
import os
import pathlib
import sys
import urllib.request
import zipfile
from concurrent.futures import ThreadPoolExecutor

ROOT = pathlib.Path(__file__).resolve().parents[2]
RAW = pathlib.Path(os.environ.get('PEOPLE_RAW') or ROOT / 'raw/people')
SINCE = 2015
WBU = 'https://data.worldbank.org/indicator/'
SDG = 'https://unstats.un.org/sdgs/dataportal/database'
GCB = 'https://github.com/owid/co2-data'
WID = 'https://wid.world/data/'
ILO = 'https://ilostat.ilo.org/data/'
# key: (kind, code, source name, link, range allowed)
IND = {
    'wtop1': ('wid', ('shweal992j', 'p99p100'), 'World Inequality Database', WID, (5, 90)),
    'itop10': ('wid', ('sptinc992j', 'p90p100'), 'World Inequality Database', WID, (15, 90)),
    'gini': ('wb', 'SI.POV.GINI', 'World Bank, Poverty and Inequality Platform', WBU + 'SI.POV.GINI', (15, 75)),
    'pov3': ('wb', 'SI.POV.DDAY', 'World Bank, Poverty and Inequality Platform', WBU + 'SI.POV.DDAY', (0, 100)),
    'labsh': ('ilo', 'SDG_1041_NOC_RT_A', 'ILO modelled estimates, ILOSTAT', ILO, (5, 95)),
    'union': ('ilo', 'ILR_TUMT_NOC_RT_A', 'ILO, ILOSTAT', ILO, (0, 100)),
    'barg': ('ilo', 'ILR_CBCT_NOC_RT_A', 'ILO, ILOSTAT', ILO, (0, 100)),
    'lrights': ('sdg', 'SL_LBR_NTLCPL', 'ILO, UN SDG database (8.8.2)', SDG, (0, 10)),
    'vuln': ('wb', 'SL.EMP.VULN.ZS', 'ILO modelled estimates, World Bank', WBU + 'SL.EMP.VULN.ZS', (0, 100)),
    'youth': ('wb', 'SL.UEM.1524.ZS', 'ILO modelled estimates, World Bank', WBU + 'SL.UEM.1524.ZS', (0, 100)),
    'health': ('wb', 'SH.XPD.GHED.GD.ZS', 'WHO, World Bank', WBU + 'SH.XPD.GHED.GD.ZS', (0, 30)),
    'edu': ('wb', 'SE.XPD.TOTL.GD.ZS', 'UNESCO, World Bank', WBU + 'SE.XPD.TOTL.GD.ZS', (0, 30)),
    'oop': ('wb', 'SH.XPD.OOPC.CH.ZS', 'WHO, World Bank', WBU + 'SH.XPD.OOPC.CH.ZS', (0, 100)),
    'socprot': ('sdg', 'SI_COV_BENFTS', 'ILO, UN SDG database (1.3.1)', SDG, (0, 100)),
    'co2pc': ('owid', 'co2_per_capita', 'Global Carbon Budget, Our World in Data', GCB, (0, 80)),
    'co2cons': ('owid', 'consumption_co2_per_capita', 'Global Carbon Budget, Our World in Data', GCB, (0, 80)),
    'co2cum': ('owid', 'share_global_cumulative_co2', 'Global Carbon Budget, Our World in Data', GCB, (0, 40)),
    'relec': ('wb', 'EG.ELC.RNEW.ZS', 'IEA, World Bank', WBU + 'EG.ELC.RNEW.ZS', (0, 100)),
}
MODELLED = {'labsh', 'vuln', 'youth'}  # ILO model output for every country


def get(url):
    return urllib.request.urlopen(url, timeout=60).read()


def fetch():
    RAW.mkdir(parents=True, exist_ok=True)
    jobs = [('owid-co2.csv', 'https://raw.githubusercontent.com/owid/co2-data/master/owid-co2-data.csv')]
    for kind, code, *_ in IND.values():
        if kind == 'wb':
            jobs.append((code + '.json', f'https://api.worldbank.org/v2/country/all/indicator/{code}?format=json&per_page=20000&date={SINCE}:{datetime.date.today().year}'))
        if kind == 'sdg':
            jobs.append((code + '.json', f'https://unstats.un.org/sdgapi/v1/sdg/Series/Data?seriesCode={code}&pageSize=20000'))

    def one(j):
        (RAW / j[0]).write_bytes(get(j[1]))
        return j[0], (RAW / j[0]).stat().st_size
    with ThreadPoolExecutor(6) as p:
        for r in p.map(one, jobs):
            print(*r)


def num(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


def read_wb(code):
    out = {}
    pages, rows = json.loads((RAW / f'{code}.json').read_text())
    assert pages['pages'] == 1, code
    for r in rows:
        if r['value'] is not None:
            out.setdefault('WLD' if r['country']['id'] == '1W' else r['countryiso3code'], {})[int(r['date'])] = (r['value'], False)
    return out


def read_sdg(code, m49):
    d = json.loads((RAW / f'{code}.json').read_text())
    assert d['totalPages'] == 1, code
    out = {}
    for r in d['data']:
        v, k = num(r['value']), 'WLD' if str(r['geoAreaCode']) == '1' else m49.get(str(r['geoAreaCode']).zfill(3))
        if v is None or not k or r['dimensions'].get('Sex', 'BOTHSEX') != 'BOTHSEX':
            continue
        y, est = int(r['timePeriodStart']), 'modelled' in r['source'].lower()
        old = out.setdefault(k, {}).get(y)
        if old and old[0] != v and old[1] == est:
            raise SystemExit(f'{code} {k} {y}: two values {old[0]} and {v}')
        if not old or old[1]:  # a national figure goes before a modelled one
            out[k][y] = (v, est)
    return out


def read_ilo(code):
    f = sorted((RAW / 'ilo').glob(f'{code}*.csv'))
    if not f:
        raise SystemExit(f'save {code} from ILOSTAT into raw/people/ilo/ first (see the top of this file)')
    out = {}
    with open(f[-1], encoding='utf-8-sig') as h:
        for r in csv.DictReader(h):
            if num(r['obs_value']) is not None:
                out.setdefault('WLD' if r['ref_area'] == 'X01' else r['ref_area'], {})[int(r['time'])] = (num(r['obs_value']), False)
    return out


def read_owid(col):
    out = {}
    with open(RAW / 'owid-co2.csv', encoding='utf-8') as f:
        for r in csv.DictReader(f):
            k = 'WLD' if r['country'] == 'World' else r['iso_code']
            if k and int(r['year']) >= SINCE and num(r[col]) is not None:
                out.setdefault(k, {})[int(r['year'])] = (num(r[col]), False)
    return out


def read_wid(iso2):
    want = {IND[k][1]: k for k in IND if IND[k][0] == 'wid'}
    out = {k: {} for k in want.values()}
    z = zipfile.ZipFile(RAW / 'wid/wid_all_data.zip')
    names = set(z.namelist())
    for a2, iso3 in iso2.items():
        n = f'WID_data_{a2}.csv'
        if n not in names:
            continue
        got = {}
        for line in io.TextIOWrapper(z.open(n), 'utf-8'):
            if line[3:13] not in ('shweal992j', 'sptinc992j'):
                continue
            c = line.rstrip('\n').split(';')
            k = want.get((c[1], c[2]))
            if k and int(c[3]) >= SINCE:
                got.setdefault(k, {})[int(c[3])] = (float(c[4]) * 100, num(c[7]))
        inc = got.get('itop10', {})
        if not inc or not max((q or 0) for _, q in inc.values()):
            continue  # no national income data: the figures are copied from the region
        for k, s in got.items():
            out[k][iso3] = {y: (v, (q or 0) <= 1) for y, (v, q) in s.items()}
    return out


def kept(old, k, y0, y1):
    """One indicator of the published file, moved to this year's chart window."""
    out = {}
    for n, c in old['countries'].items():
        if k in c:
            p = {'l': c[k]['l']}
            v = {old['y0'] + i: x for i, x in enumerate(c[k].get('v') or []) if x is not None and y0 <= old['y0'] + i <= y1}
            if len(v) > 1:
                p['v'] = [v.get(t) for t in range(y0, max(v) + 1)]
            out[n] = p
    return out


def build(out=ROOT / 'site/data/people.json', keep=False, eco=ROOT / 'site/data/economy.json'):
    old = json.loads((ROOT / 'site/data/people.json').read_text(encoding='utf-8')) if keep else None
    eco = json.loads(pathlib.Path(eco).read_text(encoding='utf-8'))
    iso = json.loads((ROOT / 'pipelines/economy/countries_iso.json').read_text(encoding='utf-8'))
    m49 = {c['num'].zfill(3): c['iso3'] for c in iso if c.get('num')}
    iso2 = {c['iso2']: c['iso3'] for c in iso if c.get('iso2')}
    wid = {} if keep else read_wid(iso2)
    y0, y1 = eco['years'][0], eco['years'][1]  # the charts share economy.json's years
    res = {'updated': datetime.date.today().isoformat(), 'y0': y0, 'since': SINCE, 'ind': {}, 'countries': {}}
    bad = []
    for k, (kind, code, src, url, (lo, hi)) in IND.items():
        if keep and kind in ('wid', 'ilo'):
            res['ind'][k] = old['ind'][k]
            for name, p in kept(old, k, y0, y1).items():
                if name in eco['countries']:
                    res['countries'].setdefault(name, {})[k] = p
            continue
        s = wid[k] if kind == 'wid' else read_wb(code) if kind == 'wb' else read_ilo(code) if kind == 'ilo' else read_sdg(code, m49) if kind == 'sdg' else read_owid(code)

        def pack(ser):
            ser = {y: v for y, v in ser.items() if SINCE <= y <= y1}
            if not ser:
                return None
            dig = 3 if k == 'co2cum' else 2 if k in ('lrights', 'co2pc', 'co2cons') else 1
            y = max([t for t in ser if not ser[t][1]] or ser)  # the latest real figure goes before a newer estimate
            v = [round(ser[t][0], dig) if t in ser else None for t in range(y0, max(max(ser), y0) + 1)]
            return {'l': [round(ser[y][0], dig), y, int(k in MODELLED or ser[y][1])], **({'v': v} if sum(x is not None for x in v) > 1 else {})}
        w = pack(s.get('WLD', {}))
        res['ind'][k] = {'src': src, 'url': url, **({'world': w['l'][:2]} if w and k != 'co2cum' else {})}
        for name, c in eco['countries'].items():
            if c['iso3'] == 'BES':  # one figure for Bonaire, Saba and St. Eustatius together: it is none of theirs
                continue
            ser = s.get(c['iso3'], {})
            bad += [(k, name, y, round(v[0], 1)) for y, v in ser.items() if not lo <= v[0] <= hi]
            p = pack({y: v for y, v in ser.items() if lo <= v[0] <= hi})
            if p:
                res['countries'].setdefault(name, {})[k] = p
        n = [c[k]['l'] for c in res['countries'].values() if k in c]
        ys = sorted(x[1] for x in n)
        res['ind'][k]['n'] = len(n)
        print(f"{k:8} {len(n):4} countries, years {ys[0]}-{ys[-1]} median {ys[len(ys) // 2]}, estimates {sum(x[2] for x in n)}, world {res['ind'][k].get('world')}")
        assert len(n) >= 80, k
    if bad:
        print('left out, impossible values in the source:', bad)
        assert len(bad) <= 10
    pathlib.Path(out).write_text(json.dumps(res, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
    return res


if __name__ == '__main__':
    {'fetch': fetch, 'build': build, 'refresh': lambda: build(keep=True)}[sys.argv[1]]()
