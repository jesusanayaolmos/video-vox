"""
Resuelve las rutas de cada canal.

Cada canal vive en canales/<nombre>/ y tiene sus propias carpetas:
    brand.json   → identidad visual y voz del canal
    guiones/     → guiones de texto
    imagenes/    → imágenes generadas
    salida/      → audios, timestamps y video final
"""

import json
import os
import sys

RAIZ = os.path.dirname(os.path.abspath(__file__))
CANALES = os.path.join(RAIZ, "canales")


def listar():
    if not os.path.isdir(CANALES):
        return []
    return sorted(
        d for d in os.listdir(CANALES)
        if os.path.isdir(os.path.join(CANALES, d))
    )


def resolver(nombre):
    """Devuelve las rutas del canal, creando las subcarpetas si faltan."""
    base = os.path.join(CANALES, nombre)

    if not os.path.isdir(base):
        disponibles = listar()
        print(f"❌ No existe el canal '{nombre}'.")
        print(f"   Canales disponibles: {', '.join(disponibles) or 'ninguno'}")
        sys.exit(1)

    rutas = {
        "nombre": nombre,
        "base": base,
        "brand": os.path.join(base, "brand.json"),
        "guiones": os.path.join(base, "guiones"),
        "imagenes": os.path.join(base, "imagenes"),
        "salida": os.path.join(base, "salida"),
    }

    for k in ("guiones", "imagenes", "salida"):
        os.makedirs(rutas[k], exist_ok=True)

    return rutas


def cargar_brand(rutas):
    if not os.path.exists(rutas["brand"]):
        print(f"❌ Falta {rutas['brand']}")
        sys.exit(1)
    with open(rutas["brand"], encoding="utf-8") as f:
        return json.load(f)


def buscar_archivo(carpeta, nombre):
    """Acepta el nombre suelto o la ruta completa."""
    if os.path.exists(nombre):
        return nombre
    candidato = os.path.join(carpeta, nombre)
    if os.path.exists(candidato):
        return candidato
    print(f"❌ No encuentro '{nombre}'.")
    if os.path.isdir(carpeta):
        archivos = os.listdir(carpeta)
        print(f"   En {carpeta} hay: {', '.join(archivos) or 'nada'}")
    sys.exit(1)


def uso(script, extra=""):
    print(f"Uso: python {script} <canal> {extra}".strip())
    print(f"Canales disponibles: {', '.join(listar()) or 'ninguno'}")
    sys.exit(1)
