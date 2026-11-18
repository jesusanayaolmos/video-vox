"""
Genera las imágenes del video en Kie.ai, una por cada timestamp.

Uso:
    python generar_imagenes.py <canal> <archivo_de_prompts.txt>

Se puede reanudar: si se corta, vuelve a correrlo y solo genera las que faltan.
Aguanta cortes de red: reintenta solo antes de rendirse.
"""

import json
import os
import re
import sys
import time

import requests

import canal
from config import KIE_AI_API_KEY, check_keys

BASE_URL = "https://api.kie.ai"
CREDITOS_POR_IMAGEN = 4
TAMANO = "16:9"
LOTE = 8
ESPERA_POLL = 5
TIMEOUT_TAREA = 300
REINTENTOS_RED = 4          # cuántas veces reintentar si se cae la red
ESPERA_REINTENTO = 6        # segundos base entre reintentos

HEADERS = {"Authorization": f"Bearer {KIE_AI_API_KEY}", "Content-Type": "application/json"}


def pedir(metodo, url, **kwargs):
    """
    Hace una petición HTTP aguantando cortes de red.
    Devuelve (respuesta, None) o (None, mensaje_de_error).
    """
    ultimo = ""
    for intento in range(1, REINTENTOS_RED + 1):
        try:
            r = requests.request(metodo, url, **kwargs)
            return r, None
        except requests.exceptions.RequestException as e:
            ultimo = type(e).__name__
            if intento < REINTENTOS_RED:
                espera = ESPERA_REINTENTO * intento
                print(f"      (red inestable: {ultimo}, reintento {intento}/"
                      f"{REINTENTOS_RED - 1} en {espera}s)")
                time.sleep(espera)
    return None, f"sin conexión tras {REINTENTOS_RED} intentos ({ultimo})"


def leer_prompts(ruta):
    with open(ruta, encoding="utf-8") as f:
        texto = f.read()
    items = []
    for bloque in texto.split("\n\n"):
        bloque = bloque.strip()
        if not bloque:
            continue
        m = re.match(r"^\[(\d{2}):(\d{2})\]\s*(.+)$", bloque, re.S)
        if m:
            mm, ss, prompt = m.groups()
            items.append((f"{mm}{ss}", " ".join(prompt.split())))
    return items


def consultar_saldo():
    r, err = pedir("GET", f"{BASE_URL}/api/v1/chat/credit", headers=HEADERS, timeout=30)
    if err or r.status_code != 200:
        return None
    return r.json().get("data", r.json())


def componer(escena, brand):
    """
    Arma el prompt final: ancla de estilo + escena + cierre.
    {PERSONAJE} se reemplaza con la ficha del personaje del canal, para que
    salga idéntico en todas las escenas sin tener que repetirlo a mano.
    """
    escena = escena.replace("{PERSONAJE}", brand.get("personaje", "").strip())
    partes = [brand.get("ancla_estilo", "").strip(),
              escena.strip(),
              brand.get("cierre_estilo", "").strip()]
    return " ".join(p for p in partes if p)


def crear_tarea(prompt, modelo):
    payload = {"model": modelo,
               "input": {"prompt": prompt, "output_format": "png", "image_size": TAMANO}}
    r, err = pedir("POST", f"{BASE_URL}/api/v1/jobs/createTask",
                   headers=HEADERS, json=payload, timeout=60)
    if err:
        return None, err
    if r.status_code != 200:
        return None, f"HTTP {r.status_code}: {r.text[:150]}"
    task_id = (r.json().get("data") or {}).get("taskId")
    return (task_id, None) if task_id else (None, f"sin taskId: {str(r.json())[:150]}")


def consultar_tarea(task_id):
    r, err = pedir("GET", f"{BASE_URL}/api/v1/jobs/recordInfo",
                   headers=HEADERS, params={"taskId": task_id}, timeout=30)
    if err:
        return "pendiente", [], err      # se reintenta en el siguiente ciclo
    if r.status_code != 200:
        return "pendiente", [], f"HTTP {r.status_code}"

    data = r.json().get("data") or {}
    estado = data.get("state", "")
    urls = []
    if estado == "success":
        bruto = data.get("resultJson") or "{}"
        try:
            res = json.loads(bruto) if isinstance(bruto, str) else bruto
        except Exception:
            res = {}
        urls = res.get("resultUrls") or res.get("urls") or []
        if isinstance(urls, str):
            urls = [urls]
    return estado, urls, data.get("failMsg") or ""


def descargar(url, ruta):
    r, err = pedir("GET", url, timeout=120)
    if err or r.status_code != 200:
        return False
    with open(ruta, "wb") as f:
        f.write(r.content)
    return True


def main():
    check_keys()
    if len(sys.argv) < 3:
        canal.uso("generar_imagenes.py", "<archivo_de_prompts.txt>")

    rutas = canal.resolver(sys.argv[1])
    brand = canal.cargar_brand(rutas)
    ruta_prompts = canal.buscar_archivo(rutas["guiones"], sys.argv[2])
    modelo = brand.get("modelo_imagen", "google/nano-banana")

    items = leer_prompts(ruta_prompts)
    if not items:
        print("No hay prompts con formato [MM:SS] en ese archivo.")
        sys.exit(1)

    pendientes = [(ts, p) for ts, p in items
                  if not os.path.exists(os.path.join(rutas["imagenes"], f"img_{ts}.png"))]
    ya = len(items) - len(pendientes)

    print(f"Canal: {brand.get('brand_name')} · estilo {brand.get('estilo_visual')}")
    if "{PERSONAJE}" in open(ruta_prompts, encoding="utf-8").read():
        if not brand.get("personaje"):
            print("  ❌ Los prompts usan {PERSONAJE} pero brand.json no lo define.")
            sys.exit(1)
        print("  Personaje del canal: se inserta automáticamente")
    print(f"Prompts en el archivo: {len(items)}")
    if ya:
        print(f"Ya generadas anteriormente: {ya} (se omiten)")
    print(f"Por generar ahora: {len(pendientes)}")

    if not pendientes:
        print("\nOK Todas las imágenes ya existen. Nada que hacer.")
        return

    costo = len(pendientes) * CREDITOS_POR_IMAGEN
    print(f"\nModelo: {modelo}")
    print(f"Saldo actual: {consultar_saldo()}")
    print(f"Costo estimado: ~{costo} créditos ({len(pendientes)} x {CREDITOS_POR_IMAGEN})")
    if input("¿Continuar? (s/n): ").strip().lower() != "s":
        print("Cancelado. No se gastó ningún crédito.")
        return

    fallidas, completadas = [], 0
    total_tandas = (len(pendientes) + LOTE - 1) // LOTE

    for inicio in range(0, len(pendientes), LOTE):
        tanda = pendientes[inicio:inicio + LOTE]
        print(f"\n--- Tanda {inicio // LOTE + 1}/{total_tandas} ---")

        tareas = {}
        for ts, prompt in tanda:
            task_id, err = crear_tarea(componer(prompt, brand), modelo)
            if err:
                print(f"  [{ts}] X no se pudo enviar: {err}")
                fallidas.append(ts)
            else:
                tareas[ts] = task_id
                print(f"  [{ts}] enviada")
            time.sleep(0.6)

        transcurrido = 0
        while tareas and transcurrido < TIMEOUT_TAREA:
            time.sleep(ESPERA_POLL)
            transcurrido += ESPERA_POLL
            for ts in list(tareas.keys()):
                estado, urls, msg = consultar_tarea(tareas[ts])
                if estado == "success" and urls:
                    destino = os.path.join(rutas["imagenes"], f"img_{ts}.png")
                    if descargar(urls[0], destino):
                        print(f"  [{ts}] OK guardada")
                        completadas += 1
                    else:
                        print(f"  [{ts}] ! generada pero falló la descarga")
                        fallidas.append(ts)
                    del tareas[ts]
                elif estado == "fail":
                    print(f"  [{ts}] X falló: {msg}")
                    fallidas.append(ts)
                    del tareas[ts]

        for ts in tareas:
            print(f"  [{ts}] ! se agotó el tiempo de espera")
            fallidas.append(ts)

    print("\n" + "=" * 45)
    print(f"OK Imágenes generadas en esta corrida: {completadas}")
    if fallidas:
        print(f"!  Con problemas: {len(fallidas)} -> {', '.join(sorted(set(fallidas)))}")
        print("\nVuelve a correr el mismo comando para reintentar solo las que faltan.")
        print("(Las tareas fallidas no se cobran.)")
    else:
        print("Todas salieron bien.")
    print(f"\nCarpeta: {rutas['imagenes']}")


if __name__ == "__main__":
    main()
