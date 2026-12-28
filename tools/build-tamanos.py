#!/usr/bin/env python3
"""Genera las versiones pequeñas de cada foto, para que un móvil no se baje
una de 1200 px en un hueco de 390.

    tools/build-tamanos.py

Deja img/w480/NN.webp y img/w900/NN.webp junto a las de 1200. Se puede
ejecutar las veces que haga falta: solo rehace las que faltan o las que son
más viejas que su original.
"""
import os, sys, glob
sys.path.insert(0, os.path.expanduser(
    '~/Library/Python/3.14/lib/python/site-packages'))
from PIL import Image, ImageFilter

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IMG = os.path.join(RAIZ, 'img')
ANCHOS = (480, 900)

hechas = saltadas = 0
for origen in sorted(glob.glob(os.path.join(IMG, '*.webp'))):
    nombre = os.path.basename(origen)
    for w in ANCHOS:
        carpeta = os.path.join(IMG, 'w%d' % w)
        os.makedirs(carpeta, exist_ok=True)
        destino = os.path.join(carpeta, nombre)
        if (os.path.exists(destino)
                and os.path.getmtime(destino) >= os.path.getmtime(origen)):
            saltadas += 1
            continue
        im = Image.open(origen).convert('RGB')
        h = round(im.height * w / im.width)
        im = im.resize((w, h), Image.LANCZOS)
        # Al encoger se pierde definición: un toque de máscara la devuelve.
        im = im.filter(ImageFilter.UnsharpMask(radius=.8, percent=42, threshold=3))
        im.save(destino, 'WEBP', quality=80, method=6)
        hechas += 1

def peso(patron):
    return sum(os.path.getsize(f) for f in glob.glob(patron))

print('%d generadas, %d ya estaban' % (hechas, saltadas))
for w in ANCHOS:
    print('  w%-5d %6.2f MB' % (w, peso(os.path.join(IMG, 'w%d' % w, '*.webp')) / 1e6))
print('  w1200  %6.2f MB' % (peso(os.path.join(IMG, '*.webp')) / 1e6))
