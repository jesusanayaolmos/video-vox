"""
Cómo usar las funciones nuevas de doodle.py.
Corre esto para ver una muestra: python EJEMPLOS.py
"""
import doodle as D

# ── 1. Escena con terreno irregular (como la de la roca) ──
im, d = D.lienzo(D.CIELO)
D.terreno(d, 900, 420, D.CAFE, semilla=5)          # ladera con grietas
D.figura(d, 700, 470, 1.5, cara="shock",
         brazo_der="frente", suelo=D.CAFE)          # suelo= para la sombra
D.cejas(d, 700, 470, 1.5, "enojo")                  # enojo | sorpresa | triste
D.lineas_esfuerzo(d, 520, 470, 3, 44, 24, 180)      # rayitas de esfuerzo
im.save("ejemplo_terreno.png")

# ── 2. Objeto con trazo de mano, no geométrico ──
im, d = D.lienzo()
D.titulo(d, "TRAZO ORGÁNICO")
D.rect_org(d, (300, 400, 700, 700), D.NARANJA, semilla=11)
D.elipse_org(d, 1000, 550, 160, 160, D.ORO, semilla=12)
D.poligono_org(d, [(1300, 700), (1500, 380), (1700, 700)], D.VERDE, semilla=13)
im.save("ejemplo_formas.png")

# ── 3. Personaje expresivo ──
im, d = D.lienzo()
for i, (cara, emo, brazo) in enumerate([
        ("neutral", "sorpresa", "menton"),
        ("shock", "enojo", "arriba"),
        ("triste", "triste", None)]):
    x = 400 + i * 560
    D.figura(d, x, 450, 1.5, cara=cara, brazo_der=brazo, mirada=(0.2, -0.4))
    D.cejas(d, x, 450, 1.5, emo)
im.save("ejemplo_caras.png")

print("Listo: ejemplo_terreno.png, ejemplo_formas.png, ejemplo_caras.png")
