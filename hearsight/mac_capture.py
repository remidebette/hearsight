"""Capture what the Mac is playing, as mono audio at the model's sample rate: the macOS side of hearsight/capture.py.

macOS has no loopback device. A small Swift program (hearsight/mac_tap.swift) records every process's output, mixed
to stereo, through a Core Audio process tap (macOS 14.2+) and streams it here; this module downmixes, resamples and
queues it as capture.SoundcardCapture does, with the same use (on a Mac, capture.LoopbackCapture is TapCapture):

    with LoopbackCapture(sample_rate=16000) as cap:
        while True:
            block = cap.read()   # float32 mono array, ~block_s long

With `raw_path`, the tap's own stream (stereo, at its rate when it started) is also written to that WAV file (16-bit).

Each buffer comes with the rate it was made at: the output device's own (MacBook Pro speakers: 44.1 kHz), which an
app can change while the capture runs. The resampler follows it; the raw file keeps its first rate, later buffers
resampled to it.

The program is built on first use with swiftc (Xcode's command line tools) into out/mac_tap, with its Info.plist
(mac_tap.plist) embedded; it is built again when its source or Info.plist changes. It is signed with an Apple
Development certificate when the keychain has one (signing_identity), else ad hoc.

Permission: the first run shows a macOS prompt for "mac_tap" (system audio recording). Refused, the tap sends no
buffer at all, so start() raises when none comes within `first_s` seconds. macOS keeps the access for the program's
designated requirement: with a certificate, its identifier and that certificate, so a new build keeps it; ad hoc,
the build itself, so each new build asks again. The tap records the whole Mac: there is no output device to choose.
"""

import json
import os
import queue
import re
import struct
import subprocess
import threading
import time
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import numpy.typing as npt
import soundfile as sf
import soxr

ROOT = Path(__file__).resolve().parent.parent
SOURCE = Path(__file__).with_name("mac_tap.swift")
PLIST = Path(__file__).with_name("mac_tap.plist")
PROGRAM = ROOT / "out" / "mac_tap"
IDENTIFIER = "dev.transcriptor.mac-tap"  # its CFBundleIdentifier, also its code signature's identifier

NO_AUDIO = ('no audio from mac_tap within {s:.0f} s. macOS asks once whether "mac_tap" can record the system audio: '
            'allow it in that prompt, or in System Settings > Privacy & Security (system audio recording). '
            'A new build signed ad hoc asks again.')


def signing_identity() -> str:
    """What mac_tap is signed with: $TRANSCRIPTOR_SIGN_IDENTITY if set, else the keychain's first valid Apple
    Development certificate (its SHA-1), else "-" (ad hoc)."""
    if chosen := os.environ.get("TRANSCRIPTOR_SIGN_IDENTITY"):
        return chosen
    found = subprocess.run(["security", "find-identity", "-v", "-p", "codesigning"], capture_output=True, text=True)
    for line in found.stdout.splitlines():
        if m := re.search(r'\)\s+([0-9A-F]{40})\s+"Apple Development:', line):
            return str(m.group(1))
    return "-"


def _ad_hoc(program: Path) -> bool:
    shown = subprocess.run(["codesign", "-dv", str(program)], capture_output=True, text=True)
    return "Signature=adhoc" in shown.stderr


def build() -> Path:
    """out/mac_tap, built when it is missing or older than its source or Info.plist, and signed again when it is
    signed ad hoc while a certificate is there. If signing with the certificate fails, it stays ad hoc."""
    identity = signing_identity()
    stale = not PROGRAM.exists() or PROGRAM.stat().st_mtime < max(SOURCE.stat().st_mtime, PLIST.stat().st_mtime)
    if stale:
        PROGRAM.parent.mkdir(exist_ok=True)
        subprocess.run(["swiftc", "-O", str(SOURCE), "-o", str(PROGRAM), "-Xlinker", "-sectcreate", "-Xlinker", "__TEXT",
                        "-Xlinker", "__info_plist", "-Xlinker", str(PLIST)], check=True)
    if stale or (identity != "-" and _ad_hoc(PROGRAM)):
        signed = subprocess.run(["codesign", "--force", "-s", identity, "-i", IDENTIFIER, str(PROGRAM)], capture_output=True)
        if signed.returncode != 0 and identity != "-":
            subprocess.run(["codesign", "--force", "-s", "-", "-i", IDENTIFIER, str(PROGRAM)], check=True, capture_output=True)
        elif signed.returncode != 0:
            raise RuntimeError(f"codesign failed: {signed.stderr.decode(errors='replace').strip()}")
    return PROGRAM


@dataclass
class TapSource:
    name: str  # "system audio (<the default output device>)"
    channels: int
    rate: int


class TapCapture:
    def __init__(self, sample_rate: int = 16000, block_s: float = 0.02, device: str | None = None,
                 raw_path: str | Path | None = None, first_s: float = 5.0) -> None:
        if device:
            raise ValueError("on a Mac the capture records everything the Mac plays: there is no output device to choose")
        self.sample_rate, self.block_s, self.raw_path, self.first_s = sample_rate, block_s, raw_path, first_s
        self.queue: queue.Queue[npt.NDArray[np.float32]] = queue.Queue()
        self._source: TapSource | None = None
        self.started_at: float | None = None  # perf_counter() when the first buffer arrived
        self._proc: subprocess.Popen[bytes] | None = None
        self._first = threading.Event()
        self._thread = threading.Thread(target=self._run, daemon=True)

    @property
    def mic(self) -> TapSource:
        """What the tap records, as capture.SoundcardCapture's device (known once started)."""
        assert self._source is not None, "start the capture first"
        return self._source

    def _run(self) -> None:
        assert self._proc is not None and self._proc.stdout is not None  # set by start()
        stream, channels, first_rate = self._proc.stdout, self.mic.channels, self.mic.rate
        rate = first_rate
        resampler = soxr.ResampleStream(rate, self.sample_rate, 1, dtype="float32")
        raw = raw_resampler = None
        if self.raw_path:
            raw = sf.SoundFile(self.raw_path, "w", samplerate=first_rate, channels=channels, subtype="PCM_16")
        pending: list[npt.NDArray[np.float32]] = []  # the tap's buffers are shorter: gathered to ~block_s
        try:
            while len(head := stream.read(8)) == 8:
                frames, block_rate = struct.unpack("<II", head)
                body = stream.read(4 * frames * channels)
                if len(body) < 4 * frames * channels:
                    break  # the program stopped mid-buffer
                data = np.frombuffer(body, "<f4").reshape(frames, channels)
                if self.started_at is None:
                    self.started_at = time.perf_counter()
                    self._first.set()
                if block_rate != rate:  # the output device's rate changed: what is gathered goes out at the old one
                    if pending:
                        self._put(resampler.resample_chunk(np.concatenate(pending), last=True))
                        pending = []
                    rate = block_rate
                    resampler = soxr.ResampleStream(rate, self.sample_rate, 1, dtype="float32")
                    raw_resampler = None if rate == first_rate else soxr.ResampleStream(rate, first_rate, channels,
                                                                                         dtype="float32")
                if raw is not None:
                    raw.write(np.clip(data if raw_resampler is None else raw_resampler.resample_chunk(data), -1, 1))
                pending.append(data.mean(axis=1, dtype=np.float32))
                if sum(map(len, pending)) >= round(self.block_s * rate):
                    self._put(resampler.resample_chunk(np.concatenate(pending)))
                    pending = []
        finally:
            if raw is not None:
                raw.close()

    def _put(self, out: npt.NDArray[np.float32]) -> None:
        if len(out):
            self.queue.put(out)

    def start(self) -> "TapCapture":
        self._proc = subprocess.Popen([str(build())], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
        assert self._proc.stdout is not None  # stdout=PIPE
        line = self._proc.stdout.readline()
        header = json.loads(line) if line else {"error": "mac_tap stopped before its first line"}
        if "error" in header:
            self.stop()
            raise RuntimeError(f"mac_tap: {header['error']}")
        self._source = TapSource(str(header["name"]), int(header["channels"]), int(header["rate"]))
        self._thread.start()
        if not self._first.wait(self.first_s):
            self.stop()
            raise RuntimeError(NO_AUDIO.format(s=self.first_s))
        return self

    def stop(self) -> None:
        if self._proc is not None and self._proc.poll() is None:
            self._proc.terminate()  # mac_tap removes its tap and aggregate device on SIGTERM
            try:
                self._proc.wait(timeout=2)
            except subprocess.TimeoutExpired:
                self._proc.kill()
        if self._thread.is_alive():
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

    def __enter__(self) -> "TapCapture":
        return self.start()

    def __exit__(self, *exc: object) -> None:
        self.stop()
