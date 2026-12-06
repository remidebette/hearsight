"""The Exquis pads around a chord change: do the outlined notes and the lit chord agree?

Band mode's notes (YourMT3+ worker, models/band/notes_worker.py) reach the page ~0.65 s after
they sound; a note still sounding at a window's end is sent open and closed by a later window,
so its outline also stays ~0.5 s after it ends. The chord comes from band-live's display (models/band/live.py), lit
when its guess or decision is shown.

This replays both on the rendered band songs (data/band, known notes and chords): the worker fed
as live (its real emit and close times: window end + decode time) and band-live's chord events
(live.py --file --dump: the stream time each chord appeared), for each --early-frames setting.
The page's outlines are simulated every 20 ms (a note is outlined from its arrival until its end,
or until the page learns of its end, as noteLevel() in hearsight/webui/index.html; the 0.25 s fade
not counted), for the families shown by default (all but voice and drums).

Outline rules (scored against the first --early-frames setting):
  current       as the page does
  release       on each chord event (guesses too), notes that started before the chord, are still
                outlined and whose pitch class is not in the new chord end there
  scored in the first second after each real chord change and over the whole song (after 4 s):
  outline time on notes really sounding then (right), on notes already ended (stale), and sounding
  notes not outlined (missing), as shares of the sounding-note time.
Note ends: each outlined note matched to a known one (same pitch, onset within 80 ms), the time its
outline ends after the known note really ends (median / p90), the share outlined more than 1 s
too long, and the share cut more than 0.1 s before the end.
Chord on screen, per setting: share of time the right root is lit, the delay from each change of
root to the new root lit, chord lines per real change, and the share of outlines (first second
after a change) on notes outside the lit chord (the shown parts of these songs play chord tones
only, so each is a pad showing one chord lit and another's notes outlined).

Usage (band environment):
  uv run --project models/band scripts/outline_test.py [--only SONG ...] [--early-frames 0 3]
      [--worker "--close-misses 1"]
--early-frames with no setting skips the chords (notes and outlines only, the current rule);
--worker passes options to the note worker.
"""

import argparse
import json
import subprocess
import sys
from pathlib import Path

import librosa
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "models" / "band"))
from notes import SR, StreamingNotes  # noqa: E402
from render_band import DRUMS, VOICE, SONGS, arrange  # noqa: E402

from hearsight import chordname  # noqa: E402
from hearsight.pitch import up  # noqa: E402

BAND = ROOT / "data" / "band"
HIDDEN = {"voice", "drums"}
FRAME = 0.02


def worker_notes(audio, worker_args=()):
    """Notes as the page gets them: [{"on", "off" (or None), "pitch", "family", "arrive", "close_arrive"}].
    Arrival = the note's "ready" in StreamingNotes (models/band/notes.py): the end of the window decoded
    + that decode's time. The worker is fed the audio and 3 s of silence (the last notes come out)."""
    worker = StreamingNotes(extra=worker_args)
    worker.play(audio)
    notes, by_id = [], {}
    for msg in worker.take():  # in the order sent; drum notes are not passed on
        if "pitch" in msg:
            n = {"on": msg["onset"], "off": msg["offset"], "pitch": msg["pitch"], "family": msg["family"],
                 "arrive": msg["ready"], "close_arrive": None}
            by_id[msg["id"]] = n
            if n["family"] not in HIDDEN:
                notes.append(n)
        elif msg["id"] in by_id:  # {"id", "close"}
            n = by_id[msg["id"]]
            n["off"], n["close_arrive"] = msg["close"], msg["ready"]
    return notes


def chord_events(wav, early_frames):
    """Band-live's chords on the file: ([(stream time shown, chord start time, pitch classes,
    root)] sorted by time shown, chord lines shown after the first 4 s)."""
    dump = ROOT / "out" / "outline_test" / f"{wav.stem}_early{early_frames}.json"
    subprocess.run(["uv", "run", "--project", "models/band", "models/band/live.py", "--file", str(wav),
                    "--dump", str(dump), "--early-frames", str(early_frames)], cwd=ROOT, check=True,
                   stdout=subprocess.DEVNULL)
    out, lines = [], 0
    for d in json.loads(dump.read_text())["decisions"]:
        label = d["label"]
        tones = set() if label in ("N", "X") else set(chord_tones(label))
        out.append((d["shown"], d["time"], tones, None if label in ("N", "X") else chord_tones(label)[0]))
        lines += d["new_line"] and d["shown"] >= 4.0
    return sorted(out, key=lambda e: e[0]), lines


def chord_tones(label):
    """mir_eval label ('C:maj7', 'G:maj/7') -> pitch classes of the chord (bass ignored)."""
    c = chordname.read_label(label)
    return [up(c.root, i) for i in chordname.LABEL_TONES.get(c.quality, (0, 4, 7))]


def outline_end(n):
    """When the page stops outlining a note: its end, or when the page learns of it if later."""
    return max(n["off"], n["close_arrive"] or n["arrive"]) if n["off"] is not None else float("inf")


def release_ends(notes, events):
    """The `release` rule: the first chord event while a note is outlined that it started
    before and isn't a tone of ends its outline."""
    ends = []
    for n in notes:
        end = outline_end(n)
        for shown, start, pcs, _ in events:
            if n["arrive"] <= shown < end and n["on"] < start and n["pitch"] % 12 not in pcs:
                end = shown
                break
        ends.append(end)
    return ends


def tally(truth, notes, ends, frames):
    """(right, stale, missing, sounding) frame counts: per frame, per pitch."""
    right = stale = missing = sounding = 0
    for t in frames:
        real = {p for on, off, p in truth if on <= t < off}
        shown = {n["pitch"] for n, e in zip(notes, ends) if n["arrive"] <= t < e}
        right += len(shown & real)
        stale += len(shown - real)
        missing += len(real - shown)
        sounding += len(real)
    return np.array([right, stale, missing, sounding])


def lit_at(events, t):
    """Pitch classes lit at stream time t (the last chord event shown by then)."""
    pcs = set()
    for shown, _, tones, _ in events:
        if shown > t:
            break
        pcs = tones
    return pcs


def chord_screen(events, chords, frames, warm):
    """The chord display in real time vs the song's chords: (share of frames with the right root
    lit, [delays from each change to its root first lit], lines shown, real changes)."""
    roots = [chord_tones(label)[0] for _, _, label in chords]
    starts = np.array([s for s, _, _ in chords])
    right = 0
    for t in frames:
        i = np.searchsorted(starts, t, side="right") - 1
        root = next((r for sh, _, _, r in reversed(events) if sh <= t), None)
        right += i >= 0 and root == roots[i]
    delays = []
    for (s, _, label), prev in zip(chords[1:], chords):
        if s < warm or chord_tones(label)[0] == chord_tones(prev[2])[0]:
            continue
        shown = next((sh for sh, _, _, r in events if sh >= s and r == chord_tones(label)[0]), None)
        if shown is not None and shown - s < 4.0:
            delays.append(shown - s)
    changes = sum(1 for (s, _, a), (_, _, b) in zip(chords[1:], chords) if s >= warm and a != b)
    return right / len(frames), delays, changes


def end_errors(truth, notes):
    """For each outlined note matched to a known one: its outline end minus the known end."""
    out = []
    for n in notes:
        match = [off for on, off, p in truth if p == n["pitch"] and abs(on - n["on"]) < 0.08]
        if match:
            out.append(outline_end(n) - match[0])
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", nargs="+")
    ap.add_argument("--worker", default="", help="options for models/band/notes_worker.py")
    ap.add_argument("--early-frames", type=int, nargs="*", default=[1],
                    help="models/band/live.py --early-frames settings to compare (0: guesses at beat ends)")
    args = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    rules = ("current", "release") if args.early_frames else ("current",)
    totals = {(r, w): np.zeros(4) for r in rules for w in ("change", "song")}
    lags = {"on": [], "end": []}
    errors, sent = [], 0
    screen = {f: {"right": [], "delays": [], "lines": 0, "changes": 0, "off chord": np.zeros(2)} for f in args.early_frames}
    for wav in sorted(BAND.glob("*.wav")):
        name = wav.stem.split("__")[0]
        if args.only and name not in args.only:
            continue
        song_notes, chords, _, _ = arrange(SONGS[name])
        truth = [(on, off, p) for c, on, off, p, _ in song_notes if c not in (DRUMS, VOICE)]
        audio, _ = librosa.load(str(wav), sr=SR, mono=True)
        notes = worker_notes(audio, args.worker.split())
        errors += end_errors(truth, notes)
        sent += len(notes)
        end = len(audio) / SR
        song_frames = np.arange(4.0, end, FRAME)
        change_frames = np.concatenate([np.arange(s, min(s + 1.0, end), FRAME) for s, _, _ in chords[1:] if s >= 4.0])
        lags["on"] += [n["arrive"] - n["on"] for n in notes]
        lags["end"] += [n["close_arrive"] - n["off"] for n in notes if n["close_arrive"] is not None]
        line = [f"{len(notes)} notes"]
        if not args.early_frames:
            ends = [outline_end(n) for n in notes]
            for where, frames in (("change", change_frames), ("song", song_frames)):
                totals[("current", where)] += tally(truth, notes, ends, frames)
        for k, frames_setting in enumerate(args.early_frames):
            events, lines = chord_events(wav, frames_setting)
            sc = screen[frames_setting]
            right, delays, changes = chord_screen(events, chords, song_frames, 4.0)
            sc["right"].append(right); sc["delays"] += delays; sc["changes"] += changes; sc["lines"] += lines
            # Outlines on notes outside the chord lit, in the first second after a change (the
            # rendered songs' shown parts play chord tones only, so these are the pads' mismatches)
            ends = [outline_end(n) for n in notes]
            for t in change_frames:
                lit = lit_at(events, t)
                shown = {n["pitch"] % 12 for n, e in zip(notes, ends) if n["arrive"] <= t < e}
                sc["off chord"] += [len(shown - lit), len(shown)]
            line.append(f"early {frames_setting}: root lit {right:.0%}, delay {np.median(delays):.2f} s")
            if k == 0:  # the outline rules, against the first chord setting
                for rule in rules:
                    ends = [outline_end(n) for n in notes] if rule == "current" else release_ends(notes, events)
                    for where, frames in (("change", change_frames), ("song", song_frames)):
                        totals[(rule, where)] += tally(truth, notes, ends, frames)
        print(f"{wav.stem:<28} " + "   ".join(line), flush=True)
    chords = f"chords from --early-frames {args.early_frames[0]}; " if args.early_frames else ""
    print(f"\n{sent} notes shown. Outlines ({chords}shares of sounding-note time)")
    print(f"{'rule':<10}{'where':<30}{'right':>8}{'stale':>8}{'missing':>9}")
    for (rule, where), s in totals.items():
        label = "first second after a change" if where == "change" else "whole song (after 4 s)"
        print(f"{rule:<10}{label:<30}{s[0] / s[3]:>8.1%}{s[1] / s[3]:>8.1%}{s[2] / s[3]:>9.1%}")
    print("Notes reach the page after they sound (median / 90th percentile): "
          + ", ".join(f"{k} {np.median(v):.2f} / {np.percentile(v, 90):.2f} s"
                      for k, v in (("onsets", lags["on"]), ("ends", lags["end"])) if v))
    e = np.array(errors)
    print(f"Outlines end after the notes really end: median {np.median(e):.2f} s, p90 {np.percentile(e, 90):.2f} s; "
          f"{np.mean(e > 1.0):.1%} more than 1 s late, {np.mean(e < -0.1):.1%} cut more than 0.1 s early "
          f"({len(e)} notes matched)")
    if not args.early_frames:
        return
    print(f"\nChord on screen in real time{'':<4}{'root right':>12}{'lit after a change (median / p90)':>36}"
          f"{'lines per change':>18}{'outlines off the lit chord, 1st s':>36}")
    for f, sc in screen.items():
        d = sc["delays"]
        print(f"{'--early-frames ' + str(f):<32}{np.mean(sc['right']):>12.1%}"
              f"{f'{np.median(d):.2f} / {np.percentile(d, 90):.2f} s':>36}{sc['lines'] / max(sc['changes'], 1):>18.2f}"
              f"{sc['off chord'][0] / max(sc['off chord'][1], 1):>36.1%}")


if __name__ == "__main__":
    main()
