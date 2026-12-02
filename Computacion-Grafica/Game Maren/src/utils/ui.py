"""Utilidades de interfaz."""
import pygame
from settings import FPS


def text(screen, font, msg, pos, color=(235, 235, 245), center=False, shadow=True, alpha=255):
    img = font.render(msg, True, color)
    if alpha < 255:
        img.set_alpha(alpha)
    r = img.get_rect()
    if center:
        r.center = pos
    else:
        r.topleft = pos
    if shadow:
        sh = font.render(msg, True, (10, 8, 16))
        if alpha < 255:
            sh.set_alpha(alpha)
        screen.blit(sh, r.move(2, 2))
    screen.blit(img, r)
    return r


def fmt_time(frames):
    s = frames // FPS
    return f"{s // 60:02d}:{s % 60:02d}"
