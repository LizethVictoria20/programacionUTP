"""Carga de niveles desde JSON y 'horneado' del mapa de tiles en una sola Surface."""
import json
import os
import random
import pygame
from settings import TILE, LEVEL_DIR
from graphics.raster import draw_line, draw_bezier, fill_polygon
from world.background import Background


class Level:
    def __init__(self, filename):
        with open(os.path.join(LEVEL_DIR, filename), encoding="utf-8") as f:
            d = json.load(f)
        self.name = d["nombre"]
        self.theme = d["tema"]
        self.music = d.get("musica", "calma")
        rows = d["mapa"]
        self.cols = max(len(r) for r in rows)
        self.rows = [r.ljust(self.cols) for r in rows]
        self.rows_n = len(rows)
        self.width, self.height = self.cols * TILE, self.rows_n * TILE
        self.spawns, self.spikes = [], []
        for r, row in enumerate(self.rows):
            for c, ch in enumerate(row):
                if ch in "PcfBohbE":
                    self.spawns.append((ch, c, r))
                elif ch == "^":
                    self.spikes.append(pygame.Rect(c * TILE + 4, r * TILE + TILE // 2, TILE - 8, TILE // 2))
        self.tiles = self._bake()
        self.bg = Background(self.theme)

    def solid(self, c, r):
        if c < 0 or c >= self.cols or r < 0:
            return True
        if r >= self.rows_n:
            return False
        return self.rows[r][c] == "#"

    def _bake(self):
        rnd = random.Random(3)
        surf = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        base = self.theme["tile"]
        acc = self.theme["acento"]
        for r in range(self.rows_n):
            for c in range(self.cols):
                ch = self.rows[r][c]
                x, y = c * TILE, r * TILE
                if ch == "#":
                    v = rnd.randint(-8, 8)
                    col = tuple(max(0, min(255, k + v)) for k in base)
                    dark = tuple(int(k * 0.6) for k in col)
                    light = tuple(min(255, int(k * 1.35) + 10) for k in col)
                    surf.fill(col, (x, y, TILE, TILE))
                    surf.fill(dark, (x, y + TILE - 3, TILE, 3))
                    surf.fill(dark, (x + TILE - 2, y, 2, TILE))
                    if not self.solid(c, r - 1):
                        surf.fill(light, (x, y, TILE, 4))
                        for _ in range(2):
                            gx = x + rnd.randint(4, TILE - 4)
                            draw_line(surf, acc, (gx, y), (gx + rnd.randint(-3, 3), y - rnd.randint(3, 7)), 1)
                    if r + 1 < self.rows_n and not self.solid(c, r + 1) and rnd.random() < 0.5:
                        gx = x + rnd.randint(6, TILE - 6)
                        L = rnd.randint(10, 26)
                        draw_bezier(surf, acc, [(gx, y + TILE), (gx + 4, y + TILE + L * .4),
                                                (gx - 4, y + TILE + L * .7), (gx, y + TILE + L)], 1, n=8)
                    for _ in range(rnd.randint(0, 2)):
                        px, py = x + rnd.randint(4, TILE - 4), y + rnd.randint(8, TILE - 6)
                        draw_line(surf, dark, (px, py), (px + rnd.randint(-8, 8), py + rnd.randint(2, 8)), 1)
                elif ch == "^":
                    for k in range(3):
                        bx = x + 4 + k * 11
                        pts = [(bx, y + TILE), (bx + 5, y + 10 + (k % 2) * 4), (bx + 11, y + TILE)]
                        fill_polygon(surf, (170, 176, 196), pts)
                        draw_line(surf, (30, 30, 44), pts[0], pts[1], 1)
                        draw_line(surf, (30, 30, 44), pts[1], pts[2], 1)
        return surf
