"""Print patches for review: python3 pipelines/bases/src2/show.py S01 [...]"""
import json, os, sys
H = os.path.dirname(os.path.abspath(__file__))
for j in sys.argv[1:]:
    J = {b['id']: b for b in json.load(open(f'{H}/jobs/{j}.json', encoding='utf-8'))}
    for i, p in json.load(open(f'{H}/out/{j}.json', encoding='utf-8')).items():
        b = J[i]; print(f"* {i} | {b['type']} {b['status']} {b['since']}-{b['until'] or ''} | WAS {b['use'][:170]}")
        for k in ('main', 'detail', 'since', 'ended', 'troops', 'resistance', 'harm', 'wars'):
            for r in (p.get(k) or []) if isinstance(p.get(k), list) else [p[k]] if p.get(k) else []:
                print(f"   {k.upper()} [{r['kind']}, {r['srcName'][:45]}] {r['text']}\n      “{r['quote'][:260]}”")
