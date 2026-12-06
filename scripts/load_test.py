"""Measure band mode's live load: GPU use and how late notes reach the page, at real speed.

Starts models/band/live.py with --web --notes on a capture (played at real speed, no sound),
listens to its event stream like the page does, and samples the GPU with nvidia-smi:
  gpu        utilisation (%), median and 90th percentile over the run
  note lag   stream time when a note is published minus its onset (s): the note model's delay,
             including any backlog; median, 90th percentile, and over the last third of the run
             (a growing lag means the note model can't keep up)
  notes      notes received per second of music
  load       band mode's own reports (stats events): note model busy share, longest decode
  behind     how far the stream fell behind the wall clock (band mode's own steps too slow), at the end
  corrector  with --corrector: its busy share, and when a corrected span reaches the page (stream time
             at publication minus the span's end and start: `look` + the wait for a step + its compute)

Usage:
  uv run scripts/load_test.py <private>/songs/my_song/capture.wav [--seconds 90] [--notes yourmt3|piano|none] [--corrector] [--live-args "--notes-hop 0.25"]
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

ROOT = Path(__file__).resolve().parent.parent


def sample_gpu(stop, out):
    while not stop.is_set():
        try:
            r = subprocess.run(["nvidia-smi", "--query-gpu=utilization.gpu", "--format=csv,noheader,nounits"],
                               capture_output=True, text=True, timeout=5)
            out.append(float(r.stdout.strip().splitlines()[0]))
        except Exception:
            pass
        time.sleep(0.5)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("audio", type=Path)
    ap.add_argument("--seconds", type=float, default=90)
    ap.add_argument("--notes", default="yourmt3")
    ap.add_argument("--port", type=int, default=8790)
    ap.add_argument("--corrector", action="store_true", help="also run SheetSage2's corrector (models/band/corrector.py)")
    ap.add_argument("--live-args", default="", help='more models/band/live.py options: "--notes-hop 0.25"')
    args = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    notes = [] if args.notes == "none" else ["--notes", args.notes]
    proc = subprocess.Popen(["uv", "run", "--project", "models/band", "models/band/live.py", "--web", "--port",
                             str(args.port), *notes, *(["--corrector"] if args.corrector else []),
                             *args.live_args.split(), "--file", str(args.audio)],
                            cwd=ROOT, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    lags, gpu, stats, stop = [], [], [], threading.Event()
    lanes, clock = [], []  # (span end age, span start age) per correction; (wall - stream) per event
    try:
        for _ in range(180):  # wait for the server (the corrector compiles its encoder first, ~45 s)
            try:
                stream = urllib.request.urlopen(f"http://localhost:{args.port}/events", timeout=5)
                break
            except Exception:
                time.sleep(1)
        else:
            raise SystemExit("the live server did not start")
        threading.Thread(target=sample_gpu, args=(stop, gpu), daemon=True).start()
        t_end, first = None, None
        for raw in stream:
            line = raw.decode("utf-8").strip()
            if not line.startswith("data:"):
                continue
            ev = json.loads(line[5:])
            now = ev.get("now")
            if isinstance(now, (int, float)) and now > 0:
                if first is None:
                    first, t_end = now, now + args.seconds
                if now > t_end:
                    break
                clock.append(time.perf_counter() - now)
            if ev.get("type") == "stats":
                stats.append(ev)
            if ev.get("type") == "lane" and now:
                lanes.append((now - ev["to"], now - ev["from"]))
            if ev.get("type") == "note" and ev.get("kind") != "off" and "time" in ev and now:
                lags.append((now, now - ev["time"]))
    finally:
        stop.set()
        # uv -> python -> note worker: stop the whole tree (terminate() would leave them running)
        subprocess.run(["taskkill", "/T", "/F", "/PID", str(proc.pid)], capture_output=True)
    g = np.array(gpu)
    print(f"{args.audio.name}, notes {args.notes}, corrector {'on' if args.corrector else 'off'}, {args.seconds:.0f} s")
    print(f"  gpu        median {np.median(g):.0f}%   p90 {np.percentile(g, 90):.0f}%   max {g.max():.0f}%")
    print(f"  behind     {clock[-1] - min(clock[:20]):.2f} s at the end; chord+beat models "
          f"{np.median([s['band'] for s in stats]):.0%} of real time")
    busy = [s["notes"] for s in stats if s.get("notes") is not None]
    decode = [s["decode"] for s in stats if s.get("decode") is not None]
    if busy:
        print(f"  note model busy {np.median(busy):.0%} median, {max(busy):.0%} max (2 s reports); "
              f"longest decode {max(decode):.2f} s")
    corr = [s["corrector"] for s in stats if s.get("corrector") is not None]
    if corr:
        end, start = np.array([a for a, _ in lanes]), np.array([b for _, b in lanes])
        print(f"  corrector  busy {np.median(corr):.0%} median, {max(corr):.0%} max; {len(lanes) / args.seconds:.2f} steps/s; "
              f"a span reaches the page {np.median(end):.2f}-{np.median(start):.2f} s after its end-start "
              f"(p90 {np.percentile(end, 90):.2f}-{np.percentile(start, 90):.2f})")
    if not lags:
        return
    t = np.array([a for a, _ in lags]); lag = np.array([b for _, b in lags])
    late = lag[t > t[0] + 2 * (t[-1] - t[0]) / 3]
    print(f"  note lag   median {np.median(lag):.2f} s   p90 {np.percentile(lag, 90):.2f} s   last third median {np.median(late):.2f} s")
    print(f"  notes      {len(lag) / args.seconds:.1f} per second")


if __name__ == "__main__":
    main()
