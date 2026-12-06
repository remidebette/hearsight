"""End-to-end delay: from the PC playing a sound to the live page receiving it.

Plays a rendered test progression through the default output device (you will hear it) while
keys mode (scripts/live_piano.py) or band mode (models/band/live.py) listens to the PC's audio
as it does live (WASAPI loopback), and reads the page's event stream like the page does. The
playback and the events are timed on this process's clock, so each delay covers everything:
the output buffer, the capture, the models, and the event reaching the page (the page then draws
it on its next frame, ~8 ms at 120 Hz). Scored against the test's known notes and chords:
  notes    first note event of each played note (same pitch, onset placed within 50 ms once the
           stream's offset to the file is found): received after the note started playing
  chords   each change of chord root: the first chord event with the new root (a ▷ guess counts)
A click test puts the first part, from handing a sound to the device to its reaching the
loopback capture, at ~40 ms (Focusrite, shared mode); the rest is the models' lookahead and hop
(keys mode ~0.18 s, PLAN.md) and ~30 ms of capture blocks and transport.
The test file is a chord_test.py render (scripts/chord_test.py PROGRESSIONS, rendered once by it).

Usage:
  uv run scripts/e2e_test.py --mode keys [--mode-args=--fast] [--progression "pop 4/4"]
      [--instrument "GM Grand Piano"] [--style block] [--port 8795]
  uv run scripts/e2e_test.py --mode band [--mode-args="--notes piano"]
"""

import argparse
import json
import subprocess
import sys
import threading
import time
import urllib.request
from pathlib import Path

import numpy as np
import soundcard as sc
import soundfile as sf

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import chord_test  # noqa: E402


def read_events(port, out, stop):
    """Append (receipt time, event) for every event from the live server until `stop`."""
    for _ in range(180):  # the models take a while to load
        try:
            stream = urllib.request.urlopen(f"http://localhost:{port}/events", timeout=5)
            break
        except Exception:
            time.sleep(1)
    else:
        raise SystemExit("the live server did not start")
    for raw in stream:
        if stop.is_set():
            return
        line = raw.decode("utf-8").strip()
        if line.startswith("data:"):
            out.append((time.perf_counter(), json.loads(line[5:])))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=["keys", "band"], default="keys")
    ap.add_argument("--mode-args", default="", help='more options for the mode: "--fast", "--notes"')
    ap.add_argument("--progression", default="pop 4/4")
    ap.add_argument("--instrument", default="GM Grand Piano")
    ap.add_argument("--style", default="block")
    ap.add_argument("--port", type=int, default=8795)
    args = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")

    prog, bpm, repeats, bar, key, drift = chord_test.PROGRESSIONS[args.progression]
    notes, truth, beats = chord_test.score_notes(prog, bpm, repeats, bar, drift, args.style, key)
    wav = chord_test.OUT / (f"{args.instrument.replace(' ', '-')}__{args.style}__"
                            f"{args.progression.replace(' ', '-').replace('/', '')}.wav")
    if not wav.exists():
        raise SystemExit(f"{wav} is missing: render it with scripts/chord_test.py --only \"{args.progression}\"")
    audio, sr = sf.read(wav, dtype="float32")

    if args.mode == "keys":
        cmd = ["uv", "run", "scripts/live_piano.py", "--web", "--port", str(args.port)]
    else:
        cmd = ["uv", "run", "--project", "models/band", "models/band/live.py", "--web", "--port", str(args.port)]
    proc = subprocess.Popen(cmd + args.mode_args.split(), cwd=ROOT, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    events, stop = [], threading.Event()
    try:
        threading.Thread(target=read_events, args=(args.port, events, stop), daemon=True).start()
        while not events:  # the server is up and sending (the hello, or ticks)
            time.sleep(0.2)
        time.sleep(3)  # models warm, the capture running
        # The player is opened first (opening a WASAPI stream takes ~0.2 s), then fed from silence:
        # a sound handed to the device reaches the loopback capture ~40 ms later (a click test)
        with sc.default_speaker().player(samplerate=sr) as player:
            time.sleep(1.0)
            t_play = time.perf_counter()
            player.play(audio)  # returns once written, at the device's pace
        time.sleep(3)
    finally:
        stop.set()
        # uv -> python (-> note worker): stop the whole tree
        subprocess.run(["taskkill", "/T", "/F", "/PID", str(proc.pid)], capture_output=True)

    played = [(on, p) for on, _, p, _ in notes]
    ons = [(t, ev) for t, ev in events if ev.get("type") == "note" and ev.get("kind") != "off" and t > t_play]
    # Stream time of the file's start: the offset that places the most note events on played onsets
    pitches = {}
    for on, p in played:
        pitches.setdefault(int(p), []).append(on)
    def hits(off):
        return sum(any(abs(ev["time"] - off - on) < 0.05 for on in pitches.get(int(ev["pitch"]), ())) for _, ev in ons)
    guess = np.arange(0, 60, 0.01)
    coarse = [hits(o) for o in guess[::10]]
    best = guess[::10][int(np.argmax(coarse))]
    fine = np.arange(best - 0.1, best + 0.1, 0.002)
    off = float(fine[int(np.argmax([hits(o) for o in fine]))])

    note_lag, used = [], set()
    for on, p in played:
        for i, (t, ev) in enumerate(ons):
            if i not in used and int(ev["pitch"]) == int(p) and abs(ev["time"] - off - on) < 0.05:
                used.add(i)
                note_lag.append(t - (t_play + on))
                break
    chord_lag, missed = [], 0
    chords = [(t, ev) for t, ev in events if ev.get("type") == "chord" and t > t_play]
    for (s0, _, c0), (s1, _, c1) in zip(truth, truth[1:]):
        if c0.root == c1.root:
            continue
        due = t_play + s1
        first = next((t for t, ev in chords if due - 0.05 <= t <= due + 4 * 60 / bpm and ev.get("root") == c1.root), None)
        if first is None:
            missed += 1
        else:
            chord_lag.append(first - due)

    q = lambda x, p: f"{np.percentile(x, p) * 1000:.0f}"
    print(f"{args.mode} mode {args.mode_args or '(defaults)'}; {wav.name}; file start at stream {off:.2f} s")
    if note_lag:
        print(f"  notes   {len(note_lag)}/{len(played)} found   delay median {q(note_lag, 50)} ms   p90 {q(note_lag, 90)} ms")
    if chord_lag:
        print(f"  chords  {len(chord_lag)} root changes shown, {missed} missed   delay median {q(chord_lag, 50)} ms"
              f"   p90 {q(chord_lag, 90)} ms")
    elif missed:
        print(f"  chords  none of the {missed} root changes shown within 4 beats")


if __name__ == "__main__":
    main()
