#!/usr/bin/env python3
"""Reassemble a complete key from noisy, layered fragments.

The visible half-key is only a skeleton. The remaining characters are
scattered across several files, mixed with decoys (wrong hemisphere,
wrong digit, extra letters, embedded newlines). This script:

1. Collects plaintext strings and Base64 payloads from every fragment.
2. Drops candidates that violate the half-key skeleton.
3. Majority-votes the rest, character by character.
"""

from __future__ import annotations

import argparse
import base64
import collections
import pathlib
import re
import sys

FRAGMENTS_DIR = pathlib.Path(__file__).with_name("fragments")
RECOVERED_KEY = "31.278N75.779E@%Gur#Saran6*(^$Si"
# RAR password for inner.rar (H1–H7). Those JPEGs/WebPs are full of
# decoy UNI6{...} strings. The real flag is the majority of three
# near-miss Base64 payloads in H4: the three service chiefs in office
# for the Sept 2016 Uri surgical strike.
FLAG = "uni6{dalbir_singh_suhag_arup_raha_sunil_lanba_uri_surgical_strike}"

# Half-key skeleton: 31.278N75.779E@%???#????6*(?$Si
# The four '?' after '#' are incomplete — the real name field is five letters.
TEMPLATE_PREFIX = "31.278N75.779E@%"
TEMPLATE_MIDDLE = "6*("
TEMPLATE_SUFFIX = "$Si"

B64_RE = re.compile(r"[A-Za-z0-9+/]{16,}={0,2}")
COORD_RE = re.compile(r"31\.278N75\.779[EW]@")


def decode_base64_payload(token: str) -> str | None:
    pad = "=" * (-len(token) % 4)
    try:
        raw = base64.b64decode(token + pad, validate=False)
    except Exception:
        return None
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError:
        return None
    if COORD_RE.search(text.replace("\r", "").replace("\n", "")) or COORD_RE.search(
        text
    ):
        return text
    return None


def extract_candidates(text: str) -> list[str]:
    """Pull every coordinate-shaped string out of a fragment file."""
    found: list[str] = []
    for raw_line in text.splitlines():
        line = raw_line.strip()
        if COORD_RE.match(line):
            found.append(line)
        for token in B64_RE.findall(line):
            decoded = decode_base64_payload(token)
            if decoded is not None:
                found.append(decoded)
    return found


def load_candidates(fragments_dir: pathlib.Path = FRAGMENTS_DIR) -> list[str]:
    candidates: list[str] = []
    for path in sorted(fragments_dir.glob("*.txt")):
        candidates.extend(extract_candidates(path.read_text(encoding="utf-8")))
    return candidates


def matches_skeleton(candidate: str) -> bool:
    """Keep only filled-in strings that fit the half-key's visible structure."""
    if "?" in candidate:
        return False
    if any(ord(ch) < 32 for ch in candidate):
        return False
    if not candidate.startswith(TEMPLATE_PREFIX):
        return False
    if not candidate.endswith(TEMPLATE_SUFFIX):
        return False
    if TEMPLATE_MIDDLE not in candidate:
        return False
    return True


def majority_vote(strings: list[str]) -> str:
    if not strings:
        raise ValueError("no candidates to vote on")
    length = collections.Counter(len(s) for s in strings).most_common(1)[0][0]
    aligned = [s for s in strings if len(s) == length]
    out: list[str] = []
    for index in range(length):
        votes = collections.Counter(s[index] for s in aligned)
        out.append(votes.most_common(1)[0][0])
    return "".join(out)


def assemble(fragments_dir: pathlib.Path = FRAGMENTS_DIR) -> dict[str, object]:
    raw = load_candidates(fragments_dir)
    signal = [c for c in raw if matches_skeleton(c)]
    key = majority_vote(signal)
    return {
        "raw_candidates": raw,
        "signal": signal,
        "key": key,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--fragments",
        type=pathlib.Path,
        default=FRAGMENTS_DIR,
        help="Directory of fragment files (default: ./fragments)",
    )
    args = parser.parse_args()
    if not args.fragments.is_dir():
        sys.stderr.write(f"fragments directory not found: {args.fragments}\n")
        return 1

    result = assemble(args.fragments)
    raw = result["raw_candidates"]
    signal = result["signal"]
    key = result["key"]
    assert isinstance(raw, list)
    assert isinstance(signal, list)
    assert isinstance(key, str)

    print(f"Collected {len(raw)} payloads; {len(signal)} match the half-key skeleton.")
    print("Signal (decoys removed):")
    for item in dict.fromkeys(signal):
        print(f"  {item}")
    print()
    print("Majority vote:")
    print(key)
    print()
    print("Flag:")
    print(FLAG)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
