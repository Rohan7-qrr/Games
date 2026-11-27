import pygame

HOME_POSITIONS = {
    "red": [(2, 2), (4, 2), (2, 4), (4, 4)],
    "green": [(10, 2), (12, 2), (10, 4), (12, 4)],
    "yellow": [(2, 10), (4, 10), (2, 12), (4, 12)],
    "blue": [(10, 10), (12, 10), (10, 12), (12, 12)]
}

PATH = [
    (6,13),(6,12),(6,11),(6,10),(6,9),
    (5,8),(4,8),(3,8),(2,8),(1,8),(0,8),
    (0,7),(0,6),(1,6),(2,6),(3,6),(4,6),
    (5,6),(6,5),(6,4),(6,3),(6,2),(6,1),
    (6,0),(7,0),(8,0),(8,1),(8,2),(8,3),
    (8,4),(8,5),(9,6),(10,6),(11,6),(12,6),
    (13,6),(14,6),(14,7),(14,8),(13,8),
    (12,8),(11,8),(10,8),(9,8),(8,9),
    (8,10),(8,11),(8,12),(8,13),(8,14),
    (7,14),(6,14)
]

SAFE_CELLS = [0, 8, 13, 21, 26, 34, 39, 47]

HOME_LANES = {
    "red": [(7, 13), (7, 12), (7, 11), (7, 10), (7, 9), (7, 8)],
    "green": [(1, 7), (2, 7), (3, 7), (4, 7), (5, 7), (6, 7)],
    "yellow": [(7, 1), (7, 2), (7, 3), (7, 4), (7, 5), (7, 6)],
    "blue": [(13, 7), (12, 7), (11, 7), (10, 7), (9, 7), (8, 7)]
}


class Board:

    def __init__(self, surface, game):
        self.surface = surface
        self.game = game
        screen_width, screen_height = surface.get_size()
        self.size = min(screen_width - 40, screen_height - 220)
        self.cell = self.size // 15
        self.rect = pygame.Rect(
            (screen_width - self.size) // 2,
            90,
            self.size,
            self.size
        )
        self.draw_board()

    def draw_board(self):
        x_offset, y_offset = self.rect.topleft

        for row in range(15):
            for col in range(15):
                x1 = x_offset + col * self.cell
                y1 = y_offset + row * self.cell
                color = (255, 255, 255)
                if row < 6 and col < 6:
                    color = (255, 179, 179)
                elif row < 6 and col > 8:
                    color = (179, 255, 179)
                elif row > 8 and col < 6:
                    color = (255, 255, 179)
                elif row > 8 and col > 8:
                    color = (179, 209, 255)
                pygame.draw.rect(
                    self.surface,
                    color,
                    (x1, y1, self.cell, self.cell)
                )
                pygame.draw.rect(
                    self.surface,
                    (85, 85, 85),
                    (x1, y1, self.cell, self.cell),
                    1
                )

        for i, (x, y) in enumerate(PATH):

            x1 = x_offset + x * self.cell
            y1 = y_offset + y * self.cell
            fill = (238, 238, 238)
            if i in SAFE_CELLS:
                fill = (153, 255, 153)
            pygame.draw.rect(
                self.surface,
                fill,
                (x1, y1, self.cell, self.cell)
            )
            pygame.draw.rect(
                self.surface,
                (68, 68, 68),
                (x1, y1, self.cell, self.cell),
                2
            )

        lane_colors = {
            "red": (255, 179, 179),
            "green": (179, 255, 179),
            "yellow": (255, 255, 179),
            "blue": (179, 209, 255)
        }
        for color, lane in HOME_LANES.items():
            for x, y in lane:
                x1 = x_offset + x * self.cell
                y1 = y_offset + y * self.cell
                pygame.draw.rect(
                    self.surface,
                    lane_colors[color],
                    (x1, y1, self.cell, self.cell)
                )
                pygame.draw.rect(
                    self.surface,
                    (68, 68, 68),
                    (x1, y1, self.cell, self.cell),
                    2
                )

        self.draw_center()
        self.draw_tokens()

    def draw_center(self):

        c = self.cell
        x, y = self.rect.topleft
        pygame.draw.polygon(
            self.surface,
            (255, 215, 0),
            [(x + 7*c, y + 6*c), (x + 9*c, y + 7*c),
             (x + 7*c, y + 9*c), (x + 6*c, y + 7*c)]
        )
        pygame.draw.polygon(
            self.surface,
            (0, 0, 0),
            [(x + 7*c, y + 6*c), (x + 9*c, y + 7*c),
             (x + 7*c, y + 9*c), (x + 6*c, y + 7*c)],
            3
        )
        font = pygame.font.SysFont("Arial", max(12, int(c * 0.55)), bold=True)
        label = font.render("HOME", True, (0, 0, 0))
        label_rect = label.get_rect(
            center=(x + 7*c + c // 2, y + 7*c + c // 2)
        )
        self.surface.blit(label, label_rect)

    def home_position(self, color, token_index):
        return HOME_POSITIONS[color][token_index]

    def token_position(self, color, token):
        if token.position == -1:
            return None
        if token.position >= 52:
            if token.position == 57:
                return (7, 7)
            lane_index = token.position - 52
            return HOME_LANES[color][lane_index]
        index = (
            self.game.start_index[color]
            + token.position
        ) % len(PATH)
        return PATH[index]

    def draw_tokens(self):

        for color, player in self.game.players.items():

            for i, token in enumerate(player["tokens"]):

                pos = token.position

                if pos == -1:
                    x, y = self.home_position(color, i)
                elif pos >= 57:
                    x, y = (7, 7)
                else:
                    x, y = self.token_position(color, token)

                x1 = self.rect.left + x*self.cell + 10
                y1 = self.rect.top + y*self.cell + 10
                x2 = x1 + self.cell - 20
                y2 = y1 + self.cell - 20
                active = (
                    color ==
                    self.game.player_order[
                        self.game.current_player
                    ]
                )
                token_color = {
                    "red": (220, 40, 40),
                    "green": (40, 180, 40),
                    "yellow": (220, 180, 20),
                    "blue": (40, 100, 220)
                }[color]
                pygame.draw.ellipse(
                    self.surface,
                    token_color,
                    (x1, y1, x2-x1, y2-y1)
                )
                pygame.draw.ellipse(
                    self.surface,
                    (255, 215, 0) if active else (0, 0, 0),
                    (x1, y1, x2-x1, y2-y1),
                    5 if active else 2
                )
                font = pygame.font.SysFont("Arial", 12, bold=True)
                text = font.render(str(i+1), True, (255, 255, 255))
                self.surface.blit(
                    text,
                    text.get_rect(center=((x1+x2)//2, (y1+y2)//2))
                )