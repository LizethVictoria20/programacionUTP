"""Transformaciones geométricas 2D con matrices homogéneas 3x3."""
import math


def identity():
    return [[1, 0, 0], [0, 1, 0], [0, 0, 1]]


def mul(a, b):
    return [[sum(a[i][k] * b[k][j] for k in range(3)) for j in range(3)] for i in range(3)]


def translate(tx, ty):
    return [[1, 0, tx], [0, 1, ty], [0, 0, 1]]


def rotate(rad):
    c, s = math.cos(rad), math.sin(rad)
    return [[c, -s, 0], [s, c, 0], [0, 0, 1]]


def scale(sx, sy):
    return [[sx, 0, 0], [0, sy, 0], [0, 0, 1]]


def compose(*ms):
    """compose(A, B, C) = A·B·C  (se aplica primero C)."""
    r = identity()
    for m in ms:
        r = mul(r, m)
    return r


def apply(m, pts):
    return [(m[0][0] * x + m[0][1] * y + m[0][2],
             m[1][0] * x + m[1][1] * y + m[1][2]) for x, y in pts]
