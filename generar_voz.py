"""
Genera la narración y su transcripción con marcas de tiempo.

Uso:
    python generar_voz.py <canal> <archivo_del_guion.txt>

Ejemplo:
    python generar_voz.py doodle guion_por_que_gastas.txt
"""

import base64
import os
import sys

import requests

import canal
from config import ELEVENLABS_API_KEY, check_keys

BASE_URL = "https://api.elevenlabs.io/v1"
MODEL_ID = "eleven_multilingual_v2"
MAX_CHARS = 2200


def dividir_en_bloques(texto, limite=MAX_CHARS):
    parrafos = [p.strip() for p in texto.split("\n") if p.strip()]
    bloques, actual = [], ""
    for p in parrafos:
        if len(actual) + len(p) + 1 > limite and actual:
            bloques.append(actual.strip())
            actual = p
        else:
            actual = f"{actual}\n{p}" if actual else p
    if actual:
        bloques.append(actual.strip())
    return bloques


def generar_bloque(texto, voice_id):
    r = requests.post(
        f"{BASE_URL}/text-to-speech/{voice_id}/with-timestamps",
        headers={"xi-api-key": ELEVENLABS_API_KEY, "Content-Type": "application/json"},
        json={
            "text": texto,
            "model_id": MODEL_ID,
            "voice_settings": {"stability": 0.5, "similarity_boost": 0.75},
        },
        timeout=300,
    )
    if r.status_code != 200:
        raise RuntimeError(f"ElevenLabs {r.status_code}: {r.text[:400]}")
    return r.json()


def frases_con_tiempo(caracteres, inicios, offset):
    frases, buffer, inicio = [], "", None
    for ch, t in zip(caracteres, inicios):
        if inicio is None and ch.strip():
            inicio = t + offset
        buffer += ch
        if ch in ".?!":
            if buffer.strip():
                frases.append((inicio, buffer.strip()))
            buffer, inicio = "", None
    if buffer.strip():
        frases.append((inicio or offset, buffer.strip()))
    return frases


def mmss(s):
    m, seg = divmod(int(s), 60)
    return f"[{m:02d}:{seg:02d}]"


def main():
    check_keys()
    if len(sys.argv) < 3:
        canal.uso("generar_voz.py", "<archivo_del_guion.txt>")

    rutas = canal.resolver(sys.argv[1])
    brand = canal.cargar_brand(rutas)
    ruta_guion = canal.buscar_archivo(rutas["guiones"], sys.argv[2])

    voice_id = brand.get("elevenlabs_voice_id", "")
    if voice_id.startswith("PENDIENTE"):
        print(f"❌ El canal '{rutas['nombre']}' todavía no tiene voz configurada.")
        print(f"   Edita {rutas['brand']} y pon el voice_id.")
        sys.exit(1)

    print(f"Canal: {brand.get('brand_name')}")
    print(f"Voz: {brand.get('elevenlabs_voice_name')} ({voice_id})\n")

    with open(ruta_guion, encoding="utf-8") as f:
        texto = f.read()

    bloques = dividir_en_bloques(texto)
    total = sum(len(b) for b in bloques)
    print(f"Guión dividido en {len(bloques)} bloques ({total} caracteres).")
    print(f"Consumo estimado: ~{total} créditos de ElevenLabs.")
    if input("¿Continuar? (s/n): ").strip().lower() != "s":
        print("Cancelado. No se gastó ningún crédito.")
        return

    todas, offset = [], 0.0
    for i, bloque in enumerate(bloques, start=1):
        print(f"  Generando bloque {i}/{len(bloques)}...")
        data = generar_bloque(bloque, voice_id)
        with open(os.path.join(rutas["salida"], f"audio_{i:02d}.mp3"), "wb") as f:
            f.write(base64.b64decode(data["audio_base64"]))
        al = data["alignment"]
        todas.extend(frases_con_tiempo(al["characters"],
                                       al["character_start_times_seconds"], offset))
        fines = al["character_end_times_seconds"]
        offset += fines[-1] if fines else 0.0

    with open(os.path.join(rutas["salida"], "guion_con_timestamps.txt"), "w",
              encoding="utf-8") as f:
        for t, frase in todas:
            f.write(f"{mmss(t)} {frase}\n")

    with open(os.path.join(rutas["salida"], "lista_concat.txt"), "w",
              encoding="utf-8") as f:
        for i in range(1, len(bloques) + 1):
            f.write(f"file 'audio_{i:02d}.mp3'\n")

    m, s = divmod(int(offset), 60)
    print(f"\n✅ Listo. Duración: {m}:{s:02d} · {len(todas)} frases con timestamp")
    print(f"   Carpeta: {rutas['salida']}")


if __name__ == "__main__":
    main()
