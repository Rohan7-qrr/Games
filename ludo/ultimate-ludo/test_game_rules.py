import os
import sys
import unittest

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

from board import SAFE_CELLS
from pawn import Pawn


sys.path.insert(0, os.path.dirname(__file__))

from game import Game


class GameRulesTests(unittest.TestCase):

    def make_game(self):
        game = Game.__new__(Game)
        game.player_order = ["red", "green", "yellow", "blue"]
        game.current_player = 0
        game.dice_value = 0
        game.start_index = {
            "red": 0,
            "green": 13,
            "yellow": 26,
            "blue": 39,
        }
        game.players = {}
        for color in game.player_order:
            game.players[color] = {
                "tokens": [Pawn(), Pawn(), Pawn(), Pawn()],
                "kills": 0,
                "finished": 0,
                "consecutive_sixes": 0,
            }
        game.winner = None
        game._ai_roll_at = 0
        game._ai_move_at = 0
        game._dice_pending = False
        game._roll_disabled = False
        game._move_animation_player = None
        return game

    def test_start_token_only_allowed_on_six(self):
        game = self.make_game()
        token = game.players["red"]["tokens"][0]

        game.dice_value = 5
        self.assertFalse(game.can_move_token(token))

        game.dice_value = 6
        self.assertTrue(game.can_move_token(token))

    def test_token_cannot_move_past_home(self):
        game = self.make_game()
        token = game.players["red"]["tokens"][0]
        token.position = 56

        game.dice_value = 1
        self.assertTrue(game.can_move_token(token))

        game.dice_value = 2
        self.assertFalse(game.can_move_token(token))

    def test_normal_capture_sends_opponent_home(self):
        game = self.make_game()
        mover = game.players["red"]["tokens"][0]
        mover.position = 10

        opponent = game.players["green"]["tokens"][0]
        opponent.position = 49

        killed = game.resolve_capture("red", mover)

        self.assertTrue(killed)
        self.assertEqual(opponent.position, -1)
        self.assertEqual(game.players["red"]["kills"], 1)

    def test_safe_square_prevents_capture(self):
        game = self.make_game()
        mover = game.players["red"]["tokens"][0]
        mover.position = SAFE_CELLS[0]

        opponent = game.players["green"]["tokens"][0]
        opponent.position = (
            SAFE_CELLS[0] - game.start_index["green"]
        ) % 52

        killed = game.resolve_capture("red", mover)

        self.assertFalse(killed)
        self.assertGreaterEqual(opponent.position, 0)

    def test_two_opponent_tokens_block_capture(self):
        game = self.make_game()
        mover = game.players["red"]["tokens"][0]
        mover.position = 10

        opponent_one = game.players["green"]["tokens"][0]
        opponent_two = game.players["green"]["tokens"][1]
        opponent_one.position = 49
        opponent_two.position = 49

        killed = game.resolve_capture("red", mover)

        self.assertFalse(killed)
        self.assertEqual(opponent_one.position, 49)
        self.assertEqual(opponent_two.position, 49)

    def test_three_consecutive_sixes_forfeit_turn(self):
        game = self.make_game()
        game.dice_value = 6

        game.finish_roll(6)
        game.finish_roll(6)
        game.finish_roll(6)

        self.assertIn("turn forfeited", game.status)
        self.assertEqual(
            game.players["red"]["consecutive_sixes"],
            0,
        )


if __name__ == "__main__":
    unittest.main()
