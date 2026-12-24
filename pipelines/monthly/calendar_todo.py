"""Votes the monthly run has to look up: python3 pipelines/monthly/calendar_todo.py   (after watch.py)

  passed    the day has passed: what happened?          certify   held: is the certified result out?
  no day    due within 150 days and no day set yet      wikipedia its election calendar added or moved a vote (a hint; find the source)
"""
import datetime
import json
import subprocess
import sys

import watch as T

today = datetime.date.today()
cal = json.load(open(T.ROOT / 'site/data/election-calendar.json', encoding='utf-8'))['countries']
todo = {}
J = subprocess.run([sys.executable, 'pipelines/calendar/calendar_status.py', 'site/data/election-calendar.json', 'site/data/elections/index.json', '--json'], cwd=T.ROOT, capture_output=True, text=True, check=True).stdout
for r in json.loads(J):
    if r['state'] in ('CHECK_RESULT', 'AWAIT_CERT'):
        todo.setdefault(r['country'], []).append(('passed' if r['state'] == 'CHECK_RESULT' else 'certify', f'{r["type"]} ({r["body"]}): {r["why"]}'))
for n, c in cal.items():
    for e in c['elections']:
        x = e.get('next') or {}
        d = x.get('date') or x.get('latest')
        if x.get('status') in ('due by', 'promised') and d and today <= datetime.date.fromisoformat((d + '-28')[:10] if len(d) == 7 else (d + '-12-31')[:10]) <= today + datetime.timedelta(150):
            todo.setdefault(n, []).append(('no day', f'{e["type"]} ({e["body"]}): {x["status"]} {d}'))
f = T.W / 'dates.json'
for k, v in (json.load(open(f, encoding='utf-8')) if f.exists() else {}).items():
    todo.setdefault(k.split('|')[0], []).append(('wikipedia', f'{k.split("|")[1]}: was {v["was"]}, now {v["now"]}'))
for n in sorted(todo):
    print(f'{n} ({cal[n]["iso3"] if n in cal else "not in the calendar"})')
    for k, x in todo[n]:
        print(f'   {k}: {x}')
print(len(todo), 'countries')
