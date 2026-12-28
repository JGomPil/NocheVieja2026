import sys
sys.path.insert(0, '/Users/javiergomezpilar/Library/Python/3.14/lib/python/site-packages')
from PIL import Image, ImageFilter, ImageDraw, ImageChops
import numpy as np
from collections import deque

SRC, DST = sys.argv[1], sys.argv[2]
W, H = 1200, 750

im = Image.open(SRC).convert('RGB')
a = np.asarray(im).astype(int)
h, w, _ = a.shape
mx, mn = a.max(2), a.min(2)
V = mx
S = np.where(mx > 0, (mx - mn) * 255 // np.maximum(mx, 1), 0)

def inundar(criterio, semillas=None, tope=None):
    """Relleno por inundación desde el borde (o desde unas semillas),
       opcionalmente limitado a `tope` pasos para no comerse la fruta."""
    visto = np.zeros((h, w), bool)
    q = deque()
    if semillas is None:
        for x in range(w):
            for y in (0, h - 1):
                if criterio[y, x]: visto[y, x] = True; q.append((y, x, 0))
        for y in range(h):
            for x in (0, w - 1):
                if criterio[y, x]: visto[y, x] = True; q.append((y, x, 0))
    else:
        ys, xs = np.nonzero(semillas)
        for y, x in zip(ys, xs): visto[y, x] = True; q.append((y, x, 0))
    while q:
        y, x, d = q.popleft()
        if tope is not None and d >= tope: continue
        for dy, dx in ((1,0),(-1,0),(0,1),(0,-1)):
            ny, nx = y+dy, x+dx
            if 0 <= ny < h and 0 <= nx < w and criterio[ny, nx] and not visto[ny, nx]:
                visto[ny, nx] = True; q.append((ny, nx, d+1))
    return visto

# 1ª pasada, prudente: el blanco y el grueso de la sombra.
fondo = inundar((S <= 30) & (V >= 100))
# 2ª pasada, un poco más suelta pero limitada a 45 pasos: limpia los grises
# que quedaron pegados al borde de la fruta.
fondo |= inundar((S <= 44) & (V >= 50), semillas=fondo, tope=34)

alpha = Image.fromarray(np.where(fondo, 0, 255).astype('uint8'), 'L')
alpha = alpha.filter(ImageFilter.MedianFilter(5)).filter(ImageFilter.GaussianBlur(1.5))

# Desmezclar el blanco: en el borde, cada píxel es mezcla de fruta y del
# fondo blanco del original. Despejamos la fruta en vez de erosionar, que
# se comía la escarcha de la corteza.
al = np.asarray(alpha).astype(float) / 255.0
col = np.asarray(im).astype(float)
limpio = np.where(al[:, :, None] > 0.02,
                  (col - 255.0 * (1 - al[:, :, None])) / np.maximum(al[:, :, None], 0.02),
                  col)
fruta = Image.fromarray(np.clip(limpio, 0, 255).astype('uint8'), 'RGB')
fruta.putalpha(alpha)
fruta = fruta.crop(alpha.point(lambda v: 255 if v > 24 else 0).getbbox())
print('fruta recortada:', fruta.size)

r, g, b, al = fruta.split()
fruta = Image.merge('RGBA', (r.point(lambda v: min(255, int(v * 1.05))),
                             g.point(lambda v: int(v * 0.96)), b, al))

# ---------- Fondo: tabla oscura y cálida, con luces desenfocadas ----------
yy, xx = np.mgrid[0:H, 0:W].astype(float)
HOR = H * 0.62                       # línea donde la pared pasa a ser mesa
base = np.zeros((H, W, 3))
t = np.clip(yy / HOR, 0, 1)
for c, (c0, c1) in enumerate(zip((40, 28, 20), (13, 11, 10))):
    base[:, :, c] = c0 + (c1 - c0) * t      # pared, más oscura hacia abajo
mesa = yy > HOR
tm = np.clip((yy - HOR) / (H - HOR), 0, 1)
for c, (c0, c1) in enumerate(zip((58, 40, 28), (26, 18, 13))):
    base[:, :, c] = np.where(mesa, c0 + (c1 - c0) * tm, base[:, :, c])
d = np.hypot((xx - W * 0.34) / (W * 0.62), (yy - H * 0.22) / (H * 0.80))
glow = np.clip(1 - d, 0, 1) ** 2.1
for c, k in enumerate((92, 60, 25)):
    base[:, :, c] += glow * k
fondo_im = Image.fromarray(np.clip(base, 0, 255).astype('uint8'), 'RGB')
fondo_im = fondo_im.filter(ImageFilter.GaussianBlur(22))   # todo desenfocado

luces = Image.new('RGB', (W, H), (0, 0, 0))
dl = ImageDraw.Draw(luces)
for cx, cy, rr, col in [
    (176, 92, 52, (146, 100, 42)), (312, 168, 33, (116, 78, 32)),
    (92, 236, 38, (100, 66, 26)), (1050, 116, 58, (134, 90, 38)),
    (1146, 258, 35, (100, 66, 26)), (930, 54, 29, (114, 76, 30)),
    (1092, 430, 42, (78, 52, 22)), (58, 452, 29, (72, 48, 20)),
]:
    dl.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=col)
fondo_im = ImageChops.add(fondo_im, luces.filter(ImageFilter.GaussianBlur(25)))

# ---------- La fruta, con sombra de contacto ----------
alto = int(H * 0.76)
fruta = fruta.resize((int(fruta.width * alto / fruta.height), alto), Image.LANCZOS)
# La luz del plato viene de arriba: apagamos la fruta hacia la base, que
# es donde la escarcha es casi blanca y delataba el recorte.
fa = np.asarray(fruta).astype(float)
hy = np.linspace(0, 1, fruta.height)[:, None]
caida = np.clip(1.06 - 0.97 * np.clip((hy - 0.16) / 0.84, 0, 1) ** 1.20, 0.09, 1.06)
hx = np.linspace(-1, 1, fruta.width)[None, :]
lateral = np.clip(1.02 - 0.30 * np.abs(hx) ** 2.4, 0.70, 1.02)
fa[:, :, :3] *= (caida * lateral)[:, :, None]
fruta = Image.fromarray(np.clip(fa, 0, 255).astype('uint8'), 'RGBA')

fx = int(W * 0.44 - fruta.width / 2)
fy = H - alto - int(H * 0.10)
cx, cy = fx + fruta.width // 2, fy + alto

def elipse(rx, ry, oy, val, desenf):
    m = Image.new('L', (W, H), 0)
    ImageDraw.Draw(m).ellipse([cx - rx, cy + oy - ry, cx + rx, cy + oy + ry], fill=val)
    return m.filter(ImageFilter.GaussianBlur(desenf))

negro = Image.new('RGB', (W, H), (6, 5, 5))
for rx, ry, oy, val, des in [(int(fruta.width*0.88), int(alto*0.085), 6, 125, 38),
                             (int(fruta.width*0.40), int(alto*0.030), 1, 190, 11)]:
    fondo_im = Image.composite(negro, fondo_im, elipse(rx, ry, oy, val, des))

fondo_im = fondo_im.convert('RGBA')
fondo_im.alpha_composite(fruta, (fx, fy))

# ---------- Viñeta ----------
d2 = np.hypot((xx - W * 0.44) / (W / 2), (yy - H / 2) / (H / 2))
vig = np.clip(1 - np.clip(d2 - 0.50, 0, None) ** 1.5 * 1.15, 0.40, 1)
arr = np.asarray(fondo_im.convert('RGB')).astype(float) * vig[:, :, None]
final = Image.fromarray(np.clip(arr, 0, 255).astype('uint8'), 'RGB')
final.save(DST, 'WEBP', quality=84, method=6)
final.save(DST.replace('.webp', '.png'), 'PNG')
print('guardado', DST, final.size)
