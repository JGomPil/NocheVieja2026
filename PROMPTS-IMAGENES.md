# Las fotos de los platos

**Ahora mismo no falta ninguna.** Los 16 aperitivos, el postre y los 13 platos
del menú alternativo tienen foto; algunos del alternativo reaprovechan la del
plato del menú porque se ve lo mismo.

## Añadir o cambiar una

```bash
tools/meter-foto.py ~/Downloads/loquesea.jpeg 07.webp
python3 tools/build-sw.py
```

El script recorta a 16:10, escala a 1200x750 y guarda en WebP dentro de `img/`.
Las del menú se llaman por su número (`01.webp` … `16.webp`), el postre es
`postre.webp` y las propias del alternativo van como `alt-NN.webp`, con su
número de ese menú.

Si se borra un archivo, la tarjeta no se rompe: enseña la portada verde de la
casa con el nombre del plato en cursiva. Lo mismo si en `index.html` se deja
`image: ""`.

## Para generarlas

Las de los platos y las del menú alternativo las ha ido generando Javier con
Gemini. Lo que da el estilo de la carta es pedir siempre lo mismo al final del
prompt:

> …on a dark ceramic plate, warm low-key restaurant lighting, shallow depth of
> field, 16:10.

Las que no son suyas vienen de Wikimedia Commons y están acreditadas en el
README, con su licencia.
