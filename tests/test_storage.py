"""
test_storage.py - Unit tests for persistent settings and stats storage.
"""

import json
import os
import unittest

# Mock messagebox BEFORE importing storage to avoid Tkinter UI blocking
from tkinter import messagebox
messagebox.showwarning = lambda *args, **kwargs: "ok"
messagebox.showerror = lambda *args, **kwargs: "ok"
messagebox.askyesno = lambda *args, **kwargs: True

from tic_tac_toe.storage import ScoreStorage


class TestScoreStorage(unittest.TestCase):

    def setUp(self):
        self.filename = "test_scores.json"
        self.storage = ScoreStorage(self.filename)
        # Ensure clean state
        if os.path.exists(self.storage.filepath):
            os.remove(self.storage.filepath)
        backup_path = f"{self.storage.filepath}.backup"
        if os.path.exists(backup_path):
            os.remove(backup_path)

    def tearDown(self):
        if os.path.exists(self.storage.filepath):
            os.remove(self.storage.filepath)
        backup_path = f"{self.storage.filepath}.backup"
        if os.path.exists(backup_path):
            os.remove(backup_path)

    def test_default_load(self):
        data = self.storage.load_data()
        self.assertIn("settings", data)
        self.assertIn("stats", data)
        self.assertIn("history", data)
        self.assertEqual(data["settings"]["theme"], "dark")
        self.assertTrue(os.path.exists(self.storage.filepath))

    def test_save_and_load(self):
        data = self.storage.load_data()
        data["settings"]["theme"] = "light"
        self.storage.save_data(data)

        new_data = self.storage.load_data()
        self.assertEqual(new_data["settings"]["theme"], "light")

    def test_corrupted_json_recovery(self):
        # Create a corrupted file
        with open(self.storage.filepath, "w", encoding="utf-8") as f:
            f.write("{ invalid json }")

        # Load should recover by creating default structure and making a backup
        data = self.storage.load_data()
        self.assertIn("settings", data)
        self.assertEqual(data["settings"]["theme"], "dark")
        
        backup_path = f"{self.storage.filepath}.backup"
        self.assertTrue(os.path.exists(backup_path))

    def test_record_match_wins_and_streaks(self):
        p1 = "Alice"
        p2 = "Bob"
        moves = [{"idx": 0, "symbol": "X", "player": "Alice"}]
        
        # Round 1: Alice wins
        data = self.storage.record_match(p1, p2, "X", "Single Match", moves)
        
        alice_stats = data["stats"][p1]
        bob_stats = data["stats"][p2]
        
        self.assertEqual(alice_stats["wins"], 1)
        self.assertEqual(alice_stats["games_played"], 1)
        self.assertEqual(alice_stats["current_streak"], 1)
        self.assertEqual(alice_stats["longest_streak"], 1)
        
        self.assertEqual(bob_stats["losses"], 1)
        self.assertEqual(bob_stats["games_played"], 1)
        self.assertEqual(bob_stats["current_streak"], 0)
        self.assertEqual(bob_stats["longest_streak"], 0)
        
        # Round 2: Alice wins again
        data = self.storage.record_match(p1, p2, "X", "Single Match", moves)
        self.assertEqual(data["stats"][p1]["current_streak"], 2)
        self.assertEqual(data["stats"][p1]["longest_streak"], 2)
        
        # Round 3: Bob wins (Alice's streak resets)
        data = self.storage.record_match(p1, p2, "O", "Single Match", moves)
        self.assertEqual(data["stats"][p1]["current_streak"], 0)
        self.assertEqual(data["stats"][p1]["longest_streak"], 2)
        self.assertEqual(data["stats"][p2]["current_streak"], 1)
        
        # Verify history logging
        self.assertEqual(len(data["history"]), 3)
        self.assertEqual(data["history"][-1]["winner"], "Bob")

    def test_clear_and_reset(self):
        p1 = "Alice"
        p2 = "Bob"
        self.storage.record_match(p1, p2, "X", "Single Match", [])
        
        # Clear history
        data = self.storage.clear_history()
        self.assertEqual(len(data["history"]), 0)
        self.assertGreater(len(data["stats"]), 0)  # Stats kept

        # Reset all
        data = self.storage.reset_all_stats()
        self.assertEqual(len(data["history"]), 0)
        self.assertEqual(len(data["stats"]), 0)
        self.assertEqual(len(data["scores"]), 0)


if __name__ == '__main__':
    unittest.main()
