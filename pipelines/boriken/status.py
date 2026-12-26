"""Status votes 1967-2024 by municipality -> pipelines/boriken/out/status.json. Same source rules as elections.py; 2024 comes straight from the
Comision Estatal de Elecciones. Each vote has one or more questions; every column must add up to the printed island total.

    python3 -m pipelines.boriken.status"""
import csv
import json
import re
import sys

from .elections import MUN, RAW, SITE, build, num, plain, rows, town, table

CEE = 'https://elecciones2024.ceepur.org/Escrutinio_General_123/data/'
OUT = 'pipelines/boriken/out/status.json'
bad = []


def add(d, t, v):
    a = d.setdefault(t, [0] * len(v))
    for i, x in enumerate(v):
        a[i] += x


def total(what, mun, want, extra=()):
    got = [sum(c) for c in zip(*mun.values(), *extra)]
    if got != want:
        bad.append(f'{what}: adds up to {got}, the page says {want}')


def ints(r):
    return [num(c) for c in r if num(c) is not None]


def by_town(f, first, cols):
    """one row per municipality; cols = positions of the figures wanted among the row's whole numbers"""
    mun, want = {}, None
    for r in rows(RAW + f):
        r = [c for c in r if c]
        if len(r) < 6:
            continue
        v = ints(r[1:])
        if r[0].startswith('Total, Puerto Rico'):
            want = [v[i] for i in cols]
        elif town(r[0]) and len(v) > max(cols):
            mun[town(r[0])] = [v[i] for i in cols]
    total(f, mun, want)
    return mun


def q(opts, mun, **k):
    return {'opts': opts, 'mun': {m: mun[m] for m in sorted(mun)}, 'total': [sum(c) for c in zip(*mun.values())], **k}


def y2012():
    a, b, reg, want = {}, {}, {}, None
    for r in rows(RAW + '2012q.html'):
        r = [c for c in r if c]
        if len(r) < 20:
            continue
        isl = r[0].startswith('Total, Puerto')
        v = ints(r[1:] if isl else r[2:])
        if len(v) != 13 or not (isl or town(r[1])):
            continue
        x, y, z = v[:4], v[5:10], v[11:]
        if isl:
            want = (x, y, z)
        else:
            for d, w in ((a, x), (b, y), (reg, z)):
                add(d, town(r[1]), w)
    for n, d, w in zip(('2012 part 1', '2012 part 2', '2012 turnout'), (a, b, reg), want):
        total(n, d, w)
    return a, b, reg


def y2020():
    """final count by polling place; the precinct numbers are those of the 2020 governor's table"""
    pre = {int(r[0]): town(r[1]) for r in rows(RAW + '2020.html') if len(r) > 5 and re.fullmatch(r'\d{3}', r[0])}
    mun, reg = {}, {}
    for r in csv.DictReader(open(RAW + 'esc2020/plebiscito.csv', encoding='latin-1')):
        n = lambda k: int(r[k] or 0)
        t = pre.get(int(r['PREKEY']))
        if not t:
            bad.append('2020: precinct ' + r['PREKEY'])
            continue
        add(mun, t, [n('PLE_SI'), n('PLE_NO'), n('PLE_BLN') + n('PLE_NVT'), n('PLE_NUL') + n('PLE_MVT')])
        add(reg, t, [n('INSCRITOS'), n('PLE_TOT')])
    return mun, reg


def y2024():
    mun, reg = {}, {}
    for f in open(RAW + 'cee24/l.txt').read().split():
        s = open(RAW + 'cee24/' + f, encoding='latin-1').read()
        t = town(re.search(r'<demarcation><es>(.*?)</es>', s)[1])
        v = [int(re.search(rf'<name><es>{o}.*?<votes>(\d+)', s, re.S)[1]) for o in ('Estadidad', 'Soberan', 'Independencia')]
        other = {k: int(x or 0) for k, x in re.findall(r'<row><desc><es>(.*?)</es>.*?<qty>(\d*)', s, re.S)}
        add(mun, t, v + [other['EN BLANCO'], other['NULAS'] + other['PAPELETAS MAL VOTADAS']])
        add(reg, t, [next(x for k, x in other.items() if k.startswith('INSCRITOS')), other['TOTAL DE PAPELETAS']])
    return mun, reg


O = {'est': 'Estadidad', 'ela': 'Estado Libre Asociado', 'ind': 'Independencia', 'la': 'Libre asociación', 'nin': 'Ninguna de las anteriores', 'bl': 'En blanco', 'nul': 'Nulas', 'si': 'Sí', 'no': 'No', 'lai': 'Libre asociación / Independencia', 'sob': 'ELA soberano'}

if __name__ == '__main__':
    out = []
    d67, err = build(1967)
    bad += err
    out.append({'id': '1967', 'date': '1967-07-23', 'src': d67['src'], 'q': [q(['ela', 'est', 'ind', 'nul'], {m: v[:4] for m, v in d67['mun'].items()}, special={k: v[:4] for k, v in d67['special'].items()})]})
    p = by_town('p1993.html', 0, [0, 1, 2, 3, 4, 6, 5])
    out.append({'id': '1993', 'date': '1993-11-14', 'src': SITE + '1993/municipalities.html', 'q': [q(['est', 'ela', 'ind', 'nul', 'bl'], {m: v[:5] for m, v in p.items()})], 'reg': {m: v[5:] for m, v in p.items()}})
    p = by_town('p1998.html', 0, [0, 1, 2, 3, 4, 5, 6, 8, 7])
    out.append({'id': '1998', 'date': '1998-12-13', 'src': SITE + '1998/municipalities.html', 'q': [q(['ela', 'la', 'est', 'ind', 'nin', 'nul', 'bl'], {m: v[:7] for m, v in p.items()})], 'reg': {m: v[7:] for m, v in p.items()}})
    a, b, reg = y2012()
    out.append({'id': '2012', 'date': '2012-11-06', 'src': SITE + '2012/plebiscite.with.others.php', 'reg': reg,
                'q': [q(['si', 'no', 'bl', 'nul'], a, ask='present'), q(['est', 'ind', 'sob', 'bl', 'nul'], b, ask='option')]})
    p = by_town('p2017.html', 0, [0, 1, 2, 4, 5, 7, 6])
    out.append({'id': '2017', 'date': '2017-06-11', 'src': SITE + '2017/municipalities.php', 'q': [q(['est', 'lai', 'ela', 'bl', 'nul'], {m: v[:5] for m, v in p.items()})], 'reg': {m: v[5:] for m, v in p.items()}})
    a, reg = y2020()
    out.append({'id': '2020', 'date': '2020-11-03', 'src': SITE + 'datos/2020/', 'q': [q(['si', 'no', 'bl', 'nul'], a, ask='statehood')], 'reg': reg})
    a, reg = y2024()
    out.append({'id': '2024', 'date': '2024-11-05', 'src': CEE + 'PLEBISCITO_Mapa_Municipios.xml', 'q': [q(['est', 'la', 'ind', 'bl', 'nul'], a)], 'reg': reg})
    for v in out:
        r = v.get('reg')
        t = [sum(c) for c in zip(*r.values())] if r else None
        print(v['id'], *[(len(x['mun']), dict(zip(x['opts'], x['total']))) for x in v['q']], 'registered, voted', t, f'{t[1] / t[0]:.1%}' if t else '')
        for x in v['q']:
            assert set(x['opts']) <= set(O)
    if bad:
        sys.exit('\n'.join(bad))
    json.dump(out, open(OUT, 'w'), ensure_ascii=False, indent=1)
