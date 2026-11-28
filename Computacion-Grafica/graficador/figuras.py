"""
figuras.py - Modelo de las figuras del graficador (lógica, sin pygame).

Una Figura guarda sus puntos de control tal como los da el usuario y sabe
calcular su contorno y su relleno llamando a algoritmos.py.
"""
import math
import algoritmos as alg

TIPOS = {
    "dda":            "Línea DDA",
    "bresenham":      "Línea Bresenham",
    "circunferencia": "Circunferencia",
    "elipse":         "Elipse",
    "rectangulo":     "Rectángulo",
    "triangulo":      "Triángulo",
    "poligono":       "Polígono",
    "bezier":         "Curva Bézier",
}


class Figura:
    def __init__(self, tipo, puntos, color, relleno=False, grosor=1):
        self.tipo = tipo
        self.puntos = list(puntos)      # puntos de control (clics del usuario)
        self.color = color
        self.relleno = relleno
        self.grosor = grosor

    # -- geometría auxiliar -------------------------------------------
    def _vertices(self):
        p = self.puntos
        if self.tipo == "rectangulo":
            return alg.vertices_rectangulo(p[0], p[1])
        if self.tipo == "triangulo":
            return alg.vertices_triangulo(p[0], p[1])
        if self.tipo == "poligono":
            return p
        return []

    def _circulo(self):
        (cx, cy), (bx, by) = self.puntos[0], self.puntos[1]
        return cx, cy, round(math.hypot(bx - cx, by - cy))

    def _elipse(self):
        (x0, y0), (x1, y1) = self.puntos[0], self.puntos[1]
        return (x0 + x1) // 2, (y0 + y1) // 2, abs(x1 - x0) // 2, abs(y1 - y0) // 2

    # -- API pública --------------------------------------------------
    def contorno(self):
        """Lista de píxeles del trazo."""
        p, t = self.puntos, self.tipo
        if t == "dda":
            return alg.dda(*p[0], *p[1])
        if t == "bresenham":
            return alg.bresenham_linea(*p[0], *p[1])
        if t == "circunferencia":
            return alg.bresenham_circunferencia(*self._circulo())
        if t == "elipse":
            return alg.elipse(*self._elipse())
        if t == "bezier" and len(p) == 4:
            return alg.bezier_cubica(*p)
        if t in ("rectangulo", "triangulo", "poligono"):
            return alg.poligono(self._vertices())
        return []

    def spans(self):
        """Spans horizontales (y, xa, xb) del relleno ([] si no aplica)."""
        if not self.relleno:
            return []
        if self.tipo in ("rectangulo", "triangulo", "poligono"):
            return alg.rellenar_poligono(self._vertices())
        if self.tipo in ("circunferencia", "elipse"):
            return alg.rellenar_desde_contorno(self.contorno())
        return []
