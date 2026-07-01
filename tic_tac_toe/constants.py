"""
constants.py - Application-wide constants for styling and configurations.
"""

# Game configurations
BOARD_SIZE = 9
GRID_SIZE = 3

WINNING_COMBOS = [
    [0, 1, 2], [3, 4, 5], [6, 7, 8],  # Rows
    [0, 3, 6], [1, 4, 7], [2, 5, 8],  # Columns
    [0, 4, 8], [2, 4, 6]              # Diagonals
]

DEFAULT_P1_NAME = "Player 1"
DEFAULT_P2_NAME = "Player 2"

# Match Modes
MODE_SINGLE = "Single Match"
MODE_BEST_OF_3 = "Best of 3"
MODE_BEST_OF_5 = "Best of 5"

# Sound File Names
SOUND_DIR = "assets"
MOVE_SOUND_NAME = "move.wav"
WIN_SOUND_NAME = "win.wav"
DRAW_SOUND_NAME = "draw.wav"
BGM_SOUND_NAME = "bgm.wav"

# Sound Frequencies & Durations (for programmatic generation)
# Formatted as List of (frequency, duration_ms)
SOUND_CONFIGS = {
    "move": [(587.33, 80)],  # D5 note
    "win": [(523.25, 120), (659.25, 120), (783.99, 120), (1046.50, 300)],  # Arpeggio C-E-G-C
    "draw": [(349.23, 180), (293.66, 350)],  # F4 to D4 descending
    "bgm": [
        (261.63, 250), (329.63, 250), (392.00, 250), (329.63, 250),
        (293.66, 250), (349.23, 250), (440.00, 250), (349.23, 250),
        (329.63, 250), (392.00, 250), (493.88, 250), (392.00, 250),
        (349.23, 500), (392.00, 500)
    ]
}

# Theme Configuration
THEMES = {
    "dark": {
        "bg": "#1a1a2e",             # Deep blue background
        "card_bg": "#16213e",        # Slightly lighter blue container
        "border": "#0f3460",         # Border color
        "fg": "#ffffff",             # Main text color
        "fg_muted": "#a0a0b0",       # Secondary/muted text
        "btn_bg": "#0f3460",         # Button background
        "btn_fg": "#ffffff",         # Button text
        "btn_hover": "#223e63",      # Hover background
        "x_color": "#e94560",        # Coral red for X
        "o_color": "#00d4ff",        # Cyan for O
        "win_bg": "#00ff88",         # Emerald green highlighting for win
        "win_fg": "#1a1a2e"
    },
    "light": {
        "bg": "#f4f6f9",             # Light grey-blue background
        "card_bg": "#ffffff",        # White container
        "border": "#ccd6dd",         # Light grey border
        "fg": "#1a1a2e",             # Dark blue/black text
        "fg_muted": "#5b6b7c",       # Muted grey text
        "btn_bg": "#e1e8ed",         # Light grey button
        "btn_fg": "#1a1a2e",         # Dark button text
        "btn_hover": "#d1dbe0",      # Hover background
        "x_color": "#d82c4e",        # Deep red for X
        "o_color": "#009ccf",        # Vibrant blue for O
        "win_bg": "#00aa66",         # Slightly darker green for win (contrast)
        "win_fg": "#ffffff"
    },
    "cyberpunk": {
        "bg": "#0b0c10",             # Jet Black
        "card_bg": "#1f2833",        # Charcoal Blue
        "border": "#45a29e",         # Dark Teal Accent
        "fg": "#66fcf1",             # Vibrant Cyan Neon
        "fg_muted": "#c5c6c7",       # Muted Grey-Silver
        "btn_bg": "#1f2833",         # Charcoal Button
        "btn_fg": "#66fcf1",         # Cyan Neon text
        "btn_hover": "#45a29e",      # Teal hover
        "x_color": "#ff007f",        # Neon Pink for X
        "o_color": "#66fcf1",        # Cyan for O
        "win_bg": "#39ff14",         # Neon Green for win
        "win_fg": "#0b0c10"          # Dark text on win
    }
}

# Font Configurations (modernized using standard fallback names)
FONTS = {
    "title": ("Segoe UI", 16, "bold"),
    "status": ("Segoe UI", 12, "bold"),
    "scoreboard": ("Segoe UI", 11, "bold"),
    "label": ("Segoe UI", 10),
    "input": ("Segoe UI", 11),
    "button": ("Segoe UI", 10, "bold"),
    "board": ("Segoe UI", 36, "bold"),
    "history": ("Segoe UI", 9)
}

# Default settings dictionary
DEFAULT_SETTINGS = {
    "theme": "dark",
    "sound_effects": True,
    "bgm": False,
    "volume": 0.5,
    "default_mode": "Single Match",
    "default_p1_name": "Player 1",
    "default_p2_name": "Player 2"
}

# Base64 string of a custom 64x64 PNG icon to load dynamically into Tkinter
BASE64_ICON = "iVBORw0KGgoAAAANSUhEUgAAAEAAAABACAYAAACqaXHeAAAB1klEQVR4nO2bO04DMRiEx6N0FIg2B6ChQEGcgXNwDpQy4hycgzMgEAUNB9gWpaAGBekXi/GTJGjtySetsn5tMmP7j3e1Bg5o42oqH19ef6AR1g93Rdpcb8JrjXA1wo+GR7TC+/yiyAimxL+efAsPiX86+/klU8L/zbFRzJx4+4yJn7IJG3ImMCXe8EXm0i2ZwFCD07e6Hl+8TD82xOKXGyfMHatc0rMtiA8FRwuK3EZcqny5vP06dsWur2cw1vs5ka31vGH6TC9zDWLTYOqBrxSmCnMiezCBsYLSaN+6CawV35sJDGX6ImvTXUyBRaLHS8pbgftaB7QCIQ4hDiGOyy2FjX2sw/fNanWTvSEixJlt62YMGzG17f7regYhDiEOIQ4hDiEOIQ4hDiEOIQ4hDiEOIQ4hDiEOIQ4hDiGOs5PDM0FRZqUVD88EO4UQZ4ZOGO6ff+XNr841RsAQEJ/K78qAISMyV040jC9uM+TtSNXrxoAxvuiS+d+VAX+FEId2Yi8P+zstWsGf57F5778s7caFuRuiKVLyVzeOB8m3xdcNjoJcsEuJT8aAHkwIifdxoczxtpKWpkOMsXh/9xhDDcaVWhoJteI3yO8bdChAdueowt5hqPMJTYPrbdMlGKUAAAAASUVORK5CYII="

