"""Compare whole-file transcription with the sliding-window (real-time) engine.

For each recording in a dataset folder (WAV + aligned MIDI from a Disklavier, paired by
file name), it runs:
  - the package's whole-file transcription (10 s segments, 50% overlap): the best case
  - the sliding-window engine for several window and lookahead sizes
and scores each against the real notes with mir_eval (onset within 50 ms, same pitch).
It also scores each window setting against the whole-file result, to show how often
the two disagree.

Usage:
  uv run scripts/window_test.py [--windows 2 4 6] [--lookaheads 0 0.1 0.2 0.3 0.5 1.0] [--hop 0.25]
  uv run scripts/window_test.py --data data/smd --audio-glob "wav_22050_mono/*.wav"
"""

import argparse
import contextlib
import io
import sys
import time
from pathlib import Path

import librosa
import mido
import numpy as np
from mir_eval.transcription import match_notes
from mir_eval.util import midi_to_hz
from piano_transcription_inference import PianoTranscription

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from hearsight.piano_engine import (SAMPLE_RATE, batch_device, load_model, package_device,  # noqa: E402
                                   sliding_window_outputs, to_notes)

CHECKPOINT = ROOT / "data" / "note_F1=0.9677_pedal_F1=0.9186.pth"
MAESTRO = ROOT / "data" / "maestro"
# Measured CUDA-graph inference time per window (scripts/offline_test.py), ~14 ms per second of audio
INFER_S_PER_WINDOW_S = 0.014


def read_midi_notes(path):
    """MIDI file -> list of (onset, offset, pitch). Key presses only, no pedal extension."""
    notes, active, t = [], {}, 0.0
    for msg in mido.MidiFile(path):
        t += msg.time
        if msg.type == "note_on" and msg.velocity > 0:
            if msg.note in active:  # re-struck before release
                notes.append((active.pop(msg.note), t, msg.note))
            active[msg.note] = t
        elif msg.type in ("note_off", "note_on") and msg.note in active:
            notes.append((active.pop(msg.note), t, msg.note))
    notes += [(on, t, p) for p, on in active.items()]
    return sorted(notes)


def as_arrays(notes):
    intervals = np.array([[on, max(off, on + 0.01)] for on, off, _ in notes]).reshape(-1, 2)
    pitches = midi_to_hz(np.array([p for _, _, p in notes], dtype=float))
    return intervals, pitches


def events_to_notes(events):
    return [(e["onset_time"], e["offset_time"], int(e["midi_note"])) for e in events]


class Tally:
    """Micro-averaged onset P/R/F1 over all pieces."""

    def __init__(self):
        self.matched = self.n_ref = self.n_est = 0
        self.errors = []

    def add(self, ref, est):
        ri, rp = as_arrays(ref)
        ei, ep = as_arrays(est)
        pairs = match_notes(ri, rp, ei, ep, onset_tolerance=0.05, offset_ratio=None)
        self.matched += len(pairs)
        self.n_ref += len(ref)
        self.n_est += len(est)
        self.errors += [abs(ri[i, 0] - ei[j, 0]) for i, j in pairs]

    def scores(self):
        p = self.matched / max(self.n_est, 1)
        r = self.matched / max(self.n_ref, 1)
        f = 2 * p * r / max(p + r, 1e-9)
        return p, r, f, 1000 * float(np.mean(self.errors)) if self.errors else float("nan")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--windows", type=float, nargs="+", default=[2, 4, 6])
    ap.add_argument("--lookaheads", type=float, nargs="+", default=[0, 0.1, 0.2, 0.3, 0.5, 1.0])
    ap.add_argument("--hop", type=float, default=0.25)
    ap.add_argument("--data", type=Path, default=MAESTRO, help="dataset folder")
    ap.add_argument("--audio-glob", default="*.wav", help="recordings to use, relative to --data")
    ap.add_argument("--batch", type=int, default=32, help="windows per GPU batch in the simulation")
    args = ap.parse_args()

    pieces = sorted(args.data.glob(args.audio_glob))
    midis = {m.stem: m for ext in ("*.mid", "*.midi") for m in args.data.rglob(ext)}
    missing = [p.name for p in pieces if p.stem not in midis]
    if missing:
        sys.exit(f"No MIDI found for {len(missing)} recordings, e.g. {missing[0]}")
    if not pieces:
        sys.exit(f"No recordings match {args.data / args.audio_glob}. For MAESTRO, run scripts/get_maestro.py first.")

    device = batch_device()  # CUDA, else the Apple GPU (MPS), else the CPU
    model = load_model(CHECKPOINT, device)
    with contextlib.redirect_stdout(io.StringIO()):
        whole_file = PianoTranscription(device=package_device(), checkpoint_path=str(CHECKPOINT))

    vs_truth = {"whole file": Tally()}
    vs_whole = {}
    total_s = 0.0
    for wav in pieces:
        audio, _ = librosa.load(str(wav), sr=SAMPLE_RATE, mono=True)
        total_s += len(audio) / SAMPLE_RATE
        truth = read_midi_notes(midis[wav.stem])

        with contextlib.redirect_stdout(io.StringIO()):
            full = events_to_notes(whole_file.transcribe(audio, None)["est_note_events"])
        vs_truth["whole file"].add(truth, full)
        piece = Tally()
        piece.add(truth, full)
        line = f"{wav.stem[:50]:<50} {len(audio) / SAMPLE_RATE:5.0f} s {len(truth):5d} notes  whole file F1 {piece.scores()[2]:.1%}"

        for w in args.windows:
            looks = [la for la in args.lookaheads if la + args.hop <= w]
            t0 = time.perf_counter()
            outs = sliding_window_outputs(model, audio, window_s=w, hop_s=args.hop, lookaheads_s=looks,
                                          batch_size=args.batch, device=device)
            sim_s = time.perf_counter() - t0
            for la, out in outs.items():
                key = (w, la)
                est = events_to_notes(to_notes(out)[0])
                vs_truth.setdefault(key, Tally()).add(truth, est)
                vs_whole.setdefault(key, Tally()).add(full, est)
            line += f" | window {w:g} s simulated in {sim_s:.0f} s"
        print(line, flush=True)

    print(f"\n{len(pieces)} pieces, {total_s / 60:.1f} min, {vs_truth['whole file'].n_ref} real notes. "
          f"Hop {args.hop:g} s. Onset F1, 50 ms tolerance.\n")
    print(f"{'setting':<22}{'lag':>7}{'precision':>11}{'recall':>8}{'F1':>8}{'onset err':>11}{'same as whole file':>20}")
    p, r, f, e = vs_truth["whole file"].scores()
    print(f"{'whole file (offline)':<22}{'-':>7}{p:>11.1%}{r:>8.1%}{f:>8.1%}{e:>8.1f} ms{'-':>20}")
    for key in sorted(k for k in vs_truth if k != "whole file"):
        w, la = key
        lag = la + args.hop + w * INFER_S_PER_WINDOW_S
        p, r, f, e = vs_truth[key].scores()
        agree = vs_whole[key].scores()[2]
        label = f"window {w:g} s, ahead {la:g} s"
        print(f"{label:<22}{lag:>6.2f}s{p:>11.1%}{r:>8.1%}{f:>8.1%}{e:>8.1f} ms{agree:>20.1%}")


if __name__ == "__main__":
    main()
