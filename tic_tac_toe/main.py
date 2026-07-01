"""
main.py - Entry point for the Tic-Tac-Toe application.
Instantiates the Tkinter event loop, initializes assets, and starts the game.
"""

import os
import tkinter as tk

from .constants import SOUND_CONFIGS, SOUND_DIR
from .ui import TicTacToeUI
from .utils import generate_melody_wav
from .storage import ScoreStorage


def initialize_assets(volume: float = 0.5) -> None:
    """Generates audio files dynamically inside the assets directory if they do not exist."""
    base_dir = os.path.dirname(os.path.abspath(__file__))
    assets_path = os.path.join(base_dir, SOUND_DIR)
    os.makedirs(assets_path, exist_ok=True)

    for name, notes in SOUND_CONFIGS.items():
        filepath = os.path.join(assets_path, f"{name}.wav")
        if not os.path.exists(filepath):
            generate_melody_wav(filepath, notes, volume=volume)


def main() -> None:
    # Load stored settings to retrieve default volume factor
    storage = ScoreStorage()
    data = storage.load_data()
    volume = data.get("settings", {}).get("volume", 0.5)

    # Make sure sound assets are generated with correct volume
    initialize_assets(volume=volume)

    # Create root Tkinter window
    root = tk.Tk()
    
    # Initialize the UI Controller
    TicTacToeUI(root)
    
    # Start the event mainloop
    root.mainloop()


if __name__ == "__main__":
    main()

