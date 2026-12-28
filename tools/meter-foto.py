#!/usr/bin/env python3
"""Mete una foto en img/ recortada a 16:10 y en WebP.

    tools/meter-foto.py <origen> <destino dentro de img/>
    tools/meter-foto.py ~/Downloads/foto.jpeg 08.webp
"""
import os, sys
sys.path.insert(0, os.path.expanduser(
    '~/Library/Python/3.14/lib/python/site-packages'))
from PIL import Image, ImageFilter

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
origen, destino = sys.argv[1], os.path.join(RAIZ, 'img', sys.argv[2])

im = Image.open(os.path.expanduser(origen)).convert('RGB')
w, h = im.size
if w / h > 1.6:                       # recorte centrado a 16:10
    nw = int(h * 1.6); im = im.crop(((w - nw)//2, 0, (w + nw)//2, h))
else:
    nh = int(w / 1.6); im = im.crop((0, (h - nh)//2, w, (h + nh)//2))
im = im.resize((1200, 750), Image.LANCZOS)
im = im.filter(ImageFilter.UnsharpMask(radius=1.4, percent=38, threshold=3))
im.save(destino, 'WEBP', quality=84, method=6)
print('%s · %d bytes · acuérdate de tools/build-sw.py'
      % (destino, os.path.getsize(destino)))
