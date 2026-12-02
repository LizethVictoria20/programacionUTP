"""Maren, la espadachina del hilo: movimiento, esquive, tajo con aguja, lanzamiento y curación."""
import math
import pygame
from settings import *
from graphics import transforms as T
from graphics.raster import draw_line, bezier_points, draw_circle, fill_circle
from graphics.sprites import HERO_FEET, HERO_CX
import random
from utils.physics import move_x, move_y


class Needle:
    """Aguja lanzada con hilo: se dibuja con Bresenham."""
    def __init__(self, x, y, d):
        self.x, self.y, self.d = x, y, d
        self.vx = d * 15
        self.life = 28
        self.dead = False

    @property
    def rect(self):
        return pygame.Rect(int(self.x) - 16, int(self.y) - 5, 32, 10)

    def update(self, level):
        self.x += self.vx
        self.life -= 1
        if self.life <= 0 or level.solid(int(self.x) // TILE, int(self.y) // TILE):
            self.dead = True

    def draw(self, screen, cx, cy):
        x, y = self.x - cx, self.y - cy
        tail = (x - self.d * 34, y)
        draw_line(screen, (150, 160, 210), (tail[0] - self.d * 40, y + 3), tail, 1)
        draw_line(screen, SILK, tail, (x, y), 2)
        fill_circle(screen, WHITE, (x, y), 3)


class Player:
    w, h = 24, 46

    def __init__(self, x, y):
        self.x, self.y = x, y
        self.vx = self.vy = 0.0
        self.facing = 1
        self.on_ground = False
        self.hit_wall = False
        self.hp = self.max_hp = 5
        self.silk, self.max_silk = 0, 9
        self.coyote = self.jump_buf = 0
        self.jumping = False
        self.dash_t = self.dash_cd = 0
        self.air_dash = True
        self.atk_t = self.atk_cd = 0
        self.atk_dir = (1, 0)
        self.atk_hit = set()
        self.pogoed = False
        self.throw_cd = 0
        self.inv = self.stun = 0
        self.heal_t = 0
        self.anim = 0
        self.safe = (x, y)
        self.safe_t = 0

    @property
    def rect(self):
        return pygame.Rect(int(self.x), int(self.y), self.w, self.h)

    # ---------- entradas puntuales ----------
    def press_jump(self):
        self.jump_buf = 8

    def press_dash(self, game):
        if self.dash_cd == 0 and self.stun == 0 and (self.on_ground or self.air_dash):
            if not self.on_ground:
                self.air_dash = False
            self.dash_t, self.dash_cd = DASH_FRAMES, DASH_CD
            game.app.audio.play("dash")
            game.fx.burst(self.rect.centerx, self.rect.bottom - 6, (200, 200, 230), 6, 2, 14, 3, 0)

    def press_attack(self, keys, game):
        if self.atk_cd > 0 or self.stun > 0:
            return
        up = keys[pygame.K_UP] or keys[pygame.K_w]
        down = keys[pygame.K_DOWN] or keys[pygame.K_s]
        if up:
            self.atk_dir = (0, -1)
        elif down and not self.on_ground:
            self.atk_dir = (0, 1)
        else:
            self.atk_dir = (self.facing, 0)
        self.atk_t, self.atk_cd = 16, 22
        self.atk_hit = set()
        self.pogoed = False
        game.app.audio.play("slash")

    def press_throw(self, game):
        if self.silk >= 2 and self.throw_cd == 0 and self.stun == 0:
            self.silk -= 2
            self.throw_cd = 24
            r = self.rect
            game.needles.append(Needle(r.centerx + self.facing * 16, r.centery - 4, self.facing))
            game.app.audio.play("throw")

    # ---------- lógica ----------
    def attack_rect(self):
        r = self.rect
        d = self.atk_dir
        if d == (0, -1):
            return pygame.Rect(r.centerx - 30, r.top - 54, 60, 62)
        if d == (0, 1):
            return pygame.Rect(r.centerx - 30, r.bottom - 8, 60, 58)
        left = r.centerx + 2 if d[0] > 0 else r.centerx - 2 - 74
        return pygame.Rect(left, r.centery - 28, 74, 56)

    @property
    def attacking(self):
        return 3 <= self.atk_t <= 12

    def hurt(self, dmg, from_x):
        if self.inv > 0:
            return False
        self.hp -= dmg
        self.inv, self.stun = 85, 14
        self.heal_t = self.dash_t = 0
        self.vx = (-1 if from_x > self.rect.centerx else 1) * 5.5
        self.vy = -6
        return True

    def update(self, keys, level, game):
        left = keys[pygame.K_LEFT] or keys[pygame.K_a]
        right = keys[pygame.K_RIGHT] or keys[pygame.K_d]
        held_jump = keys[pygame.K_SPACE] or keys[pygame.K_c] or keys[pygame.K_z]
        heal_key = keys[pygame.K_f]
        self.anim += 1
        for a in ("inv", "atk_t", "atk_cd", "dash_cd", "throw_cd", "stun", "jump_buf"):
            v = getattr(self, a)
            if v > 0:
                setattr(self, a, v - 1)
        control = self.stun == 0
        # curación con seda
        if (heal_key and control and self.on_ground and self.silk >= 3
                and self.hp < self.max_hp and self.dash_t == 0):
            self.heal_t += 1
            self.vx *= 0.5
            if self.heal_t >= 50:
                self.hp += 1
                self.silk -= 3
                self.heal_t = 0
                game.app.audio.play("heal")
                game.fx.burst(self.rect.centerx, self.rect.centery, CYAN, 16, 3, 28, 3, -0.05)
        else:
            self.heal_t = 0
        healing = self.heal_t > 0
        if self.on_ground:
            self.coyote, self.air_dash = 7, True
        elif self.coyote > 0:
            self.coyote -= 1
        if self.dash_t > 0:
            self.dash_t -= 1
            self.vx, self.vy = self.facing * DASH_SPEED, 0
        else:
            target = 0
            if control and not healing:
                target = (int(bool(right)) - int(bool(left))) * PLAYER_SPEED
            self.vx += (target - self.vx) * (0.4 if self.on_ground else 0.26)
            if target:
                self.facing = 1 if target > 0 else -1
            self.vy = min(self.vy + GRAVITY, MAX_FALL)
            if self.jump_buf > 0 and self.coyote > 0 and control and not healing:
                self.vy, self.jump_buf, self.coyote, self.jumping = JUMP_V, 0, 0, True
                game.app.audio.play("jump")
            if self.jumping and self.vy < -3.5 and not held_jump:
                self.vy, self.jumping = -3.5, False
        move_x(self, level)
        move_y(self, level)
        if self.on_ground:
            self.jumping = False
            self.safe_t += 1
            if self.safe_t > 12 and self.stun == 0:
                self.safe = (self.x, self.y)
        else:
            self.safe_t = 0

    # ---------- dibujo ----------
    def slash_ctrl(self):
        r = self.rect
        base = [(14, -40), (82, -38), (88, 36), (16, 42)]
        d = self.atk_dir
        if d == (0, -1):
            m = T.rotate(-math.pi / 2)
        elif d == (0, 1):
            m = T.rotate(math.pi / 2)
        elif d[0] < 0:
            m = T.scale(-1, 1)
        else:
            m = T.identity()
        return T.apply(T.compose(T.translate(r.centerx, r.centery), m), base)

    def draw(self, screen, cx, cy, sprites):
        r = self.rect
        hero = sprites["hero"]
        if self.stun > 0:
            fr = hero["hurt"][0]
        elif self.atk_t > 0:
            fr = hero["attack"][0]
        elif self.dash_t > 0:
            fr = hero["dash"][0]
        elif not self.on_ground:
            fr = hero["jump"][0] if self.vy < 0 else hero["fall"][0]
        elif abs(self.vx) > 0.8:
            fr = hero["run"][(self.anim // 6) % 4]
        else:
            fr = hero["idle"][(self.anim // 30) % 2]
        img = fr[0] if self.facing > 0 else fr[1]
        if not (self.inv > 0 and self.stun == 0 and (self.inv // 4) % 2 == 0):
            screen.blit(img, (r.centerx - HERO_CX - cx, r.bottom - HERO_FEET - cy))
        if self.heal_t > 0:
            rad = 10 + (self.heal_t % 25)
            draw_circle(screen, CYAN, (r.centerx - cx, r.centery - cy), rad)
            draw_circle(screen, SILK, (r.centerx - cx, r.centery - cy), max(2, rad - 5))

    def draw_slash(self, screen, cx, cy):
        if not (1 <= self.atk_t <= 14):
            return
        prog = min(1.0, (15 - self.atk_t) / 8)
        ctrl = [(x - cx, y - cy) for x, y in self.slash_ctrl()]
        pts = bezier_points(*ctrl, n=16)
        m = max(1, int(16 * prog))
        fade = min(1.0, self.atk_t / 8)
        c1 = (int(120 * fade + 40), int(150 * fade + 40), int(255 * fade))
        for a, b in zip(pts[:m], pts[1:m + 1]):
            draw_line(screen, c1, a, b, 7)
        for a, b in zip(pts[:m], pts[1:m + 1]):
            draw_line(screen, WHITE, a, b, 3)

    # ---------- Espíritu de Seda (Stand) ----------
    def stand_pos(self):
        r, d = self.rect, self.atk_dir
        if self.atk_t > 0:
            if d[0] != 0:
                return (r.centerx + d[0] * 38, r.centery - 8)
            return (r.centerx + self.facing * 10, r.centery + d[1] * 40 - 8)
        return (r.centerx - self.facing * 32, r.centery - 14 + math.sin(self.anim / 18) * 5)

    def draw_stand_back(self, screen, cx, cy, sprites):
        """Espíritu flotando detrás de Maren (reposo)."""
        if self.atk_t > 0:
            return
        x, y = self.stand_pos()
        pair = sprites["stand"]["ghost"]
        img = pair[0] if self.facing > 0 else pair[1]
        screen.blit(img, (x - 32 - cx, y - 40 - cy))

    def draw_stand_front(self, screen, cx, cy, sprites):
        """Durante el ataque: el espíritu aparece al frente y lanza una ráfaga de puñetazos."""
        if self.atk_t <= 0:
            return
        x, y = self.stand_pos()
        d = self.atk_dir
        face = d[0] if d[0] else self.facing
        pair = sprites["stand"]["solid"]
        screen.blit(pair[0] if face > 0 else pair[1], (x - 32 - cx, y - 40 - cy))
        hand = (x + face * 27, y - 2)
        rng = random.Random(self.atk_t * 13)
        for i in range(8):
            dist = 24 + (i * 11) % 56 + rng.randint(-5, 5)
            lat = rng.randint(-20, 20)
            if d[0] != 0:
                fx, fy = x + face * (22 + dist), y + lat
            else:
                fx, fy = x + lat, y + d[1] * (22 + dist)
            draw_line(screen, (110, 228, 255), (hand[0] - cx, hand[1] - cy), (fx - cx, fy - cy), 3)
            fill_circle(screen, (30, 120, 180), (fx - cx, fy - cy), 8)
            fill_circle(screen, (205, 250, 255), (fx - cx, fy - cy), 6)
