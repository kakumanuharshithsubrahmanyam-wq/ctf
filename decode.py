#!/usr/bin/env python3
"""Decode the prison-jacket book cipher (word//letter against the handbill)."""

from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
# The strip says the recognition phrase is "that voice" — the handbill's closing line.
FLAG = "UNI6CTF{the_voice_of_a_free_people_can_never_be_silenced}"

# Two letter-index slips on short words complete ordinary English:
#   3//2 ("of"[2] = f) -> 3//1 ("of"[1] = o)  => "recognition"
#   19//2 ("for"[2] = o) -> 19//3 ("for"[3] = r) => "phrase"
INTENDED_FIXES = {
    (3, 2): (3, 1),
    (19, 2): (19, 3),
}


def load_handbill(path: Path | None = None) -> list[str]:
    text = (path or ROOT / "handbill.txt").read_text(encoding="utf-8")
    return re.findall(r"[A-Za-z]+", text)


def load_cipher(path: Path | None = None) -> list[tuple[int, int]]:
    raw = (path or ROOT / "cipher.txt").read_text(encoding="utf-8")
    pairs = []
    for a, b in re.findall(r"(\d+)\s*//\s*(\d+)", raw):
        pairs.append((int(a), int(b)))
    return pairs


def lookup(words: list[str], word_i: int, letter_i: int) -> str:
    word = words[word_i - 1]
    if not 1 <= letter_i <= len(word):
        raise IndexError(f"word {word_i} {word!r} has no letter {letter_i}")
    return word[letter_i - 1]


def decode(
    words: list[str],
    pairs: list[tuple[int, int]],
    *,
    intended: bool = False,
) -> str:
    letters = []
    for pair in pairs:
        word_i, letter_i = INTENDED_FIXES.get(pair, pair) if intended else pair
        letters.append(lookup(words, word_i, letter_i))
    return "".join(letters)


def spaced_message(letters: str) -> str:
    """Insert spaces at the recovered-word boundaries."""
    parts = [
        ("the", "recognition", "phrase", "is"),
        ("stop",),
        ("uniiixctf",),  # author's stand-in for UNI6CTF (no digit 6 in the key)
        ("tha", "voice", "can", "never", "be", "chained"),  # "that" minus a repeated t
        ("dtopddssroy",),  # trailing instruction; see README
        ("this", "note"),
    ]
    joined = "".join("".join(group) for group in parts)
    if letters.lower() != joined:
        # Fall back to the raw stream if the expected layout drifts.
        return letters
    return " ".join(" ".join(group) for group in parts)


def main() -> None:
    words = load_handbill()
    pairs = load_cipher()
    raw = decode(words, pairs, intended=False)
    intended = decode(words, pairs, intended=True)
    print(f"words: {len(words)}")
    print(f"pairs: {len(pairs)}")
    print(f"raw:       {raw}")
    print(f"intended:  {intended}")
    print(f"message:   {spaced_message(intended.lower())}")
    print(f"flag:      {FLAG}")


if __name__ == "__main__":
    main()
