"""Menú principal con navegación por teclado y ratón."""
import math
import pygame
from settings import *
from scenes.base import Scene
from world.background import Background
from graphics.raster import draw_bezier, fill_polygon, fill_circle
from graphics import transforms as T
from utils.ui import text

ITEMS = ["Jugar", "Ayuda", "Puntajes", "Créditos", "Salir"]
THEME = {"cielo_arriba": [18, 20, 38], "cielo_abajo": [76, 44, 80], "pilares": [30, 28, 52],
         "tile": [60, 60, 90], "acento": [180, 190, 240]}


class MenuScene(Scene):
    def __init__(self, app):
        super().__init__(app)
        self.sel = 0
        self.t = 0
        self.bg = Background(THEME, seed=11)
        self.rects = [pygame.Rect(0, 0, 260, 44) for _ in ITEMS]
        for i, r in enumerate(self.rects):
            r.center = (W // 2 - 140, 262 + i * 48)
        app.audio.play_music("calma")

    def activate(self, i):
        self.app.audio.play("click")
        name = ITEMS[i]
        if name == "Jugar":
            from scenes.game import GameScene
            self.app.session = self.app.new_session()
            self.app.change_scene(GameScene(self.app, 0))
        elif name == "Ayuda":
            from scenes.info import HelpScene
            self.app.change_scene(HelpScene(self.app))
        elif name == "Puntajes":
            from scenes.info import ScoresScene
            self.app.change_scene(ScoresScene(self.app))
        elif name == "Créditos":
            from scenes.info import CreditsScene
            self.app.change_scene(CreditsScene(self.app))
        else:
            self.app.running = False

    def handle_event(self, e):
        if e.type == pygame.KEYDOWN:
            if e.key in (pygame.K_UP, pygame.K_w):
                self.sel = (self.sel - 1) % len(ITEMS)
                self.app.audio.play("click")
            elif e.key in (pygame.K_DOWN, pygame.K_s):
                self.sel = (self.sel + 1) % len(ITEMS)
                self.app.audio.play("click")
            elif e.key in (pygame.K_RETURN, pygame.K_SPACE):
                self.activate(self.sel)
            elif e.key == pygame.K_m:
                self.app.audio.toggle_mute()
        elif e.type == pygame.MOUSEMOTION:
            for i, r in enumerate(self.rects):
                if r.collidepoint(e.pos) and self.sel != i:
                    self.sel = i
        elif e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
            for i, r in enumerate(self.rects):
                if r.collidepoint(e.pos):
                    self.activate(i)

    def update(self):
        self.t += 1

    def draw(self, screen):
        self.bg.draw(screen, self.t * 1.2, 0)
        f = self.app.fonts
        sw = math.sin(self.t / 40) * 30
        for x in (120, 300, 520, 760):
            draw_bezier(screen, (200, 205, 245), [(x, 0), (x + sw, 80), (x - sw, 150), (x + sw * .5, 210 + (x % 3) * 20)], 1)
        text(screen, f[72], "MAREN", (W // 2 - 136, 90), (200, 40, 150), center=True, shadow=False)
        text(screen, f[72], "MAREN", (W // 2 - 140, 86), (255, 226, 120), center=True)
        text(screen, f[44], "Hilos de Ceniza", (W // 2 - 140, 148), (230, 120, 140), center=True)
        for i, (name, r) in enumerate(zip(ITEMS, self.rects)):
            on = i == self.sel
            text(screen, f[44] if on else f[30], name, r.center, GOLD if on else (200, 200, 225), center=True)
            if on:
                for sgn in (-1, 1):
                    m = T.compose(T.translate(r.centerx + sgn * 100, r.centery), T.rotate(0 if sgn > 0 else math.pi))
                    fill_polygon(screen, SILK, T.apply(m, [(-14, -2), (14, 0), (-14, 2)]))
        hero = self.app.sprites["hero"]["idle"][(self.t // 30) % 2][1]
        big = pygame.transform.scale(hero, (hero.get_width() * 4, hero.get_height() * 4))
        screen.blit(big, (W - 380, H - 345))
        text(screen, f[22], "Flechas o ratón: elegir    Enter: aceptar    M: silenciar", (W // 2, H - 24), (170, 170, 200), center=True)
