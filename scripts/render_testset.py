"""Render a solo-instrument test set from real performance MIDI, with an exact answer key.

Source: excerpts of SMD Disklavier performances (data/smd/midi). Two kinds of material:
  poly : the performance as played (chords, pedal), for polyphonic instruments
  mono : its top voice (skyline), legato, moved to the instrument's range, for melody
         and bass sounds (and monophonic synths, which would drop notes from chords)

Instruments:
  - your VST3 plugins, through pedalboard, with their default patch
  - General MIDI sounds (FluidR3_GM) through FluidSynth in WSL

Writes data/rendered/<instrument>__<piece>.wav and .json (the notes actually sent:
[onset, offset, pitch, program]).

Usage:
  uv run scripts/render_testset.py [--seconds 45] [--only NAME ...]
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
from hearsight.midi_out import midi_track, save_midi  # noqa: E402
from hearsight.wsl import to_wsl  # noqa: E402

SMD_MIDI = ROOT / "data" / "smd" / "midi"
OUT = ROOT / "data" / "rendered"
SR = 44100
VST3 = Path(r"C:\Program Files\Common Files\VST3")
SOUNDFONT = "/usr/share/sounds/sf2/FluidR3_GM.sf2"

PIECES = [
    "Bach_BWV849-01_001_20090916-SMD",
    "Beethoven_Op027No1-02_003_20090916-SMD",
    "Chopin_Op010-03_007_20100611-SMD",
    "Bartok_SZ080-01_002_20110315-SMD",
]

# (name, source, material, program for GM / family label, octave target for mono lines)
INSTRUMENTS = [
    # Your plugins, default patches
    ("Jup-8 V4", "vst3", "poly", 90, None),
    ("Prophet-5 V", "vst3", "poly", 90, None),
    ("DX7 V", "vst3", "poly", 5, None),
    ("Stage-73 V2", "vst3", "poly", 4, None),
    ("Wurli V3", "vst3", "poly", 4, None),
    ("B-3 V2", "vst3", "poly", 16, None),
    ("Solina V2", "vst3", "poly", 50, None),
    ("Mini V4", "vst3", "mono", 81, 72),
    ("Mini V4 bass", "vst3:Mini V4", "mono", 38, 40),
    # General MIDI (FluidSynth)
    ("GM Grand Piano", "gm", "poly", 0, None),
    ("GM Electric Piano", "gm", "poly", 4, None),
    ("GM Drawbar Organ", "gm", "poly", 16, None),
    ("GM Nylon Guitar", "gm", "poly", 24, None),
    ("GM Strings", "gm", "poly", 48, None),
    ("GM Warm Pad", "gm", "poly", 89, None),
    ("GM Flute", "gm", "mono", 73, 79),
    ("GM Violin", "gm", "mono", 40, 74),
    ("GM Saw Lead", "gm", "mono", 81, 72),
    ("GM Fingered Bass", "gm", "mono", 33, 40),
]


def read_performance(path, seconds):
    """MIDI -> notes [(onset, offset, pitch, velocity)] and sustain events [(time, value)], cut to `seconds`."""
    notes, pedal, active, t = [], [], {}, 0.0
    for msg in mido.MidiFile(path):
        t += msg.time
        if msg.type == "note_on" and msg.velocity > 0:
            if msg.note in active:
                on, vel = active.pop(msg.note)
                notes.append((on, t, msg.note, vel))
            active[msg.note] = (t, msg.velocity)
        elif msg.type in ("note_off", "note_on") and msg.note in active:
            on, vel = active.pop(msg.note)
            notes.append((on, t, msg.note, vel))
        elif msg.type == "control_change" and msg.control == 64:
            pedal.append((t, msg.value))
    notes = [(on, min(off, seconds), p, v) for on, off, p, v in notes if on < seconds - 0.1]
    pedal = [(tt, v) for tt, v in pedal if tt < seconds] + [(seconds, 0)]
    return sorted(notes), pedal


def skyline(notes, target_median):
    """Top voice: highest note among onsets within 30 ms, legato, octave-shifted near target."""
    groups, cur = [], []
    for n in notes:
        if cur and n[0] - cur[0][0] > 0.03:
            groups.append(cur)
            cur = []
        cur.append(n)
    if cur:
        groups.append(cur)
    line = [max(g, key=lambda n: n[2]) for g in groups]
    out = []
    for i, (on, off, p, v) in enumerate(line):
        nxt = line[i + 1][0] if i + 1 < len(line) else off
        off = min(off, nxt - 0.01)
        if off - on >= 0.05:
            out.append((on, off, p, v))
    shift = 12 * round((target_median - np.median([p for _, _, p, _ in out])) / 12)

    def fold(p):  # keep wide melodies within ±1.5 octaves of the target
        while p < target_median - 18:
            p += 12
        while p > target_median + 18:
            p -= 12
        return p

    return [(on, off, fold(p + shift), v) for on, off, p, v in out]


def to_messages(notes, pedal):
    """Absolute-time mido messages, as pedalboard expects."""
    msgs = [mido.Message("note_on", note=p, velocity=v, time=on) for on, _, p, v in notes]
    msgs += [mido.Message("note_off", note=p, velocity=0, time=off) for _, off, p, _ in notes]
    msgs += [mido.Message("control_change", control=64, value=v, time=tt) for tt, v in pedal]
    return sorted(msgs, key=lambda m: (m.time, m.type != "note_off"))


def write_midi(notes, pedal, program, path):
    head = [mido.MetaMessage("set_tempo", tempo=500000, time=0),  # 1 beat = 0.5 s: 960 ticks per second
            mido.Message("program_change", program=program, time=0)]
    save_midi(path, [midi_track([(round(m.time * 960), m) for m in to_messages(notes, pedal)], head)])


def render_gm(notes, pedal, program, wav_path):
    mid_path = wav_path.with_suffix(".mid")
    write_midi(notes, pedal, program, mid_path)
    subprocess.run(["wsl", "-d", "Ubuntu-24.04", "--", "fluidsynth", "-ni", "-q", "-g", "0.6", "-r", str(SR),
                    "-F", to_wsl(wav_path.resolve()), SOUNDFONT, to_wsl(mid_path.resolve())], check=True)
    mid_path.unlink()


def render_vst(plugin, notes, pedal, wav_path):
    plugin.reset()
    duration = max(off for _, off, _, _ in notes) + 2.0
    audio = plugin(to_messages(notes, pedal), duration=duration, sample_rate=SR, num_channels=2, buffer_size=512)
    peak = float(np.abs(audio).max())
    sf.write(wav_path, (audio.T / max(peak, 1e-6) * 0.8).astype(np.float32), SR)
    return peak


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seconds", type=float, default=45)
    ap.add_argument("--only", nargs="*", help="instrument names to render")
    args = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)

    perf = {p: read_performance(SMD_MIDI / f"{p}.mid", args.seconds) for p in PIECES}
    plugins = {}
    for name, source, material, program, target in INSTRUMENTS:
        if args.only and name not in args.only:
            continue
        if source.startswith("vst3"):
            plugin_name = source.split(":", 1)[1] if ":" in source else name
            if plugin_name not in plugins:
                from pedalboard import load_plugin
                plugins[plugin_name] = load_plugin(str(VST3 / f"{plugin_name}.vst3"))
        for piece in PIECES:
            notes, pedal = perf[piece]
            if material == "mono":
                notes, pedal = skyline(notes, target), [(args.seconds, 0)]
            stem = f"{name.replace(' ', '-')}__{piece.split('_')[0]}"
            wav = OUT / f"{stem}.wav"
            if source == "gm":
                render_gm(notes, pedal, program, wav)
                level = ""
            else:
                level = f" (raw peak {render_vst(plugins[plugin_name], notes, pedal, wav):.3f})"
            truth = [[on, off, p, program] for on, off, p, _ in notes]
            (OUT / f"{stem}.json").write_text(json.dumps({"instrument": name, "material": material, "notes": truth}))
            print(f"{stem}: {len(notes)} notes{level}", flush=True)


if __name__ == "__main__":
    main()
