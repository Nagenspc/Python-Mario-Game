import pygame
import math
from game.enemy import Enemy


# ---- Power-up item ----
class PowerUp:
    def __init__(self, x, y, kind='mushroom'):
        self.x = float(x)
        self.y = float(y)
        self.w = 24
        self.h = 24
        self.kind = kind        # 'mushroom' | 'star'
        self.vel_y = 0.0
        self.on_ground = False
        self.direction = 1
        self.anim_timer = 0
        self.collected = False

    def get_rect(self):
        return pygame.Rect(int(self.x), int(self.y), self.w, self.h)

    def update(self, platforms):
        if self.collected:
            return
        self.anim_timer += 1
        self.vel_y += 0.5
        if self.vel_y > 14:
            self.vel_y = 14
        self.x += 1.5 * self.direction
        self.y += self.vel_y
        self.on_ground = False
        pr = self.get_rect()
        for plat in platforms:
            if pr.colliderect(plat):
                if self.vel_y > 0 and pr.bottom - self.vel_y <= plat.top + 8:
                    self.y = float(plat.top - self.h)
                    self.vel_y = 0.0
                    self.on_ground = True
                elif self.vel_y < 0:
                    self.y = float(plat.bottom)
                    self.vel_y = 0.0
            pr = self.get_rect()

    def draw(self, surface, cam_x):
        if self.collected:
            return
        sx = int(self.x - cam_x)
        sy = int(self.y)
        if sx < -40 or sx > 900:
            return
        if self.kind == 'mushroom':
            self._draw_mushroom(surface, sx, sy)
        else:
            self._draw_star(surface, sx, sy)

    def _draw_mushroom(self, surface, sx, sy):
        # Cap
        pygame.draw.ellipse(surface, (220, 50, 50), (sx, sy, self.w, self.h * 2 // 3))
        # White dots
        pygame.draw.circle(surface, (255, 255, 255), (sx + 6, sy + 5), 4)
        pygame.draw.circle(surface, (255, 255, 255), (sx + self.w - 6, sy + 5), 4)
        # Stem
        pygame.draw.rect(surface, (240, 210, 170),
                         (sx + 4, sy + self.h // 2, self.w - 8, self.h // 2), border_radius=2)
        # Eyes
        pygame.draw.circle(surface, (20, 20, 20), (sx + 8, sy + self.h * 2 // 3 - 1), 3)
        pygame.draw.circle(surface, (20, 20, 20), (sx + self.w - 8, sy + self.h * 2 // 3 - 1), 3)

    def _draw_star(self, surface, sx, sy):
        cx = sx + self.w // 2
        cy = sy + self.h // 2
        t = self.anim_timer
        pulse = abs(math.sin(t * 0.12))
        r_out = int(13 + pulse * 3)
        r_in  = int(6  + pulse * 2)
        points = []
        for i in range(10):
            angle = math.pi / 5 * i - math.pi / 2
            r = r_out if i % 2 == 0 else r_in
            points.append((cx + math.cos(angle) * r, cy + math.sin(angle) * r))
        pygame.draw.polygon(surface, (255, 230, 0), points)
        pygame.draw.polygon(surface, (255, 255, 180), points, 2)
        pygame.draw.circle(surface, (255, 255, 255), (cx, cy), 4)


# ---- Moving Platform ----
class MovingPlatform:
    def __init__(self, x, y, w, h, x1, x2, speed=2.0):
        self.rect = pygame.Rect(x, y, w, h)
        self.x1 = float(x1)
        self.x2 = float(x2)
        self.speed = speed
        self.direction = 1

    def update(self):
        self.rect.x += int(self.speed * self.direction)
        if self.rect.x < self.x1:
            self.direction = 1
        if self.rect.x > self.x2:
            self.direction = -1


# ---- Level definitions ----
LEVELS = {
    1: {
        "name": "Grasslands",
        "sky_top": (100, 180, 255),
        "sky_bot": (180, 230, 255),
        "world_width": 1700,
        "time": 120,
        "platforms": [
            (0,    480, 1700, 25),
            (200,  360, 140, 16),
            (380,  300, 130, 16),
            (580,  240, 130, 16),
            (760,  310, 130, 16),
            (960,  370, 140, 16),
            (1100, 255, 180, 16),
            (1320, 185, 150, 16),
            (1560, 300, 130, 16),
        ],
        "moving_platforms": [],
        "coins": [
            (240, 315), (280, 315), (320, 315),
            (420, 255), (460, 255), (500, 255),
            (620, 195), (660, 195),
            (800, 265),
            (1140, 210), (1180, 210), (1220, 210),
        ],
        "enemies": [
            {"x": 320, "y": 448, "speed": 2.0, "range": 120, "type": "goomba"},
            {"x": 700, "y": 448, "speed": 2.2, "range": 150, "type": "goomba"},
            {"x": 1050, "y": 448, "speed": 2.0, "range": 100, "type": "goomba"},
        ],
        "powerups": [
            (460, 220, "mushroom"),
        ],
        "flag_x": 1640,
    },
    2: {
        "name": "Underground",
        "sky_top": (25,  20,  60),
        "sky_bot": (55,  45, 110),
        "world_width": 1800,
        "time": 100,
        "platforms": [
            (0,    480, 1800, 25),
            (180,  390, 120, 16),
            (340,  320, 120, 16),
            (500,  250, 120, 16),
            (700,  310, 120, 16),
            (870,  380, 120, 16),
            (1050, 280, 150, 16),
            (1230, 210, 120, 16),
            (1420, 310, 120, 16),
            (1600, 220, 140, 16),
        ],
        "moving_platforms": [
            {"x": 620, "y": 355, "w": 110, "h": 16, "x1": 580, "x2": 720, "speed": 2.0},
            {"x": 1320, "y": 275, "w": 110, "h": 16, "x1": 1280, "x2": 1420, "speed": 2.5},
        ],
        "coins": [
            (210, 345), (250, 345),
            (370, 275), (410, 275), (450, 275),
            (530, 205), (570, 205), (610, 205),
            (1070, 235), (1110, 235), (1150, 235), (1190, 235),
            (1260, 165), (1300, 165),
        ],
        "enemies": [
            {"x": 280, "y": 448, "speed": 2.5, "range": 120, "type": "goomba"},
            {"x": 640, "y": 448, "speed": 2.8, "range": 150, "type": "goomba"},
            {"x": 900, "y": 448, "speed": 2.5, "range": 120, "type": "koopa"},
            {"x": 1150, "y": 448, "speed": 3.0, "range": 140, "type": "goomba"},
            {"x": 1480, "y": 448, "speed": 2.8, "range": 120, "type": "koopa"},
        ],
        "powerups": [
            (450, 215, "mushroom"),
            (1110, 200, "star"),
        ],
        "flag_x": 1740,
    },
    3: {
        "name": "Sky World",
        "sky_top": (255, 120,  30),
        "sky_bot": (255, 200,  80),
        "world_width": 2000,
        "time": 90,
        "platforms": [
            (0,    480, 2000, 25),
            (150,  400, 110, 16),
            (310,  330, 110, 16),
            (480,  260, 110, 16),
            (660,  330, 110, 16),
            (830,  400, 110, 16),
            (1000, 310, 130, 16),
            (1180, 230, 120, 16),
            (1380, 310, 120, 16),
            (1570, 220, 130, 16),
            (1780, 310, 140, 16),
        ],
        "moving_platforms": [
            {"x": 570, "y": 310, "w": 100, "h": 16, "x1": 530, "x2": 650, "speed": 3.0},
            {"x": 940, "y": 365, "w": 100, "h": 16, "x1": 900, "x2": 1000, "speed": 3.5},
            {"x": 1280, "y": 275, "w": 100, "h": 16, "x1": 1240, "x2": 1370, "speed": 3.0},
            {"x": 1680, "y": 270, "w": 100, "h": 16, "x1": 1640, "x2": 1770, "speed": 4.0},
        ],
        "coins": [
            (180, 355), (220, 355),
            (340, 285), (380, 285), (420, 285),
            (510, 215), (550, 215), (590, 215),
            (1020, 265), (1060, 265), (1100, 265), (1140, 265),
            (1210, 185), (1250, 185), (1290, 185),
            (1600, 175), (1640, 175),
        ],
        "enemies": [
            {"x": 250, "y": 448, "speed": 3.0, "range": 130, "type": "koopa"},
            {"x": 600, "y": 448, "speed": 3.2, "range": 120, "type": "goomba"},
            {"x": 850, "y": 448, "speed": 3.5, "range": 150, "type": "koopa"},
            {"x": 1100, "y": 448, "speed": 3.0, "range": 120, "type": "goomba"},
            {"x": 1420, "y": 448, "speed": 3.5, "range": 130, "type": "koopa"},
            {"x": 1700, "y": 448, "speed": 3.8, "range": 120, "type": "goomba"},
            {"x": 1880, "y": 448, "speed": 4.0, "range": 100, "type": "koopa"},
        ],
        "powerups": [
            (550, 220, "mushroom"),
            (1250, 150, "star"),
        ],
        "flag_x": 1940,
    },
}


class Level:
    def __init__(self, level_num):
        self.level_num = level_num
        self.data = LEVELS[level_num]
        self.world_width = self.data["world_width"]
        self.time_left = float(self.data["time"])
        self.name = self.data["name"]
        self.sky_top = self.data["sky_top"]
        self.sky_bot = self.data["sky_bot"]
        self.flag_x = self.data["flag_x"]
        self.completed = False
        self.cloud_timer = 0

        # Static platforms
        self.platforms = [
            pygame.Rect(x, y, w, h)
            for x, y, w, h in self.data["platforms"]
        ]

        # Moving platforms
        self.moving_platforms = [
            MovingPlatform(d["x"], d["y"], d["w"], d["h"],
                           d["x1"], d["x2"], d["speed"])
            for d in self.data["moving_platforms"]
        ]

        # Coins: (x, y, radius, collected, anim_timer)
        self.coins = [
            {"x": cx, "y": cy, "r": 9, "collected": False, "t": 0}
            for cx, cy in self.data["coins"]
        ]

        # Enemies
        self.enemies = [
            Enemy(d["x"], d["y"], d["speed"], d["range"], d["type"])
            for d in self.data["enemies"]
        ]

        # Power-ups
        self.powerups = [
            PowerUp(px, py, kind)
            for px, py, kind in self.data["powerups"]
        ]

    def all_platforms(self):
        static = self.platforms[:]
        moving = [mp.rect for mp in self.moving_platforms]
        return static + moving

    def update(self, dt=1):
        # dt is in milliseconds from clock.tick(), divide by 1000 to get seconds
        self.time_left -= dt / 1000.0
        self.cloud_timer += 1

        for mp in self.moving_platforms:
            mp.update()

        for coin in self.coins:
            if not coin["collected"]:
                coin["t"] += 1

        for pu in self.powerups:
            pu.update(self.all_platforms())

        to_remove = []
        for e in self.enemies:
            if e.update(self.all_platforms()):
                to_remove.append(e)
        for e in to_remove:
            self.enemies.remove(e)

    def _build_bg_surface(self, WIDTH, HEIGHT):
        """Pre-render the gradient sky once for performance."""
        bg = pygame.Surface((WIDTH, HEIGHT))
        for y in range(HEIGHT):
            t = y / HEIGHT
            r = int(self.sky_top[0] + (self.sky_bot[0] - self.sky_top[0]) * t)
            g = int(self.sky_top[1] + (self.sky_bot[1] - self.sky_top[1]) * t)
            b = int(self.sky_top[2] + (self.sky_bot[2] - self.sky_top[2]) * t)
            pygame.draw.line(bg, (r, g, b), (0, y), (WIDTH, y))
        return bg

    def draw_background(self, surface, WIDTH, HEIGHT, cam_x):
        # Use pre-rendered gradient (built lazily on first call)
        if not hasattr(self, '_bg_surface') or self._bg_surface.get_width() != WIDTH:
            self._bg_surface = self._build_bg_surface(WIDTH, HEIGHT)
        surface.blit(self._bg_surface, (0, 0))

        # Scrolling clouds (parallax 0.3)
        cloud_color = (255, 255, 255, 180)
        offx = int(cam_x * 0.3) % WIDTH
        cloud_positions = [(120, 60), (320, 40), (520, 75), (720, 55),
                           (100, 100), (450, 90), (650, 50)]
        for (cx, cy) in cloud_positions:
            bx = (cx - offx) % (WIDTH + 200) - 100
            self._draw_cloud(surface, bx, cy)

    def _draw_cloud(self, surface, x, y):
        col = (255, 255, 255)
        pygame.draw.ellipse(surface, col, (x, y + 10, 60, 30))
        pygame.draw.ellipse(surface, col, (x + 15, y, 40, 30))
        pygame.draw.ellipse(surface, col, (x + 35, y + 8, 50, 25))

    def draw_platforms(self, surface, cam_x, level_num):
        # Platform colors per level
        colors = {
            1: {"top": (100, 160, 40), "body": (120, 80, 35)},
            2: {"top": (140, 140, 160), "body": (80, 80, 100)},
            3: {"top": (230, 230, 255), "body": (180, 190, 220)},
        }
        tc = colors[level_num]["top"]
        bc = colors[level_num]["body"]

        all_plats = self.platforms + [mp.rect for mp in self.moving_platforms]
        for plat in all_plats:
            sx = plat.x - int(cam_x)
            pygame.draw.rect(surface, bc, (sx, plat.y, plat.w, plat.h))
            pygame.draw.rect(surface, tc, (sx, plat.y, plat.w, 5))
            # Brick pattern on ground (first platform)
            if plat.w > 200:
                for bx in range(sx, sx + plat.w, 40):
                    pygame.draw.line(surface, (bc[0] - 20, bc[1] - 20, bc[2] - 20),
                                     (bx, plat.y), (bx, plat.y + plat.h), 1)

    def draw_coins(self, surface, cam_x):
        for coin in self.coins:
            if coin["collected"]:
                continue
            sx = int(coin["x"] - cam_x)
            sy = int(coin["y"])
            if sx < -30 or sx > 900:
                continue
            # Spinning effect (oscillate width)
            t = coin["t"]
            spin = abs(math.sin(t * 0.12))
            rw = max(3, int(coin["r"] * spin))
            rh = coin["r"]
            pygame.draw.ellipse(surface, (255, 200, 0), (sx - rw, sy - rh, rw * 2, rh * 2))
            pygame.draw.ellipse(surface, (255, 240, 120), (sx - max(1, rw // 2), sy - rh + 2,
                                                           max(2, rw), rh * 2 - 4))

    def draw_enemies(self, surface, cam_x):
        for e in self.enemies:
            e.draw(surface, cam_x)

    def draw_powerups(self, surface, cam_x):
        for pu in self.powerups:
            pu.draw(surface, cam_x)

    def draw_flag(self, surface, cam_x, HEIGHT):
        fx = int(self.flag_x - cam_x)
        fy_top = 100
        fy_bot = HEIGHT - 25
        # Pole
        pygame.draw.rect(surface, (200, 200, 200), (fx, fy_top, 5, fy_bot - fy_top))
        # Flag
        flag_pts = [(fx + 5, fy_top), (fx + 45, fy_top + 20), (fx + 5, fy_top + 40)]
        pygame.draw.polygon(surface, (255, 60, 60), flag_pts)
        # Base
        pygame.draw.rect(surface, (160, 120, 60), (fx - 8, fy_bot - 10, 22, 14), border_radius=3)
