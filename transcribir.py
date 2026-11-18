"""
Transcribe un audio ya grabado y genera su guión con marcas de tiempo.
Útil cuando tienes el audio pero perdiste el texto.

Uso:
    python transcribir.py <canal> <archivo_de_audio.mp3>

El audio debe estar en canales/<canal>/salida/
Costo: ~$0.40 USD por hora de audio (se cobra aparte de los créditos de voz).
"""

import os
import sys

import requests

import canal
from config import ELEVENLABS_API_KEY, check_keys

URL = "https://api.elevenlabs.io/v1/speech-to-text"
MODELO = "scribe_v2"


def mmss(s):
    m, seg = divmod(int(s), 60)
    return f"[{m:02d}:{seg:02d}]"


def transcribir(ruta):
    print(f"  Subiendo {os.path.basename(ruta)} "
          f"({os.path.getsize(ruta)/1024/1024:.1f} MB)...")
    print("  Tarda un par de minutos, no cierres la ventana.")
    with open(ruta, "rb") as f:
        r = requests.post(
            URL,
            headers={"xi-api-key": ELEVENLABS_API_KEY},
            files={"file": (os.path.basename(ruta), f, "audio/mpeg")},
            data={"model_id": MODELO,
                  "timestamps_granularity": "word",
                  "language_code": "spa"},
            timeout=900,
        )
    if r.status_code != 200:
        print(f"\n❌ Error {r.status_code}: {r.text[:400]}")
        sys.exit(1)
    return r.json()


def agrupar_en_frases(palabras):
    frases, buffer, inicio = [], "", None
    for p in palabras:
        tipo = p.get("type", "word")
        texto = p.get("text", "")
        if tipo == "audio_event":
            continue
        if tipo == "word" and inicio is None:
            inicio = p.get("start", 0.0)
        buffer += texto
        if texto.strip().endswith((".", "?", "!")):
            if buffer.strip():
                frases.append((inicio or 0.0, buffer.strip()))
            buffer, inicio = "", None
    if buffer.strip():
        frases.append((inicio or 0.0, buffer.strip()))
    return frases


def main():
    check_keys()
    if len(sys.argv) < 3:
        canal.uso("transcribir.py", "<archivo_de_audio.mp3>")

    rutas = canal.resolver(sys.argv[1])
    ruta_audio = canal.buscar_archivo(rutas["salida"], sys.argv[2])

    print(f"Canal: {rutas['nombre']}")
    print("Transcribiendo con ElevenLabs Scribe\n")
    data = transcribir(ruta_audio)

    palabras = data.get("words", [])
    if not palabras:
        print(f"❌ No vinieron marcas de tiempo. Respuesta: {str(data)[:300]}")
        sys.exit(1)

    frases = agrupar_en_frases(palabras)

    ruta_ts = os.path.join(rutas["salida"], "guion_con_timestamps.txt")
    with open(ruta_ts, "w", encoding="utf-8") as f:
        for t, frase in frases:
            f.write(f"{mmss(t)} {frase}\n")

    with open(os.path.join(rutas["salida"], "guion_transcrito.txt"), "w",
              encoding="utf-8") as f:
        f.write(data.get("text", ""))

    print(f"\n✅ Listo. {len(frases)} frases · última marca {mmss(frases[-1][0])}")
    print(f"   {ruta_ts}")
    print("\nÁbrelo, cópialo completo y pégamelo en el chat.")


if __name__ == "__main__":
    main()
