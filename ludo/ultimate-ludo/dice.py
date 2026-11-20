import random
from tkinter import Canvas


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
        self.parent = parent
        self.size = size
        self.speed = speed
        self.canvas = None
        self.rolling = False
        self.value = 1

        if parent is not None:
            self.canvas = Canvas(
                parent,
                width=size,
                height=size,
                bg=parent.cget("bg"),
                highlightthickness=0
            )

            self.draw(self.value)

    def roll(self):
        return random.randint(1, 6)

    def animate_roll(self, callback):
        if self.rolling:
            return

        self.rolling = True
        result = self.roll()
        steps = 12

        def step(frame):
            if frame >= steps:
                self.rolling = False
                self.value = result
                self.draw(self.value)
                callback(result)
                return

            wobble = [
                (0, 0),
                (3, -2),
                (-3, 2),
                (2, 3),
                (-2, -3)
            ][frame % 5]
            self.draw(random.randint(1, 6), wobble)
            self.parent.after(self.speed, lambda: step(frame + 1))

        step(0)

    def rounded_rectangle(self, left, top, right, bottom, radius, **kwargs):
        points = [
            left + radius, top,
            right - radius, top,
            right, top,
            right, top + radius,
            right, bottom - radius,
            right, bottom,
            right - radius, bottom,
            left + radius, bottom,
            left, bottom,
            left, bottom - radius,
            left, top + radius,
            left, top
        ]
        return self.canvas.create_polygon(
            points,
            smooth=True,
            splinesteps=12,
            **kwargs
        )

    def draw(self, value, offset=(0, 0)):
        if self.canvas is None:
            return

        self.canvas.delete("all")
        size = self.size
        dx, dy = offset
        margin = 12
        left = margin + dx
        top = margin + dy
        right = size - margin + dx
        bottom = size - margin + dy

        # Soft shadow and a raised, light face give the die a physical look.
        shadow_dx = 5
        shadow_dy = 7
        self.rounded_rectangle(
            left + shadow_dx,
            top + shadow_dy,
            right + shadow_dx,
            bottom + shadow_dy,
            radius=18,
            fill="#8a8a8a",
            outline=""
        )
        self.rounded_rectangle(
            left,
            top,
            right,
            bottom,
            radius=18,
            fill="#fffdf5",
            outline="#333333",
            width=3
        )

        pip_radius = 7
        pip_area_left = left + 24
        pip_area_top = top + 24
        pip_area_right = right - 24
        pip_area_bottom = bottom - 24

        for grid_x, grid_y in self.PIP_POSITIONS[value]:
            x = pip_area_left + grid_x * (
                (pip_area_right - pip_area_left) / 2
            )
            y = pip_area_top + grid_y * (
                (pip_area_bottom - pip_area_top) / 2
            )
            self.canvas.create_oval(
                x - pip_radius,
                y - pip_radius,
                x + pip_radius,
                y + pip_radius,
                fill="#202020",
                outline=""
            )
