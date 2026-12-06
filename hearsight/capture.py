"""Capture what the PC is playing (WASAPI loopback), as mono audio at the model's sample rate.

A background thread records blocks from the loopback of an output device, downmixes them
to mono, resamples them with a streaming resampler and puts them on a queue (LoopbackCapture is
SoundcardCapture here, and on a Mac, which has no loopback device, hearsight/mac_capture.TapCapture):

    with LoopbackCapture(sample_rate=16000) as cap:
        while True:
            block = cap.read()   # float32 mono array, ~block_s long

With `raw_path`, the device's own stream (48 kHz, all its channels) is also written to that WAV
file (16-bit) as it arrives, for later use at full quality (source separation works best at
44.1 kHz stereo); the file is closed when the capture stops.

A stream that goes deaf: once, after a 6 s pause in the music, a loopback stream kept giving exact
zeros for minutes while another reader in its own process heard the music (soundcard fills the time
WASAPI sends no packets with zeros, and no error came). So after REOPEN_AFTER_S of exact zeros the
recorder is closed and opened again, and again every REOPEN_AFTER_S while they last. During a real
silence this costs nothing: the time the reopen takes is filled with zeros, so the stream keeps
time with the clock. Each silence that needed a reopen is said on stderr (the terminal, also when
band mode runs in WSL), with whether the sound came back after it.

Run as a program, it streams the capture to stdout for models running where the device can't be opened (band mode
in WSL, hearsight/wsl.py): a JSON line {"name": device} (or {"error"}), then each block as its length (uint32) and
its float32 samples.
  python -m hearsight.capture --rate 22050 [--device NAME]
"""

import argparse
import json
import queue
import struct
import sys
import threading
import time
import warnings
from pathlib import Path
from typing import Any

import numpy as np
import numpy.typing as npt
import soundcard as sc
import soundfile as sf
import soxr

CAPTURE_RATE = 48000
REOPEN_AFTER_S = 3.0  # exact zeros for this long: the recorder is opened again (see above)


def find_loopback(name: str | None = None) -> Any:
    """Loopback 'microphone' of the default output device, or of the first one whose name contains `name`."""
    speaker = sc.default_speaker()
    if name:
        matches = [s for s in sc.all_speakers() if name.lower() in s.name.lower()]
        if not matches:
            raise ValueError(f"No output device matching {name!r}: {[s.name for s in sc.all_speakers()]}")
        speaker = matches[0]
    return sc.get_microphone(id=str(speaker.name), include_loopback=True)


class SoundcardCapture:
    def __init__(self, sample_rate: int = 16000, block_s: float = 0.02, device: str | None = None,
                 raw_path: str | Path | None = None) -> None:
        self.sample_rate = sample_rate
        self.block = int(block_s * CAPTURE_RATE)
        self.mic = find_loopback(device)
        self.raw_path = raw_path
        self.queue: queue.Queue[npt.NDArray[np.float32]] = queue.Queue()
        self._stop = threading.Event()
        self._thread = threading.Thread(target=self._run, daemon=True)
        self.started_at: float | None = None  # perf_counter() when recording started
        self.frames = 0  # frames of the device's stream passed on so far (its clock)
        self.reopens = 0  # times the recorder was opened again after exact zeros

    def _run(self) -> None:
        resampler = soxr.ResampleStream(CAPTURE_RATE, self.sample_rate, 1, dtype="float32")
        # WASAPI loopback sends nothing while the PC is silent; soundcard fills the gap and warns
        warnings.filterwarnings("ignore", message="data discontinuity")
        raw = None
        if self.raw_path:
            raw = sf.SoundFile(self.raw_path, "w", samplerate=CAPTURE_RATE, channels=self.mic.channels, subtype="PCM_16")

        def put(data: npt.NDArray[Any]) -> None:
            if raw is not None:
                raw.write(np.clip(data, -1, 1))
            self.frames += len(data)
            out = resampler.resample_chunk(data.mean(axis=1).astype(np.float32))
            if len(out):
                self.queue.put(out)

        zeros = 0  # frames of exact zeros in a row
        reopened_at: float | None = None  # stream seconds when this silence's first reopen came
        closed_at: float | None = None  # perf_counter() when the recorder was last closed for a reopen
        try:
            while not self._stop.is_set():
                with self.mic.recorder(samplerate=CAPTURE_RATE, channels=self.mic.channels, blocksize=self.block) as rec:
                    if self.started_at is None:
                        self.started_at = time.perf_counter()
                    elif closed_at is not None:  # the reopen's own time, as silence
                        put(np.zeros((int((time.perf_counter() - closed_at) * CAPTURE_RATE), self.mic.channels)))
                    while not self._stop.is_set():
                        data = rec.record(numframes=self.block)
                        put(data)
                        if data.any():
                            if reopened_at is not None:
                                print(f"capture: sound back at {self.frames / CAPTURE_RATE:.1f} s, "
                                      f"{self.frames / CAPTURE_RATE - reopened_at:.1f} s after the recorder was "
                                      f"reopened ({self.reopens} reopens so far)", file=sys.stderr, flush=True)
                                reopened_at = None
                            zeros = 0
                            continue
                        zeros += len(data)
                        if zeros >= REOPEN_AFTER_S * CAPTURE_RATE:
                            break
                if self._stop.is_set():
                    break
                closed_at = time.perf_counter()
                self.reopens += 1
                if reopened_at is None:
                    reopened_at = self.frames / CAPTURE_RATE
                    print(f"capture: {REOPEN_AFTER_S:.0f} s of exact zeros at {reopened_at:.1f} s, reopening the "
                          f"recorder (again every {REOPEN_AFTER_S:.0f} s while they last)", file=sys.stderr, flush=True)
                zeros = 0
        finally:
            if raw is not None:
                raw.close()

    def start(self) -> "SoundcardCapture":
        self._thread.start()
        while self.started_at is None:
            time.sleep(0.01)
        return self

    def stop(self) -> None:
        self._stop.set()
        self._thread.join(timeout=2)

    def read(self, timeout: float = 1.0) -> npt.NDArray[np.float32]:
        return self.queue.get(timeout=timeout)

    def read_all(self, timeout: float = 1.0) -> npt.NDArray[np.float32]:
        """The next block and every block already waiting, joined: what piled up while the caller
        was busy, to be caught up at once."""
        blocks = [self.queue.get(timeout=timeout)]
        while not self.queue.empty():
            blocks.append(self.queue.get_nowait())
        return np.concatenate(blocks)

    def __enter__(self) -> "SoundcardCapture":
        return self.start()

    def __exit__(self, *exc: object) -> None:
        self.stop()


if sys.platform == "darwin":  # no loopback device on a Mac: a Core Audio process tap, the same use
    from hearsight.mac_capture import TapCapture

    LoopbackCapture = TapCapture
else:
    LoopbackCapture = SoundcardCapture


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--rate", type=int, default=16000)
    ap.add_argument("--device")
    args = ap.parse_args()
    out = sys.stdout.buffer
    try:
        cap = LoopbackCapture(sample_rate=args.rate, device=args.device)
    except Exception as e:  # noqa: BLE001 (the reader shows it)
        out.write((json.dumps({"error": str(e)}) + "\n").encode())
        return
    try:
        with cap:
            out.write((json.dumps({"name": cap.mic.name}) + "\n").encode())
            out.flush()
            while True:
                block = cap.read(timeout=5)
                out.write(struct.pack("<I", len(block)) + block.astype("<f4").tobytes())
                out.flush()
    except (KeyboardInterrupt, OSError):  # Ctrl+C, or the reader has gone (a broken pipe)
        pass


if __name__ == "__main__":
    main()
