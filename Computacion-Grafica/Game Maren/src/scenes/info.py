"""Ayuda, créditos y tabla de puntajes."""
import pygame
from settings import *
from scenes.base import Scene
from scenes.menu import THEME
from world.background import Background
from utils.ui import text, fmt_time
from utils.storage import load_scores
from graphics.raster import draw_line


class _Info(Scene):
    def __init__(self, app):
        super().__init__(app)
        self.t = 0
        self.bg = Background(THEME, seed=11)

    def handle_event(self, e):
        if e.type == pygame.KEYDOWN and e.key in (pygame.K_ESCAPE, pygame.K_RETURN, pygame.K_BACKSPACE, pygame.K_SPACE):
            from scenes.menu import MenuScene
            self.app.change_scene(MenuScene(self.app))
        elif e.type == pygame.MOUSEBUTTONDOWN:
            from scenes.menu import MenuScene
            self.app.change_scene(MenuScene(self.app))

    def update(self):
        self.t += 1

    def frame(self, screen, title):
        self.bg.draw(screen, self.t, 0)
        ov = pygame.Surface((W - 80, H - 60), pygame.SRCALPHA)
        ov.fill((10, 8, 20, 190))
        screen.blit(ov, (40, 30))
        text(screen, self.app.fonts[44], title, (W // 2, 66), GOLD, center=True)
        draw_line(screen, SILK, (120, 94), (W - 120, 94), 1)
        text(screen, self.app.fonts[22], "Esc / Enter: volver al menú", (W // 2, H - 44), (170, 170, 200), center=True)


class HelpScene(_Info):
    def draw(self, screen):
        self.frame(screen, "AYUDA")
        f = self.app.fonts
        rows = [("Flechas / A D", "Moverse"), ("Espacio / C / Z", "Saltar (mantén para saltar más alto)"),
                ("Shift / K", "Esquive (1 vez en el aire)"), ("X / J", "Ráfaga de tu Espíritu de Seda (Arriba: alto; Abajo en el aire: pogo)"),
                ("V / L", "Lanzar aguja con hilo (cuesta 2 de seda)"), ("F (mantener)", "Curarse (cuesta 3 de seda, en el suelo)"),
                ("ESC / P", "Pausa"), ("M", "Silenciar")]
        for i, (k, d) in enumerate(rows):
            text(screen, f[30], k, (90, 112 + i * 30), CYAN)
            text(screen, f[30], d, (300, 112 + i * 30), WHITE)
        y = 370
        text(screen, f[30], "Objetivo: cruza 3 zonas, derrota a La Tejedora Marchita y entra al portal.", (90, y), GOLD)
        text(screen, f[22], "Golpear enemigos te da SEDA. Los puntos de descanso guardan tu avance y te curan.", (90, y + 34), WHITE)
        text(screen, f[22], "El golpe hacia abajo rebota sobre enemigos y púas. Tienes 3 vidas.", (90, y + 58), WHITE)
        text(screen, f[22], "Puntaje: perlas x10, enemigos x50, jefe +500, nivel +200, vidas y tiempo al final.", (90, y + 82), WHITE)
        sp = self.app.sprites
        screen.blit(sp["crawler"][0][0], (W - 230, 380))
        screen.blit(sp["flyer"][(self.t // 8) % 2][0], (W - 160, 372))


class CreditsScene(_Info):
    def draw(self, screen):
        self.frame(screen, "CRÉDITOS")
        f = self.app.fonts
        lines = [("MAREN: Hilos de Ceniza", GOLD, 44), ("Proyecto final — Diseño de Videojuego Interactivo", WHITE, 30), ("", WHITE, 22),
                 ("Diseño y programación:  Integrante 1  ·  Integrante 2", WHITE, 30),
                 ("Arte, música y efectos: generados por código (sin assets externos)", WHITE, 30), ("", WHITE, 22),
                 ("Algoritmos gráficos propios:", CYAN, 30),
                 ("Bresenham · Punto medio · Flood fill · Relleno scanline", WHITE, 22),
                 ("Curvas de Bézier · Matrices de transformación 2D", WHITE, 22), ("", WHITE, 22),
                 ("Hecho con Python y Pygame", (190, 190, 225), 30)]
        y = 124
        for msg, col, sz in lines:
            if msg:
                text(screen, f[sz], msg, (W // 2, y), col, center=True)
            y += 38 if sz >= 30 else 30


class ScoresScene(_Info):
    def __init__(self, app):
        super().__init__(app)
        self.scores = load_scores()

    def draw(self, screen):
        self.frame(screen, "MEJORES PUNTAJES")
        f = self.app.fonts
        text(screen, f[22], "#      Nombre                   Puntaje      Tiempo      Resultado", (110, 108), CYAN)
        if not self.scores:
            text(screen, f[30], "Aún no hay puntajes. ¡Sé la primera en el salón de la fama!", (W // 2, 270), center=True)
        for i, s in enumerate(self.scores):
            y = 138 + i * 30
            col = GOLD if i == 0 else WHITE
            text(screen, f[30], f"{i + 1}", (110, y), col)
            text(screen, f[30], s["nombre"][:14], (160, y), col)
            text(screen, f[30], str(s["puntaje"]), (400, y), col)
            text(screen, f[30], fmt_time(s["tiempo"]), (540, y), col)
            text(screen, f[30], "Victoria" if s.get("victoria") else "Derrota", (670, y), col)
