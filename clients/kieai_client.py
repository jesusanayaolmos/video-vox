"""Cliente de Kie.ai."""

import requests
from config import KIE_AI_API_KEY

BASE_URL = "https://api.kie.ai"


def _headers():
    return {"Authorization": f"Bearer {KIE_AI_API_KEY}", "Content-Type": "application/json"}


def consultar_saldo():
    r = requests.get(f"{BASE_URL}/api/v1/chat/credit", headers=_headers(), timeout=30)
    if r.status_code == 200:
        d = r.json()
        return d.get("data", d)
    return None


def test_connection():
    saldo = consultar_saldo()
    if saldo is not None:
        print(f"✅ Kie.ai conectado.")
        print(f"   Saldo actual: {saldo}")
        return saldo
    print("❌ Error conectando a Kie.ai")
    return None
