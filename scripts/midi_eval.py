"""Band mode's notes on a real recording, scored against a MIDI file of the song.

The MIDI (one you own, <private>/songs/<song>/reference.mid) is aligned to the recording automatically: the time
offset and tempo factor that best match its notes with YourMT3+'s whole-song notes (same pitch,
onset within 50 ms). Then, per MIDI track:
  whole      share of the track's notes YourMT3+ finds decoding the whole song (any instrument)
  live       share band mode's live worker finds (any instrument; models/band/notes_worker.py)
  shown      share the page shows with its default families (every pitched one but voice;
             "k+b": keys and bass only, the earlier default)
  pc         share found at the right time with the right note name in any octave (live)
  keys       share keys mode found live: the piano model's notes from
             `live_piano.py --file <private>/songs/SONG/capture.wav --log <private>/out/keys_notes/SONG.json`
             (any instrument comes out as piano notes)
and which families the live worker gave the found notes. For each family set, the share of the
notes shown that match a MIDI note (any track, any octave) says how much of the display is noise;
keys mode's notes likewise. --no-live skips band mode's live worker (whole-song and keys mode only).
Only the stretch both cover is scored (a capture can be part of the song).

--rendered and --placed score band mode's notes for the scorecard instead, song after song: the
notes the page shows by default against the score's without the voice (same pitch, onset within
80 ms, as keys mode's notes_f1 in scripts/score_eval.py), and bass_f1, the score's bass part against
the notes shown as bass. --rendered on the reference MIDIs rendered
to audio (<private>/out/reference_render/, exact), --placed on the captures against aligned.mid (or timed.mid,
with the spans left out, as trust.json says, and the notes shown where it names a part the score lacks:
scripts/score_eval.py), where a
placement's own error counts against the notes, and so does each written note that can't be heard
in the mix: compare runs there, not levels. The worker runs once
per song, its notes kept in band_notes.json (rendered) or <private>/out/chart_eval/band_notes/<song>.json.

Usage (band environment; run the whole-song decoding first, see scripts/notes_compare.py):
  uv run --project models/band scripts/midi_eval.py SONG [--midi FILE] [--drum-track N]
      [--scale LO HI] [--offset LO HI] [--no-live]
  uv run --project models/band scripts/midi_eval.py --rendered|--placed [SONG ...] [--record LABEL]
SONG is a song name: capture.wav and reference.mid from <private>/songs/SONG/ (hearsight/songs.py);
an audio path works too, with --midi.
"""

import argparse
import json
import sys
from collections import Counter
from pathlib import Path

import librosa
import mido
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "models" / "band"))
import notes_compare  # noqa: E402
from hearsight import paths, reference, results as store, songs  # noqa: E402
from notes import SR  # noqa: E402

SHOWN = {"keys", "bass", "guitar", "strings", "winds", "synth", "other"}  # the page's defaults
KEYS_BASS = {"keys", "bass"}


def midi_notes(path):
    """{track index: (name, [(onset s, pitch)])} for every track with pitched notes (tempo map
    applied; channel 10, the drums, left out)."""
    mid = mido.MidiFile(path)
    tempo_map, t = [], 0
    for tr in mid.tracks:  # tempo changes, in ticks
        t = 0
        for m in tr:
            t += m.time
            if m.type == "set_tempo":
                tempo_map.append((t, m.tempo))
    tempo_map = sorted(tempo_map) or [(0, 500000)]

    def seconds(tick):
        s, last_tick, tempo = 0.0, 0, tempo_map[0][1]
        for at, tp in tempo_map:
            if at > tick:
                break
            s += (at - last_tick) * tempo / 1e6 / mid.ticks_per_beat
            last_tick, tempo = at, tp
        return s + (tick - last_tick) * tempo / 1e6 / mid.ticks_per_beat

    out = {}
    for i, tr in enumerate(mid.tracks):
        t, notes = 0, []
        for m in tr:
            t += m.time
            if m.type == "note_on" and m.velocity > 0 and m.channel != 9:
                notes.append((seconds(t), m.note))
        if notes:
            out[i] = (tr.name, notes)
    return out


def align(ref, est, step=0.01, scales=(0.97, 1.03), offsets=(-10, 40)):
    """(scale, offset) mapping MIDI time to recording time that matches the most notes. A tab
    transcribed at another tempo (80 bpm for an 88 bpm record) needs a wider `scales` range; a
    capture that starts inside the song, a negative `offsets` range."""
    est_t = np.array([e[0] for e in est]); est_p = np.array([e[1] for e in est])
    n_bins = int(est_t.max() / step) + 200
    grid = np.zeros((128, n_bins), bool)
    for t, p in zip(est_t, est_p):
        b = int(t / step)
        grid[p, max(0, b - 5):b + 6] = True  # ±50 ms
    rt = np.array([r[0] for r in ref]); rp = np.array([r[1] for r in ref])
    best = (-1, 1.0, 0.0)
    offsets = np.arange(offsets[0], offsets[1], step)
    for scale in np.arange(scales[0], scales[1] + 1e-4, 0.0005):  # 0.1 s over a 4 min song
        bins = np.round((rt[None, :] * scale + offsets[:, None]) / step).astype(int)
        ok = (bins >= 0) & (bins < n_bins)
        hits = (grid[rp[None, :].repeat(len(offsets), 0), np.clip(bins, 0, n_bins - 1)] & ok).sum(1)
        k = int(np.argmax(hits))
        if hits[k] > best[0]:
            best = (int(hits[k]), float(scale), float(offsets[k]))
    return best[1], best[2]


def found(ref, est, tol=0.05, octave_free=False):
    """Index of the matching estimate for each reference note, or None (one-to-one, nearest)."""
    used, out = set(), []
    for on, p in ref:
        cands = [i for i, e in enumerate(est) if i not in used and abs(e[0] - on) <= tol
                 and (e[1] % 12 == p % 12 if octave_free else e[1] == p)]
        j = min(cands, key=lambda i: abs(est[i][0] - on)) if cands else None
        if j is not None:
            used.add(j)
        out.append(j)
    return out


def worker_notes(wav, cache):
    """Band mode's notes on a file [(onset, pitch, family)], kept in `cache` (remade in the battery when made from
    other code or audio: results.keep)."""
    if store.keep(cache, "band-notes", [wav], reuse=True):
        return [tuple(n) for n in json.loads(cache.read_text())]
    audio, _ = librosa.load(str(wav), sr=SR, mono=True)

    class A:
        hop, lookahead, no_graph = 0.25, 0.1, False
    live, _ = notes_compare.live_notes(audio, A)
    cache.parent.mkdir(parents=True, exist_ok=True)
    cache.write_text(json.dumps(live))
    store.stamp(cache, "band-notes", [wav])
    return live


MIN_BASS = 20   # score notes for a bass part to be scored


def note_scores(ref, est, tol=0.08):
    """(precision, recall, F1) of est [(onset, pitch)] against ref, each note matched once."""
    heard, hits = {}, 0
    for t, p in est:
        heard.setdefault(p, []).append(t)
    heard = {p: np.sort(t) for p, t in heard.items()}
    used = {p: np.zeros(len(t), bool) for p, t in heard.items()}
    for on, p in sorted(ref):
        if p not in heard:
            continue
        t = heard[p]
        lo, hi = np.searchsorted(t, on - tol), np.searchsorted(t, on + tol, side="right")
        free = [i for i in range(lo, hi) if not used[p][i]]
        if free:
            used[p][min(free, key=lambda i: abs(t[i] - on))] = True
            hits += 1
    prec, rec = hits / max(len(est), 1), hits / max(len(ref), 1)
    return prec, rec, 2 * prec * rec / max(prec + rec, 1e-9)


def band_notes(names, rendered, label):
    set_ = "reference-render" if rendered else "real"
    for song in names:
        folder = songs.folder(song)
        if rendered:
            wav = paths.OUT / "reference_render" / song / "capture.wav"
            cache, midi, span, moved = wav.with_name("band_notes.json"), folder / "reference.mid", None, 0.0
        else:
            placement, skip = store.trust(folder, notes=True)    # as in score_eval.py, with the spans left out of note scores
            wav, cache = folder / "capture.wav", paths.OUT / "chart_eval" / "band_notes" / f"{song}.json"
            if placement == "timed":
                al, midi, moved = {}, folder / "timed.mid", 0.0
                span = [(s["rec"][0], s["rec"][-1]) for s in json.loads((folder / "timed.json").read_text(encoding="utf-8"))["segments"]]
            else:
                al = json.loads((folder / "aligned.align.json").read_text())
                midi = folder / "aligned.mid"
                moved = al.get("grid", {}).get("offset", 0.0)   # scripts/grid_check.py
                span = [(al["bars"][0] + moved, al["bars"][-1] + moved)]
            span = store.without(span, skip)
        if not wav.exists():
            print(f"{song}: no audio yet", flush=True)
            continue
        moved_notes = moved + (al.get("beat_shift", 0.0) if not rendered else 0.0)   # as in score_eval.py
        notes = [n for n in reference.read_midi(midi)[0] if n.family != "voice"]
        ref = [(n.onset + moved_notes, n.pitch) for n in notes]
        bass_ref = [(n.onset + moved_notes, n.pitch) for n in notes if n.family == "bass"]
        heard = worker_notes(wav, cache)
        est = [(t, p) for t, p, fam in heard if fam in SHOWN]
        bass_est = [(t, p) for t, p, fam in heard if fam == "bass"]
        if span:
            inside = lambda ns: [n for n in ns if any(a <= n[0] <= b for a, b in span)]
            ref, est, bass_ref, bass_est = inside(ref), inside(est), inside(bass_ref), inside(bass_est)
        if not rendered:     # a part the score lacks: its notes can't be checked (trust.json, "missing_parts")
            missing = store.missing_parts(folder)
            est, bass_est = store.unmissed(est, missing, ref), store.unmissed(bass_est, missing, ref)
        prec, rec, f1 = note_scores(ref, est)
        scores = [("notes_f1", f1), ("notes_precision", prec), ("notes_recall", rec)]
        if len(bass_ref) >= MIN_BASS:
            scores.append(("bass_f1", note_scores(bass_ref, bass_est)[2]))
        print(f"{song:<24} band notes precision {prec:.0%}  recall {rec:.0%}  F1 {f1:.0%}  ({len(est)} shown, {len(ref)} in the score)", flush=True)
        if label:
            kw = dict(reference="midi" if rendered else "score", tool="midi_eval")
            store.record(label, [store.row(set_, song, "band", "notes", m, v, len(ref), **kw) for m, v in scores])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("song", nargs="*", help="song name (songs/<song>/ in the private folder) or audio file")
    ap.add_argument("--midi", type=Path, help="MIDI of the song (default: the song's reference.mid)")
    ap.add_argument("--drum-track", type=int, action="append", default=[], help="tracks to leave out (drums)")
    ap.add_argument("--scale", type=float, nargs=2, default=(0.97, 1.03),
                    help="tempo factors to try, MIDI to recording (a tab at 80 bpm for an 88 bpm record: 0.88 0.94)")
    ap.add_argument("--offset", type=float, nargs=2, default=(-10, 40),
                    help="recording time of the MIDI's start to try, in s (negative: the capture starts inside the song)")
    ap.add_argument("--no-live", action="store_true", help="skip band mode's live worker (faster)")
    ap.add_argument("--rendered", action="store_true", help="band mode's notes on the rendered reference MIDIs")
    ap.add_argument("--placed", action="store_true", help="band mode's notes on the captures against their placed scores")
    ap.add_argument("--record", metavar="LABEL", help="also save the scores in the results store under this run label")
    args = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    if args.rendered or args.placed:
        def placed(d):
            if store.trust(d)[0] == "timed":
                return (d / "timed.mid").exists()
            a = json.loads((d / "aligned.align.json").read_text()) if (d / "aligned.align.json").exists() else None
            return isinstance(a, dict) and not store.placement_problem(a)
        every = songs.need()   # without the private songs: one line, and out
        band_notes(args.song or [d.name for d in every if (d / "reference.mid").exists() and (args.rendered or placed(d))],
                   args.rendered, args.record)
        return
    args.song = args.song[0]
    args.audio = songs.file(args.song, "capture.wav")
    tracks = midi_notes(args.midi or songs.file(args.song, "reference.mid"))
    drums = set(args.drum_track) or {i for i, (name, n) in tracks.items()
                                     if name.split()[-1:] == ["10"] or "drum" in name.lower()}
    pitched = {i: v for i, v in tracks.items() if i not in drums}
    whole = notes_compare.whole_notes(args.audio)
    scale, offset = align([n for _, ns in pitched.values() for n in ns], whole, scales=args.scale, offsets=args.offset)
    span = [t * scale + offset for _, ns in pitched.values() for t, _ in ns]
    duration = librosa.get_duration(path=str(args.audio))  # a capture may cover only part of the MIDI
    lo, hi = max(min(span) - 0.5, 0.0), min(max(span) + 0.5, duration - 0.5)
    print(f"MIDI aligned: recording time = {scale:.4f} × MIDI time + {offset:.2f} s; scored {lo:.1f}-{hi:.1f} s")

    if args.no_live:
        live = []
    else:
        audio, _ = librosa.load(str(args.audio), sr=SR, mono=True, duration=hi + 3)

        class A:
            hop, lookahead, no_graph = 0.25, 0.1, False
        live, _ = notes_compare.live_notes(audio, A)
    log = paths.OUT / "keys_notes" / f"{songs.name(args.audio)}.json"  # keys mode on the file, as live
    keys = sorted((e["time"], int(e["pitch"]), "keys") for e in json.loads(log.read_text())["events"]
                  if e["kind"] == "on" and lo <= e["time"] <= hi) if log.exists() else []
    whole = [n for n in whole if lo <= n[0] <= hi]
    live = [n for n in live if lo <= n[0] <= hi]
    shown = [n for n in live if n[2] in SHOWN]
    kb = [n for n in live if n[2] in KEYS_BASS]
    print(f"notes in that span: whole-song {len(whole)}, live {len(live)} (shown by default {len(shown)}, "
          f"keys and bass {len(kb)})\n")
    print(f"{'track':<28}{'notes':>6}{'whole':>8}{'live':>8}{'shown':>8}{'k+b':>8}{'pc':>8}   families of the live notes found")
    for i, (name, ns) in pitched.items():
        ref = [(t * scale + offset, p) for t, p in ns if lo <= t * scale + offset <= hi]
        if not ref:
            continue
        fw, fl, fs, fk = found(ref, whole), found(ref, live), found(ref, shown), found(ref, kb)
        fpc, fkeys = found(ref, live, octave_free=True), found(ref, keys)
        fams = Counter(live[j][2] for j in fl if j is not None)
        rate = lambda f: sum(j is not None for j in f) / len(f)
        print(f"{name:<28}{len(ref):>6}{rate(fw):>8.0%}{rate(fl):>8.0%}{rate(fs):>8.0%}{rate(fk):>8.0%}{rate(fpc):>8.0%}"
              f"{rate(fkeys):>8.0%}   "
              + ", ".join(f"{k} {v}" for k, v in fams.most_common()))
    every = [(t * scale + offset, p) for _, ns in pitched.values() for t, p in ns if lo <= t * scale + offset <= hi]
    for label, est in (("shown by default", shown), ("keys and bass", kb), ("keys mode", keys)):
        hit = set(j for j in found(sorted(every), est, octave_free=True) if j is not None)
        print(f"{label}: {len(est)} notes, {len(hit) / max(len(est), 1):.0%} match a MIDI note (any track, any octave)")


if __name__ == "__main__":
    main()
