"""Download raw economy sources into $ECON_HOME/raw (default <repo>/raw/econ/raw) using plain curl, four at a time. Exits 1 when a file is missing."""
import os as _os
E = _os.environ.get('ECON_HOME', _os.path.join(_os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))), 'raw', 'econ'))
import csv, datetime, io, subprocess, os, sys, time, zipfile
from concurrent.futures import ThreadPoolExecutor
R = E + '/raw/'; os.makedirs(R, exist_ok=True)
def get(u, f):
    for i in range(3):
        if i: time.sleep(10 * i)
        r = subprocess.run(['curl', '-sL', '--max-time', '180', '-o', R + f, '-w', '%{http_code}', u], capture_output=True, text=True)
        if r.stdout == '200' and os.path.getsize(R + f) > 100: print('ok', f, os.path.getsize(R + f)); return True
    print('FAIL', f, r.stdout); return False
def bis():
    """Policy rates: the BIS data service, or its bulk file of the same series (monthly rows since 2015) when that is down."""
    if get('https://stats.bis.org/api/v1/data/WS_CBPOL/M..?startPeriod=2015-01&format=csv', 'bis_cbpol.csv'): return True
    if not get('https://data.bis.org/static/bulk/WS_CBPOL_csv_flat.zip', 'bis_flat.zip'): return False
    z = zipfile.ZipFile(R + 'bis_flat.zip'); n = 0
    with io.TextIOWrapper(z.open(z.namelist()[0]), 'utf-8-sig') as f, open(R + 'bis_cbpol.csv', 'w', encoding='utf-8', newline='') as g:
        head = [h.split(':')[0] for h in next(csv.reader([f.readline()]))]; a, t, v = (head.index(k) for k in ('REF_AREA', 'TIME_PERIOD', 'OBS_VALUE'))
        w = csv.writer(g); w.writerow(['REF_AREA', 'TIME_PERIOD', 'OBS_VALUE'])
        for r in csv.reader(l for l in f if ',M: Monthly,' in l):
            if r[t] >= '2015': w.writerow([r[a].split(':')[0], r[t], r[v]]); n += 1
    print('ok bis_cbpol.csv from the bulk file,', n, 'rows'); return n > 1000
# IMF series come from imf_fetch.py (api.imf.org); www.imf.org's DataMapper refuses this network
JOBS = []
for w in ['NY.GDP.MKTP.CD','NY.GDP.MKTP.PP.CD','NY.GDP.PCAP.CD','NY.GDP.PCAP.PP.CD','NY.GDP.MKTP.KD.ZG','FP.CPI.TOTL.ZG','SL.UEM.TOTL.ZS','NE.EXP.GNFS.CD','NE.IMP.GNFS.CD','PA.NUS.FCRF','SP.POP.TOTL','GC.DOD.TOTL.GD.ZS','BN.CAB.XOKA.GD.ZS']:
    JOBS.append((f'https://api.worldbank.org/v2/country/all/indicator/{w}?format=json&per_page=20000&date=2010:{datetime.date.today().year}', f'wb_{w}.json'))
JOBS.append(('https://api.worldbank.org/v2/country?format=json&per_page=400', 'wb_countries.json'))
JOBS.append(('https://open.er-api.com/v6/latest/USD', 'fx_latest.json'))
JOBS.append(('https://en.wikipedia.org/w/index.php?title=List_of_countries_by_credit_rating&action=raw', 'ratings.wiki'))
JOBS.append(('https://rplumber.ilo.org/data/indicator/?id=EAR_EMTA_SEX_CUR_NB_A&timefrom=2015&format=.csv', 'ilo_wage.csv'))
JOBS.append(('https://comtradeapi.un.org/files/v1/app/reference/partnerAreas.json', 'ct_partners.json'))
JOBS.append(('https://comtradeapi.un.org/files/v1/app/reference/Reporters.json', 'ct_reporters.json'))
with ThreadPoolExecutor(4) as p: ok = [*p.map(lambda j: get(*j), JOBS), bis()]
sys.exit(0 if all(ok) else 1)
