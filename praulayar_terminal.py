#!/usr/bin/env python3
# Prau Layar — terminal lyrics synced to the supplied MP3.
# Put praulayar_terminal.py and lirik-praulayar.mp3 in the same folder.
# Run: python3 praulayar_terminal.py

from __future__ import annotations
import os
import sys
import time
import shutil
import signal
import subprocess
from pathlib import Path

AUDIO = Path(__file__).resolve().with_name("lirik-praulayar.mp3")

# Cue points measured from the supplied lirik-praulayar.mp4.
# Each tuple: (start_seconds, end_seconds, lyric)
CUES = [
    (3.80, 5.20,  "Yo konco"),
    (5.20, 6.80,  "Ning ngisik"),
    (6.80, 8.60,  "Gembiro 😍😍😍"),

    (9.10, 11.50, "Anglerap-lerap"),
    (11.50, 13.40, "Banyune"),
    (13.40, 16.00, "Segoro 🌊🌊🌊"),

    (17.10, 18.70, "Angliyak"),
    (18.70, 20.20, "Numpak"),
    (20.20, 22.20, "Prau Layar 🥶🥶🥶"),

    (22.70, 24.20, "Ing dino"),
    (24.20, 25.40, "Minggu"),
    (25.40, 26.20, "Keh"),
    (26.20, 29.00, "Pariwisoto"),
    
    (30.00, 31.80, "Alonnnn"),
    (31.80, 33.50, "Prauneee"),
    (33.50, 35.20, "Wis nengah"),
]

RESET = "\033[0m"
PINK = "\033[1;38;5;213m"
PURPLE = "\033[1;38;5;141m"
CYAN = "\033[1;38;5;117m"
MUTED = "\033[38;5;245m"
WHITE = "\033[1;97m"
GREEN = "\033[1;38;5;114m"

def supports_color() -> bool:
    return sys.stdout.isatty() and os.environ.get("TERM", "") != "dumb"

def wait_until(target: float) -> None:
    """Wait against a monotonic clock to avoid cumulative sleep drift."""
    while True:
        remaining = target - time.monotonic()
        if remaining <= 0:
            return
        time.sleep(min(remaining, 0.025))

def start_audio(audio_path: Path):
    """Start the song with an installed terminal audio player."""
    ffplay = shutil.which("ffplay")
    mpv = shutil.which("mpv")

    if ffplay:
        cmd = [
            ffplay, "-nodisp", "-autoexit", "-loglevel", "error",
            "-vn", "-volume", "100", str(audio_path)
        ]
    elif mpv:
        cmd = [
            mpv, "--no-video", "--no-terminal", "--really-quiet",
            "--volume=100", str(audio_path)
        ]
    else:
        print("Audio player belum ditemukan.")
        print("Install salah satu player berikut:")
        print("  Alpine: apk add ffmpeg")
        print("  atau:   apk add mpv")
        print("Setelah itu jalankan ulang script ini.")
        raise SystemExit(1)

    # stdout/stderr are suppressed so the terminal stays clean.
    return subprocess.Popen(
        cmd, stdin=subprocess.DEVNULL,
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
    )

def type_line(text: str, start_at: float, end_at: float, color: str) -> None:
    """Reveal characters smoothly while respecting the cue's audio timing."""
    now = time.monotonic()
    if now < start_at:
        wait_until(start_at)

    if supports_color():
        sys.stdout.write(color)
    sys.stdout.write("  ")
    sys.stdout.flush()

    # Keep the typing animation compact enough to finish inside the cue.
    # It starts exactly at the cue point and adapts to the phrase length.
    available = max(0.45, min(1.35, end_at - start_at - 0.5))
    delay = available / max(1, len(text))
    for char in text:
        sys.stdout.write(char)
        sys.stdout.flush()
        time.sleep(delay)

    if supports_color():
        sys.stdout.write(RESET)
    sys.stdout.write("\n")
    sys.stdout.flush()

def main() -> int:
    audio_path = Path(sys.argv[1]).expanduser().resolve() if len(sys.argv) > 1 else AUDIO
    if not audio_path.is_file():
        print(f"File audio tidak ditemukan: {audio_path}")
        print("Simpan lirik-praulayar.mp3 satu folder dengan script,")
        print("atau jalankan: python3 praulayar_terminal.py /path/ke/file.mp3")
        return 1

    color = supports_color()
    os.system("cls" if os.name == "nt" else "clear")
    if color:
        print(PURPLE + "╭──────────────────────────────────────────────╮" + RESET)
        print(PURPLE + "│" + WHITE + "       PRAU LAYAR  /  TERMINAL LYRICS         " + PURPLE + "│" + RESET)
        print(PURPLE + "│" + MUTED + "       Java-style timing • Original audio     " + PURPLE + "│" + RESET)
        print(PURPLE + "╰──────────────────────────────────────────────╯" + RESET)
        print(MUTED + "  Audio: " + str(audio_path.name) + RESET)
        print(MUTED + "  Sync : cue points from lirik-praulayar.mp4" + RESET)
        print()
    else:
        print("PRAU LAYAR / TERMINAL LYRICS")
        print("Audio:", audio_path.name)
        print("Sync: cue points from lirik-praulayar.mp4\n")

    try:
        player = start_audio(audio_path)
    except FileNotFoundError:
        print("Gagal menjalankan audio player. Periksa instalasi ffplay/mpv.")
        return 1

    # The song and cue clock share one monotonic start reference.
    timeline = time.monotonic()
    colors = [PINK, CYAN, PURPLE, GREEN, WHITE]
    try:
        for index, (start, end, lyric) in enumerate(CUES):
            type_line(lyric, timeline + start, timeline + end, colors[index % len(colors)] if color and colors else "")
                      colors[index % len(colors)] if color and colors else ""
        # Let the last audio tail finish naturally.
        while player.poll() is None:
            time.sleep(0.08)
    except KeyboardInterrupt:
        print("\n\nDihentikan.")
        if player.poll() is None:
            player.terminate()
    finally:
        if player.poll() is None:
            player.terminate()
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
