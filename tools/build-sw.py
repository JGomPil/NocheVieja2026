#!/usr/bin/env python3
"""Regenera sw.js con la lista de archivos y el resumen de cada uno.

Hay que ejecutarlo cada vez que cambie algo de la web, antes de publicar:

    python3 tools/build-sw.py

Antes la caché se llamaba como el resumen de TODO el contenido, así que
cambiar una sola foto le cambiaba el nombre, se tiraba entera y había que
volver a bajarse los 2,6 MB. Ahora la caché tiene un nombre fijo y dentro
guarda qué resumen tiene cada archivo: al publicar solo se vuelve a bajar
lo que de verdad ha cambiado.
"""
import hashlib, pathlib, json

RAIZ = pathlib.Path(__file__).resolve().parent.parent

# El esqueleto: lo imprescindible para que la web se vea aunque no haya red.
ESQUELETO = ["./", "index.html", "app.css", "manifest.webmanifest",
             "icon-192.png", "icon-512.png", "icon-maskable.png", "apple-touch-icon.png"]
ESQUELETO += sorted(f"fonts/{p.name}" for p in (RAIZ / "fonts").glob("*.woff2"))

# De cada foto guardamos un solo tamaño, el mediano: sin conexión vale, y
# bajarse los tres sería casi 5 MB. Si falta el que pide el navegador, el
# service worker sirve el que tenga.
FOTOS = sorted(f"img/w900/{p.name}" for p in (RAIZ / "img" / "w900").glob("*.webp"))

TODO = ESQUELETO[1:] + FOTOS

def resumen(rel):
    f = RAIZ / rel
    return hashlib.sha256(f.read_bytes()).hexdigest()[:12] if f.exists() else ""

HASHES = {rel: resumen(rel) for rel in TODO}
HASHES["./"] = HASHES.get("index.html", "")

VERSION = "nv26-" + hashlib.sha256(
    json.dumps(HASHES, sort_keys=True).encode()).hexdigest()[:10]

sw = f'''/* Service worker de la web de Nochevieja.
   Generado por tools/build-sw.py — no editar a mano. */
const VERSION   = "{VERSION}";
const CACHE     = "nv26";
const ESQUELETO = {json.dumps(ESQUELETO, ensure_ascii=False, indent=2)};
const FOTOS     = {json.dumps(FOTOS, ensure_ascii=False, indent=2)};
const RESUMEN   = {json.dumps(HASHES, ensure_ascii=False, indent=2)};

''' + r'''
const MANIFIESTO = "__resumenes";

async function leerManifiesto(c) {
  try {
    const r = await c.match(MANIFIESTO);
    return r ? await r.json() : {};
  } catch (e) { return {}; }
}

async function escribirManifiesto(c, m) {
  await c.put(MANIFIESTO, new Response(JSON.stringify(m),
    { headers: { "content-type": "application/json" } }));
}

/* Se baja solo lo que ha cambiado desde la última vez. Devuelve cuántos
   archivos tenían ya una copia guardada distinta: los que se bajan por
   primera vez no cuentan, porque ahí no hay nada viejo que corregir. */
async function sincronizar(lista) {
  const c = await caches.open(CACHE);
  const m = await leerManifiesto(c);
  let reemplazos = 0;
  for (const url of lista) {
    if (m[url] === RESUMEN[url] && await c.match(url)) continue;
    const teniaOtra = (url in m) && m[url] !== RESUMEN[url];
    try {
      const r = await fetch(url, { cache: "no-cache" });
      if (!r.ok) continue;
      await c.put(url, r.clone());
      m[url] = RESUMEN[url];
      if (teniaOtra) reemplazos++;
    } catch (e) { /* ya se bajará en otra visita */ }
  }
  await escribirManifiesto(c, m);
  return reemplazos;
}

/* Lo que ya no está en la web se va de la caché. */
async function limpiar() {
  const c = await caches.open(CACHE);
  const m = await leerManifiesto(c);
  const lista = ESQUELETO.concat(FOTOS);
  const validas = new Set(lista.map(u => new URL(u, self.location).href));
  validas.add(new URL(MANIFIESTO, self.location).href);
  for (const req of await c.keys()) {
    if (!validas.has(req.url)) await c.delete(req);
  }
  const limpio = {};
  for (const u of lista) if (u in m) limpio[u] = m[u];
  await escribirManifiesto(c, limpio);
}

self.addEventListener("install", e => {
  e.waitUntil(sincronizar(ESQUELETO).then(() => self.skipWaiting()));
});

self.addEventListener("activate", e => {
  e.waitUntil((async () => {
    /* Las cachés de las versiones viejas, que llevaban el nombre del
       resumen, ya no sirven: fuera. La de ahora se llama siempre igual. */
    for (const n of await caches.keys()) {
      if (n !== CACHE) await caches.delete(n);
    }
    await limpiar();
    await self.clients.claim();
    await avisarSiCambianFotos();
  })());
});

self.addEventListener("message", e => {
  if (e.data === "guardar-fotos") avisarSiCambianFotos();
});

/* Las fotos se sirven primero de la copia guardada, así que al renumerar
   los platos la página se pintaba con la foto del número anterior y solo
   se arreglaba en la visita siguiente. Si al sincronizar vemos que alguna
   ha cambiado, se lo decimos a la página para que se refresque sola. */
async function avisarSiCambianFotos() {
  const cambios = await sincronizar(FOTOS);
  if (!cambios) return;
  for (const cl of await self.clients.matchAll()) cl.postMessage("fotos-nuevas");
}

/* Si piden un tamaño de foto que no tenemos guardado, vale otro de la
   misma foto: sin conexión es mejor verla un poco más grande o más
   pequeña que no verla. */
async function fotoDeRepuesto(c, url) {
  const n = url.pathname.split("/").pop();
  if (!n.endsWith(".webp")) return null;
  for (const p of ["img/w900/", "img/", "img/w480/"]) {
    const r = await c.match(p + n);
    if (r) return r;
  }
  return null;
}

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
        /* Con `no-cache` se pregunta siempre al servidor. Sin esto la
           caché normal del navegador podía devolver un index.html de hace
           un rato, y entonces se veía la carta vieja aunque la nueva ya
           estuviera publicada. Pedimos por URL y no con `req` porque una
           petición de navegación no se puede reenviar con opciones. */
        const r = await fetch(req.url, { cache: "no-cache" });
        const c = await caches.open(CACHE);
        c.put(esPagina ? "index.html" : req, r.clone());
        return r;
      } catch (err) {
        const c = await caches.open(CACHE);
        if (esEstilos) return (await c.match("app.css")) || Response.error();
        return (await c.match("index.html")) || (await c.match("./")) || Response.error();
      }
    })());
    return;
  }

  /* Todo lo demás: primero lo guardado, y de paso lo refrescamos por detrás. */
  e.respondWith((async () => {
    const c = await caches.open(CACHE);
    const guardado = await c.match(req);
    if (guardado) {
      fetch(req).then(r => { if (r.ok) c.put(req, r.clone()); }).catch(() => {});
      return guardado;
    }
    try {
      const r = await fetch(req);
      if (r.ok) c.put(req, r.clone());
      return r;
    } catch (err) {
      return (await fotoDeRepuesto(c, url)) || Response.error();
    }
  })());
});
'''

(RAIZ / "sw.js").write_text(sw, encoding="utf-8")
print("sw.js escrito · versión %s · %d del esqueleto + %d fotos (un tamaño)"
      % (VERSION, len(ESQUELETO), len(FOTOS)))
