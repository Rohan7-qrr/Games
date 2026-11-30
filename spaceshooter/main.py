import pygame
import random
import sys

# Initialize Pygame
pygame.init()

# Screen
WIDTH, HEIGHT = 600, 700
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Space Shooter")

clock = pygame.time.Clock()

# Colors
BLACK = (0, 0, 0)
CYAN = (0, 255, 255)
RED = (255, 50, 50)
YELLOW = (255, 255, 0)
WHITE = (255, 255, 255)

# Fonts
font = pygame.font.SysFont("Arial", 28)
game_font = pygame.font.SysFont("Arial", 60)

# Player
player = pygame.Rect(WIDTH // 2 - 30, HEIGHT - 60, 60, 40)
player_speed = 7

# Lists
bullets = []
enemies = []

# Score
score = 0

# Spawn timer
enemy_timer = 0
spawn_delay = 1000  # milliseconds

game_over = False

# Main loop
while True:
    dt = clock.tick(60)

    # Events
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()

        if not game_over:
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    bullet = pygame.Rect(
                        player.centerx - 3,
                        player.top - 15,
                        6,
                        15,
                    )
                    bullets.append(bullet)

    keys = pygame.key.get_pressed()

    if not game_over:
        if keys[pygame.K_LEFT]:
            player.x -= player_speed

        if keys[pygame.K_RIGHT]:
            player.x += player_speed

        # Keep inside screen
        player.x = max(0, min(player.x, WIDTH - player.width))

        # Spawn enemies
        enemy_timer += dt
        if enemy_timer >= spawn_delay:
            enemy_timer = 0
            x = random.randint(0, WIDTH - 40)
            enemies.append(pygame.Rect(x, 0, 40, 40))

        # Move bullets
        for bullet in bullets[:]:
            bullet.y -= 10
            if bullet.bottom < 0:
                bullets.remove(bullet)

        # Move enemies
        for enemy in enemies[:]:
            enemy.y += 4

            # Enemy reaches bottom
            if enemy.bottom >= HEIGHT:
                game_over = True

            # Collision with player
            if enemy.colliderect(player):
                game_over = True

        # Bullet collisions
        for bullet in bullets[:]:
            for enemy in enemies[:]:
                if bullet.colliderect(enemy):
                    bullets.remove(bullet)
                    enemies.remove(enemy)
                    score += 10
                    break

    # Drawing
    screen.fill(BLACK)

    # Player
    pygame.draw.rect(screen, CYAN, player)

    # Bullets
    for bullet in bullets:
        pygame.draw.rect(screen, YELLOW, bullet)

    # Enemies
    for enemy in enemies:
        pygame.draw.rect(screen, RED, enemy)

    # Score
    score_surface = font.render(f"Score: {score}", True, WHITE)
    screen.blit(score_surface, (20, 20))

    # Game Over
    if game_over:
        text = game_font.render("GAME OVER", True, WHITE)
        screen.blit(
            text,
            (
                WIDTH // 2 - text.get_width() // 2,
                HEIGHT // 2 - text.get_height() // 2,
            ),
        )

    pygame.display.flip()