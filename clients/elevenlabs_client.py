"""Cliente de ElevenLabs."""

from datetime import datetime, timezone

import requests

from config import ELEVENLABS_API_KEY

BASE_URL = "https://api.elevenlabs.io/v1"


def _headers():
    return {"xi-api-key": ELEVENLABS_API_KEY}


def consultar_creditos():
    """Devuelve el estado de la cuota mensual de caracteres."""
    r = requests.get(f"{BASE_URL}/user/subscription", headers=_headers(), timeout=30)
    if r.status_code != 200:
        return None
    d = r.json()
    usados = d.get("character_count", 0)
    limite = d.get("character_limit", 0)
    return {
        "plan": d.get("tier", "?"),
        "usados": usados,
        "limite": limite,
        "restantes": max(limite - usados, 0),
        "reset_unix": d.get("next_character_count_reset_unix"),
    }


def mostrar_creditos(info):
    if not info:
        print("   (no se pudo consultar la cuota de créditos)")
        return

    pct = (info["usados"] / info["limite"] * 100) if info["limite"] else 0
    llenas = int(pct / 5)
    barra = "#" * llenas + "." * (20 - llenas)

    print(f"\n   Plan: {info['plan']}")
    print(f"   [{barra}] {pct:.0f}% usado")
    print(f"   Usados:      {info['usados']:,} / {info['limite']:,}")
    print(f"   DISPONIBLES: {info['restantes']:,} caracteres")

    if info["reset_unix"]:
        reset = datetime.fromtimestamp(info["reset_unix"], tz=timezone.utc)
        dias = (reset - datetime.now(timezone.utc)).days
        print(f"   Se renueva:  {reset.strftime('%d/%m/%Y')} (en {max(dias, 0)} días)")

    r = info["restantes"]
    if r < 2000:
        print(f"   [!] Con {r:,} caracteres no alcanza para un video completo.")
    elif r < 9500:
        print(f"   [!] Alcanza para un guion de maximo ~{r:,} caracteres.")
    else:
        print(f"   [OK] Suficiente para un video de ~10 minutos.")


def test_connection():
    r = requests.get(f"{BASE_URL}/voices", headers=_headers(), timeout=30)
    if r.status_code != 200:
        print(f"X Error ElevenLabs: {r.status_code} - {r.text[:200]}")
        return None

    voces = r.json().get("voices", [])
    print(f"OK ElevenLabs conectado. {len(voces)} voces disponibles.")

    mostrar_creditos(consultar_creditos())

    print("\n   Voces en tu cuenta (nombre -> voice_id):")
    for v in voces[:20]:
        print(f"     - {v.get('name')} -> {v.get('voice_id')}")
    return voces
