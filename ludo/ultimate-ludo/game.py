import pygame
import random

from board import Board, SAFE_CELLS
from dice import Dice
from dice_sound import DiceSound
from token import Token


class Game:

    def __init__(
        self,
        fullscreen=False,
        player_count=4,
        human_players=4,
        difficulty="medium",
        music_enabled=True,
        sfx_enabled=True,
        master_volume=0.35,
    ):
        pygame.init()

        self.window_size = (960, 900)
        info = pygame.display.Info()
        if fullscreen:
            self.screen = pygame.display.set_mode(
                (info.current_w, info.current_h),
                pygame.FULLSCREEN
            )
            self.fullscreen = True
        else:
            self.screen = pygame.display.set_mode(
                self.window_size,
                pygame.RESIZABLE
            )
            self.fullscreen = False

        pygame.display.set_caption("Ultimate Ludo")
        self.clock = pygame.time.Clock()
        self.running = True
        self.difficulty = difficulty
        self.human_players = min(human_players, player_count)
        self.music_enabled = music_enabled
        self.sfx_enabled = sfx_enabled
        self.master_volume = master_volume

        all_players = ["red", "green", "yellow", "blue"]
        if player_count == 2:
            self.player_order = ["red", "yellow"]
        elif player_count == 3:
            self.player_order = all_players[:3]
        else:
            self.player_order = all_players
        self.human_colors = set(
            self.player_order[:self.human_players]
        )
        self.current_player = 0
        self.dice_value = 0
        self._dice_pending = False
        self._dice_rolling = False
        self._delayed_action = None
        self._delayed_action_at = 0
        self._move_animation_token = None
        self._move_animation_destination = None
        self._move_animation_next_at = 0
        self._move_animation_player = None
        self._move_animation_delay = 120
        self._ai_roll_at = 0
        self._ai_move_at = 0
        self.winner = None
        self._return_action = None
        self.rematch_button = pygame.Rect(0, 0, 220, 56)
        self.menu_button = pygame.Rect(0, 0, 220, 56)
        self.paused = False
        self.pause_started_at = 0
        self.pause_resume_button = pygame.Rect(0, 0, 220, 56)
        self.pause_restart_button = pygame.Rect(0, 0, 220, 56)
        self.pause_sound_button = pygame.Rect(0, 0, 220, 56)
        self.pause_menu_button = pygame.Rect(0, 0, 220, 56)

        self.start_index = {
            "red": 0,
            "green": 13,
            "yellow": 26,
            "blue": 39
        }
        self.players = {}
        self.create_players()

        self.status = "ULTIMATE LUDO"
        self.board = Board(self.screen, self)
        self.dice = Dice(size=110, speed=60)
        self.dice_sound = DiceSound(
            enabled=sfx_enabled,
            volume=master_volume,
        )
        if music_enabled:
            from pathlib import Path
            music_path = (
                Path(__file__).resolve().parent
                / "assets"
                / "background_music.wav"
            )
            if music_path.exists():
                try:
                    pygame.mixer.music.load(str(music_path))
                    pygame.mixer.music.set_volume(master_volume)
                    pygame.mixer.music.play(loops=-1)
                except pygame.error:
                    pass
        self.roll_button = pygame.Rect(0, 0, 180, 54)

    def create_players(self):
        for color in self.player_order:
            self.players[color] = {
                "tokens": [Token(), Token(), Token(), Token()],
                "kills": 0,
                "finished": 0,
                "consecutive_sixes": 0
            }

    def run(self):
        while self.running:
            self.handle_events()
            self.update()
            self.draw()
            self.clock.tick(60)
        pygame.mixer.music.stop()
        pygame.quit()
        return self._return_action

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            elif self.paused:
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        self.toggle_pause()
                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    if self.pause_resume_button.collidepoint(event.pos):
                        self.toggle_pause()
                    elif self.pause_restart_button.collidepoint(event.pos):
                        self.rematch()
                    elif self.pause_sound_button.collidepoint(event.pos):
                        self.toggle_sound()
                    elif self.pause_menu_button.collidepoint(event.pos):
                        self._return_action = "menu"
                        self.running = False
            elif self.winner is not None:
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        self._return_action = "menu"
                        self.running = False
                    elif event.key == pygame.K_r:
                        self.rematch()
                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    if self.rematch_button.collidepoint(event.pos):
                        self.rematch()
                    elif self.menu_button.collidepoint(event.pos):
                        self._return_action = "menu"
                        self.running = False
            elif event.type == pygame.VIDEORESIZE and not self.fullscreen:
                self.window_size = event.size
                self.screen = pygame.display.set_mode(
                    self.window_size,
                    pygame.RESIZABLE
                )
                self.board = Board(self.screen, self)
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self.toggle_pause()
                elif event.key == pygame.K_F11:
                    self.toggle_fullscreen()
                elif pygame.K_1 <= event.key <= pygame.K_4:
                    self.select_token_by_number(event.key - pygame.K_1)
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if self.roll_button.collidepoint(event.pos):
                    self.roll_dice()
                else:
                    self.on_board_click(event.pos)

    def toggle_fullscreen(self):
        self.fullscreen = not self.fullscreen
        if self.fullscreen:
            info = pygame.display.Info()
            self.screen = pygame.display.set_mode(
                (info.current_w, info.current_h),
                pygame.FULLSCREEN
            )
        else:
            self.screen = pygame.display.set_mode(
                self.window_size,
                pygame.RESIZABLE
            )
        self.board = Board(self.screen, self)

    def update(self):
        if self.paused:
            return
        self.dice.update()

        current_player = self.player_order[self.current_player]
        if (
            self.winner is None
            and current_player not in self.human_colors
        ):
            now = pygame.time.get_ticks()
            if (
                not self._dice_pending
                and not self._dice_rolling
                and self._move_animation_token is None
                and self._delayed_action is None
                and not self._roll_disabled
            ):
                if self._ai_roll_at == 0:
                    self._ai_roll_at = now + 700
                elif now >= self._ai_roll_at:
                    self._ai_roll_at = 0
                    self.roll_dice()

            if self._dice_pending:
                if self._ai_move_at == 0:
                    self._ai_move_at = now + 650
                elif now >= self._ai_move_at:
                    self._ai_move_at = 0
                    token = self.choose_ai_token(current_player)
                    if token is not None:
                        self.move_token(token)

        if (
            self._move_animation_token is not None
            and pygame.time.get_ticks() >= self._move_animation_next_at
        ):
            token = self._move_animation_token
            destination = self._move_animation_destination
            token.position += 1
            self._move_animation_next_at = (
                pygame.time.get_ticks() + self._move_animation_delay
            )

            if token.position >= destination:
                token.position = destination
                self._move_animation_token = None
                self._move_animation_destination = None
                self.complete_move(token)
                self._move_animation_player = None

        if (
            self._delayed_action is not None
            and pygame.time.get_ticks() >= self._delayed_action_at
        ):
            action = self._delayed_action
            self._delayed_action = None
            action()

    def draw(self):
        width, height = self.screen.get_size()
        self.screen.fill((34, 34, 34))

        title_font = pygame.font.SysFont(
            "Arial",
            max(12, min(22, width // 24)),
            bold=True
        )
        title = title_font.render(self.status, True, (255, 255, 255))
        self.screen.blit(title, title.get_rect(center=(width // 2, 30)))

        self.draw_status_panel(width)
        self.board.draw_board()

        dice_size = max(44, min(110, int(min(width, height) * 0.2)))
        self.dice.size = dice_size
        button_width = min(180, max(90, width - dice_size - 32))
        button_height = max(32, min(54, dice_size // 2))
        controls_width = dice_size + 16 + button_width
        controls_x = (width - controls_width) // 2
        controls_y = height - dice_size - 8
        self.dice.draw(self.screen, (controls_x, controls_y))

        self.roll_button.size = (button_width, button_height)
        self.roll_button.midleft = (
            controls_x + dice_size + 16,
            controls_y + dice_size // 2
        )
        enabled = not self._dice_rolling and not getattr(
            self, "_roll_disabled", False
        )
        button_color = (190, 190, 190) if enabled else (100, 100, 100)
        pygame.draw.rect(
            self.screen,
            button_color,
            self.roll_button,
            border_radius=8
        )
        pygame.draw.rect(
            self.screen,
            (20, 20, 20),
            self.roll_button,
            width=2,
            border_radius=8
        )
        button_font = pygame.font.SysFont(
            "Arial",
            max(12, min(18, button_height // 3)),
            bold=True
        )
        label = button_font.render("ROLL DICE", True, (0, 0, 0))
        self.screen.blit(label, label.get_rect(center=self.roll_button.center))
        if self.paused:
            self.draw_pause_menu()
        if self.winner is not None:
            self.draw_game_over()
        pygame.display.flip()

    def draw_status_panel(self, width):
        player_colors = {
            "red": (220, 40, 40),
            "green": (40, 180, 40),
            "yellow": (220, 180, 20),
            "blue": (40, 100, 220),
        }
        panel_font = pygame.font.SysFont("Arial", 12, bold=True)
        chip_width = max(
            70,
            min(210, (width - 40) // len(self.player_order)),
        )
        total_width = chip_width * len(self.player_order)
        start_x = (width - total_width) // 2
        panel_y = 48
        panel_height = 36

        for index, color in enumerate(self.player_order):
            player = self.players[color]
            rect = pygame.Rect(
                start_x + index * chip_width,
                panel_y,
                chip_width - 6,
                panel_height,
            )
            is_active = (
                self.winner is None
                and color == self.player_order[self.current_player]
            )
            background = (
                tuple(min(255, value + 25) for value in player_colors[color])
                if is_active
                else (55, 55, 55)
            )
            pygame.draw.rect(
                self.screen,
                background,
                rect,
                border_radius=9,
            )
            pygame.draw.rect(
                self.screen,
                player_colors[color],
                rect,
                width=3 if is_active else 1,
                border_radius=9,
            )

            role = "AI" if color not in self.human_colors else "YOU"
            home_count = sum(
                token.position == -1
                for token in player["tokens"]
            )
            label = panel_font.render(
                f"{'>' if is_active else ''}{color.upper()}  {role}",
                True,
                (255, 255, 255),
            )
            stats = panel_font.render(
                f"Home {home_count}  Finish {player['finished']}  "
                f"Captures {player['kills']}",
                True,
                (255, 255, 255),
            )
            self.screen.blit(
                label,
                label.get_rect(
                    center=(rect.centerx, rect.top + 10)
                ),
            )
            self.screen.blit(
                stats,
                stats.get_rect(
                    center=(rect.centerx, rect.bottom - 10)
                ),
            )

    def toggle_pause(self):
        now = pygame.time.get_ticks()
        if not self.paused:
            self.paused = True
            self.pause_started_at = now
            if pygame.mixer.music.get_busy():
                pygame.mixer.music.pause()
            return

        elapsed = now - self.pause_started_at
        self.paused = False

        if self._delayed_action_at:
            self._delayed_action_at += elapsed
        if self._move_animation_next_at:
            self._move_animation_next_at += elapsed
        if self._ai_roll_at:
            self._ai_roll_at += elapsed
        if self._ai_move_at:
            self._ai_move_at += elapsed
        if getattr(self.dice, "rolling", False):
            self.dice._next_frame_at = now
        if pygame.mixer.music.get_busy() or self.music_enabled:
            pygame.mixer.music.unpause()

    def toggle_sound(self):
        self.sfx_enabled = not self.sfx_enabled
        self.music_enabled = self.sfx_enabled
        self.dice_sound.enabled = self.sfx_enabled
        if self.music_enabled:
            pygame.mixer.music.set_volume(self.master_volume)
            if not pygame.mixer.music.get_busy() and not self.paused:
                pygame.mixer.music.play(loops=-1)
        else:
            pygame.mixer.music.set_volume(0)

    def draw_pause_menu(self):
        width, height = self.screen.get_size()
        overlay = pygame.Surface((width, height), pygame.SRCALPHA)
        overlay.fill((8, 12, 20, 205))
        self.screen.blit(overlay, (0, 0))

        panel = pygame.Rect(0, 0, min(420, width - 40), 390)
        panel.center = (width // 2, height // 2)
        pygame.draw.rect(
            self.screen,
            (35, 46, 65),
            panel,
            border_radius=24,
        )
        pygame.draw.rect(
            self.screen,
            (66, 133, 244),
            panel,
            width=4,
            border_radius=24,
        )

        title_font = pygame.font.SysFont("Arial", 42, bold=True)
        button_font = pygame.font.SysFont("Arial", 19, bold=True)
        title = title_font.render("PAUSED", True, (255, 255, 255))
        self.screen.blit(
            title,
            title.get_rect(center=(panel.centerx, panel.top + 55)),
        )

        actions = (
            (self.pause_resume_button, "RESUME"),
            (self.pause_restart_button, "RESTART GAME"),
            (
                self.pause_sound_button,
                f"SOUND {'ON' if self.sfx_enabled else 'OFF'}",
            ),
            (self.pause_menu_button, "MAIN MENU"),
        )
        mouse_position = pygame.mouse.get_pos()
        for index, (button, label) in enumerate(actions):
            button.size = (220, 54)
            button.center = (
                panel.centerx,
                panel.top + 120 + index * 64,
            )
            base_color = (
                (53, 176, 115)
                if index == 0
                else (66, 133, 244)
                if index in (1, 2)
                else (190, 80, 80)
            )
            color = (
                tuple(min(255, value + 25) for value in base_color)
                if button.collidepoint(mouse_position)
                else base_color
            )
            pygame.draw.rect(
                self.screen,
                color,
                button,
                border_radius=12,
            )
            text = button_font.render(label, True, (255, 255, 255))
            self.screen.blit(text, text.get_rect(center=button.center))

    def draw_game_over(self):
        width, height = self.screen.get_size()
        overlay = pygame.Surface((width, height), pygame.SRCALPHA)
        overlay.fill((8, 12, 20, 190))
        self.screen.blit(overlay, (0, 0))

        panel_width = min(620, width - 40)
        panel_height = min(480, height - 40)
        panel = pygame.Rect(0, 0, panel_width, panel_height)
        panel.center = (width // 2, height // 2)
        pygame.draw.rect(
            self.screen,
            (35, 46, 65),
            panel,
            border_radius=24,
        )
        pygame.draw.rect(
            self.screen,
            (255, 215, 0),
            panel,
            width=4,
            border_radius=24,
        )

        title_font = pygame.font.SysFont("Arial", 46, bold=True)
        heading_font = pygame.font.SysFont("Arial", 28, bold=True)
        text_font = pygame.font.SysFont("Arial", 20)
        button_font = pygame.font.SysFont("Arial", 20, bold=True)

        title = title_font.render(
            f"{self.winner.upper()} WINS!",
            True,
            (255, 255, 255),
        )
        self.screen.blit(
            title,
            title.get_rect(center=(panel.centerx, panel.top + 65)),
        )

        winner_stats = self.players[self.winner]
        stats = [
            f"Finished tokens: {winner_stats['finished']} / 4",
            f"Captures: {winner_stats['kills']}",
        ]
        for index, line in enumerate(stats):
            text = text_font.render(line, True, (210, 218, 230))
            self.screen.blit(
                text,
                text.get_rect(
                    center=(panel.centerx, panel.top + 125 + index * 34)
                ),
            )

        standings_title = heading_font.render(
            "FINAL STANDINGS",
            True,
            (255, 215, 0),
        )
        self.screen.blit(
            standings_title,
            standings_title.get_rect(
                center=(panel.centerx, panel.top + 205)
            ),
        )

        standings = sorted(
            self.player_order,
            key=lambda color: (
                self.players[color]["finished"],
                self.players[color]["kills"],
            ),
            reverse=True,
        )
        for index, color in enumerate(standings):
            stats = self.players[color]
            text = text_font.render(
                f"{index + 1}. {color.upper()}  "
                f"{stats['finished']} finished  "
                f"{stats['kills']} captures",
                True,
                (245, 247, 250),
            )
            self.screen.blit(
                text,
                text.get_rect(
                    center=(panel.centerx, panel.top + 245 + index * 28)
                ),
            )

        button_y = panel.bottom - 75
        self.rematch_button.size = (220, 56)
        self.menu_button.size = (220, 56)
        gap = 16
        buttons_width = self.rematch_button.width + gap + self.menu_button.width
        left = (width - buttons_width) // 2
        self.rematch_button.topleft = (left, button_y)
        self.menu_button.topleft = (
            left + self.rematch_button.width + gap,
            button_y,
        )

        mouse_position = pygame.mouse.get_pos()
        for button, label, base_color in (
            (self.rematch_button, "REMATCH (R)", (53, 176, 115)),
            (self.menu_button, "MAIN MENU", (66, 133, 244)),
        ):
            color = (
                tuple(min(255, value + 25) for value in base_color)
                if button.collidepoint(mouse_position)
                else base_color
            )
            pygame.draw.rect(
                self.screen,
                color,
                button,
                border_radius=14,
            )
            button_label = button_font.render(
                label,
                True,
                (255, 255, 255),
            )
            self.screen.blit(
                button_label,
                button_label.get_rect(center=button.center),
            )

    def rematch(self):
        self.current_player = 0
        self.dice_value = 0
        self.status = "RED'S turn"
        self.winner = None
        self.paused = False
        self._dice_pending = False
        self._dice_rolling = False
        self._roll_disabled = False
        self._delayed_action = None
        self._move_animation_token = None
        self._move_animation_destination = None
        self._move_animation_player = None
        self._ai_roll_at = 0
        self._ai_move_at = 0
        self.players = {}
        self.create_players()

    def roll_dice(self):
        if getattr(self, "_dice_pending", False):
            return
        if getattr(self, "_dice_rolling", False):
            return
        if getattr(self, "_roll_disabled", False):
            return

        self._dice_rolling = True
        self.status = "Rolling..."
        self.dice_sound.play()
        self.dice.animate_roll(self.finish_roll)

    def finish_roll(self, value):
        self._dice_rolling = False
        self.dice_value = value
        player = self.player_order[self.current_player]
        self.status = f"{player.upper()} rolled {self.dice_value}"

        if value == 6:
            self.players[player]["consecutive_sixes"] += 1
            if self.players[player]["consecutive_sixes"] >= 3:
                self.players[player]["consecutive_sixes"] = 0
                self.status = (
                    f"{player.upper()} rolled three 6s - turn forfeited"
                )
                self._roll_disabled = True
                self._delayed_action = self.end_turn
                self._delayed_action_at = pygame.time.get_ticks() + 900
                return
        else:
            self.players[player]["consecutive_sixes"] = 0

        playable = self.get_playable_tokens(player)

        if not playable:
            if self.dice_value == 6:
                self.status = f"{player.upper()} rolled {self.dice_value} - no move"
                self._roll_disabled = True

                def allow_extra_roll():
                    self._roll_disabled = False
                    self.status = f"{player.upper()} gets another roll"
                    self._ai_roll_at = 0

                self._delayed_action = allow_extra_roll
                self._delayed_action_at = pygame.time.get_ticks() + 700
            else:
                self.status = f"{player.upper()} rolled {self.dice_value} - no move"
                self._roll_disabled = True
                self._delayed_action = self.end_turn
                self._delayed_action_at = pygame.time.get_ticks() + 700
            return

        self._dice_pending = True
        self._roll_disabled = True
        self.status = (
            f"{player.upper()} rolled {self.dice_value} - choose a token "
            "(click or press 1-4)"
        )
        self._ai_move_at = 0

    def get_playable_tokens(self, player=None):
        if player is None:
            player = self.player_order[self.current_player]

        tokens = self.players[player]["tokens"]
        return [token for token in tokens if self.can_move_token(token)]

    def choose_ai_token(self, player):
        playable = self.get_playable_tokens(player)
        if not playable:
            return None
        if self.difficulty == "easy":
            return random.choice(playable)

        def score(token):
            if token.position == -1:
                return 100

            destination = token.position + self.dice_value
            value = destination
            if destination >= 57:
                value += 100

            if destination < 52:
                absolute_position = (
                    self.start_index[player] + destination
                ) % 52
                if absolute_position not in SAFE_CELLS:
                    for color in self.player_order:
                        if color == player:
                            continue
                        for opponent in self.players[color]["tokens"]:
                            if (
                                opponent.finished
                                or opponent.position < 0
                                or opponent.position >= 52
                            ):
                                continue
                            opponent_position = (
                                self.start_index[color]
                                + opponent.position
                            ) % 52
                            if opponent_position == absolute_position:
                                value += 80

            if self.difficulty == "hard" and destination >= 52:
                value += 40
            return value

        return max(playable, key=score)

    def select_token_by_number(self, token_index):
        if not getattr(self, "_dice_pending", False):
            return
        if token_index < 0 or token_index >= 4:
            return

        player = self.player_order[self.current_player]
        token = self.players[player]["tokens"][token_index]
        if token in self.get_playable_tokens(player):
            self.move_token(token)

    def can_move_token(self, token):
        if token.finished:
            return False
        if token.position == -1:
            return self.dice_value == 6
        return token.position + self.dice_value <= 57

    def on_board_click(self, pos):
        if not getattr(self, "_dice_pending", False):
            return

        if not self.board.rect.collidepoint(pos):
            return

        player = self.player_order[self.current_player]
        playable = self.get_playable_tokens(player)
        selected = self.board.token_at_point(pos)
        if selected in playable:
            self.move_token(selected)

    def move_token(self, token):
        if not getattr(self, "_dice_pending", False):
            return
        if not self.can_move_token(token):
            return

        if token.position == -1:
            destination = 0
        else:
            destination = token.position + self.dice_value

        player = self.player_order[self.current_player]
        self._dice_pending = False
        self._roll_disabled = True
        self.status = f"{player.upper()} is moving..."
        self._move_animation_token = token
        self._move_animation_destination = destination
        self._move_animation_player = player
        self._move_animation_next_at = (
            pygame.time.get_ticks() + self._move_animation_delay
        )

    def complete_move(self, token):
        player = self._move_animation_player

        if token.position >= 57:
            token.position = 57
            token.finished = True
            self.players[player]["finished"] += 1

        killed = self.resolve_capture(player, token)
        extra_turn = self.dice_value == 6 or killed or token.finished

        self._roll_disabled = False

        if self.players[player]["finished"] == 4:
            self.status = f"{player.upper()} wins!"
            self.winner = player
            self._roll_disabled = True
            return

        if extra_turn:
            self.status = f"{player.upper()} gets another roll"
            self._ai_roll_at = 0
        else:
            self.end_turn()

    def resolve_capture(self, player, moved_token):
        if moved_token.finished or moved_token.position >= 52:
            return False

        absolute_position = (
            self.start_index[player] + moved_token.position
        ) % 52

        if absolute_position in SAFE_CELLS:
            return False

        killed = False
        for color in self.player_order:
            if color == player:
                continue
            opponent_tokens_at_position = [
                token
                for token in self.players[color]["tokens"]
                if (
                    not token.finished
                    and 0 <= token.position < 52
                    and (
                        self.start_index[color] + token.position
                    ) % 52 == absolute_position
                )
            ]
            if len(opponent_tokens_at_position) >= 2:
                continue
            for token in self.players[color]["tokens"]:
                if token.finished or token.position < 0 or token.position >= 52:
                    continue
                opponent_position = (
                    self.start_index[color] + token.position
                ) % 52
                if opponent_position == absolute_position:
                    token.position = -1
                    token.finished = False
                    killed = True
                    self.players[player]["kills"] += 1
        return killed

    def end_turn(self):
        self._dice_pending = False
        self._roll_disabled = False
        self._ai_move_at = 0
        self._ai_roll_at = 0
        player = self.player_order[self.current_player]
        self.players[player]["consecutive_sixes"] = 0
        self.current_player = (
            self.current_player + 1
        ) % len(self.player_order)
        player = self.player_order[self.current_player]
        self.dice_value = 0
        self.status = f"{player.upper()}'s turn"
        self.board.draw_board()
