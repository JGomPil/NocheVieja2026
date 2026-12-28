#!/usr/bin/env python3
"""Redibuja og.jpg, la tarjeta que se ve al compartir el enlace.

Usa las tipografías de la web (fonts/*.woff2), que descomprime al vuelo con
fontTools, así que la tarjeta sale con la misma letra que la página.
Hay que ejecutarlo desde la raíz del repositorio.
"""
import io, os, random, sys
sys.path.insert(0, os.path.expanduser(
    '~/Library/Python/3.14/lib/python/site-packages'))
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np

W, H = 1200, 630
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(RAIZ)

FECHA   = "31 · 12 · 2026"
KICKER  = "UNA NOCHE ESPECIAL"
LINEA1  = "Una velada"
LINEA2  = "para compartir"
PIE     = "15 aperitivos  ·  un postre  ·  las doce uvas  ·  en casa, juntos"
TIRA    = ["img/01.webp", "img/11.webp", "img/postre.webp",
           "img/13.webp", "img/09.webp"]

def fuente(nombre, tam):
    """Carga una de las woff2 de la web como fuente de PIL."""
    f = TTFont('fonts/%s.woff2' % nombre)
    f.flavor = None
    buf = io.BytesIO()
    f.save(buf)
    buf.seek(0)
    return ImageFont.truetype(buf, tam)

# ---------- Fondo ----------
yy, xx = np.mgrid[0:H, 0:W].astype(float)
base = np.zeros((H, W, 3))
t = np.clip(0.55 * xx / W + 0.45 * yy / H, 0, 1)
for c, (c0, c1) in enumerate(zip((21, 39, 31), (13, 24, 19))):
    base[:, :, c] = c0 + (c1 - c0) * t
# Luz tibia arriba a la derecha, como en la web.
d = np.hypot((xx - W * 0.80) / (W * 0.85), (yy - H * 0.05) / (H * 0.95))
base += (np.clip(1 - d, 0, 1) ** 1.9)[:, :, None] * np.array([46, 44, 16])
d2 = np.hypot((xx - W * 0.18) / (W * 0.70), (yy - H * 0.95) / (H * 0.80))
base += (np.clip(1 - d2, 0, 1) ** 2.4)[:, :, None] * np.array([18, 26, 20])
img = Image.fromarray(np.clip(base, 0, 255).astype('uint8'), 'RGB').convert('RGBA')

# Polvo de estrellas.
estrellas = Image.new('RGBA', (W, H), (0, 0, 0, 0))
de = ImageDraw.Draw(estrellas)
rnd = random.Random(20261231)
for _ in range(120):
    x, y = rnd.uniform(0, W), rnd.uniform(0, H * 0.78)
    r = rnd.uniform(1.2, 3.4)
    a = int(rnd.uniform(28, 120))
    de.ellipse([x - r, y - r, x + r, y + r], fill=(226, 232, 222, a))
img.alpha_composite(estrellas)

# ---------- La tira de fotos ----------
TIRA_Y, TIRA_H = H - 158, 158
ancho = W // len(TIRA)
for i, ruta in enumerate(TIRA):
    foto = Image.open(ruta).convert('RGB')
    # Recorte centrado a la proporción de la celda.
    objetivo = ancho / TIRA_H
    if foto.width / foto.height > objetivo:
        nw = int(foto.height * objetivo)
        foto = foto.crop(((foto.width - nw) // 2, 0, (foto.width + nw) // 2, foto.height))
    else:
        nh = int(foto.width / objetivo)
        foto = foto.crop((0, (foto.height - nh) // 2, foto.width, (foto.height + nh) // 2))
    x0 = i * ancho
    w = ancho if i < len(TIRA) - 1 else W - x0
    img.paste(foto.resize((w, TIRA_H), Image.LANCZOS).convert('RGBA'), (x0, TIRA_Y))

# Las fotos se funden hacia arriba con el fondo.
velo = Image.new('L', (W, H), 0)
dv = ImageDraw.Draw(velo)
for k in range(TIRA_H):
    y = TIRA_Y + k
    p = k / TIRA_H
    dv.line([(0, y), (W, y)], fill=int(255 * max(0.0, 1 - p * 2.3) + 110 * min(1, p * 2.3)))
oscuro = Image.new('RGBA', (W, H), (16, 29, 23, 255))
img = Image.composite(oscuro, img, velo.filter(ImageFilter.GaussianBlur(1.5)))

# ---------- Textos ----------
d = ImageDraw.Draw(img)

def centrado(texto, fnt, y, color, espaciado=0):
    """Dibuja centrado; con `espaciado` separa las letras a mano,
       porque PIL no sabe de letter-spacing."""
    if espaciado:
        anchos = [d.textlength(ch, font=fnt) for ch in texto]
        total = sum(anchos) + espaciado * (len(texto) - 1)
        x = (W - total) / 2
        for ch, a in zip(texto, anchos):
            d.text((x, y), ch, font=fnt, fill=color)
            x += a + espaciado
        return total
    a = d.textlength(texto, font=fnt)
    d.text(((W - a) / 2, y), texto, font=fnt, fill=color)
    return a

f_kick  = fuente('dm-sans', 19)
f_tit   = fuente('playfair-display', 92)
f_tit_i = fuente('playfair-display-italic', 92)
f_pie   = fuente('dm-sans', 21)

cabecera = FECHA + "      /      " + KICKER
centrado(cabecera, f_kick, 78, (176, 164, 136, 255), espaciado=3.1)
d.line([(W / 2 - 160, 128), (W / 2 + 160, 128)], fill=(181, 139, 81, 255), width=2)

centrado(LINEA1,  f_tit,   160, (255, 255, 255, 255))
centrado(LINEA2,  f_tit_i, 262, (233, 214, 177, 255))
centrado(PIE,     f_pie,   392, (201, 205, 194, 255))

img.convert('RGB').save('og.jpg', 'JPEG', quality=86,
                        optimize=True, progressive=False)
print('og.jpg escrito ·', os.path.getsize('og.jpg'), 'bytes')
