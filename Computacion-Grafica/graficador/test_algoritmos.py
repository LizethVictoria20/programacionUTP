"""Pruebas rápidas de los algoritmos:  python test_algoritmos.py"""
import math
import algoritmos as alg


def test_lineas():
    for p in [(0, 0, 10, 3), (5, 5, -4, 9), (0, 0, 0, 7), (3, 3, 3, 3), (10, 0, 0, 10)]:
        for f in (alg.dda, alg.bresenham_linea):
            pts = f(*p)
            assert pts[0] == p[:2] and pts[-1] == p[2:], (f.__name__, p)
            assert len(pts) == max(abs(p[2] - p[0]), abs(p[3] - p[1])) + 1
    # Ambos algoritmos deben diferir como máximo en 1 pixel por columna/fila
    a, b = alg.dda(0, 0, 20, 7), alg.bresenham_linea(0, 0, 20, 7)
    assert all(abs(p[1] - q[1]) <= 1 for p, q in zip(a, b))


def test_circunferencia():
    r = 30
    for x, y in alg.bresenham_circunferencia(100, 100, r):
        assert abs(math.hypot(x - 100, y - 100) - r) < 0.8


def test_elipse():
    for x, y in alg.elipse(0, 0, 40, 20):
        assert abs((x / 40) ** 2 + (y / 20) ** 2 - 1) < 0.1


def test_bezier():
    pts = alg.bezier_cubica((0, 0), (10, 50), (60, 50), (70, 0))
    assert pts[0] == (0, 0) and pts[-1] == (70, 0)


def test_relleno():
    spans = alg.rellenar_poligono([(0, 0), (10, 0), (10, 10), (0, 10)])
    assert len(spans) == 10 and all(s[1] == 0 and s[2] == 10 for s in spans)


if __name__ == "__main__":
    for nombre, f in list(globals().items()):
        if nombre.startswith("test_"):
            f()
            print("OK", nombre)
