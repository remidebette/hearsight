"""Compare transcription models, whole file vs live-window simulation, on several test sets.

Models (each in its own environment, see models/*/run.py and scripts/run_piano.py):
  piano      ByteDance piano model (main env)
  basicpitch Spotify Basic Pitch, ONNX on CPU (models/basicpitch)
  yourmt3    YourMT3+ YPTF.MoE+Multi, PyTorch on GPU (models/yourmt3)
  mt3        Google Magenta MT3, JAX on GPU in WSL (models/mt3)
  transkun   Transkun v2 piano transcription, PyTorch on GPU (models/transkun)
  muscriptor MuScriptor small (Mirelo x Kyutai, 2026), multi-instrument, PyTorch on GPU (models/muscriptor)

Test sets:
  maestro    real piano, 3 MAESTRO test pieces
  rendered   real performance MIDI rendered through GM sounds and your VST3 plugins
  babyslakh  20 multi-instrument songs (likely in Slakh's train split, so flattering for
             models trained on Slakh: yourmt3, mt3, basicpitch)

Usage:
  uv run scripts/compare_models.py run [--models ...] [--sets ...] [--modes whole window]
  uv run scripts/compare_models.py score
Predictions go to out/preds/<model>/<mode>/<set>/<stem>.json; existing ones are skipped.
"""

import argparse
import json
import os
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

import mido
import numpy as np
import yaml
from mir_eval.transcription import match_notes
from mir_eval.util import midi_to_hz

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from hearsight.wsl import to_wsl  # noqa: E402

PREDS = ROOT / "out" / "preds"
WSL = ["wsl", "-d", "Ubuntu-24.04", "--"]

# Live settings per model: Basic Pitch and the piano model are cheap enough for a 0.1 s hop;
# the token-decoding models (~0.3 s per window) need a 0.5 s hop.
WINDOW_ARGS = {
    "piano": ["--window", "2", "--hop", "0.1", "--lookahead", "0.1"],
    "basicpitch": ["--hop", "0.1", "--lookahead", "0.1"],
    "yourmt3": ["--hop", "0.5", "--lookahead", "0.25"],
    "mt3": ["--hop", "0.5", "--lookahead", "0.25"],
    "transkun": ["--hop", "0.5", "--lookahead", "0.25", "--window", "8"],
    "muscriptor": ["--hop", "1.0", "--lookahead", "0.5"],
}
MODELS = list(WINDOW_ARGS)
SETS = ["maestro", "rendered", "babyslakh"]


# ---------- test sets ----------

def read_midi(path, program=None):
    """MIDI -> [(onset, offset, pitch, program, is_drum)], drums on channel 10."""
    notes, active, t, prog = [], {}, 0.0, defaultdict(int)
    for msg in mido.MidiFile(path):
        t += msg.time
        if msg.type == "program_change":
            prog[msg.channel] = msg.program
        elif msg.type == "note_on" and msg.velocity > 0:
            key = (msg.channel, msg.note)
            if key in active:
                notes.append((active.pop(key), t, msg.note, msg.channel))
            active[key] = t
        elif msg.type in ("note_off", "note_on") and (msg.channel, msg.note) in active:
            notes.append((active.pop((msg.channel, msg.note)), t, msg.note, msg.channel))
    return [(on, off, p, program if program is not None else prog[ch], ch == 9) for on, off, p, ch in sorted(notes)]


def babyslakh_mixes():
    """Hard links Track*/mix.wav -> data/babyslakh/mixes/Track*.wav, so each file has a unique stem."""
    src = ROOT / "data" / "babyslakh" / "babyslakh_16k"
    dst = ROOT / "data" / "babyslakh" / "mixes"
    dst.mkdir(exist_ok=True)
    for track in sorted(src.glob("Track*")):
        target = dst / f"{track.name}.wav"
        if not target.exists():
            os.link(track / "mix.wav", target)
    return sorted(dst.glob("*.wav"))


def babyslakh_truth(stem):
    track = ROOT / "data" / "babyslakh" / "babyslakh_16k" / stem
    meta = yaml.safe_load((track / "metadata.yaml").read_text())
    notes = []
    for sid, info in meta["stems"].items():
        midi, wav = track / "MIDI" / f"{sid}.mid", track / "stems" / f"{sid}.wav"
        if midi.exists() and wav.exists():  # stems present in the mix
            notes += [(on, off, p, -1 if info["is_drum"] else info["program_num"], info["is_drum"])
                      for on, off, p, _, _ in read_midi(midi)]
    return sorted(notes)


def test_set(name):
    """-> list of (audio path, truth loader, group label)."""
    if name == "maestro":
        return [(w, lambda w=w: read_midi(w.with_suffix(".midi"), program=0), "real piano")
                for w in sorted((ROOT / "data" / "maestro").glob("*.wav"))]
    if name == "rendered":
        items = []
        for w in sorted((ROOT / "data" / "rendered").glob("*.wav")):
            info = json.loads(w.with_suffix(".json").read_text())
            source = "GM" if info["instrument"].startswith("GM ") else "plugin"
            items.append((w, lambda info=info: [(on, off, p, prog, False) for on, off, p, prog in info["notes"]],
                          f"{source} {info['material']}"))
        return items
    if name == "babyslakh":
        return [(w, lambda w=w: babyslakh_truth(w.stem), "mix") for w in babyslakh_mixes()]
    raise ValueError(name)


# ---------- running models ----------

def wsl_path(p):
    return to_wsl(Path(p).resolve())


def run_model(model, mode, set_name, files):
    out_dir = PREDS / model / mode / set_name
    todo = [f for f in files if not (out_dir / f"{f.stem}.json").exists()]
    if not todo:
        return
    extra = ["--mode", mode] + (WINDOW_ARGS[model] if mode == "window" else [])
    print(f"== {model} {mode} {set_name}: {len(todo)} files", flush=True)
    if model == "piano":
        cmd, cwd = ["uv", "run", "scripts/run_piano.py", str(out_dir)] + [str(f) for f in todo] + extra, ROOT
    elif model in ("basicpitch", "yourmt3", "transkun", "muscriptor"):
        cmd, cwd = ["uv", "run", "run.py", str(out_dir)] + [str(f.resolve()) for f in todo] + extra, ROOT / "models" / model
    else:
        args = " ".join(f"'{a}'" for a in [wsl_path(out_dir)] + [wsl_path(f) for f in todo] + extra)
        cmd = WSL + ["bash", "-c", f"cd {wsl_path(ROOT / 'models' / 'mt3')} && ~/mt3work/venv/bin/python run.py {args} 2>&1 "
                                   "| grep -v -E 'WARNING|^[IW][0-9]{4}|pydub|warn\\('"]
        cwd = ROOT
    subprocess.run(cmd, cwd=cwd, check=True)


# ---------- scoring ----------

class Tally:
    def __init__(self):
        self.matched = self.n_ref = self.n_est = 0
        self.inst_matched = self.inst_ref = self.inst_est = 0
        self.chroma_matched = 0  # same note name, any octave

    def add(self, truth, est, with_instruments):
        truth = [n for n in truth if not n[4]]  # pitched notes only, drums excluded
        est = [n for n in est if not n[4]]
        self.n_ref += len(truth)
        self.n_est += len(est)
        self.matched += count_matches(truth, est)
        fold = lambda notes: [(n[0], n[1], 60 + n[2] % 12) + tuple(n[3:]) for n in notes]
        self.chroma_matched += count_matches(fold(truth), fold(est))
        if with_instruments:  # also require the same GM family (program // 8)
            self.inst_ref += len(truth)
            self.inst_est += len(est)
            for fam in {n[3] // 8 for n in truth} | {n[3] // 8 for n in est}:
                self.inst_matched += count_matches([n for n in truth if n[3] // 8 == fam],
                                                   [n for n in est if n[3] // 8 == fam])

    @staticmethod
    def f1(m, r, e):
        p, rc = m / max(e, 1), m / max(r, 1)
        return 2 * p * rc / max(p + rc, 1e-9)

    def note_f1(self):
        return self.f1(self.matched, self.n_ref, self.n_est)

    def chroma_f1(self):
        return self.f1(self.chroma_matched, self.n_ref, self.n_est)

    def inst_f1(self):
        return self.f1(self.inst_matched, self.inst_ref, self.inst_est) if self.inst_ref else float("nan")


def count_matches(truth, est):
    if not truth or not est:
        return 0
    ri = np.array([[on, max(off, on + 0.01)] for on, off, *_ in truth])
    ei = np.array([[on, max(off, on + 0.01)] for on, off, *_ in est])
    rp = midi_to_hz(np.array([n[2] for n in truth], float))
    ep = midi_to_hz(np.array([n[2] for n in est], float))
    return len(match_notes(ri, rp, ei, ep, onset_tolerance=0.05, offset_ratio=None))


def score(models, sets):
    multi = {"yourmt3", "mt3", "muscriptor"}
    by_group = defaultdict(lambda: defaultdict(Tally))     # (model, mode) -> group -> Tally
    by_inst = defaultdict(lambda: defaultdict(Tally))      # (model, mode) -> instrument -> Tally
    timing = {}
    for set_name in sets:
        for wav, truth_fn, group in test_set(set_name):
            truth = truth_fn()
            for model in models:
                for mode in ("whole", "window"):
                    pred_file = PREDS / model / mode / set_name / f"{wav.stem}.json"
                    if not pred_file.exists():
                        continue
                    pred = json.loads(pred_file.read_text())
                    est = [tuple(n) for n in pred["notes"]]
                    inst = model in multi and (set_name == "babyslakh" or group.startswith("GM"))
                    by_group[(model, mode)][group].add(truth, est, inst)
                    if set_name == "rendered":
                        by_inst[(model, mode)][wav.stem.split("__")[0]].add(truth, est, False)
                    if mode == "window":
                        timing[model] = (pred["hop"], pred["lookahead"], pred["infer_ms_per_window"])

    groups = ["real piano", "GM poly", "GM mono", "plugin poly", "plugin mono", "mix"]
    print("\nNote F1 (pitch + onset within 50 ms, drums excluded)\n")
    print(f"{'model':<11}{'mode':<8}{'lag':>7}" + "".join(f"{g:>13}" for g in groups))
    for (model, mode), tallies in sorted(by_group.items()):
        lag = "-"
        if mode == "window" and model in timing:
            hop, look, ms = timing[model]
            lag = f"{hop + look + ms / 1000:.2f}s"
        cells = "".join(f"{tallies[g].note_f1():>13.1%}" if g in tallies else f"{'':>13}" for g in groups)
        print(f"{model:<11}{mode:<8}{lag:>7}{cells}")

    print("\nWith instrument (same GM family), multi-instrument models only\n")
    print(f"{'model':<11}{'mode':<8}" + "".join(f"{g:>13}" for g in ["GM poly", "GM mono", "mix"]))
    for (model, mode), tallies in sorted(by_group.items()):
        if model in multi:
            print(f"{model:<11}{mode:<8}" + "".join(
                f"{tallies[g].inst_f1():>13.1%}" if g in tallies else f"{'':>13}" for g in ["GM poly", "GM mono", "mix"]))

    print("\nPer instrument, rendered set, live window mode: note F1 (any-octave F1)\n")
    keys = [(m, "window") for m in models if (m, "window") in by_inst]
    insts = sorted({i for k in keys for i in by_inst[k]})
    print(f"{'instrument':<20}" + "".join(f"{m:>16}" for m, _ in keys))
    for i in insts:
        cells = []
        for k in keys:
            t = by_inst[k].get(i)
            cells.append(f"{t.note_f1():>7.1%} ({t.chroma_f1():>5.1%})" if t else f"{'':>16}")
        print(f"{i:<20}" + "".join(f"{c:>16}" for c in cells))

    print("\nCost of one window (alone): " + ", ".join(f"{m} {t[2]:.0f} ms" for m, t in sorted(timing.items())))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("command", choices=["run", "score"])
    ap.add_argument("--models", nargs="+", default=MODELS)
    ap.add_argument("--sets", nargs="+", default=SETS)
    ap.add_argument("--modes", nargs="+", default=["whole", "window"])
    args = ap.parse_args()
    if args.command == "run":
        for set_name in args.sets:
            files = [w for w, _, _ in test_set(set_name)]
            for model in args.models:
                for mode in args.modes:
                    run_model(model, mode, set_name, files)
    score(args.models, args.sets)


if __name__ == "__main__":
    sys.exit(main())
