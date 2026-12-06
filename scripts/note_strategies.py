"""Which live windows should band mode take its YourMT3+ notes from? Scored on known notes.

Band mode decodes a 2.048 s window every 0.5 s (models/band/notes_worker.py), so each note is
seen by ~4 windows, at different distances from their end. The worker keeps it from the one
window where its onset lies 0.25-0.75 s before the end ("lookahead 0.25"): the model then has
little music after the note, and on fast synth passages of a real song live and whole-song
decodings agreed on only ~58% of notes. Here every window of the rendered band songs
(data/band, scripts/render_band.py, incl. the 16th-note "arp" songs) is decoded once (graph
decoder, as live), and rules for keeping notes are compared on the keyboard part:
  lookahead L   keep a note from the window where its onset lies L to L + 0.5 s before the end
  vote k        keep a note once k windows have found it (same pitch, onsets within 50 ms),
                counting only windows where it lies at least 0.25 s before the end
  whole         consecutive segments over the whole file (offline upper bound)
Scores: recall, precision, F1 of keyboard notes (onset within 50 ms, same pitch), and the delay
from a note's onset to the end of the window that makes it shown (median; add ~0.13 s decode).

Usage (band environment):
  uv run --project models/band scripts/note_strategies.py [--only SONG ...]
"""

import argparse
import importlib.util
import sys
from pathlib import Path

import librosa
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "models" / "band"))
from render_band import KEYS, SONGS, arrange  # noqa: E402

from hearsight.gm import KEY_PROGRAMS  # noqa: E402 (piano, chromatic percussion, organ: the page's "keys")

BAND = ROOT / "data" / "band"
SR, HOP = 16000, 0.5


def load_model():
    spec = importlib.util.spec_from_file_location("yourmt3_run", ROOT / "models" / "yourmt3" / "run.py")
    ymt3 = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(ymt3)
    return ymt3, ymt3.load()


def windows(ymt3, model, dec, audio):
    """[(window end t, [(onset, pitch)])] keyboard notes of every live window."""
    seg = model.audio_cfg["input_frames"]
    hop = round(HOP * SR)
    ext = np.concatenate([np.zeros(seg, np.float32), audio, np.zeros(3 * SR, np.float32)])
    out = []
    for t in range(hop, len(audio) + 2 * SR, hop):
        w = ext[t:t + seg]
        start = (t - seg) / SR
        notes = ymt3.to_notes(model, [dec.decode(w)], [0.0])
        out.append((t / SR, [(n.onset + start, n.pitch) for n in notes
                             if not n.is_drum and n.program in KEY_PROGRAMS and n.onset + start >= 0]))
    return out


def whole_notes(ymt3, model, audio):
    seg = model.audio_cfg["input_frames"]
    notes = ymt3.whole(model, audio, seg, SR, 8)
    return [(n.onset, n.pitch) for n in notes if not n.is_drum and n.program in KEY_PROGRAMS]


def by_lookahead(wins, look):
    kept = []
    for t, notes in wins:
        kept += [(on, p, t - on) for on, p in notes if t - look - HOP <= on < t - look]
    return kept


def by_vote(wins, k, margin=0.25, tol=0.05):
    clusters = []  # [onset, pitch, count, shown at (or None)]
    for t, notes in wins:
        for on, p in notes:
            if t - on < margin:
                continue
            c = next((c for c in clusters if c[1] == p and abs(c[0] - on) <= tol), None)
            if c is None:
                c = [on, p, 0, None]
                clusters.append(c)
            c[2] += 1
            if c[2] == k and c[3] is None:
                c[3] = t
    return [(c[0], c[1], c[3] - c[0]) for c in clusters if c[3] is not None]


def score(truth, est, tol=0.05):
    used, hits = set(), 0
    for on, p in truth:
        j = next((i for i, e in enumerate(est) if i not in used and e[1] == p and abs(e[0] - on) <= tol), None)
        if j is not None:
            used.add(j)
            hits += 1
    return hits


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", nargs="+")
    args = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    ymt3, model = load_model()
    from ymt3_graph import GraphDecoder
    dec = GraphDecoder(model)
    rules = {**{f"lookahead {L}": (lambda w, L=L: by_lookahead(w, L)) for L in (0.05, 0.1, 0.25, 0.5)},
             **{f"vote {k}": (lambda w, k=k: by_vote(w, k)) for k in (1, 2, 3)}}
    totals = {}
    for wav in sorted(BAND.glob("*.wav")):
        name = wav.stem.split("__")[0]
        if args.only and name not in args.only:
            continue
        notes, _, _, _ = arrange(SONGS[name])
        truth = [(on, p) for c, on, off, p, _ in notes if c == KEYS and on >= 1.0]
        audio, _ = librosa.load(str(wav), sr=SR, mono=True)
        wins = windows(ymt3, model, dec, audio)
        results = {rule: f(wins) for rule, f in rules.items()}
        results["whole"] = [(on, p, float("nan")) for on, p in whole_notes(ymt3, model, audio)]
        line = []
        for rule, est in results.items():
            est = [e for e in est if e[0] >= 1.0]
            m = score(truth, est)
            t = totals.setdefault(rule, [0, 0, 0, [], [0, 0, 0]])
            t[0] += m; t[1] += len(truth); t[2] += len(est); t[3] += [e[2] for e in est]
            if name.startswith("arp"):
                t[4][0] += m; t[4][1] += len(truth); t[4][2] += len(est)
            line.append(f"{rule} {m / max(len(truth), 1):.0%}")
        print(f"{wav.stem:<28} keyboard notes {len(truth):>4}  recall: " + "  ".join(line), flush=True)
    f1 = lambda m, r, e: 2 * m / max(r + e, 1)
    print(f"\n{'rule':<15}{'recall':>8}{'precision':>11}{'F1':>7}{'F1 arp songs':>14}{'delay median':>14}")
    for rule, (m, r, e, delays, arp) in totals.items():
        d = np.nanmedian(delays) if delays and not np.all(np.isnan(delays)) else float("nan")
        print(f"{rule:<15}{m / max(r, 1):>8.1%}{m / max(e, 1):>11.1%}{f1(m, r, e):>7.1%}{f1(*arp):>14.1%}"
              f"{('–' if np.isnan(d) else f'{d:.2f} s'):>14}")


if __name__ == "__main__":
    main()
