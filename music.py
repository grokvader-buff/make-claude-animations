#!/usr/bin/env python3
"""Synthesize a royalty-free backing track (original, generated from scratch).

  python music.py -o music.wav --mood hopeful --seconds 13 --hits 4.0,9.5
"""
import argparse
import wave

import numpy as np

SR = 44100
MOODS = {  # bpm, chord progression as MIDI notes
    "hopeful": (112, [[60, 64, 67], [67, 71, 74], [69, 72, 76], [65, 69, 72]]),
    "calm": (76, [[60, 64, 67, 71], [57, 60, 64, 67], [53, 57, 60, 64], [55, 59, 62, 65]]),
    "battle": (150, [[57, 60, 64], [53, 57, 60], [55, 59, 62], [52, 56, 59]]),
    "mystery": (88, [[57, 60, 64], [58, 62, 65], [57, 60, 64], [56, 59, 62]]),
    "comedy": (128, [[60, 64, 67], [65, 69, 72], [62, 65, 69], [67, 71, 74]]),
}


def hz(m):
    return 440 * 2 ** ((m - 69) / 12)


def note(freq, dur, decay=4.0, bright=0.3):
    t = np.arange(int(dur * SR)) / SR
    wave_ = np.sin(2 * np.pi * freq * t) + bright * np.sin(4 * np.pi * freq * t)
    env = np.minimum(1, t / .01) * np.exp(-decay * t) * np.minimum(1, (dur - t) / .02)
    return wave_ * env


def add(mix, start, sig, gain):
    i = int(start * SR)
    if i < len(mix):
        n = min(len(sig), len(mix) - i)
        mix[i:i + n] += sig[:n] * gain


def make(mood, seconds, hits=()):
    bpm, chords = MOODS[mood]
    beat = 60 / bpm
    mix = np.zeros(int(seconds * SR))
    rng = np.random.default_rng(7)
    k = 0
    while k * beat < seconds:
        chord = chords[(k // 4) % len(chords)]
        start = k * beat
        if k % 4 == 0:
            for m in chord:
                add(mix, start, note(hz(m), beat * 4, .7, .15), .09)
            add(mix, start, note(hz(chord[0] - 24), beat * 2, 1.5), .22)
        for j in range(2):  # eighth-note arpeggio
            m = chord[(k * 2 + j) % len(chord)] + 12
            add(mix, start + j * beat / 2, note(hz(m), beat / 2, 7), .12)
        if mood in ("battle", "hopeful", "comedy"):
            t = np.arange(int(.18 * SR)) / SR
            add(mix, start, np.sin(2 * np.pi * (90 * t - 120 * t * t)) * np.exp(-18 * t), .35)
            add(mix, start + beat / 2, rng.uniform(-1, 1, int(.05 * SR)) * np.linspace(1, 0, int(.05 * SR)), .05)
        k += 1
    for h in hits:  # impact: low boom plus noise swell leading in
        t = np.arange(int(1.2 * SR)) / SR
        add(mix, h, np.sin(2 * np.pi * 52 * t) * np.exp(-3.5 * t), .6)
        n = int(.5 * SR)
        add(mix, max(0, h - .5), rng.uniform(-1, 1, n) * np.linspace(0, 1, n) ** 3, .14)
    fin, fout = int(.15 * SR), int(1.0 * SR)
    mix[:fin] *= np.linspace(0, 1, fin)
    mix[-fout:] *= np.linspace(1, 0, fout)
    return mix / max(1e-9, np.abs(mix).max()) * .8


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("-o", "--out", default="music.wav")
    ap.add_argument("--mood", choices=MOODS, default="hopeful")
    ap.add_argument("--seconds", type=float, default=13.0)
    ap.add_argument("--hits", default="", help="comma-separated impact times")
    a = ap.parse_args()
    if a.seconds < 2:
        ap.error("--seconds must be at least 2")
    hits = [float(x) for x in a.hits.split(",") if x]
    data = (make(a.mood, a.seconds, hits) * 32767).astype(np.int16)
    with wave.open(a.out, "wb") as f:
        f.setnchannels(1)
        f.setsampwidth(2)
        f.setframerate(SR)
        f.writeframes(data.tobytes())
    print(f"wrote {a.out}")


if __name__ == "__main__":
    main()
