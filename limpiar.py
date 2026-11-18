"""
Limpia la carpeta de un canal para dejar solo el material del video actual.

Problema que resuelve: si trabajaste un video anterior en el mismo canal,
sus imágenes y su narración quedan en las mismas carpetas. Como los nombres
se repiten (img_MMSS.png), el video nuevo puede terminar usando imágenes
del anterior sin que te des cuenta.

Uso:
    python limpiar.py <canal> <archivo_de_prompts.txt>

No borra nada: mueve lo sobrante a imagenes/_archivo/ por si lo necesitas.
"""

import os
import re
import shutil
import sys
import time

import canal

EXTS = (".png", ".jpg", ".jpeg")
MARGEN_HORAS = 12   # imágenes más viejas que esto respecto a la más nueva = de otro video


def claves_validas(ruta):
    with open(ruta, encoding="utf-8") as f:
        return [f"{a}{b}" for a, b in re.findall(r"^\[(\d{2}):(\d{2})\]", f.read(), re.M)]


def main():
    if len(sys.argv) < 3:
        canal.uso("limpiar.py", "<archivo_de_prompts.txt>")

    rutas = canal.resolver(sys.argv[1])
    ruta_prompts = canal.buscar_archivo(rutas["guiones"], sys.argv[2])
    validas = claves_validas(ruta_prompts)
    validas_set = set(validas)

    carpeta = rutas["imagenes"]
    archivos = [f for f in os.listdir(carpeta) if f.lower().endswith(EXTS)]

    if not archivos:
        print(f"No hay imágenes en {carpeta}")
        return

    # La más reciente marca cuál es el "video actual"
    mtimes = {f: os.path.getmtime(os.path.join(carpeta, f)) for f in archivos}
    mas_nueva = max(mtimes.values())
    corte = mas_nueva - MARGEN_HORAS * 3600

    sobrantes, viejas = [], []
    for f in archivos:
        m = re.match(r"img_(\d{4})\.", f)
        clave = m.group(1) if m else None
        if clave not in validas_set:
            sobrantes.append(f)
        elif mtimes[f] < corte:
            viejas.append(f)

    print(f"Canal: {rutas['nombre']}")
    print(f"Prompts del video actual: {len(validas)} imágenes\n")
    print(f"Imágenes en la carpeta:   {len(archivos)}")
    print(f"  No corresponden a este video:        {len(sobrantes)}")
    print(f"  Corresponden pero son de otra fecha: {len(viejas)}")

    if viejas:
        print(f"\n  Estas se van a regenerar (son de un video anterior):")
        print("   ", ", ".join(sorted(x[4:8] for x in viejas)))

    a_mover = sobrantes + viejas
    if not a_mover:
        print("\nOK Todo limpio. Nada que mover.")
    else:
        destino = os.path.join(carpeta, "_archivo")
        print(f"\nSe moverán {len(a_mover)} archivos a {destino}")
        print("(no se borran, solo se apartan)")
        if input("¿Continuar? (s/n): ").strip().lower() != "s":
            print("Cancelado.")
            return
        os.makedirs(destino, exist_ok=True)
        for f in a_mover:
            shutil.move(os.path.join(carpeta, f), os.path.join(destino, f))
        print(f"OK Movidos {len(a_mover)} archivos.")

    # Narración vieja
    narracion = os.path.join(rutas["salida"], "narracion_final.mp3")
    lista = os.path.join(rutas["salida"], "lista_concat.txt")
    if os.path.exists(narracion) and os.path.exists(lista):
        if os.path.getmtime(narracion) < os.path.getmtime(lista):
            os.remove(narracion)
            print("\nOK Se borró narracion_final.mp3 (era de un video anterior).")
            print("   armar_video.py la va a rehacer desde los audio_XX.mp3 correctos.")

    quedan = len([f for f in os.listdir(carpeta)
                  if f.lower().endswith(EXTS)])
    faltan = len(validas_set) - quedan
    print(f"\nImágenes correctas en la carpeta: {quedan} de {len(validas)}")
    if faltan > 0:
        print(f"Faltan {faltan} por generar (~{faltan * 4} créditos de Kie.ai).")
        print(f"\nSiguiente paso:")
        print(f"  python generar_imagenes.py {rutas['nombre']} {os.path.basename(ruta_prompts)}")
    else:
        print(f"\nSiguiente paso:")
        print(f"  python armar_video.py {rutas['nombre']}")


if __name__ == "__main__":
    main()
