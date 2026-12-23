"""Merge the 2026-12 elections redo (out/, see ELECTIONS_V2.md and DECISIONS.md) into site data.

Usage: python build_v2.py <work dir = this folder> <site dir> [ISO3 ...]
Adds per election: sourceType, src (the link shown in the results legend) and caveat (caveats.json, the legend's amber line).
<work>/out/<ISO3>.json -> <site>/data/elections/<ISO3>.json, merged into <site>/data/elections/index.json.
Elections with no regional results are kept: the app then shows national results on the country outline.
Upper houses come from senate/out/<ISO3>.json (key `senate`, checked by senate/validate.py).
Referendums come from referendum/out/<ISO3>.json (key `referendum`, checked by referendum/validate.py); their caveat joins the
turnout failure, the `context` line and caveats.json. Countries can have a referendum only (no out/ file).
Party colours: given colour > the colour already on the site > politics.json chamber colour > Wikipedia Module:Political_party (<work>/pp/*.lua) > fallback.
"""
import json, glob, re, os, sys, unicodedata, subprocess
WORK, SITE = sys.argv[1:3]; ONLY = set(sys.argv[3:])
OUT = f'{SITE}/data/elections/'
IDX = json.load(open(f'{WORK}/regions_index.json', encoding='utf-8'))
POL = json.load(open(f'{SITE}/data/politics.json', encoding='utf-8'))['countries']
SPEC = {'far-left': '#8b1a2b', 'left': '#d7263d', 'centre-left': '#f08a6c', 'centre': '#e6d27c', 'centre-right': '#86b6e8', 'right': '#3f7fd0', 'far-right': '#20407e', 'big-tent': '#a194cc'}
FALLBACK = ['#e07a5f', '#3d9970', '#f2cc8f', '#81b29a', '#b388eb', '#ff9f1c', '#2ec4b6', '#e71d36', '#7bdff2', '#c9ada7']
CAV = json.load(open(f'{WORK}/caveats.json', encoding='utf-8'))
# referendum options: Yes / No, a third box on the ballot, then named options by size
YESNO = {'Yes': '#4CAF7D', 'No': '#9B6FD1', 'Did not vote Yes': '#9B6FD1', 'No opinion': '#8B939C', 'Neutral': '#8B939C'}
OPTIONS = ['#E0A03C', '#4A90D9', '#D1605E', '#5BB8A8', '#B9A0E0']
norm = lambda s: re.sub(r'[^a-z0-9]+', ' ', unicodedata.normalize('NFKD', s or '').encode('ascii', 'ignore').decode().lower()).strip()

full, alt = {}, {}
ent = re.compile(r'\[\s*"((?:[^"\\]|\\.)*)"\s*\]\s*=\s*\{([^}]*)\}'); altre = re.compile(r'\[\s*"((?:[^"\\]|\\.)*)"\s*\]\s*=\s*"((?:[^"\\]|\\.)*)"')
for f in glob.glob(f'{WORK}/pp/*.lua'):
    t = open(f, encoding='utf-8').read(); a = t.find('local alternate'); b = t.find('local full')
    if a >= 0 and b > a:
        for k, v in altre.findall(t[a:b]): alt[k] = v
    for k, body in ent.findall(t[max(b, 0):]):
        m = re.search(r'color\s*=\s*"([^"]*)"', body); ab = re.search(r'abbrev\s*=\s*"([^"]*)"', body)
        full[k] = {'color': m.group(1) if m else '', 'abbrev': ab.group(1) if ab else ''}
nfull = {}
for k in full: nfull.setdefault(norm(re.sub(r'\s*\([^)]*\)\s*$', '', k)), []).append(k)
CSS = {'red': '#FF0000', 'blue': '#0000FF', 'green': '#008000', 'orange': '#FFA500', 'yellow': '#FFFF00', 'purple': '#800080', 'black': '#000000', 'white': '#FFFFFF', 'gray': '#808080', 'grey': '#808080', 'darkred': '#8B0000', 'darkblue': '#00008B', 'darkgreen': '#006400', 'navy': '#000080', 'crimson': '#DC143C', 'gold': '#FFD700', 'teal': '#008080', 'maroon': '#800000', 'pink': '#FFC0CB', 'brown': '#A52A2A', 'lightblue': '#ADD8E6', 'lightgreen': '#90EE90', 'royalblue': '#4169E1', 'firebrick': '#B22222', 'forestgreen': '#228B22', 'skyblue': '#87CEEB', 'darkorange': '#FF8C00', 'magenta': '#FF00FF', 'cyan': '#00FFFF'}
def hexof(c):
    c = (c or '').strip()
    if re.fullmatch(r'#[0-9a-fA-F]{6}', c): return c.upper()
    if re.fullmatch(r'#[0-9a-fA-F]{3}', c): return ('#' + ''.join(x * 2 for x in c[1:])).upper()
    return CSS.get(c.lower())
def wiki_color(country, name, short):
    for cand in (name, alt.get(name or ''), f'{name} ({country})'):
        if cand and cand in full and hexof(full[cand]['color']): return hexof(full[cand]['color'])
    ks = nfull.get(norm(name), [])
    if len(ks) == 1 and hexof(full[ks[0]]['color']): return hexof(full[ks[0]]['color'])
    ks = [k for k in ks if country.lower()[:5] in k.lower()]
    if len(ks) == 1 and hexof(full[ks[0]]['color']): return hexof(full[ks[0]]['color'])
    if short and len(short) >= 2:
        ab = [k for k, v in full.items() if v['abbrev'] == short and country.lower()[:5] in k.lower()]
        if len(ab) == 1 and hexof(full[ab[0]]['color']): return hexof(full[ab[0]]['color'])
    return None
def pol_color(country, name, short):
    for ch in (POL.get(country) or {}).get('chambers') or []:
        for p in ch['parties']:
            if (short and norm(p.get('short')) == norm(short)) or norm(p['name']) == norm(name) or (short and norm(p['name']) == norm(short)):
                if p.get('color'): return p['color'].upper()
                if p.get('position') in SPEC: return SPEC[p['position']]
    return None

def src(e):
    """The page to link: the first source of the election's own type."""
    urls = [m.group(0) for m in (re.search(r'https?://[^\s]+', str(s)) for s in e.get('sources') or []) if m]
    wiki = e.get('sourceType') == 'wikipedia'
    return next((u for u in urls if ('wikipedia.org' in u) == wiki), urls[0] if urls else None)

def referendum(a3, report):
    f = f'{WORK}/referendum/out/{a3}.json'
    if not os.path.exists(f): return None
    v = subprocess.run([sys.executable, f'{WORK}/referendum/validate.py', f], capture_output=True, text=True, encoding='utf-8').stdout
    if not v.startswith('OK'): report.append(f'{a3}: REFERENDUM SKIPPED ' + v[:300]); return None
    e = json.load(open(f, encoding='utf-8')).get('referendum')
    if not e: return None
    e['national'].sort(key=lambda p: -p['pct']); free = iter(OPTIONS)
    for p in e['national']: p['color'] = YESNO.get(p['short']) or next(free)
    t = e.get('turnout'); fail = f"Not valid: turnout {t:.1f}%. {e['rule']}" if e['outcome'] == 'not valid' and t else 'Not valid: ' + e['rule'] if e['outcome'] == 'not valid' else ''
    if e['outcome'] == 'rejected' and e['national'][0]['short'] not in ('No', 'Did not vote Yes'):  # led, but fell short of the bar
        if e.get('rule'): fail = 'Rejected: ' + e['rule']
        else: report.append(f'{a3}: REFERENDUM rejected although "{e["national"][0]["short"]}" leads, and no rule says why')
    cav = '. '.join(x.rstrip('.') for x in (fail, e.get('context'), (CAV.get(a3) or {}).get('referendum')) if x)
    if cav: e['caveat'] = cav
    e['src'] = src(e)
    return e

index = json.load(open(OUT + 'index.json', encoding='utf-8')); report = []
for a3 in sorted({os.path.basename(f)[:-5] for d in ('out', 'referendum/out') for f in glob.glob(f'{WORK}/{d}/*.json')}):
    f = f'{WORK}/out/{a3}.json'
    if ONLY and a3 not in ONLY: continue
    v = subprocess.run([sys.executable, f'{WORK}/validate.py', f], capture_output=True, text=True, encoding='utf-8', env={**os.environ, 'PYTHONUTF8': '1'}).stdout if os.path.exists(f) else 'OK'
    if not v.startswith('OK'): report.append(f'{a3}: SKIPPED ' + ' | '.join(l.strip() for l in v.split('WARNINGS:')[0].split('\n')[1:] if l.strip())); continue
    d = json.load(open(f, encoding='utf-8')) if os.path.exists(f) else {}; country = IDX[a3]['country']; keep = {}; fb = 0
    prev = json.load(open(OUT + a3 + '.json', encoding='utf-8')) if os.path.exists(OUT + a3 + '.json') else {}
    sf = f'{WORK}/senate/out/{a3}.json'
    if os.path.exists(sf):
        v = subprocess.run([sys.executable, f'{WORK}/senate/validate.py', sf], capture_output=True, text=True, encoding='utf-8').stdout
        if v.startswith('OK'): d['senate'] = json.load(open(sf, encoding='utf-8')).get('senate')
        else: report.append(f'{a3}: SENATE SKIPPED ' + v[:300])
    lower = {p.get('short'): hexof(p.get('color')) for p in (d.get('legislative') or {}).get('national', [])}
    for kind in ('legislative', 'presidential', 'senate'):
        e = d.get(kind)
        if not e or not e.get('national'): continue
        for p in e['national']:
            s, n = p.get('short'), p.get('party') or p.get('short')
            if norm(s) in ('others', 'other') or norm(n).startswith('other'): p['color'] = '#5B636B'; continue
            if norm(s) in ('blank', 'blanco', 'voto en blanco') or norm(n).startswith('blank'): p['color'] = '#C9CED3'; continue
            if norm(n).startswith('independ') or norm(s) in ('ind', 'independent', 'independents'): p['color'] = '#9AA3AB'; continue
            p['color'] = hexof(p.get('color')) or (lower.get(s) if kind == 'senate' else None) or next((hexof(q.get('color')) for q in (prev.get(kind) or {}).get('national', []) if q.get('short') == s and norm(q.get('party')) == norm(n)), None) or pol_color(country, n, s) or wiki_color(country, n, s)
        for p in e['national']:
            if not p.get('color'):
                used = [hexof(q.get('color')) for q in e['national'] if q is not p and hexof(q.get('color'))]
                rgb = lambda h: [int(h[i:i + 2], 16) for i in (1, 3, 5)]
                dist = lambda c: min([sum((x - y) ** 2 for x, y in zip(rgb(c), rgb(u))) for u in used] or [1e9])
                p['color'] = max(FALLBACK, key=dist).upper(); fb += 1; p['colorGuess'] = True
        e['national'].sort(key=lambda p: -(p.get('pct') or 0))
        e.setdefault('regions', {})
        e['src'] = src(e)
        e.pop('caveat', None)
        if (CAV.get(a3) or {}).get(kind): e['caveat'] = CAV[a3][kind]
        keep[kind] = e
    ref = referendum(a3, report)
    if ref: keep['referendum'] = ref
    if not keep:
        report.append(f"{a3}: no elections ({d.get('legislative_reason') or ''} / {d.get('presidential_reason') or ''})")
        index.pop(country, None)
        if os.path.exists(OUT + a3 + '.json'): os.remove(OUT + a3 + '.json')
        continue
    for e in keep.values():
        if isinstance(e, dict): e.pop('notes', None)  # working notes stay in the work folder: the site files are public
    json.dump({'iso3': a3, 'country': country, **keep}, open(OUT + a3 + '.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    index[country] = {'iso3': a3, **{k: {'name': e['name'], 'date': e.get('date')} for k, e in keep.items()}}
    shape = f'{SITE}/data/regions/{a3}.json'
    ids = {f['properties']['id'] for f in json.load(open(shape, encoding='utf-8'))['features']} if os.path.exists(shape) else set()
    lost = {k: sorted(set(e['regions']) - ids)[:4] for k, e in keep.items() if set(e['regions']) - ids}
    if lost: report.append(f'{a3}: NO MAP SHAPE for {lost} (build it with pipelines.map.build_regions_all)')
    nreg = {k: f"{len(e['regions'])}/{len(IDX[a3]['regions'])}" if e['regions'] else 'national only' for k, e in keep.items()}
    report.append(f"{a3}: {', '.join(k[:4] + ' ' + e['name'] + ' (' + nreg[k] + ')' for k, e in keep.items())}; guessed colours: {fb}")
json.dump(dict(sorted(index.items())), open(OUT + 'index.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print('\n'.join(report)); print('countries in index:', len(index))
