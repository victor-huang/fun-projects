#!/usr/bin/env python3
"""Typing practice game for kids."""

import time
import random
import sys
import os

# ANSI color codes
GREEN = "\033[92m"
RED = "\033[91m"
YELLOW = "\033[93m"
CYAN = "\033[96m"
MAGENTA = "\033[95m"
BOLD = "\033[1m"
DIM = "\033[2m"
RESET = "\033[0m"

WORD_LISTS = {
    "easy": [
        "cat", "dog", "run", "fun", "sun", "hat", "bat", "car", "bus", "big",
        "red", "map", "cup", "pen", "box", "sit", "hop", "log", "nap", "dig",
        "fly", "sky", "cry", "dry", "try", "fry", "buy", "toy", "boy", "joy",
        "ant", "bee", "cow", "hen", "pig", "fox", "owl", "rat", "jam", "ice",
        "top", "pop", "hop", "mop", "cop", "tap", "cap", "lap", "gap", "sap",
    ],
    "medium": [
        "apple", "brave", "cloud", "dance", "earth", "flame", "great", "happy",
        "image", "jewel", "knife", "lemon", "magic", "night", "ocean", "plant",
        "queen", "river", "smart", "tiger", "uncle", "voice", "water", "xray",
        "young", "zebra", "blast", "crisp", "drive", "frost", "globe", "storm",
        "light", "mount", "north", "power", "quest", "rapid", "swift", "table",
        "union", "vivid", "wheat", "youth", "arrow", "blaze", "candy", "dream",
    ],
    "hard": [
        "adventure", "beautiful", "challenge", "discovery", "excellent", "fantastic",
        "gorgeous", "highlight", "important", "jellyfish", "knowledge", "listening",
        "motivated", "nighttime", "operation", "perfectly", "qualified", "refreshed",
        "somewhere", "together", "universal", "valentine", "wondering", "xylophone",
        "yesterday", "zoologist", "chocolate", "dangerous", "everybody", "function",
        "geography", "halloween", "invisible", "judgement", "kaleidoscope", "language",
        "memorable", "neighbors", "obstacles", "paragraph", "questions", "rectangle",
    ],
}

ROUND_SIZE = 10


def clear():
    os.system("cls" if os.name == "nt" else "clear")


def banner():
    clear()
    print(f"""
{CYAN}{BOLD}╔══════════════════════════════════════════╗
║       ⌨️  SUPER TYPING ADVENTURE  ⌨️        ║
╚══════════════════════════════════════════╝{RESET}
""")


def pick_difficulty():
    banner()
    print(f"{BOLD}Choose your level:{RESET}\n")
    print(f"  {GREEN}[1]{RESET}  Easy   — short, simple words")
    print(f"  {YELLOW}[2]{RESET}  Medium — a bit harder")
    print(f"  {RED}[3]{RESET}  Hard   — big words!\n")
    while True:
        choice = input(f"{CYAN}Type 1, 2, or 3: {RESET}").strip()
        if choice == "1":
            return "easy"
        elif choice == "2":
            return "medium"
        elif choice == "3":
            return "hard"
        print(f"{RED}Please type 1, 2, or 3.{RESET}")


def stars(score, total):
    pct = score / total
    if pct == 1.0:
        return f"{YELLOW}★★★ PERFECT! ★★★{RESET}"
    elif pct >= 0.8:
        return f"{YELLOW}★★☆ Great job! ★★☆{RESET}"
    elif pct >= 0.5:
        return f"{YELLOW}★☆☆ Keep going! ★☆☆{RESET}"
    else:
        return f"{DIM}☆☆☆ Practice more!{RESET}"


def play_round(difficulty: str):
    words = random.sample(WORD_LISTS[difficulty], min(ROUND_SIZE, len(WORD_LISTS[difficulty])))
    correct = 0
    total_chars = 0
    start_time = None
    results = []

    banner()
    level_colors = {"easy": GREEN, "medium": YELLOW, "hard": RED}
    color = level_colors[difficulty]
    print(f"{color}{BOLD}Level: {difficulty.upper()}{RESET}  |  {BOLD}{ROUND_SIZE} words{RESET}\n")
    print(f"{DIM}Type each word and press Enter. Try to be fast AND accurate!{RESET}\n")
    input(f"Press {BOLD}Enter{RESET} to start...")

    for i, word in enumerate(words):
        banner()
        print(f"{color}{BOLD}Level: {difficulty.upper()}{RESET}  |  Word {i + 1}/{ROUND_SIZE}\n")

        # Show previous results inline
        if results:
            prev = results[-1]
            icon = f"{GREEN}✓{RESET}" if prev["ok"] else f"{RED}✗ (correct: {prev['word']}){RESET}"
            print(f"Last word: {icon}\n")

        print(f"  Type this word:  {BOLD}{CYAN}{word}{RESET}\n")

        if start_time is None:
            start_time = time.time()

        attempt = input("  Your answer:     ").strip()
        ok = attempt == word
        if ok:
            correct += 1
        total_chars += len(word)
        results.append({"word": word, "attempt": attempt, "ok": ok})

    elapsed = time.time() - (start_time or time.time())

    # Results screen
    banner()
    minutes = elapsed / 60
    wpm = round((total_chars / 5) / minutes) if minutes > 0 else 0
    accuracy = round(correct / ROUND_SIZE * 100)

    print(f"{BOLD}══════════════  RESULTS  ══════════════{RESET}\n")
    for r in results:
        icon = f"{GREEN}✓{RESET}" if r["ok"] else f"{RED}✗{RESET}"
        typed = f"  (you typed: {RED}{r['attempt']}{RESET})" if not r["ok"] else ""
        print(f"  {icon}  {r['word']}{typed}")

    print(f"""
{BOLD}Score:{RESET}    {GREEN}{correct}{RESET} / {ROUND_SIZE}  ({accuracy}%)
{BOLD}Time:{RESET}     {elapsed:.1f} seconds
{BOLD}Speed:{RESET}    {CYAN}{wpm} WPM{RESET}

{stars(correct, ROUND_SIZE)}
""")
    return correct, wpm, accuracy


def main():
    high_scores = {}  # difficulty -> best wpm

    while True:
        difficulty = pick_difficulty()
        correct, wpm, accuracy = play_round(difficulty)

        prev_best = high_scores.get(difficulty, 0)
        if wpm > prev_best:
            high_scores[difficulty] = wpm
            if prev_best > 0:
                print(f"{YELLOW}{BOLD}🏆 New best speed on {difficulty}: {wpm} WPM!{RESET}\n")
        else:
            print(f"{DIM}Your best on {difficulty}: {high_scores[difficulty]} WPM{RESET}\n")

        again = input(f"Play again? ({BOLD}y{RESET}/n): ").strip().lower()
        if again not in ("y", "yes", ""):
            banner()
            print(f"{CYAN}{BOLD}Thanks for practicing! Keep typing! 🚀{RESET}\n")
            if high_scores:
                print(f"{BOLD}Your best speeds:{RESET}")
                for lvl, best in sorted(high_scores.items()):
                    c = {"easy": GREEN, "medium": YELLOW, "hard": RED}[lvl]
                    print(f"  {c}{lvl.capitalize()}{RESET}: {best} WPM")
            print()
            sys.exit(0)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print(f"\n\n{CYAN}See you next time! Keep practicing! 👋{RESET}\n")
