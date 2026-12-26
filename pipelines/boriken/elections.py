"""Governor's elections (1952-2024) and the 1967 plebiscite by municipality, added up from the precinct tables of
Elections in Puerto Rico (Manuel Alvarez-Rivera, https://electionspuertorico.org), whose figures come from the Comision Estatal de Elecciones.
Its lookup pages under /cgi-bin are closed to scripts (robots.txt) and are not used. Pages are kept in raw/boriken/elec/ (git-ignored).

    python3 -m pipelines.boriken.elections     writes pipelines/boriken/out/governor.json
Every column must add up to the island total printed on the page, or nothing is written."""
import html
import json
import re
import sys
import unicodedata

RAW, OUT = 'raw/boriken/elec/', 'pipelines/boriken/out/governor.json'
SITE = 'https://electionspuertorico.org/'
YEARS = [1952, 1956, 1960, 1964, 1968, 1972, 1976, 1980, 1984, 1988, 1992, 1996, 2000, 2004, 2008, 2012, 2016, 2020, 2024]
PAGE = {y: f'archivo/{y}.html' if y < 1992 else f'{y}/gobernador.html' if y < 2008 else f'{y}/gobernador.php' for y in YEARS + [1967]}


def plain(s):
    return unicodedata.normalize('NFD', s).encode('ascii', 'ignore').decode().lower()


MUN = sorted(f['properties'].get('name') or f['properties'].get('n') for f in json.load(open('site/data/regions/PRI.json'))['features'])
KEY = sorted(((plain(m), m) for m in MUN), key=lambda x: -len(x[0]))


def rows(f):
    b = open(f, 'rb').read()
    s = b.decode('utf-8') if b'utf-8' in b[:800].lower() else b.decode('latin-1')
    out = [[re.sub(r'\s+', ' ', html.unescape(re.sub('<[^>]+>', ' ', c))).strip() for c in re.findall(r'(?is)<t[dh][^>]*>(.*?)</t[dh]>', r)] for r in re.split(r'(?i)<tr', s)[1:]]
    return [r for r in out if any(r)]


def num(s):
    return int(s.replace(',', '')) if re.fullmatch(r'[\d,]+', s) else None


def town(name):
    p = plain(name)
    return next((m for k, m in KEY if re.match(re.escape(k) + r'\b', p)), None)


# places that are a part of another municipality today; special ballots that belong to no municipality
MERGED = {'rio piedras': 'San Juan'}
SPECIAL = {'Policías Especiales', 'Votos Ausentes'}


def table(y):
    """-> (columns after the first, [(precinct name, [one number per column])], island total row)"""
    R = rows(f'{RAW}{y}.html')
    i = next(i for i, r in enumerate(R) if r[0].startswith('Precinto'))
    cols = R[i][1:]
    # an empty or dashed cell is a zero; percentages have a decimal point and are left out (an empty pair is one figure)
    ints = lambda r: [num(c) or 0 for i, c in enumerate(r) if not re.fullmatch(r'\d+\.\d+', c) and not (i and c == r[i - 1] == '')]
    out, total = [], None
    for r in R[i + 2:]:
        if r[0].startswith('Total, Puerto Rico'):
            total = ints(r[1:])
        elif len(r) > 5 and not r[0].startswith('Total'):
            k = 1 if re.fullmatch(r'\d{1,3}', r[0]) else 0
            out.append((r[k], ints(r[k + 1:])))
    return cols, out, total


def build(y):
    cols, body, total = table(y)
    err, mun, special = [], {}, {}
    if not total or len(total) != len(cols):
        err.append(f'{len(cols)} columns, total row {total}')
        return None, err
    for name, v in body:
        if len(v) != len(cols):
            err.append(f'{name}: {len(v)} figures for {len(cols)} columns')
            continue
        t = town(name) or next((m for k, m in MERGED.items() if plain(name).startswith(k)), None)
        if not t and name not in SPECIAL:
            err.append(f'{name}: no such municipality')
        a = (mun if t else special).setdefault(t or name, [0] * len(cols))
        for i, x in enumerate(v):
            a[i] += x
    for i, c in enumerate(cols):
        got = sum(a[i] for a in [*mun.values(), *special.values()])
        if got != total[i]:
            err.append(f'{c}: adds up to {got}, the page says {total[i]}')
    keep = [i for i, c in enumerate(cols) if c not in ('Colegios', 'Reportados')]
    cut = lambda d: {k: [d[k][i] for i in keep] for k in sorted(d)}
    return {'src': SITE + PAGE[y], 'cols': [cols[i] for i in keep], 'total': [total[i] for i in keep], 'mun': cut(mun), 'special': cut(special), 'missing': sorted(set(MUN) - set(mun))}, err


if __name__ == '__main__':
    out, bad = {}, 0
    for y in YEARS + [1967]:
        d, err = build(y)
        out[y] = d
        bad += len(err)
        print(y, len(d['mun']) if d else '-', 'municipalities', 'missing ' + ', '.join(d['missing']) if d and d['missing'] else '', *['\n    ' + e for e in err])
    if bad:
        sys.exit(f'{bad} problems; nothing written')
    json.dump(out, open(OUT, 'w'), ensure_ascii=False, indent=1)
