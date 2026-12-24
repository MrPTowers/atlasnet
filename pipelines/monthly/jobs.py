"""Politics jobs for the countries watch.py found: python3 pipelines/monthly/jobs.py [--only X Y] [--skip X Y]

Writes raw/monthly/jobs/M01.json ... (2 countries each): the reasons, and the country's current record, which the helper
corrects and saves as pipelines/politics/v2/out/Z<YYYY-MM>-<NN>.json (build_v2.py lets the last file win per country).
"""
import argparse
import json
import time

import watch as T

ap = argparse.ArgumentParser(); ap.add_argument('--only', nargs='*'); ap.add_argument('--skip', nargs='*', default=[])
a = ap.parse_args()
why, C = json.load(open(T.W / 'watch.json', encoding='utf-8')), T.current()
todo = [n for n in sorted(why) if n in C and n not in a.skip and (not a.only or n in a.only)]
D = T.W / 'jobs'; D.mkdir(parents=True, exist_ok=True)
for f in D.glob('M*.json'):
    f.unlink()
for i in range(0, len(todo), 2):
    j = i // 2 + 1
    out = f'pipelines/politics/v2/out/Z{time.strftime("%Y-%m")}-{j:02}.json'
    (D / f'M{j:02}.json').write_text(json.dumps({'job': f'M{j:02}', 'output': out, 'countries': [{'country': n, 'why': why[n], 'record': C[n]} for n in todo[i:i + 2]]}, ensure_ascii=False, indent=1), encoding='utf-8')
    print(f'M{j:02}', todo[i:i + 2], '->', out)
