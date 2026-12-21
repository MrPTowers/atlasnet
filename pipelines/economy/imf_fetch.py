"""IMF World Economic Outlook series from the IMF's SDMX data API (api.imf.org), saved in the DataMapper layout econ_build.py reads.

Usage: python imf_fetch.py            (writes $ECON_HOME/raw/imf_<INDICATOR>.json, default <repo>/raw/econ/raw)
www.imf.org (DataMapper) refuses this network; api.imf.org is the IMF's own data service for the same WEO release.
Values are divided by 10^SCALE (SCALE is on each series), which gives DataMapper units: US$ billions, millions of people, percent,
and rounded as DataMapper shows them (DEC).
Each file: {"values": {"<IND>": {"<country code>": {"<year>": value}}}, "release": "<publication date>", "source": "<url>"}.
"""
import json
import math
from decimal import ROUND_HALF_UP, Decimal
import os
import re
import subprocess
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
E = os.environ.get('ECON_HOME', os.path.join(ROOT, 'raw', 'econ'))
R = os.path.join(E, 'raw')
IND = ['NGDPD', 'PPPGDP', 'NGDPDPC', 'PPPPC', 'NGDP_RPCH', 'PCPIPCH', 'LUR', 'GGXWDG_NGDP', 'GGXCNL_NGDP', 'BCA_NGDPD', 'LP']
URL = 'https://api.imf.org/external/sdmx/2.1/data/IMF.RES,WEO/.{}.A'
# DataMapper precision: percentages to 1 decimal, amounts (US$ bn, millions of people) to 3
DEC = {k: 1 for k in ('NGDP_RPCH', 'PCPIPCH', 'LUR', 'GGXWDG_NGDP', 'GGXCNL_NGDP', 'BCA_NGDPD')}
# IMF codes that differ from the ISO3 codes econ_build.py maps (it asks IMF_ALIAS: XKX -> UVK, PSE -> WBG)
CODE = {'KOS': 'UVK', 'XKX': 'UVK', 'PSE': 'WBG'}


def get(url):
    for i in range(4):
        r = subprocess.run(['curl', '-s', '--max-time', '240', '-w', '\n%{http_code}', url], capture_output=True, text=True)
        body, _, code = r.stdout.rpartition('\n')
        if code == '200' and '<Series' in body:
            return body
        time.sleep(5 * (i + 1))
    raise RuntimeError(f'{url}: HTTP {code}')


def parse(xml, ind):
    out, release = {}, None
    m = re.search(r'PUBLICATION_DATE="([^"]+)"', xml)
    if m:
        release = m.group(1)[:10]
    # a country with no data is an empty, self-closing <Series .../>: match it on its own so it never takes the next series' Obs
    for sm in re.finditer(r'<Series ([^>]*?)(?:/>|>(.*?)</Series>)', xml, re.S):
        attrs = dict(re.findall(r'(\w+)="([^"]*)"', sm.group(1)))
        body = sm.group(2) or ''
        if attrs.get('INDICATOR') != ind:
            continue
        scale = int(attrs.get('SCALE') or 0)
        c = CODE.get(attrs['COUNTRY'], attrs['COUNTRY'])
        vals = {}
        for om in re.finditer(r'<Obs ([^>]*)/>', body):
            o = dict(re.findall(r'(\w+)="([^"]*)"', om.group(1)))
            try:
                v = float(o['OBS_VALUE'])
            except (KeyError, ValueError):
                continue
            if math.isfinite(v):  # the API marks missing years as NaN
                q = Decimal(o['OBS_VALUE'].strip()).scaleb(-scale).quantize(Decimal(1).scaleb(-DEC.get(ind, 3)), ROUND_HALF_UP)
                vals[o['TIME_PERIOD']] = float(q)  # half up, as DataMapper rounds (Python's round() goes half-to-even)
        if vals:
            out[c] = vals
    return out, release


def main():
    os.makedirs(R, exist_ok=True)
    for ind in IND:
        xml = get(URL.format(ind))
        vals, rel = parse(xml, ind)
        json.dump({'values': {ind: vals}, 'release': rel, 'source': URL.format(ind)}, open(os.path.join(R, f'imf_{ind}.json'), 'w'))
        print('ok', ind, len(vals), 'countries, release', rel, flush=True)
        time.sleep(1)


if __name__ == '__main__':
    sys.exit(main())
