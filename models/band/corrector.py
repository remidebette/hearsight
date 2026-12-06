"""Band mode's chord corrector: SheetSage2 rewrites the chord lane a second or two behind the playhead.

BTC names the chord playing now; SheetSage2 names a moment better (on the recordings 7-8 points of root more than
band mode's shown chord) but only once it has heard 0.5-1 s after it (PLAN.md, "SheetSage2 live"). It runs in its
own environment and process (models/sheetsage2/live_worker.py), fed through a pipe like the notes worker (worker_pipe.py): every
~1 s it sends the chords up to 0.35 s before the newest audio, ~0.45 s of compute later (and keeps re-decoding the
last 8 s, so an early guess doesn't steer the next ones).

    corrector = Corrector()            # starts the worker and waits for the model (~45 s, its encoder compiled)
    corrector.push(block, sr)          # captured audio, any rate; returns at once
    for c in corrector.take():         # dict(from, to, first, chords=[[time, label]], key, ready)
        ...

Labels are Harte's ("A:min7", "C:maj/3"); `split` turns one into band mode's label and the bass's pitch class.
Each correction carries "ready": the stream time it would reach a live display (the step's newest audio + its compute
time). A file fed faster than real time uses sync(now) and take(now) to get them when they would have arrived live.
"""

import shutil
import sys
from pathlib import Path

from worker_pipe import WorkerClient

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT))
from hearsight import chordname  # noqa: E402

WORKER = ROOT / "models" / "sheetsage2" / "live_worker.py"
SR = 24000
QUALITIES = {"sus4(b7)": "7sus4"}  # SheetSage2's spellings band mode names otherwise


def split(label):
    """Harte label -> (band mode's label "C:maj7", bass pitch class or None); ("N", None) for no chord."""
    c = chordname.read_label(label)
    if c is None:
        return "N", None
    return f"{c.root_name}:{QUALITIES.get(c.quality, c.quality)}", c.bass_note


def python():
    """The SheetSage2 environment's interpreter (its dependencies conflict with band mode's). Under Linux (band mode
    in WSL, live.py --wsl) the one models/sheetsage2/setup_wsl.sh made, on WSL's own disk: there PyTorch takes
    FlashAttention for the encoder, a step 0.42 -> 0.36 s at the same accuracy, and beside band mode it keeps up at
    hop 0.5 (models/sheetsage2/PLAN.md, "The corrector")."""
    if sys.platform != "win32":
        wsl_env = Path.home() / "ss2work" / "venv" / "bin" / "python"
        if wsl_env.exists():
            return [str(wsl_env)]
    env = ROOT / "models" / "sheetsage2" / ".venv"
    for p in (env / "Scripts" / "python.exe", env / "bin" / "python"):
        if p.exists() and (p.suffix == ".exe") == (sys.platform == "win32"):
            return [str(p)]
    if not shutil.which("uv"):
        raise RuntimeError("SheetSage2 has no environment here: on Windows set it up as in the README; in WSL run "
                           "bash models/band/setup_wsl.sh")
    return ["uv", "run", "--project", str(ROOT / "models" / "sheetsage2"), "python"]


class Corrector(WorkerClient):
    def __init__(self, hop_s=1.0, look_s=0.35, duty=0.8, commit_s=8.0):
        super().__init__([*python(), str(WORKER), "--hop", str(hop_s), "--look", str(look_s), "--duty", str(duty),
                          "--commit", str(commit_s)],
                         model="SheetSage2", tag="corrector", sr=SR, due=hop_s, sync_margin=0.05, sync_timeout=60.0,
                         stop_wait=10.0)

    def on_message(self, msg):
        self.timing = (self.timing + [(msg["seconds"], msg["wait"])])[-20:]
        self.due = msg["at"] + msg["wait"]
        msg["ready"] = msg["at"] + msg["seconds"]
        self.outbox.put(msg)
