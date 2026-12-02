"""MAREN: Hilos de Ceniza — punto de entrada. Ejecutar:  python src/main.py"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import pygame
from settings import W, H, FPS
from utils.audio import Audio
from graphics.sprites import build_sprites
from scenes.menu import MenuScene


class App:
    def __init__(self):
        pygame.mixer.pre_init(22050, -16, 1, 512)
        pygame.init()
        self.screen = pygame.display.set_mode((W, H))
        pygame.display.set_caption("MAREN: Hilos de Ceniza")
        self.clock = pygame.time.Clock()
        self.audio = Audio()
        self.sprites = build_sprites()
        self.fonts = {s: pygame.font.Font(None, s) for s in (22, 30, 44, 72)}
        self.session = self.new_session()
        self.running = True
        self.overlay = pygame.Surface((W, H))
        self.overlay.fill((0, 0, 0))
        self.scene = MenuScene(self)

    @staticmethod
    def new_session():
        return {"vidas": 3, "puntaje": 0, "tiempo": 0, "perlas": 0, "kills": 0, "nivel": 0}

    def change_scene(self, scene):
        self.scene = scene

    def run(self):
        while self.running:
            for e in pygame.event.get():
                if e.type == pygame.QUIT:
                    self.running = False
                else:
                    self.scene.handle_event(e)
            scene = self.scene
            scene.update()
            scene.draw(self.screen)
            if scene.fade > 0:
                self.overlay.set_alpha(scene.fade)
                self.screen.blit(self.overlay, (0, 0))
                scene.fade = max(0, scene.fade - 14)
            pygame.display.flip()
            self.clock.tick(FPS)
        pygame.quit()


if __name__ == "__main__":
    App().run()
