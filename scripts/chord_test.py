"""Test live chord, tempo, loop and key detection end to end, on progressions with known answers.

Each progression (chords with durations in beats, tempo, repeats) is voiced and played in
one of five styles (block, arp, sparse, broken, and melody: sparse chords under a right-hand
line with passing notes), rendered through your VST3 plugins or a GM sound, and fed through the
live piano engine and the Analyzer (hearsight/analysis.py) as if it were live audio.

Measured, after the first loop (warm-up):
  root / exact  share of time the right chord is shown (music time, 0.25 s grace after changes;
                the live display adds about one beat + the engine lag)
  changes       chord lines shown / real chord changes (1.0 = no flicker; a chord completed
                within a beat, like A5 then Am, rewrites its line and is not counted)
  tempo, loop, key   as detected at the end

Each run with the piano model saves its note events per 20 ms block (out/chord_test/notes/), with
what made them: the checkpoint, --lookahead, --hop, the rendered file and the piano engine's code.
--replay feeds those saved notes to the Analyzer instead, block by block at the same times: the
same scores, on the CPU, with no GPU and no rendering. It tests the Analyzer only: a file whose
notes were made by another checkpoint, setting, render or engine code is skipped (run once
without --replay to remake them). The saved numbers keep their NumPy types: onset times come as
float32, and the Analyzer's sums round differently on plain floats. All 135 files: 19 min with the
GPU, 1 min replayed, the same scores and keys.json.

Usage:
  uv run scripts/chord_test.py [--instruments ...] [--styles block arp sparse broken melody] [--only NAME ...]
  uv run scripts/chord_test.py --replay [same options]
"""

import argparse
import hashlib
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
from hearsight.analysis import Analyzer  # noqa: E402
from hearsight.harmony import CHORDS, Chord, Key  # noqa: E402
from hearsight.pitch import note  # noqa: E402

CHECKPOINT = ROOT / "data" / "note_F1=0.9677_pedal_F1=0.9186.pth"
OUT = ROOT / "out" / "chord_test"
NOTES = OUT / "notes"
ENGINE = ("hearsight/live_piano.py", "hearsight/note_stream.py", "hearsight/piano_engine.py")  # the code that makes the notes


def ch(root, quality="", bass=None):
    return Chord(note(root), quality, note(bass) if bass else note(root))


# name: ([(chord, beats)], bpm, repeats, beats per bar, key or None, tempo drift)
PROGRESSIONS = {
    "pop 4/4": ([(ch("C"), 4), (ch("G", bass="B"), 4), (ch("A", "m"), 4), (ch("F"), 4)], 120, 3, 4, Key(0, False), 0),
    "ii-V-I 4/4": ([(ch("D", "m7"), 4), (ch("G", "7"), 4), (ch("C", "maj7"), 4), (ch("A", "7"), 4)], 132, 3, 4, Key(0, False), 0),
    "waltz 3/4": ([(ch("A", "m"), 3), (ch("D", "m"), 3), (ch("E", "7"), 3), (ch("A", "m"), 3)], 100, 3, 3, Key(9, True), 0),
    "ballad 2/bar": ([(ch("Eb"), 2), (ch("Bb", bass="D"), 2), (ch("C", "m"), 2), (ch("Ab"), 2)], 76, 4, 4, Key(3, False), 0),
    "10-beat loop": ([(ch("C"), 2), (ch("Db"), 2), (ch("Eb"), 3), (ch("Ab", bass="Eb"), 3)], 124, 4, 10, None, 0),
    "pop drift": ([(ch("C"), 4), (ch("G", bass="B"), 4), (ch("A", "m"), 4), (ch("F"), 4)], 120, 3, 4, Key(0, False), 0.04),
    # 8 beats per chord with a leading-tone dominant (E, G#): like a solo-piano ballad loop
    "minor ballad": ([(ch("A", "m"), 8), (ch("F"), 8), (ch("C"), 8), (ch("E"), 8)], 140, 3, 4, Key(9, True), 0),
    # Andalusian cadence (G and G#), and a major-key vamp on the flat 7th chord (G Mixolydian)
    "andalusian": ([(ch("A", "m"), 4), (ch("G"), 4), (ch("F"), 4), (ch("E"), 4)], 110, 3, 4, Key(9, True), 0),
    "mixolydian": ([(ch("G"), 4), (ch("F"), 4), (ch("C", bass="G"), 4), (ch("G"), 4)], 104, 3, 4, Key(7, False), 0),
}
INSTRUMENTS = {"Stage-73 V2": ("vst3", None), "Jup-8 V4": ("vst3", None), "GM Grand Piano": ("gm", 0)}


def voice(chord):
    """Bass in octave 2, chord tones in close position from about E3 up."""
    bass = 36 + chord.bass
    upper, p = [], 52
    for pc in sorted({(chord.root + i) % 12 for i in CHORDS[chord.quality]}, key=lambda pc: (pc - 4) % 12):
        while p % 12 != pc:
            p += 1
        upper.append(p)
    return bass, upper


def beat_times(n, bpm, drift):
    """Beat onsets from 0.5 s, the tempo moving linearly from bpm*(1-drift) to bpm*(1+drift)."""
    t, out = 0.5, []
    for k in range(n + 1):
        out.append(t)
        tempo = bpm * (1 - drift + 2 * drift * k / max(n, 1))
        t += 60 / tempo
    return out


def score_notes(prog, bpm, repeats, bar, drift, style, key=None):
    seq = [c for c in prog] * repeats
    n = sum(b for _, b in seq)
    beats = beat_times(n, bpm, drift)
    notes, truth, k = [], [], 0  # truth: (start, end, chord)
    for chord, length in seq:
        bass, upper = voice(chord)
        t0, t1 = beats[k], beats[k + length]
        truth.append((t0, t1, chord))
        for j in range(length):
            b0, b1 = beats[k + j], beats[k + j + 1]
            accent = 95 if (k + j) % bar == 0 else 75
            if style == "block":
                notes += [(b0, b0 + 0.9 * (b1 - b0), p, accent) for p in [bass] + upper]
            elif style == "arp":
                if j == 0:
                    notes.append((t0, t1 - 0.05, bass, accent))
                pattern = upper + upper[-2:0:-1]
                for h in range(2):  # eighths
                    e0 = b0 + h * (b1 - b0) / 2
                    notes.append((e0, e0 + 0.45 * (b1 - b0), pattern[(2 * j + h) % len(pattern)], 70))
            elif style == "broken":  # left hand root-fifth-octave-fifth in eighths, chord held above
                lh = [bass, bass + 7, bass + 12, bass + 7]
                for h in range(2):
                    e0 = b0 + h * (b1 - b0) / 2
                    notes.append((e0, e0 + 0.45 * (b1 - b0), lh[(2 * j + h) % 4], accent - 10))
                if j % 2 == 0:
                    notes += [(b0, min(b0 + 2 * (b1 - b0), t1) - 0.05, p + 12, 72) for p in upper]
            elif style == "melody":  # sparse accompaniment under a right-hand line in eighths:
                # a chord tone on the beat, then the scale note above it (a passing note)
                notes += [(b0, b0 + 0.8 * (b1 - b0), bass, accent - 10)]
                if j == 0:
                    notes += [(t0, t1 - 0.05, p, 60) for p in upper]
                home = key or Key(chord.root, False)
                scale = (0, 2, 3, 5, 7, 8, 10, 11) if home.minor else (0, 2, 4, 5, 7, 9, 11)
                tone = 72 + (sorted(upper)[(j + k) % len(upper)] - 72) % 12
                above = next(p for p in range(tone + 1, tone + 3) if (p - home.tonic) % 12 in scale)
                for h, p in enumerate((tone, above)):
                    e0 = b0 + h * (b1 - b0) / 2
                    notes.append((e0, e0 + 0.45 * (b1 - b0), p, 85))
            else:  # sparse: octave bass every beat, chord struck once and held
                notes += [(b0, b0 + 0.8 * (b1 - b0), bass, accent), (b0, b0 + 0.8 * (b1 - b0), bass + 12, accent - 10)]
                if j == 0:
                    notes += [(t0, t1 - 0.05, p, 70) for p in upper]
        k += length
    return notes, truth, beats


def made_by(wav, args):
    """What a file's notes depend on, other than the Analyzer: they are replayed only when it is the same."""
    code = hashlib.sha1(b"".join((ROOT / f).read_bytes().replace(b"\r\n", b"\n") for f in ENGINE)).hexdigest()[:10]
    return {"format": 2, "checkpoint": CHECKPOINT.name, "lookahead": args.lookahead, "hop": args.hop,
            "render": hashlib.sha1(wav.read_bytes()).hexdigest()[:10], "engine": code}


def heard(wav, args, engine):
    """The piano engine on the rendered file, 20 ms blocks as live: [(committed time, [NoteEvent])] per block,
    saved for --replay."""
    import librosa
    from hearsight.piano_engine import SAMPLE_RATE
    audio, _ = librosa.load(str(wav), sr=SAMPLE_RATE, mono=True)
    engine.reset()
    steps = []
    for i in range(0, len(audio), 320):
        events = engine.push(audio[i:i + 320])
        steps.append((engine.committed_time, events))   # the time after the push, as the live loop reads it
    NOTES.mkdir(parents=True, exist_ok=True)
    (NOTES / f"{wav.stem}.json").write_text(json.dumps({"made_by": made_by(wav, args), "steps": [
        [typed(t), [[e.kind, *(typed(x) for x in (e.pitch, e.velocity, e.time, e.emitted_at))] for e in ev]] for t, ev in steps]}),
        encoding="utf-8")
    return steps


def typed(x):
    """A number as [value, NumPy type code] ("" for a plain Python number). Onset times come as float32 and
    the Analyzer's sums round differently on them, so a replay must give back the very same types."""
    return [x.item(), x.dtype.char] if isinstance(x, np.generic) else [x, ""]


def untyped(v):
    value, code = v
    return np.dtype(code).type(value) if code else value


def saved(wav, args):
    """The saved steps of a file, or the reason they can't be replayed."""
    from hearsight.live_piano import NoteEvent
    f = NOTES / f"{wav.stem}.json"
    if not (f.exists() and wav.exists()):
        return None, "no saved notes (run once without --replay)"
    d = json.loads(f.read_text(encoding="utf-8"))
    now = made_by(wav, args)
    if d["made_by"] != now:
        return None, "notes made by another " + ", ".join(k for k in now if d["made_by"].get(k) != now[k])
    return [(untyped(t), [NoteEvent(e[0], *(untyped(v) for v in e[1:])) for e in ev]) for t, ev in d["steps"]], None


def same(a, b, exact):
    if a is None or b is None or a.quality == " (bass)":
        return False
    return (a.root, a.quality, a.bass) == (b.root, b.quality, b.bass) if exact else a.root == b.root


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--instruments", nargs="+", default=list(INSTRUMENTS))
    ap.add_argument("--styles", nargs="+", default=["block", "arp", "sparse", "broken", "melody"])
    ap.add_argument("--only", nargs="+", help="progression names")
    ap.add_argument("--provisional", action="store_true", help="show provisional chords (counted as lines)")
    ap.add_argument("--lookahead", type=float, default=0.1)
    ap.add_argument("--hop", type=float, default=0.1)
    ap.add_argument("--record", metavar="LABEL", help="also save the scores in the results store under this run label")
    ap.add_argument("--replay", action="store_true", help="the saved notes, on the CPU, instead of the piano model")
    args = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    OUT.mkdir(parents=True, exist_ok=True)

    if not args.replay:
        from pedalboard import load_plugin
        from render_testset import VST3, render_gm, render_vst
        from hearsight.live_piano import LivePianoTranscriber
        # Build the CUDA graph once, reset per file
        engine = LivePianoTranscriber(CHECKPOINT, lookahead_s=args.lookahead, hop_s=args.hop)
    totals, keys, keys_ok, skipped = {}, [], [], []
    for inst in args.instruments:
        source, program = INSTRUMENTS[inst]
        plugin = load_plugin(str(VST3 / f"{inst}.vst3")) if source == "vst3" and not args.replay else None
        for style in args.styles:
            for name, (prog, bpm, repeats, bar, key, drift) in PROGRESSIONS.items():
                if args.only and name not in args.only:
                    continue
                notes, truth, beats = score_notes(prog, bpm, repeats, bar, drift, style, key)
                wav = OUT / f"{inst.replace(' ', '-')}__{style}__{name.replace(' ', '-').replace('/', '')}.wav"
                if args.replay:
                    steps, why = saved(wav, args)
                    if steps is None:
                        skipped.append(f"{wav.stem}: {why}")
                        continue
                else:
                    if not wav.exists():
                        end = [(max(n[1] for n in notes) + 1, 0)]
                        render_vst(plugin, notes, end, wav) if plugin else render_gm(notes, end, program, wav)
                    steps = heard(wav, args, engine)

                analyzer = Analyzer(provisional=args.provisional)
                changes = []
                for now, events in steps:
                    changes += analyzer.update(events, now)

                loop_beats = sum(b for _, b in prog)
                warm = beats[loop_beats]  # end of the first loop
                shown = lambda t: next((c.chord for c in reversed(changes) if c.time <= t), None)
                ok_root = ok_exact = n = 0
                for t0, t1, chord in truth:
                    for t in np.arange(max(t0 + 0.25, warm), t1, 0.05):
                        c = shown(t)
                        n += 1
                        ok_root += same(c, chord, False)
                        ok_exact += same(c, chord, True)
                real_changes = sum(1 for t0, _, _ in truth if t0 >= warm)
                # Lines shown: a refinement rewrites the previous line instead of adding one
                shown_changes = sum(1 for c in changes if c.time >= warm - 0.1 and not c.refines)
                bpm_est = analyzer.beats.bpm or 0
                true_bpm = bpm * (1 + drift)  # tempo at the end
                tempo_ok = min(abs(bpm_est / true_bpm - r) for r in (1,)) < 0.05
                loop_ok = analyzer.loop_length == loop_beats
                key_ok = key is None or analyzer.key.key == key
                summary = analyzer.loop_summary()
                loop_text = " | ".join(f"{c}×{k}" for c, k in summary) if summary else "-"
                t = totals.setdefault((inst, style), np.zeros(7))
                t += [ok_root, ok_exact, n, shown_changes, real_changes, tempo_ok + 10 * loop_ok, 1]
                keys_ok.append(key_ok)
                print(f"{inst:<15} {style:<6} {name:<13} root {ok_root / max(n, 1):6.1%} exact {ok_exact / max(n, 1):6.1%} "
                      f"changes {shown_changes:>2}/{real_changes:<2} tempo {bpm_est:5.1f}/{true_bpm:5.1f} "
                      f"loop {analyzer.loop_length}/{loop_beats} key {'ok' if key_ok else 'NO'} "
                      f"(changes {analyzer.key.changes})  {loop_text}", flush=True)
                kt = analyzer.key
                scale = kt.scale_text()
                print(f"{'':<36}tonality {kt.tonality()}: {scale}", flush=True)
                keys.append({"instrument": inst, "style": style, "name": name, "tonality": kt.tonality(), "scale": scale,
                             "key": [kt.key.tonic, kt.key.minor] if kt.key else None, "total": kt.total.tolist()})

    for s in skipped:
        print(f"skipped {s}")
    # Note histograms and keys, to test the scale choice offline (scripts/scale_test.py)
    (OUT / "keys.json").write_text(json.dumps(keys, indent=1), encoding="utf-8")

    print(f"\n{'instrument':<15} {'style':<7}{'root':>7}{'exact':>8}{'changes':>9}{'tempo ok':>10}{'loop ok':>9}")
    for (inst, style), (r, e, n, sc, rc, tl, m) in totals.items():
        tempo_ok, loop_ok = int(tl % 10), int(tl // 10)
        print(f"{inst:<15} {style:<7}{r / n:>7.1%}{e / n:>8.1%}{sc / rc:>8.2f}x{tempo_ok:>8}/{int(m)}{loop_ok:>7}/{int(m)}")
    if args.record:
        from hearsight import results as store
        rows = [store.row("progressions", "*", "keys", "key", "key", np.mean(keys_ok), len(keys_ok), reference="exact", tool="chord_test")]
        for (inst, style), (r, e, n, sc, rc, tl, m) in totals.items():
            kw = dict(reference="exact", tool="chord_test", options="provisional" if args.provisional else "")
            rows += [store.row("progressions", f"{inst} {style}", "keys", "chords", "root", r / n, int(n), **kw),
                     store.row("progressions", f"{inst} {style}", "keys", "chords", "chord", e / n, int(n), **kw),
                     store.row("progressions", f"{inst} {style}", "keys", "display", "lines_per_change", sc / rc, **kw),
                     store.row("progressions", f"{inst} {style}", "keys", "tempo", "tempo_right", (tl % 10) / m, int(m), **kw)]
        store.record(args.record, rows)


if __name__ == "__main__":
    main()
