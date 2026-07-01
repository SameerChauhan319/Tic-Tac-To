"""
utils.py - Utility functions for name validation, coordinate formatting, and cross-platform sound playback.
"""

import math
import os
import struct
import subprocess
import sys
import threading
import wave
from typing import List, Tuple, Optional

# Track the BGM process for Unix/Mac platforms
_bgm_process: Optional[subprocess.Popen] = None


def index_to_grid(index: int) -> Tuple[int, int]:
    """
    Convert a flat index (0-8) to 1-based (row, column).
    For example: 0 -> (1, 1), 4 -> (2, 2), 8 -> (3, 3)
    """
    return (index // 3) + 1, (index % 3) + 1


def validate_player_names(name1: str, name2: str) -> Tuple[bool, str]:
    """
    Trims whitespace and validates player names.
    Returns (is_valid, error_message).
    """
    n1 = name1.strip()
    n2 = name2.strip()

    if not n1 or not n2:
        return False, "Player names cannot be empty!"
    if n1.lower() == n2.lower():
        return False, "Player names must be unique and different!"
    if len(n1) > 15 or len(n2) > 15:
        return False, "Player names must be 15 characters or less!"
    return True, ""


def generate_melody_wav(filepath: str, notes: List[Tuple[float, int]], volume: float = 0.5):
    """
    Programmatically generate a .wav file containing a sequence of frequency-duration notes.
    Scales amplitude by volume parameter (0.0 to 1.0).
    Prevents external dependency requirements and keeps the codebase fully standalone.
    """
    sample_rate = 22050
    os.makedirs(os.path.dirname(os.path.abspath(filepath)), exist_ok=True)

    # Scale the max amplitude (32767 is max 16-bit signed int)
    amplitude = max(0.0, min(1.0, volume)) * 0.3 * 32767.0

    try:
        with wave.open(filepath, 'wb') as wav:
            # 1 channel (mono), 2 bytes per sample (16-bit), sample_rate
            wav.setparams((1, 2, sample_rate, 0, 'NONE', 'not compressed'))
            
            for freq, dur in notes:
                num_samples = int(sample_rate * (dur / 1000.0))
                for i in range(num_samples):
                    t = float(i) / sample_rate
                    # Sine wave centered, scaled to amplitude with a small envelope to reduce clicks
                    envelope = 1.0
                    if i < 100:  # Attack
                        envelope = i / 100.0
                    elif i > num_samples - 100:  # Decay
                        envelope = (num_samples - i) / 100.0
                        
                    val = int(amplitude * envelope * math.sin(2.0 * math.pi * freq * t))
                    data = struct.pack('<h', val)
                    wav.writeframesraw(data)
    except Exception:
        # Fail silently if directory is write-protected
        pass


def play_bgm(filepath: str):
    """
    Starts background music looping asynchronously.
    """
    global _bgm_process
    if not os.path.exists(filepath):
        return

    stop_bgm()

    try:
        if sys.platform == "win32":
            import winsound
            # Plays on loop, asynchronously
            winsound.PlaySound(filepath, winsound.SND_FILENAME | winsound.SND_ASYNC | winsound.SND_LOOP)
        elif sys.platform == "darwin":
            # Loop-play BGM using shell command loop
            _bgm_process = subprocess.Popen(
                ["bash", "-c", f"while true; do afplay '{filepath}'; done"],
                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
            )
        else:
            # Linux fallback
            _bgm_process = subprocess.Popen(
                ["bash", "-c", f"while true; do aplay '{filepath}'; done"],
                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
            )
    except Exception:
        pass


def stop_bgm():
    """
    Stops active background music.
    """
    global _bgm_process
    try:
        if sys.platform == "win32":
            import winsound
            winsound.PlaySound(None, winsound.SND_PURGE)
        else:
            if _bgm_process:
                _bgm_process.terminate()
                _bgm_process.wait(timeout=1.0)
                _bgm_process = None
    except Exception:
        pass


def _play_beeps_async(notes: List[Tuple[float, int]]):
    """Thread function to play notes via winsound.Beep sequentially."""
    import winsound
    for freq, dur in notes:
        try:
            # Ensure frequency is within valid ranges for Winsound Beep
            f = max(37, min(32767, int(freq)))
            winsound.Beep(f, int(dur))
        except Exception:
            break


def play_sfx(filepath: str, notes: List[Tuple[float, int]], bgm_active: bool = False):
    """
    Play a sound effect asynchronously.
    If BGM is active on Windows, use winsound.Beep in a background thread to prevent interrupting the BGM WAV.
    Otherwise, play the WAV file asynchronously.
    """
    if bgm_active and sys.platform == "win32":
        # Launch synth beep thread so BGM is not interrupted
        threading.Thread(target=_play_beeps_async, args=(notes,), daemon=True).start()
        return

    if not os.path.exists(filepath):
        return

    try:
        if sys.platform == "win32":
            import winsound
            winsound.PlaySound(filepath, winsound.SND_FILENAME | winsound.SND_ASYNC)
        elif sys.platform == "darwin":
            subprocess.Popen(["afplay", filepath], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        else:
            subprocess.Popen(["aplay", filepath], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    except Exception:
        pass

