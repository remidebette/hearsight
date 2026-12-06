"""YourMT3+ note worker, run as its own process by models/band/notes.py.

A separate process because YourMT3+ and BTC both ship a top-level package called `utils`
(and YourMT3+ imports from it while decoding), which can't share one interpreter.

Protocol (worker_pipe.py): stdin receives frames of 16 kHz mono float32 audio, each a 4-byte little-endian
length (in samples) followed by the samples; a length of 0 ends the stream, 0xFFFFFFFF resets
(new song: silent window, no open notes; the clock keeps going). stdout sends one
JSON object per line: {"ready": true} once the model is loaded, then
  {"id", "onset", "offset", "pitch", "program", "is_drum"}   a new note (offset null: still open)
  {"id", "close": time}                                      the end of an open note
  {"decode": s, "wait": s, "at": s}                          a decode's time, the audio to wait for,
                                                             the stream time of the window's end
  {"error": "..."}

Every `hop` seconds of audio (0.25 s), the last 2.048 s window is decoded and the notes whose
onset lies between the end of the previous range and `lookahead` (0.1 s) before the newest audio are
sent. The decoder steps replay as a CUDA graph (ymt3_graph.py): ~0.13 s a window on an RTX 3080
Ti instead of ~0.4 s (up to 0.4 s in dense passages instead of 1-2 s). The next decode still
waits until the last one is at most `duty` (70%) of the time (up to 1.6 s, within the window):
the worker never falls behind, and the GPU stays free for the chord and beat models and for the
browser, whose frames otherwise wait for the GPU in dense passages. `--compile` (Linux) compiles the
step before it is recorded: ~0.11 s a window instead of ~0.155 s under WSL, notes scores unchanged (PLAN.md). (Every 0.25 s at up to 70%
instead of 0.5 s at 40%: notes ~0.14 s sooner, the page still at 120 fps without pauses, PLAN.md.)
A note still sounding at the window's end has no end in that window (the decoder closes it at
its onset): it is sent open. Each later window looks for it again (same pitch, onset within
0.1 s; Model habit (YourMT3+): the instrument is preferred but not required, as it often renames
a note between windows): found with an end, it closes there; found still open, it was heard to that window's
end; not found by `close_misses` windows in a row (2), or once its onset leaves the window, it
closes where it was last heard. Requiring the exact instrument and 60 ms, and waiting for the
onset to leave the window, kept ghost and renamed notes outlined up to ~2 s (stale outline time
on the rendered songs 13.7% → 10.3% of sounding-note time, PLAN.md).

Notes are corrected for the model's habits when sent (ymt3_habits.py, `--no-habits` for the raw
notes, "raw_pitch" when a note was moved); the windows go on matching the pitch as decoded.
Each window cuts a held note anew, and a later one may end it and start it again, or place its
onset in the newest audio, so a held chord comes out as repeated chords. `--held-again` (Model habit
(YourMT3+), measured, not kept: off by default) doesn't send a new note of an instrument that holds
its notes (organ, strings, winds, synths), of a pitch heard sounding up to 0.25 s before its onset,
when the energy at that pitch doesn't rise after it (ymt3_habits.held_again, received audio only):
about a seventh fewer re-struck notes, but about 1 point of recall lost for as much precision, F1
unchanged (PLAN.md). It is decided in the window that decodes it, so no note waits.
"""

import argparse
import importlib.util
import sys
import time
import traceback
from pathlib import Path

import numpy as np

from worker_pipe import read_frame, send

YOURMT3 = Path(__file__).resolve().parent.parent / "yourmt3"
SR = 16000


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--hop", type=float, default=0.25)
    ap.add_argument("--lookahead", type=float, default=0.1)
    ap.add_argument("--duty", type=float, default=0.7, help="largest share of time spent decoding")
    ap.add_argument("--no-graph", action="store_true", help="the original decoding loop (ymt3_graph.py off)")
    ap.add_argument("--compile", action="store_true",
                    help="the graph's decoder step compiled first (ymt3_graph.py; Linux, needs Triton)")
    ap.add_argument("--no-habits", dest="habits", action="store_false", help="the model's raw notes (ymt3_habits.py off)")
    ap.add_argument("--held-again", action="store_true",
                    help="don't send a held note decoded again as a new note (ymt3_habits.held_again; measured, not kept)")
    ap.add_argument("--close-misses", type=int, default=2,
                    help="close an open note once this many windows in a row don't find it (0: only at the window's edge)")
    args = ap.parse_args()
    try:
        spec = importlib.util.spec_from_file_location("yourmt3_run", YOURMT3 / "run.py")
        ymt3 = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(ymt3)
        model = ymt3.load()
    except Exception:
        send({"error": traceback.format_exc()})
        return
    seg = model.audio_cfg["input_frames"]
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import ymt3_habits
    from ymt3_graph import GraphDecoder
    if args.compile and importlib.util.find_spec("triton") is None:  # Windows: no Triton
        send({"error": "--compile needs Triton (Linux: band mode in WSL): the decoder step is not compiled"})
        args.compile = False
    graph = GraphDecoder(model, compile=args.compile) if not args.no_graph else None
    if graph is not None and args.compile:
        graph.decode(np.zeros(seg, np.float32))  # compile and record now, not on the first live window
    hop, look = round(args.hop * SR), round(args.lookahead * SR)
    wait = hop  # audio to receive before the next decode (paced by the last decode's time)
    audio = np.zeros(seg, np.float32)
    received = pending = 0
    committed = 0.0
    open_notes = {}  # id -> [onset, pitch, program, last heard (stream time), windows missed, is_drum]
    heard = {}  # pitch as decoded -> stream time a note of it (not a drum) was last heard sounding
    next_id = 0
    send({"ready": True})
    stdin = sys.stdin.buffer
    while True:
        block = read_frame(stdin)
        if block is None:
            return
        if isinstance(block, str):  # reset: new song
            audio = np.zeros(seg, np.float32)
            open_notes.clear()
            heard.clear()
            committed = received / SR
            pending = 0
            continue
        audio = np.concatenate([audio, block])[-seg:]
        received += len(block)
        pending += len(block)
        if pending < wait:
            continue
        pending = 0
        try:
            t0 = time.perf_counter()
            if graph is not None:
                try:
                    pred = [graph.decode(audio)]
                except Exception:  # can't record or replay the graph: the original decoder from now on
                    send({"error": "graph decoding off:\n" + traceback.format_exc()})
                    graph = None
            if graph is None:
                pred = ymt3.decode(model, [audio], None, 1)
            took = time.perf_counter() - t0
            wait = min(max(hop, round(took / args.duty * SR)), round(1.6 * SR))
            send({"decode": round(took, 3), "wait": round(wait / SR, 3), "at": received / SR})
            start = (received - seg) / SR
            lo, hi = max(committed, start + 0.1), (received - look) / SR
            committed = hi
            decoded = [(n.onset + start, n.offset + start, int(n.pitch), int(n.program), bool(n.is_drum))
                       for n in ymt3.to_notes(model, pred, [0.0])]  # decoded from 0, then shifted
            now = received / SR
            earlier = [d for d in decoded if d[0] < lo]  # notes that may have been sent open before
            for on, off, pitch, program, is_drum in decoded:
                ended = off - on >= 0.05  # a real end inside this window
                if lo <= on < hi:  # a new note
                    if not is_drum:
                        at = max(int((on - start) * SR), 0)
                        if args.habits and args.held_again and ymt3_habits.held_again(
                                on, heard.get(pitch), program, lambda: ymt3_habits.pitch_rise(audio, SR, at, pitch)):
                            heard[pitch] = max(heard[pitch], off if ended else now)  # the held note goes on
                            continue
                        heard[pitch] = max(heard.get(pitch, on), off if ended else now)
                    if not ended:
                        open_notes[next_id] = [on, pitch, program, now, 0, is_drum]
                    note = {"id": next_id, "onset": on, "offset": off if ended else None, "pitch": pitch,
                            "program": program, "is_drum": is_drum}
                    if args.habits and not is_drum and program in ymt3_habits.BASS_PROGRAMS:
                        note["pitch"] = ymt3_habits.bass_octave(audio[max(int((on - start) * SR), 0):], SR, pitch)
                        if note["pitch"] != pitch:
                            note["raw_pitch"] = pitch
                    send(note)
                    next_id += 1
            for nid, note in list(open_notes.items()):
                o, p, prog = note[:3]
                if o >= lo:  # sent by this window
                    continue
                seen = [d for d in earlier if d[2] == p and abs(d[0] - o) < 0.1]
                if seen:
                    best = min(seen, key=lambda d: (d[3] != prog, abs(d[0] - o)))
                    earlier.remove(best)
                    on, off = best[:2]
                    if off - on >= 0.05:  # its end, at last
                        if not note[5]:
                            heard[p] = max(heard.get(p, off), off)
                        send({"id": nid, "close": off})
                        del open_notes[nid]
                        continue
                    note[3:5] = [now, 0]  # still sounding
                    if not note[5]:
                        heard[p] = now
                else:
                    note[4] += 1
                if o < start + 0.1 or (args.close_misses and note[4] >= args.close_misses):
                    send({"id": nid, "close": note[3]})  # where it was last heard
                    del open_notes[nid]
        except Exception:
            send({"error": traceback.format_exc()})


if __name__ == "__main__":
    main()
