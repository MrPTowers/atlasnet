"""Capitals and coats of arms of the eight territories split off from France and the Netherlands (map/refine_small.py).
Adds rows to manifest.json, site/data/capitals.json and site/data/arms.json and one new sheet; the other sheets stay as they are.
Usage: python add_territories.py   (needs Pillow; run after refine_small.py)"""
import json, os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); sys.path[:0] = [HERE, os.path.join(HERE, '..', 'map')]
import urllib.parse
from PIL import Image
import build_site as B
import fetch as F
import greyscale as G
from places import centre
Q = {'Guadeloupe': 'Q17012', 'Martinique': 'Q17054', 'French Guiana': 'Q3769', 'Réunion': 'Q17070', 'Mayotte': 'Q17063', 'Bonaire': 'Q25396', 'Saba': 'Q25528', 'St. Eustatius': 'Q26180'}
P = lambda *a: os.path.join(ROOT, 'site', *a)
load = lambda p: json.load(open(p, encoding='utf-8'))
save = lambda d, p, **k: json.dump(d, open(p, 'w', encoding='utf-8'), ensure_ascii=False, **k)


def main():
    vals = ' '.join('wd:' + q for q in Q.values())
    rows = F.sparql('SELECT ?item ?itemLabel ?arms ?cap ?capLabel ?coord WHERE { VALUES ?item {%s} OPTIONAL{?item wdt:P94 ?arms} OPTIONAL{?item wdt:P36 ?cap. ?cap wdt:P625 ?coord} SERVICE wikibase:label { bd:serviceParam wikibase:language "en". } }' % vals)
    W = {}
    for r in rows:
        q = r['item']['value'].rsplit('/', 1)[1]; w = W.setdefault(q, {'label': r['itemLabel']['value'], 'arms': None, 'cap': None})
        if 'arms' in r: w['arms'] = F.fname(r['arms']['value'])
        if 'coord' in r: w['cap'] = (r['capLabel']['value'], [round(float(x), 3) for x in r['coord']['value'][6:-1].split()])
    geo = {f['properties']['n']: f for f in load(P('data/countries.json'))['features']}
    man = [m for m in load(os.path.join(HERE, 'manifest.json')) if m['name'] not in Q]; caps = load(P('data/capitals.json')); arms = {k: v for k, v in load(P('data/arms.json')).items() if k not in Q}
    sheet_no = max(v['b'] for v in arms.values()) + 1; ims, new = {}, {}
    for n, q in Q.items():
        w = W[q]; lng, lat, width = centre(geo[n]['geometry']); caps[n] = {'g': [lng, lat]}
        if w['cap']: caps[n].update(k=w['cap'][1], city=w['cap'][0], src=f'https://www.wikidata.org/wiki/{q}#P36')
        row = {'id': geo[n]['properties']['id'], 'name': n, 'qid': q, 'kind': 'coat of arms (P94)' if w['arms'] else None, 'file': w['arms']}
        if w['arms']:
            d = json.loads(F.get(F.API + '?' + urllib.parse.urlencode({'action': 'query', 'format': 'json', 'prop': 'imageinfo', 'iiprop': 'url|size|mime|extmetadata', 'iiurlwidth': F.THUMB, 'titles': 'File:' + w['arms']})))
            ii = next(iter(d['query']['pages'].values()))['imageinfo'][0]; v = lambda k: ((ii.get('extmetadata') or {}).get(k, {}).get('value') or '').strip()
            row.update(url=ii['url'], page=ii['descriptionurl'], license=v('LicenseShortName'), artist=v('Artist')); src = (ii.get('thumburl') or ii['url']).split('?')[0]
            f = os.path.join(F.RAW, n.replace(' ', '_') + os.path.splitext(src)[1].lower()); os.makedirs(F.RAW, exist_ok=True)
            if not os.path.exists(f): open(f, 'wb').write(F.get(src)); time.sleep(2)
            im = G.grey(Image.open(f)) if hasattr(G, 'grey') else Image.open(f).convert('RGBA').convert('LA')
            im = B.clear_white_box(im) if f.endswith('.jpg') else im.convert('LA')
            im = im.crop(im.getchannel('A').getbbox()); im.thumbnail((B.SIDE, B.SIDE), Image.LANCZOS); ims[n] = im
            new[n] = {'ar': round(im.width / im.height, 4), 'w': width, 'c': [lng, lat], 'lic': row['license'], 'by': B.plain(row['artist'])[:120], 'page': row['page'], 'b': sheet_no}
        man.append(row); print(n, '=', w['label'], '|', caps[n].get('city'), caps[n].get('k'), '|', w['arms'], row.get('license'))
    cell = B.SIDE + B.PAD; sheet = Image.new('RGBA', (min(len(ims), 4) * cell, -(-len(ims) // 4) * cell), (0, 0, 0, 0))
    for i, (n, im) in enumerate(ims.items()):
        x, y = i % 4 * cell, i // 4 * cell; sheet.paste(im.convert('RGBA'), (x, y)); new[n].update(x=x, y=y, iw=im.width, ih=im.height)
    if ims: sheet.save(P(f'img/arms/{sheet_no}.webp'), 'WEBP', quality=80, method=4)
    save({**arms, **new}, P('data/arms.json'), separators=(',', ':')); save(caps, P('data/capitals.json'), separators=(',', ':')); save(man, os.path.join(HERE, 'manifest.json'), indent=1)


if __name__ == '__main__': main()
