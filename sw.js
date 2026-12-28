/* Service worker de la web de Nochevieja.
   Generado por tools/build-sw.py — no editar a mano. */
const VERSION   = "nv26-b031e4c835";
const ESQUELETO = [
  "./",
  "index.html",
  "app.css",
  "manifest.webmanifest",
  "icon-192.png",
  "icon-512.png",
  "icon-maskable.png",
  "apple-touch-icon.png",
  "fonts/dm-sans-italic.woff2",
  "fonts/dm-sans.woff2",
  "fonts/playfair-display-italic.woff2",
  "fonts/playfair-display.woff2"
];
const FOTOS     = [
  "img/01.webp",
  "img/02.webp",
  "img/03.webp",
  "img/04.webp",
  "img/05.webp",
  "img/06.webp",
  "img/07.webp",
  "img/08.webp",
  "img/09.webp",
  "img/10.webp",
  "img/11.webp",
  "img/12.webp",
  "img/13.webp",
  "img/14.webp",
  "img/15.webp",
  "img/16.webp",
  "img/alt-04.webp",
  "img/alt-05.webp",
  "img/alt-07.webp",
  "img/alt-08.webp",
  "img/alt-10.webp",
  "img/alt-12.webp",
  "img/postre.webp"
];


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

  /* La página: primero la red, para que las novedades lleguen enseguida;
     si no hay red, la copia guardada. */
  if (req.mode === "navigate") {
    e.respondWith((async () => {
      try {
        const r = await fetch(req);
        const c = await caches.open(VERSION);
        c.put("index.html", r.clone());
        return r;
      } catch (err) {
        const c = await caches.open(VERSION);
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
