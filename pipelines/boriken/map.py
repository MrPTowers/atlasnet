"""Map files of ATLAS - Borikén -> boriken/data/map.json, boriken/img/relief.webp

    .venv/bin/python pipelines/boriken/map.py            needs pyshp, shapely, pillow, numpy and raw/boriken/shp/ (US Census cartographic boundary files 2024
                                                         and TIGER/Line roads: www2.census.gov/geo/tiger/GENZ2024/shp/ and TIGER2024/PRISECROADS/)
Coordinates: longitude x cos(18.2 deg) and latitude, in steps of 1/20000 degree from the north-west corner, written as differences.
Relief: elevation from the public Terrain Tiles on AWS (USGS 3DEP and SRTM), shaded here, as a transparent picture: black where
slopes are in shadow, white where they are lit, nothing on level ground or sea. Drawn plainly it equals a hard-light blend, at no extra cost."""
import io
import json
import math
import os
import subprocess

import numpy as np
import shapefile
from PIL import Image, ImageDraw
from shapely.geometry import shape, LineString, MultiLineString
from shapely.ops import linemerge

SHP, OUT = 'raw/boriken/shp/', 'boriken/'
W, E, N, S = -67.98, -65.18, 18.56, 17.84          # with Mona, Desecheo, Vieques and Culebra
KX, Q = math.cos(math.radians(18.2)), 20000
px = lambda lon, lat: (round((lon - W) * KX * Q), round((N - lat) * Q))


def ring(c):
    out, last = [], (0, 0)
    for p in c:
        q = px(*p[:2])
        if out and q == last:
            continue
        out += [q[0] - last[0], q[1] - last[1]]
        last = q
    return out


def read(f, keep=lambda r: True):
    r = shapefile.Reader(f'{SHP}{f}.zip', encoding='utf-8')
    for i, rec in enumerate(r.records()):              # shapes only for the records we keep: the county file covers the whole US
        if keep(rec):
            yield rec, shape(r.shape(i).__geo_interface__)


def polys(g):
    return [ring(r.coords) for p in getattr(g, 'geoms', [g]) for r in [p.exterior, *p.interiors]]


def relief(land, z=10):
    n, T = 2 ** z, 256
    fx = lambda lon: (lon + 180) / 360 * n
    fy = lambda lat: (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n
    x0, x1, y0, y1 = int(fx(W)), int(fx(E)), int(fy(N)), int(fy(S))
    os.makedirs('raw/boriken/dem', exist_ok=True)
    A = np.zeros(((y1 - y0 + 1) * T, (x1 - x0 + 1) * T))
    for x in range(x0, x1 + 1):
        for y in range(y0, y1 + 1):
            f = f'raw/boriken/dem/{z}-{x}-{y}.png'
            if not os.path.exists(f):
                subprocess.run(['curl', '-sf', '--max-time', '30', f'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{x}/{y}.png', '-o', f], check=True)
            p = np.asarray(Image.open(f).convert('RGB')).astype(float)
            A[(y - y0) * T:(y - y0 + 1) * T, (x - x0) * T:(x - x0 + 1) * T] = p[..., 0] * 256 + p[..., 1] + p[..., 2] / 256 - 32768
    m = 40075016.7 * math.cos(math.radians(18.2)) / (n * T)      # metres per pixel
    gy, gx = np.gradient(np.maximum(A, 0) * 1.6, m)
    sl, asp = np.arctan(np.hypot(gx, gy)), np.arctan2(-gx, gy)
    sh = np.zeros_like(A)
    for az, w in ((315, .6), (270, .2), (0, .2)):                # light from the north-west, softened from two sides
        a = math.radians(az)
        sh += w * (math.sin(math.radians(45)) * np.cos(sl) + math.cos(math.radians(45)) * np.sin(sl) * np.cos(a - asp))
    img = Image.fromarray((np.clip(.5 + (sh - math.sin(math.radians(45))) * .95, 0, 1) * 255).astype('uint8'))
    H, wd = round((N - S) * 1100), round((E - W) * KX * 1100)     # 1100 px per degree of latitude
    c = [(fx(W) - x0) * T, (fy(N) - y0) * T, (fx(E) - x0) * T, (fy(S) - y0) * T]
    os.makedirs(OUT + 'img', exist_ok=True)
    v = np.asarray(img.crop([round(v) for v in c]).resize((wd, H), Image.LANCZOS)).astype(float) / 255
    mask = Image.new('L', (wd, H))
    dr = ImageDraw.Draw(mask)
    for g in land:
        for p in getattr(g, 'geoms', [g]):
            dr.polygon([((x - W) / (E - W) * wd, (N - y) / (N - S) * H) for x, y in p.exterior.coords], fill=255)
    alpha = np.abs(2 * v - 1) * .8 * np.asarray(mask)
    grey = np.where(v > .5, 255, 0).astype('uint8')
    Image.fromarray(np.dstack([grey, grey, grey, alpha.astype('uint8')])).save(OUT + 'img/relief.webp', quality=5, alpha_quality=40, method=6)
    return wd, H


if __name__ == '__main__':
    d = {'q': Q, 'kx': KX, 'w': W, 'n': N, 'size': px(E, S), 'mun': {}, 'senate': {}, 'house': {}, 'roads': []}
    for r, g in read('cb_2024_us_county_500k', lambda r: r['STATEFP'] == '72'):
        big = max(getattr(g, 'geoms', [g]), key=lambda p: p.area)
        d['mun'][r['NAME']] = {'c': px(*big.representative_point().coords[0]), 'id': r['GEOID'], 'r': polys(g)}
    for k, f in (('senate', 'cb_2024_72_sldu_500k'), ('house', 'cb_2024_72_sldl_500k')):
        for r, g in read(f):
            big = max(getattr(g, 'geoms', [g]), key=lambda p: p.area)
            d[k][str(int(r['NAME']))] = {'c': px(*big.representative_point().coords[0]), 'r': polys(g)}
    G = {r['NAME']: g for r, g in read('cb_2024_us_county_500k', lambda r: r['STATEFP'] == '72')}
    for k, f in (('senate', 'cb_2024_72_sldu_500k'), ('house', 'cb_2024_72_sldl_500k')):      # districts that hold at least 1% of a municipality's land
        for r, g in read(f):
            for n, m in G.items():
                if g.intersection(m).area > .01 * m.area:
                    d['mun'][n].setdefault(k, []).append(int(r['NAME']))
    for v in d['mun'].values():
        v['senate'].sort(), v['house'].sort()
    for cls, tol in (('S1100', .0004), ('S1200', .0007)):
        ls = [g for r, g in read('tl_2024_72_prisecroads', lambda r: r['MTFCC'] == cls)]
        m = linemerge(MultiLineString([l for g in ls for l in getattr(g, 'geoms', [g])]))
        d['roads'].append([ring(l.simplify(tol).coords) for l in getattr(m, 'geoms', [m]) if l.length > .004])
    d['mun'] = dict(sorted(d['mun'].items()))
    d['relief'] = relief([g for _, g in read('cb_2024_us_county_500k', lambda r: r['STATEFP'] == '72')])
    os.makedirs(OUT + 'data', exist_ok=True)
    json.dump(d, open(OUT + 'data/map.json', 'w'), ensure_ascii=False, separators=(',', ':'))
    print(len(d['mun']), len(d['senate']), len(d['house']), [len(x) for x in d['roads']], d['size'], d['relief'], os.path.getsize(OUT + 'data/map.json') // 1024, 'KB', os.path.getsize(OUT + 'img/relief.webp') // 1024, 'KB')
