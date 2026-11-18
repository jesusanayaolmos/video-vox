"""Carga las API keys desde el archivo .env."""

import os
from dotenv import load_dotenv

load_dotenv(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env"))

ELEVENLABS_API_KEY = os.getenv("ELEVENLABS_API_KEY")
KIE_AI_API_KEY = os.getenv("KIE_AI_API_KEY")


def check_keys():
    faltantes = []
    if not ELEVENLABS_API_KEY:
        faltantes.append("ELEVENLABS_API_KEY")
    if not KIE_AI_API_KEY:
        faltantes.append("KIE_AI_API_KEY")
    if faltantes:
        raise EnvironmentError(
            f"Faltan estas variables en tu archivo .env: {', '.join(faltantes)}"
        )
