"""Render full-band test songs with known chords, beats and downbeats (band mode test set).

Each song: drums, bass, keys (held chords, funk stabs, or 16th-note arpeggios in the "arp"
songs; 9ths, 11ths and 13ths voiced in the "ext" songs), a string pad and a sung-like melody
("Voice Oohs"), in General
MIDI through FluidSynth in WSL. A second version of each plays the keys on your Stage-73 V2
(plugin) mixed with the GM band. The answer key is what was sent: chord segments (mir_eval
labels, e.g. "G:maj/3"), beat and downbeat times, and the key.

Writes data/band/<song>[__plugin-keys].wav and .json.

Usage:
  uv run scripts/render_band.py [--only NAME ...]
"""

import argparse
import json
import subprocess
import sys
from pathlib import Path

import mido
import numpy as np
import soundfile as sf

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
from hearsight.harmony import Chord, Key, chord_tones  # noqa: E402
from hearsight.midi_out import midi_track, save_midi  # noqa: E402
from hearsight.pitch import note  # noqa: E402
from hearsight.wsl import to_wsl  # noqa: E402
from render_testset import SOUNDFONT, VST3, render_vst  # noqa: E402

OUT = ROOT / "data" / "band"
SR = 44100
# Roots written in the answer key's labels: flats, in ASCII (data/band/*.json; band_test.py writes the same)
NAMES = ["C", "Db", "D", "Eb", "E", "F", "Gb", "G", "Ab", "A", "Bb", "B"]
MIR_QUALITY = {"": "maj", "m": "min", "7": "7", "maj7": "maj7", "m7": "min7", "dim": "dim", "aug": "aug",
               "sus2": "sus2", "sus4": "sus4", "6": "maj6", "m6": "min6", "dim7": "dim7", "m7♭5": "hdim7",
               # extended chords (hearsight/harmony.py EXTENDED), as mir_eval writes them
               "add9": "maj(9)", "6/9": "maj6(9)", "madd9": "min(9)", "9": "9", "13": "13", "maj9": "maj9",
               "maj13": "maj13", "maj7♯11": "maj7(#11)", "maj9♯11": "maj9(#11)", "m9": "min9", "m11": "min11"}
DEGREE = ["1", "b2", "2", "b3", "3", "4", "b5", "5", "b6", "6", "b7", "7"]

# GM channels and programs
DRUMS, BASS, KEYS, PAD, VOICE = 9, 0, 1, 2, 3
PROGRAMS = {BASS: 33, KEYS: 4, PAD: 48, VOICE: 53}  # fingered bass, e-piano, strings, voice oohs
VOLUME = {DRUMS: 110, BASS: 105, KEYS: 95, PAD: 60, VOICE: 115}
KICK, SNARE, HAT, OPEN_HAT = 36, 38, 42, 46


def ch(root, quality="", bass=None):
    return Chord(note(root), quality, note(bass) if bass else note(root))


# name: (progression [(chord, beats)], bpm, beats per bar, repeats, groove, key, tempo drift)
SONGS = {
    "rock-C": ([(ch("C"), 4), (ch("G", bass="B"), 4), (ch("A", "m"), 4), (ch("F"), 4)], 112, 4, 4, "rock", Key(0, False), 0),
    "funk-Ebm": ([(ch("Eb", "m7"), 4), (ch("Ab", "7"), 4), (ch("Bb", "m7"), 4), (ch("B", "maj7"), 4)], 96, 4, 4, "funk", Key(3, True), 0),
    "waltz-Am": ([(ch("A", "m"), 3), (ch("F"), 3), (ch("C"), 3), (ch("G"), 3)], 96, 3, 5, "waltz", Key(9, True), 0),
    "ten-beat": ([(ch("C"), 2), (ch("Db"), 2), (ch("Eb"), 3), (ch("Ab", bass="Eb"), 3)], 124, 10, 5, "sparse", None, 0),
    "jazz-iiVI": ([(ch("D", "m7"), 4), (ch("G", "7"), 4), (ch("C", "maj7"), 8)], 132, 4, 4, "rock", Key(0, False), 0),
    "rock-drift": ([(ch("C"), 4), (ch("G", bass="B"), 4), (ch("A", "m"), 4), (ch("F"), 4)], 112, 4, 4, "rock", Key(0, False), 0.03),
    # 16th-note keyboard arpeggios over two octaves (fast notes, as in synth-pop)
    "arp-Eb": ([(ch("Eb"), 4), (ch("Bb"), 4), (ch("Ab"), 4), (ch("Bb"), 4)], 90, 4, 4, "arp16", Key(3, False), 0),
    "arp-fast": ([(ch("A", "m"), 4), (ch("F"), 4), (ch("C"), 4), (ch("G"), 4)], 120, 4, 4, "arp16", Key(9, True), 0),
    # Extended chords voiced with their 9ths, 11ths and 13ths, next to the same chords plain (for
    # band mode's extensions from notes): a ii-V-I, a neo-soul loop, pop with 6ths and add9s
    "ext-iiVI": ([(ch("D", "m9"), 4), (ch("G", "13"), 4), (ch("C", "maj9"), 8),
                  (ch("D", "m7"), 4), (ch("G", "7"), 4), (ch("C", "maj7"), 8)], 92, 4, 3, "rock", Key(0, False), 0),
    "ext-neosoul": ([(ch("F", "maj7♯11"), 4), (ch("E", "m11"), 4), (ch("A", "m9"), 4), (ch("D", "13"), 4)],
                    80, 4, 4, "sparse", Key(9, True), 0),
    "ext-pop": ([(ch("C", "6"), 4), (ch("F", "add9"), 4), (ch("A", "m"), 4), (ch("G"), 4),
                 (ch("C"), 4), (ch("F"), 4), (ch("A", "m7"), 4), (ch("G"), 4)], 104, 4, 3, "funk", Key(0, False), 0),
}


def mir_label(c):
    label = f"{NAMES[c.root]}:{MIR_QUALITY[c.quality]}"
    if c.bass != c.root:
        label += "/" + DEGREE[(c.bass - c.root) % 12]
    return label


def beat_times(n, bpm, drift):
    t, out = 1.0, []
    for k in range(n + 1):
        out.append(t)
        t += 60 / (bpm * (1 - drift + 2 * drift * k / max(n, 1)))
    return out


def tones(chord):
    return sorted({(chord.root + i) % 12 for i in chord_tones(chord.quality)})


def near(pc, low):
    """The pitch of pitch class `pc` at or above `low`."""
    return low + (pc - low) % 12


def arrange(song):
    prog, bpm, bar, repeats, groove, key, drift = song
    seq = prog * repeats
    beats = beat_times(sum(b for _, b in seq), bpm, drift)
    rng = np.random.default_rng(len(seq) * 7 + bpm)
    notes = []  # (channel, onset, offset, pitch, velocity)
    chords = []  # (start, end, label)
    k = 0
    scale = sorted({(key.tonic + i) % 12 for i in ((0, 2, 3, 5, 7, 8, 10) if key and key.minor else (0, 2, 4, 5, 7, 9, 11))}) \
        if key else [0, 1, 3, 4, 5, 7, 8, 10]
    melody_pitch = 67
    for chord, length in seq:
        t0, t1 = beats[k], beats[k + length]
        chords.append((t0, t1, mir_label(chord)))
        upper = [near(pc, 52) for pc in tones(chord)]
        bass_root = near(chord.bass, 28)
        fifth = near((chord.root + 7) % 12, bass_root)
        for j in range(length):
            b0, b1 = beats[k + j], beats[k + j + 1]
            d = b1 - b0
            downbeat = (k + j) % bar == 0
            # Drums
            if groove == "funk":
                for s in range(4):
                    notes.append((DRUMS, b0 + s * d / 4, b0 + s * d / 4 + 0.05, HAT, 70 if s % 2 else 90))
                if j % 2 == 0:
                    notes += [(DRUMS, b0, b0 + 0.1, KICK, 110), (DRUMS, b0 + 0.75 * d, b0 + 0.75 * d + 0.1, KICK, 90)]
                else:
                    notes.append((DRUMS, b0, b0 + 0.1, SNARE, 105))
            elif groove == "waltz":
                notes.append((DRUMS, b0, b0 + 0.1, KICK if downbeat else HAT, 105 if downbeat else 75))
                if not downbeat:
                    notes.append((DRUMS, b0, b0 + 0.1, SNARE, 70))
            elif groove == "sparse":
                notes.append((DRUMS, b0, b0 + 0.05, HAT, 65))
                if downbeat:
                    notes.append((DRUMS, b0, b0 + 0.1, KICK, 100))
                elif j == 1:
                    notes.append((DRUMS, b0, b0 + 0.1, SNARE, 85))
            else:  # rock
                notes += [(DRUMS, b0 + h * d / 2, b0 + h * d / 2 + 0.05, HAT, 80) for h in range(2)]
                notes.append((DRUMS, b0, b0 + 0.1, KICK if (k + j) % 2 == 0 else SNARE, 105))
            # Bass
            if groove == "funk":
                for s, p in ((0, bass_root), (0.5, bass_root + 12), (0.75, fifth)):
                    notes.append((BASS, b0 + s * d, b0 + s * d + 0.2 * d, p, 100))
            elif groove == "sparse":
                notes += [(BASS, b0, b1 - 0.05, bass_root, 100)]
            else:
                notes.append((BASS, b0, b0 + 0.45 * d, bass_root if j % 2 == 0 else fifth, 100))
                notes.append((BASS, b0 + d / 2, b0 + 0.95 * d, bass_root, 85))
            # Keys
            if groove == "funk":
                for s in (0.5, 0.75):
                    notes += [(KEYS, b0 + s * d, b0 + s * d + 0.15 * d, p, 85) for p in upper]
            elif groove == "sparse":
                if j == 0:
                    notes += [(KEYS, t0, t1 - 0.05, p, 80) for p in upper]
            elif groove == "arp16":  # chord tones up two octaves and back, in sixteenths
                rising = upper + [p + 12 for p in upper]
                pattern = rising + rising[-2:0:-1]
                for s in range(4):
                    p = pattern[(4 * (k + j) + s) % len(pattern)]
                    notes.append((KEYS, b0 + s * d / 4, b0 + (s + 0.9) * d / 4, p, 85 if s == 0 else 72))
            else:
                notes += [(KEYS, b0, b0 + 0.8 * d, p, 80) for p in upper]
            # Melody: mostly chord tones on the beat, a passing scale note on the off-beat
            target = min((near(pc, 60) + o for pc in tones(chord) for o in (0, 12) if near(pc, 60) + o <= 81),
                         key=lambda p: abs(p - melody_pitch) + rng.uniform(0, 4))
            notes.append((VOICE, b0, b0 + 0.48 * d, target, 100))
            if rng.random() < 0.6:
                passing = min((near(pc, 60) + o for pc in scale for o in (0, 12) if near(pc, 60) + o <= 81),
                              key=lambda p: abs(p - target - rng.choice([-2, 2])))
                notes.append((VOICE, b0 + d / 2, b0 + 0.95 * d, passing, 90))
            melody_pitch = target
        # Pad: chord tones an octave up, held
        notes += [(PAD, t0, t1 - 0.02, p + 12, 60) for p in upper]
        k += length
    downbeats = [beats[i] for i in range(len(beats) - 1) if i % bar == 0]
    return notes, chords, beats[:-1], downbeats


def write_midi(notes, path, channels):
    msgs = []
    for chn in channels:
        if chn in PROGRAMS:
            msgs.append((0, mido.Message("program_change", channel=chn, program=PROGRAMS[chn])))
        msgs.append((0, mido.Message("control_change", channel=chn, control=7, value=VOLUME[chn])))
    for chn, on, off, p, v in notes:
        if chn in channels:
            msgs.append((on, mido.Message("note_on", channel=chn, note=p, velocity=v)))
            msgs.append((off, mido.Message("note_off", channel=chn, note=p, velocity=0)))
    msgs.sort(key=lambda m: (m[0], m[1].type == "note_on"))
    head = [mido.MetaMessage("set_tempo", tempo=500000, time=0)]  # 960 ticks per second
    save_midi(path, [midi_track([(round(t * 960), m) for t, m in msgs], head)])


def fluidsynth(mid_path, wav_path):
    subprocess.run(["wsl", "-d", "Ubuntu-24.04", "--", "fluidsynth", "-ni", "-q", "-g", "0.5", "-r", str(SR),
                    "-F", to_wsl(wav_path.resolve()), SOUNDFONT, to_wsl(mid_path.resolve())], check=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", nargs="+")
    args = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    from pedalboard import load_plugin
    keys_plugin = load_plugin(str(VST3 / "Stage-73 V2.vst3"))

    for name, song in SONGS.items():
        if args.only and name not in args.only:
            continue
        notes, chords, beats, downbeats = arrange(song)
        key = song[5]
        truth = {"chords": chords, "beats": beats, "downbeats": downbeats, "bpm": song[1],
                 "beats_per_bar": song[2], "key": [key.tonic, key.minor] if key else None}

        # 1. All General MIDI
        mid = OUT / f"{name}.mid"
        write_midi(notes, mid, [DRUMS, BASS, KEYS, PAD, VOICE])
        fluidsynth(mid, OUT / f"{name}.wav")
        mid.unlink()
        (OUT / f"{name}.json").write_text(json.dumps(truth))

        # 2. Keys on your Stage-73, mixed with the rest in GM
        rest = OUT / f"{name}__rest.mid"
        write_midi(notes, rest, [DRUMS, BASS, PAD, VOICE])
        fluidsynth(rest, OUT / f"{name}__rest.wav")
        rest.unlink()
        keys_notes = [(on, off, p, v) for c, on, off, p, v in notes if c == KEYS]
        keys_wav = OUT / f"{name}__keys.wav"
        render_vst(keys_plugin, keys_notes, [(max(n[1] for n in keys_notes) + 1, 0)], keys_wav)
        a, _ = sf.read(OUT / f"{name}__rest.wav", dtype="float32")
        b, _ = sf.read(keys_wav, dtype="float32")
        n = max(len(a), len(b))
        a = np.pad(a, ((0, n - len(a)), (0, 0)))
        b = np.pad(b, ((0, n - len(b)), (0, 0)))
        mix = a / max(np.abs(a).max(), 1e-6) * 0.7 + b * 0.5
        sf.write(OUT / f"{name}__plugin-keys.wav", (mix / np.abs(mix).max() * 0.9).astype(np.float32), SR)
        (OUT / f"{name}__plugin-keys.json").write_text(json.dumps(truth))
        (OUT / f"{name}__rest.wav").unlink()
        keys_wav.unlink()
        print(f"{name}: {len(chords)} chords, {len(beats)} beats, {beats[-1]:.0f} s", flush=True)


if __name__ == "__main__":
    main()
