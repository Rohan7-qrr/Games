import pygame

from settings import CYAN, GOLD, HEIGHT, RED, WHITE, WIDTH


class GameRenderer:
    def __init__(self, screen):
        self.screen = screen
        self.display_surface = screen
        self.viewport_rect = pygame.Rect(0, 0, WIDTH, HEIGHT)
        self.game_background = self._create_game_background()
        self.font = pygame.font.SysFont("Arial", 40, bold=True)
        self.game_over_font = pygame.font.SysFont("Arial", 50, bold=True)
        self.title_font = pygame.font.SysFont("Arial", 64, bold=True)
        self.subtitle_font = pygame.font.SysFont("Arial", 18, bold=True)
        self.body_font = pygame.font.SysFont("Arial", 20)
        self.label_font = pygame.font.SysFont("Arial", 14, bold=True)
        self.start_button_rect = pygame.Rect(
            WIDTH // 2 - 130, HEIGHT // 2 + 80, 260, 66
        )
        self.settings_button_rect = pygame.Rect(WIDTH - 160, 90, 96, 40)
        self.settings_panel_rect = pygame.Rect(WIDTH // 2 - 145, HEIGHT // 2 - 90, 290, 220)
        self.sound_toggle_rect = pygame.Rect(0, 0, 110, 28)
        self.sound_volume_rect = pygame.Rect(0, 0, 115, 12)
        self.help_button_rect = pygame.Rect(0, 0, 100, 28)

    def set_display_surface(self, display_surface):
        self.display_surface = display_surface
        display_width, display_height = display_surface.get_size()
        scale = min(display_width / WIDTH, display_height / HEIGHT)
        viewport_width = round(WIDTH * scale)
        viewport_height = round(HEIGHT * scale)
        self.viewport_rect = pygame.Rect(
            (display_width - viewport_width) // 2,
            (display_height - viewport_height) // 2,
            viewport_width,
            viewport_height,
        )

    def to_game_coordinates(self, display_pos):
        if not self.viewport_rect.collidepoint(display_pos):
            return None

        x = (display_pos[0] - self.viewport_rect.left) * WIDTH
        y = (display_pos[1] - self.viewport_rect.top) * HEIGHT
        return (
            x // self.viewport_rect.width,
            y // self.viewport_rect.height,
        )

    def _present(self):
        self.display_surface.fill((0, 0, 0))
        if self.viewport_rect.size == self.screen.get_size():
            scaled_screen = self.screen
        else:
            scaled_screen = pygame.transform.smoothscale(
                self.screen, self.viewport_rect.size
            )
        self.display_surface.blit(scaled_screen, self.viewport_rect.topleft)
        pygame.display.flip()

    @staticmethod
    def _create_game_background():
        background = pygame.Surface((WIDTH, HEIGHT))
        top_color = (8, 15, 29)
        bottom_color = (17, 30, 49)

        for y in range(HEIGHT):
            ratio = y / (HEIGHT - 1)
            color = tuple(
                int(top + (bottom - top) * ratio)
                for top, bottom in zip(top_color, bottom_color)
            )
            pygame.draw.line(background, color, (0, y), (WIDTH, y))

        grid_color = (22, 38, 58)
        for x in range(25, WIDTH, 50):
            pygame.draw.line(background, grid_color, (x, 0), (x, HEIGHT), 1)
        for y in range(25, HEIGHT, 50):
            pygame.draw.line(background, grid_color, (0, y), (WIDTH, y), 1)

        pygame.draw.rect(
            background,
            (34, 57, 78),
            (18, 18, WIDTH - 36, HEIGHT - 36),
            width=1,
            border_radius=12,
        )
        return background

    def draw_menu(
        self,
        mouse_pos,
        sound_enabled=True,
        music_volume=0.7,
        settings_open=False,
        help_open=False,
        high_score=0,
    ):
        background = (8, 13, 25)
        panel = (15, 23, 39)
        muted = (139, 158, 180)
        accent = (0, 226, 220)

        self.screen.fill(background)
        for x in range(20, WIDTH, 40):
            pygame.draw.line(self.screen, (18, 28, 45), (x, 0), (x, HEIGHT))
        for y in range(20, HEIGHT, 40):
            pygame.draw.line(self.screen, (18, 28, 45), (0, y), (WIDTH, y))

        pygame.draw.rect(
            self.screen, panel, (55, 48, WIDTH - 110, HEIGHT - 96), border_radius=24
        )
        pygame.draw.rect(
            self.screen,
            (34, 52, 72),
            (55, 48, WIDTH - 110, HEIGHT - 96),
            width=1,
            border_radius=24,
        )

        settings_hovered = self.settings_button_rect.collidepoint(mouse_pos)
        settings_color = (31, 45, 63) if settings_hovered else (18, 27, 43)
        pygame.draw.rect(
            self.screen,
            settings_color,
            self.settings_button_rect,
            border_radius=14,
        )
        pygame.draw.rect(
            self.screen,
            accent,
            self.settings_button_rect,
            width=1,
            border_radius=14,
        )
        settings_label = self.label_font.render("SETTINGS", True, WHITE)
        self.screen.blit(
            settings_label,
            (
                self.settings_button_rect.centerx - settings_label.get_width() // 2,
                self.settings_button_rect.centery - settings_label.get_height() // 2,
            ),
        )

        badge = self.label_font.render("ARCADE / 01", True, accent)
        self.screen.blit(badge, (WIDTH // 2 - badge.get_width() // 2, 100))

        title_top = self.title_font.render("DODGE THE", True, WHITE)
        title_bottom = self.title_font.render("BLOCKS", True, accent)
        self.screen.blit(
            title_top, (WIDTH // 2 - title_top.get_width() // 2, 145)
        )
        self.screen.blit(
            title_bottom,
            (WIDTH // 2 - title_bottom.get_width() // 2, 208),
        )

        subtitle = self.subtitle_font.render(
            "STAY SHARP. KEEP MOVING.", True, muted
        )
        self.screen.blit(
            subtitle, (WIDTH // 2 - subtitle.get_width() // 2, 293)
        )

        score_badge = self.subtitle_font.render(f"BEST: {high_score}", True, GOLD)
        self.screen.blit(score_badge, (WIDTH // 2 - score_badge.get_width() // 2, 330))

        for x, y, size, color in (
            (125, 188, 24, RED),
            (535, 165, 18, (255, 111, 111)),
            (565, 330, 14, RED),
        ):
            pygame.draw.rect(self.screen, color, (x, y, size, size), border_radius=4)
        pygame.draw.rect(
            self.screen, CYAN, (WIDTH // 2 - 26, 336, 52, 18), border_radius=5
        )

        button_hovered = self.start_button_rect.collidepoint(mouse_pos)
        button_color = (0, 196, 194) if button_hovered else (0, 153, 157)
        pygame.draw.rect(
            self.screen,
            button_color,
            self.start_button_rect,
            border_radius=14,
        )
        button_label = self.subtitle_font.render("START GAME", True, WHITE)
        self.screen.blit(
            button_label,
            (
                self.start_button_rect.centerx - button_label.get_width() // 2,
                self.start_button_rect.centery - button_label.get_height() // 2,
            ),
        )

        if settings_open:
            overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            overlay.fill((8, 13, 25, 150))
            self.screen.blit(overlay, (0, 0))

            pygame.draw.rect(
                self.screen,
                (15, 23, 39),
                self.settings_panel_rect,
                border_radius=18,
            )
            pygame.draw.rect(
                self.screen,
                (0, 226, 220),
                self.settings_panel_rect,
                width=1,
                border_radius=18,
            )

            panel_title = self.subtitle_font.render("SETTINGS", True, WHITE)
            self.screen.blit(
                panel_title,
                (
                    self.settings_panel_rect.centerx - panel_title.get_width() // 2,
                    self.settings_panel_rect.top + 24,
                ),
            )

            sound_label = self.body_font.render("MUSIC", True, WHITE)
            self.screen.blit(
                sound_label,
                (
                    self.settings_panel_rect.left + 24,
                    self.settings_panel_rect.top + 84,
                ),
            )

            self.sound_toggle_rect = pygame.Rect(
                self.settings_panel_rect.left + 180,
                self.settings_panel_rect.top + 84,
                110,
                28,
            )

            toggle_color = (0, 226, 220) if sound_enabled else (139, 158, 180)
            pygame.draw.rect(
                self.screen,
                toggle_color,
                self.sound_toggle_rect,
                border_radius=14,
            )
            knob_x = (
                self.sound_toggle_rect.right - 18
                if sound_enabled
                else self.sound_toggle_rect.left + 18
            )
            pygame.draw.circle(
                self.screen,
                WHITE,
                (knob_x, self.sound_toggle_rect.centery),
                10,
            )

            toggle_label = self.label_font.render(
                "ON" if sound_enabled else "OFF",
                True,
                WHITE,
            )
            self.screen.blit(
                toggle_label,
                (
                    self.sound_toggle_rect.centerx - toggle_label.get_width() // 2,
                    self.sound_toggle_rect.centery - toggle_label.get_height() // 2,
                ),
            )

            self.sound_volume_rect = pygame.Rect(
                self.settings_panel_rect.left + 180,
                self.settings_panel_rect.top + 128,
                110,
                12,
            )
            pygame.draw.rect(
                self.screen,
                (34, 52, 72),
                self.sound_volume_rect,
                border_radius=6,
            )
            fill_width = int(self.sound_volume_rect.width * music_volume)
            pygame.draw.rect(
                self.screen,
                (0, 226, 220),
                (
                    self.sound_volume_rect.left,
                    self.sound_volume_rect.top,
                    fill_width,
                    self.sound_volume_rect.height,
                ),
                border_radius=6,
            )
            pygame.draw.circle(
                self.screen,
                WHITE,
                (
                    self.sound_volume_rect.left + fill_width,
                    self.sound_volume_rect.centery,
                ),
                7,
            )
            percentage = int(round(music_volume * 100))
            volume_label = self.label_font.render(f"{percentage}%", True, WHITE)
            self.screen.blit(
                volume_label,
                (
                    self.sound_volume_rect.right + 12,
                    self.sound_volume_rect.centery - volume_label.get_height() // 2,
                ),
            )

            help_label = self.body_font.render("HELP", True, WHITE)
            self.screen.blit(
                help_label,
                (
                    self.settings_panel_rect.left + 24,
                    self.settings_panel_rect.top + 172,
                ),
            )

            self.help_button_rect = pygame.Rect(
                self.settings_panel_rect.left + 180,
                self.settings_panel_rect.top + 172,
                78,
                28,
            )
            help_button_color = (0, 226, 220) if not help_open else (31, 45, 63)
            pygame.draw.rect(
                self.screen,
                help_button_color,
                self.help_button_rect,
                border_radius=14,
            )
            help_text = self.label_font.render("VIEW", True, WHITE)
            self.screen.blit(
                help_text,
                (
                    self.help_button_rect.centerx - help_text.get_width() // 2,
                    self.help_button_rect.centery - help_text.get_height() // 2,
                ),
            )

            if help_open:
                help_panel = pygame.Rect(
                    self.settings_panel_rect.left + 24,
                    self.settings_panel_rect.top + 172,
                    self.settings_panel_rect.width - 48,
                    28,
                )
                pygame.draw.rect(
                    self.screen,
                    (34, 52, 72),
                    help_panel,
                    border_radius=10,
                )
                help_instructions = self.label_font.render(
                    "MOVE: LEFT/RIGHT ARROWS  •  SURVIVE",
                    True,
                    WHITE,
                )
                self.screen.blit(
                    help_instructions,
                    (
                        help_panel.centerx - help_instructions.get_width() // 2,
                        help_panel.centery - help_instructions.get_height() // 2,
                    ),
                )

        self._present()

    def draw(self, player, blocks, score, game_over, high_score=0, game_speed=1.0):
        self.screen.blit(self.game_background, (0, 0))
        pygame.draw.rect(self.screen, CYAN, player.rect)

        for block in blocks:
            color = RED
            if getattr(block, "variant", "standard") == "fast":
                color = (255, 120, 120)
            elif getattr(block, "variant", "standard") == "wide":
                color = (255, 80, 80)
            pygame.draw.rect(self.screen, color, block.rect)

        score_surface = self.font.render(f"Score: {score}", True, WHITE)
        self.screen.blit(score_surface, (20, 15))

        speed_surface = self.font.render(f"Speed x{game_speed:.1f}", True, GOLD)
        self.screen.blit(speed_surface, (20, 60))

        high_score_surface = self.font.render(f"Best: {high_score}", True, WHITE)
        self.screen.blit(high_score_surface, (WIDTH - high_score_surface.get_width() - 20, 15))

        if game_over:
            game_over_surface = self.game_over_font.render(
                "GAME OVER", True, WHITE
            )
            score_surface = self.font.render(f"Score: {score}", True, WHITE)
            best_surface = self.font.render(f"Best: {high_score}", True, GOLD)

            self.screen.blit(
                game_over_surface,
                (
                    WIDTH // 2 - game_over_surface.get_width() // 2,
                    HEIGHT // 2 - 80,
                ),
            )
            self.screen.blit(
                score_surface,
                (
                    WIDTH // 2 - score_surface.get_width() // 2,
                    HEIGHT // 2 + 0,
                ),
            )
            self.screen.blit(
                best_surface,
                (
                    WIDTH // 2 - best_surface.get_width() // 2,
                    HEIGHT // 2 + 52,
                ),
            )
            prompt = self.subtitle_font.render("PRESS ENTER / SPACE TO RESTART", True, WHITE)
            self.screen.blit(
                prompt,
                (
                    WIDTH // 2 - prompt.get_width() // 2,
                    HEIGHT // 2 + 96,
                ),
            )

        self._present()
