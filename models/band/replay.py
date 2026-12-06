"""Band mode's display replayed on the CPU from the models' saved outputs (live.py --steps).

What the screen shows (the chord decided each beat, the ▷ guesses, bars, key, loop) depends on the models only
through what they gave at each step: the beat tracker's new beats and BTC's committed frames. live.py --steps
saves those, block by block, with each block's stream time and loudest sample (for the silence rule). This feeds
them back to the same Display at the same stream times, in the order live.py's loop does, so a change to the
display's rules can be measured in seconds instead of a GPU run (~1 min a song). Only what had been received is
used, as live. Not replayed: the notes (--notes, extensions) and the corrector, and the page.

The replay of an unchanged display gives back live.py's dump field for field (--check compares).

Beside each steps file, <song>.probs.npz holds the models' scores as the steps wrote them (BTC's label
probabilities, Beat This!'s beat and downbeat logits; live.save_probs says what each array is): load_probs reads it.
The display uses them by default (live.py's vote, minor chords and bars): each block's writes are fed before its
beats (SavedBand.receive), each BTC frame's 8 likeliest labels at its latest write and each downbeat logit, so a
rule only reads what had been received. With --no-probs (the earlier display) they are not read.

Run in the band-model environment, from the project root:
  uv run --project models/band models/band/replay.py STEPS... --out DIR [display options of live.py] [--check DIR]
STEPS are live.py --steps files (<song>.steps.json) with their <song>.probs.npz (not needed with --no-probs);
each dump is written to DIR/<song>.json.
"""

import argparse
import contextlib
import io
import json
import os
import sys
from pathlib import Path
from types import SimpleNamespace
from typing import Any, cast

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from live import QUIET_S, SILENCE, SR, StreamingBand, display_options, probs_path, set_display  # noqa: E402


class SavedBand(StreamingBand):
    """The models' side of band mode, read back: BTC's frames as saved, no models loaded."""

    def __init__(self, fps: float, labels: list[str], probs: dict[str, np.ndarray] | None = None) -> None:
        # no super(): it loads the models
        self.chords = SimpleNamespace(fps=fps, labels=labels)
        self.labels, self.probs, self.down_logits = {}, {}, {}
        self.steps = 0
        self.saved = probs  # load_probs, or None
        self.frame_write = self.beat_write = 0  # the next write of each not received yet

    def receive(self, block: int) -> None:
        """The models' scores the steps wrote up to block `block` (live.py's step in that block): each BTC frame's
        likeliest labels and probabilities, each Beat This! downbeat logit, the later write of a frame replacing
        the earlier as live."""
        z = self.saved
        if z is None:
            return
        while self.frame_write < len(z["frame_block"]) and z["frame_block"][self.frame_write] <= block:
            k = self.frame_write
            self.probs[int(z["frame"][k])] = (z["top_label"][k].astype(np.intp), z["top_prob"][k].astype(np.float32))
            self.frame_write += 1
        while self.beat_write < len(z["beat_block"]) and z["beat_block"][self.beat_write] <= block:
            k = self.beat_write
            self.down_logits[int(z["beat_frame"][k])] = float(z["down_logit"][k])
            self.beat_write += 1


def load_probs(steps_file: Path) -> dict[str, np.ndarray]:
    """The scores saved beside a steps file (<song>.probs.npz), array by array (live.save_probs)."""
    with np.load(probs_path(steps_file)) as z:
        return {k: z[k] for k in z.files}


def replay(steps: dict[str, Any], args: argparse.Namespace, probs: dict[str, np.ndarray] | None = None) -> Any:
    """The Display after feeding a song's saved steps (and the models' scores, load_probs), as live.py's feed()
    does on a file."""
    if args.probs and probs is None:
        raise ValueError("the display reads the models' scores: pass load_probs(steps file), or use --no-probs")
    band = SavedBand(steps["fps"], steps["labels"], probs)
    display = set_display(band, None, args)
    display.grid.fixed = 60 / steps["tempo"] if steps.get("tempo") else None
    prev: float | None = None
    quiet: float | None = None
    last_now = 0.0
    for block, (now, loudest, beats, changed) in enumerate(steps["steps"]):
        band.receive(block)
        if changed is not None:
            band.steps += 1
            band.labels.update((g, v) for g, v in changed)
        for t, down in [b for bt, down in beats for b in display.grid.push(bt, down, now=now)] + display.grid.tick(now):
            display.on_beat(t, down, prev, now=now)
            prev = t
        if changed is not None and args.early_frames:
            display.on_step(prev, now, frames=args.early_frames)
        if loudest >= SILENCE:
            quiet = None
        elif quiet is None:
            quiet = now - round((now - last_now) * SR) / SR  # the block's start, as live.py computes it
        elif now - quiet >= QUIET_S:
            display.silence(quiet, now)
        last_now = now
    return display


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("steps", nargs="+", type=Path)
    ap.add_argument("--out", type=Path, required=True, help="folder for the dumps (<song>.json)")
    ap.add_argument("--check", type=Path, help="folder of live.py's own dumps: say which fields differ")
    display_options(ap)
    cast(io.TextIOWrapper, sys.stdout).reconfigure(encoding="utf-8")  # the help prints ▷
    args = ap.parse_args()
    for f in args.steps:
        song = f.name.removesuffix(".steps.json")
        probs = load_probs(f) if args.probs else None
        with open(os.devnull, "w", encoding="utf-8") as quiet, contextlib.redirect_stdout(quiet):  # the terminal lines
            display = replay(json.loads(f.read_text()), args, probs)
        out = args.out / f"{song}.json"
        display.dump(out)
        if args.check:
            mine, theirs = json.loads(out.read_text()), json.loads((args.check / f"{song}.json").read_text())
            diff = [k for k in theirs if mine.get(k) != theirs[k]]
            print(f"{song}: {'identical' if not diff else 'differs in ' + ', '.join(diff)}", flush=True)


if __name__ == "__main__":
    main()
