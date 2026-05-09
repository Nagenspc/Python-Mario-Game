import pygame
import math
import colorsys


# ---------- Fireball ----------
class Fireball:
    def __init__(self, x, y, direction):
        self.x = float(x)
        self.y = float(y)
        self.vel_x = 11 * direction
        self.vel_y = -2.0
        self.radius = 7
        self.alive = True
        self.bounces = 0
        self.timer = 0

    def update(self, platforms, world_width):
        self.vel_y += 0.45
        self.x += self.vel_x
        self.y += self.vel_y
        self.timer += 1
        if self.x < 0 or self.x > world_width or self.timer > 200:
            self.alive = False
            return
        fb_rect = pygame.Rect(self.x - self.radius, self.y - self.radius,
                              self.radius * 2, self.radius * 2)
        for plat in platforms:
            if fb_rect.colliderect(plat) and self.vel_y > 0:
                self.y = plat.top - self.radius
                self.vel_y = -7
                self.bounces += 1
                if self.bounces > 4:
                    self.alive = False

    def draw(self, surface, cam_x):
        sx = int(self.x - cam_x)
        sy = int(self.y)
        if -20 <= sx <= 900:
            pulse = abs(math.sin(self.timer * 0.25))
            r = self.radius + int(pulse * 3)
            pygame.draw.circle(surface, (255, 210, 50), (sx, sy), r)
            pygame.draw.circle(surface, (255, 80, 0), (sx, sy), max(2, r - 3))
            pygame.draw.circle(surface, (255, 255, 200), (sx, sy), max(1, r - 5))

    def get_rect(self):
        return pygame.Rect(self.x - self.radius, self.y - self.radius,
                           self.radius * 2, self.radius * 2)


# ---------- Player ----------
W_NORM, H_NORM = 28, 40
W_BIG,  H_BIG  = 36, 56


class Player:
    def __init__(self, x, y):
        self.x = float(x)
        self.y = float(y)
        self.w = W_NORM
        self.h = H_NORM
        self.vel_x = 0.0
        self.vel_y = 0.0
        self.on_ground = False
        self.direction = 1
        self.lives = 3
        self.score = 0
        self.big = False
        self.star = False
        self.star_timer = 0
        self.invincible = False
        self.inv_timer = 0
        self.fireballs = []
        self.fb_cooldown = 0
        self.anim_frame = 0
        self.anim_timer = 0
        self.running = False
        self.dead = False
        self.death_vel = 0.0
        self.death_y = 0.0
        self.jump_held = False

    def get_rect(self):
        return pygame.Rect(int(self.x), int(self.y), self.w, self.h)

    def _set_big(self, big):
        bottom = self.y + self.h
        self.big = big
        self.w, self.h = (W_BIG, H_BIG) if big else (W_NORM, H_NORM)
        self.y = bottom - self.h

    def activate_star(self):
        self.star = True
        self.star_timer = 600

    def update(self, keys, platforms, world_width, HEIGHT, sounds=None, particles=None):
        if self.dead:
            self.death_vel += 0.6
            self.death_y += self.death_vel
            return self.death_y > HEIGHT + 100

        speed = 5.2 if not self.big else 4.8

        # Horizontal
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            self.vel_x = -speed
            self.direction = -1
            self.running = True
        elif keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self.vel_x = speed
            self.direction = 1
            self.running = True
        else:
            self.vel_x *= 0.72
            if abs(self.vel_x) < 0.4:
                self.vel_x = 0.0
            self.running = abs(self.vel_x) > 0.3

        # Jump
        jump_key = keys[pygame.K_SPACE] or keys[pygame.K_UP] or keys[pygame.K_w]
        if jump_key and self.on_ground and not self.jump_held:
            self.vel_y = -15.5 if not self.big else -14.5
            self.on_ground = False
            self.jump_held = True
            if sounds:
                sounds.play('jump')
            if particles:
                particles.add_jump_dust(self.x + self.w // 2, self.y + self.h)
        if not jump_key:
            self.jump_held = False
        # Variable jump height
        if not jump_key and self.vel_y < -6:
            self.vel_y += 2.0

        # Gravity
        self.vel_y += 0.72
        if self.vel_y > 20:
            self.vel_y = 20

        # Move X
        self.x += self.vel_x
        if self.x < 0:
            self.x = 0
        if self.x + self.w > world_width:
            self.x = float(world_width - self.w)

        # Move Y + platform collision
        self.y += self.vel_y
        self.on_ground = False
        pr = self.get_rect()
        for plat in platforms:
            if pr.colliderect(plat):
                if self.vel_y > 0 and pr.bottom - self.vel_y <= plat.top + 10:
                    self.y = float(plat.top - self.h)
                    self.vel_y = 0.0
                    self.on_ground = True
                elif self.vel_y < 0:
                    self.y = float(plat.bottom)
                    self.vel_y = 0.0
            pr = self.get_rect()

        # Fall out of world
        if self.y > HEIGHT + 60:
            return self.take_hit(sounds, particles, HEIGHT)

        # Fireball
        if self.fb_cooldown > 0:
            self.fb_cooldown -= 1
        if keys[pygame.K_f] and self.fb_cooldown == 0 and len(self.fireballs) < 4:
            cx = self.x + self.w // 2
            cy = self.y + self.h // 2
            self.fireballs.append(Fireball(cx, cy, self.direction))
            self.fb_cooldown = 22
            if sounds:
                sounds.play('fireball')

        self.fireballs = [fb for fb in self.fireballs if fb.alive]
        for fb in self.fireballs:
            fb.update(platforms, world_width)

        # Star timer
        if self.star:
            self.star_timer -= 1
            if self.star_timer <= 0:
                self.star = False

        # Invincibility timer
        if self.invincible:
            self.inv_timer -= 1
            if self.inv_timer <= 0:
                self.invincible = False

        # Animation
        self.anim_timer += 1
        if self.running and self.on_ground and self.anim_timer % 7 == 0:
            self.anim_frame = (self.anim_frame + 1) % 4

        return False  # not dead-finished

    def take_hit(self, sounds=None, particles=None, HEIGHT=500):
        if self.invincible or self.star:
            return False
        if self.big:
            self._set_big(False)
            self.invincible = True
            self.inv_timer = 120
            return False
        else:
            self.lives -= 1
            self.dead = True
            self.death_vel = -12.0
            self.death_y = self.y
            if sounds:
                sounds.play('death')
            if particles:
                particles.add_death_burst(self.x + self.w // 2, self.y + self.h // 2)
            return self.lives <= 0

    def draw(self, surface, cam_x):
        if self.dead:
            sx = int(self.x - cam_x)
            sy = int(self.death_y)
            pygame.draw.ellipse(surface, (200, 50, 50), (sx, sy, self.w, self.h))
            return

        if self.invincible and self.inv_timer % 6 < 3:
            return

        sx = int(self.x - cam_x)
        sy = int(self.y)

        # Star rainbow color
        if self.star:
            t = pygame.time.get_ticks() // 40
            r, g, b = colorsys.hsv_to_rgb((t % 360) / 360, 1.0, 1.0)
            shirt = (int(r * 255), int(g * 255), int(b * 255))
        else:
            shirt = (210, 45, 45)

        self._draw_sprite(surface, sx, sy, shirt)

        for fb in self.fireballs:
            fb.draw(surface, cam_x)

    def _draw_sprite(self, surface, sx, sy, shirt_color):
        w, h = self.w, self.h
        hat_h   = max(7,  h * 14 // 100)
        head_h  = max(10, h * 26 // 100)
        body_h  = max(10, h * 30 // 100)
        leg_h   = h - hat_h - head_h - body_h

        overall = (50, 90, 210)
        skin    = (255, 205, 155)
        shoe    = (70, 45, 15)
        brown   = (90, 55, 20)

        # Hat
        pygame.draw.rect(surface, shirt_color,
                         (sx + 2, sy, w - 4, hat_h), border_radius=3)
        pygame.draw.rect(surface, shirt_color,
                         (sx - 3, sy + hat_h - 4, w + 6, 5))

        # Head
        hy = sy + hat_h
        pygame.draw.rect(surface, skin,
                         (sx + 2, hy, w - 4, head_h), border_radius=4)

        # Eye
        ey = hy + head_h // 3
        if self.direction == 1:
            ex = sx + w - 9
        else:
            ex = sx + 7
        pygame.draw.circle(surface, (255, 255, 255), (ex, ey), 4)
        pygame.draw.circle(surface, (20, 20, 20), (ex + self.direction, ey), 2)

        # Mustache
        my = hy + head_h * 2 // 3
        pygame.draw.ellipse(surface, brown, (sx + 5, my, w - 10, 5))

        # Body
        by_ = hy + head_h
        pygame.draw.rect(surface, overall, (sx, by_, w, body_h), border_radius=2)
        pygame.draw.rect(surface, shirt_color, (sx - 4, by_, 5, body_h // 2))
        pygame.draw.rect(surface, shirt_color, (sx + w - 1, by_, 5, body_h // 2))
        # Buckles
        pygame.draw.rect(surface, (240, 210, 80), (sx + w // 3 - 2, by_ + 3, 4, 5))
        pygame.draw.rect(surface, (240, 210, 80), (sx + w * 2 // 3 - 2, by_ + 3, 4, 5))

        # Legs
        ly = by_ + body_h
        lw = w // 2 - 2
        if self.on_ground and self.running:
            ol = [0, 5, 0, -5][self.anim_frame]
            orr = [5, 0, -5, 0][self.anim_frame]
        else:
            ol = orr = 0

        for (lx, off) in [(sx, ol), (sx + lw + 4, orr)]:
            pygame.draw.rect(surface, overall,
                             (lx, ly + off, lw, max(3, leg_h - 5)))
            pygame.draw.rect(surface, shoe,
                             (lx - 2, ly + off + max(3, leg_h - 5), lw + 4, 6),
                             border_radius=3)
