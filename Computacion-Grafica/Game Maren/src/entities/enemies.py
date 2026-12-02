"""Enemigos: Rastrero (patrulla), Polilla (ruta de Bézier) y La Tejedora Marchita (jefe)."""
import math
import random
import pygame
from settings import *
from graphics.raster import (draw_line, draw_circle, fill_circle, bezier_point,
                             bresenham, fill_polygon)
from graphics.sprites import flash_copy
from utils.physics import move_x, move_y, circle_rect, segment_hits_rect


class Enemy:
    contact = 1
    kind = "enemy"

    def __init__(self, x, y, w, h, hp):
        self.x, self.y, self.w, self.h = x, y, w, h
        self.vx = self.vy = 0.0
        self.hp = self.max_hp = hp
        self.flash = 0
        self.dead = False
        self.hit_wall = self.on_ground = False
        self.kb = 0.0
        self.anim = 0
        self.dir = 1

    @property
    def rect(self):
        return pygame.Rect(int(self.x), int(self.y), self.w, self.h)

    def hurt(self, dmg, from_x):
        self.hp -= dmg
        self.flash = 6
        self.kb = 5 if self.rect.centerx >= from_x else -5
        if self.hp <= 0:
            self.dead = True
        return self.dead

    def blit(self, screen, pair, cx, cy, offset_x, offset_y):
        img = pair[0] if self.dir > 0 else pair[1]
        if self.flash > 0:
            img = flash_copy(img)
        screen.blit(img, (self.rect.centerx - offset_x - cx, self.rect.bottom - offset_y - cy))


class Crawler(Enemy):
    kind = "crawler"
    score = 50

    def __init__(self, x, y):
        super().__init__(x, y, 34, 26, 3)
        self.dir = random.choice((-1, 1))

    def update(self, game):
        lvl = game.level
        self.anim += 1
        if self.flash > 0:
            self.flash -= 1
        self.vx = self.dir * 1.1 + self.kb
        self.kb *= 0.8
        self.vy = min(self.vy + GRAVITY, MAX_FALL)
        move_x(self, lvl)
        move_y(self, lvl)
        if self.hit_wall:
            self.dir *= -1
        elif self.on_ground:
            ahead = (self.rect.centerx + self.dir * (self.w // 2 + 4)) // TILE
            if not lvl.solid(ahead, (self.rect.bottom + 2) // TILE):
                self.dir *= -1

    def draw(self, screen, cx, cy, sprites):
        fr = sprites["crawler"][(self.anim // 10) % 2]
        self.blit(screen, fr, cx, cy, 24, 34)


class Flyer(Enemy):
    kind = "flyer"
    score = 60

    def __init__(self, x, y):
        super().__init__(x, y, 30, 28, 2)
        self.cx, self.cy = x, y
        self.t = random.random() * 2

    def path(self):
        c = (self.cx, self.cy)
        if self.t < 1:
            p = [(-130, 0), (-60, -110), (60, -110), (130, 0)]
            u = self.t
        else:
            p = [(130, 0), (60, 110), (-60, 110), (-130, 0)]
            u = self.t - 1
        return bezier_point(*[(c[0] + a, c[1] + b) for a, b in p], u)

    def update(self, game):
        self.anim += 1
        if self.flash > 0:
            self.flash -= 1
        pr = game.player.rect
        near = abs(pr.centerx - self.cx) < 420 and abs(pr.centery - self.cy) < 300
        self.t = (self.t + (0.011 if near else 0.006)) % 2
        if near:
            self.cx += (1 if pr.centerx > self.cx else -1) * 0.7
            self.cy += (1 if pr.centery - 40 > self.cy else -1) * 0.4
        px, py = self.path()
        self.kb *= 0.8
        self.x, self.y = px - self.w / 2 + self.kb, py - self.h / 2
        self.dir = 1 if pr.centerx > self.rect.centerx else -1

    def draw(self, screen, cx, cy, sprites):
        fr = sprites["flyer"][(self.anim // 7) % 2]
        img = fr[0] if self.dir > 0 else fr[1]
        if self.flash > 0:
            img = flash_copy(img)
        screen.blit(img, (self.rect.centerx - 30 - cx, self.rect.centery - 24 - cy))


class Projectile:
    def __init__(self, x, y, vx, vy, kind="orb", life=260):
        self.x, self.y, self.vx, self.vy = x, y, vx, vy
        self.kind, self.life = kind, life

    @property
    def rect(self):
        if self.kind == "orb":
            return pygame.Rect(int(self.x) - 7, int(self.y) - 7, 14, 14)
        return pygame.Rect(int(self.x) - 14, int(self.y) - 20, 28, 20)

    def update(self, level):
        self.x += self.vx
        self.y += self.vy
        self.life -= 1
        if self.kind == "orb":
            if level.solid(int(self.x) // TILE, int(self.y) // TILE):
                self.life = 0
        else:
            ahead = int(self.x + (14 if self.vx > 0 else -14)) // TILE
            if level.solid(ahead, int(self.y - 4) // TILE):
                self.life = 0

    def draw(self, screen, cx, cy):
        x, y = self.x - cx, self.y - cy
        if self.kind == "orb":
            fill_circle(screen, (255, 80, 110), (x, y), 8)
            fill_circle(screen, WHITE, (x, y), 3)
            draw_circle(screen, (255, 160, 180), (x, y), 11)
        else:
            d = 1 if self.vx > 0 else -1
            fill_polygon(screen, (255, 90, 120), [(x - 14, y), (x + d * 6, y - 22), (x + 14, y)])
            fill_polygon(screen, WHITE, [(x - 6, y), (x + d * 3, y - 12), (x + 6, y)])


class Boss(Enemy):
    kind = "boss"
    score = 500
    name = "La Tejedora Marchita"

    def __init__(self, x, y):
        super().__init__(x, y, 84, 104, 45)
        self.state, self.timer = "intro", 80
        self.dir = -1
        self.last = None
        self.ring_r = 0
        self.target = (0, 0)
        self.beam_on = False

    @property
    def origin(self):
        r = self.rect
        return (r.centerx, r.top + 36)

    @property
    def enraged(self):
        return self.hp <= self.max_hp * 0.5

    def beam_line(self):
        ox, oy = self.origin
        dx, dy = self.target[0] - ox, self.target[1] - oy
        n = math.hypot(dx, dy) or 1
        return (ox, oy), (ox + dx / n * 1100, oy + dy / n * 1100)

    def choose(self):
        opts = [o for o in ("charge", "ring", "laser", "jump") if o != self.last]
        self.last = random.choice(opts)
        mul = 1.3 if self.enraged else 1.0
        self.state = "tele_" + self.last
        self.timer = {"charge": int(36 / mul), "ring": 50, "laser": 58, "jump": 24}[self.last]
        self.ring_r = 0

    def update(self, game):
        p, lvl = game.player, game.level
        self.anim += 1
        if self.flash > 0:
            self.flash -= 1
        mul = 1.3 if self.enraged else 1.0
        pc = p.rect.center
        if self.state in ("idle", "tele_charge", "tele_ring", "tele_laser", "tele_jump"):
            self.dir = 1 if pc[0] > self.rect.centerx else -1
        self.vy = min(self.vy + GRAVITY, MAX_FALL)
        self.timer -= 1
        st = self.state
        if st == "intro":
            self.vx = 0
            if self.timer <= 0:
                self.state, self.timer = "idle", 40
        elif st == "idle":
            self.vx *= 0.7
            if self.timer <= 0:
                self.choose()
        elif st == "tele_charge":
            self.vx = 0
            if self.timer <= 0:
                self.state, self.timer = "charge", 45
        elif st == "charge":
            self.vx = self.dir * 9 * mul
            if self.hit_wall or self.timer <= 0:
                self.state, self.timer, self.vx = "recover", 45, 0
                game.shake = 8
        elif st == "tele_ring":
            self.vx = 0
            self.ring_r = (50 - self.timer) * 1.7
            if self.timer <= 0:
                n = 16 if self.enraged else 10
                a0 = random.random() * math.tau
                ox, oy = self.origin
                for k in range(n):
                    a = a0 + math.tau * k / n
                    game.projectiles.append(Projectile(ox, oy, math.cos(a) * 3.4 * mul,
                                                       math.sin(a) * 3.4 * mul))
                game.app.audio.play("boss")
                self.state, self.timer = "recover", 50
        elif st == "tele_laser":
            self.vx = 0
            if self.timer > 18:
                self.target = pc
            if self.timer <= 0:
                self.state, self.timer, self.beam_on = "laser", 24, True
                game.app.audio.play("boss")
        elif st == "laser":
            if self.timer <= 0:
                self.state, self.timer, self.beam_on = "recover", 40, False
        elif st == "tele_jump":
            self.vx = 0
            if self.timer <= 0:
                self.vy, self.vx = -15, self.dir * 5.5 * mul
                self.state, self.timer = "air", 8
        elif st == "air":
            if self.timer <= 0 and self.on_ground:
                for d in (-1, 1):
                    game.projectiles.append(Projectile(self.rect.centerx, self.rect.bottom,
                                                       d * 5 * mul, 0, "wave", 120))
                game.shake = 12
                self.state, self.timer, self.vx = "recover", 40, 0
        elif st == "recover":
            self.vx *= 0.8
            if self.timer <= 0:
                self.state, self.timer = "idle", int(35 / mul)
        move_x(self, lvl)
        move_y(self, lvl)

    def beam_hits(self, rect):
        if not self.beam_on:
            return False
        a, b = self.beam_line()
        return segment_hits_rect(a, b, rect.inflate(8, 8), 10)

    def draw(self, screen, cx, cy, sprites):
        moving = self.state in ("charge", "air") or abs(self.vx) > 1
        fr = sprites["boss"][(self.anim // 8) % 2 if moving else 0]
        img = fr[0] if self.dir > 0 else fr[1]
        if self.flash > 0:
            img = flash_copy(img)
        elif self.enraged:
            img = img.copy()
            img.fill((70, 0, 0, 0), special_flags=pygame.BLEND_RGB_ADD)
        shake = random.randint(-2, 2) if self.state.startswith("tele_") else 0
        screen.blit(img, (self.rect.centerx - 110 + shake - cx, self.rect.bottom - 128 - cy))
        ox, oy = self.origin[0] - cx, self.origin[1] - cy
        if self.state == "tele_ring":
            draw_circle(screen, (255, 90, 120), (ox, oy), int(self.ring_r), 2)
        elif self.state == "tele_laser" and (self.timer // 3) % 2 == 0:
            a, b = self.beam_line()
            draw_line(screen, (255, 140, 170), (a[0] - cx, a[1] - cy), (b[0] - cx, b[1] - cy), 1)
        elif self.beam_on:
            a, b = self.beam_line()
            A, B = (a[0] - cx, a[1] - cy), (b[0] - cx, b[1] - cy)
            draw_line(screen, (255, 60, 100), A, B, 12)
            draw_line(screen, WHITE, A, B, 4)
