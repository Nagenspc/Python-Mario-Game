from game.sounds import SoundManager
from game.particles import ParticleSystem
from game.level import Level
from game.player import Player
import pygame
import sys
import math
import os

pygame.mixer.pre_init(44100, -16, 2, 512)
pygame.init()

# ==============================
#  CONSTANTS
# ==============================
WIDTH, HEIGHT = 860, 500
FPS = 60

TITLE_STATE = "title"
PLAYING_STATE = "playing"
LEVEL_COMPLETE_STATE = "level_complete"
GAME_OVER_STATE = "game_over"
WIN_STATE = "win"

HIGHSCORE_FILE = os.path.join(os.path.dirname(__file__), "highscore.txt")

# ==============================
#  SCREEN / CLOCK
# ==============================
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Super Mario Game🎮")
clock = pygame.time.Clock()

# ==============================
#  FONTS
# ==============================
font_sm = pygame.font.SysFont("Arial", 22, bold=True)
font_md = pygame.font.SysFont("Arial", 36, bold=True)
font_lg = pygame.font.SysFont("Arial", 62, bold=True)
font_xl = pygame.font.SysFont("Arial", 80, bold=True)

# ==============================
#  IMPORTS (after pygame.init)
# ==============================

sounds = SoundManager()
particles = ParticleSystem()

# ==============================
#  HIGH SCORE
# ==============================


def load_highscore():
    try:
        with open(HIGHSCORE_FILE, "r") as f:
            return int(f.read().strip())
    except Exception:
        return 0


def save_highscore(score):
    try:
        with open(HIGHSCORE_FILE, "w") as f:
            f.write(str(score))
    except Exception:
        pass


highscore = load_highscore()

# ==============================
#  HELPERS
# ==============================


def draw_text_center(surface, text, font, color, y, shadow=True):
    if shadow:
        surf_s = font.render(text, True, (0, 0, 0))
        surface.blit(surf_s, (WIDTH // 2 - surf_s.get_width() // 2 + 3, y + 3))
    surf = font.render(text, True, color)
    surface.blit(surf, (WIDTH // 2 - surf.get_width() // 2, y))


def draw_text(surface, text, font, color, x, y, shadow=True):
    if shadow:
        ss = font.render(text, True, (0, 0, 0))
        surface.blit(ss, (x + 2, y + 2))
    s = font.render(text, True, color)
    surface.blit(s, (x, y))


def draw_gradient_bg(surface, top_color, bot_color):
    for y in range(HEIGHT):
        t = y / HEIGHT
        r = int(top_color[0] + (bot_color[0] - top_color[0]) * t)
        g = int(top_color[1] + (bot_color[1] - top_color[1]) * t)
        b = int(top_color[2] + (bot_color[2] - top_color[2]) * t)
        pygame.draw.line(surface, (r, g, b), (0, y), (WIDTH, y))


def draw_hud(surface, player, level, current_level_num):
    # HUD Bar background
    pygame.draw.rect(surface, (0, 0, 0), (0, 0, WIDTH, 42))
    pygame.draw.line(surface, (80, 80, 80), (0, 42), (WIDTH, 42), 2)

    # Lives (hearts)
    heart_x = 10
    for i in range(player.lives):
        hx = heart_x + i * 28
        _draw_heart(surface, hx, 10, (220, 40, 40))

    # Score
    draw_text(surface, f"SCORE: {player.score}",
              font_sm, (255, 230, 80), 120, 10, shadow=True)

    # Level name
    draw_text_center(
        surface, f"Level {current_level_num}: {level.name}", font_sm, (180, 220, 255), 10)

    # Timer
    t = max(0, int(level.time_left))
    t_color = (255, 80, 80) if t <= 20 else (255, 240, 80)
    draw_text(surface, f"⏱ {t:03d}", font_sm,
              t_color, WIDTH - 110, 10, shadow=True)

    # High score
    draw_text(surface, f"HI: {highscore}", font_sm,
              (160, 255, 160), WIDTH - 230, 10, shadow=True)

    # Power-up indicator
    if player.big:
        draw_text(surface, "BIG", font_sm, (255, 150, 50),
                  10, HEIGHT - 30, shadow=True)
    if player.star:
        col = (255, 230, 0) if (pygame.time.get_ticks() //
                                150) % 2 == 0 else (255, 80, 200)
        draw_text(surface, "★ STAR!", font_sm, col,
                  10, HEIGHT - 30, shadow=True)

    # Fireball hint
    draw_text(surface, "[F] Fireball  [Space] Jump  [←→] Move",
              font_sm, (160, 160, 160), WIDTH // 2 - 180, HEIGHT - 28, shadow=False)


def _draw_heart(surface, x, y, color):
    pygame.draw.circle(surface, color, (x + 5, y + 5), 5)
    pygame.draw.circle(surface, color, (x + 13, y + 5), 5)
    pts = [(x, y + 7), (x + 9, y + 18), (x + 18, y + 7)]
    pygame.draw.polygon(surface, color, pts)


# ==============================
#  TITLE SCREEN
# ==============================
def draw_title_screen(surface, timer):
    draw_gradient_bg(surface, (10, 20, 80), (50, 80, 160))

    # Animated stars
    for i in range(40):
        sx = (i * 97 + timer // 3) % WIDTH
        sy = (i * 53) % (HEIGHT - 80)
        r = 2 if i % 3 == 0 else 1
        alpha = abs(math.sin(timer * 0.03 + i)) * 200 + 55
        pygame.draw.circle(surface, (255, 255, 255), (sx, sy), r)

    # Logo box
    t = timer * 0.04
    logo_y = 90 + int(math.sin(t) * 8)
    pygame.draw.rect(surface, (200, 40, 40),
                     (WIDTH // 2 - 240, logo_y - 10, 480, 90), border_radius=16)
    pygame.draw.rect(surface, (255, 80, 80),
                     (WIDTH // 2 - 238, logo_y - 8, 476, 86), border_radius=14)
    draw_text_center(surface, "SUPER JAGA BROS",
                     font_lg, (255, 240, 80), logo_y)

    # Sub-title
    draw_text_center(surface, "A Mario-Style Adventure!",
                     font_sm, (180, 220, 255), logo_y + 110)

    # Blinking prompt
    if (timer // 30) % 2 == 0:
        draw_text_center(surface, "▶  Press ENTER to Start  ◀",
                         font_md, (255, 255, 255), HEIGHT // 2 + 60)

    # Controls
    controls = [
        "🎮 Controls:",
        "Arrow Keys / WASD — Move & Jump",
        "SPACE — Jump    |    F — Shoot Fireball",
        "R — Restart (Game Over)",
    ]
    for i, line in enumerate(controls):
        draw_text_center(surface, line, font_sm,
                         (200, 230, 255), HEIGHT - 170 + i * 26)

    # High score
    draw_text_center(surface, f"🏆 High Score: {highscore}",
                     font_md, (255, 220, 60), HEIGHT - 60)


# ==============================
#  LEVEL COMPLETE SCREEN
# ==============================
def draw_level_complete(surface, timer, score, time_bonus, level_num):
    draw_gradient_bg(surface, (0, 80, 0), (0, 160, 80))

    blink_on = (timer // 20) % 2 == 0
    draw_text_center(surface, "✅ LEVEL COMPLETE!", font_lg,
                     (255, 255, 80) if blink_on else (255, 220, 0), 80)

    lines = [
        f"Level {level_num} cleared!",
        f"Score:      {score}",
        f"Time Bonus: +{time_bonus}",
        f"Total:      {score + time_bonus}",
    ]
    for i, line in enumerate(lines):
        draw_text_center(surface, line, font_md, (255, 255, 255), 200 + i * 50)

    if timer > 90 and blink_on:
        draw_text_center(surface, "Press ENTER to continue...",
                         font_sm, (180, 255, 180), HEIGHT - 60)


# ==============================
#  GAME OVER SCREEN
# ==============================
def draw_game_over(surface, timer, score):
    draw_gradient_bg(surface, (80, 0, 0), (30, 0, 0))

    t = timer * 0.05
    gy = 100 + int(math.sin(t) * 10)
    draw_text_center(surface, "GAME OVER", font_xl, (255, 60, 60), gy)
    draw_text_center(
        surface, f"Final Score: {score}", font_md, (255, 220, 100), gy + 110)
    draw_text_center(
        surface, f"High Score:  {highscore}", font_md, (100, 255, 150), gy + 165)
    if (timer // 30) % 2 == 0:
        draw_text_center(surface, "Press R to Restart",
                         font_md, (255, 255, 255), HEIGHT - 100)


# ==============================
#  WIN SCREEN
# ==============================
def draw_win_screen(surface, timer, score):
    draw_gradient_bg(surface, (80, 50, 0), (200, 150, 0))
    t = timer * 0.04
    for i in range(30):
        sx = (i * 137 + timer * 2) % WIDTH
        sy = (i * 79 + timer) % HEIGHT
        pygame.draw.circle(surface, (255, 230, 0), (sx, sy), 4)

    draw_text_center(surface, "🎉 YOU WIN! 🎉", font_xl, (255, 255, 60),
                     80 + int(math.sin(t) * 12))
    draw_text_center(surface, "All 3 Levels Completed!",
                     font_md, (255, 220, 160), 200)
    draw_text_center(
        surface, f"Final Score: {score}", font_lg, (255, 255, 255), 270)
    draw_text_center(
        surface, f"🏆 High Score: {highscore}", font_md, (100, 255, 150), 360)
    if (timer // 30) % 2 == 0:
        draw_text_center(surface, "Press R to Play Again",
                         font_md, (255, 255, 255), HEIGHT - 70)


# ==============================
#  CAMERA
# ==============================
def compute_cam_x(player_x, world_width):
    target = player_x - WIDTH // 3
    return max(0, min(target, world_width - WIDTH))


# ==============================
#  GAME INIT
# ==============================
def start_level(level_num):
    level = Level(level_num)
    player = Player(100, HEIGHT - 120)
    return level, player


# ==============================
#  MAIN GAME LOOP
# ==============================
def main():
    global highscore

    state = TITLE_STATE
    current_level_num = 1
    level, player = start_level(current_level_num)
    cam_x = 0.0
    timer = 0
    level_complete_timer = 0
    time_bonus = 0
    game_over_timer = 0
    win_timer = 0
    time_out_hit = False  # guard: only trigger time-out hit once

    while True:
        dt = clock.tick(FPS)
        timer += 1
        keys = pygame.key.get_pressed()

        # ---- EVENTS ----
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if event.type == pygame.KEYDOWN:
                if state == TITLE_STATE and event.key == pygame.K_RETURN:
                    state = PLAYING_STATE
                    current_level_num = 1
                    level, player = start_level(current_level_num)
                    cam_x = 0.0
                    time_out_hit = False
                    particles.__init__()

                elif state == LEVEL_COMPLETE_STATE and event.key == pygame.K_RETURN:
                    if current_level_num < 3:
                        current_level_num += 1
                        level, player_new = start_level(current_level_num)
                        # Carry score & lives
                        player_new.score = player.score + time_bonus
                        player_new.lives = player.lives
                        player = player_new
                        cam_x = 0.0
                        time_out_hit = False
                        state = PLAYING_STATE
                        particles.__init__()
                    else:
                        state = WIN_STATE
                        win_timer = 0

                elif state in (GAME_OVER_STATE, WIN_STATE) and event.key == pygame.K_r:
                    state = TITLE_STATE
                    current_level_num = 1
                    level, player = start_level(current_level_num)
                    cam_x = 0.0
                    time_out_hit = False
                    particles.__init__()

        # ============================
        #  PLAYING STATE UPDATE
        # ============================
        if state == PLAYING_STATE:
            all_plats = level.all_platforms()

            # Update player
            done_dying = player.update(keys, all_plats, level.world_width, HEIGHT,
                                       sounds, particles)

            if done_dying:
                if player.lives <= 0:
                    if player.score > highscore:
                        highscore = player.score
                        save_highscore(highscore)
                    state = GAME_OVER_STATE
                    game_over_timer = 0
                else:
                    # Respawn
                    player.x = 100.0
                    player.y = float(HEIGHT - 120)
                    player.vel_x = 0.0
                    player.vel_y = 0.0
                    player.dead = False
                    player.invincible = True
                    player.inv_timer = 150

            # Update level
            level.update(dt)

            # Camera
            cam_x = compute_cam_x(player.x, level.world_width)

            # Time out — trigger only once, not every frame
            if level.time_left <= 0 and not time_out_hit:
                time_out_hit = True
                player.take_hit(sounds, particles, HEIGHT)
                level.time_left = 0

            player_rect = player.get_rect()
            player_cx = player.x + player.w // 2
            player_cy = player.y + player.h // 2

            # ----- Coin collection -----
            for coin in level.coins:
                if coin["collected"]:
                    continue
                cr = pygame.Rect(int(coin["x"]) - coin["r"], int(coin["y"]) - coin["r"],
                                 coin["r"] * 2, coin["r"] * 2)
                if player_rect.colliderect(cr):
                    coin["collected"] = True
                    player.score += 10
                    sounds.play('coin')
                    # Pass world coords — ParticleSystem.draw() subtracts cam_x itself
                    particles.add_coin_collect(coin["x"], coin["y"])

            # ----- Power-up collection -----
            for pu in level.powerups:
                if pu.collected:
                    continue
                if player_rect.colliderect(pu.get_rect()):
                    pu.collected = True
                    sounds.play('powerup')
                    particles.add_powerup(pu.x - cam_x, pu.y)
                    if pu.kind == 'mushroom':
                        player._set_big(True)
                        player.score += 50
                    elif pu.kind == 'star':
                        player.activate_star()
                        sounds.play('star')
                        player.score += 100

            # ----- Enemy collision -----
            for enemy in level.enemies[:]:
                if enemy.dead:
                    continue
                er = enemy.get_rect()
                if not player_rect.colliderect(er):
                    continue

                # Stomp check: player falling, player bottom near enemy top
                stomp = (player.vel_y > 0 and
                         player_rect.bottom - player.vel_y <= er.top + 18)
                if stomp:
                    enemy.stomp(particles, sounds)
                    player.vel_y = -9  # bounce
                    player.score += 100
                else:
                    if not player.star:
                        lost_game = player.take_hit(sounds, particles, HEIGHT)
                        if lost_game:
                            if player.score > highscore:
                                highscore = player.score
                                save_highscore(highscore)
                            state = GAME_OVER_STATE
                            game_over_timer = 0
                    else:
                        # Star kills enemy
                        enemy.stomp(particles, sounds)
                        player.score += 200

            # ----- Fireball vs enemy -----
            for fb in player.fireballs[:]:
                if not fb.alive:
                    continue
                fb_r = fb.get_rect()
                for enemy in level.enemies:
                    if not enemy.dead and fb_r.colliderect(enemy.get_rect()):
                        enemy.kill_fireball(particles)
                        fb.alive = False
                        player.score += 150
                        break

            # ----- Flag / level end -----
            if player.x + player.w >= level.flag_x and not level.completed:
                level.completed = True
                time_bonus = int(level.time_left) * 5
                player.score += time_bonus
                sounds.play('level_complete')
                if player.score > highscore:
                    highscore = player.score
                    save_highscore(highscore)
                state = LEVEL_COMPLETE_STATE
                level_complete_timer = 0

            # Update particles
            particles.update()

        # ============================
        #  DRAW
        # ============================
        if state == TITLE_STATE:
            draw_title_screen(screen, timer)

        elif state == PLAYING_STATE:
            # Background
            level.draw_background(screen, WIDTH, HEIGHT, cam_x)
            # Flag
            level.draw_flag(screen, cam_x, HEIGHT)
            # Platforms
            level.draw_platforms(screen, cam_x, current_level_num)
            # Coins
            level.draw_coins(screen, cam_x)
            # Power-ups
            level.draw_powerups(screen, cam_x)
            # Enemies
            level.draw_enemies(screen, cam_x)
            # Particles
            particles.draw(screen, cam_x)
            # Player
            player.draw(screen, cam_x)
            # HUD
            draw_hud(screen, player, level, current_level_num)

        elif state == LEVEL_COMPLETE_STATE:
            level_complete_timer += 1
            draw_level_complete(screen, level_complete_timer,
                                player.score - time_bonus, time_bonus, current_level_num)

        elif state == GAME_OVER_STATE:
            game_over_timer += 1
            draw_game_over(screen, game_over_timer, player.score)

        elif state == WIN_STATE:
            win_timer += 1
            draw_win_screen(screen, win_timer, player.score)

        pygame.display.flip()


if __name__ == "__main__":
    main()
