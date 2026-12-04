import random

import pygame


class Dice:

    PIP_POSITIONS = {
        1: [(1, 1)],
        2: [(0, 0), (2, 2)],
        3: [(0, 0), (1, 1), (2, 2)],
        4: [(0, 0), (0, 2), (2, 0), (2, 2)],
        5: [(0, 0), (0, 2), (1, 1), (2, 0), (2, 2)],
        6: [(0, 0), (0, 1), (0, 2), (2, 0), (2, 1), (2, 2)]
    }

    def __init__(self, parent=None, size=110, speed=60):
        self.size = size
        self.speed = speed
        self.rolling = False
        self.value = 1
        self._callback = None
        self._result = 1
        self._steps = 12
        self._frame = 0
        self._next_frame_at = 0
        self.offset = (0, 0)

    def roll(self):
        return random.randint(1, 6)

    def animate_roll(self, callback):
        if self.rolling:
            return

        self.rolling = True
        self._callback = callback
        self._result = self.roll()
        self._frame = 0
        self._next_frame_at = pygame.time.get_ticks()

    def update(self):
        if not self.rolling:
            return

        now = pygame.time.get_ticks()
        if now < self._next_frame_at:
            return

        if self._frame >= self._steps:
            self.rolling = False
            self.value = self._result
            self.offset = (0, 0)
            callback = self._callback
            self._callback = None
            if callback is not None:
                callback(self._result)
            return

        wobble = [
            (0, 0),
            (3, -2),
            (-3, 2),
            (2, 3),
            (-2, -3)
        ][self._frame % 5]
        self.offset = wobble
        self.value = random.randint(1, 6)
        self._frame += 1
        self._next_frame_at = now + self.speed

    def draw(self, surface, position):
        size = self.size
        dx, dy = self.offset
        margin = max(4, round(size * 0.11))
        left = position[0] + margin + dx
        top = position[1] + margin + dy
        right = position[0] + size - margin + dx
        bottom = position[1] + size - margin + dy

        shadow_dx = max(2, round(size * 0.045))
        shadow_dy = max(2, round(size * 0.064))
        corner_radius = max(4, round(size * 0.16))
        pygame.draw.rect(
            surface,
            (138, 138, 138),
            (left + shadow_dx, top + shadow_dy,
             right - left, bottom - top),
            border_radius=corner_radius
        )
        pygame.draw.rect(
            surface,
            (255, 253, 245),
            (left, top, right - left, bottom - top),
            border_radius=corner_radius
        )
        pygame.draw.rect(
            surface,
            (51, 51, 51),
            (left, top, right - left, bottom - top),
            width=3,
            border_radius=corner_radius
        )

        pip_radius = max(2, round(size * 0.064))
        pip_margin = max(8, round(size * 0.22))
        pip_area_left = left + pip_margin
        pip_area_top = top + pip_margin
        pip_area_right = right - pip_margin
        pip_area_bottom = bottom - pip_margin

        for grid_x, grid_y in self.PIP_POSITIONS[self.value]:
            x = pip_area_left + grid_x * (
                (pip_area_right - pip_area_left) / 2
            )
            y = pip_area_top + grid_y * (
                (pip_area_bottom - pip_area_top) / 2
            )
            pygame.draw.circle(
                surface,
                (32, 32, 32),
                (round(x), round(y)),
                pip_radius
            )
