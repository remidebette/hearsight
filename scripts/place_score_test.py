"""The score placer (scripts/place_score.py) end to end on a made-up song, where the answer is known.

The song is one of scripts/demo_songs.py's (the pop loop: drums, bass, electric piano, strings, a voice), its
reference.mid saved as the score in a folder of its own, out/place_score_test/demo_placer/sheets/, outside the
private folder as anyone's song would be. The recording is that score played STRETCH times slower through
FluidSynth (the soundfont the renders use), after LEAD s of silence: every note of the score has a known time on
it, LEAD + STRETCH x its score time. The placer then runs as a user would, each step a command: convert (the MIDI
score to reference.mid, the audio to capture.wav), align, time and status; with --listen also the listening file.
Each note of timed.mid (and of aligned.mid) is paired with its score note (per track and pitch, in order) and
compared with its known time.

Passes when timed.mid holds every score note once and its median error is under 20 ms with 90% within 50 ms.
Limits: the recording is the same soundfont as the render the placer compares it with, at one tempo, so this is the
easy case; it checks that the steps run and fit together, not how well they place a real record (the listening
round does that).
Needs FluidSynth in WSL (README, Requirements); no GPU, no private folder. About a minute.

Usage (main environment):
  uv run scripts/place_score_test.py [--listen]
"""

import argparse
import shutil
import subprocess
import sys
from pathlib import Path

import librosa
import mido
import numpy as np
import soundfile

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
import demo_songs  # noqa: E402
import render_band  # noqa: E402
from hearsight import songs  # noqa: E402
from timed_score import read_tracks  # noqa: E402

WORK = ROOT / "out" / "place_score_test"
NAME, DEMO = "demo_placer", "ext-pop"
STRETCH, LEAD = 1.04, 1.5     # the recording: the score this many times slower, after this many seconds of silence
MEDIAN_MS, WITHIN_MS, SHARE = 20, 50, 0.9


def place(*args):
    """One step of the placer, as a command."""
    print(f"$ place_score.py {' '.join(str(a) for a in args)}", flush=True)
    subprocess.run([sys.executable, str(ROOT / "scripts" / "place_score.py"), *map(str, args)], cwd=ROOT, check=True)


def errors(score, placed):
    """Each placed note against its known time on the recording, paired per track and pitch in order -> (errors s,
    notes missing or extra)."""
    def by_pitch(tracks):
        out = {}
        for name, _, notes in tracks:
            for on, _, pitch, _ in notes:     # read_tracks marks drums in the name, and timed.mid keeps the mark
                out.setdefault((name.replace(" drums", ""), pitch), []).append(on)
        return {k: sorted(v) for k, v in out.items()}
    want, got = by_pitch(score), by_pitch(placed)
    errs, odd = [], 0
    for key in want.keys() | got.keys():
        a, b = want.get(key, []), got.get(key, [])
        odd += abs(len(a) - len(b))
        errs += [t - (LEAD + STRETCH * s) for s, t in zip(a, b)]
    return np.array(errs), odd


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--listen", action="store_true", help="also the listening file (ffmpeg, the sampled instruments)")
    args = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    folder = WORK / NAME
    shutil.rmtree(folder, ignore_errors=True)
    (folder / "sheets").mkdir(parents=True)
    songs.SONGS = WORK                                 # where demo_songs writes it
    demo_songs.write_song(DEMO, NAME)
    score = folder / "sheets" / "my_score.mid"
    (folder / "reference.mid").replace(score)

    slow = mido.MidiFile(score)                        # the recording: the score slower, after a silence
    for track in slow.tracks:
        for i, m in enumerate(track):
            if m.type == "set_tempo":
                track[i] = m.copy(tempo=round(m.tempo * STRETCH))
    slow.save(WORK / "recording.mid")
    render_band.fluidsynth(WORK / "recording.mid", WORK / "recording.wav")
    y, sr = librosa.load(WORK / "recording.wav", sr=None, mono=True)
    soundfile.write(WORK / "recording.wav", np.r_[np.zeros(int(LEAD * sr)), y], sr)

    place("convert", folder, "--recording", WORK / "recording.wav")
    place("align", folder)
    place("time", folder)
    if args.listen:
        place("listen", folder)
    place("status", folder)

    ref = read_tracks(folder / "reference.mid")
    ok = True
    for name in ("aligned.mid", "timed.mid"):
        errs, odd = errors(ref, read_tracks(folder / name))
        a = np.abs(errs)
        median, share = float(np.median(a) * 1000), float(np.mean(a < WITHIN_MS / 1000))
        print(f"{name:<12}{len(errs)} notes paired, {odd} missing or extra: off by {median:.0f} ms median, "
              f"{np.percentile(a, 90) * 1000:.0f} ms at 90%, {share:.0%} within {WITHIN_MS} ms")
        if name == "timed.mid":
            ok = odd == 0 and median < MEDIAN_MS and share >= SHARE
    print("pass" if ok else f"FAIL: timed.mid should hold every note once, under {MEDIAN_MS} ms median, {SHARE:.0%} within {WITHIN_MS} ms")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
