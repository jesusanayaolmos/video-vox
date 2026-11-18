"""
Arma el video final CON MOVIMIENTO Y TRANSICIONES.

A diferencia de armar_video.py (que pone las imágenes fijas, una tras otra),
este le da a cada imagen un zoom lento y encadena los cortes con disolvencias.
Es lo que hace que el video se sienta vivo en vez de presentación de diapositivas.

Uso:
    python armar_video_pro.py <canal>
    python armar_video_pro.py <canal> --sin-transiciones    (más rápido)

Salida: canales/<canal>/salida/video_final_pro.mp4

TARDA. Calcula unos 15-25 minutos para un video de 12 minutos.
Déjalo correr y no cierres la ventana.
"""

import os
import re
import shutil
import subprocess
import sys
import time

import canal

ANCHO, ALTO, FPS = 1920, 1080, 30
ZOOM_MAX = 1.09           # cuánto se acerca. Sutil a propósito: entre más
                          # zoom, más se nota el temblor del filtro.
TRANSICION = 0.5          # segundos de disolvencia
SUPER = "7680:4320"       # resolución interna alta = menos temblor (jitter)
MIN_DUR_MOVIMIENTO = 5.0  # las imágenes más cortas que esto se quedan quietas
EXTS = (".png", ".jpg", ".jpeg")
EXTS_VIDEO = (".mp4", ".mov")


def correr(cmd, desc, silencioso=False):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        print(f"\n❌ Falló: {desc}")
        print(r.stderr[-1200:])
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
    """Ruta del recurso de este timestamp: clip de video o imagen."""
    for ext in EXTS_VIDEO + EXTS:
        p = os.path.join(carpeta, f"img_{clave}{ext}")
        if os.path.exists(p):
            return p
    return None


def es_video(ruta):
    return bool(ruta) and ruta.lower().endswith(EXTS_VIDEO)


def unir_audios(rutas):
    narracion = os.path.join(rutas["salida"], "narracion_final.mp3")
    if os.path.exists(narracion):
        return narracion
    lista = os.path.join(rutas["salida"], "lista_concat.txt")
    if os.path.exists(lista):
        correr(["ffmpeg", "-y", "-f", "concat", "-safe", "0",
                "-i", lista, "-c", "copy", narracion], "unir audios")
        return narracion
    mp3s = sorted(f for f in os.listdir(rutas["salida"]) if f.lower().endswith(".mp3"))
    if len(mp3s) == 1:
        return os.path.join(rutas["salida"], mp3s[0])
    print(f"❌ No encuentro el audio en {rutas['salida']}")
    sys.exit(1)


def leer_timestamps(rutas):
    archivo = os.path.join(rutas["salida"], "guion_con_timestamps.txt")
    if not os.path.exists(archivo):
        print(f"❌ No encuentro {archivo}")
        sys.exit(1)
    marcas = []
    with open(archivo, encoding="utf-8") as f:
        for linea in f:
            m = re.match(r"^\[(\d{2}):(\d{2})\]", linea)
            if m:
                marcas.append((f"{m.group(1)}{m.group(2)}",
                               int(m.group(1)) * 60 + int(m.group(2))))
    return marcas


def filtro_movimiento(variante, frames):
    """Devuelve el filtro de zoom/paneo. Alterna para que no se sienta repetitivo."""
    paso = (ZOOM_MAX - 1.0) / max(frames, 1)
    centro_x = "iw/2-(iw/zoom/2)"
    centro_y = "ih/2-(ih/zoom/2)"

    if variante == 0:       # acercarse, centrado
        z = f"min(zoom+{paso:.6f},{ZOOM_MAX})"
        x, y = centro_x, centro_y
    elif variante == 1:     # alejarse, centrado
        z = f"if(lte(on,1),{ZOOM_MAX},max(1.0,zoom-{paso:.6f}))"
        x, y = centro_x, centro_y
    elif variante == 2:     # acercarse desplazando de izquierda a derecha
        z = f"min(zoom+{paso:.6f},{ZOOM_MAX})"
        x, y = f"(iw-iw/zoom)*on/{frames}", centro_y
    else:                   # acercarse desplazando de arriba a abajo
        z = f"min(zoom+{paso:.6f},{ZOOM_MAX})"
        x, y = centro_x, f"(ih-ih/zoom)*on/{frames}"

    return (f"scale={SUPER},zoompan=z='{z}':d={frames}:x='{x}':y='{y}'"
            f":s={ANCHO}x{ALTO}:fps={FPS},format=yuv420p")


def main():
    if len(sys.argv) < 2:
        canal.uso("armar_video_pro.py", "[--sin-transiciones]")
    if not hay_ffmpeg():
        print("❌ No encuentro ffmpeg. Instálalo: winget install Gyan.FFmpeg")
        sys.exit(1)

    con_transiciones = "--sin-transiciones" not in sys.argv
    mover_todo = "--todo-movimiento" in sys.argv
    sin_movimiento = "--sin-movimiento" in sys.argv
    rutas = canal.resolver(sys.argv[1])
    brand = canal.cargar_brand(rutas)
    print(f"Canal: {brand.get('brand_name')}")
    if sin_movimiento:
        modo = "ninguna"
    elif mover_todo:
        modo = "todas"
    else:
        modo = f"solo las de {MIN_DUR_MOVIMIENTO:.0f}s o más"
    print(f"Movimiento: {modo} · Transiciones: {'sí' if con_transiciones else 'no'}\n")

    print("Paso 1 — Audio")
    narracion = unir_audios(rutas)
    total = duracion(narracion)
    print(f"  Duración: {int(total//60)}:{int(total%60):02d}")

    print("\nPaso 2 — Imágenes")
    todas = leer_timestamps(rutas)
    marcas = [(c, s) for c, s in todas if buscar_imagen(rutas["imagenes"], c)]
    if not marcas:
        print("  ❌ No hay imágenes en la carpeta.")
        sys.exit(1)
    print(f"  Timestamps: {len(todas)} · Imágenes: {len(marcas)}")

    # Duraciones visibles de cada imagen
    visibles = []
    for i, (clave, ini) in enumerate(marcas):
        fin = marcas[i + 1][1] if i + 1 < len(marcas) else total
        visibles.append(max(fin - ini, 0.4))

    D = min(TRANSICION, min(visibles) / 2) if con_transiciones else 0.0
    if con_transiciones and D < TRANSICION:
        print(f"  (transición ajustada a {D:.2f}s por una imagen muy corta)")

    # Largo de cada segmento, con el solape de la transición
    n = len(marcas)
    largos = []
    for i in range(n):
        extra = 0.0
        if con_transiciones:
            if i > 0:
                extra += D / 2
            if i < n - 1:
                extra += D / 2
        largos.append(visibles[i] + extra)

    tmp = os.path.join(rutas["salida"], "_segmentos")
    os.makedirs(tmp, exist_ok=True)

    if sin_movimiento:
        con_mov = 0
    elif mover_todo:
        con_mov = n
    else:
        con_mov = sum(1 for v in visibles if v >= MIN_DUR_MOVIMIENTO)
    n_clips = sum(1 for c, _ in marcas if es_video(buscar_imagen(rutas["imagenes"], c)))
    con_mov = max(con_mov - n_clips, 0)
    print(f"\nPaso 3 — Procesando {n} escenas "
          f"({n_clips} clips animados, {con_mov} con zoom, "
          f"{n - con_mov - n_clips} fijas)")
    t0 = time.time()
    segmentos = []
    movidas = 0
    rehechos = 0
    for i, ((clave, _), largo) in enumerate(zip(marcas, largos)):
        destino = os.path.join(tmp, f"seg_{i:04d}.mp4")
        segmentos.append(destino)
        # Reanudar solo si el segmento existente dura lo que debe.
        # Si viene de otro video, la duracion no cuadra y se rehace.
        if os.path.exists(destino):
            try:
                if abs(duracion(destino) - largo) < 0.15:
                    continue
            except Exception:
                pass
            os.remove(destino)
            rehechos += 1
        frames = max(int(round(largo * FPS)), 2)
        fuente = buscar_imagen(rutas["imagenes"], clave)

        if es_video(fuente):
            # Clip animado: se usa tal cual, sin zoom. Si dura menos que su
            # hueco, se congela el ultimo cuadro para rellenar.
            vf = (f"scale={ANCHO}:{ALTO}:force_original_aspect_ratio=decrease,"
                  f"pad={ANCHO}:{ALTO}:(ow-iw)/2:(oh-ih)/2:white,"
                  f"tpad=stop_mode=clone:stop_duration={largo:.3f},"
                  f"fps={FPS},format=yuv420p")
            correr(["ffmpeg", "-y", "-i", fuente, "-t", f"{largo:.3f}", "-vf", vf,
                    "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
                    "-pix_fmt", "yuv420p", destino], f"clip {i}")
        else:
            anima = (not sin_movimiento) and (mover_todo or visibles[i] >= MIN_DUR_MOVIMIENTO)
            if anima:
                vf = filtro_movimiento(movidas % 4, frames)
                movidas += 1
            else:
                vf = f"scale={ANCHO}:{ALTO}:force_original_aspect_ratio=decrease," \
                     f"pad={ANCHO}:{ALTO}:(ow-iw)/2:(oh-ih)/2:white,fps={FPS},format=yuv420p"
            correr(["ffmpeg", "-y", "-loop", "1", "-i", fuente,
                    "-t", f"{largo:.3f}", "-vf", vf,
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
                    "-pix_fmt", "yuv420p", destino], f"segmento {i}")
        if (i + 1) % 10 == 0 or i == n - 1:
            transcurrido = time.time() - t0
            faltan = (transcurrido / (i + 1)) * (n - i - 1)
            print(f"  {i+1}/{n} · faltan ~{faltan/60:.1f} min")

    if rehechos:
        print(f"  ({rehechos} segmentos de otro video se rehicieron)")

    print(f"\nPaso 4 — Uniendo{' con transiciones' if con_transiciones else ' sin transiciones'}")
    video_mudo = os.path.join(tmp, "_mudo.mp4")

    if con_transiciones:
        inputs = []
        for s in segmentos:
            inputs += ["-i", s]
        fc, prev, off = [], "0:v", 0.0
        for i in range(1, n):
            off += largos[i - 1] - D
            fc.append(f"[{prev}][{i}:v]xfade=transition=fade:"
                      f"duration={D}:offset={off:.3f}[v{i}]")
            prev = f"v{i}"
        correr(["ffmpeg", "-y", *inputs, "-filter_complex", ";".join(fc),
                "-map", f"[{prev}]", "-c:v", "libx264", "-preset", "medium",
                "-crf", "20", "-pix_fmt", "yuv420p", video_mudo],
               "encadenar transiciones")
    else:
        lista = os.path.join(tmp, "_lista.txt")
        with open(lista, "w", encoding="utf-8") as f:
            for s in segmentos:
                f.write(f"file '{os.path.abspath(s)}'\n".replace("\\", "/"))
        correr(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", lista,
                "-c", "copy", video_mudo], "concatenar")

    print("\nPaso 5 — Agregando la narración")
    final = os.path.join(rutas["salida"], "video_final_pro.mp4")
    correr(["ffmpeg", "-y", "-i", video_mudo, "-i", narracion,
            "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
            "-shortest", final], "mezclar audio")

    dur_final = duracion(final)
    tam = os.path.getsize(final) / (1024 * 1024)
    print(f"\n{'='*50}")
    print(f"✅ Listo: {final}")
    print(f"   {tam:.1f} MB · {ANCHO}x{ALTO} · {FPS}fps · "
          f"{int(dur_final//60)}:{int(dur_final%60):02d}")
    print(f"   Render total: {(time.time()-t0)/60:.1f} minutos")

    print(f"\nLos segmentos quedaron en {tmp}")
    print("Puedes borrar esa carpeta cuando el video te convenza.")
    if brand.get("declarar_ia_en_youtube"):
        print("\n⚠️  Este canal usa imágenes fotorrealistas de IA.")
        print("   Al subir a YouTube marca SÍ en 'Uso de la IA'.")


if __name__ == "__main__":
    main()
