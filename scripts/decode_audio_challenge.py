#!/usr/bin/env python3
"""Decode the three audio password parts from Audio_Challenge.zip."""

import wave
import numpy as np
from scipy.signal import butter, filtfilt, spectrogram
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AUDIO = ROOT / "Audio" / "audio_parts"

MORSE = {
    ".-": "A", "-...": "B", "-.-.": "C", "-..": "D", ".": "E", "..-.": "F",
    "--.": "G", "....": "H", "..": "I", ".---": "J", "-.-": "K", ".-..": "L",
    "--": "M", "-.": "N", "---": "O", ".--.": "P", "--.-": "Q", ".-.": "R",
    "...": "S", "-": "T", "..-": "U", "...-": "V", ".--": "W", "-..-": "X",
    "-.--": "Y", "--..": "Z",
}


def load_wav(path: Path):
    with wave.open(str(path)) as w:
        rate = w.getframerate()
        data = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16)
    return data.astype(float), rate


def decode_morse(path: Path) -> str:
    data, rate = load_wav(path)
    nyq = rate / 2
    b, a = butter(4, [500 / nyq, 700 / nyq], btype="band")
    filtered = filtfilt(b, a, data)
    envelope = np.abs(filtered)
    win = int(rate * 0.02)
    envelope = np.convolve(envelope, np.ones(win) / win, mode="same")
    thresh = envelope.max() * 0.3
    on = envelope > thresh
    changes = np.diff(on.astype(int))
    starts = list(np.where(changes == 1)[0] + 1)
    ends = list(np.where(changes == -1)[0] + 1)
    if on[0]:
        starts = [0] + starts
    if on[-1]:
        ends = ends + [len(on)]
    on_durs = [(e - s) / rate for s, e in zip(starts, ends)]
    unit = float(np.median(on_durs))
    symbols = []
    for i, dur in enumerate(on_durs):
        symbols.append("." if dur < unit * 1.5 else "-")
        if i < len(starts) - 1:
            gap = (starts[i + 1] - ends[i]) / rate
            if gap > unit * 5:
                symbols.append(" / ")
            elif gap > unit * 2:
                symbols.append(" ")
    morse = "".join(symbols)
    out = []
    for word in morse.split("/"):
        for ch in word.strip().split():
            out.append(MORSE.get(ch, "?"))
        out.append(" ")
    return "".join(out).strip()


def decode_dtmf_digits(path: Path) -> str:
    """Return raw DTMF digit stream from Part2."""
    DTMF = {
        (697, 1209): "1", (697, 1336): "2", (697, 1477): "3", (697, 1633): "A",
        (770, 1209): "4", (770, 1336): "5", (770, 1477): "6", (770, 1633): "B",
        (852, 1209): "7", (852, 1336): "8", (852, 1477): "9", (852, 1633): "C",
        (941, 1209): "*", (941, 1336): "0", (941, 1477): "#", (941, 1633): "D",
    }
    LOW = [697, 770, 852, 941]
    HIGH = [1209, 1336, 1477, 1633]
    data, rate = load_wav(path)
    nyq = rate / 2
    b, a = butter(2, [650 / nyq, 1700 / nyq], btype="band")
    filtered = filtfilt(b, a, data)
    envelope = np.abs(filtered)
    win = int(rate * 0.01)
    envelope = np.convolve(envelope, np.ones(win) / win, mode="same")
    thresh = envelope.max() * 0.25
    on = envelope > thresh
    changes = np.diff(on.astype(int))
    starts = list(np.where(changes == 1)[0] + 1)
    ends = list(np.where(changes == -1)[0] + 1)
    if on[0]:
        starts = [0] + starts
    if on[-1]:
        ends = ends + [len(on)]
    digits = []
    for s, e in zip(starts, ends):
        chunk = data[s:e]
        fft = np.abs(np.fft.rfft(chunk))
        freqs = np.fft.rfftfreq(len(chunk), 1 / rate)

        def peak(targets):
            best_f, best_p = None, 0
            for t in targets:
                idx = np.argmin(np.abs(freqs - t))
                p = fft[idx]
                if p > best_p:
                    best_p, best_f = p, freqs[idx]
            return best_f

        fl, fh = peak(LOW), peak(HIGH)
        cl = LOW[min(range(4), key=lambda i: abs(LOW[i] - fl))]
        ch = HIGH[min(range(4), key=lambda i: abs(HIGH[i] - fh))]
        digits.append(DTMF[(cl, ch)])
    return "".join(digits)


def part3_spectrogram_hint(path: Path) -> str:
    """Part3 hides text in the spectrogram (visual steganography)."""
    data, rate = load_wav(path)
    out = ROOT / "Audio" / "part3_spectrogram.png"
    f, t, Sxx = spectrogram(data, rate, nperseg=8192, noverlap=8192 - 256)
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    plt.figure(figsize=(30, 10))
    plt.pcolormesh(t, f, 10 * np.log10(Sxx + 1e-10), shading="gouraud", cmap="inferno")
    plt.ylim(500, 5000)
    plt.savefig(out, dpi=200, bbox_inches="tight")
    plt.close()
    return "freedom (read from spectrogram image)"


def main():
    part1 = decode_morse(AUDIO / "Part1.wav")
    part2_digits = decode_dtmf_digits(AUDIO / "Part2.wav")
    part3 = part3_spectrogram_hint(AUDIO / "Part3.wav")

    print("Part 1 (Morse):", part1)
    print("Part 2 (DTMF digits):", part2_digits)
    print("Part 2 (use AudioCipher DTMF decode for text): see audiocipher.app/app")
    print("Part 3 (spectrogram):", part3)
    print()
    print("Join the three password parts, then unzip Audio/challenge.zip")
    print("Suggested trial (AudioCipher DTMF decode): INDIA + 1A1A1A1AA1DD1DD11DD1 + freedom")


if __name__ == "__main__":
    main()
