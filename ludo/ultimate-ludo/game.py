from tkinter import *

from board import Board
from dice import Dice
from token import Token


class Game:

    def __init__(self, root):

        self.root = root

        self.player_order = [
            "red",
            "green",
            "yellow",
            "blue"
        ]

        self.current_player = 0

        self.dice_value = 0

        self.start_index = {
            "red": 0,
            "green": 13,
            "yellow": 26,
            "blue": 39
        }

        self.players = {}

        self.create_players()

        self.build_ui()

    def create_players(self):

        for color in self.player_order:

            self.players[color] = {
                "tokens": [
                    Token(),
                    Token(),
                    Token(),
                    Token()
                ],
                "kills": 0,
                "finished": 0
            }

    def build_ui(self):

        self.top_frame = Frame(
            self.root,
            bg="#222222"
        )

        self.top_frame.pack(fill=X)

        self.status = Label(
            self.top_frame,
            text="ULTIMATE LUDO",
            bg="#222222",
            fg="white",
            font=("Arial", 22, "bold")
        )

        self.status.pack(pady=10)

        self.board = Board(
            self.root,
            self
        )

        self.board.canvas.pack()

        controls = Frame(self.root)
        controls.pack(pady=10)

        self.dice = Dice(
            controls,
            size=110,
            speed=60
        )
        self.dice.canvas.pack(side=LEFT, padx=(0, 20))

        self.roll_button = Button(
            controls,
            text="ROLL DICE",
            font=("Arial", 18, "bold"),
            command=self.roll_dice
        )
        self.roll_button.pack(side=LEFT)

        self.board.canvas.bind("<Button-1>", self.on_board_click)

    def roll_dice(self):
        if getattr(self, "_dice_pending", False):
            return
        if getattr(self, "_dice_rolling", False):
            return

        self._dice_rolling = True
        self.roll_button.config(state=DISABLED)
        self.status.config(text="Rolling...")
        self.dice.animate_roll(self.finish_roll)

    def finish_roll(self, value):
        self._dice_rolling = False
        self.dice_value = value
        player = self.player_order[self.current_player]

        self.status.config(
            text=f"{player.upper()} rolled {self.dice_value}"
        )

        playable = self.get_playable_tokens(player)

        if not playable:
            self.status.config(
                text=f"{player.upper()} rolled {self.dice_value} - no move"
            )
            if self.dice_value == 6:
                self.root.after(700, lambda: self.status.config(
                    text=f"{player.upper()} gets another roll"
                ))
                self.roll_button.config(state=NORMAL)
            else:
                self.root.after(700, self.end_turn)
            return

        self._dice_pending = True
        self.roll_button.config(state=DISABLED)
        self.status.config(
            text=f"{player.upper()} rolled {self.dice_value} - choose a token"
        )

    def get_playable_tokens(self, player=None):
        if player is None:
            player = self.player_order[self.current_player]

        tokens = self.players[player]["tokens"]
        return [
            token for token in tokens
            if self.can_move_token(token)
        ]

    def can_move_token(self, token):
        if token.finished:
            return False
        if token.position == -1:
            return self.dice_value == 6
        return token.position + self.dice_value <= 57

    def on_board_click(self, event):
        if not getattr(self, "_dice_pending", False):
            return

        cell = self.board.cell
        col = event.x // cell
        row = event.y // cell
        player = self.player_order[self.current_player]

        playable = self.get_playable_tokens(player)
        for token_index, token in enumerate(self.players[player]["tokens"]):
            if token not in playable:
                continue

            if token.position == -1:
                x, y = self.board.home_position(player, token_index)
            else:
                x, y = self.board.token_position(player, token)

            if (col, row) == (x, y):
                self.move_token(token)
                return

    def move_token(self, token):
        if not getattr(self, "_dice_pending", False) or not self.can_move_token(token):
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
        self.roll_button.config(state=NORMAL)
        self.board.draw_board()

        if self.players[player]["finished"] == 4:
            self.status.config(text=f"{player.upper()} wins!")
            self.roll_button.config(state=DISABLED)
            return

        if extra_turn:
            self.status.config(text=f"{player.upper()} gets another roll")
        else:
            self.end_turn()

    def resolve_capture(self, player, moved_token):
        if moved_token.finished or moved_token.position >= 52:
            return False

        from board import SAFE_CELLS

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
        self.roll_button.config(state=NORMAL)
        self.current_player = (
            self.current_player + 1
        ) % len(self.player_order)
        player = self.player_order[self.current_player]
        self.dice_value = 0
        self.status.config(text=f"{player.upper()}'s turn")
        self.board.draw_board()