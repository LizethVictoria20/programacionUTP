"""
algoritmos.py - Algoritmos de rasterización implementados a mano.

Este módulo NO depende de pygame: solo calcula listas de píxeles (x, y)
o "spans" horizontales (y, x_inicio, x_fin) para el relleno.
La interfaz (interfaz.py) es la encargada de pintarlos en pantalla.
"""
import math


# ----------------------------------------------------------------------
# LÍNEAS
# ----------------------------------------------------------------------
def dda(x0, y0, x1, y1):
    """Línea con el algoritmo DDA (Analizador Diferencial Digital).

    Se avanza en el eje de mayor variación (pasos = max(|dx|, |dy|)) y se
    suma en cada paso un incremento constante (xi, yi) con aritmética
    de punto flotante, redondeando al pixel más cercano.
    """
    dx, dy = x1 - x0, y1 - y0
    pasos = max(abs(dx), abs(dy))
    if pasos == 0:
        return [(x0, y0)]
    xi, yi = dx / pasos, dy / pasos
    x, y = float(x0), float(y0)
    puntos = []
    for _ in range(pasos + 1):
        puntos.append((math.floor(x + 0.5), math.floor(y + 0.5)))
        x += xi
        y += yi
    return puntos


def bresenham_linea(x0, y0, x1, y1):
    """Línea con Bresenham (solo aritmética entera, válido en los 8 octantes)."""
    puntos = []
    dx, dy = abs(x1 - x0), abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx - dy
    x, y = x0, y0
    while True:
        puntos.append((x, y))
        if x == x1 and y == y1:
            break
        e2 = 2 * err
        if e2 > -dy:
            err -= dy
            x += sx
        if e2 < dx:
            err += dx
            y += sy
    return puntos


# ----------------------------------------------------------------------
# CIRCUNFERENCIA Y ELIPSE
# ----------------------------------------------------------------------
def bresenham_circunferencia(cx, cy, r):
    """Circunferencia con Bresenham (punto medio) usando simetría de 8 octantes.

    Parámetro de decisión inicial d = 3 - 2r.
        d < 0  -> se elige el pixel E   : d += 4x + 6
        d >= 0 -> se elige el pixel SE  : d += 4(x - y) + 10 ; y -= 1
    """
    r = abs(int(r))
    if r == 0:
        return [(cx, cy)]
    puntos = []
    x, y, d = 0, r, 3 - 2 * r
    while x <= y:
        for px, py in ((x, y), (y, x), (-x, y), (-y, x),
                       (x, -y), (y, -x), (-x, -y), (-y, -x)):
            puntos.append((cx + px, cy + py))
        if d < 0:
            d += 4 * x + 6
        else:
            d += 4 * (x - y) + 10
            y -= 1
        x += 1
    return list(dict.fromkeys(puntos))      # quita duplicados conservando orden


def elipse(cx, cy, rx, ry):
    """Elipse con el algoritmo del punto medio (dos regiones, simetría de 4 cuadrantes)."""
    rx, ry = abs(int(rx)), abs(int(ry))
    if rx == 0 or ry == 0:                   # elipse degenerada -> segmento
        return bresenham_linea(cx - rx, cy - ry, cx + rx, cy + ry)
    puntos = []

    def simetricos(x, y):
        puntos.extend([(cx + x, cy + y), (cx - x, cy + y),
                       (cx + x, cy - y), (cx - x, cy - y)])

    rx2, ry2 = rx * rx, ry * ry
    x, y = 0, ry
    dx, dy = 0, 2 * rx2 * y
    # Región 1: pendiente de la curva > -1
    p1 = ry2 - rx2 * ry + 0.25 * rx2
    while dx < dy:
        simetricos(x, y)
        x += 1
        dx += 2 * ry2
        if p1 < 0:
            p1 += dx + ry2
        else:
            y -= 1
            dy -= 2 * rx2
            p1 += dx - dy + ry2
    # Región 2: pendiente < -1
    p2 = ry2 * (x + 0.5) ** 2 + rx2 * (y - 1) ** 2 - rx2 * ry2
    while y >= 0:
        simetricos(x, y)
        y -= 1
        dy -= 2 * rx2
        if p2 > 0:
            p2 += rx2 - dy
        else:
            x += 1
            dx += 2 * ry2
            p2 += dx - dy + rx2
    return list(dict.fromkeys(puntos))


# ----------------------------------------------------------------------
# CURVA DE BÉZIER CÚBICA
# ----------------------------------------------------------------------
def bezier_cubica(p0, p1, p2, p3, pasos=None):
    """Bézier cúbica con 4 puntos de control.

        B(t) = (1-t)^3 P0 + 3(1-t)^2 t P1 + 3(1-t) t^2 P2 + t^3 P3 ,  t in [0, 1]

    Se evalúa en 'pasos' valores de t y se unen los puntos consecutivos con
    Bresenham para que la curva no quede con huecos.
    """
    if pasos is None:
        largo = (math.dist(p0, p1) + math.dist(p1, p2) + math.dist(p2, p3))
        pasos = max(20, int(largo / 3))
    muestras = []
    for i in range(pasos + 1):
        t = i / pasos
        u = 1 - t
        a, b, c, d = u ** 3, 3 * u * u * t, 3 * u * t * t, t ** 3
        x = a * p0[0] + b * p1[0] + c * p2[0] + d * p3[0]
        y = a * p0[1] + b * p1[1] + c * p2[1] + d * p3[1]
        muestras.append((round(x), round(y)))
    puntos = []
    for (xa, ya), (xb, yb) in zip(muestras, muestras[1:]):
        puntos.extend(bresenham_linea(xa, ya, xb, yb))
    return puntos


# ----------------------------------------------------------------------
# POLÍGONOS
# ----------------------------------------------------------------------
def poligono(vertices, cerrado=True, linea=bresenham_linea):
    """Une los vértices con segmentos (por defecto con Bresenham)."""
    puntos = []
    n = len(vertices)
    if n == 1:
        return [tuple(vertices[0])]
    limite = n if cerrado else n - 1
    for i in range(limite):
        (xa, ya), (xb, yb) = vertices[i], vertices[(i + 1) % n]
        puntos.extend(linea(xa, ya, xb, yb))
    return puntos


def vertices_rectangulo(p0, p1):
    (x0, y0), (x1, y1) = p0, p1
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def vertices_triangulo(p0, p1):
    """Triángulo isósceles inscrito en el rectángulo definido por p0 y p1."""
    (x0, y0), (x1, y1) = p0, p1
    return [((x0 + x1) // 2, y0), (x1, y1), (x0, y1)]


# ----------------------------------------------------------------------
# RELLENO
# ----------------------------------------------------------------------
def rellenar_poligono(vertices):
    """Relleno por líneas de barrido (scanline) con regla par-impar.

    Devuelve una lista de spans (y, x_inicio, x_fin). Sirve para polígonos
    convexos y cóncavos.
    """
    n = len(vertices)
    if n < 3:
        return []
    ys = [v[1] for v in vertices]
    spans = []
    for y in range(min(ys), max(ys) + 1):
        cortes = []
        for i in range(n):
            (xa, ya), (xb, yb) = vertices[i], vertices[(i + 1) % n]
            if ya == yb:
                continue
            if min(ya, yb) <= y < max(ya, yb):      # intervalo semiabierto
                cortes.append(xa + (y - ya) * (xb - xa) / (yb - ya))
        cortes.sort()
        for k in range(0, len(cortes) - 1, 2):
            spans.append((y, math.ceil(cortes[k]), math.floor(cortes[k + 1])))
    return spans


def rellenar_desde_contorno(contorno):
    """Relleno para figuras convexas (circunferencia, elipse): en cada fila
    se rellena entre el pixel más a la izquierda y el más a la derecha."""
    filas = {}
    for x, y in contorno:
        if y in filas:
            a, b = filas[y]
            filas[y] = (min(a, x), max(b, x))
        else:
            filas[y] = (x, x)
    return [(y, a, b) for y, (a, b) in sorted(filas.items())]
