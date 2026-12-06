"""Demo songs for study mode, for a checkout with no real songs (a new clone; real songs are never committed).

Writes songs/demo_<name>/reference.mid for four of the band test set's made-up songs (scripts/render_band.py
SONGS: a pop loop with extensions, a waltz in A minor, a jazz ii-V-I, a neo-soul loop), one track per instrument,
with the song's tempo and meter so the study page's beats and bars come out right. Their study pages then open from
scripts/study_web.py like any song with a sheet, and the --rendered tests read them. songs/ is the private folder's
(`HEARSIGHT_PRIVATE`, default `data/`: hearsight/paths.py), where study mode and the song tools look; the commit
guard lets the demo_* names through, as they are made up.

With --clip, also songs/demo_clip/: the synthetic piano clip (scripts/make_test_clip.py, made first if missing)
as a recording, capture.wav (16 kHz mono) and capture_full.wav (48 kHz stereo), to try study mode from a recording:
  uv run --project models/muscriptor scripts/study_transcribe.py demo_clip --size small

Usage:
  uv run scripts/demo_songs.py [--clip]
"""

import argparse
import subprocess
import sys
from pathlib import Path

import librosa
import mido
import numpy as np
import soundfile as sf

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
import render_band as rb  # noqa: E402

from hearsight import songs  # noqa: E402
from hearsight.midi_out import midi_track, save_midi  # noqa: E402

PICK = {"ext-pop": "demo_pop", "waltz-Am": "demo_waltz", "jazz-iiVI": "demo_jazz", "ext-neosoul": "demo_neosoul"}
TRACKS = {rb.DRUMS: "Drums", rb.BASS: "Bass", rb.KEYS: "Electric Piano", rb.PAD: "Strings", rb.VOICE: "Voice"}
TPQ = 480


def write_song(key: str, name: str) -> None:
    song = rb.SONGS[key]
    notes, chords, beats, _ = rb.arrange(song)
    bpm, per_bar = song[1], song[2]
    t0 = beats[0]  # the first beat at tick 0

    def ticks(t: float) -> int:
        return max(0, round((t - t0) * bpm / 60 * TPQ))

    head = [mido.MetaMessage("set_tempo", tempo=round(60e6 / bpm), time=0),
            mido.MetaMessage("time_signature", numerator=per_bar, denominator=4, time=0)]
    tracks = [midi_track([], head)]
    for chn, label in TRACKS.items():
        mine = [(on, off, p, v) for c, on, off, p, v in notes if c == chn]
        msgs = [(ticks(on), mido.Message("note_on", channel=chn, note=p, velocity=v)) for on, _, p, v in mine]
        msgs += [(ticks(off), mido.Message("note_off", channel=chn, note=p, velocity=0)) for _, off, p, _ in mine]
        msgs.sort(key=lambda m: (m[0], m[1].type == "note_on"))  # a note's end before a new start on the same tick
        first = [mido.MetaMessage("track_name", name=label, time=0)]
        if chn in rb.PROGRAMS:
            first.append(mido.Message("program_change", channel=chn, program=rb.PROGRAMS[chn], time=0))
        tracks.append(midi_track(msgs, first))
    folder = songs.SONGS / name
    folder.mkdir(parents=True, exist_ok=True)
    save_midi(folder / "reference.mid", tracks, TPQ)
    print(f"{name}: {key}, {bpm} bpm, {per_bar}/4, {len(chords)} chords, {len(notes)} notes, "
          f"{beats[-1] - t0:.0f} s -> {folder}/reference.mid")


def write_clip() -> None:
    clip = ROOT / "data" / "test_synth.wav"
    if not clip.exists():
        subprocess.run([sys.executable, str(ROOT / "scripts" / "make_test_clip.py")], check=True)
    folder = songs.SONGS / "demo_clip"
    folder.mkdir(parents=True, exist_ok=True)
    mono, _ = librosa.load(str(clip), sr=16000, mono=True)
    sf.write(folder / "capture.wav", mono, 16000)
    full, _ = librosa.load(str(clip), sr=48000, mono=False)
    full = np.atleast_2d(full)
    sf.write(folder / "capture_full.wav", np.repeat(full, 2, 0).T if len(full) == 1 else full.T, 48000)
    print(f"demo_clip: the synthetic clip as a recording, {len(mono) / 16000:.0f} s -> {folder}/")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--clip", action="store_true", help="also songs/demo_clip, the synthetic clip as a recording")
    args = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    for key, name in PICK.items():
        write_song(key, name)
    if args.clip:
        write_clip()


if __name__ == "__main__":
    main()
