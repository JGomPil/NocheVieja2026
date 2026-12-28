#!/usr/bin/env python3
"""Recompila la parte de Tailwind que hay dentro de app.css.

Hace falta solo cuando se usa en index.html una clase de Tailwind que no
estaba antes en la página:

    python3 tools/build-css.py

app.css tiene tres partes seguidas: las @font-face, el Tailwind compilado
(una sola línea larga) y los estilos propios. Este script cambia la de en
medio y deja las otras dos como estaban.
"""
import io, pathlib, subprocess, sys, tempfile

RAIZ = pathlib.Path(__file__).resolve().parent.parent
APP = RAIZ / "app.css"
MARCA = "/* Tailwind compilado solo con las clases que usa esta página. */"

lineas = io.open(APP, encoding="utf-8").read().split("\n")
try:
    i = lineas.index(MARCA)
except ValueError:
    sys.exit("No encuentro la marca del bloque de Tailwind en app.css")

with tempfile.TemporaryDirectory() as tmp:
    salida = pathlib.Path(tmp) / "tw.css"
    subprocess.run(
        ["npx", "--yes", "tailwindcss@3",
         "-c", "tools/tailwind.config.js", "-i", "tools/in.css",
         "-o", str(salida), "--minify"],
        cwd=RAIZ, check=True)
    css = salida.read_text(encoding="utf-8").strip()

antes = len(lineas[i + 1])
lineas[i + 1] = css
io.open(APP, "w", encoding="utf-8").write("\n".join(lineas))
print(f"app.css actualizado · Tailwind {antes} -> {len(css)} caracteres")
