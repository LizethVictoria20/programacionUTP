"""Colisiones y movimiento sobre la rejilla de tiles."""
import pygame
from settings import TILE


def move_x(e, level):
    e.x += e.vx
    e.hit_wall = False
    if e.vx == 0:
        return
    r = e.rect
    for row in range(r.top // TILE, (r.bottom - 1) // TILE + 1):
        for col in range(r.left // TILE, (r.right - 1) // TILE + 1):
            if level.solid(col, row):
                e.x = col * TILE - e.w if e.vx > 0 else (col + 1) * TILE
                e.vx = 0
                e.hit_wall = True
                return


def move_y(e, level):
    e.y += e.vy
    e.on_ground = False
    if e.vy == 0:
        return
    r = e.rect
    for row in range(r.top // TILE, (r.bottom - 1) // TILE + 1):
        for col in range(r.left // TILE, (r.right - 1) // TILE + 1):
            if level.solid(col, row):
                if e.vy > 0:
                    e.y = row * TILE - e.h
                    e.on_ground = True
                else:
                    e.y = (row + 1) * TILE
                e.vy = 0
                return


def circle_rect(cx, cy, r, rect):
    """Colisión círculo-rectángulo (punto más cercano)."""
    px = max(rect.left, min(cx, rect.right))
    py = max(rect.top, min(cy, rect.bottom))
    return (cx - px) ** 2 + (cy - py) ** 2 <= r * r


def segment_hits_rect(a, b, rect, step=10):
    """Muestrea el segmento a-b y comprueba si toca el rectángulo."""
    import math
    dx, dy = b[0] - a[0], b[1] - a[1]
    n = max(1, int(math.hypot(dx, dy) // step))
    for i in range(n + 1):
        t = i / n
        if rect.collidepoint(a[0] + dx * t, a[1] + dy * t):
            return True
    return False
