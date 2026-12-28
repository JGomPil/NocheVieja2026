# Prompts para las fotos que faltan

Estos son los platos que ahora mismo se ven con la portada verde de la casa,
porque no hay ninguna foto que los retrate. Generándolas con Gemini en el mismo
estilo que las demás (plato oscuro, luz cálida y baja, poca profundidad de
campo) y guardándolas en `img/`, la tarjeta las coge sola.

Las fotos van en WebP a 1200x750 (16:10). Para convertir lo que salga:

```bash
python3 -c "from PIL import Image; im=Image.open('foto.jpg').convert('RGB'); \
im.resize((1200,750), Image.LANCZOS).save('img/06.webp','WEBP',quality=84,method=6)"
```

Después, `python3 tools/build-sw.py` y publicar.

## 06 · Champiñón relleno de huevo con crema de boletus

Va en los dos menús, así que esta foto sirve para los dos (`img/06.webp`).

> A large roasted mushroom cap filled with a soft egg, the yolk just running,
> sitting in a velvety boletus cream, micro herbs and a drizzle of olive oil,
> dark ceramic bowl, warm low-key restaurant lighting, shallow depth of field,
> 16:10.

## Menú alternativo · 08 · Brioche de calamares y bacon veganos con alioli

Guardar como `img/alt-08.webp`.

> A small glossy brioche bun filled with golden fried calamari rings and strips
> of crisp bacon, a swirl of garlic aioli and chopped chives, on a dark ceramic
> plate, warm low-key restaurant lighting, shallow depth of field, 16:10.

## Menú alternativo · 10 · Vasito de boletus con emulsión de patata

Guardar como `img/alt-10.webp`.

> A small glass verrine layered with a silky potato emulsion and sautéed boletus
> mushrooms on top, dusted with paprika and a drizzle of olive oil, on a dark
> slate, warm low-key restaurant lighting, shallow depth of field, 16:10.

## Menú alternativo · 12 · Seitán de castañas

Guardar como `img/alt-12.webp`.

> Sliced chestnut seitan, deep brown and glossy, fanned on a dark ceramic plate
> with a drizzle of its own juices, roasted chestnuts and fresh parsley, warm
> low-key restaurant lighting, shallow depth of field, 16:10.
