/* Service worker de la web de Nochevieja.
   Generado por tools/build-sw.py — no editar a mano. */
const VERSION   = "nv26-b6ec6e4243";
const CACHE     = "nv26";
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
  "img/w900/01.webp",
  "img/w900/02.webp",
  "img/w900/03.webp",
  "img/w900/04.webp",
  "img/w900/05.webp",
  "img/w900/06.webp",
  "img/w900/07.webp",
  "img/w900/08.webp",
  "img/w900/09.webp",
  "img/w900/10.webp",
  "img/w900/11.webp",
  "img/w900/12.webp",
  "img/w900/13.webp",
  "img/w900/14.webp",
  "img/w900/15.webp",
  "img/w900/16.webp",
  "img/w900/17.webp",
  "img/w900/alt-04.webp",
  "img/w900/alt-05.webp",
  "img/w900/alt-07.webp",
  "img/w900/alt-08.webp",
  "img/w900/alt-12.webp",
  "img/w900/alt-14.webp",
  "img/w900/postre.webp"
];
const RESUMEN   = {
  "index.html": "ec6b3e455ead",
  "app.css": "377de8652c8d",
  "manifest.webmanifest": "63379c9c0a0d",
  "icon-192.png": "f79211ea1bef",
  "icon-512.png": "1adb0f40ea11",
  "icon-maskable.png": "71def5ec8228",
  "apple-touch-icon.png": "b3b268ec5700",
  "fonts/dm-sans-italic.woff2": "06596e93170b",
  "fonts/dm-sans.woff2": "aa530716b0d3",
  "fonts/playfair-display-italic.woff2": "c68530044e7c",
  "fonts/playfair-display.woff2": "5d91eb5d522a",
  "img/w900/01.webp": "4c9f18973b60",
  "img/w900/02.webp": "d5dd70ba1e60",
  "img/w900/03.webp": "51eb163fb49f",
  "img/w900/04.webp": "b6eff916b5b4",
  "img/w900/05.webp": "d51dd2bfc378",
  "img/w900/06.webp": "e08e5aa70f58",
  "img/w900/07.webp": "ec7316b8709e",
  "img/w900/08.webp": "f74ae32c8ff9",
  "img/w900/09.webp": "3b986a40dc7f",
  "img/w900/10.webp": "cef89882d4fc",
  "img/w900/11.webp": "7903d40dddc7",
  "img/w900/12.webp": "6b5487a3baf3",
  "img/w900/13.webp": "4590c2209389",
  "img/w900/14.webp": "fa58addea340",
  "img/w900/15.webp": "2a3135420554",
  "img/w900/16.webp": "67a6ddc89dfd",
  "img/w900/17.webp": "c04e56b1ae4c",
  "img/w900/alt-04.webp": "c2af0f8e85bf",
  "img/w900/alt-05.webp": "0c4c4d7b0d9d",
  "img/w900/alt-07.webp": "2eff3c7b1c56",
  "img/w900/alt-08.webp": "cfd1acf1a420",
  "img/w900/alt-12.webp": "64e4b658bac5",
  "img/w900/alt-14.webp": "c5b79da9d87d",
  "img/w900/postre.webp": "e40bde0f93c2",
  "./": "ec6b3e455ead"
};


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
