"""Writes to a worker's stdin from a thread of its own, so band mode never waits on a worker.

A worker (notes_worker.py, models/sheetsage2/live_worker.py) reads its audio only between steps, and a pipe holds
little, so a write waited for the step to end: measured at real speed, up to 0.39 s for the notes worker and 0.54 s
for the corrector alone (0.92 s with both), 16-25 s of each minute of music. Band mode's own chords and beats waited
with it. Here the writes queue and a thread sends them in order.
"""

import queue
import threading


class Feeder:
    def __init__(self, stream):
        self.stream = stream
        self.queue = queue.Queue()
        self.thread = threading.Thread(target=self._run, daemon=True)
        self.thread.start()

    def _run(self):
        while (data := self.queue.get()) is not None:
            try:
                self.stream.write(data)
                self.stream.flush()
            except OSError:  # the worker has exited
                return

    def write(self, data):
        """Queue bytes for the worker; returns at once."""
        self.queue.put(data)

    def close(self, timeout=10.0):
        """Send what is queued, then close the stream."""
        self.queue.put(None)
        self.thread.join(timeout)
        try:
            self.stream.close()
        except OSError:
            pass
