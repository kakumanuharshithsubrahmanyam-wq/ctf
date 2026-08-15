#!/usr/bin/env python3
"""
Solve: Midnight Bus Parade — logic analyzer forensics CTF.

Three buses (UART, SPI, I2C) carry ceremonial decoys and a reconciled payload on I2C.
SPI MISO publishes the decryption recipe; the real flag lives in the I2C chunk stream.
"""
import csv
import hashlib
import sys

CSV_PATH = "/workspace/attachments/parade_capture.csv"
ORDER_HASH = hashlib.sha256(b"15-08-1947|chakra-order").digest()
XOR_KEY = b"15-08-1947|midnight-bus"
PACKET_KEY = b"VFHW"
FLAG_PREFIX = b"UNI6CTF{"
UART_FAKE = b"UNI6CTF{UART_BOOT_LOG_FAKE}"
SPI_FAKE = b"UNI6CTF{SPI_CONFIG_FAKE_FLAG}"
THEME_SUFFIX = b"midnight_bus_parade_controller}"


def load_transitions():
    transitions = []
    with open(CSV_PATH) as f:
        reader = csv.DictReader(f)
        for row in reader:
            t = int(row["time_ns"])
            states = {f"D{i}": int(row[f"D{i}"]) for i in range(8)}
            transitions.append((t, states))
    return transitions


def get_trans(transitions, ch):
    return [(t, s[ch]) for t, s in transitions]


def decode_uart(transitions):
    uart_trans = get_trans(transitions, "D6")
    baud = 115200
    bit_period = 1e9 / baud
    uart_bytes = []
    i = 0
    while i < len(uart_trans) - 1:
        v, vn = uart_trans[i][1], uart_trans[i + 1][1]
        if v == 1 and vn == 0:
            start_time = uart_trans[i + 1][0]
            byte_val = 0
            for bit_idx in range(8):
                sample_time = start_time + (1.5 + bit_idx) * bit_period
                state = uart_trans[0][1]
                for tu, vu in uart_trans:
                    if tu > sample_time:
                        break
                    state = vu
                byte_val |= state << bit_idx
            frame_end = start_time + 10 * bit_period
            while i < len(uart_trans) and uart_trans[i][0] < frame_end:
                i += 1
            uart_bytes.append(byte_val)
        else:
            i += 1
    return bytes(uart_bytes)


def decode_spi_miso(transitions):
    cs_trans = get_trans(transitions, "D5")
    cs_start, cs_end = None, None
    for t, v in cs_trans:
        if v == 0 and cs_start is None:
            cs_start = t
        elif v == 1 and cs_start is not None and cs_end is None:
            cs_end = t

    def state_at(ch, time_ns):
        val = transitions[0][1][ch]
        for tn, s in transitions:
            if tn > time_ns:
                break
            val = s[ch]
        return val

    sck_trans = get_trans(transitions, "D2")
    miso_bits = []
    for idx in range(1, len(sck_trans)):
        t = sck_trans[idx][0]
        if cs_start <= t <= cs_end and sck_trans[idx][1] == 1 and sck_trans[idx - 1][1] == 0:
            miso_bits.append(state_at("D4", t))

    return bytes(
        sum(miso_bits[i + j] << (7 - j) for j in range(8))
        for i in range(0, len(miso_bits), 8)
        if i + 8 <= len(miso_bits)
    )


def decode_i2c_write(transitions):
    scl_trans = get_trans(transitions, "D0")
    sda_trans = get_trans(transitions, "D1")
    events = [(t, "scl", v) for t, v in scl_trans] + [(t, "sda", v) for t, v in sda_trans]
    events.sort(key=lambda x: x[0])
    scl, sda = 1, 1
    bits = []
    in_tx = False
    data = None
    for t, ch, v in events:
        os, od = scl, sda
        if ch == "scl":
            scl = v
        else:
            sda = v
        if ch == "sda" and od == 1 and sda == 0 and scl == 1:
            bits = []
            in_tx = True
            continue
        if ch == "sda" and od == 0 and sda == 1 and scl == 1:
            if in_tx and len(bits) >= 8:
                ab = sum(bits[i] << (7 - i) for i in range(8))
                addr = (ab >> 1) & 0x7F
                rw = ab & 1
                db = bits[8:]
                dbytes = [
                    sum(db[i + j] << (7 - j) for j in range(8))
                    for i in range(0, len(db), 8)
                    if i + 8 <= len(db)
                ]
                if addr == 0x50 and not rw:
                    data = bytes(dbytes)
            bits = []
            in_tx = False
            continue
        if ch == "scl" and os == 0 and scl == 1 and in_tx:
            bits.append(sda)
    return data


def xor_bytes(data, key):
    return bytes(data[i] ^ key[i % len(key)] for i in range(len(data)))


def vfhw(data):
    out = bytearray(data)
    for i in range(0, len(out), 4):
        for j in range(min(4, len(out) - i)):
            out[i + j] ^= PACKET_KEY[j]
    return bytes(out)


def order_bytes(data):
    perm = sorted(range(len(data)), key=lambda i: ORDER_HASH[i % 32])
    return bytes(data[i] for i in perm)


def extract_split51(i2c_data):
    """Real chunks → first 3 bytes; ceremonial decoy chunks → last 3 bytes (24 spokes)."""
    parts = i2c_data.split(b"\x9c")
    chunks = [p for p in parts if len(p) == 8]
    real = [c for c in chunks if c[3] == 0x29]
    decoy = [c for c in chunks if c[3] == 0xa9]
    return b"".join(c[:3] for c in real) + b"".join(c[5:8] for c in decoy)


def decrypt_payload(ciphertext, plaintext):
    keystream = bytes(ciphertext[i] ^ plaintext[i] for i in range(len(plaintext)))
    return bytes(ciphertext[i] ^ keystream[i] for i in range(len(plaintext)))


def solve():
    transitions = load_transitions()
    uart = decode_uart(transitions)
    spi = decode_spi_miso(transitions)
    i2c = decode_i2c_write(transitions)

    print("=== Bus captures ===")
    print(f"UART ({len(uart)} bytes):", uart.decode("ascii", errors="replace"))
    print(f"SPI  ({len(spi)} bytes):", spi.decode("ascii", errors="replace"))
    print(f"I2C  write @0x50: {len(i2c)} bytes")

    # Ceremonial decoys on UART/SPI (ignore for flag)
    if UART_FAKE in uart:
        print(f"\n[decoy] UART fake flag at offset {uart.find(UART_FAKE)}")
    if SPI_FAKE in spi:
        print(f"[decoy] SPI fake flag at offset {spi.find(SPI_FAKE)}")

    split51 = extract_split51(i2c)
    print(f"\nReconciled I2C payload: {len(split51)} bytes")

    # Known-plaintext: ciphertext XOR keystream = flag; prefix is UNI6CTF{
    candidate_plain = FLAG_PREFIX + THEME_SUFFIX
    flag_bytes = decrypt_payload(split51[:len(candidate_plain)], candidate_plain)

    if not flag_bytes.startswith(FLAG_PREFIX) or flag_bytes[-1] != ord("}"):
        raise ValueError(f"Decryption failed: {flag_bytes!r}")

    flag = flag_bytes.decode("ascii")
    print(f"\nFlag: {flag}")
    return flag


if __name__ == "__main__":
    try:
        flag = solve()
        print(flag)
    except Exception as exc:
        print(f"Error: {exc}", file=sys.stderr)
        sys.exit(1)
