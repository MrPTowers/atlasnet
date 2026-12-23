"""One-off (2026-12-22): put the helpers' checked dates (F*.out.json) into the entry files, with the owner's choices."""
import json, os
V = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
E = lambda i: f'{V}/entries/{i}.json'
items = {i['id']: i for j in ('F1', 'F2', 'F3', 'F4', 'F5') if os.path.exists(f'{V}/fix/{j}.out.json') for i in json.load(open(f'{V}/fix/{j}.out.json'))['items']}
ok = lambda r: r and r.get('date') and str(r.get('src')).startswith('http')
m = items.get('myanmar-civil-war')
if m and m['start']['date'] == '1948':  # owner: the war as people know it starts with the coup
    m['roots'], m['start'], m['phase'] = m['start'], m['phase'], None
for i, x in items.items():
    if not os.path.exists(E(i)):
        print('no entry', i); continue
    e = json.load(open(E(i)))
    for k in ('start', 'phase', 'roots'):
        if k in x:
            v = x[k] if ok(x[k]) else None
            if k == 'start' and v is None: continue  # keep what is there rather than lose it
            e[k] = {q: v[q] for q in ('date', 'label', 'src')} if v else None
            if v and v['src'] not in e['sources']: e['sources'].append(v['src'])
    json.dump(e, open(E(i), 'w'), ensure_ascii=False, indent=1)
print('applied', len(items))
