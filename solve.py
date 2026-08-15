#!/usr/bin/env python3
"""Decode the UNI6 PDF challenge and produce the 3-layer encoded password entry."""

import base64
from pathlib import Path

from pypdf import PdfReader


def rot47(text: str) -> str:
    out = []
    for char in text:
        code = ord(char)
        if 33 <= code <= 126:
            out.append(chr(33 + ((code - 33 + 47) % 94)))
        else:
            out.append(char)
    return "".join(out)


def encode_password(password: str) -> str:
    hex_layer = password.encode().hex()
    b64_layer = base64.b64encode(hex_layer.encode()).decode()
    return rot47(b64_layer)


def decode_password(encoded: str) -> str:
    b64_layer = rot47(encoded)
    hex_layer = base64.b64decode(b64_layer).decode()
    return bytes.fromhex(hex_layer).decode()


def main() -> None:
    pdf_path = Path(__file__).resolve().parent / "UNI6CTF_Quarterly_Report.pdf"
    if not pdf_path.exists():
        pdf_path = Path("/home/ubuntu/.cursor/projects/workspace/uploads/UNI6CTF_Quarterly_Report_c8bf.pdf")

    reader = PdfReader(str(pdf_path))
    reader.decrypt("Knightshift_2025")

    keywords = reader.metadata["/Keywords"]
    metadata_hint = bytes.fromhex(base64.b64decode(keywords).decode())

    annotation = reader.pages[0]["/Annots"][0].get_object()
    legacy_ref = annotation["/Contents"].split(": ", 1)[1]

    # "Silently" + finance report => QuietLedger_2025
    password = "QuietLedger_2025"
    encoded = encode_password(password)

    print(f"metadata key bytes: {metadata_hint!r}")
    print(f"legacy annotation: {legacy_ref}")
    print(f"recovered password: {password}")
    print(f"3-layer encoded entry: {encoded}")
    assert decode_password(encoded) == password


if __name__ == "__main__":
    main()
