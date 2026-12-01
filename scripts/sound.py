#!/usr/bin/env python3
"""Write public/beat.wav: an original demonstration drum track for the video.

Synthesised here from scratch (no samples, no third-party music), so it can be
published freely. 120 bpm, so every scene change in src/Wrapped.tsx lands on a
beat. Change SECTIONS if the scene durations change. Standard library only.
"""
import math
import random
import struct
import wave
from pathlib import Path

RATE = 44100
BEAT = 0.5  # seconds at 120 bpm
rng = random.Random(2026)  # same track on every run


def tone(start_hz, end_hz, length, decay, drive=1.0):
    out, phase = [], 0.0
    for i in range(int(length * RATE)):
        t = i / RATE
        hz = end_hz + (start_hz - end_hz) * math.exp(-t * 30)
        phase += 2 * math.pi * hz / RATE
        attack = min(t / 0.002, 1.0)
        out.append(math.tanh(drive * math.sin(phase)) * math.exp(-t * decay) * attack)
    return out


def noise(length, decay, low, high):
    """Noise kept roughly between two one-pole filter corners."""
    a_low = math.exp(-2 * math.pi * high / RATE)
    a_high = math.exp(-2 * math.pi * low / RATE)
    out, lp, slow = [], 0.0, 0.0
    for i in range(int(length * RATE)):
        t = i / RATE
        lp = (1 - a_low) * rng.uniform(-1, 1) + a_low * lp
        slow = (1 - a_high) * lp + a_high * slow
        out.append((lp - slow) * math.exp(-t * decay) * min(t / 0.001, 1.0))
    return out


def mixed(*parts):
    size = max(len(samples) for samples, _ in parts)
    out = [0.0] * size
    for samples, gain in parts:
        for i, value in enumerate(samples):
            out[i] += value * gain
    return out


def clap():
    """A few hands that do not land at exactly the same moment."""
    out = [0.0] * int(0.28 * RATE)
    for _ in range(6):
        offset = int(rng.uniform(0, 0.022) * RATE)
        for i, value in enumerate(noise(0.2, 32, 900, 4200)):
            if offset + i < len(out):
                out[offset + i] += value * 0.55
    return out


KICK = tone(150, 48, 0.4, 9, 1.8)
SURDO = tone(110, 66, 0.7, 5, 1.3)
SNARE = mixed((noise(0.22, 22, 1200, 7500), 1.4), (tone(260, 180, 0.15, 28), 0.5))
SHAKER = noise(0.09, 45, 5000, 12000)
CLAPS = [clap() for _ in range(4)]

# (start second, end second, parts playing)
SECTIONS = [
    (0.0, 2.5, {"surdo"}),
    (2.5, 7.0, {"surdo", "kick"}),
    (7.0, 12.5, {"surdo", "kick", "clap"}),
    (12.5, 17.5, {"surdo", "kick", "clap", "shaker"}),
    (17.5, 25.5, {"surdo", "kick", "clap", "shaker", "snare"}),
    (25.5, 29.5, {"surdo", "clap"}),
    (29.5, 34.5, {"surdo", "kick", "shaker", "snare"}),
    (34.5, 39.0, {"surdo", "kick", "clap", "shaker", "snare"}),
]
LENGTH = 40.0

# One bar of four beats: (position in beats, loudness).
PATTERNS = {
    "kick": [(0, 1.0), (2, 0.9), (2.75, 0.55)],
    "surdo": [(1, 0.85), (3, 1.0)],
    "snare": [(1, 0.55), (1.75, 0.25), (2.5, 0.3), (3, 0.6), (3.5, 0.25), (3.75, 0.35)],
    "shaker": [(i / 2, 0.22 if i % 2 else 0.34) for i in range(8)],
    "clap": [(0, 0.6), (1, 0.6), (2, 0.65), (2.5, 0.55), (3, 0.7)],
}


def main():
    track = [0.0] * int(LENGTH * RATE)

    def add(samples, when, gain):
        start = max(int((when + rng.uniform(-0.006, 0.006)) * RATE), 0)
        gain *= rng.uniform(0.9, 1.08)
        for i, value in enumerate(samples[: len(track) - start]):
            track[start + i] += value * gain

    voices = {"kick": KICK, "surdo": SURDO, "snare": SNARE, "shaker": SHAKER}
    for start, end, parts in SECTIONS:
        bar = start
        while bar < end - 0.01:
            for part in parts:
                for beat, level in PATTERNS[part]:
                    when = bar + beat * BEAT
                    if when < end - 0.01:
                        sample = rng.choice(CLAPS) if part == "clap" else voices[part]
                        add(sample, when, level)
            bar += 4 * BEAT
    # A short snare roll leads into each scene change; the change itself gets a big hit.
    for start, _, _ in SECTIONS[1:]:
        for step in range(4):
            add(SNARE, start - 0.5 + step * 0.125, 0.2 + step * 0.12)
        add(KICK, start, 0.7)
        add(SURDO, start, 0.7)
    for samples, gain in ((KICK, 1.2), (SURDO, 1.2), (SNARE, 0.8), (CLAPS[0], 0.9)):
        add(samples, 39.0, gain)

    peak = max(abs(v) for v in track)
    frames = bytearray()
    for i, value in enumerate(track):
        fade = min((LENGTH - i / RATE) / 0.15, 1.0)
        shaped = math.tanh(3.6 * value / peak) / math.tanh(3.6)
        frames += struct.pack("<h", int(shaped * fade * 0.92 * 32767))
    target = Path(__file__).resolve().parents[1] / "public" / "beat.wav"
    with wave.open(str(target), "wb") as out:
        out.setnchannels(1)
        out.setsampwidth(2)
        out.setframerate(RATE)
        out.writeframes(bytes(frames))
    print(target)


if __name__ == "__main__":
    main()
