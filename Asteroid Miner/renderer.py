import random

import pygame

from config import (
    BLACK,
    CYAN,
    DARK_CYAN,
    GOLD,
    GREEN,
    HEIGHT,
    RED,
    WHITE,
    WIDTH,
)
from state import GameState, Star


MENU_START_BUTTON = pygame.Rect(WIDTH // 2 - 90, HEIGHT // 2 + 10, 180, 48)
MENU_SETTINGS_BUTTON = pygame.Rect(WIDTH // 2 - 90, HEIGHT // 2 + 120, 180, 48)
SETTINGS_HELP_BUTTON = pygame.Rect(WIDTH // 2 - 170, HEIGHT // 2 + 130, 160, 48)
SETTINGS_BACK_BUTTON = pygame.Rect(WIDTH // 2 + 10, HEIGHT // 2 + 130, 160, 48)
HELP_BACK_BUTTON = pygame.Rect(WIDTH // 2 - 120, HEIGHT - 76, 240, 48)
VOLUME_SLIDER = pygame.Rect(WIDTH // 2 - 150, HEIGHT // 2 + 10, 300, 18)


def draw_button(
    screen: pygame.Surface,
    rect: pygame.Rect,
    label: str,
    font: pygame.font.Font,
) -> None:
    pygame.draw.rect(screen, DARK_CYAN, rect, border_radius=8)
    pygame.draw.rect(screen, CYAN, rect, 2, border_radius=8)
    text = font.render(label, True, WHITE)
    screen.blit(
        text,
        (rect.centerx - text.get_width() // 2, rect.centery - text.get_height() // 2),
    )


def draw_player(screen: pygame.Surface, player: pygame.Rect) -> None:
    pygame.draw.polygon(
        screen,
        CYAN,
        [
            (player.centerx, player.y),
            (player.x, player.bottom),
            (player.right, player.bottom),
        ],
    )
    pygame.draw.rect(screen, DARK_CYAN, (player.centerx - 5, player.top + 8, 10, 10))


def draw_asteroid(
    screen: pygame.Surface, asteroid: pygame.Rect, color: tuple[int, int, int]
) -> None:
    pygame.draw.circle(screen, color, asteroid.center, asteroid.width // 2)
    pygame.draw.circle(screen, WHITE, asteroid.center, 3)


def draw_bullet(screen: pygame.Surface, bullet: pygame.Rect) -> None:
    pygame.draw.rect(screen, GREEN, bullet)


def draw_background(screen: pygame.Surface, stars: list[Star]) -> None:
    screen.fill(BLACK)
    for star in stars:
        star.y += star.speed
        if star.y > HEIGHT:
            star.y = 0
            star.x = random.randint(0, WIDTH)
        pygame.draw.circle(screen, WHITE, (int(star.x), int(star.y)), star.size)


def draw_hud(
    screen: pygame.Surface,
    state: GameState,
    font: pygame.font.Font,
) -> None:
    score_text = font.render(f"Score: {state.score}", True, WHITE)
    lives_text = font.render(f"Lives: {state.lives}", True, WHITE)
    level_text = font.render(f"Level: {state.level}", True, WHITE)
    high_score_text = font.render(f"Best: {state.high_score}", True, WHITE)

    screen.blit(score_text, (15, 15))
    screen.blit(lives_text, (15, 50))
    screen.blit(level_text, (15, 85))
    screen.blit(high_score_text, (WIDTH - 180, 15))


def draw_frame(
    screen: pygame.Surface,
    state: GameState,
    title_font: pygame.font.Font,
    font: pygame.font.Font,
    small_font: pygame.font.Font,
) -> None:
    draw_background(screen, state.stars)

    if state.mode == "menu":
        title = title_font.render("ASTEROID MINER", True, CYAN)

        screen.blit(
            title,
            (WIDTH // 2 - title.get_width() // 2, HEIGHT // 2 - 90),
        )
        draw_button(screen, MENU_START_BUTTON, "Start", font)
        draw_button(screen, MENU_SETTINGS_BUTTON, "Settings", font)
    elif state.mode == "settings":
        title = title_font.render("SETTINGS", True, CYAN)
        volume_label = font.render("Music Volume", True, WHITE)
        volume_value = font.render(f"{round(state.music_volume * 100)}%", True, WHITE)

        screen.blit(title, (WIDTH // 2 - title.get_width() // 2, HEIGHT // 2 - 120))
        screen.blit(
            volume_label,
            (WIDTH // 2 - volume_label.get_width() // 2, HEIGHT // 2 - 30),
        )
        pygame.draw.rect(screen, DARK_CYAN, VOLUME_SLIDER, border_radius=9)
        filled_width = round(VOLUME_SLIDER.width * state.music_volume)
        if filled_width:
            pygame.draw.rect(
                screen,
                CYAN,
                pygame.Rect(
                    VOLUME_SLIDER.left,
                    VOLUME_SLIDER.top,
                    filled_width,
                    VOLUME_SLIDER.height,
                ),
                border_radius=9,
            )
        knob_x = VOLUME_SLIDER.left + filled_width
        pygame.draw.circle(screen, WHITE, (knob_x, VOLUME_SLIDER.centery), 10)
        screen.blit(
            volume_value,
            (WIDTH // 2 - volume_value.get_width() // 2, HEIGHT // 2 + 45),
        )
        draw_button(screen, SETTINGS_HELP_BUTTON, "Help", font)
        draw_button(screen, SETTINGS_BACK_BUTTON, "Back", font)
    elif state.mode == "help":
        title = title_font.render("HOW TO PLAY", True, CYAN)
        screen.blit(title, (WIDTH // 2 - title.get_width() // 2, 45))

        controls_heading = font.render("CONTROLS", True, CYAN)
        screen.blit(
            controls_heading,
            (WIDTH // 2 - controls_heading.get_width() // 2, 132),
        )
        control_lines = (
            "Move left/right: A / D or Left / Right Arrow",
            "Fire: SPACE",
        )
        for index, line in enumerate(control_lines):
            text = small_font.render(line, True, WHITE)
            screen.blit(text, (WIDTH // 2 - text.get_width() // 2, 170 + index * 32))

        rules_heading = font.render("RULES", True, CYAN)
        screen.blit(
            rules_heading,
            (WIDTH // 2 - rules_heading.get_width() // 2, 252),
        )
        rule_lines = (
            ("Gold asteroid: +20 when shot, +15 when collected", GOLD),
            ("Red asteroid: +10 when shot; collision costs 1 life", RED),
            ("You start with 3 lives. Lose them all and the game ends.", WHITE),
            ("Every 120 points advances a level; asteroids get faster.", WHITE),
        )
        for index, (line, color) in enumerate(rule_lines):
            text = small_font.render(line, True, color)
            screen.blit(text, (WIDTH // 2 - text.get_width() // 2, 292 + index * 34))

        draw_button(screen, HELP_BACK_BUTTON, "Back to Settings", font)
    elif state.mode == "playing":
        draw_player(screen, state.player)
        for bullet in state.bullets:
            draw_bullet(screen, bullet)
        for asteroid in state.gold_asteroids:
            draw_asteroid(screen, asteroid, GOLD)
        for asteroid in state.red_asteroids:
            draw_asteroid(screen, asteroid, RED)
        draw_hud(screen, state, font)
    elif state.mode == "gameover":
        game_over = title_font.render("GAME OVER", True, RED)
        final_score = font.render(f"Final Score: {state.score}", True, WHITE)
        restart_msg = font.render("Press Enter or R to restart", True, WHITE)

        screen.blit(
            game_over,
            (WIDTH // 2 - game_over.get_width() // 2, HEIGHT // 2 - 80),
        )
        screen.blit(
            final_score,
            (WIDTH // 2 - final_score.get_width() // 2, HEIGHT // 2 + 10),
        )
        screen.blit(
            restart_msg,
            (WIDTH // 2 - restart_msg.get_width() // 2, HEIGHT // 2 + 60),
        )
