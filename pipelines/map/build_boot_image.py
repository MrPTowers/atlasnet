"""Boot image and polar caps (site/img/earth-gray.jpg): the whole world, equirectangular, 4096x2048, greyscale.

Usage: python build_boot_image.py <GRAY_HR_SR_W.tif> <site dir>
Source: Natural Earth II/Gray Earth "GRAY_HR_SR_W" (public domain). Same water mask and land toning as build_tiles.py,
so the boot globe and the tiles match.
"""
import sys

import numpy as np
from PIL import Image, ImageFilter

Image.MAX_IMAGE_PIXELS = None
SRC, SITE = sys.argv[1:3]
W, H = 4096, 2048
WATER, WATER_OUT = 106, 11
a = np.asarray(Image.open(SRC).convert('L'))
water = Image.fromarray(((a == WATER) * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.MaxFilter(3))
lut = np.clip((np.arange(256, dtype=np.float32) - 168) * 1.2 + 125, 30, 235).astype(np.uint8)
t = lut[a]
t[np.asarray(water) > 0] = WATER_OUT
Image.fromarray(t).resize((W, H), Image.LANCZOS).save(f'{SITE}/img/earth-gray.jpg', quality=84, optimize=True, progressive=True)
print('wrote', f'{SITE}/img/earth-gray.jpg')
