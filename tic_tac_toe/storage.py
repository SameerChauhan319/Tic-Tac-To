"""
storage.py - Handles JSON data persistence for lifetime scores, match history, and user settings.
"""

import json
import os
from datetime import datetime
from tkinter import messagebox
from typing import Any, Dict, List, Optional
from .constants import DEFAULT_SETTINGS


class ScoreStorage:
    """Manages persistent score, match history, and theme settings storage using a JSON file."""

    def __init__(self, filename: str = "scores.json"):
        # Store file in the same directory as this script
        self.filepath = os.path.join(os.path.dirname(os.path.abspath(__file__)), filename)

    def load_data(self) -> Dict[str, Any]:
        """Loads and returns data from scores.json. Recreates with default values if missing or corrupt."""
        default_data = {
            "settings": DEFAULT_SETTINGS.copy(),
            "scores": {},       # Legacy format: { "Player Name": win_count }
            "draws": 0,         # Legacy format
            "stats": {},        # Format: { "Player Name": { "games_played", "wins", "losses", "draws", "longest_streak", "current_streak" } }
            "history": []       # List of Dict: [ { "timestamp", "p1", "p2", "winner", "mode", "moves" } ]
        }

        if not os.path.exists(self.filepath):
            self.save_data(default_data)
            return default_data

        try:
            with open(self.filepath, "r", encoding="utf-8") as f:
                data = json.load(f)

            if not isinstance(data, dict):
                raise ValueError("JSON data must be a dictionary")

            # Backward compatibility checks
            # 1. Migrate root theme to settings
            if "settings" not in data or not isinstance(data["settings"], dict):
                data["settings"] = DEFAULT_SETTINGS.copy()
                if "theme" in data:
                    data["settings"]["theme"] = data["theme"]
            
            # Fill in any missing default settings
            for key, val in DEFAULT_SETTINGS.items():
                if key not in data["settings"]:
                    data["settings"][key] = val

            # 2. Backport legacy scores to new stats structure if missing
            if "stats" not in data or not isinstance(data["stats"], dict):
                data["stats"] = {}
            
            if "scores" in data and isinstance(data["scores"], dict):
                for player, wins in data["scores"].items():
                    if player not in data["stats"]:
                        data["stats"][player] = self._create_empty_stats()
                        data["stats"][player]["wins"] = wins
                        data["stats"][player]["games_played"] = wins

            # 3. Ensure scores and draws exist at root for legacy scripts
            if "scores" not in data:
                data["scores"] = {}
            if "draws" not in data:
                data["draws"] = 0
            if "history" not in data:
                data["history"] = []

            # Save migrated changes back
            self.save_data(data)
            return data

        except (json.JSONDecodeError, ValueError, OSError) as e:
            backup_path = f"{self.filepath}.backup"
            try:
                if os.path.exists(self.filepath):
                    if os.path.exists(backup_path):
                        os.remove(backup_path)
                    os.rename(self.filepath, backup_path)
                messagebox.showwarning(
                    "JSON Error",
                    f"Settings file was corrupted and has been reset.\n"
                    f"A backup of the corrupted file was saved as:\n{os.path.basename(backup_path)}"
                )
            except Exception as backup_err:
                messagebox.showwarning(
                    "Settings Error",
                    f"Settings file was corrupted and has been reset.\n"
                    f"Failed to create backup: {backup_err}"
                )
            self.save_data(default_data)
            return default_data

    def save_data(self, data: Dict[str, Any]) -> bool:
        """Saves data dictionary to scores.json. Returns True on success, False on failure."""
        try:
            with open(self.filepath, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=4)
            return True
        except OSError as e:
            messagebox.showerror("Error", f"Failed to save scores/settings:\n{e}")
            return False

    def _create_empty_stats(self) -> Dict[str, Any]:
        """Returns a dict with empty statistics structure."""
        return {
            "games_played": 0,
            "wins": 0,
            "losses": 0,
            "draws": 0,
            "win_percentage": 0.0,
            "longest_streak": 0,
            "current_streak": 0
        }

    def record_match(
        self, p1: str, p2: str, winner_symbol: Optional[str], mode: str, moves: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        Logs a completed match and updates the statistics for both players.
        Saves changes immediately. Returns the updated data.
        """
        data = self.load_data()
        
        p1 = p1.strip()
        p2 = p2.strip()

        # Initialize stats if they don't exist
        if p1 not in data["stats"]:
            data["stats"][p1] = self._create_empty_stats()
        if p2 not in data["stats"]:
            data["stats"][p2] = self._create_empty_stats()

        # Determine winner/loser
        winner_name = None
        if winner_symbol == "X":
            winner_name = p1
            loser_name = p2
        elif winner_symbol == "O":
            winner_name = p2
            loser_name = p1

        # Update stats
        data["stats"][p1]["games_played"] += 1
        data["stats"][p2]["games_played"] += 1

        if winner_name:
            # Winner update
            data["stats"][winner_name]["wins"] += 1
            data["stats"][winner_name]["current_streak"] += 1
            data["stats"][winner_name]["longest_streak"] = max(
                data["stats"][winner_name]["longest_streak"],
                data["stats"][winner_name]["current_streak"]
            )
            # Loser update
            data["stats"][loser_name]["losses"] += 1
            data["stats"][loser_name]["current_streak"] = 0

            # Update legacy root scores dict
            data["scores"][winner_name] = data["stats"][winner_name]["wins"]
            data["scores"][loser_name] = data["stats"][loser_name]["wins"]
        else:
            # Draw
            data["stats"][p1]["draws"] += 1
            data["stats"][p2]["draws"] += 1
            data["stats"][p1]["current_streak"] = 0
            data["stats"][p2]["current_streak"] = 0
            
            # Update legacy root draws
            data["draws"] = data.get("draws", 0) + 1

        # Recalculate win percentages
        for p in [p1, p2]:
            played = data["stats"][p]["games_played"]
            wins = data["stats"][p]["wins"]
            data["stats"][p]["win_percentage"] = round((wins / played) * 100, 1) if played > 0 else 0.0

        # Log match history
        match_record = {
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "p1": p1,
            "p2": p2,
            "winner": winner_name if winner_name else "Draw",
            "mode": mode,
            "total_moves": len(moves),
            "moves": moves
        }
        data["history"].append(match_record)

        self.save_data(data)
        return data

    def clear_history(self) -> Dict[str, Any]:
        """Clears the match history list while keeping player stats and settings."""
        data = self.load_data()
        data["history"] = []
        self.save_data(data)
        return data

    def reset_all_stats(self) -> Dict[str, Any]:
        """Resets all player stats, history, and legacy scores."""
        data = self.load_data()
        data["scores"] = {}
        data["draws"] = 0
        data["stats"] = {}
        data["history"] = []
        self.save_data(data)
        return data

    def reset_settings_to_default(self) -> Dict[str, Any]:
        """Resets application settings to default constants."""
        data = self.load_data()
        data["settings"] = DEFAULT_SETTINGS.copy()
        self.save_data(data)
        return data

