import pygame
import random
import math

# --- Setup ---
pygame.init()
WIDTH, HEIGHT = 900, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Galaxy Defender")

clock = pygame.time.Clock()

# --- Colors ---
WHITE = (255, 255, 255)
BLACK = (10, 10, 20)
BLUE = (50, 120, 255)
RED = (255, 80, 80)
GREEN = (80, 255, 120)
YELLOW = (255, 220, 70)

# --- Fonts ---
font = pygame.font.SysFont("arial", 28)
big_font = pygame.font.SysFont("arial", 64)

# --- Player ---
player_w, player_h = 60, 40
player_x = WIDTH // 2
player_y = HEIGHT - 80
player_speed = 7

# --- Bullets ---
bullets = []
bullet_speed = 11

# --- Enemies ---
enemies = []
enemy_speed = 3
spawn_timer = 0

score = 0
lives = 3
running = True
game_over = False

# --- Stars background ---
stars = []
for _ in range(120):
    stars.append([
        random.randint(0, WIDTH),
        random.randint(0, HEIGHT),
        random.randint(1, 3)
    ])

def draw_player(x, y):
    pygame.draw.polygon(screen, BLUE, [
        (x, y + player_h),
        (x + player_w // 2, y),
        (x + player_w, y + player_h)
    ])
    pygame.draw.rect(screen, WHITE, (x + 24, y + 10, 12, 20))

def draw_enemy(enemy):
    ex, ey, size = enemy
    pygame.draw.circle(screen, RED, (int(ex), int(ey)), size)
    pygame.draw.circle(screen, YELLOW, (int(ex - size // 3), int(ey - size // 3)), 5)

def draw_background():
    screen.fill(BLACK)
    for star in stars:
        pygame.draw.circle(screen, WHITE, (star[0], star[1]), star[2])
        star[1] += star[2]
        if star[1] > HEIGHT:
            star[0] = random.randint(0, WIDTH)
            star[1] = 0

while running:
    clock.tick(60)

    # --- Events ---
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN:
            if not game_over:
                if event.key == pygame.K_SPACE:
                    bullets.append([player_x + player_w // 2 - 3, player_y])
            else:
                if event.key == pygame.K_r:
                    score = 0
                    lives = 3
                    bullets.clear()
                    enemies.clear()
                    game_over = False

    keys = pygame.key.get_pressed()

    if not game_over:
        # --- Movement ---
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            player_x -= player_speed
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            player_x += player_speed

        player_x = max(0, min(WIDTH - player_w, player_x))

        # --- Spawn enemies ---
        spawn_timer += 1
        if spawn_timer > 30:
            size = random.randint(20, 40)
            enemies.append([
                random.randint(size, WIDTH - size),
                -size,
                size
            ])
            spawn_timer = 0

        # --- Move bullets ---
        for bullet in bullets[:]:
            bullet[1] -= bullet_speed
            if bullet[1] < -20:
                bullets.remove(bullet)

        # --- Move enemies ---
        for enemy in enemies[:]:
            enemy[1] += enemy_speed + score * 0.02

            # Player collision
            dist = math.hypot(
                enemy[0] - (player_x + player_w // 2),
                enemy[1] - (player_y + player_h // 2)
            )

            if dist < enemy[2] + 20:
                enemies.remove(enemy)
                lives -= 1
                if lives <= 0:
                    game_over = True
                continue

            # Missed enemy
            if enemy[1] > HEIGHT + enemy[2]:
                enemies.remove(enemy)
                lives -= 1
                if lives <= 0:
                    game_over = True

        # --- Bullet collision ---
        for bullet in bullets[:]:
            for enemy in enemies[:]:
                dist = math.hypot(bullet[0] - enemy[0], bullet[1] - enemy[1])
                if dist < enemy[2]:
                    if bullet in bullets:
                        bullets.remove(bullet)
                    if enemy in enemies:
                        enemies.remove(enemy)
                    score += 10
                    break

    # --- Draw ---
    draw_background()

    # Bullets
    for bullet in bullets:
        pygame.draw.rect(screen, GREEN, (bullet[0], bullet[1], 6, 18))

    # Enemies
    for enemy in enemies:
        draw_enemy(enemy)

    # Player
    if not game_over:
        draw_player(player_x, player_y)

    # HUD
    score_text = font.render(f"Score: {score}", True, WHITE)
    lives_text = font.render(f"Lives: {lives}", True, WHITE)

    screen.blit(score_text, (20, 15))
    screen.blit(lives_text, (20, 50))

    # Game over
    if game_over:
        over_text = big_font.render("GAME OVER", True, RED)
        retry_text = font.render("Press R to Restart", True, WHITE)

        screen.blit(over_text, (
            WIDTH // 2 - over_text.get_width() // 2,
            HEIGHT // 2 - 60
        ))
        screen.blit(retry_text, (
            WIDTH // 2 - retry_text.get_width() // 2,
            HEIGHT // 2 + 20
        ))

    pygame.display.flip()

pygame.quit()