#!/usr/bin/env python3
"""Regenera sw.js con la lista de archivos y una versión sacada de su contenido.

Hay que ejecutarlo cada vez que cambie algo de la web, antes de publicar:

    python3 tools/build-sw.py

Así los navegadores que ya tengan la web guardada se enteran de que hay
una versión nueva y la recogen.
"""
import hashlib, pathlib, json

RAIZ = pathlib.Path(__file__).resolve().parent.parent

# El esqueleto: lo imprescindible para que la web se vea aunque no haya red.
ESQUELETO = ["./", "index.html", "app.css", "manifest.webmanifest",
             "icon-192.png", "icon-512.png", "icon-maskable.png", "apple-touch-icon.png"]
ESQUELETO += sorted(f"fonts/{p.name}" for p in (RAIZ / "fonts").glob("*.woff2"))

# Las fotos se guardan después, sin bloquear la instalación.
FOTOS = sorted(f"img/{p.name}" for p in (RAIZ / "img").iterdir() if p.suffix in {".webp", ".jpg", ".png"})

h = hashlib.sha256()
for rel in ESQUELETO[1:] + FOTOS:
    f = RAIZ / rel
    if f.exists():
        h.update(f.read_bytes())
VERSION = "nv26-" + h.hexdigest()[:10]

sw = f'''/* Service worker de la web de Nochevieja.
   Generado por tools/build-sw.py — no editar a mano. */
const VERSION   = "{VERSION}";
const ESQUELETO = {json.dumps(ESQUELETO, ensure_ascii=False, indent=2)};
const FOTOS     = {json.dumps(FOTOS, ensure_ascii=False, indent=2)};

''' + r'''
/* Al instalar guardamos solo lo imprescindible: es rápido. */
self.addEventListener("install", e => {
  e.waitUntil(
    caches.open(VERSION)
      .then(c => c.addAll(ESQUELETO))
      .then(() => self.skipWaiting())
  );
});

/* Al activarse, tiramos lo viejo y vamos guardando las fotos en segundo plano. */
self.addEventListener("activate", e => {
  e.waitUntil((async () => {
    const nombres = await caches.keys();
    await Promise.all(nombres.filter(n => n !== VERSION).map(n => caches.delete(n)));
    await self.clients.claim();
    guardarFotos();
  })());
});

async function guardarFotos() {
  const c = await caches.open(VERSION);
  for (const url of FOTOS) {
    try {
      if (await c.match(url)) continue;
      const r = await fetch(url, { cache: "no-cache" });
      if (r.ok) await c.put(url, r.clone());
    } catch (e) { /* ya se guardará en otra visita */ }
  }
}

self.addEventListener("message", e => {
  if (e.data === "guardar-fotos") guardarFotos();
});

self.addEventListener("fetch", e => {
  const req = e.request;
  if (req.method !== "GET") return;

  const url = new URL(req.url);
  if (url.origin !== self.location.origin) return;

  const esPagina  = req.mode === "navigate";
  const esEstilos = url.pathname.endsWith("/app.css");

  /* La página y su hoja de estilos van juntas: primero la red, y la copia
     guardada solo si no hay. Tienen que seguir la misma regla. Cuando la
     página venía de la red y la hoja de la copia vieja, se veía la página
     nueva con los estilos de la publicación anterior: sin pestañas, con los
     encabezados de imprimir a la vista y la rejilla descolocada. Duraba
     hasta el siguiente refresco, que es justo lo que lo disimulaba. */
  if (esPagina || esEstilos) {
    e.respondWith((async () => {
      try {
        const r = await fetch(req);
        const c = await caches.open(VERSION);
        c.put(esPagina ? "index.html" : req, r.clone());
        return r;
      } catch (err) {
        const c = await caches.open(VERSION);
        if (esEstilos) return (await c.match("app.css")) || Response.error();
        return (await c.match("index.html")) || (await c.match("./")) || Response.error();
      }
    })());
    return;
  }

  /* Todo lo demás: primero lo guardado, y de paso lo refrescamos por detrás. */
  e.respondWith((async () => {
    const c = await caches.open(VERSION);
    const guardado = await c.match(req);
    const red = fetch(req).then(r => {
      if (r.ok) c.put(req, r.clone());
      return r;
    }).catch(() => null);
    return guardado || (await red) || Response.error();
  })());
});
'''

(RAIZ / "sw.js").write_text(sw, encoding="utf-8")
print(f"sw.js escrito · versión {VERSION} · {len(ESQUELETO)} del esqueleto + {len(FOTOS)} fotos")
