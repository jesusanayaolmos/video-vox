# video-vox

Pipeline en Python para producir videos de YouTube de forma semiautomática para varios canales, cada uno con su propia identidad visual.

A partir de un guion o de un audio ya grabado, genera la voz, crea las imágenes con IA y arma el video final.

## Características

- **Multicanal:** una sola instalación para varios canales; cada uno tiene su carpeta, su `brand.json` y sus archivos, sin mezclarse.
- **Estilo visual por canal:** cada canal define su estilo de imagen (dibujo, fotografía, etc.) en su configuración.
- **Dos flujos de trabajo:** desde un guion (genera la voz) o desde un audio ya grabado (lo transcribe con timestamps).
- **Generación de voz e imágenes** mediante APIs externas (ElevenLabs y Kie.ai).
- **Validación de canal:** si el nombre del canal no existe, el script lo indica y no escribe nada.
- **Aviso de declaración de IA** al terminar el render, para los canales que lo requieren en YouTube.

## Requisitos

- Python 3
- Dependencias listadas en `requirements.txt`
- Claves de API de los servicios utilizados (ElevenLabs y Kie.ai)

## Instalación

```bash
git clone <URL-del-repositorio>
cd video-vox
pip install -r requirements.txt
copy .env.example .env
```

Abre `.env` y completa tus claves de API siguiendo la plantilla. Nunca subas tu archivo `.env` al repositorio.

## Estructura

```
video-vox/
├── canal.py                # resuelve las rutas de cada canal
├── config.py               # configuración general
├── clients/
│   ├── elevenlabs_client.py
│   └── kieai_client.py
├── transcribir.py
├── generar_voz.py
├── generar_imagenes.py
├── armar_video_pro.py
├── .env.example
└── requirements.txt
```

Las carpetas de cada canal se crean de forma local dentro de `canales/<canal>/`:

```
canales/<canal>/
├── brand.json     # identidad y estilo visual
├── guiones/       # guiones y prompts
├── imagenes/      # imágenes generadas
└── salida/        # audios, timestamps y video final
```

## Uso

Todos los comandos reciben el canal como primer argumento:

```bash
python transcribir.py <canal> mi_audio.mp3
python generar_voz.py <canal> mi_guion.txt
python generar_imagenes.py <canal> prompts_imagen.txt
python armar_video_pro.py <canal>
```

### Flujo desde un guion

1. Colocar el guion en `canales/<canal>/guiones/`.
2. `python generar_voz.py <canal> guion.txt` genera el audio y los timestamps.
3. Redactar los prompts de imagen a partir de los timestamps.
4. `python generar_imagenes.py <canal> prompts.txt`
5. `python armar_video_pro.py <canal>`

### Flujo desde un audio grabado

1. Colocar el MP3 en `canales/<canal>/salida/`.
2. `python transcribir.py <canal> audio.mp3` genera los timestamps.
3. Redactar los prompts de imagen a partir de los timestamps.
4. `python generar_imagenes.py <canal> prompts.txt`
5. `python armar_video_pro.py <canal>`

## Configuración de cada canal (`brand.json`)

| Campo | Descripción |
|---|---|
| `ancla_estilo` | Texto con el que empieza cada prompt de imagen |
| `cierre_estilo` | Texto con el que termina cada prompt (lo que se debe evitar) |
| `modelo_imagen` | Modelo de Kie.ai que se usa para las imágenes |
| `declarar_ia_en_youtube` | Indica si el canal debe declarar contenido generado con IA al subir |

## Declaración de IA en YouTube

YouTube pide declarar el contenido que muestra escenas realistas que no ocurrieron. Los canales con estilo fotográfico deben activar `declarar_ia_en_youtube`; el script lo recuerda al terminar el render.
