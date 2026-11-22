import pygame
from pathlib import Path

from board import Board, SAFE_CELLS
from dice import Dice
from token import Token


class Game:

    def __init__(self, fullscreen=False):
        pygame.init()
        self._music_enabled = False
        self._music_loaded = False
        self._setup_music()

        info = pygame.display.Info()
        if fullscreen:
            self.screen = pygame.display.set_mode(
                (info.current_w, info.current_h),
                pygame.FULLSCREEN
            )
            self.fullscreen = True
        else:
            self.screen = pygame.display.set_mode((960, 900))
            self.fullscreen = False

        pygame.display.set_caption("Ultimate Ludo")
        self.clock = pygame.time.Clock()
        self.running = True

        self.player_order = ["red", "green", "yellow", "blue"]
        self.current_player = 0
        self.dice_value = 0
        self._dice_pending = False
        self._dice_rolling = False
        self._delayed_action = None
        self._delayed_action_at = 0

        self.start_index = {
            "red": 0,
            "green": 13,
            "yellow": 26,
            "blue": 39
        }
        self.players = {}
        self.create_players()

        self.status = "ULTIMATE LUDO"
        self.status_font = pygame.font.SysFont("Arial", 22, bold=True)
        self.button_font = pygame.font.SysFont("Arial", 18, bold=True)
        self.music_font = pygame.font.SysFont("Arial", 16, bold=True)
        self.board = Board(self.screen, self)
        self.dice = Dice(size=110, speed=60)
        self.roll_button = pygame.Rect(0, 0, 180, 54)

    def create_players(self):
        for color in self.player_order:
            self.players[color] = {
                "tokens": [Token(), Token(), Token(), Token()],
                "kills": 0,
                "finished": 0
            }

    def run(self):
        while self.running:
            self.handle_events()
            self.update()
            self.draw()
            self.clock.tick(60)
        pygame.mixer.music.stop()
        pygame.quit()

    def _setup_music(self):
        if not pygame.mixer.get_init():
            try:
                pygame.mixer.init()
            except pygame.error:
                return

        music_path = (
            Path(__file__).resolve().parent
            / "assets"
            / "background_music.wav"
        )
        if not music_path.exists():
            return

        try:
            pygame.mixer.music.load(str(music_path))
            pygame.mixer.music.set_volume(0.35)
            pygame.mixer.music.play(loops=-1)
            self._music_loaded = True
            self._music_enabled = True
        except pygame.error:
            self._music_loaded = False
            self._music_enabled = False

    def toggle_music(self):
        if not pygame.mixer.get_init() or not self._music_loaded:
            return

        self._music_enabled = not self._music_enabled
        if self._music_enabled:
            pygame.mixer.music.unpause()
            if not pygame.mixer.music.get_busy():
                pygame.mixer.music.play(loops=-1)
        else:
            pygame.mixer.music.pause()

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self.running = False
                elif event.key == pygame.K_F11:
                    self.toggle_fullscreen()
                elif event.key == pygame.K_m:
                    self.toggle_music()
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
            self.screen = pygame.display.set_mode((960, 900))
        self.board = Board(self.screen, self)

    def update(self):
        self.dice.update()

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

        title = self.status_font.render(self.status, True, (255, 255, 255))
        self.screen.blit(title, title.get_rect(center=(width // 2, 30)))

        music_text = "MUSIC: ON" if self._music_enabled else "MUSIC: OFF"
        music_label = self.music_font.render(
            f"{music_text} (M)",
            True,
            (220, 220, 220)
        )
        self.screen.blit(music_label, (16, 16))

        self.board.draw_board()

        controls_y = height - 92
        dice_x = (width - 340) // 2
        self.dice.draw(self.screen, (dice_x, controls_y - 10))

        self.roll_button.topleft = (dice_x + 150, controls_y + 28)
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
        label = self.button_font.render("ROLL DICE", True, (0, 0, 0))
        self.screen.blit(label, label.get_rect(center=self.roll_button.center))
        pygame.display.flip()

    def roll_dice(self):
        if getattr(self, "_dice_pending", False):
            return
        if getattr(self, "_dice_rolling", False):
            return
        if getattr(self, "_roll_disabled", False):
            return

        self._dice_rolling = True
        self.status = "Rolling..."
        self.dice.animate_roll(self.finish_roll)

    def finish_roll(self, value):
        self._dice_rolling = False
        self.dice_value = value
        player = self.player_order[self.current_player]
        self.status = f"{player.upper()} rolled {self.dice_value}"

        playable = self.get_playable_tokens(player)

        if not playable:
            if self.dice_value == 6:
                self.status = f"{player.upper()} rolled {self.dice_value} - no move"
                self._delayed_action = lambda: setattr(
                    self,
                    "status",
                    f"{player.upper()} gets another roll"
                )
                self._delayed_action_at = pygame.time.get_ticks() + 700
            else:
                self.status = f"{player.upper()} rolled {self.dice_value} - no move"
                self._delayed_action = self.end_turn
                self._delayed_action_at = pygame.time.get_ticks() + 700
            return

        self._dice_pending = True
        self._roll_disabled = True
        self.status = (
            f"{player.upper()} rolled {self.dice_value} - choose a token"
        )

    def get_playable_tokens(self, player=None):
        if player is None:
            player = self.player_order[self.current_player]

        tokens = self.players[player]["tokens"]
        return [token for token in tokens if self.can_move_token(token)]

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

        col = (pos[0] - self.board.rect.left) // self.board.cell
        row = (pos[1] - self.board.rect.top) // self.board.cell
        player = self.player_order[self.current_player]

        playable = self.get_playable_tokens(player)
        for token in playable:
            token_index = self.players[player]["tokens"].index(token)
            if token.position == -1:
                grid = self.board.home_position(player, token_index)
            else:
                grid = self.board.token_position(player, token)

            if grid is not None and (col, row) == grid:
                self.move_token(token)
                return

    def move_token(self, token):
        if not getattr(self, "_dice_pending", False):
            return
        if not self.can_move_token(token):
            return

        player = self.player_order[self.current_player]

        if token.position == -1:
            token.position = 0
        else:
            token.position += self.dice_value

        if token.position >= 57:
            token.position = 57
            token.finished = True
            self.players[player]["finished"] += 1

        killed = self.resolve_capture(player, token)
        extra_turn = self.dice_value == 6 or killed or token.finished

        self._dice_pending = False
        self._roll_disabled = False
        self.board.draw_board()

        if self.players[player]["finished"] == 4:
            self.status = f"{player.upper()} wins!"
            self._roll_disabled = True
            return

        if extra_turn:
            self.status = f"{player.upper()} gets another roll"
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
        self.current_player = (
            self.current_player + 1
        ) % len(self.player_order)
        player = self.player_order[self.current_player]
        self.dice_value = 0
        self.status = f"{player.upper()}'s turn"
        self.board.draw_board()
