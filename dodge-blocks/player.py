import pygame

from settings import PLAYER_SPEED, WIDTH


class Player:
    def __init__(self):
        self.rect = pygame.Rect(260, 620, 80, 60)
        self.color = (0, 255, 255)
        self.lives = 1

    def reset(self):
        self.rect.x = (WIDTH - self.rect.width) // 2
        self.rect.y = 620

    def update(self, keys):
        if keys[pygame.K_LEFT] and self.rect.left > 0:
            self.rect.x -= PLAYER_SPEED

        if keys[pygame.K_RIGHT] and self.rect.right < WIDTH:
            self.rect.x += PLAYER_SPEED
