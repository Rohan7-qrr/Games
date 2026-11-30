import random

import pygame

from config import (
    BALL_SIZE,
    HEIGHT,
    PADDLE_HEIGHT,
    PADDLE_SPEED,
    PADDLE_WIDTH,
    WIDTH,
    WINNING_SCORE,
)


class GameState:
    def __init__(self):
        self.left_paddle = pygame.Rect(
            30, HEIGHT // 2 - PADDLE_HEIGHT // 2,
            PADDLE_WIDTH, PADDLE_HEIGHT,
        )
        self.right_paddle = pygame.Rect(
            WIDTH - 45, HEIGHT // 2 - PADDLE_HEIGHT // 2,
            PADDLE_WIDTH, PADDLE_HEIGHT,
        )
        self.ball = pygame.Rect(
            WIDTH // 2 - BALL_SIZE // 2,
            HEIGHT // 2 - BALL_SIZE // 2,
            BALL_SIZE,
            BALL_SIZE,
        )
        self.left_score = 0
        self.right_score = 0
        self.started = False
        self.game_mode = None
        self.difficulty = "normal"
        self.game_over = False
        self.winner = ""
        self.reset_ball()

    def reset_ball(self):
        self.ball.center = (WIDTH // 2, HEIGHT // 2)
        self.ball_speed_x = random.choice((5, -5))
        self.ball_speed_y = random.choice((5, -5))

    def start_game(self, mode):
        self.started = True
        self.game_mode = mode
        self.left_score = 0
        self.right_score = 0
        self.game_over = False
        self.winner = ""
        self.left_paddle.centery = HEIGHT // 2
        self.right_paddle.centery = HEIGHT // 2
        self.reset_ball()

    def update(self, keys, play_sound):
        if self.game_mode == "computer":
            computer_speed = {"easy": 2, "normal": 4, "hard": PADDLE_SPEED - 1}[
                self.difficulty
            ]
            if self.left_paddle.centery < self.ball.centery and self.left_paddle.bottom < HEIGHT:
                self.left_paddle.y += min(
                    computer_speed,
                    self.ball.centery - self.left_paddle.centery,
                )
            elif self.left_paddle.centery > self.ball.centery and self.left_paddle.top > 0:
                self.left_paddle.y -= min(
                    computer_speed,
                    self.left_paddle.centery - self.ball.centery,
                )

            if keys[pygame.K_UP] and self.right_paddle.top > 0:
                self.right_paddle.y -= PADDLE_SPEED
            if keys[pygame.K_DOWN] and self.right_paddle.bottom < HEIGHT:
                self.right_paddle.y += PADDLE_SPEED
        else:
            if keys[pygame.K_w] and self.left_paddle.top > 0:
                self.left_paddle.y -= PADDLE_SPEED
            if keys[pygame.K_s] and self.left_paddle.bottom < HEIGHT:
                self.left_paddle.y += PADDLE_SPEED

            if keys[pygame.K_UP] and self.right_paddle.top > 0:
                self.right_paddle.y -= PADDLE_SPEED
            if keys[pygame.K_DOWN] and self.right_paddle.bottom < HEIGHT:
                self.right_paddle.y += PADDLE_SPEED

        self.ball.x += self.ball_speed_x
        self.ball.y += self.ball_speed_y

        if self.ball.top <= 0 or self.ball.bottom >= HEIGHT:
            self.ball_speed_y *= -1
            play_sound(120, duration=0.06, volume=0.18)

        if self.ball.colliderect(self.left_paddle):
            self.ball_speed_x *= -1
            play_sound(220, duration=0.05, volume=0.2)

        if self.ball.colliderect(self.right_paddle):
            self.ball_speed_x *= -1
            play_sound(220, duration=0.05, volume=0.2)

        if self.ball.left <= 0:
            self.right_score += 1
            play_sound(300, duration=0.18, volume=0.22)
            self.reset_ball()
            if self.right_score >= WINNING_SCORE:
                self.game_over = True
                self.winner = "Right Player Wins!"

        if self.ball.right >= WIDTH:
            self.left_score += 1
            play_sound(300, duration=0.18, volume=0.22)
            self.reset_ball()
            if self.left_score >= WINNING_SCORE:
                self.game_over = True
                self.winner = "Left Player Wins!"