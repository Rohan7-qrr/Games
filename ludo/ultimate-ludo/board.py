import math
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
        self.size = max(15, min(screen_width - 40, screen_height - 220))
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
        font = pygame.font.SysFont("Arial", max(6, int(c * 0.55)), bold=True)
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
        mouse_position = pygame.mouse.get_pos()
        current_player = self.game.player_order[self.game.current_player]
        playable = set(
            self.game.get_playable_tokens(current_player)
        ) if getattr(self.game, "_dice_pending", False) else set()

        groups = {}
        for color, player in self.game.players.items():
            for i, token in enumerate(player["tokens"]):
                pos = token.position
                if pos == -1:
                    x, y = self.home_position(color, i)
                elif pos >= 57:
                    x, y = (7, 7)
                else:
                    x, y = self.token_position(color, token)
                groups.setdefault((x, y), []).append((color, i, token))

        self.token_screen_positions = {}
        for (grid_x, grid_y), tokens in groups.items():
            count = len(tokens)
            columns = 2 if count <= 4 else 4
            rows = 2 if count <= 4 else 4
            for index, (color, token_index, token) in enumerate(tokens):
                column = index % columns
                row = index // columns
                horizontal = (
                    (column - (columns - 1) / 2)
                    * self.cell
                    * (0.18 if columns == 2 else 0.19)
                )
                vertical = (
                    (row - (rows - 1) / 2)
                    * self.cell
                    * (0.18 if rows == 2 else 0.19)
                )
                center_x = (
                    self.rect.left
                    + grid_x * self.cell
                    + self.cell // 2
                    + horizontal
                )
                center_y = (
                    self.rect.top
                    + grid_y * self.cell
                    + self.cell // 2
                    + vertical
                )

                selectable = token in playable
                distance = (
                    (mouse_position[0] - center_x) ** 2
                    + (mouse_position[1] - center_y) ** 2
                ) ** 0.5
                hovered = selectable and distance <= max(
                    8,
                    self.cell * 0.42,
                )
                token_color = {
                    "red": (220, 40, 40),
                    "green": (40, 180, 40),
                    "yellow": (220, 180, 20),
                    "blue": (40, 100, 220)
                }[color]
                self.token_screen_positions[token] = (
                    center_x,
                    center_y,
                )
                self.draw_pawn(
                    center_x,
                    center_y,
                    token_color,
                    selectable,
                    hovered,
                )

    def token_at_point(self, pos):
        closest_token = None
        closest_distance = max(8, self.cell * 0.42)
        for token, (center_x, center_y) in getattr(
            self,
            "token_screen_positions",
            {},
        ).items():
            distance = (
                (pos[0] - center_x) ** 2
                + (pos[1] - center_y) ** 2
            ) ** 0.5
            if distance <= closest_distance:
                closest_token = token
                closest_distance = distance
        return closest_token

    def draw_pawn(
        self,
        center_x,
        center_y,
        token_color,
        selectable=False,
        hovered=False,
    ):
        c = self.cell
        size = max(6, int(c * 0.72))
        scale = size / 36

        if selectable:
            pulse = (
                math.sin(pygame.time.get_ticks() * 0.008) + 1
            ) * 0.5
            glow_scale = 1 + pulse * 0.12
            glow_rect = pygame.Rect(
                center_x - int(20 * scale * glow_scale),
                center_y - int(21 * scale * glow_scale),
                int(40 * scale * glow_scale),
                int(42 * scale * glow_scale)
            )
            pygame.draw.ellipse(
                self.surface,
                (255, 230, 90) if hovered else (255, 215, 0),
                glow_rect,
                max(2, int(4 * scale))
            )

        shadow_y = center_y + int(10 * scale)
        pygame.draw.ellipse(
            self.surface,
            (55, 55, 55),
            (center_x - int(15 * scale),
             shadow_y - int(5 * scale),
             int(30 * scale),
             int(10 * scale))
        )

        stem_width = int(14 * scale)
        stem_height = int(16 * scale)
        stem_rect = pygame.Rect(
            center_x - stem_width // 2,
            center_y - int(2 * scale),
            stem_width,
            stem_height
        )
        pygame.draw.rect(
            self.surface,
            token_color,
            stem_rect,
            border_radius=max(3, int(5 * scale))
        )
        pygame.draw.rect(
            self.surface,
            (20, 20, 20),
            stem_rect,
            max(1, int(2 * scale)),
            border_radius=max(3, int(5 * scale))
        )

        base_rect = pygame.Rect(
            center_x - int(17 * scale),
            center_y + int(5 * scale),
            int(34 * scale),
            int(16 * scale)
        )
        pygame.draw.ellipse(self.surface, (20, 20, 20), base_rect)
        pygame.draw.ellipse(
            self.surface,
            token_color,
            base_rect.inflate(-max(2, int(4 * scale)), -max(2, int(4 * scale)))
        )

        head_radius = int(10 * scale)
        head_rect = pygame.Rect(
            center_x - head_radius,
            center_y - int(15 * scale),
            head_radius * 2,
            head_radius * 2
        )
        pygame.draw.ellipse(self.surface, (20, 20, 20), head_rect)
        pygame.draw.ellipse(
            self.surface,
            token_color,
            head_rect.inflate(-max(2, int(4 * scale)), -max(2, int(4 * scale)))
        )
        pygame.draw.ellipse(
            self.surface,
            (255, 255, 255),
            (center_x - int(5 * scale),
             center_y - int(12 * scale),
             int(5 * scale),
             int(4 * scale))
        )