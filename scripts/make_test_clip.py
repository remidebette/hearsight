"""Generate a synthetic piano clip with a known list of notes (the answer key).

Writes data/test_synth.wav and data/test_synth_notes.json.
The sound is additive synthesis (inharmonic partials, per-partial decay, detuned
strings, hammer noise). It is not a real piano, so it is only a sanity check.
"""

import json
from pathlib import Path

import numpy as np
import soundfile as sf

SR = 44100
BEAT = 0.6  # 100 bpm
ROOT = Path(__file__).resolve().parent.parent
rng = np.random.default_rng(0)


def piano_tone(pitch, velocity, duration):
    f0 = 440.0 * 2 ** ((pitch - 69) / 12)
    release = 0.12
    n = int((duration + release + 0.05) * SR)
    t = np.arange(n) / SR
    gain = (velocity / 127) ** 1.5
    t0 = 4.0 * 2 ** (-(pitch - 60) / 18)  # low notes ring longer
    brightness = 0.6 + 0.8 * velocity / 127
    out = np.zeros(n)
    k = 1
    while True:
        fk = k * f0 * np.sqrt(1 + 1e-4 * k * k)
        if fk > 8000 or k > 40:
            break
        amp = k ** -(1.6 / brightness)
        tau = t0 / (1 + 0.4 * k)
        for detune in (-0.6, 0.6):  # two strings per note, slightly detuned
            phase = rng.uniform(0, 2 * np.pi)
            out += amp * np.exp(-t / tau) * np.sin(2 * np.pi * (fk + detune) * t + phase)
        k += 1
    # Hammer attack: short burst of noise
    noise = rng.standard_normal(n) * np.exp(-t / 0.008) * 0.3
    out += noise
    out *= np.minimum(t / 0.002, 1.0)
    # Damper: fast decay after key release
    damp = np.where(t < duration, 1.0, np.exp(-(t - duration) / (release / 4)))
    return gain * out * damp / 4


def build_score():
    notes = []  # (onset, offset, pitch, velocity)
    t = 0.5

    def add(pitches, onset, dur, vel=80):
        for p in pitches:
            notes.append((onset, onset + dur, p, vel))

    # 1. C major scale up and down, eighth notes
    scale = [60, 62, 64, 65, 67, 69, 71, 72]
    for p in scale + scale[::-1][1:]:
        add([p], t, BEAT / 2 * 0.9)
        t += BEAT / 2
    t += BEAT

    # 2. Block chords: C, Am, F, G7 (bass + right hand), half notes
    chords = [
        [48, 64, 67, 72],
        [45, 64, 69, 72],
        [41, 65, 69, 72],
        [43, 65, 67, 71, 74],
    ]
    for c in chords:
        add(c, t, BEAT * 2 * 0.95, vel=90)
        t += BEAT * 2
    t += BEAT

    # 3. Melody over held left-hand chords
    melody = [76, 74, 72, 74, 76, 76, 76, 74, 74, 74, 76, 79]
    lh = [[48, 55, 60], [43, 50, 55], [48, 55, 60]]
    for i, p in enumerate(melody):
        if i % 4 == 0:
            add(lh[(i // 4) % len(lh)], t, BEAT * 4 * 0.95, vel=60)
        add([p], t, BEAT * 0.9, vel=95)
        t += BEAT
    t += BEAT

    # 4. Fast arpeggio, sixteenth notes over two octaves
    arp = [57, 60, 64, 69, 72, 76, 81, 76, 72, 69, 64, 60]
    for p in arp * 2:
        add([p], t, BEAT / 4 * 0.9, vel=75)
        t += BEAT / 4
    t += BEAT

    # 5. Range check: low bass and high notes, soft and loud
    for p, v in [(33, 100), (40, 70), (96, 90), (91, 50), (28, 110)]:
        add([p], t, BEAT * 1.5, vel=v)
        t += BEAT * 2

    return notes, t + 1.0


def main():
    notes, total = build_score()
    audio = np.zeros(int(total * SR) + SR)
    for onset, offset, pitch, vel in notes:
        tone = piano_tone(pitch, vel, offset - onset)
        i = int(onset * SR)
        audio[i:i + len(tone)] += tone[: len(audio) - i]
    audio /= np.abs(audio).max() / 0.9
    # Light reverb-ish tail so it is not perfectly dry
    ir = rng.standard_normal(int(0.4 * SR)) * np.exp(-np.arange(int(0.4 * SR)) / (0.08 * SR)) * 0.02
    audio = np.convolve(audio, np.concatenate(([1.0], ir)))[: len(audio)]
    audio /= np.abs(audio).max() / 0.9

    out_dir = ROOT / "data"
    out_dir.mkdir(exist_ok=True)
    sf.write(out_dir / "test_synth.wav", audio.astype(np.float32), SR)
    with open(out_dir / "test_synth_notes.json", "w") as f:
        json.dump([{"onset": a, "offset": b, "pitch": p, "velocity": v} for a, b, p, v in notes], f, indent=1)
    print(f"{len(notes)} notes, {len(audio) / SR:.1f} s -> data/test_synth.wav")


if __name__ == "__main__":
    main()
