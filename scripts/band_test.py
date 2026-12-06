"""Band-mode test: chord, beat and key detection on full-band songs with known answers.

Test songs come from scripts/render_band.py (data/band/*.wav + .json). Each system outputs
chord segments (mir_eval labels) and beat / downbeat times; scores are mir_eval's:
  root      chord root right (share of time)
  majmin    root and major/minor right (7ths etc. reduced to their triad)
  sevenths  root, triad and 7th right
  beat F    beats within ±70 ms;  downbeat F  bar starts within ±70 ms
The first loop of each song is skipped (warm-up for the live systems).

Systems:
  keys        the keys-mode chain (piano model -> notes -> Analyzer), live simulation
  band-whole  BTC chords (large vocabulary) + Beat This! beats, whole file (models/band/run.py)
  band-live   the same as a live simulation (moving windows, no future audio)
Band systems get their key from the chord sequence (KeyTracker on chord tones and chord fit).

Usage:
  uv run scripts/band_test.py [--systems keys band-whole band-live] [--only SONG ...] [--record LABEL]
"""

import argparse
import json
import subprocess
import sys
from pathlib import Path

import librosa
import mir_eval
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
from hearsight.chordname import LABEL_QUALITY  # noqa: E402
from hearsight.harmony import Key  # noqa: E402
from render_band import DEGREE, MIR_QUALITY, NAMES  # noqa: E402

BAND = ROOT / "data" / "band"
CHECKPOINT = ROOT / "data" / "note_F1=0.9677_pedal_F1=0.9186.pth"


def chord_to_mir(c):
    if c is None or c.quality in (" (bass)", "5"):
        return "N" if c is None else f"{NAMES[c.root]}:5" if c.quality == "5" else "X"
    label = f"{NAMES[c.root]}:{MIR_QUALITY.get(c.quality, 'maj')}"
    if c.quality == "add9":
        label = f"{NAMES[c.root]}:maj(9)"
    if c.bass != c.root:
        label += "/" + DEGREE[(c.bass - c.root) % 12]
    return label


def run_keys(wav):
    """Keys-mode chain on the file, fed as live audio. Returns chords, beats, downbeats, key."""
    from hearsight.analysis import Analyzer, feed_live
    from hearsight.live_piano import LivePianoTranscriber
    if not hasattr(run_keys, "engine"):
        run_keys.engine = LivePianoTranscriber(CHECKPOINT)
    engine = run_keys.engine
    engine.reset()
    analyzer = Analyzer()
    audio, _ = librosa.load(str(wav), sr=16000, mono=True)
    changes, beats = [], []
    orig = analyzer.beats.update

    def update(now):  # record the beats the tracker emits
        b = orig(now)
        beats.extend(b)
        return b
    analyzer.beats.update = update
    for _, _, new in feed_live(engine, analyzer, audio):
        changes += new
    end = len(audio) / 16000
    segs = []
    for i, c in enumerate(changes):
        t1 = changes[i + 1].time if i + 1 < len(changes) else end
        segs.append((c.time, t1, chord_to_mir(c.chord)))
    return segs, beats, [], analyzer.key.key


PREDS = ROOT / "out" / "band_preds"


def key_from_chords(segs):
    """Key from a chord sequence: KeyTracker fed one pseudo-beat per 0.5 s of each chord."""
    from hearsight.harmony import Chord, KeyTracker
    kt = KeyTracker()
    for start, end, label in segs:
        if label in ("N", "X"):
            continue
        root, bitmap, bass = mir_eval.chord.encode(label)
        quality = label.split(":")[1].split("/")[0].split("(")[0] if ":" in label else "maj"
        chord = Chord(root, LABEL_QUALITY.get(quality, ""), (root + bass) % 12)
        profile = np.roll(bitmap.astype(float), root)
        for t in np.arange(start, end, 0.5):
            kt.add_beat(profile, chord, float(t))
    return kt.key


def run_band(mode, name, extra=()):
    """Run models/band/run.py once over all test songs (skipping done ones), return a per-file loader."""
    out = PREDS / name
    todo = [w for w in sorted(BAND.glob("*.wav")) if not (out / f"{w.stem}.json").exists()]
    if todo:
        subprocess.run(["uv", "run", "run.py", str(out)] + [str(w) for w in todo] + ["--mode", mode, *extra],
                       cwd=ROOT / "models" / "band", check=True)

    def load(wav):
        r = json.loads((out / f"{wav.stem}.json").read_text())
        segs = [tuple(s) for s in r["chords"]]
        return segs, r["beats"], r["downbeats"], key_from_chords(segs)
    return load


SYSTEMS = {
    "keys": lambda: run_keys,
    "band-whole": lambda: run_band("whole", "band-whole"),
    "band-live": lambda: run_band("window", "band-live"),  # chords: hop 0.5, lookahead 0.5 (~1.05 s lag)
    "band-fast": lambda: run_band("window", "band-fast", ["--chord-hop", "0.25", "--chord-lookahead", "0.25"]),
}


def score(truth, segs, beats, downbeats, key, warm):
    ref_iv = np.array([[s, e] for s, e, _ in truth["chords"]])
    ref_lab = [l for _, _, l in truth["chords"]]
    end = truth["chords"][-1][1]
    if not segs:
        segs = [(0.0, end, "N")]
    est_iv = np.array([[s, e] for s, e, _ in segs])
    est_lab = [l for _, _, l in segs]
    # Score from the end of the first loop, over the reference span
    ref_iv, ref_lab = mir_eval.util.adjust_intervals(ref_iv, ref_lab, warm, end, "N", "N")
    est_iv, est_lab = mir_eval.util.adjust_intervals(est_iv, est_lab, warm, end, "N", "N")
    iv, ref_l, est_l = mir_eval.util.merge_labeled_intervals(ref_iv, ref_lab, est_iv, est_lab)
    dur = mir_eval.util.intervals_to_durations(iv)
    out = {}
    for name, fn in (("root", mir_eval.chord.root), ("majmin", mir_eval.chord.majmin),
                     ("sevenths", mir_eval.chord.sevenths)):
        out[name] = mir_eval.chord.weighted_accuracy(fn(ref_l, est_l), dur)
    ref_b = np.array([b for b in truth["beats"] if b >= warm])
    est_b = np.array([b for b in beats if b >= warm])
    out["beat F"] = mir_eval.beat.f_measure(ref_b, est_b) if len(est_b) else 0.0
    ref_d = np.array([b for b in truth["downbeats"] if b >= warm])
    est_d = np.array([b for b in downbeats if b >= warm])
    out["downbeat F"] = mir_eval.beat.f_measure(ref_d, est_d) if len(est_d) else float("nan")
    true_key = Key(*truth["key"]) if truth["key"] else None
    out["key"] = None if true_key is None else (key == true_key)
    # Flicker: chord segments shown / real chord segments (after the warm-up)
    n_true = sum(1 for s, _, _ in truth["chords"] if s >= warm)
    n_shown = sum(1 for s, e, _ in segs if s >= warm - 0.1)
    out["segments"] = n_shown / max(n_true, 1)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--systems", nargs="+", default=list(SYSTEMS))
    ap.add_argument("--only", nargs="+")
    ap.add_argument("--record", metavar="LABEL", help="also save the scores in the results store under this run label")
    args = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    warnings_off()

    runners = {s: SYSTEMS[s]() for s in args.systems}
    rows = {}
    for wav in sorted(BAND.glob("*.wav")):
        if args.only and not any(wav.stem.startswith(o) for o in args.only):
            continue
        truth = json.loads(wav.with_suffix(".json").read_text())
        warm = first_loop_end(truth["chords"])
        for system in args.systems:
            segs, beats, downbeats, key = runners[system](wav)
            s = score(truth, segs, beats, downbeats, key, warm)
            rows.setdefault(system, []).append(s)
            key_text = "-" if s["key"] is None else ("ok" if s["key"] else "NO")
            print(f"{system:<8} {wav.stem:<26} root {s['root']:6.1%} majmin {s['majmin']:6.1%} sevenths {s['sevenths']:6.1%} "
                  f"beat F {s['beat F']:5.2f} downbeat F {s['downbeat F']:5.2f} key {key_text}", flush=True)

    print(f"\n{'system':<11}{'root':>8}{'majmin':>8}{'sevenths':>10}{'beat F':>8}{'downbeat F':>12}{'segments':>10}{'keys':>7}")
    for system, rs in rows.items():
        m = lambda k: np.nanmean([r[k] for r in rs]) if any(not np.isnan(r[k]) for r in rs) else float("nan")
        keys = [r["key"] for r in rs if r["key"] is not None]
        print(f"{system:<11}{m('root'):>8.1%}{m('majmin'):>8.1%}{m('sevenths'):>10.1%}{m('beat F'):>8.2f}"
              f"{m('downbeat F'):>12.2f}{m('segments'):>9.2f}x{sum(keys):>4}/{len(keys)}")
        if args.record:
            from hearsight import results as store
            mode, kw = ("keys" if system == "keys" else "band"), dict(reference="exact", tool="band_test", options=system)
            scored = [store.row("band-rendered", "*", mode, area, metric, m(k), len(rs), **kw) for area, metric, k in
                      (("chords", "root", "root"), ("chords", "triad", "majmin"), ("chords", "seventh", "sevenths"),
                       ("beats", "beat_f", "beat F"), ("beats", "downbeat_f", "downbeat F")) if not np.isnan(m(k))]
            store.record(args.record, scored + [store.row("band-rendered", "*", mode, "key", "key", np.mean(keys), len(keys), **kw)])


def first_loop_end(chords):
    """Start time of the second loop: the smallest period at which the chord labels repeat."""
    labels = [c[2] for c in chords]
    for p in range(1, len(labels)):
        if all(labels[i] == labels[i + p] for i in range(len(labels) - p)):
            return chords[p][0]
    return 0.0


def warnings_off():
    import warnings
    warnings.filterwarnings("ignore", category=UserWarning)


if __name__ == "__main__":
    main()
