"""
Dice qué imágenes faltan y cuáles sobran en un canal.
No modifica nada, solo informa.

Uso:
    python revisar.py <canal>
"""

import os
import re
import sys

import canal

EXTS = (".png", ".jpg", ".jpeg", ".mp4", ".mov")


def main():
    if len(sys.argv) < 2:
        canal.uso("revisar.py")

    rutas = canal.resolver(sys.argv[1])

    archivo = os.path.join(rutas["salida"], "guion_con_timestamps.txt")
    if not os.path.exists(archivo):
        print(f"No encuentro {archivo}")
        sys.exit(1)

    claves = []
    with open(archivo, encoding="utf-8") as f:
        for linea in f:
            m = re.match(r"^\[(\d{2}):(\d{2})\]", linea)
            if m:
                claves.append(f"{m.group(1)}{m.group(2)}")

    presentes = {}
    for f in os.listdir(rutas["imagenes"]):
        m = re.match(r"img_(\d{4})\.(\w+)$", f)
        if m and f.lower().endswith(EXTS):
            presentes[m.group(1)] = f

    unicas = sorted(set(claves))
    con = [c for c in unicas if c in presentes]
    sin = [c for c in unicas if c not in presentes]
    sobran = sorted(k for k in presentes if k not in set(unicas))

    print(f"Canal: {rutas['nombre']}")
    print(f"Timestamps en el guión: {len(claves)} ({len(unicas)} distintos)")
    print(f"Archivos en imagenes/:  {len(presentes)}")
    print()
    print(f"  Con imagen:  {len(con)}")
    print(f"  SIN imagen:  {len(sin)}")
    print(f"  Sobrantes:   {len(sobran)}  (no corresponden a ningún timestamp)")

    if sin:
        print(f"\nFALTAN estas ({len(sin)}):")
        for i in range(0, len(sin), 10):
            print("   " + "  ".join(f"{c[:2]}:{c[2:]}" for c in sin[i:i + 10]))

    if sobran:
        print(f"\nSOBRAN estas ({len(sobran)}) — probablemente de otro video:")
        for i in range(0, len(sobran), 10):
            print("   " + "  ".join(f"{c[:2]}:{c[2:]}" for c in sobran[i:i + 10]))

    clips = [k for k, v in presentes.items() if v.lower().endswith((".mp4", ".mov"))]
    if clips:
        print(f"\nClips animados: {len(clips)} → "
              + ", ".join(f"{c[:2]}:{c[2:]}" for c in sorted(clips)))

    seg = os.path.join(rutas["salida"], "_segmentos")
    if os.path.isdir(seg):
        n = len([f for f in os.listdir(seg) if f.endswith(".mp4")])
        print(f"\n_segmentos tiene {n} archivos.")
        print("Si vienen de otro video, armar_video_pro los detecta y los rehace solo.")


if __name__ == "__main__":
    main()
