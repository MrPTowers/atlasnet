"""Download raw economy sources into $ECON_HOME/raw (default <repo>/raw/econ/raw) using curl (IMF blocks python's default client)."""
import os as _os
E = _os.environ.get('ECON_HOME', _os.path.join(_os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))), 'raw', 'econ'))
import subprocess, os, sys
R = E + '/raw/'; os.makedirs(R, exist_ok=True)
def get(u, f):
    for _ in range(3):
        r = subprocess.run(['curl', '-sL', '--max-time', '180', '-A', 'Mozilla/5.0 ATLAS', '-o', R + f, '-w', '%{http_code}', u], capture_output=True, text=True)
        if r.stdout == '200' and os.path.getsize(R + f) > 100: print('ok', f, os.path.getsize(R + f)); return True
    print('FAIL', f, r.stdout); return False
# IMF series come from imf_fetch.py (api.imf.org); www.imf.org's DataMapper refuses this network
for w in ['NY.GDP.MKTP.CD','NY.GDP.MKTP.PP.CD','NY.GDP.PCAP.CD','NY.GDP.PCAP.PP.CD','NY.GDP.MKTP.KD.ZG','FP.CPI.TOTL.ZG','SL.UEM.TOTL.ZS','NE.EXP.GNFS.CD','NE.IMP.GNFS.CD','PA.NUS.FCRF','SP.POP.TOTL','GC.DOD.TOTL.GD.ZS','BN.CAB.XOKA.GD.ZS']:
    get(f'https://api.worldbank.org/v2/country/all/indicator/{w}?format=json&per_page=20000&date=2010:2026', f'wb_{w}.json')
get('https://api.worldbank.org/v2/country?format=json&per_page=400', 'wb_countries.json')
get('https://open.er-api.com/v6/latest/USD', 'fx_latest.json')
get('https://stats.bis.org/api/v1/data/WS_CBPOL/M..?startPeriod=2015-01&format=csv', 'bis_cbpol.csv')
get('https://en.wikipedia.org/w/index.php?title=List_of_countries_by_credit_rating&action=raw', 'ratings.wiki')
get('https://rplumber.ilo.org/data/indicator/?id=EAR_EMTA_SEX_CUR_NB_A&timefrom=2015&format=.csv', 'ilo_wage.csv')
get('https://comtradeapi.un.org/files/v1/app/reference/partnerAreas.json', 'ct_partners.json')
get('https://comtradeapi.un.org/files/v1/app/reference/Reporters.json', 'ct_reporters.json')
