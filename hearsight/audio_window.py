"""The last few seconds of a live stream, stepped once per hop, catching up on late blocks.

A live model (keys mode's piano model, hearsight/live_piano.py; band mode's chord and beat models,
models/band/live.py) reads a window of the newest audio every `hop` samples. `slide(block)` slides the
block in and says when to step, and over how many hops: a block holding several hops (what piled up
while the caller was busy) is caught up in one step at its last hop, which commits all their frames
(the window covers them), so falling behind real time can't add up (one step a hop never caught up
once the steps got slower than the hop).

    class Model(AudioWindow):
        def push(self, block):
            for hops in self.slide(block):    # self.audio and self.received are as of this hop
                ... self._step(hops) ...

NumPy only: band mode's environment and keys mode's both import it.
"""

from collections.abc import Iterator

import numpy as np
import numpy.typing as npt


class AudioWindow:
    def __init__(self, size: int, hop: int) -> None:
        """`size` and `hop` in samples."""
        self.win, self.hop = size, hop
        self.restart()

    def restart(self) -> None:
        """A silent window, nothing pending, the clock back at 0."""
        self.audio: npt.NDArray[np.float32] = np.zeros(self.win, np.float32)  # the last `size` samples
        self.pending = 0  # samples received since the last step
        self.received = 0  # total samples received

    def slide(self, block: npt.NDArray[np.float32]) -> Iterator[int]:
        """Slide `block` (float32) into the window; at each step due, yields the number of hops it covers. The
        caller steps when it gets one: the window then ends at that hop."""
        hops = 0
        while len(block):
            take = min(len(block), self.hop - self.pending)
            self.audio = np.concatenate([self.audio[take:], block[:take]])
            self.pending += take
            self.received += take
            block = block[take:]
            if self.pending == self.hop:
                self.pending = 0
                hops += 1
                if len(block) < self.hop:  # no later hop boundary in this block: step here
                    yield hops
                    hops = 0
