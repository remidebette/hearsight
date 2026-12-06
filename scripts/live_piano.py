"""Live chords, tempo, loop and key in the terminal, from whatever the PC is playing.

Usage:
  uv run scripts/live_piano.py [--web] [--notes] [--tempo BPM] [--device NAME] [--seconds N] [--play FILE] [--log data/songs/SONG/capture.json]
  uv run scripts/live_piano.py --file FILE [--web] [--log X.json]   (analyse a file without playing it; with
      --web, at real speed; --log keeps the notes found, as scripts/midi_eval.py scores them)
  uv run scripts/live_piano.py --record-only --log data/songs/SONG/capture.json [--seconds N] [--play FILE]
      (the audio only: no model, no GPU; then --file data/songs/SONG/capture.wav --log data/songs/SONG/capture.json)

One line per chord change, with its place in the loop (loop number · beat/loop length), the
tempo and the chord's degree in the key (ii7, V7, ♭VII); --notes also prints every detected note. A summary at the end gives the loop
and its shape (hearsight/loop_shape.py), the notes heard and the closest mode. --web also serves the live page (hearsight/webui) at
http://localhost:8765: chord, beats, notes, key and the Exquis layout.

--play FILE plays an audio file through the output device as a self-test (you will hear it).
--log saves the captured audio (same name, .wav, 16 kHz mono as the models use it), the device's
own stream at full quality (<name>_full.wav, 48 kHz stereo) and every event with its timings, for
scripts/live_eval.py and the real-song tests (data/songs/<song>/capture.json).

--record-only saves the two WAV files and nothing else, for a capture while the GPU is busy with other work: keys
mode would fall behind and catch up in larger steps, so its logged notes and timings wouldn't be the usual ones. The
notes then come from --file on the recording (the same 20 ms blocks on the file's clock, as live on an idle machine);
that capture.json has no wall-clock timings, so scripts/live_eval.py can't use it.
"""

import argparse
import json
import os
import queue
import sys
import threading
import time
from pathlib import Path

# The Intel Fortran runtime under SciPy/MKL aborts on Ctrl+C with "forrtl: error (200)" after our
# own handler has saved everything; it must be told before it loads not to install its handler
os.environ.setdefault("FOR_DISABLE_CONSOLE_CTRL_HANDLER", "1")

import librosa
import numpy as np
import soundcard as sc
import soundfile as sf

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from hearsight.analysis import Analyzer  # noqa: E402
from hearsight.capture import LoopbackCapture  # noqa: E402
from hearsight.live_piano import LivePianoTranscriber  # noqa: E402
from hearsight.offchord import OffChordNotes  # noqa: E402
from hearsight import theory  # noqa: E402
from hearsight.piano_engine import SAMPLE_RATE  # noqa: E402
from hearsight.webui.events import beat_event, chord_event, key_event  # noqa: E402
from hearsight.webui.server import LiveServer  # noqa: E402

CHECKPOINT = ROOT / "data" / "note_F1=0.9677_pedal_F1=0.9186.pth"


def play(path, device, seconds, started):
    info = sf.info(path)
    audio, sr = sf.read(path, dtype="float32", frames=int(seconds * info.samplerate) if seconds else -1)
    speaker = sc.default_speaker() if not device else [s for s in sc.all_speakers() if device.lower() in s.name.lower()][0]
    started.append(time.perf_counter())
    speaker.play(audio, samplerate=sr)


class Display:
    """One line per chord change (optionally per batch of new notes)."""

    def __init__(self, show_notes=False, provisional=True, web=None, tempo=None):
        self.provisional = provisional
        self.show_notes = show_notes
        self.open_line = False  # last chord line not ended yet: a refinement rewrites it
        self.web = web  # LiveServer, or None
        self.last_tick = -1.0
        self.fixed = 60 / tempo if tempo else None  # seconds per beat set on the page (typed or tapped) or by --tempo, kept across new songs
        self.reset()

    def reset(self):
        """New song: fresh beats, loop, chords and key."""
        self.analyzer = Analyzer(provisional=self.provisional)
        self.analyzer.beats.fixed = self.fixed
        self.beats_sent = 0
        self.offchord = OffChordNotes()  # notes off the shown chord, for the page's widget

    def header(self):
        print(f"{'time':>8}  {'loop · beat':<12} {'tempo':>8}   {'chord':<12} {'degree':<8} key", flush=True)

    def check_reset(self, engine):
        """Reset button on the page: start over for a new song (the note clock keeps going). Also
        the tempo set on the page: the beat tracker then only finds where the beats fall."""
        request = self.web.take_tempo() if self.web else None
        if request:
            self.fixed = 60 / request[0] if request[0] else None
            self.analyzer.beats.fixed = self.fixed
            self._end_line()
            print(f"--- tempo {'set to ' + format(request[0], '.0f') + ' bpm' if request[0] else 'automatic'} ---", flush=True)
        if self.web and self.web.take_reset():
            engine.audio[:] = 0  # the model window forgets the previous song
            self.reset()
            self._end_line()
            print("\n--- reset ---\n", flush=True)
            self.web.publish_reset(engine.committed_time)

    def update(self, events, now):
        a = self.analyzer
        changes = a.update(events, now)
        names = a.key.names
        ons = sorted((e for e in events if e.kind == "on"), key=lambda e: e.pitch)
        if self.show_notes and ons:
            notes = " ".join(f"{names[e.pitch % 12]}{e.pitch // 12 - 1}" for e in ons)
            self._end_line()
            print(f"{ons[0].time:7.2f}s  {'':<12} {'':>8}     · {notes}", flush=True)
        for c in changes:
            where = f"{c.position[0] + 1:>3} · {c.position[1] + 1}/{c.loop_length}" if c.position else ""
            tempo = f"{c.bpm:.0f} bpm" if c.bpm else ""
            key = a.key.tonality() or "…"
            mark = "▷" if c.provisional else "▶"  # ▷: guess from the beat so far, rewritten when the beat ends
            degree = (theory.numeral(c.chord.root, c.chord.quality, int(a.key.choice[0]), a.key.scale)
                      if a.key.key and c.chord and c.chord.quality != " (bass)" else "")  # ii7, V7, ♭VII in the key
            line = f"{c.time:7.2f}s  {where:<12} {tempo:>8} {mark} {a.chord_name(c.chord):<12} {degree:<8} {key:<10}"
            if c.refines and self.open_line:
                print("\r" + line, end="", flush=True)  # complete the chord on the same line
            else:
                self._end_line()
                print(line, end="", flush=True)
                self.open_line = True
        if self.web:
            self._publish(events, changes, now)

    def _publish(self, events, changes, now):
        a, web, off = self.analyzer, self.web, self.offchord
        for e in events:
            web.publish({"type": "note", "now": now, "kind": e.kind, "pitch": e.pitch, "velocity": e.velocity, "time": e.time})
            if e.kind == "on":
                off.note_on(e.pitch, e.pitch, e.time)
            else:
                off.note_off(e.pitch, e.time)
        off.set_key(int(a.key.choice[0]) if a.key.key else None, a.key.scale, a.key.names)
        for c in changes:
            where = f"loop {c.position[0] + 1} · {c.position[1] + 1}/{c.loop_length}" if c.position else ""
            ch = c.chord
            web.publish(chord_event(a.chord_name(ch), ch.root if ch else None, ch.pitch_classes if ch else [],
                                    now, c.time, c.provisional, c.refines, where))
            off.set_chord(a.chord_name(ch), ch.root if ch else None, ch.quality if ch else None,
                          ch.pitch_classes if ch else [], c.time, c.refines)
        harmony = off.event(now)
        if harmony:
            web.publish(harmony)
        if a.loop.total_beats > self.beats_sent:  # one or more beats were decided
            self.beats_sent = a.loop.total_beats
            index = a.loop.total_beats - 1
            pos = a.display_position(index)
            began = a.timeline[-1][1] if a.timeline and a.timeline[-1][0] == index else None  # (index, start, chord)
            if pos:
                web.publish(beat_event(now, pos[1] + 1, a.loop_length, a.bar_length(),
                                       f"loop {pos[0] + 1} · beat {pos[1] + 1} of {a.loop_length}", time=began))
            else:  # no bars yet: beat lines only
                web.publish(beat_event(now, index % 4 + 1, 4, None, "finding the loop…", time=began))
            web.publish({"type": "tempo", "now": now, "bpm": a.beats.bpm if a.steady else None, "set": bool(a.beats.fixed)})
            web.publish(key_event(a.key, now))
            loop = a.loop_summary()
            web.publish({"type": "loop", "now": now,
                         "text": f"{a.loop_length} beats: " + " | ".join(f"{n} ×{k}" for n, k in loop) if loop else "",
                         "shape": a.loop_shape()})  # its shape, as band mode sends it
        if now - self.last_tick >= 0.1:
            self.last_tick = now
            web.publish({"type": "tick", "now": now})

    def _end_line(self):
        if self.open_line:
            print(flush=True)
            self.open_line = False

    def summary(self):
        a = self.analyzer
        self._end_line()
        print()
        if a.tempo():
            print(f"Tempo: {a.tempo():.0f} bpm")
        loop = a.loop_summary()
        if loop:
            bar = a.bar_length()
            meter = f"bars of {bar}" if bar != a.loop_length else "one bar"
            print(f"Loop: {a.loop_length} beats ({meter}):  " + "  |  ".join(f"{n} ×{c}" for n, c in loop))
            if shape := a.loop_shape():
                print(f"Shape: {shape}")
        if a.key.key:
            print(f"Key: {a.key.tonality()}" + (f" (changed {a.key.changes}×)" if a.key.changes else ""))
            print(f"Scale shown: {a.key.scale_text()}")
        heard = a.key.notes_heard()
        if heard:
            print("Notes heard: " + "  ".join(f"{n} {s:.0%}" for n, s in heard))


def record_only(args):
    """The capture without keys mode: capture.wav and capture_full.wav as --log saves them, no capture.json."""
    wav, full = args.log.with_suffix(".wav"), args.log.with_name(args.log.stem + "_full.wav")
    full.parent.mkdir(parents=True, exist_ok=True)
    captured, received, play_started = [], 0, []
    try:
        with LoopbackCapture(sample_rate=SAMPLE_RATE, device=args.device, raw_path=full) as cap:
            print(f"Recording: {cap.mic.name}  (Ctrl+C to stop)", flush=True)
            if args.play:
                threading.Thread(target=play, args=(args.play, args.device, args.seconds, play_started), daemon=True).start()
            while not args.seconds or received < args.seconds * SAMPLE_RATE:
                try:
                    block = cap.read_all()
                except queue.Empty:  # the loopback sends nothing while the PC is silent
                    continue
                captured.append(block)
                if (received + len(block)) // (10 * SAMPLE_RATE) > received // (10 * SAMPLE_RATE):
                    print(f"  {(received + len(block)) / SAMPLE_RATE:.0f} s", flush=True)
                received += len(block)
    except KeyboardInterrupt:
        pass
    audio = np.concatenate(captured) if captured else np.zeros(0, np.float32)
    sf.write(wav, audio, SAMPLE_RATE)
    print(f"\nSaved {len(audio) / SAMPLE_RATE:.1f} s of audio to {wav} (full quality: {full.name}). The notes, once the "
          f"GPU is free:\n  uv run scripts/live_piano.py --file {wav.as_posix()} --log {args.log.as_posix()}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--device")
    ap.add_argument("--seconds", type=float, default=0, help="stop after N seconds (0 = until Ctrl+C)")
    ap.add_argument("--play")
    ap.add_argument("--file", help="analyse this audio file instead of the PC's output")
    ap.add_argument("--notes", action="store_true", help="also print every detected note")
    ap.add_argument("--no-provisional", action="store_true", help="show chords only when their beat is over")
    ap.add_argument("--lookahead", type=float, default=0.1, help="seconds of audio after a note before it is decided")
    ap.add_argument("--hop", type=float, default=0.1, help="seconds between model steps")
    ap.add_argument("--fast", action="store_true",
                    help="lookahead and hop 0.05 s: notes ~0.1 s sooner, chords less exact (see PLAN.md)")
    ap.add_argument("--log", type=Path)
    ap.add_argument("--tempo", type=float, help="the song's tempo in bpm, if known: only the beats' phase is found (also set on the page)")
    ap.add_argument("--web", action="store_true", help="serve the live page at http://localhost:PORT")
    ap.add_argument("--port", type=int, default=8765)
    ap.add_argument("--record-only", action="store_true", help="save the audio only (needs --log): no model, no GPU")
    args = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")  # ♭ ♯ ▶ also when redirected to a file
    if args.record_only:
        if not args.log or args.file or args.web:
            ap.error("--record-only needs --log, and takes neither --file nor --web")
        return record_only(args)

    print("Loading model...", flush=True)
    if args.fast:
        args.lookahead = args.hop = 0.05
    engine = LivePianoTranscriber(CHECKPOINT, lookahead_s=args.lookahead, hop_s=args.hop)
    web = LiveServer(args.port).start() if args.web else None
    if web:
        print(f"Live page: {web.url}", flush=True)
    display = Display(show_notes=args.notes, provisional=not args.no_provisional, web=web, tempo=args.tempo)

    if args.file:
        if web:
            web.publish({"type": "hello", "now": 0.0, "mode": "keys", "source": Path(args.file).name})
        display.header()
        audio, _ = librosa.load(args.file, sr=SAMPLE_RATE, mono=True, duration=args.seconds or None)
        audio = np.concatenate([audio, np.zeros(SAMPLE_RATE, np.float32)])  # flush the last notes
        start = time.perf_counter()
        log = []
        for i in range(0, len(audio), 320):
            if web:  # at real speed, so the page can be followed
                time.sleep(max(0.0, i / SAMPLE_RATE - (time.perf_counter() - start)))
                display.check_reset(engine)
            events = engine.push(audio[i:i + 320])
            log += [e.__dict__ for e in events]
            display.update(events, engine.committed_time)
        display.summary()
        if args.log:  # the notes as keys mode found them live, on the file's own clock
            args.log.parent.mkdir(parents=True, exist_ok=True)
            args.log.write_text(json.dumps({"file": args.file, "events": log}, default=float))
        return

    log, captured, play_started = [], [], []
    full = args.log.with_name(args.log.stem + "_full.wav") if args.log else None
    if full:
        full.parent.mkdir(parents=True, exist_ok=True)
    try:
        with LoopbackCapture(sample_rate=SAMPLE_RATE, device=args.device, raw_path=full) as cap:
            print(f"Listening to: {cap.mic.name}  (Ctrl+C to stop)\n", flush=True)
            if web:
                web.publish({"type": "hello", "now": 0.0, "mode": "keys", "source": cap.mic.name})
            display.header()
            if args.play:
                threading.Thread(target=play, args=(args.play, args.device, args.seconds, play_started), daemon=True).start()
            while not args.seconds or engine.received < args.seconds * SAMPLE_RATE:
                block = cap.read_all()  # what piled up while busy is caught up in one model run
                if web and web.replaying:  # the page's replay, not the music
                    block = np.zeros_like(block)
                display.check_reset(engine)
                if args.log:
                    captured.append(block)
                t0 = time.perf_counter()
                events = engine.push(block)
                compute_ms = (time.perf_counter() - t0) * 1000
                display.update(events, engine.committed_time)
                if args.log:
                    log += [{**e.__dict__, "wall": time.perf_counter(), "compute_ms": compute_ms} for e in events]
    except KeyboardInterrupt:
        pass
    display.summary()

    if args.log:
        args.log.parent.mkdir(parents=True, exist_ok=True)
        sf.write(args.log.with_suffix(".wav"), np.concatenate(captured), SAMPLE_RATE)
        args.log.write_text(json.dumps({
            "capture_started": cap.started_at, "play_started": play_started[0] if play_started else None,
            "play_file": args.play, "events": log}, default=float))
        print(f"\nSaved {len(log)} events and the captured audio to {args.log} (full quality: {full.name})")


if __name__ == "__main__":
    main()
