import os
import json
import pygame
import settings

def load_high_score():
    if os.path.exists(settings.HIGH_SCORE_FILE):
        try:
            with open(settings.HIGH_SCORE_FILE, "r") as f:
                data = json.load(f)
                return data.get("highscore", 0)
        except Exception:
            return 0
    return 0

def save_high_score(score):
    try:
        with open(settings.HIGH_SCORE_FILE, "w") as f:
            json.dump({"highscore": score}, f)
    except Exception as e:
        print(f"Failed to save high score: {e}")

# Helper to draw volumetric hearts
def draw_heart(screen, x, y, size, color):
    r = size // 4
    pygame.draw.circle(screen, color, (x - r, y - r), r)
    pygame.draw.circle(screen, color, (x + r, y - r), r)
    points = [
        (x - 2*r, y - r + 1),
        (x + 2*r, y - r + 1),
        (x, y + size // 2)
    ]
    pygame.draw.polygon(screen, color, points)

def draw_gradient_background(screen, color_top, color_bottom, width, height):
    steps = 45
    h_step = height // steps
    for i in range(steps):
        t = i / (steps - 1)
        r = int(color_top[0] + (color_bottom[0] - color_top[0]) * t)
        g = int(color_top[1] + (color_bottom[1] - color_top[1]) * t)
        b = int(color_top[2] + (color_bottom[2] - color_top[2]) * t)
        pygame.draw.rect(screen, (r, g, b), (0, i * h_step, width, h_step + 1))
