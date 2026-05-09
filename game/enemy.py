import pygame
import math


class Enemy:
    def __init__(self, x, y, speed=2.2, patrol_range=120, etype='goomba'):
        self.x = float(x)
        self.y = float(y)
        self.w = 32
        self.h = 28
        self.speed = speed
        self.direction = 1
        self.patrol_start = x
        self.patrol_range = patrol_range
        self.etype = etype
        self.dead = False
        self.death_timer = 0
        self.death_flat = False   # squish on stomp
        self.anim_timer = 0
        self.anim_frame = 0

    def get_rect(self):
        return pygame.Rect(int(self.x), int(self.y), self.w, self.h)

    def update(self, platforms):
        if self.dead:
            self.death_timer -= 1
            return self.death_timer <= 0  # True = remove

        self.anim_timer += 1
        if self.anim_timer % 10 == 0:
            self.anim_frame = (self.anim_frame + 1) % 2

        self.x += self.speed * self.direction

        # Patrol bounds
        if self.x < self.patrol_start - self.patrol_range:
            self.direction = 1
        if self.x > self.patrol_start + self.patrol_range:
            self.direction = -1

        # Platform edge detection (don't walk off)
        on_plat = False
        er = self.get_rect()
        for plat in platforms:
            if (er.bottom >= plat.top - 2 and
                    er.bottom <= plat.top + 8 and
                    er.left >= plat.left - 5 and
                    er.right <= plat.right + 5):
                on_plat = True
                # Check edge ahead
                if self.direction == 1 and er.right >= plat.right - 5:
                    self.direction = -1
                elif self.direction == -1 and er.left <= plat.left + 5:
                    self.direction = 1
                break

        return False  # still alive

    def stomp(self, particles=None, sounds=None):
        """Called when player jumps on top."""
        self.dead = True
        self.death_timer = 35
        self.death_flat = True
        if particles:
            particles.add_stomp(self.x + self.w // 2, self.y + self.h // 2)
        if sounds:
            sounds.play('stomp')

    def kill_fireball(self, particles=None):
        self.dead = True
        self.death_timer = 25
        if particles:
            particles.add_fireball_hit(self.x + self.w // 2, self.y + self.h // 2)

    def draw(self, surface, cam_x):
        sx = int(self.x - cam_x)
        sy = int(self.y)
        if sx < -60 or sx > 900:
            return

        if self.dead and self.death_flat:
            # Flat squish
            pygame.draw.ellipse(surface, (120, 70, 20),
                                (sx, sy + self.h - 10, self.w, 10))
            return

        if self.etype == 'goomba':
            self._draw_goomba(surface, sx, sy)
        else:
            self._draw_koopa(surface, sx, sy)

    def _draw_goomba(self, surface, sx, sy):
        w, h = self.w, self.h
        # Body (mushroom cap)
        cap_color = (140, 80, 30)
        body_color = (200, 140, 80)
        foot_color = (70, 40, 10)

        # Cap
        pygame.draw.ellipse(surface, cap_color,
                            (sx, sy, w, h * 2 // 3))
        # Face / body
        pygame.draw.ellipse(surface, body_color,
                            (sx + 2, sy + h // 2, w - 4, h // 2))
        # Eyes (angry)
        ex_off = 3 if self.anim_frame == 0 else 2
        pygame.draw.circle(surface, (255, 255, 255), (sx + 8, sy + h // 3), 5)
        pygame.draw.circle(surface, (255, 255, 255), (sx + w - 8, sy + h // 3), 5)
        pygame.draw.circle(surface, (20, 20, 20), (sx + 8 + ex_off, sy + h // 3), 3)
        pygame.draw.circle(surface, (20, 20, 20), (sx + w - 8 - ex_off, sy + h // 3), 3)
        # Eyebrows (angry)
        pygame.draw.line(surface, (60, 30, 10),
                         (sx + 4, sy + h // 3 - 6), (sx + 12, sy + h // 3 - 3), 2)
        pygame.draw.line(surface, (60, 30, 10),
                         (sx + w - 4, sy + h // 3 - 6), (sx + w - 12, sy + h // 3 - 3), 2)
        # Feet
        foot_off = [0, 3][self.anim_frame]
        pygame.draw.ellipse(surface, foot_color,
                            (sx - 3, sy + h - 8 + foot_off, 14, 9))
        pygame.draw.ellipse(surface, foot_color,
                            (sx + w - 11, sy + h - 8 - foot_off, 14, 9))
        # Fangs
        pygame.draw.rect(surface, (255, 255, 255), (sx + 8, sy + h * 2 // 3 + 2, 4, 5))
        pygame.draw.rect(surface, (255, 255, 255), (sx + w - 12, sy + h * 2 // 3 + 2, 4, 5))

    def _draw_koopa(self, surface, sx, sy):
        w, h = self.w, self.h
        # Shell
        shell_color = (60, 160, 60)
        skin_color = (200, 220, 100)
        pygame.draw.ellipse(surface, shell_color, (sx, sy + h // 4, w, h * 3 // 4))
        # Neck/head
        pygame.draw.circle(surface, skin_color, (sx + w // 2, sy + h // 4), 10)
        # Eyes
        pygame.draw.circle(surface, (255, 255, 255), (sx + w // 2 + 4, sy + h // 4 - 3), 4)
        pygame.draw.circle(surface, (20, 20, 20), (sx + w // 2 + 5, sy + h // 4 - 3), 2)
        # Shell highlights
        pygame.draw.ellipse(surface, (80, 200, 80),
                            (sx + 5, sy + h // 3, w - 10, (h * 3 // 4) - h // 4 - 5))
        # Feet
        fo = [0, 3][self.anim_frame]
        pygame.draw.ellipse(surface, (50, 130, 50), (sx - 2, sy + h - 9 + fo, 12, 8))
        pygame.draw.ellipse(surface, (50, 130, 50), (sx + w - 10, sy + h - 9 - fo, 12, 8))
