"""Build site/data/politics.json from the politics redo (2026-12).

Inputs:
  v2/out/*.json               helper files (RESEARCH.md); a later file wins per country
  v2/script/chambers.json     Wikipedia chambers (wiki_chambers.py): gives each party's article, position and source
  v2/colors.json              party article -> official Wikipedia colour (Module:Political_party), fetched by --colors
  side_overrides.json         not used: sides come from the helpers' sourced research

python pipelines/politics/build_v2.py [--colors] [--out site/data/politics.json]
Prints a summary and problems (unknown countries, seat sums, missing sides). Writes nothing for a country with no helper file.
"""
import argparse, glob, json, os, re, string, sys, time, urllib.parse, urllib.request

H = os.path.dirname(os.path.abspath(__file__))
R = os.path.dirname(os.path.dirname(H))
V = os.path.join(H, 'v2')
COLF = os.path.join(V, 'colors.json')
UA = {'User-Agent': 'atlas-politics-build/1.0 (static site data; python urllib)'}
SIDES = {'gov', 'support', 'opp', 'none'}
POS = {'far-left', 'left', 'centre-left', 'centre', 'centre-right', 'right', 'far-right', 'big-tent'}


def fetch_colors():
    """Module:Political_party/<A-Z, 1>: ["Article title"] = {abbrev = "..", color = "#hex", ...}."""
    out = {}
    for L in list(string.ascii_uppercase) + ['1']:
        u = f'https://en.wikipedia.org/w/index.php?title=Module:Political_party/{L}&action=raw'
        for attempt in range(5):
            try:
                txt = urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=60).read().decode('utf-8'); break
            except Exception as e:
                time.sleep(15 * (attempt + 1)); txt = ''
        for m in re.finditer(r'\["([^"]+)"\]\s*=\s*\{[^}]*?color\s*=\s*"(#[0-9A-Fa-f]{6}|#[0-9A-Fa-f]{3})"', txt):
            out[m.group(1)] = m.group(2).upper()
        print(L, len(out), flush=True); time.sleep(1.5)
    json.dump({'source': 'https://en.wikipedia.org/wiki/Module:Political_party', 'fetched': time.strftime('%Y-%m-%d'), 'colors': out},
              open(COLF, 'w'), ensure_ascii=False, indent=0)


def norm(s):
    return re.sub(r'[^a-z0-9]+', ' ', (s or '').lower()).strip()


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--colors', action='store_true'); ap.add_argument('--out', default=os.path.join(R, 'site/data/politics.json'))
    a = ap.parse_args()
    if a.colors or not os.path.exists(COLF): fetch_colors()
    COL = json.load(open(COLF))['colors']
    script = json.load(open(os.path.join(V, 'script/chambers.json')))
    names = set(json.load(open(os.path.join(R, 'site/data/country-names.json'))))
    rows = {}
    for f in sorted(glob.glob(os.path.join(V, 'out/*.json'))):
        for c in json.load(open(f)): rows[c['country']] = c
    FILL = json.load(open(os.path.join(V, 'positions_fill.json'))) if os.path.exists(os.path.join(V, 'positions_fill.json')) else {}
    out, problems = {}, []
    stats = {'parties': 0, 'pos': 0, 'color': 0, 'side': 0}
    for n, c in sorted(rows.items()):
        if n not in names: problems.append(f'{n}: not an ATLAS country'); continue
        sp = {}
        for ch in (script.get(n) or {}).get('chambers', []):
            for p in ch.get('parties', []):
                for k in (p['name'], p.get('short')):
                    if k: sp.setdefault(norm(k), p)
        d = {'country': n,
             'system': (c.get('system') or {}).get('value'),
             'leaders': {k: {'title': v.get('title'), 'name': v.get('name')} for k, v in (c.get('leaders') or {}).items() if v and v.get('name')},
             'ruling': (c.get('ruling') or {}).get('value'),
             'chambers': [], 'cabinet': [], 'elections': {}, 'sources': []}  # working notes stay in v2/out: the site file is public
        src = list(c.get('sources') or [])
        for k in ('system', 'ruling'):
            if (c.get(k) or {}).get('source'): src.append(c[k]['source'])
        for v in (c.get('leaders') or {}).values():
            if v and v.get('source'): src.append(v['source'])
        for ch in c.get('chambers') or []:
            ps = []
            for p in ch.get('parties') or []:
                stats['parties'] += 1
                s = sp.get(norm(p.get('name'))) or sp.get(norm(p.get('short')))
                pos = p.get('position') if p.get('position') in POS else None
                psrc = p.get('positionSource') if pos else None
                if not pos and s and s.get('position') in POS: pos, psrc = s['position'], s.get('positionSource')
                fl = (FILL.get(n) or {}).get(p.get('name'))
                if not pos and fl and fl['position'] in POS: pos, psrc = fl['position'], fl['positionSource']
                art = (s or {}).get('article')
                q = {'name': p.get('name'), 'short': p.get('short') or p.get('name'), 'seats': int(p.get('seats') or 0), 'position': pos}
                if art and art in COL: q['color'] = COL[art]; stats['color'] += 1
                if p.get('side') in SIDES: q['side'] = p['side']; stats['side'] += 1
                else: problems.append(f'{n} / {ch.get("name")} / {p.get("name")}: no side')
                if pos: stats['pos'] += 1; q['positionSource'] = psrc
                if p.get('sideSource'): q['sideSource'] = p['sideSource']
                ps.append(q)
            tot = int(ch.get('total') or sum(p['seats'] for p in ps))
            if sum(p['seats'] for p in ps) != tot: problems.append(f'{n} / {ch.get("name")}: seats add to {sum(p["seats"] for p in ps)}, total {tot}')
            d['chambers'].append({'name': ch.get('name'), 'type': ch.get('type'), 'total': tot, 'majority': tot // 2 + 1,
                                  'asOf': ch.get('asOf'), 'source': ch.get('source'), 'sourceType': ch.get('sourceType'), 'parties': ps})
            if ch.get('source'): src.append(ch['source'])
        for x in c.get('cabinet') or []:
            d['cabinet'].append({'role': x.get('role'), 'name': x.get('name'), **({'source': x['source']} if x.get('source') else {})})
        for k in ('last', 'next'):
            v = (c.get('elections') or {}).get(k)
            if v:
                src.append(v.get('source'))
                if k == 'last':  # upcoming dates live only in election-calendar.json
                    d['elections'][k] = {'date': v.get('date'), 'what': v.get('what')}
        d['sources'] = list(dict.fromkeys(u for u in src if u and re.match(r'https?://', u)))
        out[n] = d
    missing = sorted(names - set(out))
    json.dump({'updated': time.strftime('%Y-%m-%d'), 'countries': out}, open(a.out, 'w'), ensure_ascii=False, separators=(',', ':'))
    print(f'{len(out)} countries written to {a.out}; {len(missing)} without a helper file')
    print('parties', stats)
    print(f'{len(problems)} problems'); print('\n'.join(problems[:60]))


if __name__ == '__main__':
    main()
