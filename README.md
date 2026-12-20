# Nochevieja 2026 · Una velada para compartir

Carta web de la cena de Nochevieja: 15 aperitivos con nombres de estrella Michelin,
ingredientes, marcas dietéticas (sin gluten, vegetariano, apto diabéticos),
filtros por categoría, cuenta atrás para el brindis y versión imprimible.

**Ver la web:** https://jgompil.github.io/NocheVieja2026/

## Estructura

- `index.html` — la web entera (HTML + estilos + datos de los platos).
- `img/01.jpg … 15.jpg` — una foto por plato, numeradas igual que la carta.

## Añadir o cambiar la foto de un plato

Basta con dejar la imagen en `img/` con el número del plato (`img/09.jpg`, por
ejemplo). La web la recoge sola. Si el archivo no existe, la tarjeta muestra una
portada elegante con el número y el nombre del plato, así que nunca se ve rota.

## Editar el menú

Los 15 platos están en el array `DISHES`, dentro del `<script>` al final de
`index.html`: título, subtítulo, categoría, dietas e ingredientes.

## Créditos fotográficos

Las fotos de los platos 01 a 08 están generadas por IA. Las de los platos 09 a 14
proceden de Wikimedia Commons, recortadas a 16:10 y reescaladas para esta página;
cada una conserva la licencia de su autor, que exige atribución.

| # | Plato | Autor | Licencia |
|---|-------|-------|----------|
| 09 | Cangrejo a la ensalada mediterránea | [Larra Jungle Princess from Kuala Lumpur, Malaysia](https://commons.wikimedia.org/wiki/File:Centollo_Castro_Urdiales.jpg) | [CC BY 2.0](https://creativecommons.org/licenses/by/2.0/) |
| 10 | Torta de patata con mayonesa de aguacate y salmón ahumado | [HaJunkiyada](https://commons.wikimedia.org/wiki/File:Liat_Portal_for_Foodie_Disorder_-_Open_sandwich_with_smoked_salmon,_avocado,_and_coleslaw.jpg) | [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) |
| 11 | Vasito de pulpo con puré de patata | [Javier Lastras from España/Spain](https://commons.wikimedia.org/wiki/File:Pulpo_a_la_gallega_-_jlastras.jpg) | [CC BY 2.0](https://creativecommons.org/licenses/by/2.0/) |
| 12 | Almejas en salsa verde | [Gordito1869](https://commons.wikimedia.org/wiki/File:Spanien2013_Almejas_a_la_Marinera_1.JPG) | [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/) |
| 13 | Brandada de bacalao | [Marianne Casamance](https://commons.wikimedia.org/wiki/File:Brandade_de_morue_au_pommes_de_terre_1.JPG) | [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) |
| 14 | Gambas al horno | [Banej](https://commons.wikimedia.org/wiki/File:Gambas_Al_Ajillo_(Spanish_Garlic_Shrimp).jpg) | [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) |
| 15 | Canapé de solomillo al whisky | [Stefano Maltauro](https://commons.wikimedia.org/wiki/File:Tagliata_di_controfiletto.jpg) | [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/) |
