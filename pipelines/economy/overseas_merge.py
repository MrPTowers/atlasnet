"""Adds the overseas territories that the IMF and the World Bank count within France and the Netherlands to
site/data/economy.json, touching nothing else.

  Eurostat (Guadeloupe FRY1, Martinique FRY2, French Guiana FRY3, Réunion FRY4, Mayotte FRY5): GDP, GDP per person,
  unemployment (15-74), population. Euros become dollars at the year's average rate already in the file (France, s.fx).
  Statistics Netherlands / CBS (Bonaire GM9001, Saba GM9003, St. Eustatius GM9002): GDP and GDP per person in dollars,
  volume growth, unemployment (every second year), population.
No world rank: their figures are part of the French and Dutch ones. Usage: python3 pipelines/economy/overseas_merge.py [economy.json]
"""
import json, pathlib, sys, urllib.request

ROOT = pathlib.Path(__file__).resolve().parents[2]
EU = 'https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/{}?format=JSON&lang=EN&sinceTimePeriod={}&{}'
CBS = "https://opendata.cbs.nl/ODataApi/odata/{}/TypedDataSet?$format=json&$filter={}"
FR = {'Guadeloupe': ('GLP', 'FRY1'), 'Martinique': ('MTQ', 'FRY2'), 'French Guiana': ('GUF', 'FRY3'), 'Réunion': ('REU', 'FRY4'), 'Mayotte': ('MYT', 'FRY5')}
NL = {'Bonaire': ('BES', 'GM9001'), 'Saba': ('BES', 'GM9003'), 'St. Eustatius': ('BES', 'GM9002')}


def get(u):
    with urllib.request.urlopen(u.replace(' ', '%20').replace("'", '%27'), timeout=40) as r:
        return json.loads(r.read())


def eurostat(table, y0, geo, **dims):
    d = get(EU.format(table, y0, '&'.join([f'geo={geo}'] + [f'{k}={v}' for k, v in dims.items()])))
    assert all(n == 1 for k, n in zip(d['id'], d['size']) if k != 'time'), (table, d['id'], d['size'])
    return {int(y): d['value'].get(str(i)) for y, i in d['dimension']['time']['category']['index'].items()}


def cbs(table, col, code, flt=''):
    rows = get(CBS.format(table, f"substringof('{code}',CaribischNederland)" + flt))['value']
    return {int(r['Perioden'][:4]): r[col] for r in rows}


def main(path):
    d = json.loads(path.read_text(encoding='utf-8')); y0, y1 = d['years'][:2]; C = d['countries']
    fx = dict(zip(range(y0, y1 + 1), C['France']['s']['fx']['v']))

    def ser(x, src, f=lambda v, y: v, n=2):
        v = [None if x.get(y) is None else round(f(x[y], y), n) for y in range(y0, y1 + 1)]
        while v and v[-1] is None: v.pop()
        return {'v': v, 'src': src} if v else None
    for n, (iso, g) in FR.items():
        s = {'gdp': ser(eurostat('nama_10r_2gdp', y0, g, unit='MIO_EUR'), 'Eurostat', lambda v, y: v / 1000 / fx[y]),
             'gdppc': ser(eurostat('nama_10r_2gdp', y0, g, unit='EUR_HAB'), 'Eurostat', lambda v, y: v / fx[y], 0),
             'unemp': ser(eurostat('lfst_r_lfu3rt', y0, g, sex='T', age='Y15-74', isced11='TOTAL'), 'Eurostat', n=1),
             'pop': ser(eurostat('demo_r_d2jan', y0, g, sex='T', age='TOTAL'), 'Eurostat', lambda v, y: v / 1e6, 3)}
        C[n] = {'iso3': iso, 'region': 'Sub-Saharan Africa' if n in ('Réunion', 'Mayotte') else 'Latin America & Caribbean', 'income': None,
                'currency': 'EUR', 's': {k: v for k, v in s.items() if v}, 'fxNow': C['France']['fxNow'], 'rank': {}}
    for n, (iso, g) in NL.items():
        s = {'gdp': ser(cbs('84789NED', 'BbpWaardeInWerkelijkePrijzen_1', g), 'CBS', lambda v, y: v / 1000, 3),
             'gdppc': ser(cbs('85251NED', 'BrutoBinnenlandsProductPerInwoner_1', g), 'CBS', n=0),
             'growth': ser(cbs('84789NED', 'BbpVolumemutatie_4', g), 'CBS', n=1),
             'unemp': ser(cbs('83165NED', 'Werkloosheidspercentage_20', g, " and Geslacht eq 'T001038' and Leeftijd eq '52052' and Onderwijsniveau eq 'T001143'"), 'CBS', n=1),
             'pop': ser(cbs('83698NED', 'BevolkingOp1Januari_1', g, " and Geslacht eq 'T001038' and Leeftijd eq '10000' and BurgerlijkeStaat eq 'T001019'"), 'CBS', lambda v, y: v / 1e6, 4)}
        C[n] = {'iso3': iso, 'region': 'Latin America & Caribbean', 'income': None, 'currency': 'USD', 's': {k: v for k, v in s.items() if v}, 'rank': {}}
    for n in [*FR, *NL]: print(n, {k: v['v'] for k, v in C[n]['s'].items()})
    path.write_text(json.dumps(d, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')


if __name__ == '__main__': main(pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / 'site/data/economy.json')
