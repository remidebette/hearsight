"""Band mode notes: YourMT3+ on live windows, with instrument families.

The piano model reads drums, bass and voice as piano notes; YourMT3+ names the instrument of
each note, so a display can show only keyboards and bass. Measured on the rendered band songs
(scripts/band_notes_test.py): keys F1 87.2% against 64.7% for the piano model.

YourMT3+ runs in a worker process (models/band/notes_worker.py, same environment) fed through
a pipe (worker_pipe.py): every 0.25 s or more (paced by its decode time) it decodes the last 2.048 s window and
returns the notes that started between the previous range and 0.1 s before the newest audio.
One window costs ~0.13 s on the GPU with the decoder replayed as a CUDA graph (ymt3_graph.py).
`timing` has the last decode's time and the wait before the next.

    notes = StreamingNotes()           # starts the worker and waits for the model
    notes.push(block, sr)              # captured audio, any rate; returns at once
    for n in notes.take():             # dict(id, onset, offset, pitch, program, family), offset None
        ...                            # while open; or dict(id, close) when an open note ends

Each note also carries "ready": the stream time it would reach a live display (the end of the
window decoded + the decode's time). A file fed faster than real time uses sync(now) and
take(now) to get the notes exactly when they would have arrived live.
"""

import sys
from pathlib import Path

from worker_pipe import WorkerClient

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT))
from hearsight import gm  # noqa: E402

WORKER = Path(__file__).resolve().parent / "notes_worker.py"
SR = 16000


def family(program, is_drum):
    """Display family of a General MIDI program (gm.band_family; Model habit (YourMT3+): 100/101 are singing voice)."""
    if is_drum:
        return "drums"
    if program in (100, 101):
        return "voice"
    return gm.band_family(program)


class StreamingNotes(WorkerClient):
    def __init__(self, hop_s=0.25, lookahead_s=0.1, duty=0.7, compile=False, extra=()):
        """`compile`: the worker's decoder step compiled (Linux; ~25 s more the first start, notes_worker.py);
        `extra`: more of the worker's options (the tests')."""
        self.ready_at = 0.0  # stream time the last decode's notes reach a live display
        super().__init__([sys.executable, str(WORKER), "--hop", str(hop_s), "--lookahead", str(lookahead_s),
                          "--duty", str(duty), *(["--compile"] if compile else []), *extra],
                         model="YourMT3+", tag="notes", sr=SR, due=hop_s, sync_margin=0.1, sync_timeout=30.0,
                         stop_wait=5.0)

    def on_message(self, msg):
        if "decode" in msg:
            self.timing = (self.timing + [(msg["decode"], msg["wait"])])[-20:]
            self.ready_at = msg["at"] + msg["decode"]  # the window's notes follow this message
            self.due = msg["at"] + msg["wait"]
        elif "close" in msg:
            msg["ready"] = self.ready_at
            self.outbox.put(msg)  # {"id", "close"}: end of an open note
        elif not msg["is_drum"]:
            msg["family"] = family(msg["program"], msg["is_drum"])
            msg["ready"] = self.ready_at
            self.outbox.put(msg)
