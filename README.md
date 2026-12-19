# Nochevieja 2026 · Una velada para compartir

Carta web de la cena de Nochevieja: 14 aperitivos con nombres de estrella Michelin,
ingredientes, marcas dietéticas (sin gluten, vegetariano, apto diabéticos),
filtros por categoría, cuenta atrás para el brindis y versión imprimible.

**Ver la web:** https://jgompil.github.io/NocheVieja2026/

## Estructura

- `index.html` — la web entera (HTML + estilos + datos de los platos).
- `img/01.jpg … 14.jpg` — una foto por plato, numeradas igual que la carta.

## Añadir o cambiar la foto de un plato

Basta con dejar la imagen en `img/` con el número del plato (`img/09.jpg`, por
ejemplo). La web la recoge sola. Si el archivo no existe, la tarjeta muestra una
portada elegante con el número y el nombre del plato, así que nunca se ve rota.

## Editar el menú

Los 14 platos están en el array `DISHES`, dentro del `<script>` al final de
`index.html`: título, subtítulo, categoría, dietas e ingredientes.
