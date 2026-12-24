"""Print entries for review. Usage: show.py out/B01.json ..."""
import json, sys
for f in sys.argv[1:]:
    print('#####', f)
    for b in json.load(open(f, encoding='utf-8')):
        print(f"* {b['id']} | {b['name']} | {b['owner']}>{b['host']} | {b['place']} {b['lat']},{b['lng']} | {b['type']} {b['status']} {b['since']}-{b['until'] or ''} | {b['use']}" + (f" ENDED {b['ended']}" if b['ended'] else '') + (f" TROOPS {b['troops']['text']} ({b['troops']['year']})" if b['troops'] else '') + f" [{b['srcName'][:40]}]")
        for k in ('resistance', 'harm', 'wars'):
            for r in b[k]: print(f"   {k[0].upper()}: {r['text']}{' #'+r['id'] if r.get('id') else ''} [{r['srcName'][:30]}]")
