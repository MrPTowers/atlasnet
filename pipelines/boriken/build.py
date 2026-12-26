"""Puts out/*.json, changes.json and texts/ together -> boriken/data/{votes,offices}.json

    python3 -m pipelines.boriken.build
Run elections.py, status.py and offices.py first (they need raw/boriken/elec/)."""
import json
import re

D, OUT = 'pipelines/boriken/', 'boriken/data/'
LONG = {'Partido Popular Democrático': 'PPD', 'Partido Estadista Puertorriqueño': 'PER', 'Partido Independentista Puertorriqueño': 'PIP', 'Partido Socialista Puertorriqueño': 'PS'}
REST = {'Otros': 'OTR'}                                       # write-ins count as votes for a person; blank, spoiled and unmarked ballots don't


def load(f):
    return json.load(open(D + f))


def save(f, d):
    s = json.dumps(d, ensure_ascii=False, separators=(',', ':'))
    open(OUT + f, 'w').write(s)
    print(f, len(s) // 1024, 'KB')


def governor():
    for y, d in sorted(load('out/governor.json').items()):
        if y == '1967':
            continue
        keep, who, ind = [], [], 0
        for i, c in enumerate(d['cols']):
            m = re.fullmatch(r'(.*?) \(([^()]*)\)', c.replace('(Charlie) ', ''))
            if m:
                p = LONG.get(m[2], m[2])
                if p == 'Ind.':
                    ind += 1
                    p = f'IND{ind}'
                who.append([p, m[1]])
                keep.append(i)
            elif c in REST:
                who.append([REST[c], ''])
                keep.append(i)
        extra = d['special'].values()
        pick = lambda v: [v[i] for i in keep]
        yield {'y': int(y), 'src': d['src'], 'who': who, 'mun': {m: pick(v) for m, v in d['mun'].items()}, 'missing': d['missing'],
               'total': pick(d['total']), **({'special': {k: pick(v) for k, v in d['special'].items()}} if extra else {})}


if __name__ == '__main__':
    gov = list(governor())
    for g in gov:
        got = [sum(c) for c in zip(*g['mun'].values(), *g.get('special', {}).values())]
        assert got == g['total'], (g['y'], got, g['total'])
        print(g['y'], [w[0] for w in g['who']], len(g['mun']))
    save('votes.json', {'governor': gov, 'status': load('out/status.json')})
    off, ch = load('out/offices.json'), load('changes.json')
    for k in ('mayors', 'senate', 'house'):
        for place, c in ch[k].items():
            assert place in off[k]['races'], place
        off[k]['now'] = ch[k]
    off['atlarge'], off['asOf'] = ch['atlarge'], ch['asOf']
    save('offices.json', off)
