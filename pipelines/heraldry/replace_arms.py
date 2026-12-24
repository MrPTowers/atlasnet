"""Replaces single coats of arms by the Commons files in fetch.py's FILES, without rebuilding (and recompressing) the other sheets.
Each gets a sheet of its own; the old picture stays unused in its old sheet until the next full build_site.py run.
Usage: python replace_arms.py "Burkina Faso" ...   (needs Pillow)"""
import json, os, sys, urllib.parse
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE)); sys.path.insert(0, HERE)
from PIL import Image
import build_site as B
import fetch as F
BY = {'Burkina Faso': 'Government of Burkina Faso; drawing adapted from F l a n k e r'}  # where the Commons author field holds only a template
P = lambda *a: os.path.join(ROOT, 'site', *a)
load = lambda p: json.load(open(p, encoding='utf-8'))


def main(names):
    man = load(os.path.join(HERE, 'manifest.json')); arms = load(P('data/arms.json'))
    for n in names:
        row = next(r for r in man if r['name'] == n); row.update(kind='coat of arms (chosen by hand, see FILES)', file=F.FILES[n])
        d = json.loads(F.get(F.API + '?' + urllib.parse.urlencode({'action': 'query', 'format': 'json', 'prop': 'imageinfo', 'iiprop': 'url|size|mime|extmetadata', 'iiurlwidth': F.THUMB, 'titles': 'File:' + row['file']})))
        ii = next(iter(d['query']['pages'].values()))['imageinfo'][0]; v = lambda k: ((ii.get('extmetadata') or {}).get(k, {}).get('value') or '').strip()
        row.update(url=ii['url'], thumb=ii.get('thumburl'), page=ii['descriptionurl'], bytes=ii.get('size'), mime=ii.get('mime'), license=v('LicenseShortName'), licenseUrl=v('LicenseUrl'), artist=BY.get(n) or v('Artist'), restrictions=v('Restrictions'))
        src = (ii.get('thumburl') or ii['url']).split('?')[0]; f = os.path.join(F.RAW, B.key_of(row) + os.path.splitext(src)[1].lower())
        os.makedirs(F.RAW, exist_ok=True); open(f, 'wb').write(F.get(src))
        im = Image.open(f).convert('RGBA').convert('LA'); im = im.crop(im.getchannel('A').getbbox()); im.thumbnail((B.SIDE, B.SIDE), Image.LANCZOS)
        old = arms[n]; b = old['b'] if sum(a['b'] == old['b'] for a in arms.values()) == 1 else max(a['b'] for a in arms.values()) + 1
        im.convert('RGBA').save(P(f'img/arms/{b}.webp'), 'WEBP', quality=80, method=4)
        arms[n] = {**old, 'ar': round(im.width / im.height, 4), 'lic': row['license'], 'by': B.plain(row['artist'])[:120], 'page': row['page'], 'b': b, 'x': 0, 'y': 0, 'iw': im.width, 'ih': im.height}
        print(n, arms[n])
    json.dump(arms, open(P('data/arms.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':')); json.dump(man, open(os.path.join(HERE, 'manifest.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)


if __name__ == '__main__': main(sys.argv[1:])
