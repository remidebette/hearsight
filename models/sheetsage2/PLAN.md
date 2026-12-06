# SheetSage2: findings and plan

Everything measured on SheetSage2 (m-a-p, Oct 2026) and what comes next. The main PLAN.md keeps the summary rows
("Models considered", section B's corrector item, the Model habits table) and points here. Results on the recordings
are in the local notes (`data/notes/`, `out/notes/`); this file gives the rendered songs' numbers only.

## The model

- One model for chords, beats, downbeats, key, sections and melody, written as one sequence of timed events.
  CC BY-NC, gated on Hugging Face, runs its own code (`trust_remote_code`, pinned revision in `run.py`).
  229 MB plus the MERT-v2-FullSong encoder (2.5 GB); 3.3 GB on the GPU.
- Encoder: MERT2, a 24-layer conformer (width 1024) with full attention over a **300 s window**, audio at 24 kHz.
  A song is read in overlapping 300 s windows; a shorter input is padded with silence to 300 s. The decoder reads a
  softmax-weighted mix of all encoder layers (`model.layer_weight`).
- Decoder: BART, 6 layers, width 512, up to 5120 tokens. Greedy decoding under a grammar (`PromptGrammarState`),
  the allowed-token mask rebuilt for each token. Times are tokens at 100 per second, relative to the window start.
- Tasks are chosen by prompt; `timestamp` is required, any subset of the others is allowed (it was trained that way).
  Windows join through the prefix: the events already accepted are re-tokenized as the next window's decoder prefix
  (`build_overlap_prefix_tokens`), so the model carries the key, meter and chord in effect across windows.
- Chords in Harte labels with bass and extensions (`C:maj/3`, `A:min7`, `G:sus4(b7)`), spelled from the local key;
  no ninths. Notes on a sixteenth-note grid under one tempo per song, so steady pop suits it and classical doesn't.
- Its own figures (report and model card, not measured here) are in the main PLAN.md, "Models considered".

## Where it is used

- **Study mode**: key, beats, tempo, sections and chords for songs with no sheet
  (`scripts/study_transcribe.py`, `run.py`). 16-18x real time over 50 songs, the slowest at 9.6% of its length.
- **Band mode's chord corrector** (in progress): `models/sheetsage2/live_worker.py` behind
  `models/band/corrector.py`, `live.py --corrector`. It rewrites the page's chord lane a second or two behind the
  playhead; band mode keeps the chord shown now, the pads, the beats and the key.

## Accuracy, whole song

Rendered songs, the real scorers, against band mode live (not a fair race: band mode hears no future):

| Score | Band mode, live | lv-chordia | SheetSage2 |
|---|---|---|---|
| Root, 21 songs with chords from notes | 66% | 70% | 70% |
| Chord, same songs | 61% | 66% | 67% |
| Beat F, 28 songs | 88% | – | 95% |
| Beats at any tempo level (AMLt), 28 songs | 84% | – | 96% |
| Tempo right, 28 songs | 87% | – | 89% |

- Level with lv-chordia on chords; better than it on everything else, which lv-chordia doesn't give.
- One tempo for the whole song: when wrong (one rendered song in 28, at double) it is wrong throughout.
- The melody has never been scored against the rendered songs' melody tracks (they have one).

## Live: what it can and can't do (simulated)

Every step the model hears only the audio received so far (the window is silent after now), decodes on from the
events committed so far (the prefix), and gives provisional events up to now.

How long it must hear after a moment to name it (hop 0.5 s, prefix committed 4 s back, each step's provisional
chords kept; rendered songs, chords from notes, 18 songs, decided per beat):

| Chord named after hearing | Root | Chord |
|---|---|---|
| band mode, half bar (decided at the beat) | 68.2% | 64.6% |
| 4-4.5 s past it | 70.3% | 66.1% |
| 2-2.5 s | 70.3% | 66.3% |
| 1-1.5 s | 70.2% | 66.1% |
| 0.5-1 s | 70.0% | 65.9% |
| 0.35 s | no change against 0.5 s on any reference | |
| 0.25 s | root -0.3 [-0.6, -0.1] against 0.5 s | |
| 0-0.5 s | 66.2% | 61.8% |
| nothing: the newest step's last chord, held until the next step | 38.8% on screen (band mode 58.0%) | |

- It notices a change about a third of a second after it, then dates it back to its start. The recordings agree.
- **It can't give the current chord**: its newest chord shows 0.6-1.2 s late. Band mode stays for "now".
- **Key, live: much worse than band mode's key tracker** on the labelled songs (decoding on from its own prefix;
  on the whole song the two are level). Not used live.
- **Beats, live: about level with Beat This!, but late.** Not used live.
- Short hops cost some chord quality (sevenths, major or minor) on the recordings; the root holds.

**Model habit: the prefix steers.** An event committed to the prefix steers every later step. Committed too early
(0.5 s after its moment), a wrong guess sticks: a whole song read F major through F minor - C minor, and a quiet
intro committed as "no chord" kept 6 of 47 song runs "no chord" to the end, and a few others for long stretches. The age study above never showed it,
because its prefix stayed 4 s back and each step re-decoded the last 4 s. So the worker has two looks:
- `--commit 8`: events join the prefix 8 s after their moment;
- `--look 0.35`: the lane is sent 0.35 s after its moment, from the re-decoded events.
In simulation that lane matches the age study's 0.35 s lane second by second.

Whether a near tie locks depends on exactly when the steps fall, so one run per song can't tell a setting apart from
luck. Two locks remained at 4 s back, both measured by replaying recordings through the worker
(`--file`-like, band mode's audio path) with the steps shifted:
- **A run of "no chord".** One recording's first 40 s held 6 s of "no chord" stepping every 1.0 s, 39 s stepping
  every 1.0133 s, 16-19 s at 1.02-1.04 s. "No chord" is now left out of the prefix (still sent on the lane): 6-10 s
  at every timing. Leaving out every chord instead is much worse: the model then holds one chord for a minute.
  (Earlier simulations decoded without the prefix while the last chord was "no chord": 11 s, but steps p90 0.78 s.)
- **A chord's quality.** Committed 4 s back, another recording's A minor became A major / A7 for the whole song at 3
  of 4 start offsets (0.2-0.8 s), with or without "no chord" in the prefix; a third held a false D# major ~30 s at 2
  of 4. Committed 8 s back: A minor at 4 of 4, the false stretch 6-7 s; 12 s back the same with slower steps. 8 s
  costs ~0.03 s a step (more tokens re-decoded).

### Every task live, all dev songs

The worker's settings (hop 1 s, commit 8 s, "no chord" out of the prefix, draft decoding, compiled encoder, bf16
decoder), every task kept, simulated on the dev songs (main's split: 28 rendered and 44 real songs scored), each
moment shown as the step `delay` seconds after it decoded it. Means over songs; band mode is baseline-2026-11-04 on
the songs both have, the whole song is SheetSage2 reading the whole recording at once.

| Score | delay 0 | 0.35 s | 1 s | 2 s | 4 s | whole song | band mode |
|---|---|---|---|---|---|---|---|
| Chord root, placed score, real (22) | 73.5% | **77.8%** | 78.0% | 78.1% | 78.1% | 77.5% (n14, live 77.0%) | 67.2% |
| Chord, placed score, real (22) | 70.4% | **74.8%** | 75.0% | 75.1% | 75.2% | 74.4% (n14) | 61.5% |
| Chord root, rendered (28) | 71.0% | 72.6% | 72.8% | 72.9% | 72.9% | 69.3% | |
| Root on community sections, real (37) | 88.6% | 88.9% | 88.8% | 88.8% | 89.2% | | |
| Root on screen in real time, real (22) | 34.1% | 34.0% | 26.4% | 19.0% | 27.9%* | | 58.0% |
| Beat F, real (22) | 80.1% | 80.6% | 81.0% | 81.2% | 81.2% | 84.0% (n14, live 76.2%) | 84.7% |
| Beat CMLt (continuity), real (22) | 66.0% | 67.8% | 68.0% | 68.1% | 68.3% | 75.6% (n14, live 60.2%) | 78.8% |
| Beat AMLt, rendered (28) | 81.6% | **90.0%** | 89.9% | 90.2% | 90.2% | 91.4% | |
| Tempo right, real (44) | 68.0% | 67.8% | 67.7% | 67.9% | 67.7% | 89.3% (n23) | 92.0% (n24) |
| Key right, real (44) | 39.7% | 39.7% | 39.7% | 39.7% | 39.7% | 82.6% (n23, live 41.7%) | 69.8% (n24, live 44.1%) |
| Key right, rendered (28) | 67.9% | 67.9% | 67.9% | 67.9% | 67.9% | 80.5% | |
| Melody F1, voice, rendered (11) | 23.9% | 27.8% | 28.6% | 28.3% | 28.5% | 34.6% | |
| Melody recall, voice, rendered (11) | 28.0% | 37.7% | 39.1% | 39.1% | 39.6% | 48.4% | |

\* 4 s late is about two bars: in a song that loops every two bars, the chord shown 4 s late is often the chord
playing now. That is the loop, not the model; read the real-time root at 0 to 2 s.

`scorecard.py compare`: 0 -> 0.35 s better on beats (AMLt real +3.4, rendered +8.4; F rendered +2.0) and chords
(rendered +1.7 root); 0.35 -> 1 s nothing better, root on screen in real time worse (-7.3).

- **Chords need 0.35 s, no more.** At 0.35 s the live chords equal the whole-song reading (77.0% vs 77.5% on the
  same 14 songs) and beat band mode by ~10 points (root and chord). Later moments add nothing.
- **Delay, not accuracy, is what's left on chords.** Root on screen in real time is 34% against band mode's 58%: a
  chord shows 0.35 s (look) + 0.5 s on average (waiting for the next step, hop 1 s) + 0.45 s (the step) ≈ 1.3 s after
  it starts (median new root on screen 1.3 s, band mode 0.5 s).
- **Key: the live key is the first window's key.** SheetSage2 writes a key event at a window's start only, and the
  prefix carries it, so the key decided in the first seconds stays for the whole song: 40% on the recordings against
  83% for the whole song and 70% for band mode. Same at every delay. **Model habit (SheetSage2): one key per song.**
- **Tempo and beat continuity: lost between steps, not by the delay.** Live tempo 68% against 89% whole song;
  continuity (CMLt) 60% against 76% on the same songs; neither improves with more delay. Beats stitched from step to
  step (double-time stretches: tempo_double 9-14%) rather than missing lookahead.
- **Melody wants context.** F1 24% at 0 -> 28% at 0.35-1 s, whole song 35% (recall 48%): notes keep being found
  later than chords.

### A shorter look, a shorter hop

The same simulation, looks between 0 and 0.35 s, then a step every 0.5 s instead of 1 s (labels `try-ageA-20261106`,
`try-hop05-ageA-20261106`; same songs as above).

| Score | look 0.1 | 0.2 | 0.25 | 0.35 | hop 0.5, look 0.2 | hop 0.5, look 0.35 |
|---|---|---|---|---|---|---|
| Chord root, placed score, real (22) | 75.6% | 77.1% | 77.7% | 77.8% | 76.4% | 77.8% |
| Chord, placed score, real (22) | 72.6% | 74.0% | 74.6% | 74.8% | 72.9% | 74.3% |
| Chord root, rendered (28) | | 72.5% | | 72.6% | 72.0% | 72.8% |
| Root on screen in real time, real (22) | | 34.2% | | 34.0% | 40.7% | **40.4%** |
| Root on screen in real time, rendered (28) | | 38.7% | | 38.0% | 44.5% | **44.0%** |
| New root on screen, charted real songs (4) | | 1.33 s | | 1.34 s | 1.09 s | 1.19 s |
| Beat CMLt, real (22) | | 67.8% | | 67.8% | 72.5% | 72.5% |
| Melody F1, voice, rendered (11) | 26.0% | 27.0% | 27.4% | 27.8% | 24.3% | 26.1% |

Step time with SheetSage2 alone on the GPU (worker_drive, band mode's audio path, 120 s of three recordings): median
0.43-0.47 s at hop 1, 0.41-0.45 s at hop 0.5.

- **The look is a small lever.** 0.35 -> 0.25 s costs nothing measurable (`compare`: no evidence on any score, also
  at 0.2 s) and saves 0.1 s; below 0.2 s chords drop (0.1 s: -2 points).
- **Hop 0.5 s: chords on time, as right.** At look 0.35 the placed chords are unchanged (no evidence either way)
  and the root is on screen in real time 6 points more often (rendered: "better", p < 0.001; real +7.9, too few
  charted songs for the test). The new root shows ~0.15 s sooner. Beats and tempo move by single songs flipping
  between tempo and double tempo, both ways. Melody loses ~2 points (shown notes come from windows with less audio
  after them).
- **But the GPU is full.** A step takes 0.42 s, 84% of a 0.5 s hop: the worker's duty limit (0.8) stretches the hop
  to ~0.53 s, and nothing else fits beside it (band mode runs BTC, Beat This! and YourMT3+ too). Hop 0.5 needs a
  cheaper step first: the encoder (0.34 s of the 0.42) is next.

## The corrector (band mode)

- Worker protocol: as the notes worker (length-prefixed 24 kHz float32 frames on stdin; one JSON line per step:
  `at`, `seconds`, `wait`, `from`, `to`, `first`, `chords`, `key`).
- Each correction reaches the page `look` (0.35 s) + the wait for the next step (0 to `hop`, 1 s) + the step's
  compute (~0.43 s with the draft decoding and compiled encoder below, ~0.63 s before) after the moment: 0.8-1.8 s.
- First band-mode run (commit at the look, before the fix): band mode's own decisions unchanged on every reference,
  as they should be; the corrector took 46-48% of the GPU; the lane scored well below the age study (rendered
  root 58% against 70%), from the habit above.
- Second band-mode run (the fixed worker, draft decoding, compiled encoder; `try-corr2lane-20261105` against
  `try-corrlane-20261105`): the lane better on every chord reference (real placed root 82% -> 88%, rendered chord
  from notes 54% -> 67%, root shown in time 30% -> 35%), equal to the simulation (`try-sim-spec-20261105`) within
  a point on average; corrections reach the page ~0.15 s sooner; band mode's own decisions unchanged. Two
  recordings still locked in part of the way ("no chord" for the first minute, or on and off).
- Third and fourth runs (the two locks above fixed: "no chord" out of the prefix, `try-corr3lane-20261105`; then
  commit 8 s back, `try-corr4lane-20261106`): the stuck recordings fixed, band mode's own decisions unchanged, and
  on average no evidence either way against the second run or the simulation (real placed chord 83% / 81% / 83%,
  rendered from notes 67% / 67% / 68%). Single songs swing 10-25 points from run to run (a lock in one run and
  not the next, or chord changes placed a little earlier or later in a fast progression), so a corrector setting
  is judged on several start offsets, not one run. **Next**: the GPU share with and without `--notes`.
- The worker in WSL (`live.py --corrector-wsl`, 8 Nov): driven by `corrector.py` from Windows through `wsl.exe -e`,
  fed a recording at real speed in 20 ms blocks, beside band mode with `--notes` playing another recording (200 s,
  two runs of each, within 0.02 s and 0.02 of each other):

  | Worker | Its step | Steps every | Chords reach the page after the moment | Band mode's share of time (median, max) | Notes' longest decode |
  |---|---|---|---|---|---|
  | none | – | – | – | 0.21, 0.25 | 0.14 s |
  | Windows, hop 1 (the default) | 0.72 s | 1.0 s | ~1.6 s | 0.30, 0.32 | 0.54 s |
  | WSL, hop 1 | 0.42 s | 1.0 s | ~1.3 s | 0.50, 0.63 | 0.53 s |
  | WSL, hop 0.5 | 0.40 s | 0.52 s | ~1.0 s | 0.78, 0.85 | 0.52 s |
  | (alone on the GPU: Windows hop 0.5 0.40 s, WSL hop 0.5 0.35 s) | | | | | |

  (Delay to the page: look 0.35 s + half a hop on average + the step.) Under load the Windows worker yields the GPU:
  its step doubles and at hop 0.5 it falls back to stepping every second (0.80 s steps). The WSL worker hardly
  slows (0.35 -> 0.40 s) and keeps hop 0.5, so corrections come ~0.6 s sooner. The notes lose the same with either
  worker. Band mode's own loop (BTC and Beat This!) pays instead: it still keeps up, but with 15% of headroom at
  hop 0.5, and each of its steps takes longer, which adds to the delay of the chord on screen (not measured yet).
  Left default off: `--corrector-wsl --corrector-hop 0.5` is the fast setting; measure band mode's own chord delay
  with it (`chart_eval.py`, delay scores) before making it the default.
- Band mode's own delay with the WSL worker (9 Nov): `live.py --web --notes --file` at real speed now prints how
  late each of its model steps (BTC, Beat This!) finishes after its audio. 150 s of each recording; the values are
  ~46 ms low (a block is fed when its first sample is due), so compare them, don't read them as delays:

  | Corrector | Band step done after its audio: median, p90 (ms) | Corrected chord shown after its moment |
  |---|---|---|
  | none (3 recordings) | -25 to -29, -17 | – |
  | Windows, hop 1 (3) | -15, -7 to -10 | 2.1 s |
  | WSL, hop 0.5 (3) | +99 to +102, +251 to +254 | 1.3 s |
  | WSL, hop 1 (2) | -17, +230 | – |
  | WSL, hop 0.5, duty 0.5 / 0.6 (2) | -16 / +37, +234 / +243 | – |
  | WSL, hop 0.5, a wait for the GPU after each encoder layer (1) | +90, +227 | – |

  The corrections come 0.8 s sooner, but band mode's chord on screen comes ~0.1 s later on average and ~0.25 s
  later one step in ten, at any hop or duty. Why: a probe (a ~1 ms GPU job every 46 ms) beside a load shaped like the
  worker's steps waits 1.4-1.6 ms at p90 when both run in the same OS (Windows or WSL), 1.0 ms with the load on
  Windows and the probe in WSL, but 7.6 ms with the load in WSL and the probe on Windows: a Windows process waits for
  the work WSL has queued, and band mode's step waits like this at each of its many GPU syncs. Raising band
  mode's GPU scheduling priority (`D3DKMTSetProcessSchedulingPriorityClass`, high) changed nothing. So the worker
  in WSL only pays off with band mode's models in WSL too (one OS for all the GPU work; the audio capture stays on
  Windows and is piped in). Until then the Windows worker stays the default.
- All of band mode in WSL (`live.py --wsl`, 9 Nov; `--corrector-wsl` removed): live.py itself runs under Linux
  (models/band/setup_wsl.sh: ~/bandwork/venv, the same lock), the capture runs on Windows (`python -m
  hearsight.capture`, started from WSL through interop) and streams 22,050 Hz blocks through a pipe
  (hearsight/wsl.py). Same three recordings, 150 s, `--web --notes` at real speed, with a Windows run at the same time
  as the control:

  | Setup | Band step done after its audio: median, p90 (ms) | Corrected chord shown after its moment (median) |
  |---|---|---|
  | Windows, corrector hop 1 (control, 3) | -15 to -16, -7 to -11 | 2.06-2.15 s |
  | all WSL, no corrector (3) | -30, -21 to -22 | – |
  | all WSL, corrector hop 1 (3) | -20 to -21, -13 to -17 | 1.85-1.86 s |
  | all WSL, corrector hop 0.5 (3) | -18 to -19, -10 to -16 | 1.46-1.49 s |

  Band mode's own chord comes no later than on Windows: the chord line's median delay (0.77-1.10 s by recording)
  and the guess's (0.45-0.46 s) are the same in every setup, and BTC's label for every beat is identical to the
  control's. The corrected lane agrees with the control's on 91-96% of the time, as two Windows runs agree with
  each other (92-97%). The pipe costs ~0.15 ms each way (round trip 0.28 ms median, 0.51 ms p99) and blocks arrive
  as evenly as on Windows (largest gap 43 ms against 42 ms; the capture gives 40 ms blocks in silence). WSL's
  clock runs 1.45% fast against Windows' (31.85 s for 31.40 s): harmless, band mode's stream time is the audio
  received, but a `--file --web` run in WSL plays 1.45% fast.
- The open checks of all-WSL band mode (9 Nov). How late YourMT3+'s notes arrive (`--dump` now has each note's
  arrival), same three recordings and runs, median and p90 by recording:

  | Setup | Note arrives after its onset (median; p90) |
  |---|---|
  | Windows, no corrector | 0.45-0.62 s; 0.63-0.91 |
  | all WSL, no corrector | 0.45-0.63 s; 0.64-0.90 |
  | Windows, corrector hop 1 | 0.77-1.10 s; 1.21-1.70 |
  | all WSL, corrector hop 1 | 0.75-1.04 s; 1.04-1.61 |
  | all WSL, corrector hop 0.5 | 0.95-1.13 s; 1.23-1.69 |

  The notes are as quick in WSL, a little quicker with the corrector; hop 0.5 brings the corrections ~0.35 s sooner
  and the notes ~0.15 s later than hop 1. Start until listening, with `--notes --corrector`: 22 s in WSL (warm),
  23 s on Windows, 35 s from a stopped WSL (it stops on its own a few seconds after the last program ends).
  Ctrl+C reached wsl.exe, which ended band mode at once (no summary, no `--dump`): the launcher now keeps wsl.exe
  out of the console's Ctrl+C and closes band mode's stdin, which it takes as its own Ctrl+C (hearsight/wsl.py,
  `launch`, `stop_on_eof`); stopped 3.8 s after Ctrl+C with its summary and dump, nothing left running. The page's
  Reset and tempo (typed and back to automatic) reach band mode in WSL. A missing WSL environment now says which
  setup to run.
  `--wsl` with `--corrector-hop 0.5` gives the soonest corrections; Windows stayed the default until the full
  battery: on 10 Nov all 379 dev scores came out identical (`try-win-20261109` against `try-wsl-20261109`), and
  WSL became the default from Windows (`--windows` to opt out, Windows also when WSL isn't set up), with
  YourMT3+'s decoder step compiled there (notes median 0.55 -> 0.47 s, main PLAN.md, latency item 12).
- Next, once the lane holds: the loop from the corrected lane; band mode's own chord steered by the corrected
  history (on an unsure beat, prefer the chord the loop predicts); perhaps bar lines from its downbeats behind the
  playhead.

## Speed

Profile of one live step (rendered song, at 25-205 s into it, median of 5):

| Part | Time |
|---|---|
| Encoder over the 300 s window (whatever was heard) | 0.375 s |
| Encoder on the audio heard only (approximate) | 0.035 s at 24 s heard, 0.24 s at 204 s |
| Prefill of the committed events (230-2500 tokens) | 0.006-0.014 s |
| ~60 new tokens | 0.23-0.32 s (4 ms each); ~0.06 s checked against the previous step's |

Where the token time goes (torch.profiler): 70% of GPU time in attention, mostly cross-attention from one new token
to the 7,500 frames of the padded window (25 a second over 300 s). The memory-efficient kernel spreads over queries and heads, so with one
query it runs 8 blocks and leaves the GPU mostly idle. Another 15% re-cast the decoder's float32 weights to bf16 on
every call. The CPU spends its time waiting for the GPU.

Tried:

| Change | Exact? | Result | Kept |
|---|---|---|---|
| Decoder linear weights stored as bf16 | same tokens | generation 0.29 -> 0.25 s | yes (worker) |
| One decoder step as a CUDA graph, static caches (`fast.py`) | same tokens on 120 steps | slower: 0.31 s against 0.23 s | no |
| Grammar masks cached per state | same tokens | 0.229 -> 0.223 s | no |
| Math attention kernel | same tokens | slower (0.33 s) | no |
| Flash / cuDNN attention kernels | – | don't take these calls (Flash isn't built on Windows) | – |
| Linux (WSL), same lock and settings: FlashAttention taken by itself, lighter launches | no (rounding) | step 0.42 -> 0.36 s on all dev songs, p90 0.47 -> 0.40 s; as accurate (below) | not yet (worker still on Windows) |
| Same, CUDA graphs (`max-autotune`) per layer | – | fails: a layer's graph output is overwritten by the next layer's run | no |
| Same, the whole encoder compiled as one graph | no (rounding) | slower: 0.383 s against 0.341 s (60 s check) | no |
| Previous step's tokens as a draft, checked 24 at a time (`fast.py`) | same tokens on 97% of steps (13,500 checked; near ties), chords as accurate | decoder 0.21 -> 0.06-0.1 s, 10-20 passes a step | yes (worker) |
| Encoder on the heard audio only (no silence padding to 300 s) | no | step 0.62 -> 0.35 s; chords worse (below) | no |
| Same, with 30 s of history instead of 200 s | no | step 0.62 -> 0.20 s; chords worse (below) | no |
| Encoder Linear and Conv weights stored as bf16 | no (differs by 0.02) | 0.386 -> 0.382 s | no |
| `torch.compile` of the encoder layers (triton-windows) | no (rounding) | 0.39 -> 0.34 s; chords as accurate (below); ~25 s more at startup | yes (worker; `--no-compile`) |

The CUDA graph lost because the decode is bound by the GPU's attention, not by Python's launches (those were already
hidden behind GPU work), and fixed shapes add work: self-attention over the whole 5120-token cache with a mask
instead of the tokens there, and a mask on the cross-attention too. The token-by-token sync stays either way (the
grammar runs on the CPU).

The encoder variants, simulated on all dev songs (hop 1, look 0.35, commit 4, bf16 decoder; the lane scored as
shown, chord named at the lane's time; 23 real and 28 rendered songs):

| Encoder | Step median | Rendered root (22 songs, chords from notes) | Rendered chord |
|---|---|---|---|
| 300 s window, padded with silence (the worker) | 0.62 s | 67% | 64% |
| Heard audio only, 200 s history | 0.33-0.37 s | 60% | 57% |
| Heard audio only, 30 s history | 0.19-0.21 s | 61% | 57% |

The worker's lane equals the age study's 0.35 s lane (on every reference, within a point). Without the padding the
model hears something it never saw in training (a 300 s window that ends where the music ends), and it loses 6-10
points of chords on every reference; one rendered song dropped from 88% to 2%. The padding stays.

Where the encoder's 0.39 s goes (one window, torch.profiler): 7,500 frames through 24 conformer layers; matrix
products 37%, attention 27% (memory-efficient kernel), small element-wise and normalisation kernels ~25%. It keeps the
GPU busy. Compiling each layer (`torch.compile`, triton-windows) fuses the small kernels: 0.39 -> 0.34 s. Its output
differs by rounding, so it was scored with the draft decoding on all dev songs (below). FlashAttention, the other
exact gain, isn't built for Windows.

Draft decoding and the compiled encoder together, against the plain worker (the same simulation; `scorecard.py
compare try-sim-ref-20261105 try-sim-spec-20261105`):

| | Step median | Decoder passes a step | Chords, roots (every reference) | Root shown in time |
|---|---|---|---|---|
| Plain decoder and encoder | 0.63-0.64 s | ~60 | – | real, placed charts 30%; rendered 35% |
| Draft decoding + compiled encoder | 0.40-0.47 s | 10-21 | unchanged (no evidence either way, within a point) | 36% (better); 37% (better) |

The check ran the plain decoder on the same encoder output each step: 353 of 13,502 steps (2.6%) gave different
tokens, near ties that k+1 queries at once round the other way. Nothing changed in the chords; they reach the
screen ~0.2 s sooner, which is the gain in time.

### Linux (WSL)

The same lock file in WSL (Ubuntu 24.04, PyTorch 2.8.0+cu128, Triton 3.4.0; FFmpeg called through the Windows build
so both decode the same samples). Without any code change, SDPA takes FlashAttention 2 for the encoder's attention
(bf16, 16 heads, 7,500 frames, no mask), where Windows takes the memory-efficient kernel. The decoder's passes get
cheaper too (Python and kernel launches: 0.033 s against 0.063 s on a 60 s check).

The live simulation on all dev songs at hop 0.5 s, look 0.35 s, the worker's settings (`scorecard.py compare
try-hop05-age035-20261106 try-wslh05-age035-20261107`, 47 real and 28 rendered songs):

| | Windows | WSL |
|---|---|---|
| Step, mean of the song medians | 0.417 s (encoder 0.338) | 0.363 s real, 0.354 s rendered (encoder 0.31-0.32) |
| Step p90, mean | 0.47 s | 0.40 s real, 0.38 s rendered |
| Share of a 0.5 s hop (duty limit 0.8) | 0.83 | 0.71-0.73 |
| Scores (257 together) | – | no change either way; melody F1 26.1% both |

Beats: 66 of 75 songs give the same beats (every beat within 70 ms). The rest differ from one point of a song on,
where a token rounds the other way and the decoding takes another path: rendered root -0.6 points, real seventh -3
points on 21 songs, beat AMLt -1.8 points on 21 real songs, none of it evidence. One recording came out at double
tempo from its first beat; run again in WSL, alone or in its first 60 s, it gave the Windows beats: run-to-run noise
(the draft decoding's near ties), not Linux.

The encoder is now near the hardware: ~10 TFLOP per 300 s window, ~0.29 s at the 3080 Ti's bf16 rate with float32
accumulation, against 0.31 s measured. More speed needs less work per step, not faster kernels.

## Ideas, ranked

Delay = look + wait for the step + compute. Fewer frames and fewer tokens both cut compute; a cheaper step allows a
shorter hop, which cuts the wait.

1. **Done: speculative decoding from the previous step** (exact up to rounding; tables above). Each step re-decodes the last 4 s that the previous step
   just decoded; most of its ~60 tokens should come out the same. Use the previous step's tokens after the commit
   point as the draft, check them in one parallel decoder pass, keep the agreeing run, decode the rest one by one
   (speculative decoding, Leviathan et al. and Chen et al. 2023; drafts taken from earlier text as in prompt lookup
   decoding). Greedy verification gives the original's tokens. Needs: the grammar stepped along the draft for each
   position's mask, and the draft's times moved by the window start's move (times are relative to it).
2. **Commit by agreement** (approximate). Commit an event once two consecutive steps agree on it (LocalAgreement,
   Whisper-Streaming, Machacek et al. 2023) instead of always 4 s back: fewer tokens re-decoded, without the early
   commits that lock. Measured against the 4 s commit.
3. **Split-key cross-attention** (near-exact). Flash-Decoding (Dao et al. 2023) splits the keys over the GPU and
   merges the parts; PyTorch's FlexAttention has decoding kernels, or plain bf16 matrix products. Token differences
   counted. Flash isn't built on Windows; under Linux (band mode's default) FlexAttention's Triton
   kernels and FlashAttention's decoding are there to try. Smaller now: the draft decoding left ~0.06 s of decoder.
4. **Drop the padding from cross-attention** (approximate, encoder unchanged). First measure the attention mass the
   decoder puts on the padded frames; if it is near zero, attend to the heard frames only. Less worth it now: the
   decoder is ~0.06 s, and the encoder needs the padding (above).
5. **Fewer tasks**: melody notes are ~85% of its events. Chords, beats, key and sections only should cut the tokens
   several times; check the chords don't change for the worse. Small now (10 Nov, the WSL simulation's steps at hop
   0.5): the decoder takes ~0.04 s of a 0.36 s step (encoder 0.32 s), so this and commit by agreement (idea 2) can
   save ~0.04 s at most; `ss2_sim.py --prompts chords` on all dev songs is ~5 h of GPU.
6. **Encoder**: now most of a step. Weights in bf16 gave nothing. Done: `torch.compile` of each layer on the fixed
   300 s shape (0.39 -> 0.34 s, kept). Measured 6 Nov (60 s of a recording in the window, layers compiled):
   - `mode="max-autotune-no-cudagraphs"`: 0.327 s against 0.328, nothing. `max-autotune` (CUDA graphs) fails on
     Windows (Inductor's static launcher: "Python int too large to convert to C long").
   - **fp16 instead of bf16 autocast**: same time (0.323 s), and 7x closer to the float32 encoder (mean relative
     difference 0.0015 against 0.0109). With fp16 accumulation in the matrix products
     (`torch.backends.cuda.matmul.allow_fp16_accumulation`, PyTorch 2.7+; twice the tensor-core rate on this GPU):
     **0.273 s**, still 2x closer to float32 than bf16 (0.0050; on 300 s of music 0.0075 against bf16's 0.0192).
     **Dropped** after the live run on all dev songs (hop 0.5, look 0.35, 6 Nov; step 0.43 -> 0.38 s): the beats run
     at a slightly different tempo and drift 0.1-0.2 s off, beat F 88 -> 31% (real) and 86 -> 32% (rendered), CMLt
     76 -> 22%, tempo right 79 -> 55%; chords follow (real root 89 -> 85%, rendered root 68 -> 58%), melody F1 26 -> 6%.
     Plain fp16 without the accumulation and a float32 encoder break the beats at the same point of a song (fp32
     agrees with fp16, not with bf16): SheetSage2's decoder wants the bf16 encoder it was run with, not a more exact
     one. Any encoder speed-up has to keep bf16's numbers.
   - A shorter window: time follows its length (30 s 0.04 s, 60 s 0.07, 120 s 0.12, 180 s 0.18, 300 s 0.33), but the
     output moves far from the 300 s window's: heard audio + 60 s of silence still differs by 11-24% (mean relative,
     on the heard frames), + 30 s by 16-28%, none by 40% (that one lost 6-10 points of chords). The silence counts
     twice: in the front end's GlobalResponseNorm (an L2 norm over time, silence ~80% of it) and in the conformer's
     attention. The first can be made exact (interior silent rows are identical, so their squares are added as a
     count), but it changes the output by under a point: the attention is what reads the silence. Not pursued.
   - Fewer layers: the decoder reads the last layer at 85% (`layer_weight`; layers 18-23 the rest, 0-17 ~0), so
     every layer is needed.
   - Done (7 Nov, above): FlashAttention under Linux (WSL), taken by itself: step 0.42 -> 0.36 s at hop 0.5, as
     accurate. CUDA graphs fail and one graph for the whole encoder is slower. The encoder is near the GPU's bf16
     limit. INT8 changes the numbers more than fp16 did: unlikely after the fp16 result.
   - Not tried: the per-layer CUDA graphs' failure (a layer's output overwritten by the next layer's run) is the
     usual one for chained graphs, fixed by copying each output (`.clone()`) or marking each step
     (`torch.compiler.cudagraph_mark_step_begin`). Little expected: the launches it saves are few.
7. **Shorter hop** once a step costs well under it. Measured 6 Nov (above): hop 0.5 s keeps the chords and shows them
   sooner (+6 points on screen in time) but fills the GPU. In WSL the step fills ~72% of a 0.5 s hop, under the 0.8
   duty, with SheetSage2 alone on the GPU. Done since (9 Nov, "The corrector" above): all of band mode in WSL, hop 0.5
   gives corrections ~0.35 s sooner and notes ~0.15 s later than hop 1. With YourMT3+'s compiled decoder (10 Nov):
   corrections 1.86 -> 1.47 s, notes 0.80 -> 0.92 s (median), the same trade; hop 1 stays the default.
8. **Key probe** (from the all-tasks map, 6 Nov): each step, a second short decode from the window's start with no
   prefix, keeping only its first event (key, meter, section) on the encoder output already computed: the key from
   the latest 300 s instead of the first seconds. Measured with key_eval against the 40% live / 83% whole song.
9. **Beats across steps**: find where live beats lose continuity (double-time stretches at step seams, the grid
   restarting) and keep a beat grid from step to step; measured on CMLt and tempo against the whole song.
10. Longer term: reuse the encoder's per-layer state for older audio and recompute recent frames only (approximate);
   or train a small streaming model on SheetSage2's own output (distillation).

## Looking inside the model

The full plan, with the modes and chord-role questions and the counting and listening tests that check it, is
`EXPLAINABILITY.md` at the repository root. In short, what musical information drives its answers:
- Cross-attention maps when it writes a chord or key token: which moments it listens to, how far back and ahead.
  Also answers idea 4 (attention on the padding) and how much after a change it needs to hear.
- Perturbation: remove the bass register, the drums (Demucs) or the vocals, or one pitch band, and see which chords
  change; does a minor chord's third, or the bass, decide its name?
- `model.layer_weight`: which encoder layers the decoder reads.
- Probes on the encoder layers for pitch-class content, beat position and key; logit lens on the decoder layers to
  see where a chord decision settles.
- Activation patching between two versions of the same passage (transposed, re-voiced) to find what carries key and
  chord quality; sparse autoencoders on encoder activations for musical features, as a bigger project.
- Attention weights are a hint, not proof (Jain and Wallace 2019): each finding checked by perturbing the input.
