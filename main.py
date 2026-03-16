import pygame
import random
import sys
import os

pygame.init()

# ---------------- AUDIO INIT ----------------
audio_ok = True
try:
    pygame.mixer.init()
except Exception as e:
    print("Audio init failed:", e)
    audio_ok = False

# ---------------- SCREEN ----------------
WIDTH = 1000
HEIGHT = 650
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Free Fire 2D - Alok Project")

clock = pygame.time.Clock()
FPS = 60

# ---------------- COLORS ----------------
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
CYAN = (0, 255, 255)
YELLOW = (255, 215, 0)
PINK = (255, 100, 255)
GREEN = (0, 255, 0)
RED = (255, 0, 0)
ORANGE = (255, 150, 0)
DARK_RED = (150, 0, 0)
GRAY = (180, 180, 180)

# ---------------- FONTS ----------------
font = pygame.font.SysFont("arial", 28)
small_font = pygame.font.SysFont("arial", 22)
big_font = pygame.font.SysFont("arial", 60)

# ---------------- HELPERS ----------------
def load_image(path, size):
    img = pygame.image.load(path)
    return pygame.transform.scale(img, size)

def load_sound_safe(path, volume=0.5):
    if not audio_ok:
        return None
    try:
        snd = pygame.mixer.Sound(path)
        snd.set_volume(volume)
        return snd
    except Exception as e:
        print(f"Sound load failed: {path} -> {e}")
        return None

def draw_text(text, color, x, y, use_small=False):
    use_font = small_font if use_small else font
    img = use_font.render(text, True, color)
    screen.blit(img, (x, y))

def draw_center_text(text, color, y, use_big=False):
    use_font = big_font if use_big else font
    img = use_font.render(text, True, color)
    rect = img.get_rect(center=(WIDTH // 2, y))
    screen.blit(img, rect)

# ---------------- FILE CHECKS ----------------
required_image_files = [
    "images/background.jpg",
    "images/player.png",
    "images/enemy.png",
    "images/bullet.png",
    "images/gun1.jpg",
    "images/gun2.jpg",
    "images/gun3.jpg",
    "images/gun4.jpg",
    "images/gun5.jpg",
]

for file_path in required_image_files:
    if not os.path.exists(file_path):
        print("Missing file:", file_path)

# ---------------- LOAD IMAGES ----------------
bg_img = load_image("images/background.jpg", (WIDTH, HEIGHT))
player_img = load_image("images/player.png", (80, 80))
enemy_img = load_image("images/enemy.png", (60, 60))
bullet_img = load_image("images/bullet.png", (18, 30))

gun_images = [
    load_image("images/gun1.jpg", (60, 35)),
    load_image("images/gun2.jpg", (60, 35)),
    load_image("images/gun3.jpg", (60, 35)),
    load_image("images/gun4.jpg", (60, 35)),
    load_image("images/gun5.jpg", (60, 35)),
]

gun_names = ["Pistol", "SMG", "Rifle", "Shotgun", "Sniper"]

# ---------------- LOAD SOUNDS ----------------
shoot_sounds = [
    load_sound_safe("sounds/gun1.wav"),
    load_sound_safe("sounds/gun2.mp3"),
    load_sound_safe("sounds/gun3.mp3"),
    load_sound_safe("sounds/gun4.mp3"),
    load_sound_safe("sounds/gun5.mp3"),
]

# ---------------- BACKGROUND MUSIC ----------------
music_loaded = False
if audio_ok:
    try:
        pygame.mixer.music.load("sounds/bg_music.mp3")
        pygame.mixer.music.set_volume(0.4)
        music_loaded = True
    except Exception as e:
        print("Background music load failed:", e)
        music_loaded = False

# ---------------- HIGH SCORE ----------------
try:
    with open("highscore.txt", "r") as f:
        high_score = int(f.read().strip())
except:
    high_score = 0

# ---------------- PLAYER ----------------
player_width = 80
player_height = 80
player_x = WIDTH // 2
player_y = HEIGHT - 120
player_speed = 7
player_health = 100
player_max_health = 100
display_health = 100

# ---------------- GUN ----------------
current_gun = 0
gun_speed = [10, 14, 12, 9, 16]
gun_damage = [10, 8, 12, 18, 25]
gun_fire_delay = [350, 180, 240, 500, 700]
last_shot_time = 0

# ---------------- BULLETS ----------------
bullets = []
enemy_bullets = []

# ---------------- ENEMIES ----------------
enemy_speed = 3
enemy_count = 5
enemies = []

# ---------------- EFFECTS ----------------
explosions = []

# ---------------- STATE ----------------
score = 0
level = 1
paused = False
game_over = False
game_started = False

# ---------------- MENU BUTTONS ----------------
start_button = pygame.Rect(WIDTH // 2 - 140, HEIGHT // 2 + 20, 280, 70)
quit_button = pygame.Rect(WIDTH // 2 - 140, HEIGHT // 2 + 110, 280, 70)

# ---------------- GUN SELECTION BUTTONS ----------------
gun_buttons = []
gun_button_y = HEIGHT - 70
gun_button_width = 90
gun_button_height = 45
gun_button_gap = 10
gun_start_x = 20

for i in range(5):
    rect = pygame.Rect(
        gun_start_x + i * (gun_button_width + gun_button_gap),
        gun_button_y,
        gun_button_width,
        gun_button_height
    )
    gun_buttons.append(rect)

def create_enemy():
    return {
        "x": random.randint(0, WIDTH - 60),
        "y": random.randint(-700, -60),
        "health": 30
    }

def reset_game():
    global score, level, enemy_speed, player_health, display_health
    global bullets, enemy_bullets, explosions, enemies, game_over
    global player_x, player_y, last_shot_time

    score = 0
    level = 1
    enemy_speed = 3
    player_health = 100
    display_health = 100
    bullets = []
    enemy_bullets = []
    explosions = []
    enemies = [create_enemy() for _ in range(enemy_count)]
    player_x = WIDTH // 2
    player_y = HEIGHT - 120
    last_shot_time = 0
    game_over = False

def fire_player_bullet():
    global last_shot_time
    now = pygame.time.get_ticks()

    if now - last_shot_time >= gun_fire_delay[current_gun]:
        bullets.append({
            "x": player_x + 31,
            "y": player_y,
            "speed": gun_speed[current_gun],
            "damage": gun_damage[current_gun]
        })

        # Selected gun ke hisab se sound
        if 0 <= current_gun < len(shoot_sounds):
            current_sound = shoot_sounds[current_gun]
            if current_sound is not None:
                current_sound.stop()
                current_sound.play()

        last_shot_time = now

def draw_health_bar(x, y, health):
    pygame.draw.rect(screen, DARK_RED, (x, y, 200, 20))
    pygame.draw.rect(screen, GREEN, (x, y, max(0, int(health * 2)), 20))
    pygame.draw.rect(screen, WHITE, (x, y, 200, 20), 2)

def draw_main_menu():
    screen.blit(bg_img, (0, 0))

    overlay = pygame.Surface((WIDTH, HEIGHT))
    overlay.set_alpha(140)
    overlay.fill((0, 0, 0))
    screen.blit(overlay, (0, 0))

    draw_center_text("FREE FIRE 2D", YELLOW, HEIGHT // 2 - 90, use_big=True)
    draw_center_text("Python Game Project - Alok", WHITE, HEIGHT // 2 - 25)

    pygame.draw.rect(screen, ORANGE, start_button, border_radius=12)
    pygame.draw.rect(screen, RED, quit_button, border_radius=12)

    draw_center_text("START GAME", BLACK, start_button.centery)
    draw_center_text("QUIT", WHITE, quit_button.centery)

    draw_center_text("Gun Change: Press 1 to 5", GRAY, HEIGHT - 35)

def draw_gun_buttons():
    draw_text("Select Gun:", WHITE, 20, HEIGHT - 105, use_small=True)

    for i, rect in enumerate(gun_buttons):
        if i == current_gun:
            pygame.draw.rect(screen, ORANGE, rect, border_radius=8)
        else:
            pygame.draw.rect(screen, GRAY, rect, border_radius=8)

        pygame.draw.rect(screen, WHITE, rect, 2, border_radius=8)

        label = small_font.render(f"{i+1}. {gun_names[i]}", True, BLACK)
        label_rect = label.get_rect(center=rect.center)
        screen.blit(label, label_rect)

# ---------------- INITIAL ENEMIES ----------------
enemies = [create_enemy() for _ in range(enemy_count)]

# ---------------- START MUSIC ----------------
if music_loaded:
    try:
        pygame.mixer.music.play(-1)
    except Exception as e:
        print("Music play failed:", e)

# ---------------- MAIN LOOP ----------------
running = True

while running:
    clock.tick(FPS)

    # ---------- EVENTS ----------
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if not game_started:
            if event.type == pygame.MOUSEBUTTONDOWN:
                if start_button.collidepoint(event.pos):
                    game_started = True
                    reset_game()
                elif quit_button.collidepoint(event.pos):
                    running = False

        else:
            if event.type == pygame.MOUSEBUTTONDOWN:
                for i, rect in enumerate(gun_buttons):
                    if rect.collidepoint(event.pos):
                        current_gun = i

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_p:
                    paused = not paused

                elif event.key == pygame.K_1:
                    current_gun = 0
                elif event.key == pygame.K_2:
                    current_gun = 1
                elif event.key == pygame.K_3:
                    current_gun = 2
                elif event.key == pygame.K_4:
                    current_gun = 3
                elif event.key == pygame.K_5:
                    current_gun = 4

                if not game_over:
                    if event.key == pygame.K_SPACE:
                        fire_player_bullet()
                else:
                    if event.key == pygame.K_r:
                        reset_game()
                    elif event.key == pygame.K_m:
                        game_started = False
                        paused = False

    # ---------- MAIN MENU ----------
    if not game_started:
        draw_main_menu()
        pygame.display.update()
        continue

    # ---------- PAUSE ----------
    if paused:
        screen.blit(bg_img, (0, 0))
        overlay = pygame.Surface((WIDTH, HEIGHT))
        overlay.set_alpha(120)
        overlay.fill((0, 0, 0))
        screen.blit(overlay, (0, 0))

        draw_center_text("GAME PAUSED", RED, HEIGHT // 2 - 20, use_big=True)
        draw_center_text("Press P to Resume", WHITE, HEIGHT // 2 + 40)
        pygame.display.update()
        continue

    # ---------- BACKGROUND ----------
    screen.blit(bg_img, (0, 0))

    # ---------- PLAYER MOVE ----------
    if not game_over:
        keys = pygame.key.get_pressed()

        if keys[pygame.K_LEFT] and player_x > 0:
            player_x -= player_speed
        if keys[pygame.K_RIGHT] and player_x < WIDTH - player_width:
            player_x += player_speed
        if keys[pygame.K_UP] and player_y > 0:
            player_y -= player_speed
        if keys[pygame.K_DOWN] and player_y < HEIGHT - player_height:
            player_y += player_speed

    # ---------- PLAYER BULLET MOVE ----------
    for bullet in bullets[:]:
        bullet["y"] -= bullet["speed"]
        if bullet["y"] < -30:
            bullets.remove(bullet)

    # ---------- ENEMY LOGIC ----------
    player_rect = pygame.Rect(player_x, player_y, player_width, player_height)

    if not game_over:
        for enemy in enemies:
            enemy["y"] += enemy_speed

            if random.randint(0, 100) < 2:
                enemy_bullets.append({
                    "x": enemy["x"] + 25,
                    "y": enemy["y"] + 40,
                    "speed": 6
                })

            if enemy["y"] > HEIGHT:
                enemy["x"] = random.randint(0, WIDTH - 60)
                enemy["y"] = random.randint(-500, -60)
                enemy["health"] = 30

            enemy_rect = pygame.Rect(enemy["x"], enemy["y"], 60, 60)

            for bullet in bullets[:]:
                bullet_rect = pygame.Rect(bullet["x"], bullet["y"], 18, 30)

                if bullet_rect.colliderect(enemy_rect):
                    enemy["health"] -= bullet["damage"]
                    explosions.append([enemy["x"] + 30, enemy["y"] + 30, 10])

                    if bullet in bullets:
                        bullets.remove(bullet)

                    if enemy["health"] <= 0:
                        score += 1
                        enemy["x"] = random.randint(0, WIDTH - 60)
                        enemy["y"] = random.randint(-500, -60)
                        enemy["health"] = 30
                    break

    # ---------- ENEMY BULLET MOVE ----------
    if not game_over:
        for ebullet in enemy_bullets[:]:
            ebullet["y"] += ebullet["speed"]
            bullet_rect = pygame.Rect(ebullet["x"], ebullet["y"], 10, 20)

            if bullet_rect.colliderect(player_rect):
                player_health -= 10
                enemy_bullets.remove(ebullet)
                continue

            if ebullet["y"] > HEIGHT:
                enemy_bullets.remove(ebullet)

    # ---------- LEVEL SYSTEM ----------
    if score >= 20:
        level = 3
        enemy_speed = 6
    elif score >= 10:
        level = 2
        enemy_speed = 4
    else:
        level = 1
        enemy_speed = 3

    # ---------- HEALTH ANIMATION ----------
    if display_health > player_health:
        display_health -= 0.5
    elif display_health < player_health:
        display_health += 0.5

    if player_health <= 0:
        player_health = 0
        game_over = True

        if score > high_score:
            high_score = score
            with open("highscore.txt", "w") as f:
                f.write(str(high_score))

    # ---------- DRAW PLAYER ----------
    screen.blit(player_img, (player_x, player_y))
    screen.blit(gun_images[current_gun], (player_x + 35, player_y + 20))

    # ---------- DRAW PLAYER BULLETS ----------
    for bullet in bullets:
        screen.blit(bullet_img, (bullet["x"], bullet["y"]))

    # ---------- DRAW ENEMIES ----------
    for enemy in enemies:
        screen.blit(enemy_img, (enemy["x"], enemy["y"]))

    # ---------- DRAW ENEMY BULLETS ----------
    for ebullet in enemy_bullets:
        pygame.draw.rect(screen, RED, (ebullet["x"], ebullet["y"], 10, 20))

    # ---------- EXPLOSION EFFECT ----------
    for exp in explosions[:]:
        pygame.draw.circle(screen, ORANGE, (exp[0], exp[1]), exp[2])
        pygame.draw.circle(screen, YELLOW, (exp[0], exp[1]), max(1, exp[2] // 2))
        exp[2] += 2
        if exp[2] > 30:
            explosions.remove(exp)

    # ---------- UI ----------
    draw_text(f"Score: {score}", CYAN, 20, 20)
    draw_text(f"High Score: {high_score}", YELLOW, 20, 55)
    draw_text(f"Level: {level}", PINK, 20, 90)
    draw_text(f"Gun: {gun_names[current_gun]}", GREEN, 20, 125)
    draw_text("Press 1-5 to change gun", WHITE, WIDTH - 280, 20, use_small=True)
    draw_text("P = Pause", WHITE, WIDTH - 140, 50, use_small=True)

    draw_health_bar(20, 165, display_health)
    draw_gun_buttons()

    # ---------- GAME OVER ----------
    if game_over:
        overlay = pygame.Surface((WIDTH, HEIGHT))
        overlay.set_alpha(130)
        overlay.fill((0, 0, 0))
        screen.blit(overlay, (0, 0))

        draw_center_text("GAME OVER", RED, HEIGHT // 2 - 40, use_big=True)
        draw_center_text("Press R to Restart", WHITE, HEIGHT // 2 + 25)
        draw_center_text("Press M for Main Menu", YELLOW, HEIGHT // 2 + 60)

    pygame.display.update()

pygame.quit()
sys.exit()