import pygame
import random
import math


class Particle:
    def __init__(self, x, y, vel_x, vel_y, color, lifetime, size=4):
        self.x = x
        self.y = y
        self.vel_x = vel_x
        self.vel_y = vel_y
        self.color = color
        self.lifetime = lifetime
        self.max_lifetime = lifetime
        self.size = size

    def update(self):
        self.x += self.vel_x
        self.y += self.vel_y
        self.vel_y += 0.2
        self.vel_x *= 0.95
        self.lifetime -= 1
        return self.lifetime > 0

    def draw(self, surface, cam_x=0):
        alpha_ratio = self.lifetime / self.max_lifetime
        size = max(1, int(self.size * alpha_ratio))
        sx = int(self.x - cam_x)
        sy = int(self.y)
        if 0 <= sx <= 900 and 0 <= sy <= 600:
            pygame.draw.circle(surface, self.color, (sx, sy), size)


class ParticleSystem:
    def __init__(self):
        self.particles = []

    def add_coin_collect(self, x, y):
        for _ in range(14):
            angle = random.uniform(0, 2 * math.pi)
            speed = random.uniform(2, 7)
            self.particles.append(Particle(
                x, y,
                math.cos(angle) * speed, math.sin(angle) * speed - 2,
                (255, 215, 0), random.randint(20, 40), random.randint(3, 6)
            ))
        for _ in range(6):
            angle = random.uniform(0, 2 * math.pi)
            self.particles.append(Particle(
                x, y,
                math.cos(angle) * 3, math.sin(angle) * 3 - 1,
                (255, 255, 180), random.randint(10, 22), random.randint(2, 4)
            ))

    def add_jump_dust(self, x, y):
        for _ in range(7):
            self.particles.append(Particle(
                x + random.randint(-12, 12), y,
                random.uniform(-2, 2), random.uniform(-2, -4),
                (210, 190, 160), random.randint(10, 20), random.randint(2, 5)
            ))

    def add_death_burst(self, x, y):
        for _ in range(28):
            angle = random.uniform(0, 2 * math.pi)
            speed = random.uniform(3, 11)
            color = random.choice(
                [(255, 80, 80), (255, 160, 50), (255, 240, 80)])
            self.particles.append(Particle(
                x, y,
                math.cos(angle) * speed, math.sin(angle) * speed - 5,
                color, random.randint(30, 60), random.randint(4, 9)
            ))

    def add_stomp(self, x, y):
        for _ in range(16):
            self.particles.append(Particle(
                x + random.randint(-18, 18), y,
                random.uniform(-4, 4), random.uniform(-6, -1),
                (80, 220, 80), random.randint(15, 30), random.randint(2, 5)
            ))

    def add_powerup(self, x, y):
        for _ in range(22):
            angle = random.uniform(0, 2 * math.pi)
            speed = random.uniform(2, 9)
            self.particles.append(Particle(
                x, y,
                math.cos(angle) * speed, math.sin(angle) * speed - 3,
                (200, 100, 255), random.randint(25, 55), random.randint(3, 7)
            ))

    def add_fireball_hit(self, x, y):
        for _ in range(12):
            angle = random.uniform(0, 2 * math.pi)
            speed = random.uniform(2, 6)
            self.particles.append(Particle(
                x, y,
                math.cos(angle) * speed, math.sin(angle) * speed,
                random.choice([(255, 140, 0), (255, 60, 0), (255, 220, 80)]),
                random.randint(10, 25), random.randint(3, 6)
            ))

    def update(self):
        self.particles = [p for p in self.particles if p.update()]

    def draw(self, surface, cam_x=0):
        for p in self.particles:
            p.draw(surface, cam_x)
