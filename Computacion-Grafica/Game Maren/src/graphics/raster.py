"""Algoritmos de rasterización implementados manualmente.

- Bresenham (líneas)
- Punto medio (circunferencias)
- Relleno por inundación (flood fill por scanline)
- Relleno de polígonos (scanline, regla par-impar)
- Curvas de Bézier cúbicas (de Casteljau / forma polinómica)
"""
import math


def plot(surf, color, x, y, t=1):
    """Pinta un 'píxel' de tamaño t (Surface.fill recorta fuera de límites)."""
    surf.fill(color, (int(x) - t // 2, int(y) - t // 2, t, t))


def bresenham(x0, y0, x1, y1):
    """Devuelve la lista de puntos de la recta (algoritmo de Bresenham)."""
    x0, y0, x1, y1 = int(round(x0)), int(round(y0)), int(round(x1)), int(round(y1))
    dx, dy = abs(x1 - x0), -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    pts = []
    while True:
        pts.append((x0, y0))
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy
    return pts


def draw_line(surf, color, a, b, t=1):
    for x, y in bresenham(a[0], a[1], b[0], b[1]):
        plot(surf, color, x, y, t)


def midpoint_circle(cx, cy, r):
    """Puntos de la circunferencia por el algoritmo del punto medio (8 simetrías)."""
    cx, cy, r = int(cx), int(cy), int(r)
    pts = []
    x, y, d = 0, r, 1 - r
    while x <= y:
        for px, py in ((x, y), (y, x), (-x, y), (-y, x), (x, -y), (y, -x), (-x, -y), (-y, -x)):
            pts.append((cx + px, cy + py))
        if d < 0:
            d += 2 * x + 3
        else:
            d += 2 * (x - y) + 5
            y -= 1
        x += 1
    return pts


def draw_circle(surf, color, c, r, t=1):
    for x, y in midpoint_circle(c[0], c[1], r):
        plot(surf, color, x, y, t)


def fill_circle(surf, color, c, r):
    """Círculo relleno: spans horizontales generados con el punto medio."""
    cx, cy, r = int(c[0]), int(c[1]), int(r)
    x, y, d = 0, r, 1 - r
    while x <= y:
        surf.fill(color, (cx - x, cy + y, 2 * x + 1, 1))
        surf.fill(color, (cx - x, cy - y, 2 * x + 1, 1))
        surf.fill(color, (cx - y, cy + x, 2 * y + 1, 1))
        surf.fill(color, (cx - y, cy - x, 2 * y + 1, 1))
        if d < 0:
            d += 2 * x + 3
        else:
            d += 2 * (x - y) + 5
            y -= 1
        x += 1


def flood_fill(surf, x, y, new_color):
    """Relleno por inundación (scanline, 4-conectado) sobre una Surface."""
    w, h = surf.get_size()
    if not (0 <= x < w and 0 <= y < h):
        return
    target = surf.get_at((x, y))
    new = tuple(new_color) + ((255,) if len(new_color) == 3 else ())
    if tuple(target) == new:
        return
    stack = [(x, y)]
    while stack:
        x, y = stack.pop()
        if surf.get_at((x, y)) != target:
            continue
        x1 = x
        while x1 > 0 and surf.get_at((x1 - 1, y)) == target:
            x1 -= 1
        x2 = x
        while x2 < w - 1 and surf.get_at((x2 + 1, y)) == target:
            x2 += 1
        surf.fill(new, (x1, y, x2 - x1 + 1, 1))
        for ny in (y - 1, y + 1):
            if 0 <= ny < h:
                inrun = False
                for xi in range(x1, x2 + 1):
                    if surf.get_at((xi, ny)) == target:
                        if not inrun:
                            stack.append((xi, ny))
                            inrun = True
                    else:
                        inrun = False


def fill_polygon(surf, color, pts):
    """Relleno de polígono por scanline (regla par-impar)."""
    n = len(pts)
    if n < 3:
        return
    ys = [p[1] for p in pts]
    for y in range(int(math.floor(min(ys))), int(math.ceil(max(ys))) + 1):
        yc = y + 0.5
        xs = []
        for i in range(n):
            x0, y0 = pts[i]
            x1, y1 = pts[(i + 1) % n]
            if y0 == y1:
                continue
            if (y0 <= yc < y1) or (y1 <= yc < y0):
                xs.append(x0 + (yc - y0) * (x1 - x0) / (y1 - y0))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            xa, xb = int(round(xs[i])), int(round(xs[i + 1]))
            surf.fill(color, (xa, y, max(1, xb - xa), 1))


def bezier_point(p0, p1, p2, p3, t):
    u = 1 - t
    a, b, c, d = u * u * u, 3 * u * u * t, 3 * u * t * t, t * t * t
    return (a * p0[0] + b * p1[0] + c * p2[0] + d * p3[0],
            a * p0[1] + b * p1[1] + c * p2[1] + d * p3[1])


def bezier_points(p0, p1, p2, p3, n=24):
    return [bezier_point(p0, p1, p2, p3, i / n) for i in range(n + 1)]


def draw_bezier(surf, color, ctrl, t=1, n=24, upto=1.0):
    pts = bezier_points(*ctrl, n=n)
    m = max(1, int(n * upto))
    for a, b in zip(pts[:m], pts[1:m + 1]):
        draw_line(surf, color, a, b, t)
