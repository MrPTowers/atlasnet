"""Puts a checked day into boriken/data/news.json (newest 7 days) and writes the files for the page's database.

    python3 -m pipelines.boriken.news.merge pipelines/boriken/news/work/<date>.json
Refuses a day that breaks a rule of NEWS.md (run check.py first: it also opens the sources). Database files: raw/newsdb-boriken/."""
import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

from pipelines.boriken.news.check import ROOT, known_stories, validate


def slim(s):                                     # the quotes are for checking; the page gets name, link and date
    cut = lambda a: [{k: x[k] for k in ('name', 'url', 'date') if k in x} for x in a]
    o = {k: s[k] for k in ('id', 'cat', 'level', 'mun', 'headline', 'summary', 'why')}
    o['sources'] = cut(s['sources'])
    if s.get('thread'):
        o['thread'] = s['thread']
    if s.get('commentary'):
        o['commentary'] = {'text': s['commentary']['text'], 'sources': cut(s['commentary']['sources'])}
    return o


def merge(old, d, now):
    by = {x['date']: x for x in old['days']}
    by[d['date']] = {'date': d['date'], 'stories': [slim(s) for s in sorted(d['stories'], key=lambda s: -s['level'])]}
    return {'updated': now, 'days': sorted(by.values(), key=lambda x: x['date'], reverse=True)[:7]}


def main(f):
    d = json.loads(Path(f).read_text())
    errs = validate(d, json.loads((ROOT / 'boriken/data/map.json').read_text())['mun'], known_stories())
    if errs:
        print('\n'.join(errs))
        return 1
    out = ROOT / 'boriken/data/news.json'
    old = json.loads(out.read_text()) if out.exists() else {'days': []}
    new = merge(old, d, datetime.now(timezone(timedelta(hours=-4))).isoformat(timespec='seconds'))
    out.write_text(json.dumps(new, ensure_ascii=False, separators=(',', ':')))
    db = ROOT / 'raw/newsdb-boriken'
    db.mkdir(parents=True, exist_ok=True)
    for x in new['days']:
        (db / f'{x["date"]}.json').write_text(json.dumps(x, ensure_ascii=False))
    (db / 'feed.json').write_text(json.dumps({'updated': new['updated']}))
    print(f'{d["date"]}: {len(d["stories"])} stories; the page holds {[x["date"] for x in new["days"]]}; {out.stat().st_size // 1024} KB')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1]))
