# Nochevieja 2026 · Una velada para compartir

Carta web de la cena de Nochevieja: 16 aperitivos con nombres de estrella
Michelin, un menú alternativo sin carne ni pescado, el postre, cuenta atrás
para el brindis, modo campanadas para las doce uvas y versión imprimible.

**Los ingredientes no se publican.** La web la ven los invitados y la gracia es
que no sepan qué lleva cada plato: al pulsar una tarjeta se abre la foto en
grande con el nombre, y nada más. Las listas están en `INGREDIENTES.md`, que
está en `.gitignore` y no sale de este ordenador.

**Ver la web:** https://jgompil.github.io/NocheVieja2026/

Funciona sin conexión: en la primera visita se guarda entera en el navegador,
así que sirve igual en el súper sin cobertura o con la red saturada a las doce.
Desde el móvil se puede añadir a la pantalla de inicio y se abre como una app.

## Estructura

| Archivo | Qué es |
|---|---|
| `index.html` | La web entera: marcado, datos de los platos y toda la lógica. |
| `app.css` | Todos los estilos: tipografías propias, Tailwind compilado y CSS a mano. |
| `fonts/` | Playfair Display y DM Sans en local. La web no llama a Google Fonts. |
| `img/01.webp … 15.webp` | Una foto por plato, numeradas igual que la carta. |
| `img/postre.webp` | La foto del postre. |
| `img/alt-04.webp` | Fotos propias del menú alternativo, cuando no vale la del plato original. |
| `sw.js` | Service worker: guarda la web para que funcione sin conexión. |
| `manifest.webmanifest`, `icon-*.png` | Para añadirla a la pantalla de inicio. |
| `og.jpg` | La tarjeta que se ve al compartir el enlace por WhatsApp. |
| `INGREDIENTES.md` | Los ingredientes de cada plato. **No se publica** (`.gitignore`). |
| `tools/build-og.py` | Redibuja `og.jpg` con las tipografías de la web. |
| `tools/build-sw.py` | Regenera `sw.js`. **Hay que ejecutarlo antes de publicar.** |

## Antes de publicar un cambio

```bash
python3 tools/build-sw.py
```

Eso actualiza la versión del service worker. Si se olvida, los móviles que ya
tengan la web guardada pueden seguir viendo la versión vieja.

## Añadir o cambiar la foto de un plato

La foto va en `img/` con el número del plato y en formato WebP
(`img/09.webp`, por ejemplo), recortada a 16:10. Para convertir un JPEG:

```bash
python3 -c "from PIL import Image; Image.open('foto.jpg').convert('RGB').save('img/09.webp','WEBP',quality=82,method=6)"
```

Si el archivo no existe, la tarjeta muestra una portada elegante con el número y
el nombre del plato, así que nunca se ve rota. Después, `build-sw.py`.

## Editar el menú

Los 16 platos están en el array `DISHES`, dentro del `<script>` al final de
`index.html`: título, subtítulo y categoría. El postre va aparte,
en la constante `POSTRE` justo debajo, porque tiene su propia sección y no se
cuenta entre los quince.

El menú alternativo está en el array `MENU_ALT`, debajo del postre, y tiene su
propia sección. Cada plato lleva dos campos de más: `badge`, el número que se
pinta en la esquina (el del aperitivo del que sale, para poder emparejarlos), y
`enLugarDe`, la línea que explica qué sustituye. Un plato con `igual: true` no
lleva `enLugarDe` y muestra «Igual que en el menú». Las fotos se reaprovechan
del plato original cuando se ve lo mismo; cuando no, basta con dejar
`image: ""` y sale la portada de la casa.

## Tocar los estilos

`app.css` lleva tres partes seguidas: las declaraciones `@font-face`, el Tailwind
compilado y, al final, el CSS escrito a mano (bajo `===== Estilos propios =====`).
Para los retoques normales se edita esa última parte y ya está.

Solo hace falta recompilar Tailwind si se usa **una clase de Tailwind nueva** que
no estuviera ya en la página:

```bash
# desde la raíz del repositorio
npx tailwindcss@3 -c tools/tailwind.config.js -i tools/in.css -o /tmp/out.css --minify
```

…y se pega el resultado en su sitio dentro de `app.css`.

## La vista previa de WhatsApp

La imagen que sale al pegar el enlace es `og.jpg` (1200x630), y se redibuja con
`python3 tools/build-og.py`. Dos cosas que tienen que cumplirse o no se ve nada:

- **`og:image` tiene que ser una URL absoluta**, no `og.jpg` a secas. Si algún
  día cambia el dominio hay que tocarla en `index.html`, junto con `og:url` y
  `twitter:image`.
- **JPEG en línea de base, no progresivo.** El rastreador de WhatsApp se atraganta
  con los progresivos. Para comprobarlo: `file og.jpg` debe decir `baseline`.

WhatsApp guarda la vista previa en caché un buen rato. Para forzar una nueva al
probar, basta con añadir algo al enlace: `...NocheVieja2026/?v=2`.

## Modo campanadas

El botón de la sección de las uvas abre una pantalla con las doce uvas grandes.
Toca los cuatro cuartos, espera y suelta las doce campanadas cada tres segundos,
encendiendo una uva en cada una. El sonido se sintetiza en el navegador con la
Web Audio API, así que no hay ningún archivo de audio que descargar.

Hay dos modos: **ensayar ahora** y **esperar a las 00:00**, que se queda en
cuenta atrás hasta la medianoche del 31 y arranca solo. Mientras espera mantiene
la pantalla encendida.

## Créditos fotográficos

Las fotos de los platos 01 a 08, la del 16 y la de los huevos rellenos del
menú alternativo están generadas por IA. Las de los platos 09 y 11
las aportó Javier. El resto proceden de Wikimedia Commons y de rawpixel,
recortadas a 16:10 y reescaladas para esta página; cada una conserva la licencia
de su autor, y las que no son CC0 exigen atribución.

| # | Plato | Autor | Licencia |
|---|-------|-------|----------|
| 10 | Bolas de salmón ahumado rellenas de tortilla de patata | [rawpixel](https://www.rawpixel.com/) (vía [Openverse](https://openverse.org/)) | [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) |
| 12 | Almejas en salsa verde | [Gordito1869](https://commons.wikimedia.org/wiki/File:Spanien2013_Almejas_a_la_Marinera_1.JPG) | [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/) |
| 13 | Calamares al ajillo | [S. Hoya](https://commons.wikimedia.org/wiki/File:Calamares_al_ajillo(1).jpg) | [CC BY-SA 2.0](https://creativecommons.org/licenses/by-sa/2.0/) |
| 14 | Gambones al horno | [Banej](https://commons.wikimedia.org/wiki/File:Gambas_Al_Ajillo_(Spanish_Garlic_Shrimp).jpg) | [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) |
| 15 | Canapé de solomillo al whisky | [Stefano Maltauro](https://commons.wikimedia.org/wiki/File:Tagliata_di_controfiletto.jpg) | [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/) |
| Postre | Mandarinas rellenas de mousse | [Jpbrigand](https://commons.wikimedia.org/wiki/File:Orange_givr%C3%A9e.jpg) | [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) |

La del postre es una *orange givrée* fotografiada sobre fondo blanco: está
recortada y montada sobre un fondo oscuro, con su sombra y la luz rehechas, para
que pegue con las fotos de plato. El montaje lo hace
`tools/montar-postre.py` a partir del original.
