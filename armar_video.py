"""
Ensambla el video final: une los audios, coloca cada imagen en su segundo
exacto y exporta un MP4.

Uso:
    python armar_video.py <canal>

Requiere ffmpeg instalado.
Acepta imágenes .png y .jpeg/.jpg, y clips .mp4 (que se usan completos).
Salida: canales/<canal>/salida/video_final.mp4
"""

import os
import re
import subprocess
import sys

import canal

ANCHO, ALTO, FPS = 1920, 1080, 30
EXTENSIONES = (".png", ".jpg", ".jpeg")


def correr(cmd, desc):
    print(f"  {desc}...")
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        print(f"\n❌ Falló: {desc}")
        print(r.stderr[-1500:])
        sys.exit(1)
    return r


def hay_ffmpeg():
    try:
        subprocess.run(["ffmpeg", "-version"], capture_output=True)
        return True
    except FileNotFoundError:
        return False


def duracion(ruta):
    r = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "default=noprint_wrappers=1:nokey=1", ruta],
        capture_output=True, text=True)
    return float(r.stdout.strip())


def buscar_imagen(carpeta, clave):
    for ext in EXTENSIONES:
        p = os.path.join(carpeta, f"img_{clave}{ext}")
        if os.path.exists(p):
            return p
    return None


def unir_audios(rutas):
    narracion = os.path.join(rutas["salida"], "narracion_final.mp3")
    if os.path.exists(narracion):
        print(f"  Ya existe narracion_final.mp3, se reutiliza.")
        return narracion

    lista = os.path.join(rutas["salida"], "lista_concat.txt")
    if os.path.exists(lista):
        correr(["ffmpeg", "-y", "-f", "concat", "-safe", "0",
                "-i", lista, "-c", "copy", narracion], "Uniendo los audios")
        return narracion

    # Si no hay lista, buscar un solo mp3 en la carpeta
    mp3s = sorted(f for f in os.listdir(rutas["salida"]) if f.lower().endswith(".mp3"))
    if len(mp3s) == 1:
        print(f"  Usando {mp3s[0]} como narración.")
        return os.path.join(rutas["salida"], mp3s[0])

    print(f"❌ No encuentro el audio en {rutas['salida']}")
    print("   Pon ahí tu MP3, o corre generar_voz.py primero.")
    sys.exit(1)


def leer_timestamps(rutas):
    archivo = os.path.join(rutas["salida"], "guion_con_timestamps.txt")
    if not os.path.exists(archivo):
        print(f"❌ No encuentro {archivo}")
        print("   Corre generar_voz.py o transcribir.py primero.")
        sys.exit(1)
    marcas = []
    with open(archivo, encoding="utf-8") as f:
        for linea in f:
            m = re.match(r"^\[(\d{2}):(\d{2})\]", linea)
            if m:
                mm, ss = int(m.group(1)), int(m.group(2))
                marcas.append((f"{m.group(1)}{m.group(2)}", mm * 60 + ss))
    return marcas


def main():
    if len(sys.argv) < 2:
        canal.uso("armar_video.py")

    if not hay_ffmpeg():
        print("❌ No encuentro ffmpeg. Instálalo con: winget install Gyan.FFmpeg")
        print("   Después cierra y vuelve a abrir la terminal.")
        sys.exit(1)

    rutas = canal.resolver(sys.argv[1])
    brand = canal.cargar_brand(rutas)
    print(f"Canal: {brand.get('brand_name')}\n")

    print("Paso 1 — Audio")
    narracion = unir_audios(rutas)
    total = duracion(narracion)
    print(f"  Duración: {int(total // 60)}:{int(total % 60):02d}")

    print("\nPaso 2 — Imágenes")
    todas = leer_timestamps(rutas)
    print(f"  Timestamps en el guión: {len(todas)}")

    # Usa solo los timestamps que tienen imagen. Así funciona igual si
    # generaste una imagen por frase o si agrupaste varias frases por imagen.
    marcas = [(c, s) for c, s in todas if buscar_imagen(rutas["imagenes"], c)]
    sin_imagen = len(todas) - len(marcas)

    if not marcas:
        print("  ❌ No hay ninguna imagen en la carpeta.")
        print(f"     Esperaba archivos img_MMSS.png en {rutas['imagenes']}")
        sys.exit(1)

    print(f"  Imágenes encontradas: {len(marcas)}")
    if sin_imagen:
        print(f"  ({sin_imagen} timestamps sin imagen propia: se agrupan con la anterior)")

    if len(marcas) < len(todas) * 0.25:
        print(f"\n  ⚠️  Solo {len(marcas)} imágenes para {len(todas)} timestamps.")
        print("     El video quedaría muy estático. ¿Faltan imágenes por generar?")
        if input("  ¿Continuar de todos modos? (s/n): ").strip().lower() != "s":
            sys.exit(0)

    print("\nPaso 3 — Calculando duraciones")
    lineas, duraciones = [], []
    for i, (clave, inicio) in enumerate(marcas):
        fin = marcas[i + 1][1] if i + 1 < len(marcas) else total
        dur = max(fin - inicio, 0.5)
        duraciones.append(dur)
        ruta_img = buscar_imagen(rutas["imagenes"], clave).replace("\\", "/")
        lineas.append(f"file '{ruta_img}'")
        lineas.append(f"duration {dur:.3f}")
    lineas.append(f"file '{buscar_imagen(rutas['imagenes'], marcas[-1][0]).replace(chr(92), '/')}'")

    lista_img = os.path.join(rutas["salida"], "lista_imagenes.txt")
    with open(lista_img, "w", encoding="utf-8") as f:
        f.write("\n".join(lineas) + "\n")
    print(f"  Más corta: {min(duraciones):.1f}s · Más larga: {max(duraciones):.1f}s")

    video_final = os.path.join(rutas["salida"], "video_final.mp4")
    print("\nPaso 4 — Renderizando (tarda varios minutos)")
    correr(["ffmpeg", "-y",
            "-f", "concat", "-safe", "0", "-i", lista_img,
            "-i", narracion,
            "-vf", (f"scale={ANCHO}:{ALTO}:force_original_aspect_ratio=decrease,"
                    f"pad={ANCHO}:{ALTO}:(ow-iw)/2:(oh-ih)/2:black,"
                    f"fps={FPS},format=yuv420p"),
            "-c:v", "libx264", "-preset", "medium", "-crf", "20",
            "-c:a", "aac", "-b:a", "192k",
            "-shortest", video_final],
           "Uniendo imágenes y audio")

    tam = os.path.getsize(video_final) / (1024 * 1024)
    print(f"\n{'=' * 45}")
    print(f"✅ Listo: {video_final}")
    print(f"   {tam:.1f} MB · {ANCHO}x{ALTO} · {FPS}fps")
    if brand.get("declarar_ia_en_youtube"):
        print("\n⚠️  RECORDATORIO: este canal usa imágenes fotorrealistas de IA.")
        print("   Al subir a YouTube marca SÍ en 'Uso de la IA'.")


if __name__ == "__main__":
    main()
