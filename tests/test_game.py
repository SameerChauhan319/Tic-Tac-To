"""
test_game.py - Unit tests for core Tic-Tac-Toe game mechanics.
"""

import unittest
from tic_tac_toe.game import TicTacToeGame


class TestTicTacToeGame(unittest.TestCase):

    def setUp(self):
        self.game = TicTacToeGame("Alice", "Bob")

    def test_initialization(self):
        self.assertEqual(self.game.p1_name, "Alice")
        self.assertEqual(self.game.p2_name, "Bob")
        self.assertEqual(self.game.board, [""] * 9)
        self.assertEqual(self.game.current_player, "X")
        self.assertFalse(self.game.game_over)
        self.assertEqual(self.game.series_scores, {"X": 0, "O": 0})

    def test_update_player_names(self):
        self.game.update_player_names("Charlie", "Dave")
        self.assertEqual(self.game.p1_name, "Charlie")
        self.assertEqual(self.game.p2_name, "Dave")

    def test_make_move_success(self):
        res = self.game.make_move(0)
        self.assertTrue(res["success"])
        self.assertEqual(self.game.board[0], "X")
        self.assertEqual(self.game.current_player, "O")
        self.assertEqual(self.game.move_count, 1)

    def test_make_move_invalid_spot(self):
        self.game.make_move(0)
        res = self.game.make_move(0)
        self.assertFalse(res["success"])
        self.assertEqual(self.game.move_count, 1)

    def test_check_winner_row(self):
        # Place Xs on first row: 0, 1, 2
        self.game.board[0] = "X"
        self.game.board[1] = "X"
        self.game.board[2] = "X"
        winner, combo = self.game.check_winner()
        self.assertEqual(winner, "X")
        self.assertEqual(combo, [0, 1, 2])

    def test_check_winner_diagonal(self):
        self.game.board[2] = "O"
        self.game.board[4] = "O"
        self.game.board[6] = "O"
        winner, combo = self.game.check_winner()
        self.assertEqual(winner, "O")
        self.assertEqual(combo, [2, 4, 6])

    def test_make_move_win_round(self):
        # Game pattern: X(0), O(3), X(1), O(4), X(2) -> X wins
        self.game.make_move(0)  # X
        self.game.make_move(3)  # O
        self.game.make_move(1)  # X
        self.game.make_move(4)  # O
        res = self.game.make_move(2)  # X wins
        self.assertTrue(res["success"])
        self.assertEqual(res["event"], "win")
        self.assertEqual(res["winner"], "X")
        self.assertTrue(self.game.game_over)
        self.assertEqual(self.game.series_scores["X"], 1)

    def test_make_move_draw_round(self):
        # Board layout for a draw:
        # X O X
        # X O O
        # O X X
        moves = [0, 1, 3, 4, 7, 5, 2, 6, 8]
        for m in moves[:-1]:
            self.game.make_move(m)
        res = self.game.make_move(moves[-1])
        self.assertTrue(res["success"])
        self.assertEqual(res["event"], "draw")
        self.assertTrue(self.game.game_over)

    def test_undo_last_move(self):
        self.game.make_move(4)
        self.assertTrue(self.game.can_undo)
        undo_res = self.game.undo_last_move()
        self.assertTrue(undo_res["success"])
        self.assertEqual(self.game.board[4], "")
        self.assertEqual(self.game.current_player, "X")
        self.assertEqual(self.game.move_count, 0)
        self.assertFalse(self.game.can_undo)

    def test_series_score_best_of_three(self):
        self.game.set_mode("Best of 3")
        self.assertEqual(self.game.get_series_target(), 2)
        
        # Simulate round 1 win for X
        self.game.board = ["X", "X", "X", "O", "O", "", "", "", ""]
        self.game.game_over = True
        self.game.winning_line = [0, 1, 2]
        self.game.series_scores["X"] += 1
        
        # Simulating next round click (which resets round structure)
        self.game.reset_round()
        self.assertEqual(self.game.series_scores["X"], 1)
        self.assertFalse(self.game.series_over)
        
        # Round 2 win for X
        self.game.board = ["X", "X", "X", "", "", "", "", "", ""]
        # Make a move that triggers win
        res = self.game.make_move(0) # X
        self.game.make_move(3) # O
        self.game.make_move(1) # X
        self.game.make_move(4) # O
        res = self.game.make_move(2) # X wins the round and series
        self.assertEqual(self.game.series_scores["X"], 2)
        self.assertTrue(self.game.series_over)


if __name__ == '__main__':
    unittest.main()
