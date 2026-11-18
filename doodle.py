"""Biblioteca de dibujo estilo doodle — trazo grueso, colores planos."""

from PIL import Image, ImageDraw, ImageFont

W, H = 1920, 1080
BLANCO = (255, 255, 255)
NEGRO = (0, 0, 0)
ORO = (245, 194, 24)
AZUL = (45, 95, 191)
VERDE = (58, 158, 58)
ROJO = (217, 64, 64)
CAFE = (139, 94, 60)
CIELO = (110, 181, 232)
NARANJA = (245, 130, 13)
ROSA = (240, 168, 178)
GRIS = (170, 178, 190)
NAVY = (10, 37, 64)

FB = "/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf"
FM = "/usr/share/fonts/truetype/google-fonts/Poppins-Medium.ttf"


def fb(t):
    return ImageFont.truetype(FB, t)


def fm(t):
    return ImageFont.truetype(FM, t)


def lienzo(color=BLANCO):
    im = Image.new("RGB", (W, H), color)
    return im, ImageDraw.Draw(im)


def ancho(d, t, f):
    return d.textbbox((0, 0), t, font=f)[2]


def centrado(d, t, f, cx, y, color=NEGRO):
    d.text((cx - ancho(d, t, f) / 2, y), t, font=f, fill=color)


def titulo(d, t, color=NEGRO, y=70, tam=76):
    centrado(d, t, fb(tam), W / 2, y, color)


def _sombra_piso(d, cx, cy, rx, ry, base=(255, 255, 255)):
    """Sombra suave en el piso. base = color del suelo donde cae."""
    for i in range(6, 0, -1):
        t = i / 6
        f = 1 - 0.20 * (1 - t)
        col = tuple(max(0, int(c * f)) for c in base)
        d.ellipse([cx - rx * t, cy - ry * t, cx + rx * t, cy + ry * t], fill=col)


def _ojo(d, cx, cy, r, mirada=(0, 0)):
    """Ojo expresivo: blanco, pupila desplazada y brillo."""
    d.ellipse([cx - r, cy - r * 1.15, cx + r, cy + r * 1.15],
              fill=BLANCO, outline=NEGRO, width=max(int(r * 0.34), 3))
    px, py = cx + mirada[0] * r * 0.42, cy + mirada[1] * r * 0.5
    pr = r * 0.52
    d.ellipse([px - pr, py - pr, px + pr, py + pr], fill=NEGRO)
    br = r * 0.2
    d.ellipse([px - pr * 0.45 - br, py - pr * 0.5 - br,
               px - pr * 0.45 + br, py - pr * 0.5 + br], fill=BLANCO)


def figura(d, cx, cy, s=1.0, cara="neutral", brazo_der=None, brazo_izq=None,
           mirada=(0, 0), sombra=True, suelo=(255, 255, 255)):
    """
    Personaje redondeado y expresivo, al estilo de las escenas de Kie.ai.
    Trazo grueso, extremidades con grosor, ojos con pupila y brillo.
    """
    r = int(88 * s)
    g = max(int(11 * s), 4)
    tt = cy + r - int(6 * s)
    tb = tt + int(150 * s)
    ho = tt + int(26 * s)

    if sombra:
        _sombra_piso(d, cx, tb + int(96 * s), int(88 * s), int(20 * s), suelo)

    # Torso y piernas con extremos redondeados
    d.line([(cx, tt), (cx, tb)], fill=NEGRO, width=g + int(10 * s))
    d.line([(cx, tt), (cx, tb)], fill=BLANCO, width=max(g + int(2 * s), 4))
    for lado in (-1, 1):
        p2 = (cx + lado * int(46 * s), tb + int(88 * s))
        d.line([(cx, tb), p2], fill=NEGRO, width=g + int(9 * s))
        d.line([(cx, tb), p2], fill=BLANCO, width=max(g + int(1 * s), 3))
        # pie
        d.ellipse([p2[0] - int(20 * s), p2[1] - int(9 * s),
                   p2[0] + int(20 * s), p2[1] + int(11 * s)],
                  fill=BLANCO, outline=NEGRO, width=max(int(6 * s), 3))

    def brazo(lado, modo):
        if modo is None:
            fx, fy = cx + lado * int(64 * s), ho + int(82 * s)
        elif modo == "arriba":
            fx, fy = cx + lado * int(56 * s), ho - int(76 * s)
        elif modo == "menton":
            fx, fy = cx + lado * int(26 * s), cy + int(56 * s)
        elif modo == "frente":
            fx, fy = cx + lado * int(96 * s), ho + int(8 * s)
        else:
            fx, fy = cx + lado * int(36 * s), ho + int(96 * s)
        d.line([(cx, ho), (fx, fy)], fill=NEGRO, width=g + int(8 * s))
        d.line([(cx, ho), (fx, fy)], fill=BLANCO, width=max(g, 3))
        # mano
        d.ellipse([fx - int(17 * s), fy - int(17 * s),
                   fx + int(17 * s), fy + int(17 * s)],
                  fill=BLANCO, outline=NEGRO, width=max(int(6 * s), 3))
        return fx, fy

    frente = []
    if brazo_izq == "menton":
        frente.append(-1)
    else:
        p_izq = brazo(-1, brazo_izq)
    if brazo_der == "menton":
        frente.append(1)
    else:
        p_der = brazo(1, brazo_der)

    # Cabeza
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=BLANCO, outline=NEGRO,
              width=g + int(2 * s))

    for lado in frente:
        brazo(lado, "menton")

    er = int(15 * s)
    _ojo(d, cx - int(26 * s), cy - int(6 * s), er, mirada)
    _ojo(d, cx + int(26 * s), cy - int(6 * s), er, mirada)

    if cara == "shock":
        for dx in (-int(26 * s), int(26 * s)):
            d.arc([cx + dx - int(22 * s), cy - int(52 * s),
                   cx + dx + int(22 * s), cy - int(18 * s)],
                  start=200, end=340, fill=NEGRO, width=max(int(7 * s), 3))
        d.ellipse([cx - int(14 * s), cy + int(28 * s),
                   cx + int(14 * s), cy + int(58 * s)], fill=NEGRO)
    elif cara == "triste":
        d.arc([cx - int(24 * s), cy + int(34 * s),
               cx + int(24 * s), cy + int(70 * s)],
              start=200, end=340, fill=NEGRO, width=max(int(7 * s), 3))
    elif cara == "feliz":
        d.arc([cx - int(26 * s), cy + int(10 * s),
               cx + int(26 * s), cy + int(52 * s)],
              start=20, end=160, fill=NEGRO, width=max(int(7 * s), 3))
    else:
        d.arc([cx - int(20 * s), cy + int(22 * s),
               cx + int(20 * s), cy + int(46 * s)],
              start=25, end=155, fill=NEGRO, width=max(int(7 * s), 3))
    return None


def moneda(d, cx, cy, r, color=ORO, fantasma=False):
    if fantasma:
        for a in range(0, 360, 26):
            import math
            x1 = cx + r * math.cos(math.radians(a)); y1 = cy + r * math.sin(math.radians(a))
            x2 = cx + r * math.cos(math.radians(a + 14)); y2 = cy + r * math.sin(math.radians(a + 14))
            d.line([(x1, y1), (x2, y2)], fill=GRIS, width=5)
    else:
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=color, outline=NEGRO, width=6)
        d.ellipse([cx - r * 0.5, cy - r * 0.5, cx + r * 0.5, cy + r * 0.5],
                  outline=NEGRO, width=4)


def billete(d, x, y, w=190, h=95, color=VERDE):
    d.rounded_rectangle([x, y, x + w, y + h], radius=10, fill=color, outline=NEGRO, width=6)
    d.ellipse([x + w / 2 - 22, y + h / 2 - 22, x + w / 2 + 22, y + h / 2 + 22],
              outline=NEGRO, width=5)


def caja_producto(d, x, y, w=180, h=150, color=NARANJA):
    d.rounded_rectangle([x, y, x + w, y + h], radius=12, fill=color, outline=NEGRO, width=7)
    d.line([x, y + h * 0.32, x + w, y + h * 0.32], fill=NEGRO, width=6)
    d.line([x + w / 2, y, x + w / 2, y + h * 0.32], fill=NEGRO, width=6)


def etiqueta_precio(d, x, y, texto, w=230, h=110, color=BLANCO):
    d.polygon([(x, y + h / 2), (x + 46, y), (x + w, y), (x + w, y + h), (x + 46, y + h)],
              fill=color, outline=NEGRO)
    d.line([(x, y + h / 2), (x + 46, y), (x + w, y), (x + w, y + h), (x + 46, y + h), (x, y + h / 2)],
           fill=NEGRO, width=6)
    d.ellipse([x + 56, y + h / 2 - 10, x + 76, y + h / 2 + 10], outline=NEGRO, width=5)
    f = fb(44)
    d.text((x + 96, y + h / 2 - 26), texto, font=f, fill=NEGRO)


def flecha(d, p1, p2, color=NEGRO, g=12, punta=34):
    import math
    d.line([p1, p2], fill=color, width=g)
    a = math.atan2(p2[1] - p1[1], p2[0] - p1[0])
    for giro in (2.6, -2.6):
        d.line([p2, (p2[0] + punta * math.cos(a + giro),
                     p2[1] + punta * math.sin(a + giro))], fill=color, width=g)


def equis(d, x0, y0, x1, y1, color=ROJO, g=18):
    d.line([(x0, y0), (x1, y1)], fill=color, width=g)
    d.line([(x0, y1), (x1, y0)], fill=color, width=g)


def palomita(d, cx, cy, s=1.0, color=VERDE):
    g = int(16 * s)
    d.line([(cx - 40 * s, cy), (cx - 10 * s, cy + 34 * s)], fill=color, width=g)
    d.line([(cx - 10 * s, cy + 34 * s), (cx + 46 * s, cy - 36 * s)], fill=color, width=g)


def globo(d, cx, cy, texto, w=380, h=170, tam=48):
    d.ellipse([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2],
              fill=BLANCO, outline=NEGRO, width=7)
    for i, (dx, dy, r) in enumerate([(-w * 0.28, h * 0.62, 26), (-w * 0.38, h * 0.86, 16)]):
        d.ellipse([cx + dx - r, cy + dy - r, cx + dx + r, cy + dy + r],
                  fill=BLANCO, outline=NEGRO, width=6)
    centrado(d, texto, fb(tam), cx, cy - tam * 0.62)


def barra(d, x, base, w, alto, color, etiqueta=None, valor=None):
    d.rectangle([x, base - alto, x + w, base], fill=color, outline=NEGRO, width=7)
    if valor:
        centrado(d, valor, fb(58), x + w / 2, base - alto - 78)
    if etiqueta:
        centrado(d, etiqueta, fm(38), x + w / 2, base + 24)


def guardar(im, clave, carpeta):
    import os
    os.makedirs(carpeta, exist_ok=True)
    im.save(os.path.join(carpeta, f"img_{clave}.png"))


# ══════════ TRAZO ORGÁNICO ══════════
# Las formas perfectas delatan que es dibujo por computadora.
# Estas funciones meten una irregularidad sutil y REPRODUCIBLE.

import random as _rnd


def _rng(semilla):
    return _rnd.Random(semilla)


def _ondular(pts, amp=6, semilla=7, pasos=5):
    """Convierte una polilínea en una versión con temblor de mano."""
    r = _rng(semilla)
    salida = []
    for i in range(len(pts) - 1):
        x1, y1 = pts[i]
        x2, y2 = pts[i + 1]
        for k in range(pasos):
            t = k / pasos
            x = x1 + (x2 - x1) * t + r.uniform(-amp, amp)
            y = y1 + (y2 - y1) * t + r.uniform(-amp, amp)
            salida.append((x, y))
    salida.append(pts[-1])
    return salida


def linea_org(d, pts, color=NEGRO, g=9, amp=5, semilla=7):
    d.line(_ondular(pts, amp, semilla), fill=color, width=g, joint="curve")


def poligono_org(d, pts, relleno, color=NEGRO, g=10, amp=6, semilla=7):
    p = _ondular(list(pts) + [pts[0]], amp, semilla)
    d.polygon(p, fill=relleno)
    d.line(p, fill=color, width=g, joint="curve")


def rect_org(d, caja, relleno, color=NEGRO, g=10, amp=5, semilla=7):
    x0, y0, x1, y1 = caja
    poligono_org(d, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)],
                 relleno, color, g, amp, semilla)


def elipse_org(d, cx, cy, rx, ry, relleno, color=NEGRO, g=10, amp=5, semilla=7):
    import math as _m
    pts = [(cx + rx * _m.cos(_m.radians(a)), cy + ry * _m.sin(_m.radians(a)))
           for a in range(0, 360, 15)]
    poligono_org(d, pts, relleno, color, g, amp, semilla)


def terreno(d, y_base, altura=200, color=CAFE, semilla=3, desde_izq=True):
    """Ladera o suelo irregular, como la roca de la referencia."""
    r = _rng(semilla)
    pts = []
    n = 9
    for i in range(n + 1):
        x = W * i / n
        t = i / n if desde_izq else 1 - i / n
        y = y_base - altura * t + r.uniform(-26, 26)
        pts.append((x, y))
    poly = pts + [(W, H + 40), (0, H + 40)]
    d.polygon(poly, fill=color)
    d.line(_ondular(pts, 7, semilla), fill=NEGRO, width=11, joint="curve")
    # grietas
    for i in range(3):
        bx = W * (0.25 + 0.25 * i)
        by = y_base - altura * (0.25 + 0.25 * i) + 60
        linea_org(d, [(bx, by), (bx + 90, by + 55)], NEGRO, 6, 6, semilla + i)


def lineas_esfuerzo(d, cx, cy, n=3, largo=44, sep=22, ang=0, color=NEGRO, g=7):
    """Las rayitas de esfuerzo o movimiento alrededor de la acción."""
    import math as _m
    for i in range(n):
        off = (i - (n - 1) / 2) * sep
        x = cx + off * _m.cos(_m.radians(ang + 90))
        y = cy + off * _m.sin(_m.radians(ang + 90))
        d.line([(x, y),
                (x + largo * _m.cos(_m.radians(ang)),
                 y + largo * _m.sin(_m.radians(ang)))],
               fill=color, width=g)


def cejas(d, cx, cy, s=1.0, emocion="neutral"):
    g = max(int(9 * s), 4)
    dy = int(38 * s)
    ancho_c = int(26 * s)
    sep = int(26 * s)
    if emocion == "enojo":
        d.line([(cx - sep - ancho_c, cy - dy - int(10 * s)),
                (cx - sep + ancho_c, cy - dy + int(8 * s))], fill=NEGRO, width=g)
        d.line([(cx + sep - ancho_c, cy - dy + int(8 * s)),
                (cx + sep + ancho_c, cy - dy - int(10 * s))], fill=NEGRO, width=g)
    elif emocion == "sorpresa":
        for lado in (-1, 1):
            d.arc([cx + lado * sep - ancho_c, cy - dy - int(20 * s),
                   cx + lado * sep + ancho_c, cy - dy + int(16 * s)],
                  start=200, end=340, fill=NEGRO, width=g)
    elif emocion == "triste":
        d.line([(cx - sep - ancho_c, cy - dy + int(8 * s)),
                (cx - sep + ancho_c, cy - dy - int(8 * s))], fill=NEGRO, width=g)
        d.line([(cx + sep - ancho_c, cy - dy - int(8 * s)),
                (cx + sep + ancho_c, cy - dy + int(8 * s))], fill=NEGRO, width=g)
