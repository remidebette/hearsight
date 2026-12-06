"""Band mode's models under Linux (WSL), started from Windows, with the audio captured on Windows.

Why: under Linux PyTorch takes FlashAttention (SheetSage2's step 0.42 -> 0.36 s), and Windows' GPU scheduler makes a
Windows program wait for the GPU work WSL has queued: with SheetSage2 alone in WSL, band mode's own steps came ~0.1 s
later (models/sheetsage2/PLAN.md, "The corrector"). With every model in one OS they share the GPU as before.
WSL can't open Windows' audio devices, so the capture stays on Windows (`python -m hearsight.capture`, run from WSL
through its Windows interop) and streams to WSL through a pipe.

    launch("bandwork/venv/bin/python", ["models/band/live.py", ...])    # from Windows: run it in WSL
    stop_on_eof()                                                         # in WSL: Ctrl+C on Windows stops it
    with WindowsCapture(22050, device) as cap:                           # in WSL: as hearsight.capture.LoopbackCapture
        block = cap.read_all()

The environments live on WSL's own disk (~/bandwork, ~/ss2work: models/band/setup_wsl.sh), the repo is read
through /mnt/c.
"""

import json
import os
import queue
import re
import signal
import struct
import subprocess
import sys
import threading
from collections.abc import Iterable
from pathlib import Path
from types import SimpleNamespace
from typing import cast

import numpy as np
import numpy.typing as npt

ROOT = Path(__file__).resolve().parent.parent
# Linux folders only (WSL appends Windows' PATH, and a Windows nvcc there breaks SheetSage2's encoder compile)
LINUX_PATH = "/usr/local/bin:/usr/bin:/bin:/usr/lib/wsl/lib"
STOP_ENV = "HEARSIGHT_STOP_ON_EOF"  # set by launch(): stdin closing means Ctrl+C
NOT_SET_UP = 127  # command()'s exit code when the WSL environment isn't there


def to_wsl(path: str | os.PathLike[str]) -> str:
    """A Windows path as WSL sees it: C:\\Users\\x -> /mnt/c/Users/x; relative paths only get forward slashes."""
    path = str(path)
    if re.match(r"^[A-Za-z]:[\\/]", path):
        return "/mnt/" + path[0].lower() + path[2:].replace("\\", "/")
    return path.replace("\\", "/")


def command(python: str, argv: Iterable[str | os.PathLike[str]], distro: str = "",
            cwd: str | os.PathLike[str] | None = None, stop_on_eof: bool = False) -> list[str]:
    """The wsl.exe command running `python` (a path under the WSL home, e.g. "bandwork/venv/bin/python") with `argv`
    (Windows paths in it converted), in `cwd` (a Windows folder). `distro` "" is WSL's default. The models' files are
    in the WSL caches already, so no Hugging Face Hub checks. Without that interpreter it says how to set it up.
    `stop_on_eof`: the program's stdin closing is its Ctrl+C (launch(), stop_on_eof())."""
    script = (f'p="$HOME/{python}"; [ -x "$p" ] || {{ echo "WSL: $p not found: run bash models/band/setup_wsl.sh '
              f'inside WSL (README, optional setup)" >&2; exit {NOT_SET_UP}; }}; exec "$p" "$@"')
    return ["wsl.exe", *(["-d", distro] if distro else []), *(["--cd", str(cwd)] if cwd else []),
            "-e",  # no shell between wsl.exe and bash (it would re-split "$@")
            "env", "HF_HUB_OFFLINE=1", f"PATH={LINUX_PATH}", *([f"{STOP_ENV}=1"] if stop_on_eof else []),
            "bash", "-c", script, "python", *[to_wsl(a) for a in argv]]


def launch(python: str, argv: Iterable[str | os.PathLike[str]], distro: str = "",
           cwd: str | os.PathLike[str] | None = None) -> int:
    """From Windows: run `argv` in WSL (as command()) and return its exit code. Ctrl+C would reach wsl.exe, which
    ends the Linux program at once (no summary, no --dump): wsl.exe is kept out of the console's Ctrl+C, and a
    Ctrl+C here closes the program's stdin instead, which stop_on_eof() turns into its own Ctrl+C."""
    if sys.platform != "win32":  # also tells mypy on other systems that the rest is Windows'
        raise RuntimeError("WSL is started from Windows only")
    proc = subprocess.Popen(command(python, argv, distro, cwd, stop_on_eof=True), stdin=subprocess.PIPE,
                            creationflags=subprocess.CREATE_NEW_PROCESS_GROUP)
    assert proc.stdin is not None  # stdin=PIPE
    while True:
        try:
            return proc.wait(timeout=0.1)  # a wait without timeout can't be interrupted by Ctrl+C on Windows
        except subprocess.TimeoutExpired:
            pass
        except KeyboardInterrupt:
            if not proc.stdin.closed:
                proc.stdin.close()


def stop_on_eof() -> None:
    """In WSL, started by launch(): when stdin closes (Ctrl+C on Windows), this process gets a SIGINT, as a Ctrl+C
    typed in a Linux terminal. Does nothing otherwise."""
    if os.environ.get(STOP_ENV) != "1":
        return

    def watch() -> None:
        # until the Windows side closes it; os.read, not sys.stdin: a thread still blocked in the buffered reader
        # holds its lock, and the interpreter aborts on it at exit ("could not acquire lock ... at shutdown")
        while os.read(0, 4096):
            pass
        os.kill(os.getpid(), signal.SIGINT)

    threading.Thread(target=watch, daemon=True).start()


def windows_python() -> Path:
    """A Windows interpreter of this repo with soundcard (the root environment, else band mode's), seen from WSL."""
    for env in (ROOT / ".venv", ROOT / "models" / "band" / ".venv"):
        exe = env / "Scripts" / "python.exe"
        if exe.exists():
            return exe
    raise RuntimeError("No Windows environment to capture the audio: run `uv sync` in the repo on Windows first")


class WindowsCapture:
    """The PC's audio captured on Windows (hearsight.capture's stream: a JSON line, then blocks of float32 samples,
    each after its length as a uint32), read in WSL. Same use as LoopbackCapture; read_all raises EOFError once the
    capture has stopped (Ctrl+C on Windows)."""

    def __init__(self, sample_rate: int = 16000, device: str | None = None) -> None:
        self.proc = subprocess.Popen(
            [str(windows_python()), "-m", "hearsight.capture", "--rate", str(sample_rate),
             *(["--device", device] if device else [])],
            cwd=ROOT, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE)
        assert self.proc.stdout is not None  # stdout=PIPE
        first = json.loads(self.proc.stdout.readline() or '{"error": "the capture exited"}')
        if "error" in first:
            raise RuntimeError(f"Windows capture failed: {first['error']}")
        self.mic = SimpleNamespace(name=first["name"])
        self.queue: queue.Queue[npt.NDArray[np.float32] | None] = queue.Queue()  # None: the capture stopped
        threading.Thread(target=self._read, daemon=True).start()

    def _read(self) -> None:
        pipe = self.proc.stdout
        assert pipe is not None  # stdout=PIPE
        while True:
            head = pipe.read(4)
            if len(head) < 4:
                break
            n = struct.unpack("<I", head)[0]
            data = pipe.read(4 * n)
            if len(data) < 4 * n:
                break
            self.queue.put(np.frombuffer(data, "<f4").astype(np.float32))
        self.queue.put(None)

    def read_all(self, timeout: float = 1.0) -> npt.NDArray[np.float32]:
        """The next block and every block already waiting, joined (as LoopbackCapture.read_all)."""
        blocks = [self.queue.get(timeout=timeout)]
        while not self.queue.empty():
            blocks.append(self.queue.get_nowait())
        if any(b is None for b in blocks):
            raise EOFError("the Windows capture stopped")
        return np.concatenate(cast(list[npt.NDArray[np.float32]], blocks))  # no None: checked above

    def __enter__(self) -> "WindowsCapture":
        return self

    def __exit__(self, *exc: object) -> None:
        self.proc.terminate()
        try:
            self.proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            self.proc.kill()


def strip_option(argv: list[str], name: str, value: str) -> list[str]:
    """`argv` without the option `name` (nargs="?", parsed as `value`): "--name", "--name=X" or "--name X"."""
    out: list[str] = []
    skip = False
    for i, a in enumerate(argv):
        if skip:
            skip = False
        elif a == name:
            skip = bool(value) and i + 1 < len(argv) and argv[i + 1] == value
        elif not a.startswith(name + "="):
            out.append(a)
    return out
