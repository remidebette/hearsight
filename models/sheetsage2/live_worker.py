"""SheetSage2 as band mode's chord corrector: a worker process fed the live audio (models/band/corrector.py).

SheetSage2 reads a whole song in 300 s windows and looks both ways, so it can't name the chord playing now (its guess
for the present shows 0.6-1.2 s late and is right on screen 35-40% of the time, against band mode's 58-66%). But it
names a moment as well 0.35-1 s after it as with the whole song (models/sheetsage2/PLAN.md), so it can rewrite band
mode's chord lane a second or two behind the playhead.

Every `hop` seconds of audio (1 s, or longer while a step takes more than `duty` of the time) it decodes the window
that ends at the newest audio: the events it already committed go in as the decoder's prefix (the model's own way of
joining windows), it decodes from there to now, and
  - commits the events up to `commit` (8 s) before now: they become the prefix of later steps;
  - sends the chords from the last span sent up to `look` (0.35 s) before now, as this step decodes them.
Model habit (SheetSage2): the two differ on purpose. The model's guess for a moment is as good 0.35-1 s after it as
with the whole song, but only while the decoder re-decodes the last seconds each step. Committed early, a guess
becomes the prefix and steers the following ones, and whether a near tie locks depends on the exact times of the steps:
  - a run of "no chord": one song's first 40 s held 6 s of it stepping on whole seconds, 39 s stepping every 1.0133 s.
    So "no chord" is left out of the prefix (`without_n`), still sent on the lane: 6-10 s at every timing tried;
  - a chord's quality: committed 4 s back, one song's A minor became A major / A7 for the whole song at 3 of 4 start
    offsets; 8 s back, at none (12 s: none either, steps slower). 8 s back costs ~0.03 s a step (more tokens).
Each step re-decodes the last seconds the step before decoded, so its tokens are checked against that step's in
passes of up to 24 (fast.speculative_generate: 10-20 passes instead of ~60 one-token steps, chords as accurate).
A step costs ~0.43 s on an RTX 3080 Ti: the encoder over the whole 300 s window ~0.34 s with its layers compiled
(it was trained on windows padded with silence; the audio heard alone named chords worse), ~60 tokens ~0.06-0.1 s.

Protocol (as models/band/notes_worker.py): stdin receives frames of 24 kHz mono float32 audio, each a 4-byte
little-endian length (in samples) followed by the samples; a length of 0 ends the stream, 0xFFFFFFFF resets (new
song; the clock keeps going). stdout sends one JSON object per line: {"ready": true} once the model is loaded, then
  {"at": s, "seconds": s, "wait": s, "from": s, "to": s, "first": label, "chords": [[time, label], ...], "key": label}
      a step: the stream time of its newest audio, its compute time, the audio to wait for before the next step, the
      span sent [from, to), the chord in effect at `from` and the chord changes inside the span (Harte labels:
      "A:min7", "C:maj/3", "N"), and the key at `to` ("C#:minor", or null)
  {"error": "..."}
"""

import argparse
import importlib
import importlib.util
import os
import sys
import time
import traceback
from pathlib import Path

import numpy as np

REVISION = "b83c3d79a6d98bcffaf8f9ed112c90aa887887bc"  # as models/sheetsage2/run.py
SR = 24000
PREFIX_S = 200.0  # accepted events kept as the decoder's prefix, as the whole-song plan's overlap
os.environ.setdefault("HF_HUB_DISABLE_SYMLINKS_WARNING", "1")

# The pipe's frames and messages, shared with band mode (loaded by path: standard library and numpy only)
_spec = importlib.util.spec_from_file_location("worker_pipe", Path(__file__).resolve().parent.parent / "band" / "worker_pipe.py")
worker_pipe = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(worker_pipe)
send, read_frame = worker_pipe.send, worker_pipe.read_frame


def chord_at(events, t):
    """The chord in effect at time t (the last chord event at or before it), or None."""
    label = None
    for e in events:
        if e["time"] > t + 1e-6:
            break
        if "chord" in e["values"]:
            label = e["values"]["chord"]
    return label


def without_n(events):
    """Model habit (SheetSage2): the committed events without their "no chord" labels, for the prefix (an event
    left empty is dropped). The model then reads the history as the chords it named, and names the next freely."""
    out = []
    for e in events:
        if e["values"].get("chord") == "N":
            e = dict(e, tokens_by_field={k: t for k, t in e["tokens_by_field"].items() if k != "chord"},
                     values={k: v for k, v in e["values"].items() if k != "chord"})
            if not e["tokens_by_field"]:
                continue
        out.append(e)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--hop", type=float, default=1.0, help="seconds of audio between steps")
    ap.add_argument("--look", type=float, default=0.35, help="seconds heard after a moment before its chord is sent")
    ap.add_argument("--commit", type=float, default=8.0, help="seconds heard after a moment before its events join the prefix")
    ap.add_argument("--duty", type=float, default=0.8, help="largest share of time spent decoding")
    ap.add_argument("--no-compile", action="store_true", help="encoder as loaded (starts ~25 s sooner, steps ~0.05 s slower)")
    args = ap.parse_args()
    try:
        import torch
        from transformers import AutoModel
        model = AutoModel.from_pretrained("m-a-p/SheetSage2", revision=REVISION, code_revision=REVISION,
                                          trust_remote_code=True).eval().to("cuda")
        # the decoder's linear weights stored as bf16: autocast cast them again on every call (same tokens, -15%)
        for m in list(model.decoder.modules()) + [model.output_projection]:
            if isinstance(m, torch.nn.Linear):
                m.to(torch.bfloat16)
        pkg = type(model).__module__.rsplit(".", 1)[0]
        pipe = importlib.import_module(pkg + ".pipeline_sheetsage2")
        gen = importlib.import_module(pkg + ".generation_sheetsage2")
        import fast
        tok = model.tokenizer
        prompts = tok.normalize_prompts(pipe.FULL_TASK_PROMPTS)
        W = float(model.hparams.input_audio_length)
        assert pipe.SAMPLE_RATE == SR
        if not args.no_compile:
            # each encoder layer compiled (Triton kernels fusing its element-wise work): 0.39 -> 0.34 s, not
            # bit-identical, chords as accurate (PLAN.md); compiled here on one silent window, ~25 s at startup
            model.encoder.layers = torch.nn.ModuleList(torch.compile(m, dynamic=False) for m in model.encoder.layers)
            with torch.inference_mode(), gen.inference_autocast(torch.device("cuda"), torch.bfloat16):
                model.encode(torch.zeros(1, round(W * SR), device="cuda"))
    except Exception:
        send({"error": traceback.format_exc()})
        return
    hop = round(args.hop * SR)
    wait = hop
    received = pending = 0
    song0 = 0.0  # stream time of the song's start (the last reset): the model's times count from it
    audio = np.zeros(0, np.float32)  # the song's audio from buf0 (song time) on
    chunks = []  # audio received since the last step
    buf0 = 0.0
    stitched, accepted, k = [], 0.0, 0  # committed events (song times), committed up to, steps so far
    shown = 0.0  # chords sent up to (song time)
    prev = None  # the previous step's tokens, prefix length and window start: the next step's draft
    send({"ready": True})
    stdin = sys.stdin.buffer
    while True:
        block = read_frame(stdin)
        if block is None:
            return
        if isinstance(block, str):  # reset: new song
            song0, audio, buf0, chunks = received / SR, np.zeros(0, np.float32), 0.0, []
            stitched, accepted, k, pending, shown, prev = [], 0.0, 0, 0, 0.0, None
            continue
        chunks.append(block)
        received += len(block)
        pending += len(block)
        if pending < wait:
            continue
        pending = 0
        audio, chunks = np.concatenate([audio, *chunks]), []
        try:
            tick = time.perf_counter()
            t = received / SR - song0  # song time of the newest audio
            accept_end = max(accepted, t - args.commit)
            shown_end = max(shown, t - args.look)
            start = max(0.0, accepted - PREFIX_S)
            with torch.inference_mode():
                segment = pipe.slice_audio(torch.from_numpy(audio), start - buf0, W)[None].to("cuda")
                prefix, base = None, 0
                if stitched:
                    _, prefix, base = pipe.build_overlap_prefix_tokens(without_n(stitched), tok, prompts, start,
                                                                       accepted)
                with gen.inference_autocast(segment.device, torch.bfloat16):
                    memory = model.encode(segment)
                draft = fast.shifted_draft(prev[0], prev[1], tok, start - prev[2]) if prev else []
                tokens = fast.speculative_generate(model, gen, memory, prompts, model.max_output_seq_len, prefix,
                                                   t - start, draft)
            prev = (tokens.tolist(), 0 if prefix is None else len(prefix) - (prefix[-1] == tok.eos_token), start)
            decoded, _ = pipe.decode_generated_tokens(tok, tokens, "live", k)
            lookup = pipe.event_time_map(decoded, W)
            got = pipe.stitched_window_events(decoded, lookup, start, accepted, accept_end, t, k,
                                              global_subbeat_base=base or 0)
            tail = pipe.stitched_window_events(decoded, lookup, start, accepted, t, t, k,
                                               global_subbeat_base=base or 0)
            torch.cuda.synchronize()
            took = time.perf_counter() - tick
            wait = max(hop, round(took / args.duty * SR))
            both = sorted(stitched + tail, key=lambda e: (e["time"], e["global_subbeat"]))
            first = chord_at(both, shown)
            keys = [e["values"]["key"] for e in both if "key" in e["values"] and e["time"] < shown_end]
            send({"at": round(received / SR, 4), "seconds": round(took, 3), "wait": round(wait / SR, 3),
                  "from": song0 + shown, "to": song0 + shown_end, "first": first,
                  "chords": [[song0 + e["time"], e["values"]["chord"]] for e in tail
                             if "chord" in e["values"] and shown < e["time"] < shown_end],
                  "key": keys[-1] if keys else None})
            stitched.extend(got)
            stitched.sort(key=lambda e: (e["time"], e["global_subbeat"]))
            accepted, shown, k = accept_end, shown_end, k + 1
            # keep the audio the next window can start from (the prefix reaches back PREFIX_S)
            drop = int((max(0.0, accepted - PREFIX_S) - buf0) * SR)
            if drop > 10 * SR:
                audio, buf0 = audio[drop:], buf0 + drop / SR
        except Exception:
            send({"error": traceback.format_exc()})


if __name__ == "__main__":
    main()
