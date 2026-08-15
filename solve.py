#!/usr/bin/env python3
"""Recover the final controller message from parade_capture.csv."""

import csv
import hashlib
from pathlib import Path

CSV_PATH = Path(__file__).resolve().parent / "attachments" / "parade_capture.csv"
DATE = "15-08-1947"
BAUD = 115200
BIT_NS = 1_000_000_000 // BAUD
CHAKRA = hashlib.sha256(f"{DATE}|chakra-order".encode()).digest()
XOR_KEY = f"{DATE}|midnight-bus".encode()


def load_rows():
    rows = []
    with CSV_PATH.open() as f:
        for row in csv.DictReader(f):
            t = int(row["time_ns"])
            vals = {k: int(row[k]) for k in "D0 D1 D2 D3 D4 D5 D6 D7".split()}
            rows.append((t, vals))
    return rows


def level_at(rows, t_ns, channel):
    lo, hi = 0, len(rows) - 1
    while lo < hi:
        mid = (lo + hi + 1) // 2
        if rows[mid][0] <= t_ns:
            lo = mid
        else:
            hi = mid - 1
    return rows[lo][1][channel]


def decode_uart(rows, channel="D6"):
    """Clock-locked UART decode: one byte per start bit, skip edges inside a frame."""
    edges = []
    prev = None
    for t, vals in rows:
        v = vals[channel]
        if prev is not None and v != prev:
            edges.append(t)
        prev = v

    out = []
    i = 0
    while i < len(edges):
        start = edges[i]
        if level_at(rows, start, channel) != 0:
            i += 1
            continue
        byte_val = 0
        for bit in range(8):
            sample_t = start + int((1.5 + bit) * BIT_NS)
            byte_val |= level_at(rows, sample_t, channel) << bit
        out.append(byte_val)
        frame_end = start + int(9.5 * BIT_NS)
        i += 1
        while i < len(edges) and edges[i] < frame_end:
            i += 1
    return bytes(out)


def parse_i2c(rows):
    prev_scl = 1
    byte_bits = []
    bytes_out = []
    for _, vals in rows:
        scl, sda = vals["D0"], vals["D1"]
        if scl == 1 and prev_scl == 0:
            byte_bits.append(sda)
            if len(byte_bits) == 8:
                bytes_out.append(sum(b << (7 - i) for i, b in enumerate(byte_bits)))
                byte_bits = []
        prev_scl = scl
    return bytes(bytes_out)


def parse_spi_miso(rows):
    cs_prev = 1
    sck_prev = 0
    in_xfer = False
    miso_bits = []
    transfers = []
    for _, vals in rows:
        cs, sck, miso = vals["D5"], vals["D2"], vals["D4"]
        if cs == 0 and cs_prev == 1:
            in_xfer = True
            miso_bits = []
        elif cs == 1 and cs_prev == 0:
            in_xfer = False
            if miso_bits:
                transfers.append(miso_bits)
        if in_xfer and sck == 1 and sck_prev == 0:
            miso_bits.append(miso)
        cs_prev, sck_prev = cs, sck

    out = []
    for bits in transfers:
        for i in range(0, len(bits) - 7, 8):
            out.append(sum(bits[i + j] << (7 - j) for j in range(8)))
    return bytes(out)


def parse_vfhw_records(i2c_bytes: bytes):
    marker = bytes.fromhex("ae0012")
    idx = i2c_bytes.find(marker)
    if idx < 0:
        raise ValueError("VFHW marker ae0012 not found")
    stripped = bytes(b for b in i2c_bytes[idx + len(marker) :] if b != 0x9C)
    records = [stripped[i : i + 5] for i in range(0, len(stripped) - 4, 5)]
    if len(records) != 37:
        raise ValueError(f"expected 37 VFHW records, got {len(records)}")
    return records


def chakra_sort(data: bytes) -> bytes:
    order = sorted(range(len(data)), key=lambda i: CHAKRA[i % 32])
    return bytes(data[i] for i in order)


def xor_midnight_bus(data: bytes) -> bytes:
    return bytes(data[i] ^ XOR_KEY[i % len(XOR_KEY)] for i in range(len(data)))


def recover_message(rows):
    uart = decode_uart(rows)
    halt = uart.find(b"HALT:")
    if halt < 0:
        raise ValueError("HALT marker missing from UART decode")
    part1 = uart[:halt]

    i2c = parse_i2c(rows)
    spi = parse_spi_miso(rows)
    records = parse_vfhw_records(i2c)

    # VFHW indices: byte1 = r[4], byte2 = r[3], UART source = part1 (pre-I2C boot buffer)
    extracted = bytes(
        part1[(rec[4] ^ rec[3]) % len(part1)] for rec in records
    )
    chakra_plain = chakra_sort(extracted)
    final = xor_midnight_bus(chakra_plain)
    return {
        "uart_boot": part1.decode("ascii", errors="replace"),
        "uart_halt": uart[halt:].decode("ascii", errors="replace"),
        "spi_config": spi.decode("ascii", errors="replace").rstrip("\x00"),
        "vfhw_records": len(records),
        "chakra_plaintext": chakra_plain.decode("ascii", errors="replace"),
        "final_message": final.decode("latin-1"),
        "final_hex": final.hex(),
        "flag": f"UNI6CTF{{{final.hex()}}}",
    }


def main():
    rows = load_rows()
    result = recover_message(rows)
    print("SPI config:", result["spi_config"])
    print()
    print("Ceremonial UART boot (decoy):")
    print(result["uart_boot"])
    print()
    print("Ceremonial UART halt (decoy):")
    print(result["uart_halt"])
    print()
    print("Reconciled chakra plaintext (anagram stage):")
    print(result["chakra_plaintext"])
    print()
    print("Final controller message (after midnight-bus XOR):")
    print(result["final_message"])
    print()
    print("Flag:", result["flag"])


if __name__ == "__main__":
    main()
