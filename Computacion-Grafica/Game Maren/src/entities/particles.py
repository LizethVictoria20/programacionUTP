import random
from graphics.raster import fill_circle


class Particles:
    def __init__(self):
        self.items = []

    def burst(self, x, y, color, n=10, speed=4, life=24, size=3, grav=0.15):
        for _ in range(n):
            vx = random.uniform(-speed, speed)
            vy = random.uniform(-speed, speed * 0.4)
            self.items.append([x, y, vx, vy, life + random.randint(-6, 6), life, color, size, grav])

    def update(self):
        for p in self.items:
            p[0] += p[2]; p[1] += p[3]; p[3] += p[8]; p[4] -= 1
        self.items = [p for p in self.items if p[4] > 0]

    def draw(self, screen, cx, cy):
        for p in self.items:
            s = max(1, int(p[7] * p[4] / p[5]))
            screen.fill(p[6], (int(p[0] - cx), int(p[1] - cy), s, s))
