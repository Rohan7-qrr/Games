import pygame

from settings import BLOCK_HEIGHT, BLOCK_SPEED, BLOCK_WIDTH, WIDTH


class FallingBlock:
    def __init__(self, x, variant="standard", speed_multiplier=1.0):
        self.variant = variant
        width = BLOCK_WIDTH
        if variant == "wide":
            width = BLOCK_WIDTH + 20
        elif variant == "narrow":
            width = max(24, BLOCK_WIDTH - 12)

        self.width = width
        self.height = BLOCK_HEIGHT
        self.speed = BLOCK_SPEED * speed_multiplier
        if variant == "fast":
            self.speed *= 1.25

        max_x = max(0, WIDTH - self.width)
        self.rect = pygame.Rect(min(max(0, x), max_x), 0, self.width, self.height)

    def update(self):
        self.rect.y += self.speed
