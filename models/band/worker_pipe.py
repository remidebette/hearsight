"""The pipe between band mode and a model worker: both ends, written once.

A worker (notes_worker.py: YourMT3+; models/sheetsage2/live_worker.py: SheetSage2) is a process of its own, in
the environment its model needs. Its stdin receives frames of mono float32 audio at the model's rate, each a 4-byte
little-endian length (in samples) followed by the samples; a length of 0 ends the stream, 0xFFFFFFFF resets (new
song; the clock keeps going). Its stdout sends one JSON object per line: {"ready": true} once the model is loaded,
then the model's own messages, or {"error": "..."}.

Worker side: `read_frame` and `send`. Client side: `WorkerClient`, which starts the worker, waits for it, and hands
each message to `on_message` (its subclass: StreamingNotes in notes.py, Corrector in corrector.py, and the tests'
own collectors). What differs per model is a parameter: how close to now sync() waits, and how long sync() and
stop() wait.

Standard library and numpy only at the top: the SheetSage2 worker loads this file by path, in an environment
without soxr and without band mode's folder on its path (the client's two imports wait for the client).
"""

import json
import queue
import struct
import subprocess
import sys
import threading
import time

import numpy as np

RESET = 0xFFFFFFFF  # frame length that tells the worker to start over
BLOCK = 320  # samples per frame when a test feeds a whole file (20 ms at 16 kHz, as live)


def frame(samples):
    """One frame of audio: its length in samples, then the samples as little-endian float32."""
    return struct.pack("<I", len(samples)) + np.asarray(samples).astype("<f4").tobytes()


def send(obj):
    """Worker side: one message to the client."""
    sys.stdout.write(json.dumps(obj) + "\n")
    sys.stdout.flush()


def read_frame(stream):
    """Worker side: the next frame's samples, "reset", or None at the end of the stream."""
    head = stream.read(4)
    if len(head) < 4:
        return None
    n = struct.unpack("<I", head)[0]
    if n == 0:
        return None
    if n == RESET:
        return "reset"
    return np.frombuffer(stream.read(4 * n), dtype=np.float32)


class WorkerClient:
    """A worker run as a child process. `on_message` (the subclass's) is called on a thread of its own for each
    message after {"ready"}; errors are printed as "[tag] ...". Subclasses put what band mode reads into `outbox`,
    each with "ready" (the stream time it would reach a live display), and keep `due` (the stream time of the
    worker's next step) and `timing` (recent (compute s, wait s), for the page's load overlay) current.

    cmd           the worker's command line
    model, tag    names in the error raised when it fails to start, and in the errors it sends later
    sr            the worker's sample rate (push resamples to it)
    due           the stream time of its first step
    sync_margin   sync(now) waits for the steps due up to this long before `now`
    sync_timeout  ... at most this long
    stop_wait     stop() waits this long for the worker to exit, then kills it
    """

    def __init__(self, cmd, model, tag, sr, due, sync_margin, sync_timeout, stop_wait):
        from feeder import Feeder  # band mode's folder: on the path of the clients, not of the SheetSage2 worker

        self.tag, self.sr = tag, sr
        self.sync_margin, self.sync_timeout, self.stop_wait = sync_margin, sync_timeout, stop_wait
        self.proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
        self.outbox = queue.Queue()
        self.held = []  # messages taken from the worker but not ready yet (take(until))
        self.resampler = None
        self.timing = []
        self.due = due
        first = json.loads(self.proc.stdout.readline() or '{"error": "worker exited"}')
        if "error" in first:
            raise RuntimeError(f"{model} worker failed to start:\n{first['error']}")
        self.feeder = Feeder(self.proc.stdin)
        self.reader = threading.Thread(target=self._read, daemon=True)
        self.reader.start()

    def on_message(self, msg):
        """One message from the worker (not an error), on the reader's thread."""
        raise NotImplementedError

    def _read(self):
        for line in self.proc.stdout:
            msg = json.loads(line)
            if "error" in msg:
                print(f"[{self.tag}] {msg['error']}", file=sys.stderr, flush=True)
            else:
                self.on_message(msg)

    def push(self, block, sr):
        """Captured mono audio at `sr`, resampled to the worker's rate and piped to it; returns at once."""
        if self.resampler is None:
            import soxr  # band mode's environment only (see the module's docstring)

            self.resampler = soxr.ResampleStream(sr, self.sr, 1, dtype="float32")
        out = self.resampler.resample_chunk(np.asarray(block, np.float32))
        if len(out):
            self.feeder.write(frame(out))

    def take(self, until=None):
        """What the worker sent so far; with `until` (a stream time), only what is ready by then."""
        while True:
            try:
                self.held.append(self.outbox.get_nowait())
            except queue.Empty:
                break
        if until is None:
            out, self.held = self.held, []
        else:
            out = [m for m in self.held if m["ready"] <= until]
            self.held = [m for m in self.held if m["ready"] > until]
        return out

    def sync(self, now, timeout=None):
        """For a file fed faster than real time: wait until the worker has run every step due before stream time
        `now` (what they send then comes out of take(now) on time)."""
        timeout = self.sync_timeout if timeout is None else timeout
        start = time.perf_counter()
        while self.due <= now - self.sync_margin and self.proc.poll() is None and time.perf_counter() - start < timeout:
            time.sleep(0.001)

    def reset(self):
        """New song: the worker forgets its audio (and what it held of the song)."""
        self.feeder.write(struct.pack("<I", RESET))

    def stop(self):
        self.resampler = None  # release it before interpreter shutdown (nanobind reports it otherwise)
        try:
            self.feeder.write(struct.pack("<I", 0))
            self.feeder.close()
            self.proc.wait(timeout=self.stop_wait)
        except (OSError, subprocess.TimeoutExpired):
            self.proc.kill()

    def play(self, audio, tail_s=3.0):
        """For a test: `audio` (at the worker's rate) and `tail_s` of silence (the last notes come out), written in
        BLOCK-sample frames as fast as the worker reads them, then the end of the stream; returns once the worker
        has sent everything and exited. Instead of push(): the writes wait for the worker here."""
        data = np.concatenate([audio, np.zeros(round(self.sr * tail_s), np.float32)]).astype("<f4")
        for i in range(0, len(data), BLOCK):
            self.proc.stdin.write(frame(data[i:i + BLOCK]))
        self.proc.stdin.write(struct.pack("<I", 0))
        self.proc.stdin.close()
        self.reader.join()
        self.proc.wait()
