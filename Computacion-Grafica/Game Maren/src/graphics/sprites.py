"""Sprites generados proceduralmente con los algoritmos de raster.py
(contorno con Bresenham + relleno por inundación / scanline + Bézier + matrices)."""
import math
import pygame
from graphics.raster import (draw_line, draw_circle, fill_circle, fill_polygon,
                             flood_fill, draw_bezier, bezier_points)
from graphics import transforms as T

OUT = (18, 10, 24)
CRIM = (176, 34, 56)
PALE = (236, 228, 220)
HERO_FEET = 76          # y (dentro del sprite) donde están los pies
HERO_CX = 36


def _surf(w, h):
    return pygame.Surface((w, h), pygame.SRCALPHA)


def _outlined(surf, pts, fill, outline):
    n = len(pts)
    for i in range(n):
        draw_line(surf, outline, pts[i], pts[(i + 1) % n], 1)
    cx = sum(p[0] for p in pts) / n
    cy = sum(p[1] for p in pts) / n
    flood_fill(surf, int(cx), int(cy), fill)


def _pair(img):
    return (img, pygame.transform.flip(img, True, False))


def hero_frame(kind, phase=0):
    """Maren estilo 'manga de acción exagerada': hombros anchos, abrigo violeta con cadenas,
    peinado en pompadour y poses dramáticas. Todo con Bresenham/scanline/Bézier/matrices."""
    s = _surf(72, 80)
    bob = 1 if (kind == "idle" and phase == 1) else 0
    lean = {"idle": 0.0, "run": 0.18, "jump": 0.05, "fall": -0.05, "dash": 0.55,
            "attack": 0.12, "hurt": -0.3}[kind]
    hip = (36, 58)
    M = T.compose(T.translate(*hip), T.rotate(lean), T.translate(-hip[0], -hip[1]))

    def U(pts):
        return T.apply(M, [(x, y + bob) for x, y in pts])

    VIO, VIO_D, SKIN, HAIR = (98, 46, 164), (60, 28, 110), (244, 210, 184), (30, 32, 100)
    PANTS = (52, 38, 104)
    # piernas
    swing = math.sin(phase * math.pi / 2) * 0.85 if kind == "run" else 0
    legs = {"idle": (0.12, -0.12), "run": (swing, -swing), "jump": (0.7, -0.3),
            "fall": (0.25, -0.25), "dash": (1.2, 1.0), "attack": (0.55, -0.4),
            "hurt": (0.6, -0.6)}[kind]
    for hx, a in ((31, legs[0]), (41, legs[1])):
        foot = (hx + math.sin(a) * 17, 58 + math.cos(a) * 17)
        draw_line(s, OUT, (hx, 58), foot, 8)
        draw_line(s, PANTS, (hx, 58), foot, 6)
        fill_circle(s, OUT, foot, 5)
        fill_circle(s, GOLD_, foot, 3)
    # brazo lejano (pose de mano al rostro en reposo)
    arms = {"idle": ((12, 42), (14, 27), (58, 51), (58, 54), -1.25),
            "run": ((15, 50), (8, 56), (58, 46), (64, 40), -0.25),
            "jump": ((12, 34), (14, 24), (60, 36), (62, 28), -0.9),
            "fall": ((10, 46), (6, 50), (62, 46), (66, 48), -0.4),
            "dash": ((8, 46), (2, 46), (58, 44), (62, 42), 0.0),
            "attack": ((12, 42), (14, 27), (60, 44), (68, 44), 0.05),
            "hurt": ((10, 34), (6, 26), (60, 34), (66, 30), -1.0)}[kind]
    fe, fh, ne, nh = [U([p])[0] for p in arms[:4]]
    sh_f, sh_n = U([(22, 40)])[0], U([(50, 40)])[0]
    draw_line(s, OUT, sh_f, fe, 8); draw_line(s, OUT, fe, fh, 8)
    draw_line(s, VIO_D, sh_f, fe, 6); draw_line(s, VIO_D, fe, fh, 6)
    fill_circle(s, SKIN, fh, 4); draw_circle(s, OUT, fh, 4)
    if kind in ("idle", "attack", "jump", "hurt"):          # dedos abiertos
        for k in range(4):
            ang = -2.6 + k * 0.45
            draw_line(s, SKIN, fh, (fh[0] + math.cos(ang) * 8, fh[1] + math.sin(ang) * 8), 1)
    # abrigo
    coat = U([(19, 38), (28, 33), (44, 33), (53, 38), (52, 62), (42, 68), (30, 68), (20, 62)])
    _outlined(s, coat, VIO, OUT)
    fill_polygon(s, (150, 232, 244), U([(31, 34), (41, 34), (39, 58), (33, 58)]))
    for xa, xb in ((31, 33), (41, 39)):
        a_, b_ = U([(xa, 34), (xb, 62)])
        draw_line(s, GOLD_, a_, b_, 1)
    chain = U([(24, 38), (30, 56), (42, 56), (48, 38)])
    draw_bezier(s, GOLD_, chain, 1)
    fill_circle(s, (255, 90, 150), U([(36, 55)])[0], 3)       # broche en forma de gema
    for p in ((21, 38), (51, 38)):                             # hombreras doradas
        c = U([p])[0]
        fill_circle(s, OUT, c, 7); fill_circle(s, GOLD_, c, 5)
    # cuello alto
    for sg in (-1, 1):
        pts = U([(36 + sg * 5, 34), (36 + sg * 14, 22), (36 + sg * 3, 30)])
        _outlined(s, pts, VIO_D, OUT)
    # cabeza
    head = U([(29, 12), (45, 12), (47, 22), (42, 34), (32, 34), (27, 22)])
    _outlined(s, head, SKIN, OUT)
    # pelo en pompadour
    hair = U([(25, 18), (22, 8), (28, 1), (38, -1), (49, 4), (51, 14), (46, 17), (46, 10), (38, 7), (30, 10)])
    fill_polygon(s, HAIR, hair)
    for i in range(len(hair)):
        draw_line(s, OUT, hair[i], hair[(i + 1) % len(hair)], 1)
    draw_bezier(s, (80, 90, 200), U([(29, 8), (35, 2), (44, 3), (49, 9)]), 1)
    # rostro serio, ojos afilados y labios
    for sg, ex in ((-1, 32), (1, 41)):
        e = U([(ex, 20), (ex + 5, 19 + (1 if sg < 0 else 0)), (ex + 5, 22), (ex, 22)])
        fill_polygon(s, (250, 250, 255), e)
        c = U([(ex + 3, 21)])[0]
        fill_circle(s, (40, 20, 90), c, 1)
        b0, b1 = U([(ex - 1, 17 - (1 if sg > 0 else 0)), (ex + 6, 18 + (1 if sg > 0 else 0) - 1)])
        draw_line(s, OUT, b0, b1, 2)
    l0, l1 = U([(34, 29), (40, 29)])
    draw_line(s, (230, 60, 130), l0, l1, 2)
    fill_circle(s, GOLD_, U([(27, 25)])[0], 2)                 # arete
    # brazo cercano + aguja
    draw_line(s, OUT, sh_n, ne, 8); draw_line(s, OUT, ne, nh, 8)
    draw_line(s, VIO, sh_n, ne, 6); draw_line(s, VIO, ne, nh, 6)
    fill_circle(s, SKIN, nh, 4); draw_circle(s, OUT, nh, 4)
    ang = arms[4] + lean
    blade = [(0, -1.6), (30, -0.6), (36, 0), (30, 0.6), (0, 1.6)]
    m = T.compose(T.translate(*nh), T.rotate(ang))
    fill_polygon(s, (226, 232, 250), T.apply(m, blade))
    g0, g1 = T.apply(m, [(0, -5), (0, 5)])
    draw_line(s, GOLD_, g0, g1, 2)
    return s


def stand_frame():
    """Espíritu de Seda: figura espectral translúcida (cian) que lucha junto a Maren."""
    s = _surf(64, 80)
    FILL, LINE, WH = (110, 228, 255, 200), (30, 120, 180, 255), (235, 252, 255, 230)
    for k in (-1, 1):                                          # piernas de hilo
        draw_bezier(s, FILL, [(32 + k * 8, 50), (32 + k * 14, 62), (32 + k * 2, 70), (32 + k * 8, 78)], 3)
    _outlined(s, [(14, 24), (50, 24), (44, 52), (20, 52)], FILL, LINE)
    for i in range(-2, 3):
        draw_bezier(s, WH, [(32 + i * 4, 26), (32 + i * 6, 34), (32 + i * 5, 42), (32 + i * 3, 50)], 1)
    for cx in (11, 53):
        fill_circle(s, LINE, (cx, 27), 8); fill_circle(s, FILL, (cx, 27), 6)
    fill_circle(s, LINE, (32, 13), 10); fill_circle(s, FILL, (32, 13), 8)
    fill_polygon(s, (20, 70, 130, 255), [(24, 10), (41, 10), (39, 16), (26, 16)])
    draw_bezier(s, WH, [(38, 6), (50, 0), (58, 10), (60, 20)], 2)
    draw_line(s, LINE, (50, 30), (58, 38), 7); draw_line(s, FILL, (50, 30), (58, 38), 5)
    fill_circle(s, LINE, (59, 38), 6); fill_circle(s, WH, (59, 38), 4)
    fill_polygon(s, WH, [(32, 34), (36, 40), (32, 46), (28, 40)])
    return s


GOLD_ = (240, 200, 90)


def crawler_frame(phase):
    s = _surf(48, 34)
    body = [(24 + 20 * math.cos(math.pi + i * math.pi / 14),
             26 + 22 * math.sin(math.pi + i * math.pi / 14)) for i in range(15)]
    for i in range(3):
        for sgn in (-1, 1):
            bx = 24 + sgn * (8 + i * 6)
            off = 3 if (phase + i) % 2 else -2
            draw_line(s, OUT, (bx, 26), (bx + sgn * 6, 32 + off // 3), 2)
    _outlined(s, body + [(4, 26)], (74, 46, 110), OUT)
    draw_bezier(s, (130, 90, 180), [(10, 22), (16, 8), (32, 8), (38, 22)], 1)
    draw_bezier(s, (130, 90, 180), [(14, 25), (20, 14), (28, 14), (34, 25)], 1)
    fill_circle(s, (255, 170, 60), (36, 22), 2)
    fill_circle(s, (255, 170, 60), (42, 24), 2)
    return s


def flyer_frame(phase):
    s = _surf(60, 48)
    up = phase == 0
    wy = -16 if up else 10
    for sgn in (-1, 1):
        cx = 30
        ctrl_a = [(cx, 24), (cx + sgn * 14, 24 + wy), (cx + sgn * 28, 20 + wy), (cx + sgn * 26, 24 + wy // 2)]
        ctrl_b = [(cx + sgn * 26, 24 + wy // 2), (cx + sgn * 24, 34), (cx + sgn * 12, 34), (cx, 28)]
        poly = bezier_points(*ctrl_a, n=10) + bezier_points(*ctrl_b, n=10)
        fill_polygon(s, (190, 170, 220, 235), poly)
        for a, b in zip(poly, poly[1:] + poly[:1]):
            draw_line(s, OUT, a, b, 1)
    fill_polygon(s, (60, 36, 84), [(30, 14), (36, 24), (34, 38), (30, 42), (26, 38), (24, 24)])
    fill_circle(s, (255, 90, 90), (28, 20), 2)
    fill_circle(s, (255, 90, 90), (33, 20), 2)
    return s


def boss_frame(phase):
    s = _surf(220, 140)
    cx, base = 110, 128
    for sgn in (-1, 1):
        for i in range(4):
            sw = 8 if (phase + i) % 2 else -8
            hip = (cx + sgn * (14 + i * 6), 92)
            knee = (cx + sgn * (50 + i * 10), 50 + i * 8)
            foot = (cx + sgn * (64 + i * 16) + sw, base)
            draw_bezier(s, OUT, [hip, (hip[0] + sgn * 10, 60), (knee[0], knee[1] - 12), knee], 5)
            draw_bezier(s, (84, 46, 98), [hip, (hip[0] + sgn * 10, 60), (knee[0], knee[1] - 12), knee], 3)
            draw_line(s, OUT, knee, foot, 5)
            draw_line(s, (84, 46, 98), knee, foot, 3)
    fill_circle(s, OUT, (cx, 96), 37)
    fill_circle(s, (44, 24, 56), (cx, 96), 35)
    for k in range(-2, 3):
        draw_bezier(s, (190, 50, 80), [(cx + k * 8, 66), (cx + k * 15, 84), (cx + k * 15, 108), (cx + k * 7, 128)], 1)
    fill_circle(s, OUT, (cx, 52), 24)
    fill_circle(s, PALE, (cx, 52), 22)
    for sgn in (-1, 1):
        fill_polygon(s, OUT, [(cx + sgn * 14, 38), (cx + sgn * 34, 14), (cx + sgn * 6, 34)])
        fill_polygon(s, (255, 60, 90), [(cx + sgn * 6, 52), (cx + sgn * 17, 46), (cx + sgn * 17, 57)])
        fill_circle(s, (255, 60, 90), (cx + sgn * 9, 64), 2)
    draw_line(s, OUT, (cx - 8, 70), (cx + 8, 70), 2)
    return s


def build_sprites():
    sp = {"hero": {}}
    sp["hero"]["idle"] = [_pair(hero_frame("idle", i)) for i in range(2)]
    sp["hero"]["run"] = [_pair(hero_frame("run", i)) for i in range(4)]
    for k in ("jump", "fall", "dash", "attack", "hurt"):
        sp["hero"][k] = [_pair(hero_frame(k))]
    sp["crawler"] = [_pair(crawler_frame(i)) for i in range(2)]
    sp["flyer"] = [_pair(flyer_frame(i)) for i in range(2)]
    sp["boss"] = [_pair(boss_frame(i)) for i in range(2)]
    base = stand_frame()
    ghost = base.copy()
    ghost.fill((255, 255, 255, 110), special_flags=pygame.BLEND_RGBA_MULT)
    sp["stand"] = {"solid": _pair(base), "ghost": _pair(ghost)}
    return sp


def flash_copy(img):
    c = img.copy()
    c.fill((120, 120, 120, 0), special_flags=pygame.BLEND_RGB_ADD)
    return c
