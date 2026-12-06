"""Does a placed score's beat grid sit on the music? Checked from the recording alone, so a beat
tracker is never judged by itself.

The placement (scripts/align_score.py) works on chroma at 10 frames/s and on logged notes that arrive
late, so its beats can sit tens of ms off the attacks, or drift, which is the size of the tolerance of
the beat scores. Here the onset strength is folded on the beats (phase 0 = the beat, 0.5 = half a beat
later), over the whole song and over windows of 16 beats:
  offset   where the whole song's attacks peak, within a quarter of a beat of the grid, in seconds
           (onset strength itself reads 30 ms late: measured on clicks and on exact MIDI beats)
  on       the share of windows peaking within 17.5% of a beat of that place (the CMLt tolerance)
Where upper attacks lean elsewhere (an arpeggio on the off-beats) the low band, kick and bass, decides.
A grid with its peak further than that from the beat, or under ON windows, can't be confirmed and
scripts/scorecard.py leaves the song out of the beat scores. --write stores the result in
aligned.align.json ("grid"), where scripts/score_eval.py and scripts/midi_eval.py apply the offset
to the beats and to the score's notes. Run it after placing a score: until then its beat scores
are left out. Offsets under RESOLVED aren't applied: one of +34 ms made a good song read worse.
Control: exact beats on rendered songs (--rendered). They read 81-100% on, peak within 0.03 of a beat,
except where the music really leans on the off-beat (off-beat bass): that song can't be confirmed
either, so a grid is only ever left out, never moved by half a beat. It can also mean the song
has no clear pulse in its attacks: not confirmed is not proven wrong.

Usage:
  uv run scripts/grid_check.py [my_song ...] [--rendered] [--write]
"""

import argparse
import json
import sys
from pathlib import Path

import librosa
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import score_eval
from hearsight import results as store, songs

SR, HOP = 22050, 128
LAG = 0.030                   # s, onset strength against known attacks
PHASES = np.arange(-0.5, 0.5, 0.025)
WINDOW, STEP = 16, 8          # beats
TOLERANCE = 0.175             # of a beat
OFFSET_MAX = 0.25             # of a beat
ON = 0.75
RESOLVED = 0.040              # s: smaller offsets are within the check's own error


def envelopes(wav):
    """Onset strength, all bands and the low band (kick and bass)."""
    y, _ = librosa.load(wav, sr=SR, mono=True)
    low = librosa.feature.melspectrogram(y=y, sr=SR, hop_length=HOP, n_mels=24, fmax=150)
    return (librosa.onset.onset_strength(y=y, sr=SR, hop_length=HOP, aggregate=np.median),
            librosa.onset.onset_strength(S=librosa.power_to_db(low), sr=SR, hop_length=HOP, aggregate=np.mean))


def wrap(p):
    return (p + 0.5) % 1 - 0.5


def check(env, beats):
    """{"offset": s, "peak": of a beat, "on": share of windows}."""
    t = beats[:-1, None] + np.diff(beats)[:, None] * PHASES[None, :] + LAG
    folded = env[np.clip(np.round(t * SR / HOP).astype(int), 0, len(env) - 1)]
    peak = PHASES[np.argmax(folded.mean(axis=0))]
    windows = [PHASES[np.argmax(folded[i:i + WINDOW].mean(axis=0))] for i in range(0, max(len(folded) - WINDOW + 1, 1), STEP)]
    return {"offset": round(float(peak * np.median(np.diff(beats))), 3), "peak": round(float(peak), 3),
            "on": round(float(np.mean(np.abs(wrap(np.array(windows) - peak)) <= TOLERANCE)), 3)}


def confirmed(grid):
    return abs(grid["peak"]) <= OFFSET_MAX and grid["on"] >= ON


def judge(wav, beats):
    """The grid on all bands, or on the low band where the upper attacks lean elsewhere (an arpeggio
    on the off-beats). An offset the check can't resolve isn't applied."""
    every, low = (check(env, beats) for env in envelopes(wav))
    grid = every if confirmed(every) or not confirmed(low) else {**low, "band": "low"}
    return {**grid, "confirmed": confirmed(grid), "offset": grid["offset"] if confirmed(grid) and abs(grid["offset"]) >= RESOLVED else 0.0}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("songs", nargs="*")
    ap.add_argument("--rendered", action="store_true", help="the exact beats on the rendered songs (the control)")
    ap.add_argument("--write", action="store_true", help="store the result in aligned.align.json")
    args = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    every = songs.need()   # without the private songs: one line, and out
    names = args.songs or [d.name for d in every if (d / "aligned.align.json").exists()]
    for song in names:
        al_file = songs.folder(song) / "aligned.align.json"
        wav = (store.band_dump(song, True).parent if args.rendered else songs.folder(song)) / "capture.wav"
        if not wav.exists():
            continue
        beats = np.asarray(score_eval.score_truth(song, rendered=args.rendered)[0], float)
        al = json.loads(al_file.read_text()) if al_file.exists() else {}
        applied = 0.0 if args.rendered else al.get("grid", {}).get("offset", 0.0)
        grid = judge(wav, beats - applied)
        print(f"{song:<26}offset {grid['offset'] * 1000:+5.0f} ms  peak {grid['peak']:+.3f}  on {grid['on']:4.0%}  "
              f"{'ok' if grid['confirmed'] else 'not confirmed'}{' (low band)' if 'band' in grid else ''}", flush=True)
        if args.write and not args.rendered:
            al["grid"] = grid
            al_file.write_text(json.dumps(al))


if __name__ == "__main__":
    main()
