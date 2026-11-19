import random
from dataclasses import dataclass, field

import pygame

from config import HEIGHT, WIDTH
from high_score import load_high_score


@dataclass
class Star:
    x: int
    y: int
    speed: int
    size: int


@dataclass
class GameState:
    player: pygame.Rect = field(
        default_factory=lambda: pygame.Rect(WIDTH // 2 - 25, HEIGHT - 70, 50, 42)
    )
    player_speed: int = 7
    player_shot_cooldown: int = 0
    bullets: list[pygame.Rect] = field(default_factory=list)
    gold_asteroids: list[pygame.Rect] = field(default_factory=list)
    red_asteroids: list[pygame.Rect] = field(default_factory=list)
    stars: list[Star] = field(
        default_factory=lambda: [
            Star(
                x=random.randint(0, WIDTH),
                y=random.randint(0, HEIGHT),
                speed=random.randint(1, 4),
                size=random.randint(1, 3),
            )
            for _ in range(120)
        ]
    )
    mode: str = "menu"
    music_volume: float = 0.25
    score: int = 0
    lives: int = 3
    level: int = 1
    high_score: int = field(default_factory=load_high_score)
