"""Name the downloaded emblems by country for build_site.py, as greyscale images.

Usage: python greyscale.py <raw dir from fetch.py> <out dir>   (reads manifest.json next to this script)
Each manifest row with a local file becomes <out>/<country name>.png (greyscale + alpha) or .jpg (greyscale; build_site.py
clears a JPG's white box). Names drop the characters Windows forbids, as build_site.py expects.
"""
import json
import os
import re
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))


def main(raw, out):
    os.makedirs(out, exist_ok=True)
    n = 0
    for r in json.load(open(os.path.join(HERE, 'manifest.json'), encoding='utf-8')):
        if not r.get('local'):
            continue
        src = os.path.join(HERE, r['local']) if not os.path.isabs(r['local']) else r['local']
        if not os.path.exists(src):
            src = os.path.join(raw, os.path.basename(r['local']))
        safe = re.sub(r'[<>:"/\\|?*]', '', r['name'])
        im = Image.open(src)
        if src.lower().endswith(('.jpg', '.jpeg')):
            im.convert('L').save(os.path.join(out, safe + '.jpg'), quality=92)
        else:
            im.convert('RGBA').convert('LA').save(os.path.join(out, safe + '.png'))
        n += 1
    print(n, 'emblems written to', out)


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
