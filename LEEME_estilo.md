# Cambio de estilo visual — de palitos a cartoon limpio

---

## Qué cambia y qué no

| | Antes | Ahora |
|---|---|---|
| Cabeza | círculo con puntos por ojos | óvalo grande, ojos con pupila y brillo |
| Extremidades | líneas delgadas | trazo grueso con manos y pies redondos |
| Piso | nada | sombra suave, el personaje ya no flota |
| Fondo | blanco plano | blanco plano (**no cambia**) |
| Colores | planos | planos (**no cambia**) |

El fondo y los colores se quedan planos a propósito. Es lo que hace que la
imagen se lea en un segundo, y es la diferencia entre un explicativo y una
miniatura recargada.

---

## Instalación (2 archivos)

**1. `brand.json`** → reemplaza el de `canales/doodle/brand.json`

Cambian dos campos: `ancla_estilo` y `cierre_estilo`. Son los que van al
principio y al final de cada prompt de Kie.ai, así que a partir de ahora todas
las imágenes que generes salen en el estilo nuevo, sin que tengas que
acordarte de nada.

**2. `doodle.py`** → va en la raíz de `video-vox`, junto a los demás scripts

Es la librería con la que yo dibujo las escenas de datos. Actualizada para que
mis gráficas y comparaciones se vean del mismo estilo que tus escenas de Kie.ai.

---

## Sobre las tres referencias que me mandaste

**La primera (el monito pensando con la palomita)** es la buena, y es la que
usé como modelo. Dato curioso: esa la generó Kie.ai con mi prompt del video 3,
es tu `img_0011`. O sea que tu material ya iba en esa dirección.

**Las otras dos son miniaturas, no escenas.** Ese estilo recargado con neón,
gráficas flotando y muchos elementos funciona para que alguien haga clic, pero
como escena dentro del video tiene dos problemas: el espectador no alcanza a
procesar qué le estás mostrando en los 5 segundos que dura, y en el nicho de
finanzas ese look está asociado a canales de promesas rápidas.

Tu ventaja competitiva es que citas investigación real. El estilo visual debe
respaldar eso, no pelearse con eso.

**Para miniaturas sí puedes usar ese estilo.** Ahí el objetivo es distinto:
detener el scroll. Son dos trabajos diferentes y está bien que se vean
distintos.

---

## ¿Es más viral que los palitos?

Con matices:

**Sí ayuda** que el personaje se vea más pulido. Sube la percepción de calidad
del canal y la gente asume que el contenido también está mejor hecho.

**Pero no es lo que más pesa.** Lo que mueve la retención es que cada imagen
se entienda de inmediato y que cambie a buen ritmo. Un palito bien colocado
retiene más que un dibujo elaborado que tarda en leerse.

**Y hay un límite.** Pasando cierto punto de detalle, el espectador empieza a
mirar el dibujo en vez de escuchar lo que dices. En contenido explicativo eso
es una pérdida, no una ganancia.

El punto donde estás ahora —personaje redondeado, expresivo, fondo limpio— es
justo el equilibrio que usan los canales grandes de este formato.

---

## Lo que NO recomiendo cambiar

- **El fondo blanco.** Es lo que hace legible el trazo negro.
- **La paleta corta.** Dos o tres colores por escena. Más colores = menos claro.
- **El texto en pantalla.** Sigue poniéndolo en las escenas de datos, donde yo
  lo dibujo perfecto. Los modelos de IA siguen escribiendo mal en español.

---

## Para el video 4

Cuando armes los prompts, ya no hace falta que hagas nada distinto: el
`ancla_estilo` nuevo se aplica solo. Solo asegúrate de tener créditos en Kie.ai
antes de empezar, para no quedarte a media generación como en el video 3.
