#!/usr/bin/env python3
"""Phonetic — German pronunciation trainer for Egyptian Arabic speakers.

CLI entry point.
"""

from __future__ import annotations

import argparse
import sys

from backend.wordbank.words import get_random_word, get_word
from backend.pipeline import run_single_word

_BANNER = r"""
╔══════════════════════════════════════════════════════╗
║   Phonetic — Deutscher Aussprachetrainer             ║
║   Aussprachetraining für ägyptisch-arabische         ║
║   Muttersprachler                                    ║
╚══════════════════════════════════════════════════════╝
"""

_QUIT_COMMANDS = {"exit", "q", "quit", "beenden"}


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Phonetic: German pronunciation trainer for Egyptian Arabic speakers",
    )
    parser.add_argument(
        "--word", "-w",
        type=str,
        default=None,
        help="Specific German word to practise",
    )
    parser.add_argument(
        "--difficulty", "-d",
        type=int,
        choices=[1, 2, 3],
        default=None,
        help="Difficulty tier filter for random words (1=hardest, 3=easiest)",
    )
    parser.add_argument(
        "--loop", "-l",
        action="store_true",
        help="Keep practising in a loop",
    )
    parser.add_argument(
        "--debug",
        action="store_true",
        help="Show audio debug info (devices, amplitude, etc.)",
    )
    return parser.parse_args()


def _pick_word(args: argparse.Namespace) -> str | None:
    """Pick the next word to practise based on CLI arguments."""
    if args.word:
        entry = get_word(args.word)
        if entry is None:
            print(f"Das Wort '{args.word}' wurde nicht in der Datenbank gefunden.")
            print("Es wird stattdessen ein zufälliges Wort ausgewählt.\n")
            entry = get_random_word(difficulty=args.difficulty)
        return entry.german
    entry = get_random_word(difficulty=args.difficulty)
    return entry.german


def main() -> None:
    args = _parse_args()
    print(_BANNER)

    while True:
        word = _pick_word(args)
        if word is None:
            print("Keine Wörter verfügbar.")
            break

        print(f"\n{'='*50}")
        print(f"  Wort: {word}")
        print(f"{'='*50}")

        try:
            run_single_word(word, debug=args.debug)
        except KeyboardInterrupt:
            print("\n\nAuf Wiedersehen!")
            sys.exit(0)
        except Exception as exc:
            print(f"\nFehler: {exc}")

        if not args.loop:
            break

        # Prompt for next word or exit
        print(f"\n{'─'*50}")
        user_input = input(
            "Drücke Enter für das nächste Wort oder tippe 'beenden' zum Beenden: "
        ).strip()

        if user_input.lower() in _QUIT_COMMANDS:
            break

        # In loop mode with --word, clear it so we pick random next time
        args.word = None

    print("\nDanke fürs Üben! Auf Wiedersehen!")


if __name__ == "__main__":
    main()
