"""Fondo con parallax: degradado + capas de pilares y hilos colgantes (Bézier)."""
import random
import pygame
from settings import W, H
from graphics.raster import fill_polygon, draw_bezier, fill_circle

LW = 1920


def _lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


class Background:
    def __init__(self, theme, seed=7):
        rnd = random.Random(seed)
        top, bot = theme["cielo_arriba"], theme["cielo_abajo"]
        pil, acc = theme["pilares"], theme["acento"]
        self.sky = pygame.Surface((W, H))
        for y in range(H):
            self.sky.fill(_lerp(top, bot, y / (H - 1)), (0, y, W, 1))
        self.layers = []
        for factor, count, mix, hmin, hmax, wmin, wmax in (
                (0.15, 10, 0.55, 180, 340, 70, 140), (0.35, 7, 0.0, 240, 440, 40, 90)):
            layer = pygame.Surface((LW, H + 60), pygame.SRCALPHA)
            col = _lerp(pil, bot, mix)
            for _ in range(count):
                w = rnd.randint(wmin, wmax)
                x = rnd.randint(0, LW - w)
                top_y = H + 60 - rnd.randint(hmin, hmax)
                pts = [(x, H + 60), (x, top_y + rnd.randint(0, 30)),
                       (x + w // 2, top_y - rnd.randint(10, 40)),
                       (x + w, top_y + rnd.randint(0, 30)), (x + w, H + 60)]
                fill_polygon(layer, col + (255,), pts)
            thread = _lerp(acc, bot, 0.6 if mix else 0.35) + (255,)
            for _ in range(14):
                x = rnd.randint(10, LW - 10)
                L = rnd.randint(80, 260)
                draw_bezier(layer, thread, [(x, 0), (x + rnd.randint(-30, 30), L * 0.4),
                                            (x + rnd.randint(-30, 30), L * 0.7), (x, L)], 1)
                fill_circle(layer, thread, (x, L), 2)
            self.layers.append((factor, layer))

    def draw(self, screen, cam_x, cam_y):
        screen.blit(self.sky, (0, 0))
        for factor, layer in self.layers:
            off = int(cam_x * factor) % LW
            oy = -int(cam_y * factor * 0.5)
            screen.blit(layer, (-off, oy))
            screen.blit(layer, (LW - off, oy))
