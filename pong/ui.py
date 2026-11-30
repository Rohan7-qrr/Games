import pygame

from config import BLACK, HEIGHT, WHITE, WIDTH


class GameUI:
    def __init__(self):
        self.game_surface = pygame.Surface((WIDTH, HEIGHT))
        self.background = self._create_background()

        self.score_font = pygame.font.SysFont("Arial", 50)
        self.start_title_font = pygame.font.SysFont("Arial", 72, bold=True)
        self.start_prompt_font = pygame.font.SysFont("Arial", 30)
        self.winner_font = pygame.font.SysFont("Arial", 58, bold=True)
        self.winner_score_font = pygame.font.SysFont("Arial", 36)
        self.menu_button_font = pygame.font.SysFont("Arial", 34, bold=True)
        self.volume_font = pygame.font.SysFont("Arial", 24)
        self.help_font = pygame.font.SysFont("Arial", 22)
        self.difficulty_font = pygame.font.SysFont("Arial", 20, bold=True)

        self.volume_minus_rect = pygame.Rect(WIDTH // 2 - 145, HEIGHT // 2 + 112, 42, 42)
        self.volume_plus_rect = pygame.Rect(WIDTH // 2 + 103, HEIGHT // 2 + 112, 42, 42)
        self.difficulty_button_rects = {
            difficulty: pygame.Rect(WIDTH // 2 - 165 + index * 115, HEIGHT // 2 + 29, 105, 42)
            for index, difficulty in enumerate(("easy", "normal", "hard"))
        }
        self.play_button_rect = pygame.Rect(WIDTH // 2 - 145, HEIGHT // 2 + 45, 290, 58)
        self.settings_button_rect = pygame.Rect(WIDTH // 2 - 145, HEIGHT // 2 + 118, 290, 54)
        self.back_button_rect = pygame.Rect(WIDTH // 2 - 100, HEIGHT - 78, 200, 50)
        self.computer_button_rect = pygame.Rect(WIDTH // 2 - 210, HEIGHT // 2 + 45, 190, 58)
        self.multiplayer_button_rect = pygame.Rect(WIDTH // 2 + 20, HEIGHT // 2 + 45, 190, 58)

    def _create_background(self):
        background = pygame.Surface((WIDTH, HEIGHT))

        for y in range(HEIGHT):
            blend = y / HEIGHT
            color = (
                int(7 + 8 * blend),
                int(16 + 12 * blend),
                int(38 + 22 * blend),
            )
            pygame.draw.line(background, color, (0, y), (WIDTH, y))

        for x in range(0, WIDTH, 45):
            pygame.draw.line(background, (14, 34, 66), (x, 0), (x, HEIGHT), 1)
        for y in range(0, HEIGHT, 45):
            pygame.draw.line(background, (14, 34, 66), (0, y), (WIDTH, y), 1)

        glow = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        for radius in range(180, 0, -12):
            alpha = max(1, int(18 * (1 - radius / 180)))
            pygame.draw.circle(
                glow,
                (30, 130, 220, alpha),
                (WIDTH // 2, HEIGHT // 2),
                radius,
            )
        background.blit(glow, (0, 0))
        return background

    def menu_position(self, position, screen):
        screen_width, screen_height = screen.get_size()
        scale = min(screen_width / WIDTH, screen_height / HEIGHT)
        if scale <= 0:
            return None

        scaled_size = (int(WIDTH * scale), int(HEIGHT * scale))
        offset_x = (screen_width - scaled_size[0]) // 2
        offset_y = (screen_height - scaled_size[1]) // 2
        return (
            int((position[0] - offset_x) / scale),
            int((position[1] - offset_y) / scale),
        )

    def draw_menu(self, menu_state, master_volume, difficulty="normal"):
        title = "Settings" if menu_state == "settings" else "PONG"
        prompt = "Adjust sound and view controls" if menu_state == "settings" else (
            "Choose a game mode" if menu_state == "mode_select" else "Ready to play?"
        )
        title_text = self.start_title_font.render(title, True, WHITE)
        prompt_text = self.start_prompt_font.render(prompt, True, WHITE)
        title_y = HEIGHT // 2 - (120 if menu_state == "settings" else 90)
        prompt_y = HEIGHT // 2 - (35 if menu_state == "settings" else 8)
        self.game_surface.blit(
            title_text, (WIDTH // 2 - title_text.get_width() // 2, title_y)
        )
        self.game_surface.blit(
            prompt_text, (WIDTH // 2 - prompt_text.get_width() // 2, prompt_y)
        )

        if menu_state == "start":
            self._draw_button(self.play_button_rect, "Play Game")
            self._draw_button(self.settings_button_rect, "Settings")
        elif menu_state == "mode_select":
            pygame.draw.rect(self.game_surface, WHITE, self.computer_button_rect, border_radius=8)
            pygame.draw.rect(self.game_surface, WHITE, self.multiplayer_button_rect, border_radius=8)
            self._draw_button_text(self.computer_button_rect, "1  Computer")
            self._draw_button_text(self.multiplayer_button_rect, "2  Multiplayer")
        else:
            difficulty_label = self.volume_font.render("Difficulty", True, WHITE)
            self.game_surface.blit(
                difficulty_label,
                (WIDTH // 2 - difficulty_label.get_width() // 2, HEIGHT // 2),
            )
            for option, rect in self.difficulty_button_rects.items():
                color = (76, 190, 230) if option == difficulty else WHITE
                pygame.draw.rect(self.game_surface, color, rect, border_radius=8)
                self._draw_button_text(rect, option.title(), self.difficulty_font)

            volume_row_y = HEIGHT // 2 + 95
            self.volume_minus_rect.center = (WIDTH // 2 - 95, volume_row_y)
            self.volume_plus_rect.center = (WIDTH // 2 + 95, volume_row_y)
            volume_text = self.volume_font.render(
                f"Sound {round(master_volume * 100)}%", True, WHITE
            )
            pygame.draw.rect(self.game_surface, WHITE, self.volume_minus_rect, border_radius=8)
            pygame.draw.rect(self.game_surface, WHITE, self.volume_plus_rect, border_radius=8)
            self._draw_button_text(self.volume_minus_rect, "-", self.menu_button_font)
            self._draw_button_text(self.volume_plus_rect, "+", self.menu_button_font)
            self.game_surface.blit(
                volume_text,
                (WIDTH // 2 - volume_text.get_width() // 2,
                 volume_row_y - volume_text.get_height() // 2),
            )

            help_lines = (
                "Computer: use Up / Down to move your paddle",
                "Multiplayer: W / S for left, Up / Down for right",
                "First player to 5 points wins",
            )
            for index, line in enumerate(help_lines):
                help_text = self.help_font.render(line, True, WHITE)
                self.game_surface.blit(
                    help_text,
                    (WIDTH // 2 - help_text.get_width() // 2,
                     HEIGHT // 2 + 120 + index * 23),
                )
            self._draw_button(self.back_button_rect, "Back")

    def _draw_button(self, rect, label):
        pygame.draw.rect(self.game_surface, WHITE, rect, border_radius=8)
        self._draw_button_text(rect, label)

    def _draw_button_text(self, rect, label, font=None):
        font = font or self.start_prompt_font
        text = font.render(label, True, BLACK)
        self.game_surface.blit(
            text,
            (rect.centerx - text.get_width() // 2,
             rect.centery - text.get_height() // 2),
        )

    def draw_game(self, game):
        pygame.draw.line(
            self.game_surface, WHITE, (WIDTH // 2, 0), (WIDTH // 2, HEIGHT), 3
        )
        pygame.draw.rect(self.game_surface, WHITE, game.left_paddle, border_radius=10)
        pygame.draw.rect(self.game_surface, WHITE, game.right_paddle, border_radius=10)
        pygame.draw.ellipse(self.game_surface, WHITE, game.ball)

        left_text = self.score_font.render(str(game.left_score), True, WHITE)
        right_text = self.score_font.render(str(game.right_score), True, WHITE)
        self.game_surface.blit(left_text, (WIDTH // 4, 30))
        self.game_surface.blit(right_text, (WIDTH * 3 // 4, 30))

    def draw_winner(self, game):
        winner_text = self.winner_font.render(game.winner, True, WHITE)
        final_score = self.winner_score_font.render(
            f"{game.left_score} - {game.right_score}", True, WHITE
        )
        self.game_surface.blit(
            winner_text,
            (WIDTH // 2 - winner_text.get_width() // 2, HEIGHT // 2 - 70),
        )
        self.game_surface.blit(
            final_score,
            (WIDTH // 2 - final_score.get_width() // 2, HEIGHT // 2 + 20),
        )

    def present(self, screen):
        screen_width, screen_height = screen.get_size()
        scale = min(screen_width / WIDTH, screen_height / HEIGHT)
        scaled_size = (int(WIDTH * scale), int(HEIGHT * scale))
        scaled_surface = pygame.transform.smoothscale(self.game_surface, scaled_size)
        screen.fill(BLACK)
        screen.blit(
            scaled_surface,
            ((screen_width - scaled_size[0]) // 2,
             (screen_height - scaled_size[1]) // 2),
        )
        pygame.display.flip()