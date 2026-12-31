# Nochevieja 2026 · Una velada para compartir

Carta web de la cena de Nochevieja: 17 aperitivos con nombres de estrella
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
| `img/01.webp … 17.webp` | Una foto por plato, numeradas igual que la carta. |
| `img/postre.webp` | La foto del postre. |
| `img/alt-NN.webp` | Fotos propias del menú alternativo, con su número de ese menú. |
| `sw.js` | Service worker: guarda la web para que funcione sin conexión. |
| `manifest.webmanifest`, `icon-*.png` | Para añadirla a la pantalla de inicio. |
| `og.jpg` | La tarjeta que se ve al compartir el enlace por WhatsApp. |
| `INGREDIENTES.md` | Los ingredientes de cada plato. **No se publica** (`.gitignore`). |
| `tools/build-og.py` | Redibuja `og.jpg` con las tipografías de la web. |
| `tools/meter-foto.py` | Mete una foto en `img/`, recortada a 16:10 y en WebP. |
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
tools/meter-foto.py ~/Downloads/foto.jpeg 09.webp
```

Recorta a 16:10, escala a 1200x750 y guarda en WebP.

Si el archivo no existe, la tarjeta muestra una portada elegante con el número y
el nombre del plato, así que nunca se ve rota. Después, `build-sw.py`.

## Editar el menú

Los 17 platos están en el array `DISHES`, dentro del `<script>` al final de
`index.html`: título, subtítulo y categoría. El postre va aparte,
en la constante `POSTRE` justo debajo, porque tiene su propia sección y no se
cuenta entre los quince.

El menú alternativo está en el array `MENU_ALT`, debajo del postre. Comparte
sección con el menú principal: las dos rejillas están siempre en la página y
las pestañas Normal / Vegetariano (`verMenu()`) enseñan una u otra, para que la carta no mida veinte
pantallas en el móvil. Al imprimir salen las dos, cada una con su encabezado
(`.solo-papel`) y el menú alternativo en hoja aparte. Va numerado del 01 al 13 por su propio orden, no por el plato
del que sale: se lee como un menú aparte. Ese número es el campo `badge`. Las
fotos se reaprovechan del plato original cuando se ve lo mismo; cuando no, hay
una propia en `img/alt-NN.webp`, y si tampoco la hay basta con dejar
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

## Las fotos, en tres tamaños

`tools/build-tamanos.py` genera `img/w480/` y `img/w900/` a partir de las de
1200. En la página van con `srcset`, así que el navegador se baja la que le
cabe: un móvil normal coge la de 900 y un escritorio sin pantalla retina la
de 480, en vez de la de 1200 para todos. Las tres primeras fichas van con
`loading="eager"` y `fetchpriority="high"` porque se ven sin bajar; las demás
siguen aplazadas. Y todas declaran `width`/`height`, que es lo que reserva el
hueco y evita que el texto baile mientras cargan.

Al cambiar una foto hay que volver a pasar el script, y después
`tools/build-sw.py`.

## Aparecer al hacer scroll

Los bloques con `data-reveal` entran subiendo 18 px al asomar por abajo, con
70 ms de diferencia entre los de una misma fila. Lo lleva un
`IntersectionObserver` que suelta cada bloque en cuanto lo ha enseñado: no se
vuelven a esconder al subir. Si el sistema pide menos movimiento, o no hay
JavaScript, sale todo puesto desde el principio, y al imprimir también.

## La ventana del plato vive en la dirección

`#plato=07` abre ese plato, y de ahí salen tres cosas con el mismo
mecanismo: el botón Atrás cierra la ventana en vez de sacarte de la web, se
puede mandar el enlace de un plato suelto, y pasar al de al lado (flechas,
botones sobre la foto o deslizando el dedo) es cambiar la dirección con
`replaceState`, para que Atrás no te lleve plato a plato hacia atrás.

`aplicarHash()` es el único sitio que decide qué se ve: lo llaman la carga y
cada `hashchange`. Si entras por un enlace directo a un plato vegetariano,
al cerrar te quedas en el menú vegetariano, no en el normal.

## El aviso de las campanadas

Con la página abierta, a los cinco minutos sale un aviso con el botón de
preparar las uvas, y en el último minuto el modo campanadas se abre solo,
salvo que lo hayan quitado con "No, gracias". Es solo la página: no manda
nada al móvil ni funciona con la web cerrada.

## El service worker y las publicaciones

La caché se llama siempre `nv26` y dentro guarda, en `__resumenes`, qué
resumen tiene cada archivo. Al publicar, el service worker compara y se baja
**solo lo que ha cambiado**: comprobado cambiando una foto, fueron dos
peticiones, `sw.js` y esa foto. Antes la caché llevaba el nombre del resumen
de todo, así que cualquier cambio la tiraba entera y había que volver a
bajarse los 2,6 MB. De cada foto se guarda un solo tamaño, el de 900; si el
navegador pide otro y no hay conexión, se le sirve el que haya.

`index.html` **y `app.css` se piden siempre a la red**, con la copia guardada
solo como respaldo cuando no hay conexión. Tienen que ir juntos: cuando la
hoja de estilos se servía de la copia guardada y la página de la red, la
primera visita después de publicar enseñaba la página nueva con los estilos
viejos, y se arreglaba sola al refrescar. Las fuentes y las fotos sí van
primero de la copia guardada, que para eso no cambian casi nunca.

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

Las fotos de los platos 01 a 08, la del 16 y la del 17 están generadas por IA,
y también las tres propias del menú alternativo (`img/alt-*.webp`). Las de los platos 10 y 12
las aportó Javier. El resto proceden de Wikimedia Commons y de rawpixel,
recortadas a 16:10 y reescaladas para esta página; cada una conserva la licencia
de su autor, y las que no son CC0 exigen atribución.

| # | Plato | Autor | Licencia |
|---|-------|-------|----------|
| 09 | Cóctel de mojito con helado de limón | [Varshesh Joshi](https://commons.wikimedia.org/wiki/File:Cocktail_Mojito.jpg) (vía [Unsplash](https://unsplash.com/@varshesh)) | [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) |
| 11 | Bombones de salmón ahumado rellenos de cremoso de tortilla de patata | [rawpixel](https://www.rawpixel.com/) (vía [Openverse](https://openverse.org/)) | [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) |
| 13 | Almejas en salsa verde | [Gordito1869](https://commons.wikimedia.org/wiki/File:Spanien2013_Almejas_a_la_Marinera_1.JPG) | [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/) |
| 14 | Calamares al ajillo | [S. Hoya](https://commons.wikimedia.org/wiki/File:Calamares_al_ajillo(1).jpg) | [CC BY-SA 2.0](https://creativecommons.org/licenses/by-sa/2.0/) |
| 15 | Gambones al horno | [Banej](https://commons.wikimedia.org/wiki/File:Gambas_Al_Ajillo_(Spanish_Garlic_Shrimp).jpg) | [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) |
| Postre | Mandarinas rellenas de mousse | [Jpbrigand](https://commons.wikimedia.org/wiki/File:Orange_givr%C3%A9e.jpg) | [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) |

La del postre es una *orange givrée* fotografiada sobre fondo blanco: está
recortada y montada sobre un fondo oscuro, con su sombra y la luz rehechas, para
que pegue con las fotos de plato. El montaje lo hace
`tools/montar-postre.py` a partir del original.
