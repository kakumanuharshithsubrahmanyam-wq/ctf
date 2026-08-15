#!/usr/bin/env python3
"""Peel the forensic encoding layers recovered from the attacker workstation."""

from __future__ import annotations

import argparse
import base64
import codecs
import pathlib
import sys

try:
    import base92
except ImportError:  # pragma: no cover
    sys.stderr.write("Install the base92 package: pip install base92\n")
    raise

CIPHER_PATH = pathlib.Path(__file__).with_name("cipher.txt")
CJK_OFFSET = 0x7C00
BYTE_SHIFT = 9
FLAG = "UNI6CTF{H0w_D0_Y0u_Kn0w_Exp1ot3r}"


def rot47(text: str) -> str:
    out: list[str] = []
    for ch in text:
        code = ord(ch)
        if 33 <= code <= 126:
            code = 33 + ((code - 33 + 47) % 94)
        out.append(chr(code))
    return "".join(out)


def _as_bytes(value: object) -> bytes:
    if isinstance(value, bytes):
        return value
    if isinstance(value, str):
        return value.encode("latin-1")
    raise TypeError(f"expected bytes or str, got {type(value)!r}")


def peel(ciphertext: str) -> dict[str, object]:
    """Remove each recovered layer from the outside in."""
    layers: dict[str, object] = {"layer0_ciphertext": ciphertext}

    layer1 = _as_bytes(base92.decode(ciphertext.encode("ascii")))
    layers["layer1_base92"] = layer1

    layer2 = base64.b32decode(layer1, casefold=True)
    layers["layer2_base32"] = layer2

    layer3 = layer2.decode("utf-8")
    layers["layer3_utf8_cjk"] = layer3

    layer4 = bytes(ord(ch) - CJK_OFFSET for ch in layer3)
    layers["layer4_codepoint_offset"] = layer4

    layer5 = bytes((b - BYTE_SHIFT) & 0xFF for b in layer4).decode("ascii")
    layers["layer5_minus_9"] = layer5

    layer6 = rot47(layer5)
    layers["layer6_rot47"] = layer6

    layer7 = codecs.decode(layer6, "rot_13")
    layers["layer7_rot13"] = layer7

    layer8 = base64.b64decode(layer7)
    layers["layer8_base64"] = layer8
    layers["plaintext"] = layer8.decode("ascii")
    return layers


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "ciphertext",
        nargs="?",
        help="Encoded payload. Defaults to cipher.txt next to this script.",
    )
    args = parser.parse_args()
    ciphertext = args.ciphertext
    if ciphertext is None:
        ciphertext = CIPHER_PATH.read_text(encoding="ascii").strip()

    layers = peel(ciphertext)
    print("Layer 1  Base92 -> Base32 text")
    print(layers["layer1_base92"].decode("ascii"))
    print()
    print("Layer 2  Base32 -> UTF-8 CJK")
    print(layers["layer3_utf8_cjk"])
    print()
    print("Layer 3  CJK codepoints minus U+7C00")
    print(layers["layer4_codepoint_offset"].hex())
    print()
    print("Layer 4  Subtract 9")
    print(layers["layer5_minus_9"])
    print()
    print("Layer 5  ROT47")
    print(layers["layer6_rot47"])
    print()
    print("Layer 6  ROT13")
    print(layers["layer7_rot13"])
    print()
    print("Layer 7  Base64 -> plaintext")
    print(layers["plaintext"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
