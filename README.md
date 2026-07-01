# Premium Classic Tic-Tac-Toe

A modern, highly polished, production-quality desktop Tic-Tac-Toe application built using **Python** and **Tkinter**. This project is engineered with a modular object-oriented architecture, featuring customizable settings, rich statistics analytics, match replays, accessibility configurations, and native cross-platform audio systems.

It is designed to be a standout resume piece, GitHub showcase, and technical interview demonstration (such as TCS NQT).

---

## 🌟 Key Features

### 🖥️ 1. Modern UI & Rich Aesthetics
- **Cohesive Color Palettes**: Supports three premium visual themes:
  - `Dark Mode` (Deep Blue / Indigo)
  - `Light Mode` (Clean Silver / Blue)
  - `Cyberpunk Neon` (Neon Pink / Neon Cyan / Carbon)
- **High-Quality Typography**: Leverages clean, modernized fonts (`Segoe UI` / `Arial`) and adaptive layout padding for a premium desktop feel.
- **Responsive Resizing**: Full grid configuration support ensures the interface scales dynamically when window boundaries are resized.

### ⚙️ 2. Comprehensive Settings Window
- Dedicated modal dialog (`Ctrl + ,`) allowing real-time adjustment of:
  - Theme selection
  - Sound effects (SFX) toggle
  - Background music (BGM) toggle
  - Linear audio volume slider (dynamically scales waveform synthesis)
  - Default game mode preferences
  - Default player names

### 📊 3. Analytics & Player Statistics
- Persistent JSON database tracking lifetime metrics for every custom player name:
  - Games Played
  - Wins, Losses, and Draws
  - Win Percentage
  - Longest Win Streak
- Sortable leaderboard views and statistics reset controls.

### 📜 4. Completed Matches Logs
- Logs all completed matches with timestamp details, player names, total moves, winner outcomes, and step-by-step move indices.
- Exports match records instantly to standard formats: **CSV** or **JSON**.

### ⏪ 5. Step-by-Step Replay System
- Watch completed rounds move-by-move.
- Fully integrated media control panel:
  - `⏪ Restart`: Resets replay to start.
  - `◀ Prev`: Steps backward one move.
  - `⏸ Pause` / `▶ Play`: Autoplays moves at 1-second intervals.
  - `Next ▶`: Steps forward one move.

### ⚡ 6. Visual Animations
- **Victory Flashing**: Highlights winning combinations with a smooth flashing color sequence when a round is won, without blocking UI controls.

### 🎹 7. Retro Audio Engine
- **Synthesized Waveforms**: Programmatically generates chiptune sound effect WAV files on first launch to ensure zero external file dependencies.
- **Windows Sound Concurrency**: Bypasses Windows' single-channel `winsound` audio lock by executing a soft beep note synthesizer in a background thread for concurrent sound effects over background music loops.

### ♿ 8. Accessibility Support
- Full keyboard navigation:
  - `Arrow Keys` (`Up`, `Down`, `Left`, `Right`) to move focus on the grid.
  - `Space` or `Return` to play selected cell.
  - `Tab` cycle navigation for entries and buttons.
- Visible focus rings with distinct highlight borders indicating keyboard focus.

---

## 📁 Folder Structure

```text
tic-tac-toe/
│
├── run.py                 # Main root launcher script
├── tic_tac_toe.spec       # PyInstaller packaging configuration
├── README.md              # Project documentation
├── mistakes_and_suggestions.txt  # Project development log
│
├── tic_tac_toe/           # Core source package
│   ├── __init__.py        # Package initialization
│   ├── main.py            # Event loop instantiator and entry
│   ├── game.py            # Pure Tic-Tac-Toe state & rules engine
│   ├── ui.py              # Tkinter GUI, custom modals & widgets
│   ├── storage.py         # JSON storage database controller
│   ├── utils.py           # Audio synthesizer, math converters & validators
│   └── constants.py       # Styling themes, fonts, notes, and icon data
│
└── tests/                 # Unit testing suite
    ├── __init__.py
    ├── test_game.py       # Core game state tests
    ├── test_storage.py    # Database schema & settings tests
    └── test_utils.py      # Mathematics and coordinates tests
```

---

## 🚀 Installation & Launch

### Prerequisites
- Python 3.8 or higher.
- Pillow (Optional, used during development to construct the base64 icons).

### Run from Source
1. Clone or download this directory.
2. Open your terminal in the root folder and run:
   ```bash
   python run.py
   ```

---

## 🎮 How to Play & Keyboard Shortcuts

| Shortcut | Description |
|---|---|
| `Tab` | Shift focus across text fields and buttons |
| `Arrow Keys` | Move cursor focus inside the 3x3 board grid |
| `Space` / `Return` | Place symbol on the active focused grid cell |
| `Ctrl + Z` | Undo the last move |
| `Ctrl + R` | Start a new match |
| `Ctrl + ,` (Comma) | Open Settings panel |

---

## 🛠️ Packaging (Build Standing Executable)

You can package this project into a standalone single-file `.exe` using **PyInstaller**:

1. Install PyInstaller:
   ```bash
   pip install pyinstaller
   ```
2. Build the project using the pre-configured `.spec` file:
   ```bash
   pyinstaller tic_tac_toe.spec
   ```
3. Find your standalone executable inside the `dist/` directory!

---

## 🧪 Running Unit Tests

Verify core functionality by executing the test discovery command:
```bash
python -m unittest discover -s tests
```

---

## 📝 Technologies Used
- **Python 3.8+**
- **Tkinter**: Standard Python desktop GUI package.
- **Wave & Struct**: Standard Python libraries used to synthesize WAV audio dynamically.
- **Winsound**: Native Windows sound driver library.
- **JSON & CSV**: Native data representation modules.

---

## 📄 License
This project is open-source and free to use for portfolios, resume showcases, and interview preparation.
