#!/usr/bin/env python3
"""Redibuja og.jpg, la tarjeta que se ve al compartir el enlace.

Se dibuja todo al doble de tamaño y se reduce al final: así los bordes de
las letras salen limpios en vez de dentados, que es lo que hacía que la
tarjeta se viera borrosa. La foto va en un panel a la derecha y siempre
reducida, nunca ampliada, que es la otra mitad de la nitidez.

Usa las tipografías de la web (fonts/*.woff2), que descomprime al vuelo con
fontTools. Hay que ejecutarlo desde la raíz del repositorio.
"""
import io, os, random, sys
sys.path.insert(0, os.path.expanduser(
    '~/Library/Python/3.14/lib/python/site-packages'))
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(RAIZ)

S = 3                      # se dibuja a 3x y se reduce: de ahí la nitidez
W, H = 1200 * S, 630 * S

FECHA   = "31 · 12 · 2026"
KICKER  = "UNA NOCHE ESPECIAL"
LINEA1  = "Una velada"
LINEA2  = "para compartir"
PIE     = "16 aperitivos  ·  un postre  ·  las doce uvas"
FOTO    = "img/01.webp"    # la del panel de la derecha
PANEL   = 0.455            # qué parte del ancho ocupa la foto

CREMA   = (246, 243, 235)
ORO     = (201, 164, 106)
ORO_CLR = (227, 200, 157)

def fuente(nombre, tam):
    f = TTFont('fonts/%s.woff2' % nombre)
    f.flavor = None
    buf = io.BytesIO(); f.save(buf); buf.seek(0)
    return ImageFont.truetype(buf, tam)

def ancho(d, txt, fnt, esp=0):
    if not esp:
        return d.textlength(txt, font=fnt)
    return sum(d.textlength(c, font=fnt) for c in txt) + esp * (len(txt) - 1)

def escribir(d, xy, txt, fnt, fill, esp=0):
    """Escribe con separación entre letras, que PIL no trae."""
    if not esp:
        d.text(xy, txt, font=fnt, fill=fill); return
    x, y = xy
    for c in txt:
        d.text((x, y), c, font=fnt, fill=fill)
        x += d.textlength(c, font=fnt) + esp

# ---------- Fondo ----------
yy, xx = np.mgrid[0:H, 0:W].astype(float)
base = np.zeros((H, W, 3))
t = np.clip(0.52 * xx / W + 0.48 * yy / H, 0, 1)
for c, (c0, c1) in enumerate(zip((24, 44, 34), (11, 21, 16))):
    base[:, :, c] = c0 + (c1 - c0) * t
# Luz tibia detrás del título, para que el texto no flote en un plano muerto.
d1 = np.hypot((xx - W * 0.16) / (W * 0.58), (yy - H * 0.30) / (H * 0.80))
base += (np.clip(1 - d1, 0, 1) ** 2.0)[:, :, None] * np.array([26, 30, 18])
img = Image.fromarray(np.clip(base, 0, 255).astype('uint8'), 'RGB').convert('RGBA')

# Polvo de estrellas, solo en la mitad del texto.
cap = Image.new('RGBA', (W, H), (0, 0, 0, 0))
de = ImageDraw.Draw(cap)
rnd = random.Random(20261231)
for _ in range(150):
    x, y = rnd.uniform(0, W * PANEL * 1.25), rnd.uniform(0, H)
    r = rnd.uniform(0.9, 2.6) * S
    de.ellipse([x - r, y - r, x + r, y + r],
               fill=(226, 232, 222, int(rnd.uniform(22, 96))))
img.alpha_composite(cap)

# ---------- El panel de la foto ----------
px0 = int(W * (1 - PANEL))
pw, ph = W - px0, H
foto = Image.open(FOTO).convert('RGB')
# Recorte que cubre el panel, tomando el centro.
esc = max(pw / foto.width, ph / foto.height)
nf = foto.resize((max(pw, int(foto.width * esc)), max(ph, int(foto.height * esc))),
                 Image.LANCZOS)
ox, oy = (nf.width - pw) // 2, (nf.height - ph) // 2
nf = nf.crop((ox, oy, ox + pw, oy + ph))

# El borde izquierdo se funde con el fondo, para que no haya un corte seco.
mascara = Image.new('L', (pw, ph), 255)
dm = ImageDraw.Draw(mascara)
fundido = int(pw * 0.26)
for i in range(fundido):
    dm.line([(i, 0), (i, ph)], fill=int(255 * (i / fundido) ** 1.5))
img.paste(nf, (px0, 0), mascara)

# Un poco de sombra en la base de la foto, que asiente la composición.
sombra = Image.new('RGBA', (W, H), (0, 0, 0, 0))
ds = ImageDraw.Draw(sombra)
for i in range(int(H * 0.30)):
    y = H - 1 - i
    ds.line([(px0, y), (W, y)], fill=(9, 17, 13, int(118 * (1 - i / (H * 0.30)) ** 1.6)))
img.alpha_composite(sombra)

# ---------- El texto ----------
d = ImageDraw.Draw(img)
izq = int(W * 0.068)
col = px0 + int(fundido * 0.30) - izq - int(W * 0.045)  # ancho util del texto

f_kick = fuente('dm-sans', 17 * S)
esp_k  = 4.4 * S
k = FECHA + "   /   " + KICKER
y = int(H * 0.205)
escribir(d, (izq, y), k, f_kick, ORO, esp_k)
y += int(30 * S)
d.rectangle([izq, y, izq + 78 * S, y + 2 * S], fill=ORO)
y += int(34 * S)

# El título se encoge hasta caber en su columna: así nunca se sale.
tam = 86 * S
while tam > 40 * S:
    f1 = fuente('playfair-display', tam)
    f2 = fuente('playfair-display-italic', tam)
    if max(ancho(d, LINEA1, f1), ancho(d, LINEA2, f2)) <= col:
        break
    tam -= 2 * S
d.text((izq, y), LINEA1, font=f1, fill=CREMA)
y += int(tam * 1.07)
d.text((izq, y), LINEA2, font=f2, fill=ORO_CLR)
y += int(tam * 1.46)

f_pie = fuente('dm-sans', 19 * S)
d.text((izq, y), PIE, font=f_pie, fill=(214, 221, 210))

# ---------- Reducir y afilar ----------
final = img.convert('RGB').resize((1200, 630), Image.LANCZOS)
final = final.filter(ImageFilter.UnsharpMask(radius=0.9, percent=52, threshold=2))
final.save('og.jpg', 'JPEG', quality=93, optimize=True, progressive=False,
           subsampling=0)
print('og.jpg escrito · %d bytes · dibujado a %dx y reducido'
      % (os.path.getsize('og.jpg'), S))
