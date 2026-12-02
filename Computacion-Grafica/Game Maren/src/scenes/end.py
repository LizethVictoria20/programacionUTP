"""Pantalla final (victoria o derrota): resumen, puntaje y registro del nombre."""
import pygame
from settings import *
from scenes.base import Scene
from scenes.menu import THEME
from world.background import Background
from utils.ui import text, fmt_time
from utils.storage import add_score


class EndScene(Scene):
    def __init__(self, app, victory):
        super().__init__(app)
        self.victory = victory
        s = app.session
        self.base = s["puntaje"]
        self.bonus_vidas = s["vidas"] * 100 if victory else 0
        self.bonus_tiempo = max(0, 2000 - (s["tiempo"] // FPS) * 2) if victory else 0
        self.total = self.base + self.bonus_vidas + self.bonus_tiempo
        self.name = ""
        self.t = 0
        self.bg = Background(THEME, seed=11)
        app.audio.play_music("calma")

    def handle_event(self, e):
        if e.type != pygame.KEYDOWN:
            return
        if e.key == pygame.K_RETURN:
            add_score(self.name.strip(), self.total, self.app.session["tiempo"], self.victory)
            from scenes.info import ScoresScene
            self.app.change_scene(ScoresScene(self.app))
        elif e.key == pygame.K_BACKSPACE:
            self.name = self.name[:-1]
        elif e.unicode and e.unicode.isprintable() and len(self.name) < 12 and e.unicode != " " * 0:
            self.name += e.unicode

    def update(self):
        self.t += 1

    def draw(self, screen):
        self.bg.draw(screen, self.t, 0)
        ov = pygame.Surface((W - 200, H - 80), pygame.SRCALPHA)
        ov.fill((10, 8, 20, 200))
        screen.blit(ov, (100, 40))
        f, s = self.app.fonts, self.app.session
        text(screen, f[72], "¡VICTORIA!" if self.victory else "EL HILO SE ROMPIÓ", (W // 2, 95), GOLD if self.victory else RED, center=True)
        rows = [("Puntaje acumulado", self.base), ("Bonus por vidas", self.bonus_vidas), ("Bonus por tiempo", self.bonus_tiempo)]
        for i, (k, v) in enumerate(rows):
            text(screen, f[30], k, (240, 170 + i * 34), WHITE)
            text(screen, f[30], str(v), (620, 170 + i * 34), WHITE)
        text(screen, f[44], "TOTAL", (240, 290), GOLD)
        text(screen, f[44], str(self.total), (620, 290), GOLD)
        text(screen, f[22], f"Tiempo {fmt_time(s['tiempo'])}   Perlas {s['perlas']}   Enemigos {s['kills']}", (W // 2, 345), (190, 190, 225), center=True)
        text(screen, f[30], "Tu nombre:", (240, 390), CYAN)
        cur = "_" if (self.t // 30) % 2 == 0 else " "
        text(screen, f[44], self.name + cur, (400, 384), WHITE)
        text(screen, f[22], "Enter: guardar puntaje", (W // 2, H - 60), (170, 170, 200), center=True)
