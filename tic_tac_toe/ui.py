"""
ui.py - Main GUI implementation for the Tic-Tac-Toe game using Tkinter.
"""

import base64
import csv
import json
import os
from datetime import datetime
from tkinter import filedialog, messagebox, ttk
import tkinter as tk
from typing import Any, Dict, List, Optional, Tuple

from .constants import (
    BASE64_ICON,
    FONTS,
    THEMES,
    DEFAULT_P1_NAME,
    DEFAULT_P2_NAME,
    SOUND_DIR,
    MOVE_SOUND_NAME,
    WIN_SOUND_NAME,
    DRAW_SOUND_NAME,
    BGM_SOUND_NAME,
    SOUND_CONFIGS,
)
from .game import TicTacToeGame
from .storage import ScoreStorage
from .utils import (
    index_to_grid,
    play_bgm,
    stop_bgm,
    play_sfx,
    generate_melody_wav,
    validate_player_names,
)


class TicTacToeUI:
    """Manages the main user interface, widget styling, keyboard shortcuts, and theme application."""

    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Classic Tic-Tac-Toe")
        self.root.resizable(True, True)

        # Initialize Game Engine and Persistent Storage
        self.storage = ScoreStorage()
        self.data = self.storage.load_data()
        self.settings = self.data["settings"]

        # Load active theme
        self.current_theme = self.settings.get("theme", "dark")
        if self.current_theme not in THEMES:
            self.current_theme = "dark"

        # Instantiate core game logic
        # Prefill default player names from settings
        p1_default = self.settings.get("default_p1_name", DEFAULT_P1_NAME)
        p2_default = self.settings.get("default_p2_name", DEFAULT_P2_NAME)
        self.game = TicTacToeGame(p1_default, p2_default)
        self.game.mode = self.settings.get("default_mode", "Single Match")

        # Tkinter Name Variables (with tracers)
        self.p1_var = tk.StringVar(value=self.game.p1_name)
        self.p2_var = tk.StringVar(value=self.game.p2_name)
        self.p1_var.trace_add("write", self.on_names_changed)
        self.p2_var.trace_add("write", self.on_names_changed)

        # Set game mode from stored settings
        self.mode_var = tk.StringVar(value=self.game.mode)

        # Sound assets setup
        self.assets_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), SOUND_DIR)

        # Load base64 window icon
        try:
            self.icon_photo = tk.PhotoImage(data=BASE64_ICON)
            self.root.iconphoto(True, self.icon_photo)
        except Exception:
            pass

        # Build UI layout
        self.create_widgets()
        self.center_window(480, 800)
        self.apply_theme()
        self.bind_shortcuts()
        self.sync_scoreboard()

        # Start BGM if configured
        if self.settings.get("bgm", False):
            self.play_music()

    def center_window(self, width: int, height: int):
        """Centers the Tkinter window on the monitor screen."""
        self.root.update_idletasks()
        screen_w = self.root.winfo_screenwidth()
        screen_h = self.root.winfo_screenheight()
        x = (screen_w // 2) - (width // 2)
        y = (screen_h // 2) - (height // 2)
        self.root.geometry(f"{width}x{height}+{x}+{y}")
        self.root.minsize(440, 720)

    def create_widgets(self):
        """Creates and structures all GUI widgets with a clean grid layout."""
        # Top-level main container
        self.main_container = tk.Frame(self.root)
        self.main_container.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)

        # Configure weights for responsive scaling
        self.main_container.rowconfigure(5, weight=1)  # Expand grid
        self.main_container.columnconfigure(0, weight=1)

        # --- HEADER PANEL ---
        self.header_frame = tk.Frame(self.main_container)
        self.header_frame.grid(row=0, column=0, sticky="ew", pady=(0, 10))
        self.header_frame.columnconfigure(0, weight=1)

        self.title_lbl = tk.Label(
            self.header_frame, text="TIC - TAC - TOE", font=FONTS["title"]
        )
        self.title_lbl.grid(row=0, column=0, sticky="w")

        # Top Button panel
        self.top_btn_frame = tk.Frame(self.header_frame)
        self.top_btn_frame.grid(row=0, column=1, sticky="e")

        self.settings_btn = tk.Button(
            self.top_btn_frame, text="⚙ Settings",
            font=FONTS["button"], relief=tk.FLAT, cursor="hand2", command=self.open_settings
        )
        self.settings_btn.pack(side=tk.LEFT, padx=3)

        self.stats_btn = tk.Button(
            self.top_btn_frame, text="📊 Stats & History",
            font=FONTS["button"], relief=tk.FLAT, cursor="hand2", command=self.open_stats
        )
        self.stats_btn.pack(side=tk.LEFT, padx=3)

        # --- MATCH MODE CONTROLS ---
        self.mode_frame = tk.Frame(self.main_container)
        self.mode_frame.grid(row=1, column=0, sticky="ew", pady=5)
        self.mode_frame.columnconfigure(1, weight=1)

        self.mode_lbl = tk.Label(self.mode_frame, text="Game Mode:", font=FONTS["label"])
        self.mode_lbl.grid(row=0, column=0, sticky="w", padx=(0, 10))

        self.mode_radio_frame = tk.Frame(self.mode_frame)
        self.mode_radio_frame.grid(row=0, column=1, sticky="w")

        for idx, mode in enumerate(["Single Match", "Best of 3", "Best of 5"]):
            btn = tk.Radiobutton(
                self.mode_radio_frame, text=mode, variable=self.mode_var, value=mode,
                font=FONTS["label"], cursor="hand2", command=self.change_mode
            )
            btn.pack(side=tk.LEFT, padx=5)

        self.divider1 = tk.Frame(self.main_container, height=2)
        self.divider1.grid(row=2, column=0, sticky="ew", pady=5)

        # --- PLAYER INFO SECTION ---
        self.names_frame = tk.Frame(self.main_container)
        self.names_frame.grid(row=3, column=0, sticky="ew", pady=5)
        for i in range(4):
            self.names_frame.columnconfigure(i, weight=1)

        # Player 1 entry
        self.p1_label = tk.Label(self.names_frame, text="Player 1 (X):", font=FONTS["label"])
        self.p1_label.grid(row=0, column=0, sticky="w", padx=(0, 5), pady=2)
        self.p1_entry = tk.Entry(
            self.names_frame, textvariable=self.p1_var, font=FONTS["input"],
            relief=tk.FLAT, highlightthickness=1
        )
        self.p1_entry.grid(row=0, column=1, sticky="ew", padx=(0, 15), pady=2)

        # Player 2 entry
        self.p2_label = tk.Label(self.names_frame, text="Player 2 (O):", font=FONTS["label"])
        self.p2_label.grid(row=0, column=2, sticky="w", padx=(0, 5), pady=2)
        self.p2_entry = tk.Entry(
            self.names_frame, textvariable=self.p2_var, font=FONTS["input"],
            relief=tk.FLAT, highlightthickness=1
        )
        self.p2_entry.grid(row=0, column=3, sticky="ew", pady=2)

        # --- STATUS BAR ---
        self.status_lbl = tk.Label(
            self.main_container, text=f"{self.game.p1_name}'s turn (X)",
            font=FONTS["status"], pady=10
        )
        self.status_lbl.grid(row=4, column=0, sticky="ew")

        # --- BOARD FRAME ---
        self.board_outer = tk.Frame(self.main_container, padx=4, pady=4)
        self.board_outer.grid(row=5, column=0, sticky="nsew", pady=10)
        self.board_outer.rowconfigure(0, weight=1)
        self.board_outer.columnconfigure(0, weight=1)

        self.board_inner = tk.Frame(self.board_outer)
        self.board_inner.grid(row=0, column=0, sticky="nsew")
        for i in range(3):
            self.board_inner.rowconfigure(i, weight=1)
            self.board_inner.columnconfigure(i, weight=1)

        # Board grid buttons
        self.board_buttons = []
        for i in range(9):
            btn = tk.Button(
                self.board_inner, text="", font=FONTS["board"],
                relief=tk.FLAT, borderwidth=0,
                cursor="hand2", highlightthickness=3
            )
            btn.grid(row=i // 3, column=i % 3, padx=4, pady=4, sticky="nsew")
            
            # Setup events for hover effects, keyboard focus, and click
            btn.bind("<Enter>", lambda event, idx=i: self.on_btn_enter(event, idx))
            btn.bind("<Leave>", lambda event, idx=i: self.on_btn_leave(event, idx))
            
            # Keyboard navigation links
            btn.bind("<Up>", lambda event, idx=i: self.navigate_focus(idx, -3))
            btn.bind("<Down>", lambda event, idx=i: self.navigate_focus(idx, 3))
            btn.bind("<Left>", lambda event, idx=i: self.navigate_focus(idx, -1))
            btn.bind("<Right>", lambda event, idx=i: self.navigate_focus(idx, 1))
            
            # Return/Space click triggers
            btn.bind("<Return>", lambda event, idx=i: self.handle_board_click(idx))
            btn.bind("<space>", lambda event, idx=i: self.handle_board_click(idx))
            
            btn.config(command=lambda idx=i: self.handle_board_click(idx))
            self.board_buttons.append(btn)

        # --- SCORE BOARD PANEL ---
        self.scoreboard_frame = tk.Frame(self.main_container, pady=10)
        self.scoreboard_frame.grid(row=6, column=0, sticky="ew")
        for i in range(3):
            self.scoreboard_frame.columnconfigure(i, weight=1)

        # Columns for premium score visualization
        self.p1_score_frame = tk.Frame(self.scoreboard_frame)
        self.p1_score_frame.grid(row=0, column=0, sticky="nsew")
        self.p1_score_title = tk.Label(self.p1_score_frame, text=self.game.p1_name, font=FONTS["label"])
        self.p1_score_title.pack()
        self.p1_score_val = tk.Label(self.p1_score_frame, text="0", font=("Segoe UI", 20, "bold"))
        self.p1_score_val.pack()

        self.draws_score_frame = tk.Frame(self.scoreboard_frame)
        self.draws_score_frame.grid(row=0, column=1, sticky="nsew")
        self.draws_score_title = tk.Label(self.draws_score_frame, text="Draws", font=FONTS["label"])
        self.draws_score_title.pack()
        self.draws_score_val = tk.Label(self.draws_score_frame, text="0", font=("Segoe UI", 20, "bold"))
        self.draws_score_val.pack()

        self.p2_score_frame = tk.Frame(self.scoreboard_frame)
        self.p2_score_frame.grid(row=0, column=2, sticky="nsew")
        self.p2_score_title = tk.Label(self.p2_score_frame, text=self.game.p2_name, font=FONTS["label"])
        self.p2_score_title.pack()
        self.p2_score_val = tk.Label(self.p2_score_frame, text="0", font=("Segoe UI", 20, "bold"))
        self.p2_score_val.pack()

        # Small Subtext for active series score
        self.series_score_lbl = tk.Label(self.main_container, text="", font=FONTS["scoreboard"])
        self.series_score_lbl.grid(row=7, column=0, sticky="ew", pady=(0, 5))

        self.divider2 = tk.Frame(self.main_container, height=2)
        self.divider2.grid(row=8, column=0, sticky="ew", pady=5)

        # --- CONTROL COMMAND BUTTONS ---
        self.controls_frame = tk.Frame(self.main_container)
        self.controls_frame.grid(row=9, column=0, sticky="ew", pady=(5, 0))
        for i in range(3):
            self.controls_frame.columnconfigure(i, weight=1)

        self.undo_btn = tk.Button(
            self.controls_frame, text="Undo Move", font=FONTS["button"],
            relief=tk.FLAT, cursor="hand2", command=self.handle_undo
        )
        self.undo_btn.grid(row=0, column=0, sticky="ew", padx=3)

        self.new_match_btn = tk.Button(
            self.controls_frame, text="New Match", font=FONTS["button"],
            relief=tk.FLAT, cursor="hand2", command=self.handle_new_match
        )
        self.new_match_btn.grid(row=0, column=1, sticky="ew", padx=3)

        self.reset_btn = tk.Button(
            self.controls_frame, text="Reset Scores", font=FONTS["button"],
            relief=tk.FLAT, cursor="hand2", command=self.handle_reset_scores
        )
        self.reset_btn.grid(row=0, column=2, sticky="ew", padx=3)

    def bind_shortcuts(self):
        """Binds global hotkeys for gameplay efficiency."""
        self.root.bind("<Control-z>", lambda e: self.handle_undo())
        self.root.bind("<Control-Z>", lambda e: self.handle_undo())
        self.root.bind("<Control-r>", lambda e: self.handle_new_match())
        self.root.bind("<Control-R>", lambda e: self.handle_new_match())
        self.root.bind("<Control-comma>", lambda e: self.open_settings())

    def navigate_focus(self, idx: int, offset: int):
        """Moves keyboard focus inside the 3x3 board based on arrow key directions."""
        target_idx = idx + offset
        # Prevent wraps across grid edges on Left/Right
        if offset == -1 and idx % 3 == 0:
            return
        if offset == 1 and idx % 3 == 2:
            return
        if 0 <= target_idx < 9:
            self.board_buttons[target_idx].focus_set()

    # --- UI THEMING ---

    def apply_theme(self):
        """Refreshes color variables and applies the styling configuration recursively to all widgets."""
        theme = THEMES[self.current_theme]
        
        # Base backgrounds
        self.root.config(bg=theme["bg"])
        self.main_container.config(bg=theme["bg"])
        self.header_frame.config(bg=theme["bg"])
        self.top_btn_frame.config(bg=theme["bg"])
        self.mode_frame.config(bg=theme["bg"])
        self.mode_radio_frame.config(bg=theme["bg"])
        self.names_frame.config(bg=theme["bg"])
        self.scoreboard_frame.config(bg=theme["bg"])
        self.p1_score_frame.config(bg=theme["bg"])
        self.draws_score_frame.config(bg=theme["bg"])
        self.p2_score_frame.config(bg=theme["bg"])
        self.controls_frame.config(bg=theme["bg"])
        self.board_outer.config(bg=theme["border"])
        self.board_inner.config(bg=theme["border"])

        # Title and Labels
        self.title_lbl.config(fg=theme["fg"], bg=theme["bg"])
        self.mode_lbl.config(fg=theme["fg_muted"], bg=theme["bg"])
        self.p1_label.config(fg=theme["fg_muted"], bg=theme["bg"])
        self.p2_label.config(fg=theme["fg_muted"], bg=theme["bg"])
        self.p1_score_title.config(fg=theme["fg_muted"], bg=theme["bg"])
        self.draws_score_title.config(fg=theme["fg_muted"], bg=theme["bg"])
        self.p2_score_title.config(fg=theme["fg_muted"], bg=theme["bg"])
        self.p1_score_val.config(fg=theme["x_color"], bg=theme["bg"])
        self.draws_score_val.config(fg=theme["fg"], bg=theme["bg"])
        self.p2_score_val.config(fg=theme["o_color"], bg=theme["bg"])
        self.series_score_lbl.config(fg=theme["fg_muted"], bg=theme["bg"])

        # Dividers
        self.divider1.config(bg=theme["border"])
        self.divider2.config(bg=theme["border"])

        # Input entries
        for entry in [self.p1_entry, self.p2_entry]:
            entry.config(
                bg=theme["card_bg"], fg=theme["fg"],
                insertbackground=theme["fg"],
                highlightbackground=theme["border"],
                highlightcolor=theme["x_color"]
            )

        # Radio buttons
        for child in self.mode_radio_frame.winfo_children():
            if isinstance(child, tk.Radiobutton):
                child.config(
                    bg=theme["bg"], fg=theme["fg"],
                    activebackground=theme["bg"], activeforeground=theme["fg"],
                    selectcolor=theme["card_bg"]
                )

        # Status indicator
        self.status_lbl.config(bg=theme["bg"])
        self.update_status_style()

        # Board grid cells
        for idx, btn in enumerate(self.board_buttons):
            symbol = self.game.board[idx]
            fg_color = theme["fg"]
            if symbol == "X":
                fg_color = theme["x_color"]
            elif symbol == "O":
                fg_color = theme["o_color"]

            if self.game.game_over and idx in self.game.winning_line:
                btn.config(
                    bg=theme["win_bg"], fg=theme["win_fg"],
                    activebackground=theme["win_bg"]
                )
            else:
                btn.config(
                    bg=theme["card_bg"], fg=fg_color,
                    activebackground=theme["btn_hover"],
                    highlightbackground=theme["border"],
                    highlightcolor=theme["fg"]  # Highlighting on keyboard focus
                )

        # Controls and Header buttons
        header_btns = [self.settings_btn, self.stats_btn]
        control_btns = [self.undo_btn, self.new_match_btn, self.reset_btn]
        
        for btn in header_btns + control_btns:
            btn.config(
                bg=theme["btn_bg"], fg=theme["btn_fg"],
                activebackground=theme["btn_hover"], activeforeground=theme["fg"]
            )

        # Sync scoreboard labels
        self.sync_scoreboard()

    def update_status_style(self):
        """Styles status labels according to the current player or game resolution."""
        theme = THEMES[self.current_theme]
        fg_color = theme["fg"]

        if self.game.game_over:
            winner, _ = self.game.check_winner()
            if winner:
                fg_color = theme["win_bg"] if self.current_theme == "light" else "#00ff88"
            else:
                fg_color = "#ffa500"  # Gold for Draw
        else:
            current_symbol = self.game.current_player
            fg_color = theme["x_color"] if current_symbol == "X" else theme["o_color"]

        self.status_lbl.config(fg=fg_color)

    def on_btn_enter(self, event, idx: int):
        """Triggers grid color highlight on mouse hover."""
        if not self.game.board[idx] and not self.game.game_over and not self.game.series_over:
            theme = THEMES[self.current_theme]
            event.widget.config(bg=theme["btn_hover"])

    def on_btn_leave(self, event, idx: int):
        """Restores grid color when mouse hover departs."""
        if not self.game.board[idx] and not self.game.game_over and not self.game.series_over:
            theme = THEMES[self.current_theme]
            event.widget.config(bg=theme["card_bg"])

    # --- GAMEPLAY LOGIC TRIGGERS ---

    def handle_board_click(self, idx: int):
        """Processes clicking a board slot."""
        if self.game.board[idx] != "" or self.game.game_over or self.game.series_over:
            return

        p1 = self.p1_var.get().strip()
        p2 = self.p2_var.get().strip()
        valid, msg = validate_player_names(p1, p2)
        if not valid:
            messagebox.showwarning("Warning", msg)
            return

        # Double check entries are locked when game is playing
        self.p1_entry.config(state=tk.DISABLED)
        self.p2_entry.config(state=tk.DISABLED)

        # Disable widget briefly
        self.board_buttons[idx].config(state=tk.DISABLED)

        # Apply move in the engine
        res = self.game.make_move(idx)
        if not res.get("success", False):
            self.board_buttons[idx].config(state=tk.NORMAL)
            return

        # Play move sound effect
        self.play_sound("move")

        # Render placed symbol
        theme = THEMES[self.current_theme]
        symbol = res["symbol"]
        color = theme["x_color"] if symbol == "X" else theme["o_color"]
        self.board_buttons[idx].config(text=symbol, fg=color, state=tk.NORMAL)

        # Evaluate round results
        if res["event"] == "win":
            # Highlight winner path with flashing animation
            self.flash_win_cells(res["winning_line"])

            # Record round data in storage (we serialize moves as standard index offsets)
            # Create move history log format
            moves_log = [{"idx": m[0], "symbol": m[1], "player": m[2]} for m in self.game.history]
            
            # Update database record
            self.data = self.storage.record_match(p1, p2, res["winner"], self.game.mode, moves_log)
            self.sync_scoreboard()

            # Play victory SFX
            self.play_sound("win")

            # Check if match series completed
            if res.get("series_winner"):
                winner_name = p1 if res["series_winner"] == "X" else p2
                messagebox.showinfo("Match Series Won! 🎉", f"Congratulations!\n\n{winner_name} has won the match series!")
                self.status_lbl.config(text=f"{winner_name} Wins the Match Series! 🎉")
            else:
                self.status_lbl.config(text=f"{res['player_name']} wins this round! 🎉")
                
            self.update_status_style()
            self.disable_board_ui()

        elif res["event"] == "draw":
            # Record draws
            moves_log = [{"idx": m[0], "symbol": m[1], "player": m[2]} for m in self.game.history]
            self.data = self.storage.record_match(p1, p2, None, self.game.mode, moves_log)
            self.sync_scoreboard()

            # Play draw SFX
            self.play_sound("draw")

            self.status_lbl.config(text="It's a draw this round! 🤝")
            self.update_status_style()
            self.disable_board_ui()

        else:
            # Continue turns
            next_name = res["next_player_name"]
            next_sym = res["next_player"]
            self.status_lbl.config(text=f"{next_name}'s turn ({next_sym})")
            self.update_status_style()

    def flash_win_cells(self, cells: List[int], state: bool = True, count: int = 0):
        """Alternates colors of the winning board cells to create a smooth victory flash effect."""
        if not self.game.game_over:
            return  # Animation interrupted by round reset

        theme = THEMES[self.current_theme]
        win_bg = theme["win_bg"]
        card_bg = theme["card_bg"]
        win_fg = theme["win_fg"]
        fg_color = theme["fg"]

        current_bg = win_bg if state else card_bg
        current_fg = win_fg if state else fg_color

        for idx in cells:
            symbol = self.game.board[idx]
            symbol_color = current_fg
            if not state:
                symbol_color = theme["x_color"] if symbol == "X" else theme["o_color"]
            
            self.board_buttons[idx].config(bg=current_bg, fg=symbol_color)

        if count < 6:  # Flash 3 times
            self.root.after(250, lambda: self.flash_win_cells(cells, not state, count + 1))

    def handle_undo(self):
        """Reverts the last active move and swaps players back."""
        res = self.game.undo_last_move()
        if not res.get("success", False):
            return

        # Restore button aesthetic
        idx = res["undone_index"]
        theme = THEMES[self.current_theme]
        self.board_buttons[idx].config(text="", bg=theme["card_bg"], fg=theme["fg"])

        # Restore state labels
        next_name = res["next_player_name"]
        next_sym = res["next_player"]
        self.status_lbl.config(text=f"{next_name}'s turn ({next_sym})")
        self.update_status_style()

        # Unlock name entries if board is empty
        if self.game.move_count == 0:
            self.p1_entry.config(state=tk.NORMAL)
            self.p2_entry.config(state=tk.NORMAL)

    def handle_new_match(self):
        """Clears board layout for subsequent rounds while holding series scores."""
        if self.game.series_over:
            self.game.reset_full_match()
        else:
            self.game.reset_round()

        # Clear buttons
        theme = THEMES[self.current_theme]
        for btn in self.board_buttons:
            btn.config(text="", bg=theme["card_bg"], state=tk.NORMAL)

        # Reset name entry states
        self.p1_entry.config(state=tk.NORMAL)
        self.p2_entry.config(state=tk.NORMAL)

        # Reset active status label
        p1 = self.p1_var.get().strip() or DEFAULT_P1_NAME
        self.status_lbl.config(text=f"{p1}'s turn (X)")
        self.update_status_style()

        # Sync scores
        self.sync_scoreboard()

    def handle_reset_scores(self):
        """Clears active series scores and triggers new match round."""
        self.game.reset_full_match()
        self.handle_new_match()

    def change_mode(self):
        """Transitions game rounds to alternate Best-of-N rules."""
        selected_mode = self.mode_var.get()
        self.game.set_mode(selected_mode)
        self.handle_new_match()

    def on_names_changed(self, *args):
        """Syncs active player names dynamically when input entries are edited."""
        p1 = self.p1_var.get().strip()
        p2 = self.p2_var.get().strip()

        valid, _ = validate_player_names(p1, p2)
        if valid:
            self.game.update_player_names(p1, p2)
            
            # Sync scores widget titles
            self.p1_score_title.config(text=p1)
            self.p2_score_title.config(text=p2)

            if not self.game.game_over:
                current_sym = self.game.current_player
                current_name = p1 if current_sym == "X" else p2
                self.status_lbl.config(text=f"{current_name}'s turn ({current_sym})")
                self.update_status_style()

            self.sync_scoreboard()

    def sync_scoreboard(self):
        """Syncs and displays lifetime scores and ongoing match series scores."""
        p1 = self.p1_var.get().strip() or DEFAULT_P1_NAME
        p2 = self.p2_var.get().strip() or DEFAULT_P2_NAME

        # 1. Lifetime scores (read from DB)
        stats = self.data.get("stats", {})
        p1_wins = stats.get(p1, {}).get("wins", 0)
        p2_wins = stats.get(p2, {}).get("wins", 0)
        draws = self.data.get("draws", 0)

        self.p1_score_val.config(text=str(p1_wins))
        self.p2_score_val.config(text=str(p2_wins))
        self.draws_score_val.config(text=str(draws))

        # 2. Series Scores
        if self.game.mode == "Single Match":
            self.series_score_lbl.config(text="Mode: Single Match")
        else:
            x_wins = self.game.series_scores["X"]
            o_wins = self.game.series_scores["O"]
            target = self.game.get_series_target()
            self.series_score_lbl.config(
                text=f"Series ({self.game.mode}): {p1} {x_wins} - {o_wins} {p2} (Target: {target} wins)"
            )

    def disable_board_ui(self):
        """Disables grid cells after matches end."""
        for btn in self.board_buttons:
            btn.config(state=tk.DISABLED)

    # --- AUDIO ENGINE INTERACTION ---

    def play_sound(self, name: str):
        """Invokes cross-platform sound playback with BGM concurrency handles."""
        if not self.settings.get("sound_effects", True):
            return

        sound_file = ""
        if name == "move":
            sound_file = os.path.join(self.assets_dir, MOVE_SOUND_NAME)
        elif name == "win":
            sound_file = os.path.join(self.assets_dir, WIN_SOUND_NAME)
        elif name == "draw":
            sound_file = os.path.join(self.assets_dir, DRAW_SOUND_NAME)

        bgm_active = self.settings.get("bgm", False)
        notes = SOUND_CONFIGS.get(name, [])
        play_sfx(sound_file, notes, bgm_active=bgm_active)

    def play_music(self):
        """Triggers looping background music playback."""
        bgm_file = os.path.join(self.assets_dir, BGM_SOUND_NAME)
        play_bgm(bgm_file)

    def stop_music(self):
        """Stops ongoing background music."""
        stop_bgm()

    def regenerate_audio_files(self):
        """Regenerates sound asset WAVs programmatically to scale to settings volume changes."""
        vol = self.settings.get("volume", 0.5)
        for name, notes in SOUND_CONFIGS.items():
            filepath = os.path.join(self.assets_dir, f"{name}.wav")
            generate_melody_wav(filepath, notes, volume=vol)

    # --- SETTINGS DIALOG (Toplevel) ---

    def open_settings(self):
        """Launches the settings configurator window."""
        SettingsDialog(self)

    # --- STATISTICS & HISTORY DIALOG (Toplevel) ---

    def open_stats(self):
        """Launches the detailed player stats and history tables window."""
        StatsHistoryDialog(self)


class SettingsDialog(tk.Toplevel):
    """Dedicated Settings window modal."""

    def __init__(self, parent: TicTacToeUI):
        super().__init__(parent.root)
        self.parent = parent
        self.title("Settings")
        self.geometry("400x520")
        self.resizable(False, False)
        self.grab_set()  # Modal window block

        # Ensure correct window icon is inherited
        try:
            self.iconphoto(True, parent.icon_photo)
        except Exception:
            pass

        # Apply themes to Dialog
        self.theme = THEMES[parent.current_theme]
        self.config(bg=self.theme["bg"])

        self.create_widgets()
        self.center_dialog()

    def center_dialog(self):
        """Centers settings window relative to parent."""
        self.update_idletasks()
        parent_geom = self.parent.root.geometry().split("+")
        parent_x = int(parent_geom[1])
        parent_y = int(parent_geom[2])
        w = self.winfo_width()
        h = self.winfo_height()
        x = parent_x + (self.parent.root.winfo_width() // 2) - (w // 2)
        y = parent_y + (self.parent.root.winfo_height() // 2) - (h // 2)
        self.geometry(f"+{x}+{y}")

    def create_widgets(self):
        """Draws settings widgets inside modal container."""
        container = tk.Frame(self, bg=self.theme["bg"], padx=20, pady=20)
        container.pack(fill=tk.BOTH, expand=True)

        # Title
        tk.Label(
            container, text="SETTINGS", font=("Segoe UI", 14, "bold"),
            fg=self.theme["fg"], bg=self.theme["bg"]
        ).pack(anchor="w", pady=(0, 15))

        # --- Theme Dropdown ---
        tk.Label(
            container, text="Visual Theme:", font=FONTS["label"],
            fg=self.theme["fg_muted"], bg=self.theme["bg"]
        ).pack(anchor="w", pady=(5, 2))

        self.theme_var = tk.StringVar(value=self.parent.current_theme)
        theme_selector = ttk.Combobox(
            container, textvariable=self.theme_var, values=list(THEMES.keys()),
            state="readonly", font=FONTS["input"]
        )
        theme_selector.pack(fill=tk.X, pady=(0, 10))
        theme_selector.bind("<<ComboboxSelected>>", self.on_theme_changed)

        # --- Sound Checkboxes ---
        self.sfx_var = tk.BooleanVar(value=self.parent.settings.get("sound_effects", True))
        sfx_chk = tk.Checkbutton(
            container, text="Enable Sound Effects (SFX)", variable=self.sfx_var,
            font=FONTS["label"], fg=self.theme["fg"], bg=self.theme["bg"],
            activebackground=self.theme["bg"], activeforeground=self.theme["fg"],
            selectcolor=self.theme["card_bg"], command=self.on_settings_modified
        )
        sfx_chk.pack(anchor="w", pady=5)

        self.bgm_var = tk.BooleanVar(value=self.parent.settings.get("bgm", False))
        bgm_chk = tk.Checkbutton(
            container, text="Enable Background Music (BGM)", variable=self.bgm_var,
            font=FONTS["label"], fg=self.theme["fg"], bg=self.theme["bg"],
            activebackground=self.theme["bg"], activeforeground=self.theme["fg"],
            selectcolor=self.theme["card_bg"], command=self.on_bgm_toggled
        )
        bgm_chk.pack(anchor="w", pady=5)

        # --- Volume Slider ---
        tk.Label(
            container, text="Sound & Music Volume:", font=FONTS["label"],
            fg=self.theme["fg_muted"], bg=self.theme["bg"]
        ).pack(anchor="w", pady=(10, 2))

        self.vol_var = tk.DoubleVar(value=self.parent.settings.get("volume", 0.5) * 100)
        vol_scale = tk.Scale(
            container, from_=0, to=100, orient=tk.HORIZONTAL, variable=self.vol_var,
            bg=self.theme["bg"], fg=self.theme["fg"], highlightthickness=0,
            troughcolor=self.theme["card_bg"], activebackground=self.theme["border"]
        )
        vol_scale.pack(fill=tk.X, pady=(0, 10))
        vol_scale.bind("<ButtonRelease-1>", self.on_volume_changed)

        # --- Default game configurations ---
        tk.Label(
            container, text="Default Game Mode:", font=FONTS["label"],
            fg=self.theme["fg_muted"], bg=self.theme["bg"]
        ).pack(anchor="w", pady=(10, 2))

        self.mode_var = tk.StringVar(value=self.parent.settings.get("default_mode", "Single Match"))
        mode_selector = ttk.Combobox(
            container, textvariable=self.mode_var, values=["Single Match", "Best of 3", "Best of 5"],
            state="readonly", font=FONTS["input"]
        )
        mode_selector.pack(fill=tk.X, pady=(0, 10))

        # Default Names
        tk.Label(
            container, text="Default Player 1 Name:", font=FONTS["label"],
            fg=self.theme["fg_muted"], bg=self.theme["bg"]
        ).pack(anchor="w", pady=(5, 2))
        self.p1_name_var = tk.StringVar(value=self.parent.settings.get("default_p1_name", DEFAULT_P1_NAME))
        self.p1_entry = tk.Entry(container, textvariable=self.p1_name_var, font=FONTS["input"])
        self.p1_entry.pack(fill=tk.X, pady=(0, 10))

        tk.Label(
            container, text="Default Player 2 Name:", font=FONTS["label"],
            fg=self.theme["fg_muted"], bg=self.theme["bg"]
        ).pack(anchor="w", pady=(5, 2))
        self.p2_name_var = tk.StringVar(value=self.parent.settings.get("default_p2_name", DEFAULT_P2_NAME))
        self.p2_entry = tk.Entry(container, textvariable=self.p2_name_var, font=FONTS["input"])
        self.p2_entry.pack(fill=tk.X, pady=(0, 15))

        # Bottom Button Panel
        btn_frame = tk.Frame(container, bg=self.theme["bg"])
        btn_frame.pack(fill=tk.X, side=tk.BOTTOM)

        reset_btn = tk.Button(
            btn_frame, text="Reset Defaults", font=FONTS["button"],
            bg=self.theme["btn_bg"], fg=self.theme["btn_fg"],
            activebackground=self.theme["btn_hover"], activeforeground=self.theme["fg"],
            relief=tk.FLAT, cursor="hand2", command=self.reset_settings
        )
        reset_btn.pack(side=tk.LEFT)

        save_btn = tk.Button(
            btn_frame, text="Save & Close", font=FONTS["button"],
            bg=self.theme["x_color"], fg="white",
            activebackground=self.theme["btn_hover"], activeforeground=self.theme["fg"],
            relief=tk.FLAT, cursor="hand2", command=self.save_and_close
        )
        save_btn.pack(side=tk.RIGHT)

        # Style Comboboxes for dark/light themes
        style = ttk.Style()
        style.theme_use("clam")
        style.configure(
            "TCombobox",
            fieldbackground=self.theme["card_bg"],
            background=self.theme["btn_bg"],
            foreground=self.theme["fg"],
            arrowcolor=self.theme["fg"]
        )

    def on_theme_changed(self, event=None):
        """Updates main and settings theme instantly."""
        theme_name = self.theme_var.get()
        self.parent.current_theme = theme_name
        self.parent.apply_theme()
        
        # Redraw settings style
        self.theme = THEMES[theme_name]
        self.config(bg=self.theme["bg"])
        for widget in self.winfo_children():
            widget.destroy()
        self.create_widgets()

    def on_volume_changed(self, event=None):
        """Regenerates WAV sound files instantly when slider changes."""
        self.parent.settings["volume"] = self.vol_var.get() / 100.0
        self.parent.regenerate_audio_files()
        
        # If BGM is running, restart it to apply new volume factor
        if self.bgm_var.get():
            self.parent.stop_music()
            self.parent.play_music()

    def on_bgm_toggled(self):
        """Starts/Stops BGM loops instantly."""
        val = self.bgm_var.get()
        self.parent.settings["bgm"] = val
        if val:
            self.parent.play_music()
        else:
            self.parent.stop_music()

    def on_settings_modified(self):
        """Refreshes parameters in memory."""
        self.parent.settings["sound_effects"] = self.sfx_var.get()

    def reset_settings(self):
        """Resets all settings in parent storage, then closes settings window."""
        confirm = messagebox.askyesno("Confirm Reset", "Reset settings to defaults?")
        if confirm:
            self.parent.data = self.parent.storage.reset_settings_to_default()
            self.parent.settings = self.parent.data["settings"]
            self.parent.current_theme = self.parent.settings["theme"]
            self.parent.apply_theme()
            self.parent.stop_music()
            self.destroy()

    def save_and_close(self):
        """Saves current input names, theme, sound, and mode preferences to disk."""
        p1_name = self.p1_name_var.get().strip()
        p2_name = self.p2_name_var.get().strip()

        valid, err = validate_player_names(p1_name, p2_name)
        if not valid:
            messagebox.showwarning("Warning", err)
            return

        self.parent.settings["default_p1_name"] = p1_name
        self.parent.settings["default_p2_name"] = p2_name
        self.parent.settings["default_mode"] = self.mode_var.get()
        self.parent.settings["theme"] = self.theme_var.get()
        self.parent.settings["sound_effects"] = self.sfx_var.get()
        self.parent.settings["bgm"] = self.bgm_var.get()
        self.parent.settings["volume"] = self.vol_var.get() / 100.0

        # Save dictionary
        self.parent.storage.save_data(self.parent.data)
        
        # Apply name updates to main UI entries if game not started
        if self.parent.game.move_count == 0:
            self.parent.p1_var.set(p1_name)
            self.parent.p2_var.set(p2_name)
            self.parent.mode_var.set(self.mode_var.get())
            self.parent.change_mode()

        self.destroy()


class StatsHistoryDialog(tk.Toplevel):
    """Modal displaying Lifetime statistics tables and completed matches lists."""

    def __init__(self, parent: TicTacToeUI):
        super().__init__(parent.root)
        self.parent = parent
        self.title("Statistics & History")
        self.geometry("700x550")
        self.resizable(True, True)
        self.grab_set()

        # Inherit window icon
        try:
            self.iconphoto(True, parent.icon_photo)
        except Exception:
            pass

        self.theme = THEMES[parent.current_theme]
        self.config(bg=self.theme["bg"])

        # Simple navigation states: 'stats' or 'history'
        self.active_tab = "stats"

        self.create_widgets()
        self.center_dialog()

    def center_dialog(self):
        """Centers stats window relative to parent."""
        self.update_idletasks()
        parent_geom = self.parent.root.geometry().split("+")
        parent_x = int(parent_geom[1])
        parent_y = int(parent_geom[2])
        w = self.winfo_width()
        h = self.winfo_height()
        x = parent_x + (self.parent.root.winfo_width() // 2) - (w // 2)
        y = parent_y + (self.parent.root.winfo_height() // 2) - (h // 2)
        self.geometry(f"+{x}+{y}")

    def create_widgets(self):
        """Draws visual elements of stats/history panel."""
        # Top tab switcher buttons
        tab_btn_frame = tk.Frame(self, bg=self.theme["bg"], pady=10)
        tab_btn_frame.pack(fill=tk.X)

        self.tab_stats_btn = tk.Button(
            tab_btn_frame, text="Player Statistics", font=FONTS["button"],
            relief=tk.FLAT, cursor="hand2", command=lambda: self.switch_tab("stats")
        )
        self.tab_stats_btn.pack(side=tk.LEFT, padx=10, expand=True, fill=tk.X)

        self.tab_hist_btn = tk.Button(
            tab_btn_frame, text="Match History Log", font=FONTS["button"],
            relief=tk.FLAT, cursor="hand2", command=lambda: self.switch_tab("history")
        )
        self.tab_hist_btn.pack(side=tk.LEFT, padx=10, expand=True, fill=tk.X)

        # Inner container representing selected frame
        self.inner_container = tk.Frame(self, bg=self.theme["bg"], padx=20, pady=10)
        self.inner_container.pack(fill=tk.BOTH, expand=True)

        # Bottom Command bar
        self.cmd_frame = tk.Frame(self, bg=self.theme["bg"], padx=20, pady=15)
        self.cmd_frame.pack(fill=tk.X, side=tk.BOTTOM)

        # Save reference of close button so we can draw other features conditionally
        self.close_btn = tk.Button(
            self.cmd_frame, text="Close", font=FONTS["button"],
            bg=self.theme["btn_bg"], fg=self.theme["btn_fg"],
            activebackground=self.theme["btn_hover"], activeforeground=self.theme["fg"],
            relief=tk.FLAT, cursor="hand2", command=self.destroy
        )
        self.close_btn.pack(side=tk.RIGHT)

        # Initialize default view
        self.switch_tab("stats")

    def switch_tab(self, tab: str):
        """Switches display inside central layout frame."""
        self.active_tab = tab
        
        # Color selected tab button
        theme = self.theme
        if tab == "stats":
            self.tab_stats_btn.config(bg=theme["x_color"], fg="white")
            self.tab_hist_btn.config(bg=theme["btn_bg"], fg=theme["btn_fg"])
        else:
            self.tab_hist_btn.config(bg=theme["x_color"], fg="white")
            self.tab_stats_btn.config(bg=theme["btn_bg"], fg=theme["btn_fg"])

        # Re-render container widgets
        for widget in self.inner_container.winfo_children():
            widget.destroy()

        # Delete any custom buttons from previous tab in the command bar except "Close"
        for widget in self.cmd_frame.winfo_children():
            if widget != self.close_btn:
                widget.destroy()

        if tab == "stats":
            self.draw_stats_view()
        else:
            self.draw_history_view()

    def draw_stats_view(self):
        """Draws player statistics list table."""
        # Scrollable canvas for table data
        canvas = tk.Canvas(self.inner_container, bg=self.theme["bg"], highlightthickness=0)
        scrollbar = tk.Scrollbar(self.inner_container, orient=tk.VERTICAL, command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg=self.theme["bg"])

        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # Header titles
        headers = ["Player Name", "Played", "Wins", "Losses", "Draws", "Win %", "Max Streak"]
        for col_idx, text in enumerate(headers):
            scrollable_frame.columnconfigure(col_idx, weight=1)
            lbl = tk.Label(
                scrollable_frame, text=text, font=FONTS["scoreboard"],
                fg=self.theme["fg"], bg=self.theme["border"], padx=10, pady=8
            )
            lbl.grid(row=0, column=col_idx, sticky="ew", padx=1, pady=1)

        # Populate lines
        stats = self.parent.data.get("stats", {})
        row_idx = 1
        
        # Sort players by wins
        sorted_players = sorted(stats.items(), key=lambda item: item[1].get("wins", 0), reverse=True)

        for player_name, p_data in sorted_players:
            fields = [
                player_name,
                p_data.get("games_played", 0),
                p_data.get("wins", 0),
                p_data.get("losses", 0),
                p_data.get("draws", 0),
                f"{p_data.get('win_percentage', 0.0)}%",
                p_data.get("longest_streak", 0)
            ]
            
            # Row highlight color alternation
            row_bg = self.theme["card_bg"] if row_idx % 2 == 0 else self.theme["bg"]

            for col_idx, val in enumerate(fields):
                lbl = tk.Label(
                    scrollable_frame, text=str(val), font=FONTS["label"],
                    fg=self.theme["fg_muted"], bg=row_bg, padx=10, pady=6
                )
                lbl.grid(row=row_idx, column=col_idx, sticky="ew", padx=1, pady=1)
            row_idx += 1

        if not stats:
            no_data = tk.Label(
                scrollable_frame, text="No statistic records found. Play a game first!",
                font=FONTS["label"], fg=self.theme["fg_muted"], bg=self.theme["bg"]
            )
            no_data.grid(row=1, column=0, columnspan=7, pady=20)

        # Bottom Command bar button
        reset_stats_btn = tk.Button(
            self.cmd_frame, text="Reset Statistics", font=FONTS["button"],
            bg=self.theme["btn_bg"], fg=self.theme["btn_fg"],
            activebackground=self.theme["btn_hover"], activeforeground=self.theme["fg"],
            relief=tk.FLAT, cursor="hand2", command=self.reset_statistics
        )
        reset_stats_btn.pack(side=tk.LEFT)

    def draw_history_view(self):
        """Draws completed match history log."""
        # Scrollbar and Listbox
        list_frame = tk.Frame(self.inner_container, bg=self.theme["bg"])
        list_frame.pack(fill=tk.BOTH, expand=True)

        scrollbar = tk.Scrollbar(list_frame, orient=tk.VERTICAL)
        
        self.history_list = tk.Listbox(
            list_frame, font=FONTS["input"], bg=self.theme["card_bg"], fg=self.theme["fg"],
            selectbackground=self.theme["border"], selectforeground=self.theme["fg"],
            relief=tk.FLAT, highlightthickness=0, yscrollcommand=scrollbar.set
        )
        
        scrollbar.config(command=self.history_list.yview)
        self.history_list.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # Load records from DB
        self.match_records = self.parent.data.get("history", [])

        for idx, match in enumerate(self.match_records):
            winner_text = f"Winner: {match.get('winner')}" if match.get('winner') != "Draw" else "Draw 🤝"
            log_text = f"[{match.get('timestamp')}]  {match.get('mode')}  -  {match.get('p1')} vs {match.get('p2')}  ({winner_text}) - Moves: {match.get('total_moves')}"
            self.history_list.insert(tk.END, log_text)

        if not self.match_records:
            self.history_list.insert(tk.END, "No match records found.")

        # Bottom buttons for history commands
        replay_btn = tk.Button(
            self.cmd_frame, text="⏪ Replay Game", font=FONTS["button"],
            bg=self.theme["x_color"], fg="white",
            activebackground=self.theme["btn_hover"], activeforeground=self.theme["fg"],
            relief=tk.FLAT, cursor="hand2", command=self.replay_selected
        )
        replay_btn.pack(side=tk.LEFT, padx=3)

        export_csv_btn = tk.Button(
            self.cmd_frame, text="Export CSV", font=FONTS["button"],
            bg=self.theme["btn_bg"], fg=self.theme["btn_fg"],
            activebackground=self.theme["btn_hover"], activeforeground=self.theme["fg"],
            relief=tk.FLAT, cursor="hand2", command=self.export_csv
        )
        export_csv_btn.pack(side=tk.LEFT, padx=3)

        export_json_btn = tk.Button(
            self.cmd_frame, text="Export JSON", font=FONTS["button"],
            bg=self.theme["btn_bg"], fg=self.theme["btn_fg"],
            activebackground=self.theme["btn_hover"], activeforeground=self.theme["fg"],
            relief=tk.FLAT, cursor="hand2", command=self.export_json
        )
        export_json_btn.pack(side=tk.LEFT, padx=3)

        clear_btn = tk.Button(
            self.cmd_frame, text="Clear Logs", font=FONTS["button"],
            bg=self.theme["btn_bg"], fg=self.theme["btn_fg"],
            activebackground=self.theme["btn_hover"], activeforeground=self.theme["fg"],
            relief=tk.FLAT, cursor="hand2", command=self.clear_logs
        )
        clear_btn.pack(side=tk.LEFT, padx=3)

    def reset_statistics(self):
        """Clears lifetime stats and scores databases."""
        confirm = messagebox.askyesno("Confirm Reset", "Reset all statistics, logs, and database scores?")
        if confirm:
            self.parent.data = self.parent.storage.reset_all_stats()
            self.parent.settings = self.parent.data["settings"]
            self.parent.sync_scoreboard()
            self.switch_tab("stats")

    def clear_logs(self):
        """Clears completed games lists."""
        confirm = messagebox.askyesno("Confirm Clear", "Clear all match history logs?")
        if confirm:
            self.parent.data = self.parent.storage.clear_history()
            self.switch_tab("history")

    def export_csv(self):
        """Exports history logs to CSV."""
        if not self.match_records:
            messagebox.showinfo("Export", "No match records to export!")
            return
        
        filepath = filedialog.asksaveasfilename(
            defaultextension=".csv", filetypes=[("CSV Files", "*.csv")],
            title="Export Match History as CSV"
        )
        if not filepath:
            return

        try:
            with open(filepath, "w", newline="", encoding="utf-8") as f:
                writer = csv.writer(f)
                writer.writerow(["Timestamp", "Game Mode", "Player 1", "Player 2", "Winner", "Total Moves"])
                for match in self.match_records:
                    writer.writerow([
                        match.get("timestamp"),
                        match.get("mode"),
                        match.get("p1"),
                        match.get("p2"),
                        match.get("winner"),
                        match.get("total_moves")
                    ])
            messagebox.showinfo("Export Successful", f"History exported successfully:\n{os.path.basename(filepath)}")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to export CSV:\n{e}")

    def export_json(self):
        """Exports history logs to JSON."""
        if not self.match_records:
            messagebox.showinfo("Export", "No match records to export!")
            return

        filepath = filedialog.asksaveasfilename(
            defaultextension=".json", filetypes=[("JSON Files", "*.json")],
            title="Export Match History as JSON"
        )
        if not filepath:
            return

        try:
            with open(filepath, "w", encoding="utf-8") as f:
                json.dump(self.match_records, f, indent=4)
            messagebox.showinfo("Export Successful", f"History exported successfully:\n{os.path.basename(filepath)}")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to export JSON:\n{e}")

    def replay_selected(self):
        """Spawns replay interface on selected match index."""
        selections = self.history_list.curselection()
        if not selections:
            messagebox.showwarning("Replay", "Please select a match from the list to replay!")
            return

        idx = selections[0]
        if idx >= len(self.match_records):
            return

        match = self.match_records[idx]
        if not match.get("moves"):
            messagebox.showinfo("Replay", "This match has no move history recorded (e.g. legacy game or early exit).")
            return

        ReplayDialog(self, match)


class ReplayDialog(tk.Toplevel):
    """Dedicated interactive match replay Toplevel modal."""

    def __init__(self, parent: StatsHistoryDialog, match_data: Dict[str, Any]):
        super().__init__(parent)
        self.parent = parent
        self.match_data = match_data
        self.moves: List[Dict[str, Any]] = match_data.get("moves", [])

        self.title("Replay Game")
        self.geometry("420x560")
        self.resizable(False, False)
        self.grab_set()

        # Window icon
        try:
            self.iconphoto(True, parent.parent.icon_photo)
        except Exception:
            pass

        self.theme = parent.theme
        self.config(bg=self.theme["bg"])

        # Replay Controller State
        self.current_step: int = -1  # Starts at empty board
        self.is_playing: bool = False
        self.play_job: Optional[str] = None

        self.create_widgets()
        self.center_dialog()

    def center_dialog(self):
        """Centers replay window relative to parent."""
        self.update_idletasks()
        parent_geom = self.parent.geometry().split("+")
        parent_x = int(parent_geom[1])
        parent_y = int(parent_geom[2])
        w = self.winfo_width()
        h = self.winfo_height()
        x = parent_x + (self.parent.winfo_width() // 2) - (w // 2)
        y = parent_y + (self.parent.winfo_height() // 2) - (h // 2)
        self.geometry(f"+{x}+{y}")

    def create_widgets(self):
        """Draws replay panel."""
        container = tk.Frame(self, bg=self.theme["bg"], padx=15, pady=15)
        container.pack(fill=tk.BOTH, expand=True)

        # Header match detail label
        winner_name = self.match_data.get("winner")
        winner_txt = f"Winner: {winner_name}" if winner_name != "Draw" else "Result: Draw 🤝"
        header_text = f"{self.match_data.get('p1')} vs {self.match_data.get('p2')}\n({winner_txt})"
        
        lbl_head = tk.Label(
            container, text=header_text, font=FONTS["scoreboard"],
            fg=self.theme["fg"], bg=self.theme["bg"], justify=tk.CENTER
        )
        lbl_head.pack(fill=tk.X, pady=(0, 10))

        # Status log text
        self.status_lbl = tk.Label(
            container, text="Replay: Ready (0 moves applied)", font=FONTS["status"],
            fg=self.theme["fg_muted"], bg=self.theme["bg"]
        )
        self.status_lbl.pack(fill=tk.X, pady=(0, 5))

        # 3x3 Board structure
        board_outer = tk.Frame(container, bg=self.theme["border"], padx=3, pady=3)
        board_outer.pack(pady=10)

        self.board_buttons = []
        for i in range(9):
            btn = tk.Button(
                board_outer, text="", font=FONTS["board"],
                width=4, height=2, relief=tk.FLAT, borderwidth=0,
                bg=self.theme["card_bg"], fg=self.theme["fg"], state=tk.DISABLED
            )
            btn.grid(row=i // 3, column=i % 3, padx=2, pady=2)
            self.board_buttons.append(btn)

        # Controls Buttons Panel
        controls_frame = tk.Frame(container, bg=self.theme["bg"], pady=10)
        controls_frame.pack(fill=tk.X)
        for i in range(4):
            controls_frame.columnconfigure(i, weight=1)

        self.restart_btn = tk.Button(
            controls_frame, text="⏪ Restart", font=FONTS["button"],
            bg=self.theme["btn_bg"], fg=self.theme["btn_fg"],
            activebackground=self.theme["btn_hover"], activeforeground=self.theme["fg"],
            relief=tk.FLAT, cursor="hand2", command=self.reset_replay
        )
        self.restart_btn.grid(row=0, column=0, sticky="ew", padx=2)

        self.prev_btn = tk.Button(
            controls_frame, text="◀ Prev", font=FONTS["button"],
            bg=self.theme["btn_bg"], fg=self.theme["btn_fg"],
            activebackground=self.theme["btn_hover"], activeforeground=self.theme["fg"],
            relief=tk.FLAT, cursor="hand2", command=self.prev_step
        )
        self.prev_btn.grid(row=0, column=1, sticky="ew", padx=2)

        self.play_btn = tk.Button(
            controls_frame, text="▶ Play", font=FONTS["button"],
            bg=self.theme["x_color"], fg="white",
            activebackground=self.theme["btn_hover"], activeforeground=self.theme["fg"],
            relief=tk.FLAT, cursor="hand2", command=self.toggle_play
        )
        self.play_btn.grid(row=0, column=2, sticky="ew", padx=2)

        self.next_btn = tk.Button(
            controls_frame, text="Next ▶", font=FONTS["button"],
            bg=self.theme["btn_bg"], fg=self.theme["btn_fg"],
            activebackground=self.theme["btn_hover"], activeforeground=self.theme["fg"],
            relief=tk.FLAT, cursor="hand2", command=self.next_step
        )
        self.next_btn.grid(row=0, column=3, sticky="ew", padx=2)

        # Close button
        tk.Button(
            container, text="Close Replay", font=FONTS["button"],
            bg=self.theme["btn_bg"], fg=self.theme["btn_fg"],
            activebackground=self.theme["btn_hover"], activeforeground=self.theme["fg"],
            relief=tk.FLAT, cursor="hand2", command=self.close_replay
        ).pack(fill=tk.X, side=tk.BOTTOM, pady=(15, 0))

    def reset_replay(self):
        """Clears board display and sets move index back to -1."""
        self.pause_replay()
        self.current_step = -1
        self.render_board_state()

    def prev_step(self):
        """Steps back one move index."""
        self.pause_replay()
        if self.current_step >= 0:
            self.current_step -= 1
            self.render_board_state()

    def next_step(self) -> bool:
        """Steps forward one move index. Returns True if advanced, False otherwise."""
        if self.current_step < len(self.moves) - 1:
            self.current_step += 1
            self.render_board_state()
            return True
        else:
            self.pause_replay()
            return False

    def toggle_play(self):
        """Starts/Stops auto-playing move sequences."""
        if self.is_playing:
            self.pause_replay()
        else:
            self.start_replay()

    def start_replay(self):
        """Starts autoplay scheduler."""
        self.is_playing = True
        self.play_btn.config(text="⏸ Pause", bg=self.theme["o_color"], fg=self.theme["bg"])
        
        # If at end of moves, reset first
        if self.current_step == len(self.moves) - 1:
            self.current_step = -1
            self.render_board_state()
            
        self.auto_play_tick()

    def pause_replay(self):
        """Cancels autoplay scheduling."""
        self.is_playing = False
        self.play_btn.config(text="▶ Play", bg=self.theme["x_color"], fg="white")
        if self.play_job:
            self.after_cancel(self.play_job)
            self.play_job = None

    def auto_play_tick(self):
        """Advances one move frame per tick."""
        if not self.is_playing:
            return
        
        advanced = self.next_step()
        if advanced:
            self.play_job = self.after(1000, self.auto_play_tick)
        else:
            self.status_lbl.config(text="Replay: Finished!")

    def render_board_state(self):
        """Refreshes button symbols representing board state up to current_step."""
        # Clear board first
        for btn in self.board_buttons:
            btn.config(text="", bg=self.theme["card_bg"])

        # Redraw moves up to active index
        for i in range(self.current_step + 1):
            move = self.moves[i]
            idx = move["idx"]
            symbol = move["symbol"]
            color = self.theme["x_color"] if symbol == "X" else self.theme["o_color"]
            self.board_buttons[idx].config(text=symbol, fg=color)

            # Highlight last applied move cell
            if i == self.current_step:
                self.board_buttons[idx].config(bg=self.theme["border"])

        # Update logs
        if self.current_step == -1:
            self.status_lbl.config(text="Replay: Ready (0 moves applied)")
        else:
            active_move = self.moves[self.current_step]
            row, col = index_to_grid(active_move["idx"])
            self.status_lbl.config(
                text=f"Move {self.current_step + 1}/{len(self.moves)}: {active_move['player']} ({active_move['symbol']}) → R{row} C{col}"
            )

    def close_replay(self):
        """Kills scheduling and destroys window."""
        self.pause_replay()
        self.destroy()

