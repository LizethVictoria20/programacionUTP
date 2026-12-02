"""Escena principal de juego: niveles, combate, HUD, pausa y flujo de muerte/victoria."""
import math
import random
import pygame
from settings import *
from scenes.base import Scene
from world.level import Level
from entities.player import Player
from entities.enemies import Crawler, Flyer, Boss
from entities.particles import Particles
from graphics import transforms as T
from graphics.raster import (draw_line, draw_circle, fill_circle, fill_polygon)
from utils.ui import text, fmt_time
from utils.physics import circle_rect


class Pickup:
    def __init__(self, kind, x, y):
        self.kind, self.x, self.y = kind, x, y
        self.taken = False
        self.phase = random.random() * 6

    def rect(self, t):
        return pygame.Rect(int(self.x) - 9, int(self.y + math.sin(t / 15 + self.phase) * 4) - 9, 18, 18)


class GameScene(Scene):
    def __init__(self, app, idx):
        super().__init__(app)
        self.idx = idx
        self.level = Level(LEVEL_FILES[idx])
        self.s = app.session
        self.player = None
        self.enemies, self.pickups, self.benches = [], [], []
        self.exit_rect = None
        self.boss = None
        self.needles, self.projectiles = [], []
        self.fx = Particles()
        self.shake = 0
        self.t = 0
        self.paused = False
        self.state = "play"            # play | dying | clear
        self.state_t = 0
        self.checkpoint = None
        self.msg, self.msg_t = "", 0
        self.banner_t = 180
        self.btn_menu = pygame.Rect(W // 2 - 55, 8, 110, 30)
        self.btn_resume = pygame.Rect(W // 2 - 150, 290, 300, 50)
        self.btn_quit = pygame.Rect(W // 2 - 150, 355, 300, 50)
        for ch, c, r in self.level.spawns:
            x, y = c * TILE, r * TILE
            if ch == "P":
                self.player = Player(x + 8, y + TILE - Player.h)
                self.checkpoint = (self.player.x, self.player.y)
            elif ch == "c":
                self.enemies.append(Crawler(x + 3, y + TILE - 26))
            elif ch == "f":
                self.enemies.append(Flyer(x + TILE // 2, y))
            elif ch == "B":
                self.boss = Boss(x, y + TILE - 104)
                self.enemies.append(self.boss)
            elif ch == "o":
                self.pickups.append(Pickup("bead", x + TILE // 2, y + TILE // 2))
            elif ch == "h":
                self.pickups.append(Pickup("heal", x + TILE // 2, y + TILE // 2))
            elif ch == "b":
                self.benches.append(pygame.Rect(x - 12, y - TILE, TILE + 24, 2 * TILE))
            elif ch == "E":
                self.exit_rect = pygame.Rect(x - 6, y - TILE, TILE + 12, 2 * TILE)
        self.cam_x = max(0, min(self.player.x - W / 2, self.level.width - W))
        self.cam_y = 0
        app.audio.play_music(self.level.music)

    # ------------------------------------------------------------------ eventos
    def _to_menu(self):
        from scenes.menu import MenuScene
        self.app.change_scene(MenuScene(self.app))

    def handle_event(self, e):
        if e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
            if self.paused:
                if self.btn_resume.collidepoint(e.pos):
                    self.paused = False
                elif self.btn_quit.collidepoint(e.pos):
                    self._to_menu()
            elif self.btn_menu.collidepoint(e.pos):
                self.app.audio.play("click")
                self.paused = True
            return
        if e.type != pygame.KEYDOWN:
            return
        if e.key in (pygame.K_ESCAPE, pygame.K_p):
            self.paused = not self.paused
            return
        if e.key == pygame.K_m:
            self.app.audio.toggle_mute()
        if self.paused:
            if e.key == pygame.K_q:
                self._to_menu()
            return
        if self.state != "play":
            return
        keys = pygame.key.get_pressed()
        if e.key in (pygame.K_SPACE, pygame.K_c, pygame.K_z):
            self.player.press_jump()
        elif e.key in (pygame.K_LSHIFT, pygame.K_RSHIFT, pygame.K_k):
            self.player.press_dash(self)
        elif e.key in (pygame.K_x, pygame.K_j):
            self.player.press_attack(keys, self)
        elif e.key in (pygame.K_v, pygame.K_l):
            self.player.press_throw(self)

    # ------------------------------------------------------------------ lógica
    def add_score(self, n):
        self.s["puntaje"] += n

    def notify(self, msg):
        self.msg, self.msg_t = msg, 120

    def update(self):
        if self.paused:
            return
        self.t += 1
        self.banner_t = max(0, self.banner_t - 1)
        self.msg_t = max(0, self.msg_t - 1)
        self.shake = max(0, self.shake - 1)
        self.fx.update()
        if self.state == "dying":
            self.state_t -= 1
            if self.state_t <= 0:
                self._after_death()
            return
        if self.state == "clear":
            self.state_t -= 1
            if self.state_t <= 0:
                self._next_level()
            return
        self.s["tiempo"] += 1
        p, lvl = self.player, self.level
        p.update(pygame.key.get_pressed(), lvl, self)
        self._combat()
        for e in self.enemies:
            e.update(self)
        self.enemies = [e for e in self.enemies if not e.dead]
        for n in self.needles:
            n.update(lvl)
        self.needles = [n for n in self.needles if not n.dead]
        for pr in self.projectiles:
            pr.update(lvl)
        self.projectiles = [pr for pr in self.projectiles if pr.life > 0]
        self._pickups()
        self._hazards()
        if p.hp <= 0:
            self._die()
            return
        if self.exit_rect and (self.boss is None or self.boss.dead) \
                and p.rect.colliderect(self.exit_rect):
            self.add_score(200)
            self.state, self.state_t = "clear", 70
            self.app.audio.play("exit")
        self._camera()

    def _kill(self, e):
        self.s["kills"] += 1
        self.add_score(e.score)
        r = e.rect
        self.fx.burst(r.centerx, r.centery, (210, 120, 255), 18, 5, 30, 4)
        self.app.audio.play("hit")
        if e.kind == "boss":
            self.fx.burst(r.centerx, r.centery, (255, 90, 120), 60, 8, 50, 5)
            self.shake = 30
            self.boss.dead = True
            self.projectiles.clear()
            self.notify("¡La Tejedora ha caído! El portal se abre")

    def _hit_enemy(self, e, dmg, from_x):
        was_dead = e.dead
        e.hurt(dmg, from_x)
        self.app.audio.play("hit")
        self.fx.burst(e.rect.centerx, e.rect.centery, (255, 255, 255), 7, 4, 14, 3, 0)
        if e.dead and not was_dead:
            self._kill(e)

    def _combat(self):
        p = self.player
        if p.attacking:
            ar = p.attack_rect()
            for e in self.enemies:
                if not e.dead and e not in p.atk_hit and ar.colliderect(e.rect):
                    p.atk_hit.add(e)
                    self._hit_enemy(e, 1, p.rect.centerx)
                    p.silk = min(p.max_silk, p.silk + 1)
                    self.shake = max(self.shake, 4)
                    if p.atk_dir == (0, 1) and not p.pogoed:
                        p.vy, p.pogoed, p.air_dash = -11, True, True
                    elif p.atk_dir[0] != 0:
                        p.vx -= p.atk_dir[0] * 2.5
            if p.atk_dir == (0, 1) and not p.pogoed:
                for sp in self.level.spikes:
                    if ar.colliderect(sp):
                        p.vy, p.pogoed, p.air_dash = -11, True, True
                        self.fx.burst(sp.centerx, sp.top, (200, 205, 230), 8, 3, 14, 3)
                        self.app.audio.play("hit")
                        break
        for n in self.needles:
            for e in self.enemies:
                if not e.dead and n.rect.colliderect(e.rect):
                    self._hit_enemy(e, 2, n.x - n.d * 20)
                    n.dead = True
                    break
        # daño al jugador
        pr = p.rect
        for e in self.enemies:
            if not e.dead and e.contact and pr.colliderect(e.rect):
                self._hurt_player(1, e.rect.centerx)
        for pj in self.projectiles:
            hit = circle_rect(pj.x, pj.y, 7, pr) if pj.kind == "orb" else pj.rect.colliderect(pr)
            if hit:
                pj.life = 0
                self._hurt_player(1, pj.x)
        if self.boss and not self.boss.dead and self.boss.beam_hits(pr):
            self._hurt_player(1, self.boss.rect.centerx)

    def _hurt_player(self, dmg, from_x):
        p = self.player
        if p.hurt(dmg, from_x):
            self.shake = 12
            self.app.audio.play("hurt")
            self.fx.burst(p.rect.centerx, p.rect.centery, (255, 70, 90), 14, 4, 20, 3)

    def _pickups(self):
        pr = self.player.rect
        for k in self.pickups:
            if k.taken or not pr.colliderect(k.rect(self.t).inflate(10, 10)):
                continue
            if k.kind == "bead":
                k.taken = True
                self.s["perlas"] += 1
                self.add_score(10)
                self.app.audio.play("pickup")
                self.fx.burst(k.x, k.y, GOLD, 6, 3, 16, 2, 0)
            elif self.player.hp < self.player.max_hp:
                k.taken = True
                self.player.hp += 1
                self.app.audio.play("heal")
                self.fx.burst(k.x, k.y, CYAN, 12, 3, 24, 3, -0.05)
        self.pickups = [k for k in self.pickups if not k.taken]
        for b in self.benches:
            if pr.colliderect(b) and self.checkpoint != (b.x + 12, b.bottom - Player.h):
                self.checkpoint = (b.x + 12, b.bottom - Player.h)
                self.player.hp = self.player.max_hp
                self.player.silk = max(self.player.silk, 3)
                self.app.audio.play("heal")
                self.fx.burst(b.centerx, b.centery, SILK, 20, 3, 30, 3, -0.05)
                self.notify("Punto de descanso: vida restaurada")

    def _hazards(self):
        p = self.player
        pr = p.rect
        hit = any(pr.colliderect(sp) for sp in self.level.spikes)
        if hit or p.y > self.level.height + 60:
            if p.inv == 0 or p.y > self.level.height + 60:
                p.hp -= 1
                p.inv, p.stun = 85, 10
                self.shake = 10
                self.app.audio.play("hurt")
                p.x, p.y = p.safe
                p.vx = p.vy = 0
                p.dash_t = 0

    def _die(self):
        self.s["vidas"] -= 1
        self.state, self.state_t = "dying", 90
        r = self.player.rect
        self.fx.burst(r.centerx, r.centery, (255, 70, 90), 40, 6, 40, 4)
        self.app.audio.play("die")

    def _after_death(self):
        if self.s["vidas"] <= 0:
            from scenes.end import EndScene
            self.app.change_scene(EndScene(self.app, False))
            return
        p = self.player
        p.x, p.y = self.checkpoint
        p.vx = p.vy = 0
        p.hp, p.inv, p.stun = p.max_hp, 90, 0
        p.silk = 0
        self.projectiles.clear()
        if self.boss and not self.boss.dead:
            self.boss.hp = self.boss.max_hp
            self.boss.state, self.boss.timer, self.boss.beam_on = "intro", 80, False
        self.state = "play"

    def _next_level(self):
        if self.idx + 1 < len(LEVEL_FILES):
            self.s["nivel"] = self.idx + 1
            self.app.change_scene(GameScene(self.app, self.idx + 1))
        else:
            from scenes.end import EndScene
            self.app.change_scene(EndScene(self.app, True))

    def _camera(self):
        p = self.player.rect
        tx = p.centerx - W / 2 + self.player.facing * 50
        ty = p.centery - H * 0.55
        self.cam_x += (tx - self.cam_x) * 0.1
        self.cam_y += (ty - self.cam_y) * 0.1
        self.cam_x = max(0, min(self.cam_x, max(0, self.level.width - W)))
        self.cam_y = max(0, min(self.cam_y, max(0, self.level.height - H)))

    # ------------------------------------------------------------------ dibujo
    def draw(self, screen):
        sx = random.randint(-self.shake, self.shake) if self.shake else 0
        sy = random.randint(-self.shake, self.shake) if self.shake else 0
        cx, cy = int(self.cam_x) + sx, int(self.cam_y) + sy
        lvl = self.level
        lvl.bg.draw(screen, cx, cy)
        screen.blit(lvl.tiles, (0, 0), area=pygame.Rect(cx, cy, W, H))
        self._draw_props(screen, cx, cy)
        sp = self.app.sprites
        for e in self.enemies:
            e.draw(screen, cx, cy, sp)
        for pj in self.projectiles:
            pj.draw(screen, cx, cy)
        for n in self.needles:
            n.draw(screen, cx, cy)
        if self.state != "dying":
            self.player.draw_stand_back(screen, cx, cy, sp)
            self.player.draw(screen, cx, cy, sp)
            self.player.draw_stand_front(screen, cx, cy, sp)
        self._draw_menace(screen, cx, cy)
        self.fx.draw(screen, cx, cy)
        self._draw_hud(screen)
        if not self.paused:
            self._button(screen, self.btn_menu, "MENÚ", self.app.fonts[22])
        if self.paused:
            ov = pygame.Surface((W, H), pygame.SRCALPHA)
            ov.fill((0, 0, 0, 160))
            screen.blit(ov, (0, 0))
            f = self.app.fonts
            text(screen, f[72], "PAUSA", (W // 2, 200), center=True)
            self._button(screen, self.btn_resume, "Continuar", f[30])
            self._button(screen, self.btn_quit, "Volver al menú", f[30])
            text(screen, f[22], "ESC / P: continuar     Q: volver al menú     M: silenciar", (W // 2, 440), (190, 190, 220), center=True)

    def _button(self, screen, rect, label, font):
        hover = rect.collidepoint(pygame.mouse.get_pos())
        screen.fill((60, 30, 90) if hover else (28, 20, 48), rect)
        for x0, x1, y in ((rect.left, rect.right, rect.top), (rect.left, rect.right, rect.bottom - 1)):
            screen.fill(GOLD if hover else SILK, (x0, y, x1 - x0, 2))
        for y0, y1, x in ((rect.top, rect.bottom, rect.left), (rect.top, rect.bottom, rect.right - 2)):
            screen.fill(GOLD if hover else SILK, (x, y0, 2, y1 - y0))
        text(screen, font, label, rect.center, GOLD if hover else WHITE, center=True)

    def _draw_menace(self, screen, cx, cy):
        """Signos de amenaza que tiemblan alrededor del jefe al entrar en escena."""
        b = self.boss
        if not b or b.dead or b.state != "intro":
            return
        f = self.app.fonts[72]
        for i, (ox, oy) in enumerate(((-110, -90), (100, -60), (-90, 10), (120, 20))):
            img = pygame.transform.rotate(f.render("¡¡", True, (200, 40, 150)), 14 if i % 2 else -14)
            screen.blit(img, (b.rect.centerx + ox - cx + random.randint(-3, 3), b.rect.centery + oy - cy + random.randint(-3, 3)))

    def _draw_props(self, screen, cx, cy):
        for k in self.pickups:
            r = k.rect(self.t)
            if k.kind == "bead":
                fill_circle(screen, GOLD, (r.centerx - cx, r.centery - cy), 7)
                fill_circle(screen, (255, 245, 190), (r.centerx - cx - 2, r.centery - cy - 2), 2)
                draw_circle(screen, (120, 80, 20), (r.centerx - cx, r.centery - cy), 7)
            else:
                c = (r.centerx - cx, r.centery - cy)
                fill_polygon(screen, CYAN, [(c[0], c[1] - 10), (c[0] + 9, c[1]), (c[0], c[1] + 10), (c[0] - 9, c[1])])
                fill_circle(screen, WHITE, c, 3)
        for b in self.benches:
            x, y = b.centerx - cx, b.bottom - cy
            active = self.checkpoint == (b.x + 12, b.bottom - Player.h)
            col = SILK if active else (110, 110, 140)
            fill_polygon(screen, (70, 56, 84), [(x - 26, y - 14), (x + 26, y - 14), (x + 22, y), (x - 22, y)])
            draw_line(screen, col, (x - 26, y - 14), (x + 26, y - 14), 2)
            draw_line(screen, col, (x - 20, y - 14), (x - 20, y - 34), 2)
            draw_line(screen, col, (x + 20, y - 14), (x + 20, y - 34), 2)
            if active:
                draw_circle(screen, SILK, (x, y - 24), 12 + int(math.sin(self.t / 10) * 3))
        if self.exit_rect:
            e = self.exit_rect
            x, y = e.centerx - cx, e.centery - cy
            open_ = self.boss is None or self.boss.dead
            col = (170, 255, 220) if open_ else (100, 90, 110)
            m = T.compose(T.translate(x, y), T.rotate(self.t / 40 if open_ else 0))
            tri1 = T.apply(m, [(0, -30), (26, 15), (-26, 15)])
            tri2 = T.apply(m, [(0, 30), (26, -15), (-26, -15)])
            for tri in (tri1, tri2):
                for i in range(3):
                    draw_line(screen, col, tri[i], tri[(i + 1) % 3], 2)
            draw_circle(screen, col, (x, y), 34 + (int(math.sin(self.t / 8) * 3) if open_ else 0))

    def _draw_hud(self, screen):
        p, f, s = self.player, self.app.fonts, self.s
        for i in range(p.max_hp):
            c = (22 + i * 30, 26)
            if i < p.hp:
                fill_circle(screen, (240, 240, 250), c, 11)
                fill_polygon(screen, (20, 12, 28), [(c[0] - 7, c[1] - 2), (c[0] - 1, c[1]), (c[0] - 7, c[1] + 3)])
                fill_polygon(screen, (20, 12, 28), [(c[0] + 7, c[1] - 2), (c[0] + 1, c[1]), (c[0] + 7, c[1] + 3)])
            else:
                draw_circle(screen, (120, 120, 150), c, 11, 2)
        screen.fill((20, 18, 34), (12, 46, 9 * 14 + 4, 14))
        for i in range(p.silk):
            screen.fill(SILK, (14 + i * 14, 48, 12, 10))
        text(screen, f[22], "SEDA", (14 + 9 * 14 + 12, 46), (170, 180, 230))
        text(screen, f[30], f"Perlas {s['perlas']}", (W - 190, 14), GOLD)
        text(screen, f[30], f"Puntaje {s['puntaje']}", (W - 190, 44), WHITE)
        text(screen, f[30], f"{fmt_time(s['tiempo'])}", (W - 190, 74), (200, 200, 230))
        text(screen, f[22], f"Vidas {s['vidas']}", (14, 70), (255, 150, 160))
        if self.boss and not self.boss.dead and self.boss.state != "intro":
            w = 420
            x, y = W // 2 - w // 2, H - 40
            screen.fill((20, 10, 24), (x - 3, y - 3, w + 6, 20))
            screen.fill((220, 40, 80), (x, y, int(w * max(0, self.boss.hp) / self.boss.max_hp), 14))
            text(screen, f[22], self.boss.name, (W // 2, y - 16), center=True)
        if self.banner_t > 0:
            a = min(255, self.banner_t * 4)
            text(screen, f[44], self.level.name, (W // 2, 120), center=True, alpha=a)
            text(screen, f[22], f"Nivel {self.idx + 1} de {len(LEVEL_FILES)}", (W // 2, 156), (190, 190, 220), center=True, alpha=a)
        if self.msg_t > 0:
            text(screen, f[30], self.msg, (W // 2, 200), CYAN, center=True, alpha=min(255, self.msg_t * 6))
        if self.state == "dying":
            text(screen, f[72], "HAS CAÍDO", (W // 2, H // 2 - 20), RED, center=True)
        if self.state == "clear":
            text(screen, f[72], "¡NIVEL SUPERADO!", (W // 2, H // 2 - 20), GOLD, center=True)
