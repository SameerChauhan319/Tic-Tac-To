"""
game.py - Core game logic and state tracking for Tic-Tac-Toe.
"""

from typing import Dict, List, Optional, Tuple, Any
from .constants import BOARD_SIZE, WINNING_COMBOS


class TicTacToeGame:
    """
    Manages the logic, state, and rules of a Tic-Tac-Toe game,
    including players, moves, undo tracking, and match series (Best of 3 / 5).
    """

    def __init__(self, p1_name: str = "Player 1", p2_name: str = "Player 2"):
        self.p1_name: str = p1_name.strip()
        self.p2_name: str = p2_name.strip()

        # Core Game State (resets per round)
        self.board: List[str] = [""] * BOARD_SIZE
        self.current_player: str = "X"
        self.move_count: int = 0
        self.game_over: bool = False
        self.winning_line: List[int] = []

        # History and Undo constraints
        self.history: List[Tuple[int, str, str]] = []  # List of (index, symbol, player_name)
        self.can_undo: bool = False

        # Series State (persists across multiple rounds of Best of 3/5)
        self.mode: str = "Single Match"
        self.series_scores: Dict[str, int] = {"X": 0, "O": 0}
        self.series_over: bool = False

    def update_player_names(self, name1: str, name2: str) -> None:
        """Updates player names dynamically when edited in entries."""
        self.p1_name = name1.strip()
        self.p2_name = name2.strip()
        
        # Retroactively update names in history logs if the round is in progress
        for i, move in enumerate(self.history):
            idx, symbol, _ = move
            new_name = self.p1_name if symbol == "X" else self.p2_name
            self.history[i] = (idx, symbol, new_name)

    def reset_round(self) -> None:
        """Clears the board and move logs for a new round while preserving score totals."""
        self.board = [""] * BOARD_SIZE
        self.current_player = "X"
        self.move_count = 0
        self.game_over = False
        self.winning_line = []
        self.history = []
        self.can_undo = False

    def reset_full_match(self) -> None:
        """Resets the entire match state including round state, series scores, and series win status."""
        self.reset_round()
        self.series_scores = {"X": 0, "O": 0}
        self.series_over = False

    def set_mode(self, mode: str) -> None:
        """Changes the game mode and resets match statistics."""
        self.mode = mode
        self.reset_full_match()

    def get_series_target(self) -> int:
        """Returns the number of wins required to win the series overall."""
        if self.mode == "Best of 3":
            return 2
        elif self.mode == "Best of 5":
            return 3
        return 1  # For Single Match

    def check_winner(self) -> Tuple[Optional[str], List[int]]:
        """Checks if a player has won the current board. Returns (winner_symbol, winning_combo)."""
        for combo in WINNING_COMBOS:
            if self.board[combo[0]] == self.board[combo[1]] == self.board[combo[2]] != "":
                return self.board[combo[0]], combo
        return None, []

    def make_move(self, index: int) -> Dict[str, Any]:
        """
        Processes a move at the specified index.
        Returns a dict indicating the result of the move.
        """
        if self.game_over or self.series_over or self.board[index] != "":
            return {"success": False}

        # Place mark
        current_symbol = self.current_player
        player_name = self.p1_name if current_symbol == "X" else self.p2_name
        self.board[index] = current_symbol
        self.history.append((index, current_symbol, player_name))
        self.move_count += 1
        self.can_undo = True

        # Check if winner exists
        winner, combo = self.check_winner()
        if winner:
            self.game_over = True
            self.winning_line = combo
            self.series_scores[winner] += 1

            # Check if match series completed
            series_winner = None
            if self.series_scores[winner] >= self.get_series_target():
                self.series_over = True
                series_winner = winner

            return {
                "success": True,
                "event": "win",
                "symbol": current_symbol,
                "winner": current_symbol,
                "player_name": player_name,
                "winning_line": combo,
                "series_winner": series_winner,
                "scores": self.series_scores.copy()
            }

        # Check for draw
        if self.move_count == 9:
            self.game_over = True
            return {
                "success": True,
                "event": "draw",
                "scores": self.series_scores.copy()
            }

        # Alternate turns
        self.current_player = "O" if self.current_player == "X" else "X"
        next_player_name = self.p1_name if self.current_player == "X" else self.p2_name

        return {
            "success": True,
            "event": "move",
            "symbol": current_symbol,
            "player_name": player_name,
            "next_player": self.current_player,
            "next_player_name": next_player_name
        }

    def undo_last_move(self) -> Dict[str, Any]:
        """
        Undoes the single last move.
        Returns a dict with the result of the undo operation.
        """
        if not self.history or self.game_over or self.series_over or not self.can_undo:
            return {"success": False, "message": "Cannot undo at this stage!"}

        # Remove last move
        idx, symbol, _ = self.history.pop()
        self.board[idx] = ""
        self.move_count -= 1
        self.current_player = symbol  # Restore turn to the player who made the move
        self.can_undo = False         # Only one undo allowed per move sequence

        next_player_name = self.p1_name if self.current_player == "X" else self.p2_name

        return {
            "success": True,
            "undone_index": idx,
            "next_player": self.current_player,
            "next_player_name": next_player_name
        }

