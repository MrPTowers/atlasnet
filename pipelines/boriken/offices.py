"""Who won the mayors' and district races on 5 November 2024, from the Comision Estatal de Elecciones -> pipelines/boriken/out/offices.json
(changes since then are in pipelines/boriken/changes.json, added by hand with a source each).

    python3 -m pipelines.boriken.offices"""
import html
import json
import re

from .elections import RAW, town

DATA = 'https://elecciones2024.ceepur.org/Escrutinio_General_123/data/'
FILES = {'mayors': 'ALCALDES_Municipios', 'senate': 'SENADORES_POR_DISTRITO_Distritos_Senatoriales', 'house': 'REPRESENTANTES_POR_DISTRITO_Distritos_Representativos'}


def one(tag, s):
    m = re.search(rf'<{tag}>\s*(?:<es>)?(.*?)<', s, re.S)
    return html.unescape(m[1]).strip() if m else ''


def groups(f):
    s = open(f'{RAW}cee24/{f}.xml', encoding='latin-1').read()
    for g in re.findall(r'<group>(.*?)</group>', s, re.S):
        name = html.unescape(re.search(r'<description><es>(.*?)</es>', g)[1]).strip()
        c = [{'n': one('name', o), 'party': one('peini', o) or 'IND', 'votes': int(one('votes', o) or 0)} for o in re.findall(r'<option>(.*?)</option>', g, re.S)]
        yield name, sorted(c, key=lambda x: -x['votes'])


if __name__ == '__main__':
    out = {}
    for k, f in FILES.items():
        out[k] = {'src': DATA + f + '.xml', 'races': {(town(n) if k == 'mayors' else n): c for n, c in groups(f)}}
        R = out[k]['races']
        w = {}
        for c in R.values():
            for x in c[:2 if k == 'senate' else 1]:
                w[x['party']] = w.get(x['party'], 0) + 1
        print(k, len(R), 'races, seats won', w, list(R)[:3])
    json.dump(out, open('pipelines/boriken/out/offices.json', 'w'), ensure_ascii=False, indent=1)
