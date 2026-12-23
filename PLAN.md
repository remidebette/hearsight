# Hearsight: plan, status and measurements

Hearsight is a set of tools to learn music composition, grounded in listening and shown visually,
where the key gives the reasons and the Tonnetz, on a hexagonal layout, is the picture to remember (README, CLAUDE.md "What
Hearsight is for"). Its listen tool, **Transcriptor**, analyses whatever plays on the PC live and shows
notes, chord, key and scale, mapped onto the Exquis layout so it can be replayed quickly. The guides,
the spec and the Exquis link grew out of it.

This file says where things stand: for each tool its status and entry points, the design that holds
and why, what was tried and dropped, the measurements that still hold (public or rendered material
only; real-song results live in the private folder's notes), what is not yet verified or heard, and
what comes next.

## Status

| Tool | State | Next (one thread each) |
|---|---|---|
| Guides (the journey of tabs, the chord moves and pad layouts guides) | Large, checked on text, numbers and pictures; first figures heard by the user (keys 1 and 2, chains' tour), the rest not yet listened to; the user's notes on the theory guide to do; the public site (entry 33) arriving with PR 16 | Rework the theory guide around its figures; the by-ear tests |
| Tonnetz game | `docs/tonnetz.html` (the Tonnetz tab, marked beta): Chapters 1 and 2, Just play, three difficulties, installable and offline (PWA); not yet heard as a whole | Review (spaced repetition), Train my ear, Chapter 3 (chord moves) |
| Composing | The sketchpad (`docs/sketch.html`, top-level tab, marked beta; `docs/sketch_music.js`): loops of up to 24 chords, from an empty start too, in sections A–H, opened from eight tabs, suggestions grouped by intention, the guide-tone line, loops for another section, the twelve-bar forms, MIDI in/out (`.mid`), Voice-led playback in six feels, a link both ways with the harmony trees; not yet heard | The by-ear pass ("Composing: from a loop to a song") |
| Transcriptor, keys mode | Live notes, beats, loop, chords, key; open items in A | |
| Transcriptor, band mode | The most measured part (scorecard, dev and held-out songs); 22 placed songs wait for a listen | Listening round and a new baseline, then accuracy |
| Transcriptor, study mode | Works on Windows and the Mac from a recording | |
| Score placer, scorecard | One tool each; the results store, gzipped, in the private folder | |
| Exquis link | Lights, key both ways, hand-over between pages; two tests on the device left | The device tests, layout snapshots, the Exquis's notes as MIDI input |
| Spec (Lean) | 34 files, 915 theorems, core Lean only, every statement pinned; the 24-note clock parked | |
| Phone apps | Android band mode live; the hand test on the Pixel left | The Pixel hand test |
| Checks | 15 quick checks; 1235 planted mistakes (1164 took about 1 h 55); #288 unnoticed | Faster planted-mistake runs, a test for #288 |

## Index: what to read for each tool

Read the status above, then only the sections of your tool (find them by their headings).

| Tool | Sections |
|---|---|
| Guides, theory code, spec | "Post-transcription logic on perfect notes" (from "Four chords in another order"; "Still open on the theory code, the spec and the guides" with the theory entries; the catalogue of chord moves; "Pad layouts"); `spec/lean/README.md`; `docs/proofs.html` ("Proved, tested, or neither") |
| Composing, the sketchpad | "Composing: from a loop to a song" (with "Can theory catch up with the songs?"); theory entry 35; `docs/proofs.html` (the sketchpad's rows) |
| Tonnetz game | "The Tonnetz game"; `docs/i18n/fr/README.md` for its French |
| Pad layouts, Exquis link | D. Display and instrument ("Still open on the keyboard's key"); "Pad layouts"; `exquis/README.md` |
| Keys mode | A. Keys mode; "Live capture + live piano notes"; "Live chords, beats, loop and key" |
| Band mode | B. Band mode; E. Models and measurement (Model habits) |
| Study mode, score placer | C. Study mode; README "The score placer" |
| Measurement | E. Models and measurement (Scorecard); CLAUDE.md "How work is done here" |
| Models | "Models considered, kept or rejected"; "Multi-instrument model comparison"; `models/sheetsage2/PLAN.md` |
| Phones | Phones ("Still open on the Pixel") |
| Repositories | "Hearsight: the split into a public and a private repository" |
| Explaining modes and chord roles | `EXPLAINABILITY.md` |

Separate plans: `models/sheetsage2/PLAN.md` (SheetSage2: findings, the live corrector, its speed) and
`EXPLAINABILITY.md` (what makes a mode or a chord's role, from labelled songs, one-note edits and the models'
insides).

## Target machine

- Windows 11, Ryzen 9 9950X, 64 GB RAM, RTX 3080 Ti (12 GB); Python 3.10, `uv` 0.12, `ffmpeg` 9.
- A Mac (Apple M2 Pro), for what runs there (README, Requirements): keys mode's piano model through
  Core ML (section [2]), live capture through a Core Audio process tap (section [1]), band mode's chords
  and beats on its GPU (section B).
- Phones (section Phones): a Pixel 9 Pro XL (band mode's two models in Chrome and in a small Android
  app); an iPhone 12, through the Mac and Xcode.

Note models run faster than real time on the CPU; the GPU leaves room for the heavier ones.

## Architecture

```
 Windows audio output (whatever is playing)
          │  WASAPI loopback capture
          ▼
 [1] Capture ──► ring buffer (mono, resampled to the model's rate)
                     │
          ┌──────────┴──────────────┐
          ▼                         ▼
 [2] Note engine             [3] Harmony engine
   sliding windows             chords, beats, loop, key
   (piano model, or            (from the notes in keys mode,
    YourMT3+ in band mode)      from BTC + Beat This! in band mode)
          │                         │
          └──────────┬──────────────┘
                     ▼
 [4] Output: live web page (chord, beats, loop, key, piano roll, Exquis pads),
             the Exquis lit over MIDI, the terminal
```

### [1] Capture: system audio

- **Windows**: WASAPI loopback through `soundcard` (`include_loopback=True`) records what goes to the
  speakers, no virtual cable. Fallbacks: `PyAudioWPatch`, or a virtual cable as an input device. Blocks of
  ~20 ms, downmixed to mono, resampled, into a ring buffer.
- **Mac**: `soundcard` has no loopback there. A Core Audio process tap (macOS 14.2+) records every
  process's output (`hearsight/mac_tap.swift`, read by `hearsight/mac_capture.py`; `LoopbackCapture` on a Mac).
  - The tap's buffers come at the output device's rate (MacBook Pro speakers: 44.1 kHz), not the tap
    format's 48 kHz: each buffer carries its rate, since an app can change it while it runs (read as
    48 kHz, a clip played 8.8% fast: C major heard as C♯ minor).
  - Permission: macOS asks the "responsible" app. Terminals without `NSAudioCaptureUsageDescription`
    (Claude Code, Terminal, iTerm, Zed) get no prompt, so `mac_tap` carries its own Info.plist and starts
    itself again as its own responsible process. Signed with an Apple Development certificate it keeps the
    access across rebuilds (signed ad hoc it asks again after each build).
  - Checked live with the synthetic clip at 20% volume: the capture is the clip (correlation 0.997); keys
    and band mode give the file's tempo, key and chords; the Exquis lit the chords (checked by the user at
    the instrument).

| Delay, keys mode live (`live_eval.py`) | Stream lag median / p95 | Wall lag median / p95 | Note F1 |
|---|---|---|---|
| Mac, synthetic clip at 20% volume | 162 / 213 ms | 267 / 324 ms (max 363) | 75.8% (the level: see B, the Mac) |
| Windows, MAESTRO piece through the speakers (`e2e_test.py`) | | 281 / 332 ms | |

### [2] Note engine: audio → notes

- **Keys mode: ByteDance piano transcription** (Kong et al., `piano_transcription_inference`), trained on
  MAESTRO: onsets, offsets, velocity and pedal, 100 frames/s from 16 kHz audio. It is offline
  (bidirectional GRU), so it runs on **sliding windows** and commits only notes older than a lookahead;
  notes from overlapping windows are merged by pitch and onset.
- **Settings (MAESTRO, `window_test.py`): window 2 s, hop 0.1 s, lookahead 0.1 s**: lag ≈ lookahead + hop
  + inference ≈ 0.23 s, note F1 96.1% against 96.4% for the whole file.
- **CUDA graph, required**: the GRUs launch two tiny kernels a frame, so eager mode is bound by launch
  overhead: a 4 s window ~160–200 ms eager, ~56 ms as a replayed CUDA graph (identical output); CPU only
  ~470 ms. The live engine uses a fixed window size and a graph.
- **Mac (M2 Pro)**, one 2 s window, median / p95:

  | Run as | 2 s window |
  |---|---|
  | PyTorch, CPU (8 threads) | 308 / 317 ms |
  | PyTorch, Apple GPU (MPS) | 771 / 802 ms |
  | ONNX Runtime, CPU, 8 threads | 197 / 203 ms |
  | ONNX Runtime + Core ML, whole model | 93 / 105 ms |
  | **ONNX Runtime + Core ML, note half** (the live engine on a Mac, `piano_engine.CoreMLModel`) | **54-58 / 61-64 ms** |

  - The live engine reads no pedal, so the Mac runs the note half only (outputs within 5e-5 of PyTorch's).
    Run without pauses a Core ML window settles at ~75 ms (p95 82 ms). Batches run well on MPS (offline
    tests), single windows do not.
  - Same notes as Windows: MAESTRO's 3 pieces, whole file 96.4%, live setting 96.2% (Windows 96.1%); note
    lag 175 / 219 ms median / p95 (`latency_bench.py`).
- Limits: best on clean solo piano; reverb and compression lower it; a band needs band mode (section B).
- Other note models measured: see "Models considered, kept or rejected".

### [3] Harmony engine: chord + key

- Keys mode: a 12-bin pitch-class profile from the committed notes; chords by template matching (maj, min,
  7, maj7, m7, dim, sus...) with the bass weighted for inversions, held against flicker; key by a profile
  over a long decaying window (Krumhansl–Schmuckler), with the scale shown as the notes to play
  (`hearsight/analysis.py`, `harmony.py`). Details and measurements: A and "Live chords, beats, loop and key".
- Band mode: BTC chords and Beat This! beats on moving windows (section B).

### [4] Output

- Web page (`--web`; FastAPI, WebSocket, one HTML page `hearsight/webui/index.html`): chord, beats, loop,
  key and scale, notes heard, piano roll, Exquis pads (section D).
- The Exquis lit from the page over Web MIDI (section D, "The physical Exquis").
- Not built: a virtual MIDI out of the notes (`mido` + loopMIDI, for a DAW).

### Source separation (later)

Demucs-type separation gives cleaner notes but needs seconds of context. Measured ("More models"):
SCNet-large is the best offline; HT-Demucs on a live 7.8 s window loses 1.2 dB on bass and takes 43% of
the GPU at a 0.5 s hop. Used offline by study mode; live, not worth it so far (B, the chord's third
from stems).

## Hearsight: the split into a public and a private repository

- **Names.** The project is **Hearsight**; **Transcriptor** is its listen tool (study mode and live mode).
  The Python package is `hearsight`, the Android app `org.hearsight.phone`; "score placer" is the name of
  `scripts/place_score.py`.
- **Two repositories.** Hearsight holds the code, the guides, the spec and tests on made-up or public
  material, and runs without private data. A private repository holds the real songs and everything that
  names or scores them. The private folder lives beside the checkout, set in `.hearsight-private` or
  `HEARSIGHT_PRIVATE` (`hearsight/paths.py`; without either, `data/`).
- **In the private repository:** per song, the labels (key, sections, chords, loop), the placed score
  (`reference.mid`, `aligned.*`, `timed.*`), its `hints.json` and `trust.json`, the capture's facts; the
  notes on real songs; the results history (`results.jsonl.gz`, gzipped at rest, each run appended as a
  gzip member), the split and the verdicts; the commit guard's private terms.
- **Local only, never committed anywhere:** the recordings, the downloaded scores and tabs (`sheets/`),
  the books, and the caches made from the recordings in the private folder's `out/` (`paths.OUT`: band
  replays, reference renders, listening files; GPU hours to remake). Worth carrying by hand to a fresh
  clone: `out/theory_papers/`, `out/learn/`, `out/pending_commits/`. Downloads (weights, datasets,
  samples, tools, rendered songs) stay in `data/`.
- **Score placer** (`scripts/place_score.py`, README "The score placer"): the placement helpers are
  `hearsight/placement.py` behind `timed_score.py`, the Power Tab converter `tools/ptb_convert/` behind
  `gp_to_midi.py --ptb`. Checked: placements remade through the tool are byte-identical to the scripts'
  own; `place_score_test.py`'s made-up song places every note once, 10 ms off at the median.
- **Next, in order:** a fresh first commit of Hearsight from a checked tree,
  private until the user says public.
- **The planted-mistake battery runs rarely (the user's choice).** `mutation_test.py` on all 1235 mistakes
  takes about 2 h on 8 copies (1164 took 1 h 55), since every mistake runs all 15 checks. Day to day: `--only` the
  mistakes a change adds or touches; the whole list at milestones or when asked. To make it faster,
  each step measured on a full run (same mistakes caught, by at least one check of the same kind):
  1. Run on each mistake only the checks that can see its file: a table file → checks drawn from what a
     full run caught (a mistake in `docs/*.html` or `hearsight/webui/*.js` needs no mypy, spec or Python
     properties; a Python one still needs `theory js`). Refreshed by each full run; a file not in the
     table runs everything.
  2. Stop a mistake once caught, cheapest checks first (per-check times to be measured), except that a
     catch by the snapshot alone runs on to the statement checks.
  3. `--changed REV`: the mistakes whose file changed since REV, the routine run before a merge or a push.
- **One planted mistake unnoticed: #288** (the layouts guide: a mode's chip or the sweep's button pressed
  again starts it over instead of stopping it): a test to add.
- **The phone apps go public with Hearsight once they work** (`phone/`: the Android app, the iPhone
  bench, the export and bench pages; no personal paths or signing keys; the ONNX files are made by
  `phone/export.py`, never committed). The user's choice: publish when the hand test on the Pixel passes
  ("Still open on the Pixel", section Phones), marked experimental until then; the licences of BTC and
  Beat This! (whose weights the export reads) checked and named in `phone/android/README.md`.
- **Open questions for the user:** a checksum and length of each recording kept in the private folder
  (a placed score is timed on one exact recording); the guides' text licence (the code's is decided: Apache-2.0,
  arriving with PR 16, theory entry 33; the guides' text could take CC BY-SA); where day-to-day work happens
  after the public repository exists.
- **Left open:** the live and song pages don't show the home line (Tagg's reading, as the theory guide
  does) yet; smplr's more natural chord changes (cause not found, section D); the Exquis key changed in
  the keyboard's menu with the Exquis app open, not tried; songs with a recording but no video (private
  notes); the next scorecard battery remakes band mode's saved notes (about 3 h) unless run with
  `--reuse`, since `songs.py` changed.
- **Listening files and ffmpeg:** a newer ffmpeg changed the MP3 start padding, so listening files made
  since sound 33 ms later throughout than older ones; both channels (recording and placed score) move
  together, so what a listener compares is unchanged, and nothing but the ear reads these MP3s
  (`listen_scan.py` reads the recording). Songs placed again since their listen: `place_score.py status`
  ("placed since").

## Roadmap by mode

One chain can't do everything: a note model built for solo piano reads drums, voice, bass and strings in a full
mix as fake piano notes. So Transcriptor has three modes that share the display and the analysis code: keys
mode (A), band mode (B) and study mode (C), with the display and instrument (D) and the models and measurement (E).

### A. Keys mode: solo piano, Rhodes, keyboard-led parts

**Status.** The piano model live (~0.25 s) → notes → beats, bars, loop, chords, key (`hearsight/analysis.py`).
`uv run scripts/live_piano.py [--file FILE] [--web] [--fast] [--log]`. Spelling from the note set heard (C
Phrygian → flats), so D♭ doesn't turn into C♯ when the key moves; provisional chords; the loop's beat 1 frozen once
found and put on a bar start from chord changes and struck bass notes (`BarTracker`); the ↺ New song button
(`/reset`) clears key, loop, bars, chord history and the model windows without reloading models (cleared within
1 s, the key back ~16 s later). Measurements: "Keys mode measurements", "Keys mode on perfect notes" (below).

**Open (keys mode):**
- End summary from the most consistent stretch of loops, not the last 4; say where the harmony became unstable
  (when the voice comes in).
- Modal vamps (tonic on the ii) shown in the relative major.
- Off-beat lock on syncopated parts without drums.
- Moving bass under a held chord: when only a new bass note arrives, count the upper notes of the last ~2 beats as
  still held (the model closes fading Rhodes notes early).
- Voice in keys mode: less weight to lone mid-register notes that change every beat (a sung line) and short
  melody notes, more to the bass, stacked and sustained notes (right-hand-only A C E read as C; melody notes
  turning G♯aug into Fm6/G♯).
- With no steady beat (fallback steps), a chord must win two steps before it is shown.
- Loop lengths above 16 beats (8-bar cycles = 32 beats in 4/4).
- Tests: a sung melody over the rendered progressions (an instrumental line is tested, `chord_test.py` melody
  style); beats with only two notes.

### B. Band mode: full mixes with drums, bass, voice

**Status.** BTC chords and Beat This! beats live and on files, YourMT3+ notes in a worker, the same page as
keys mode. `uv run --project models/band models/band/live.py [--file FILE] [--web] [--notes]` (`--notes
piano` for the piano model's notes with BTC's chords); `models/band/run.py` runs the models on files;
`models/band/replay.py` replays the display on the CPU from saved model steps (`live.py --steps`, ~5 s a
song instead of a GPU run, field for field equal to the GPU's dumps). Tests: `scripts/band_test.py`,
`band_notes_test.py`, `outline_test.py`, `ext_test.py`, `chart_eval.py`, `section_eval.py`, `midi_eval.py`,
`load_test.py`, `note_strategies.py`; the whole battery through the scorecard (section E).

**Chain.** Audio-level models built for full songs, instead of notes first: BTC (Bi-directional
Transformer for Chord recognition, ISMIR 2019; `models/band/btc`, MIT) on moving windows; Beat This!
(ISMIR 2024, `final0` checkpoint) on moving windows, giving bars; the key from the chord sequence; YourMT3+
notes in `notes_worker.py`, a separate process (YourMT3+ and BTC both have a top-level `utils` package),
fed through a pipe. One step (~0.28 s) costs ~60 ms on the PC.

**On the Mac (M2 Pro):** BTC and Beat This! on MPS (`run.py` takes CUDA, else MPS, else the CPU; CUDA
graphs on CUDA only). One live window, median: BTC 16.4 ms (MPS) / 24.0 ms (CPU); Beat This! 38.4 / 108.8 ms.
Same chords, beats and downbeats as Windows on the synthetic clip, to the 10 ms. `live.py --file` 67% of
real time; with `--notes piano` the piano model runs in a worker thread (`PianoNotes(threaded=True)`, live
only; `--file` and `--steps` stay inline and repeatable): 75-81% of real time, same notes. At 20% volume the
piano model misses quiet notes (F1 85.7% → 79.4% scaled down): the level, not the capture or the thread.
Beat This!'s checkpoint server once failed; README (band mode setup) says how to copy the file, checked by
sha256.

#### Design that holds (band mode)

- **Chords per beat** (`Display`): the beat's chord is the mean of its ~6 BTC frames' probabilities, labels
  grouped by root and triad (C, C7, Cmaj7, C6 together; the likeliest label of the winning group shown).
  Model habit (BTC): it spreads a chord's probability over its 7ths and 6ths, so another chord's label can
  come first while the chord as a whole is likelier. A label on another root is weighed by the loop's pull of
  that move (how much likelier than at random its motion follows the last change's, counted in the loops of
  1,226 public chord-label songs, to the power 0.25: ×1.39 for a 4th or 5th after one, ×0.70 for a weak move
  after one), except towards a chord whose notes the shown chord holds (`Display.pull_weights`: Cm7 → E♭
  came two beats late). `--no-probs` gives the display before the probabilities.
- **When a chord shows**: a new chord at a bar start, on beat 3 of a 4/4 bar, or after winning 2 beats; a 7th
  or 6th added to the same chord rewrites the line; the same chord without its shown 7th/6th keeps the
  shown name. Unsure beats (runner-up at half the winner or more) take the chord the song's history gives
  the beat (`--predict 16`).
- **Guesses**: at every model step, once 2 BTC frames since the last beat (~0.19 s) mostly (75%) say a new
  chord, it shows as a ▷ guess (`--early-frames 2`); a newer guess replaces a pending one; the history
  predicts a change (the latest two earlier stretches whose roots are those of the last 16 beats, agreeing
  on what followed) and shows it at the expected start of its beat, from decided chords only. The page
  shows the chord model's guess as a muted "next: Am?" hint beside the big chord; a predicted chord takes
  the big chord dimmed (dashed border) until its beat confirms it. Pads, history and Exquis lights follow
  confirmed chords only. Options kept: `--new-root-guess`, `--hold-guess` (calmer hints, a third fewer root
  changes on screen, for half a point).
- **Minor or major**: a decided major chord is shown minor when BTC's minor labels on its root have at
  least 0.15 of the major ones' probability over the beat (Model habit (BTC)), except where the scale shown
  is minor and the chord is major in the natural or harmonic minor (♭III, V, ♭VI, ♭VII: `minor_key_scales`),
  a rule a musician states.
- **No chord**: a beat BTC calls "no chord" keeps the chord shown (`Display.through_none`, `--no-chord show`
  for before) until a new one wins; the key and the history still take BTC's no chord (with the held chord
  in the history the next chord came a bar late). No ▷ N.C. guess. After 1 s of digital silence (below
  -80 dB) "N.C." at once, from the silence's start (the beat tracker gives no beats in silence).
- **Beats** (`BeatGrid`): beats at the song's usual tempo, the gap with the most *time* (within ±10%), with a
  lean towards ordinary tempos (a bell around 120 bpm, 0.5 octave wide) that only decides between speeds the
  tracker gave; beats under 0.7 of it dropped, gaps of 1.5+ filled; tracker beats between two grid beats 16
  times in a row move the grid onto them (3 in a row pulled correct grids off the beat). On rendered songs
  the beats sit where the sound is (median -2.8 ms); what is left is the metrical level and the phase.
- **Bars** (`Meter`): 3 or 4 beats a bar, each phase scored by the log-likelihood of the recent beats'
  downbeat probabilities (log(p / 0.25) on a bar start, log((1 - p) / 0.75) elsewhere, decay 0.8, margin
  0.5), a re-sync when two flags a bar apart agree. The first beat is beat 1 of a 4/4 bar until the
  downbeats say otherwise (`first_is_one`; `--bars-wait` for before); a bar of one beat is not counted
  (`min_bar=2`, Model habit (Beat This!): where the tracker adds a beat, the bar before keeps it). A 2-beat
  bar still counts.
- **Loop**: from the chords on screen (`find_loop`, as keys mode: 2–8 chords heard twice), kept while 70%
  of a cycle's beats repeat; text from the last 4 cycles per position.
- **Key**: `KeyTracker` chooses the home among keys with the same notes from a handful of beats (the first
  ~8-12 s, a 15 s lead for a switch). Left as it is (see "tried").
- **Extensions from the notes** (`--notes`, `--no-extensions`): YourMT3+ notes heard over the shown chord
  add its colour (`Display.extensions_heard`, `harmony.EXTENSION_RULES`: G7 + A → G9, + E → G13; Cmaj7 + F♯ →
  Cmaj7♯11; C + D → Cadd9; a natural 11 on a major or dominant chord is a sus chord, never offered). A note
  counts if held 0.3 s or struck twice, weighted by family (keys, guitar, synth, strings 1; winds, other ½;
  voice, bass 0), needs 30% of the chord's best-heard tone, only on frames where BTC still says the chord's
  root. Added within a chord, never removed.
- **Notes** (`notes_worker.py`): decodes the last 2.048 s, sends notes from before the newest
  0.1 s with their family. A note sounding at a window's end is sent open; later windows look
  for it (same pitch, onset within 0.1 s, same instrument preferred); 2 windows in a row without it, or its
  onset leaving the window, close it where last heard (`--close-misses 2`). The worker keeps its decodes at
  most 40% of the time (`--duty`) and reports each. The decoder step is a fixed-shape rewrite replayed as a
  CUDA graph (`ymt3_graph.py`; plain T5: 8 layers, d 512; `--no-graph` for the original loop, falls back by
  itself). Bass octave chosen by the low band (Model habit (YourMT3+), `ymt3_habits.bass_octave`).
  All pitched families but voice shown by default. Notes sent 0.1 s after their onset, decoded every 0.25 s
  (section E, Latency).
- **Page**: events carry the stream time and the roll glides (0.95–1.05× speed, never backwards, snap
  over 1.5 s); Exquis pads: the chord is a border, sounding notes fill their pad (0.9–1 by velocity, dims to
  0.5 while held, time constant 0.4 s, fades 0.3 s after the end; knobs `HOLD_LEVEL`, `ATTACK_DECAY`,
  `--fill-max`); `?perf` shows fps, pauses and the models' share of real time; ↺ New song (`/reset`) clears
  analysis, model windows and the worker without reloading models.

#### Measurements (band mode; rendered songs)

Chords and beats on the rendered band set (`render_band.py`; `band_test.py`, mir_eval; band-live is the
model runner's own live simulation, not the display). Latest run (`--systems keys band-live`):

| System | Root | Major/minor | 7ths | Beat F | Downbeat F | Keys |
|---|---|---|---|---|---|---|
| Keys mode (piano model → notes) | 92.6% | 89.3% | 85.0% | 0.75 | – | 20/20 |
| **Band, live** | **98.0%** | | 93.5% | 0.96 | 0.89 | 19/20 |

On the first set (6 songs × 2 versions) whole-file band mode scored as live (root 97.2% against 97.6–97.7%),
and live fast chords (hop and lookahead 0.25 s, chord lag ~0.55 s) cost nothing against 0.5 s (lag ~1.05 s).
Downbeats fail on a 10-beat loop: Beat This! knows ordinary meters only.

The display, 37 rendered songs (references as audio), replays of the saved steps; the current defaults
(probabilities, no bar of one beat, no pull towards a held chord):

| Setting | Root | Chord | Root right now | Change on beat | Change near | Lines / bar | Beat place | Bar number |
|---|---|---|---|---|---|---|---|---|
| before the probabilities (`--no-probs`) | 71.5 | 65.9 | 66.7 | 62.7 | 68.3 | 1.12 | 71.7 | 55.3 |
| **default** | **72.3** | **67.1** | **67.0** | **63.4** | **68.8** | **1.09** | **72.3** | **60.9** |

Later rules, same replays: the chord held through "no chord", root pooled over 37 songs 70.3 → 70.6 (60
beats fixed, 2 broken); a minor key's own major chords kept major, chord unchanged (65.2, 31 songs);
beats from the first beat, beat F +0.2 and beat place +0.2 (better, dev). Rendered key right: 65.6 (the
vote; `--no-probs` 65.9). "Root right now" (the screen at each moment, guesses included) 61.0 → 66.7 with a
newer guess replacing a pending one and the history's prediction (dev 22: +5.3 [+3.3,+7.4], better).

Beats (`BeatGrid`), 28 rendered songs, dev:

| Setting | right tempo and phase (cmlt) | also double, half, off-beat (amlt) | F ±70 ms |
|---|---|---|---|
| tempo found (by time with the lean) | 80% | 84% | 88% |
| tempo set (16 in a row) | 92% | 92% | 91% |

Notes, 12 rendered band mixes, live windows, against the arrangement's keys and bass (`band_notes_test.py`):

| Notes shown | Keys + bass F1 | Keys F1 | Junk |
|---|---|---|---|
| Piano model (keys mode) | 72.8% | 64.2% | 17.9% |
| YourMT3+, all | 74.6% | 62.1% | 16.0% |
| **YourMT3+, keyboard + bass families only** | **83.5%** | **89.2%** | **12.7%** |

(Latest run for the piano model and the kept families; the "all" row and the junk column are from the run
before, within a point.)

Keeping notes, keyboard part of 16 rendered songs (`note_strategies.py`): the current rule (lookahead
0.25 s) F1 88.0% (arpeggio songs 89.8%), delay 0.50 s, as good as the whole song decoded (87.6%); more
lookahead doesn't help; a vote of 2 windows F1 89.4% (arp 93.2%) at 1.01 s, of 3 windows 92.8% at 1.50 s
(an option: a "voted" mode).

Bass octave from the low band (11 dev songs; delay unchanged): all notes F1 60.5% → 61.2%, bass part (8 songs)
39.8% → 49.3% (scorecard: bass better, +10.5 [+2.9, +20.3]; all notes no evidence).

Notes and outlines on the page (`outline_test.py --early-frames`, 22 rendered files, the worker's own
clock): notes reach the page 0.40 s after they sound (median; p90 0.51 s), note ends 0.36 s; outlines end
0.30 s after the notes really end (p90 0.53 s). In the first second after a chord change outlines right 37.1%,
stale 20.7%; over the whole song right 38.0%. Closing an open note after 2 missed windows cut stale outline
time by about a quarter with no loss on real notes (1 window cut held notes). Earlier figures of this test
read a clock 0.24 s late and are superseded.

Chord on screen at a change, 16 rendered songs: with the mid-beat guess root right on screen 77.1% (54.6%
without), new root shown after 0.50 / 0.62 s (1.05 / 1.22 s), lines per change 1.10; with the newest-frame
guess (default) the guess comes 0.24 s after the change on rendered progressions (section E, Latency).

Extensions (`ext_test.py`, 22 files with voiced 9ths, 11ths and 13ths): ext right (frames) 53.9%, chords
with ext shown 77%, false ext 4.8%, shown after 1.26 s (median). Root, chord, delay and lines per change
unchanged.

Speed and load (`load_test.py`, band mode with `--web --notes` at real speed): band step every 279 ms (CQT
14 ms, BTC 17 ms, Beat This! 15 ms: 16% busy); YourMT3+ with the graph decoder 118-173 ms a window (390-728
eager), GPU median 10%, note model busy median 29% (the note delay's latest figures: section E, Latency). The page keeps
120 fps without pauses. Delay of `held_again` checks: 0.09 ms each.

Pianoroll clock, 60 fps replay of 30 s of events: the glide never goes back (0.98× to 1.05×; resetting on
each event went back 101 times in 1779 frames).

#### Tried and dropped (band mode)

- A vote of the notes on the chord (YourMT3+'s notes replacing BTC's chord when they fit better): lost
  roots; on the kind only, never raised the triad score. BTC hears the whole mix; a band mix's notes are
  too incomplete to overrule it.
- Note rules: a YIN pitch tracker on the low band for the bass (kicks read as notes); dropping a note that
  starts with a lower one at a harmonic interval (removes real doubled notes); moving notes *up* an octave.
- `held_again` (a held note struck again rejoined when the energy at its pitch doesn't rise, sustaining
  instruments only; Model habit (YourMT3+)): precision +0.9, recall −1.1, F1 −0.3 on rendered songs; a trade,
  not a gain: off by default (`notes_worker.py --held-again`). No state of the windows alone tells a
  re-strike from a real repeat.
- *Release* of stale outlines at a chord event (the chord comes too late to help); closing open notes after
  1 missed window (cuts held notes).
- Decided chord sooner: a 1-beat chord off the bar line when the history foresees it (no evidence,
  removed); `--hold-beats 1`, `--second-beat` (lines worse); `--minor-habit`'s scale test (replaced by the
  probabilities).
- Bars: BTC's root changes voting for the bar start (`--bar-chords`, no evidence, one switch can shift a
  song's bar count for good); trusting flags less, newest run of flags, a 2-beat shift as a faster switch,
  re-syncs on the newcomer or on strong probabilities, the loop's first chord as bar start, no pull on beats
  1 and 3 (none kept).
- Probabilities: the geometric mean of frames; the key's prior on the numerals; a stronger pull; a forward
  filter over beats (a second hold on top of two beats: changes a beat late).
- BeatGrid: gaps by time without the lean; a steady grid in tempo found; waits of 2, 4, 8 and 32, 48 beats;
  a tally of beats on and off the grid.
- The loop from the decided chords (`--loop-decided`): a chord moved back by a beat makes a 16-beat loop
  15 beats, which has no shape.
- The key: from the decided chords, from weighed notes, from a weighed tally; `KeyTracker` settings; the
  home from chord roles (section starts, durations, arrivals: on 737 public labelled songs the best plain
  rule 84%, as good as the tracker at the end but fragile: one wrong beat moves the first chord); the melody
  and the bass as a tie-break (the melody helps only read with the harmony over every key; a bass
  tie-break between relative keys is worth retesting when band mode's bass is close to the true bass).
  Same-note keys differ only in which chord is felt as rest; the literature settles it with melody and bass
  (Temperley and de Clercq 2013).
- The key from BTC's probabilities against minor songs shown in the parallel major: BTC gives the tonic's
  major chord ten times the minor's weight (distorted power chords: it hears a major third). Patch kept
  locally (`out/key_minor/`).
- The chord's third from separated stems (HT-Demucs, voice + guitar + piano + other): the separation does
  hear the third (by taking out the bass, whose 5th overtone sounds the major third), but live stems are
  less clean and rendered songs got worse (chord −1.0 [−2.4, −0.2] dev). Not worth a separator live
  (scripts kept locally, `out/thirds/`).
- Remembering a chord's extensions from the last time round (wrong when a section plays the chords plain);
  stricter extension thresholds.

#### Open (band mode)

- **Cadential sets** (an experiment, opt-in, nothing wired in): `hearsight/cadential.py` keeps the keys whose seven
  triads hold the triads heard and calls the key settled when those triads are a cadential set (Mazzola, *The Topos
  of Music*, 2002; Flieder, arXiv:2609.22975, Definition 5.3 p. 51; the five minimal sets of a major key proved in
  music-conjectures, `CadentialSets.lean`). `scripts/cadential_eval.py` compares it with band mode's key on the
  cached dumps (its per-song table stays in the private folder). Strict, it fails on the first chord outside the scale; tolerant (10%
  of the beats outside) or by majority it settles more often, but never tells a key from its relative minor or a
  mode of the same notes: at best a check on `KeyTracker`'s set of notes, or a speed of first decision, not a
  replacement.
- **The key as a path through keys** (an experiment, opt-in, nothing wired in): `hearsight/keypath.py` reads the
  chords as a least-cost path through the 84 keys of the seven modes (a hidden Markov model read by Viterbi, after
  Temperley 2007 and Raphael and Stoddard 2004), tags each chord in key, borrowed, secondary dominant, pivot or
  suspect (a likely recognition error: one P, L or R flip from a triad of the key), and keeps a change of key only
  where the new key's chords hold a cadential set. Study mode reads the whole song; live (`follow`) reads each
  chord a fixed number of beats later; it keeps the home first shown among the same seven notes unless `rethink`
  lets the tonic votes of the stretch heard overturn it (off by default). `scripts/keypath_eval.py` scores it and `KeyTracker` on labelled chords with
  keys over time (the songs' community sections, or ChoCo's partitions with key annotations: Billboard,
  Isophonics, the Rock Corpus, When in Rome) or band mode's saved chords, with planted recognition errors.
  Results on the real songs stay in the private notes. Open: a chord misheard as a near chord of the key that is
  also a borrowed chord (C minor in C major) can't be told apart by the chords alone; the repetition of sections
  (a borrowed chord comes back in every chorus, an error does not) is a cue in `Costs.repeats` (off by default).
  Arrivals on the tonic at a strong place (`Costs.arrival`, off) take the place's level (`arrival_level`: 1 any bar
  line, 2 the first of two bars, after the metre grid's strengths) and may leave out ♭VII-I (`arrival_step=0`).
  The stretch read as a loop (`Costs.cycle`, off: last chord back to the first, each landing on the tonic weighed
  by its place, the same wherever the loop is cut, music-conjectures `LoopHome.lean`), with the waiting last chord
  only when the stretch does not reopen home (`ending_open`): mean of six ChoCo and band sources, dev, whole song /
  live 16 beats, 70.4 / 63.4 off, 71.7 / 65.5 arrivals with ending, 72.3 / 65.9 cycle with ending_open. Averaging
  the inner landings (`cycle_norm`) loses that gain where beats are annotated and helps where bar lines are guessed.
  Harmonic minor keys (`Costs.harmonic`, off): the path also reads the 24 keys of harmonic minor and Phrygian dominant,
  settled against the 12 major and 12 harmonic minor keys (music-conjectures `SettlingKeys.lean`): community dev,
  with ending=2, whole song / live 16 beats 77.3 / 57.8 -> 79.9 / 62.0. The leading-tone vote for a minor home
  (`Costs.leading`, off) is flat there (77.2) and hurts band and jazz. Phrygian dominant prior 0.1 (band dev 66.2 -> 66.9).
  A root heard both major and minor, each at least a share of its beats (`Costs.third_unsure`, `unsure_thirds`), counts
  as root and fifth, so the other chords choose the home's mode: on for band mode's heard chords in the whole-song
  reading only (`BAND_THIRD_UNSURE` 0.35, `keypath_eval --source band`), a Model habit. Measured with cycle, ending and
  harmonic keys on: whole song, songs fixed and none broken on dev and on the songs set aside; live it loses (early in
  a song the shares swing: −4.8 per song on dev), and on labelled charts it costs where songs really mix I and i
  (jazz, classical: up to −5.5 on a held-out half), so both stay off.
  Band mode's beats are not always sure (Beat This! saves no probabilities: `keypath_eval.beat_sureness` reads the
  steadiness of the beat intervals and the bars of the usual length around each beat): a stretch whose mean sureness
  is under `BAND_ARRIVAL_GATE` 0.5 gets no arrival or loop votes (`Costs.arrival_gate`),
  band mode's default whole song and live, a Model habit. Live, songs fixed and none broken on
  dev and on the songs set aside (about +2 per song, not significant); whole song unchanged; labelled charts unchanged.
- A minor song shown in its parallel major, and minor chords shown major over power chords: left to try,
  the third from the melody (band mode's voice and lead notes, ~1 s late live), or a chord model with a
  class for chords with no third (a "5" shown instead of a guessed major).
- The chord held through "no chord" also holds over music with none (a drum break, voices alone) until a
  second of silence or the next chord: a rule telling such a break from a beat BTC missed, not tried.
- The beat tracker misses beats itself in quiet or drumless intros: a tempo prior (set by hand, or the last
  song's).
- **The bar after a 2-beat bar**: Beat This! flags the old and the new bar start for about its window
  (~8 s); where chords change every two beats band mode counts beat 3 as beat 1 for a few bars. Next: the
  gated switch with a test for pushed chords, and the 3/4 side of the change evidence kept out of held
  chords, on more songs with short bars.
- Tempo found is still below tempo set (80% against 92% on renders): a pulse the tracker can't hold in a
  sparse intro, a song it follows at half speed; compound and triplet feels stay at the wrong level.
- `loop_eval` scores only the loop shown at the end: score the share of time the right loop is shown.
  Section starts (known offline in study mode) are the one key cue left untried.
- Slash chords and the bass: BTC has none; a bass estimate from low-frequency chroma or the notes.
- Bars for odd meters (from the chord loop); the first ~10 s (window not full); free-tempo intros.
- YourMT3+ labels much bass as strings or keys on some songs, so the bass toggle shows little there;
  finding bass notes is the larger problem than their octave.
- Option kept: YourMT3+'s drum notes (kick on 1, snare on 2/4) as downbeat evidence for `Meter`.
- A reference chart format (bars + chords, typed by the user from a source they own) and an aligner, to score
  real songs whose charts have no bar lengths.
- 4 recordings with written chords have no saved steps (a GPU run of `live.py --steps` adds them).
- **Not yet checked by the user while playing:** whether the latest note stands out enough from the ones
  held on the pads (judged on screenshots only; knobs `HOLD_LEVEL`, `ATTACK_DECAY`, `--fill-max`).
- YourMT3+ notes in band mode: tested on `--file` runs, not yet live (on the family labels).
- `--sure-change 0.8` (an option, off by default, 2026-11-25): a new chord shown at once where BTC gives it
  0.8 of the beat (`Display.sure_new`), so passing chords on beats 2 and 4 show on their own beat. CPU replays
  (dev songs, recordings / rendered): root +0.9 / +0.3, chord +0.8 / +0.4, lines per bar 1.13 → 1.15 / 1.08 →
  1.11; no evidence yet: to re-measure on the next baseline.

### C. Study mode (offline): learn a part from a recording

**Status.** Works on Windows and the Mac. `scripts/study_web.py` serves <http://localhost:8767>, the home
page: live mode (starts band, piano-notes or keys mode and opens its page, or finds one running), study mode
(`/study`: drop an audio file or pick a capture, progress shown, then the song's page), and the songs studied
(one card per song, its latest version; grouped by scale). Steps: `scripts/study_transcribe.py` writes the
recording as MIDI (MuScriptor large, about half the song's length) and runs SheetSage2 on it (a few percent of
its length); `scripts/study_report.py` writes the song's facts (`--transcribed` for a recording; from
`reference.mid` for a song with a sheet); `hearsight/study.py` is the whole-song analysis (tempo, beats by
dynamic programming, chords as segments, key). A 40 s clip took 38 s from upload to page.

#### Design that holds (study mode)

- **Notes from the mix, no separation**: MuScriptor reads the mix directly and gave the best notes measured
  ("Models considered"), so the earlier plan (Demucs stems, then the piano model and a bass line) is
  replaced. Key, beats, bars, named sections and the chart come from SheetSage2; the chords from the notes
  under the bars, orange where the roots differ; scale and instruments' roles from the notes.
- **Data apart from the page**: `study_report.py` writes facts only (`<private>/out/study/data/<song>.json`,
  `DATA_VERSION` 1, ~160 kB: notes, chord changes, beats, bars, sections, recurring chords, the loop, notes
  outside the scale, roles, the check against the sheet's or notes' chords). The page draws them. Opening a
  song (`/song?name=`) never runs the GPU: missing, older-format or stale data is remade on the CPU first
  (0.6 s for a 5-minute song).
- **One view**: the study page is the live page in song mode (`/player?page=`), fed the whole song from
  `<page>.timeline.json`; the recording's audio element keeps the time; the cursor at 30% of the roll; the
  sections are the seek bar; one transport plays the recording, the notes (synth, families ticked) or both.
  Pointing at any chord shows it on the Exquis.
- **Short songs**: a song too short to show a tempo is scored on the tempos it holds twice, else keeps the
  120 bpm prior (cases in `theory_props_test.py`).
- **Pads in song mode**: placed from the whole song: the bottom-left pad on the note that puts the most notes
  of the ticked families on the 40 semitones the pads show, the tonic first within 0.5%, then the most
  centred; placed again when a family is ticked. Most songs span more than the pads (32 to 74 semitones). The
  pads' drawing (tonic fill, chord border, altered notes, the pitch arrow, the move buttons): section D.
- **Plays from YouTube** (a capture can't be shipped, its official video can): the IFrame Player API (no key)
  wrapped in `YouTubeAudio`, an adapter with the audio element's surface, so the replay code is the same.
  Per song `youtube.json` `{"id", "offset"}` (private; saved by `POST /api/youtube`, refused from another
  site's page). Lining up by taps on beat 1 (B key; taps agreeing within 0.15 s averaged), ±50 ms and ±1 bar
  nudges, "first note here". The page's clock eases toward the player's reports, never back while playing
  (measured: 1.000× the video, within 1 ms). Video panel above the chord panel, or beside it from 1400 px.
  - YouTube's terms (developer policies, required minimum functionality, API terms, IFrame reference), and
    what the page does: nothing in front of the player; at least 200×200 px with YouTube's own controls;
    only cue, play, pause, seek, speed and mute; never downloaded, cached, captured or analysed (the
    analysis stays from the user's own capture or charts); no playback the user didn't start (`autoplay=0`,
    cued only); the Referer kept and `origin` passed.
  - Open through the player's API: pause, seek, loop a passage, speed 0.25× to 2×, mute, recording the user's
    own MIDI or microphone while the video plays. Closed: recording, downloading, caching, separating,
    changing or analysing the video's sound, hidden or background play. Services were stopped over exactly
    that (a converter, a downloader, chat bots, a modified app). Other players have the same limits (Spotify,
    Apple MusicKit, Deezer, SoundCloud). Audio that may be analysed: files bought without copy protection, a
    CD the user owns, open-licence music, public-domain classical, teaching multitracks (study only); it goes
    through the study page's own upload.
  - If the page is ever public: a privacy policy naming the YouTube API Services with Google's privacy
    policy, a link to YouTube's Terms of Service, each video's Made For Kids status (needs the Data API, a
    key); the YouTube Branding Guidelines are not read yet.
- **Falling notes** (asked, as Synthesia does): **Across** or **Falling** beside the roll (`rollView`). The
  keys' places are one shared function (`keyX`, `keyWidth`) for the strip and the road; a plain perspective
  (5 s at the top edge at 0.45 of the hit line's size; 10 s at 0.3 was too crowded). Live mode keeps the roll
  across (the notes to come aren't known). About 0.15 ms of script a frame on 4000 notes.
- **⧉ Pop out**: the chord panel element itself moves to an always-on-top Document Picture-in-Picture window
  (Chrome and Edge 116+, Firefox 151+, not Safari: hidden without the API) and back when it closes; `$` looks
  in the page, then in the window, so update code is unchanged. Size remembered (`popoutSize`). Tooltips,
  document clicks and keys work in the page, not in the window.
- **Secure page**: the pop-out and Web MIDI need one: `http://localhost` is, the PC's home-network address
  isn't. **Live mode from a phone**: `study_web.py --host` also listens on the live pages' ports (8765, 8766)
  at that address and relays each connection to the live tool on localhost (which also reaches band mode in
  WSL). The phone gets no MIDI or pop-out.
- **On the Mac (16 GB)**: SheetSage2 on MPS in float32 (bf16 on CUDA only); `models/sheetsage2/run.py`
  computes attention in blocks of 256 query rows on MPS (MERT2's 300 s window took ~15 GB) and caps MPS
  memory at half its default: 11.2 s and 4.6 GB for the 31 s clip (Windows, CUDA bf16: 3.1 s, 3.3 GB).
  MuScriptor small gives the same notes as Windows (9.5 s, Windows 3.4 s); the large model (5.5 GB) is
  fetched from the upload page.

#### Checks (study mode)

`scripts/page_test.py` parts `youtube` (43 cases: links, tap and bar maths, the adapter on a fake player),
`falling` (25 cases), `popout` (33 cases on a fake `documentPictureInPicture`); planted mistakes for each in
`mutation_test.py`. The pop-out: a real window opened in headless Firefox (WebDriver BiDi); tried by hand in
Firefox on the PC with the Exquis output working. First check of the pages in Firefox: no script error.

#### Open (study mode)

- **Not tried by hand yet:** the pop-out in Chrome or Edge (the built-in browser pane refuses the window).
- **Not yet tried:** live mode from a phone through the relay, and the relay with a real live tool (checked
  with a stand-in only).
- SheetSage2 on the Mac against Windows: boundaries up to 0.4 s apart, one beat fewer, one late chord;
  probably float32 against bf16 in a step-by-step decoder, not tested.
- HTTPS on the home network (a local certificate) would bring MIDI and the pop-out to other devices: not done.
- YouTube: lining up by itself (it would need the video's sound); a link for a song from a sheet.
- Falling view: the corrector's line under a rewritten chord (across only), pointing at a chord name to see
  it on the pads, a vertical drag.

### D. Display and instrument

**Status.** One live page for keys, band and study mode (`--web` on `scripts/live_piano.py` and
`models/band/live.py`, song mode through `study_web.py`; `hearsight/webui/`): chord with its numeral and
the notes off it, beat in the loop or bar, chord history, loop, notes heard, tempo, key and scale, piano roll
(across or falling), 88-key strip, the on-screen Exquis in `<instrument-panel>`, pause and look back over 10
minutes, ⧉ pop out. The physical Exquis is lit from the page ("light my Exquis"), its key synced both ways
("key on my Exquis", "key from my Exquis"), its note layout read. Checks: `scripts/page_test.py` (its
parts), `guide_page_test.py`, the Vitest tests under `npm_test.py`.

#### Design that holds (display)

- **Server and page**: standard library only (HTTP with Server-Sent Events, events built in `events.py`);
  light and dark themes. Events carry the stream time; the page glides its clock (section B). Layout: on
  computer screens the Exquis view on the right at full height, the chord above the notes on the left;
  phones keep a stacked, scrolling layout.
- **The Exquis layout**: 61 pads in 11 rows of 6/5, pad 0 at the bottom left; right +1 semitone, up-left +3,
  up-right +4, two rows up +7 (the user guide V2.1; pad numbering of github.com/jackmau/Exquis). Checked on
  the device: the bottom row has 6 pads (the manufacturer's Ableton script numbers the rows 0–5, 6–10, 11–16
  … 55–60) and the intervals are as drawn. Pad 0's note is the device's own setting, readable from its
  Snapshot. Rotation 0°, 90°, 180°, 270° (names stay upright).
- **Pads' marks**: the key's tonic filled on every pad as on the instrument; scale tinted; the chord as a
  border, outermost (thick on the root, dotted on a chord note outside the scale); sounding notes fill their
  pad (hand colour, orange stripes outside the scale); altered scale notes with an amber line while in the
  chord or sounding; a chord pointed at dashed in magenta, its notes on every pad. One pad per sounding note:
  the one nearest that hand's focus, kept while it sounds; its other pads at 25% ("Repeated notes: all pads"
  for all). A note below or above the pads lights the octave button in green. An arrow beside the pads points
  the way pitch goes up; buttons move the notes by an octave, a 5th, a 3rd or a semitone, each arrow pointing
  where the notes go on the pads.
- **Bottom-left pad, live** ("follow the song", on by default): placed once when the key is committed, in
  the octave that puts the most notes played on the pads (within 5% of the best, the one centring the median
  note); a key change moves it only when the new scale has other notes (a relative or another mode only
  renames degrees); the octave changes only when under 85% of the notes are on the pads and another octave
  holds 10% more, for 20 s. When the keyboard is connected, the page follows the device's layout instead.
- **Stable tonality** (`KeyTracker`, two levels): an estimate re-scored every beat; the tonality shown,
  committed after 8 s of music once the estimate held 3 s, changed only if another key leads by 0.1 for 15 s
  without interruption, so borrowed chords don't move it. The note set and the spelling are frozen with it.
- **Scales** (`hearsight/scales.py`): 28 candidates on the tonic (the 7 modes; minor + leading tone; minor +
  raised 6th and 7th; harmonic and melodic minor; Phrygian dominant, Lydian dominant, Mixolydian ♭6, Dorian
  ♯4, harmonic major, double harmonic, Hungarian minor, altered, Locrian dominant; major and minor pentatonic,
  blues, major blues; whole tone and the two diminished scales). Score: note share inside minus outside, minus
  a penalty per scale note never heard (weighed by how much music was heard), minus a cost for how unusual the
  scale is, after taking off transcription noise (from the 3 least heard notes). The "+ leading tone" sets
  need both 7ths heard. The tonic is the key's, or the home chord's root when the music starts and stays on
  it 1.5× more than on any other (E Phrygian dominant).
- **A minor key shown as natural minor, its other notes added beside it** (asked): `scales.shown` shows any
  scale of the minor family as natural minor's 7 notes, the chosen notes it lacks *added* with their role
  (`theory.note_role`: G♯ "leading tone", F♯ "raised 6th" in A minor) and the form they lean to
  (`scales.leans`: "with G♯ (leading tone, as in harmonic minor)"). What is chosen doesn't change, so the
  scorers (which read `KeyTracker.choice`) don't move. Key event fields: `scale` (7 notes, what the keyboard
  gets), `added`, `altered`, `leans`, `choice`. The added note's pad is outlined dashed. The chords listed with
  the key (`modes.key_triads`) are the scale's 7, plus V and vii° with the leading tone. Spec: `Keys.lean`
  (`minorFamily`, `addedRole`, `shown`, `leans`), table `shown.tsv`.
- **Spelling**: flats or sharps from the nearest key signature; every note outside it as its degree above
  the tonic (`scales.spell`): the raised 7th of a minor key is a 7th (F♯ in G minor), raised 3rd and 6th are
  naturals, borrowed notes flat degrees, the raised 4th ♯4, the blues scale's ♭5, a half step above the tonic
  ♯1 in major and ♭2 in minor; a slash chord's bass as the chord tone it is (Emaj7/D♯). A chord's root is on the letter
  of its numeral's degree (`KeyTracker.names_for`): D♭7 (♭II7) but C♯dim (♯i°) in C.
- **The chord in the key**: each pad shows its degree (*Labels*: names and degrees by default), the chord its
  Roman numeral (`hearsight/theory.py`); a chord leaving the scale gets its reason (the minor key's dominant,
  borrowed, Neapolitan, diminished passing, "probably V of x" since the next chord is unknown live).
- **Off the chord** (`hearsight/offchord.py`, a "harmony" event): notes heard over the shown chord that are
  not in it, with degree and role (`theory.note_role`); never changes the chord shown. A note is listed once
  struck twice within the chord, counted 0.3 s after it is struck (the next chord's notes arrive a beat
  before the display changes).
- **Hands** ("colour by hand", `assignHand` in `index.html`): two hand positions follow the playing; notes
  struck within 40 ms split as a group (each hand within a 10th, left below right); a single note prefers the
  hand that played within a 5th in the last 0.35 s.
- **Note lengths in the roll**: the roll ends at the known time (now − the median delay of the last 60 starts
  and ends, eased), so a sounding note isn't drawn 70% too long then snapped back.
- **The replay's notes play when the page is hidden**: `queueNotes` gives the player each note up to 1.5 s
  (`QUEUE_AHEAD`) before its time on the audio clock; `stepPlay` runs every 250 ms from a worker as well as on
  frames. MIDI output gets each note at its time only (a Note On timed for later can't be taken back on pause).
- **Pause and look back**: 10 minutes of notes and chords kept; while paused the chord panel, the Exquis and
  the strip show the roll's right edge; dragging replays the strikes. 0.09 ms a frame with 8000 notes.

#### The physical Exquis

- **Source**: the manufacturer's *Developer Mode MIDI specification* (the Exquis Resources page; the API of
  their Ableton Live script), checked against their Ableton Live Remote Script V1.0.7 (read, not copied).
  Firmware 3.1 on the user's keyboard (the key sync was built on 3.0.0 and retested on 3.1).
- **Two ways to light pads**: (1) *plain MIDI*: Note On/Off on channel 1 lights the note's pads on the
  device's own layout, which it places itself, the pads playing normally; one green only (velocity, channel,
  aftertouch, pressure, CC1 and CC74 change nothing), so it can show the chord's notes but not root, scale or
  next chord. (2) *Developer Mode*: SysEx `F0 00 21 7E 7F id … F7`; setup `00 mask` takes zones (01 pads, 02
  encoders, 04 slider, 08 up/down, 10 settings/sound, 20 other buttons; `00` leaves); taken pads send only
  channel 16, no velocity or pressure. `04` per-pad colours, `05` tempo for pulsing, `06` root, `07` scale
  number, `08` 12 degrees, `09` Snapshot (255 bytes, undocumented: an 11-byte header, then pad 0–60 as `note
  R G B`; header byte 5 is the layout slot). Mask `20` alone leaves the pads playing and lets the device's own
  scale display show a key sent from outside (`06` + `08`; the root is a display setting, the notes under the
  fingers don't move). No keep-alive.
- **Port**: with the Windows MIDI Service the port is shared with the Exquis app (no loopMIDI); Chrome's Web
  MIDI opens it on `localhost` beside the app. The built-in browser pane refuses Web MIDI: checks need Chrome.
- **Snapshot facts**: Up/Down moves all 61 notes by ±12. A written snapshot (notes and colours) is read back
  exactly and plays, but the colours stay on their pads (the device doesn't redraw the scale), and
  **Transpose drops it** at once for the stored layout: a written layout is temporary; a layout meant to stay
  (the Tonnetz) belongs in the Exquis app as a stored layout (the keyboard holds 8, chosen on the keyboard:
  hold the second bottom button and turn the third encoder). While the Exquis app runs it pushes its own
  layout and key to the keyboard (the Snapshot shows them), while the Gets (`06 07 08`) still give the
  keyboard's own key. So the page reads the key from the Snapshot's colours: tonic `7e 5f 40`, scale `57 23
  67` (cosine ≥ 0.98, any brightness; measured on firmware 3.1 only). Outside Developer Mode the keyboard
  answers nothing. The keyboard's scale numbers are its own reorderable list: the page sends back only the
  number reported, never its meaning.
- **The menu belongs to the host in Developer Mode** (as in the Ableton script): it opens on a key of its own,
  reports each change, and on closing puts back every part the host doesn't send again. So while the menu is
  open its zone is taken (`04` / `05`), nothing asked, its reports kept; once it closes the whole key is sent
  ("echo like Ableton", the user's choice), then read again.
- **Built** (`hearsight/webui/exquis_link.js`, the only code that talks to the device; Keyboard chooser in
  More settings: automatic, one by name, or None):
  1. "light my Exquis": Note On/Off on channel 1 for the notes sounding (only changes, every 30 ms on a timer
     and on each note received); a chord pointed at lights all its pads; all off when switched off and at
     start. Delay on a `--file` run: notes a median 0.13 s (p90 0.18 s) after their onset.
  2. "key on my Exquis" (page → Exquis): mask `20`, the device's key read, `06` + `08` sent when the key
     differs from the last sent; on leaving what was read is put back, then `00`; Refresh (`03`) answered with
     the mask and key. `exquisKey` `true`.
  3. "key from my Exquis" (Exquis → page, `exquisKey` `"exquis"`): reads root, degrees and Snapshot on
     entering, on each Refresh and every 2 s; the scale named from its notes (`scales.named`, `theory.js`
     `scaleName`, `keyOfScale`); the guides take it in their chooser (`GuideExquis.onDeviceKey`).
  4. The note layout from the Snapshot (`followDevice`): the page takes the layout whose steps give every
     pad's note (the Exquis layout or the tilted Tonnetz, pad 0 on the keyboard's note), greying out the
     settings the keyboard decides; another layout leaves the user's settings with a note giving its steps.
  5. **One page drives the key**: pages at one address share a BroadcastChannel; a page turning a key switch
     on tells the others, which step aside without a message to the keyboard and hand over the keyboard's own
     key they kept. Pages at other addresses don't hear each other.
- **Considered**: jackmau/Exquis (unofficial SysEx for firmware 1.1, kept for its pad numbering); the Exquis
  app (no way for another program to feed it); a DAW in between (only if the user plays through it); the
  official Live script and the page can't drive the device at once.

#### Still open on the keyboard's key

Code: `exquis_link.js` (key from my Exquis, the menu, the hand-over), tests `page_test.py` keyread and handover.

"play from my keyboard" (guides only): the notes held on any MIDI input, to the page (`exquis_link.js` hear,
`panel_host.js` pb-hear, `guide_exquis.js` played: sounded, shown, named, the event "guide-keyboard"; the Start
page lights them). Test: `scripts/keyboard_notes.test.mjs` (stand-in Web MIDI). Not yet tried on a device; open:
the sustain pedal, the live page.

*Tests the user still has to do on the keyboard* (Chrome, the app's pages at one address,
`http://localhost:…`):
1. The menu **with the Exquis app open**: key from my Exquis on, the root then the scale changed in the
   keyboard's Settings menu, closed; what the pads, the app and the page's "key from your Exquis: …" show at
   once, after 5 s, and after switching off. Kept everywhere: mark it tried; back to the app's key: the app
   sends its key over the menu's (then decide who wins).
2. **The hand-over on the device**: two guides open, key on my Exquis in the first, key from my Exquis in the
   second: the first says it was switched off, the keyboard shows its own key again (not the first page's), a
   key changed in the menu stays; then the other way round, and each switched off in turn (the keyboard's own
   key back at the end).
3. **Key on my Exquis on the device** (page → Exquis: built and tested on a fake device, retested in Python on
   firmware 3.1, not from the page): the SysEx prompt, the scale lights on a key other than C and on a mode,
   no flicker on each beat, its own key back when off or closed, kept through the Settings menu, whether the
   device echoes our `06`/`08`; the Keyboard chooser finding "Exquis 2" out and "Exquis 1" in.
4. **The note layout followed from the device** (`followDevice`): not tried on the device; the colours and
   the header (slot) are read but not used; pad 0 below C0 shows in no menu.

*Not covered by tests*: the hand-over on coming back from the browser's back-forward cache (pageshow); a
page with its key off receiving a claim.

*Ideas, not started*: why the menu opens on D one day and C another (maybe the last root a host sent; then
send the key read before the menu opens); a hand-over across addresses (through the app's server instead of
the browser's channel); in key on my Exquis the page's key overwrites a change made in the keyboard's menu by
design: ask the user whether the page should take it instead; the guides take only the tonic and major or
minor from the keyboard's scale, so a scale with both 3rds or none shows as major there.

*Other device steps* (each on the user's go-ahead, since it is their instrument):
- Per-pad colours and the page's moves through the Snapshot (read once, then rewrite notes and colours):
  measure resend speed and whether a write while notes are held cuts them first; whether it survives the
  device's menus, power off, or a later `06`/`08`; restoring a saved Snapshot (the write) not tried. Full pad
  takeover only for a "watch" mode without playing.
- Mirror the page: scale dim, chord tones bright with the root apart, the next chord pulsing with the tempo.
- Delay: chord event to message sent, messages per second, the LEDs at chord changes on a fast song; "light
  my Exquis" not yet measured live from the PC's output.
- Layout snapshots of known layouts on the firmware that stays (bytes may differ between versions).
- The Exquis's own notes as MIDI input to the pages.
- Open questions: what the user plays the Exquis into (the Exquis app, a DAW, a soft synth).

#### One instrument panel (D, the panel)

The panel owns the talk with the hardware and the pages talk to the panel, not to the keyboard; other
instruments may come (a piano, a fretboard), each with its own layout: what they share is positions that each
hold a note, and the same marks. Built: `<instrument-panel>` (`instrument_panel.js`, a Lit element) hosting
`<exquis-view>` (`exquis_view.js`; drawing in `exquis_pads.js`), its keyboard part `panel_host.js`
(`panelHost(view, {store, link, doc})`), the link `exquis_link.js`; messages in: `key`, `chord`, `pointed`,
`held`, `sounding`, `hands`; events `settings-change`, `pad0-move`, `shape-change`; the view contract (what a
`<piano-view>` must take and do) in the panel's docstring. The settings are one set for every page
(`exquisLights`, `exquisKey`, `exquisDevice`). The guides do not light a chord pointed at (pointing over
figures would flicker the keyboard); the live page does. The pop-out window builds its own copy of the chord
panel (Lit's shared stylesheets can't move between documents), mirrored by a MutationObserver (`popMirror`).
One sound module (`sound.js`, `SoundPlayer`) for the live page and the guides; one `theory.js` (section on
theory code). Left: a piano view, to prove the split on a second instrument (its black and white keys depend
on 12 notes and say so).

#### The front-end stack

Chosen (a survey of the ways to write web components and the libraries): **Lit 3 custom elements for the
views** (properties in, events out, no music logic) over **framework-free ES modules for the logic** (theory,
layouts, the Exquis link, sound, the panel's messages), types from JSDoc checked by TypeScript (`checkJs`), so
the files run as they are in the browser and in Node; Vitest with happy-dom; Lit from a local copy through an
import map (no CDN); Vite only to publish a guide as one file; theming by `tokens.css` and documented
`::part`s.
- Why web components: written once, used from any page or framework (Custom Elements Everywhere: 100% for
  React 19, Vue, Angular, Svelte, Preact, Solid). Why Lit: the reactive redraw plain Custom Elements lack,
  about 6 KB, no compiler.
- Not chosen: plain Custom Elements (redraw by hand); Catalyst (no rendering); µce / uhtml (one author,
  stale); Enhance (Node server); Stencil, FAST, Atomico, hybrids, Mitosis and frameworks compiled to elements
  (a runtime in each element); app frameworks (components tied to them).
- Libraries: adopted Lit (BSD-3), TypeScript, Vitest + happy-dom, Vite + vite-plugin-singlefile, the Custom
  Elements Manifest analyzer, **tonal** (MIT) in the tests only as a second opinion on the 12-note tables (the
  theory stays the spec's copy). Maybe later: WebMidi.js or JZZ, Web Awesome or Lion, Open Props, svguitar,
  VexFlow / OSMD / abcjs, xen-dev-utils (a check for 24-note tables), Playwright and Storybook (large
  downloads: ask first). Rejected: WebAudioFont (GPL-3.0), soundfont-player (stale), Tone.js (too much unused),
  html-midi-player, the piano and piano-roll components found (stale, 12-only or React-only), GPL fretboard and
  hex-keyboard apps, Microtonal Fabric (CC BY-SA, an app), Verovio for now (LGPL, 28 MB), teoria (abandoned),
  Shoelace (archived), Material Web (maintenance mode), Carbon (telemetry), design systems of their own. No
  reusable Exquis or Lumatone web component exists.
- Module files don't run from a page opened from disk, so a guide is read through the app or
  `scripts/guides.py`, or as its single-file build.
- tonal agrees with `theory.js` but for convention (♯ ♭ against # b, `C` against `CM`, numerals by case, and
  12 spellings where ours writes one row per key: G♭ major's fourth B where tonal writes C♭, B Lydian with flats).
- Dependencies pinned exactly to versions out at least two weeks (`npm install --save-exact --before ...`);
  `node_modules/` ignored; `npm_test.py` fails when the tools are missing or not as pinned.

Steps (each its own commit with the quick checks; tests find code by its place, so each move updates them):
1. ✅ `package.json`, `tsconfig.json`, Vitest.
2. ✅ `theory.js` and `util.js` as ES modules; tonal as a 12-note cross-check (`theory_tonal.test.mjs`).
3. ✅ Lit 3.3.3 local through an import map (`scripts/vendor_lit.mjs` → `hearsight/webui/vendor/lit-core.min.js`,
   15.6 kB, with its licence; `vendor_lit.test.mjs` rebuilds and compares).
4. ✅ `<exquis-view>` (`exquis_view.test.mjs`; `tsconfig.views.json` checks the views without `strict`).
5. ✅ The Exquis link and `<instrument-panel>`; the pop-out builds its own (`instrument_panel.test.mjs`).
6. ✅ `sound.js` as a module, a smplr trial behind it (`engine: "smplr"`, `?sound-engine=smplr`, off by
   default; `vendor/smplr.min.js`, set to the Fluid R3 GM file, never its CC BY-SA default kit).
7. ✅ Design tokens (`hearsight/webui/tokens.css`: the app's palette, 31 tokens; the guides', 27, on `<html
   class="guide">`; two fonts; custom properties, not `light-dark()`, since canvases read the values) and the
   elements' manifest (`custom-elements.json`, committed, kept current by `manifest.test.mjs`). A token's value
   changed by mistake is caught by no check: compare computed looks by hand.
8. ✅ A single-file build per published guide (`npm run guides`, `scripts/build_guides.mjs`, Vite +
   vite-plugin-singlefile; `build_guides.test.mjs`): linked stylesheets and classic scripts put inline, the
   modules bundled through `docs/guide_modules.js` and `GuideTheory.provide`, Vite's CSS minifier off (the
   built page is the source but for that). **The samples stay beside the file** (`sounds/<name>.js`, about
   1.2–1.5 MB each, loaded only when played); without them the page fetches the soundfont's site, else plays
   the synth. Built guides opened from disk in Chrome: modules taken, figures and panel drawn, samples loaded,
   no console error.

Later: the piano, falling-notes and fretboard views, Playwright, a component catalogue, an npm package.

The smplr trial, measured in the browser pane (electric piano, median of 6):

| | ours | smplr |
|---|---|---|
| instrument ready and a chord's three notes decoded, not in the cache | 36 ms | 59 ms |
| the same, from the cache | 14 ms | 45 ms |
| every note decoded (88), from the cache | 38 ms | (decodes all at load) |
| `play()` of a three-note chord, the call | 0.2–0.5 ms | 0.4–0.8 ms |
| its start against the context's time (ahead 0) | 0 ms | 0 ms |
| added to the page | 0 | 26.4 KB (10.1 KB gzip), only when asked |

Both start a note at the same scheduled time; smplr is slower to load, larger, and makes the AudioContext
before a tap. **Our player stays the default.** The user's answer by ear (the chord moves guide): "changing
chords feels subtly more natural with smplr". Cause not found: the release on a chord change is the same
linear fade in both (read in smplr's code).

#### Measurements (display)

Scales and keys (`scripts/scale_test.py`): synthetic songs in each scale and the cases that matter 33/33
(hold with transcription noise up to 2.4% a note); progressions fed to `KeyTracker` 8/8 (G F C G → G
Mixolydian; a flamenco vamp → E Phrygian dominant; Dm A7 → D minor with C♯ added; Cm F → C Dorian; Am Dm E7
→ A minor, chosen harmonic minor; Am F C E and Am G F E → A minor + G♯); 9/9 shown cases with the form leant
towards. Rendered progressions with the stable tonality: key right 35/36, 0 changes after the first commit.

Off the chord, noise listed (`scripts/offchord_test.py`, keys mode on rendered progressions where only chord
tones are played; 40 chords shown):

| Rule for a note to be listed | Noise listed per chord | Chords with a false note |
|---|---|---|
| struck once | 0.73 | 15/40 |
| struck twice within the chord | 0.28 | 10/40 |
| twice, or once and held 0.5 s | 0.33 | 12/40 |
| **twice, counted 0.3 s after it is struck (default)** | **0.08** | **3/40** |
| twice, counted 0.6 s after | 0 | 0/40 |

0.6 s would cut late notes further but keeps a third as many notes and shows them later.

Hands, generated two-hand patterns, 20 runs each, chord notes in random order:

| Pattern | Notes on the right hand |
|---|---|
| Melody over broken chords | 100% |
| Block chords over bass octaves | 100% |
| Left-hand chords at C3, melody from C4 | 99.8% |
| Right hand alone, scales over 2 octaves | 100% |
| Left arpeggio up to E4 under a held A4 C5 E5 | 100% |
| Hands crossed (left above right) | 0%, as expected |

#### Open (display)

- **Not yet checked by the user**: whether the latest note stands out enough on the pads (section B).
- Not checked: a tab really hidden for over 5 minutes (the replay's notes); a real Picture-in-Picture window
  from a script's click (the browser pane opens none; checked on a stand-in and by hand in Firefox); the panel's
  switches turned on against a device from the guides; the song page's on-screen Exquis redrawn for a key; a
  built guide published on a real host; Safari and Firefox for the guides and the sound; by ear: the shared
  player's levels and voices (a decoded note is now resampled at play time), clicks at note ends, the loudness
  match of smplr's velocity mapping; a real MIDI synth on the player's MIDI output.
- smplr's more natural chord changes: cause not found (see above).
- Added notes "others when relevant" (the ♭2 of a Phrygian colour, blue notes) need a rule measured on songs;
  a third pad colour on the keyboard for added notes; the line-cliché reason for Am(maj7)'s G♯
  (`theory.outside` has none).
- Off the chord over a pentatonic scale counts the key's 4th and 7th as outside; band mode's off-chord
  (needs `--notes`) checked for wiring only, not measured.
- Hand separation, if the heuristic isn't enough (starting points, not checked): PM2S (Liu et al., ISMIR
  2022), Nakamura et al.'s merged-output HMMs, the PIG fingering dataset, Hadjakos et al. They work on MIDI,
  after the piano model.
- HTTPS for the pages opened from another device (`study_web.py --host`): a local certificate or a tunnel's
  serve; not started.
- Virtual MIDI out to a DAW.
- YouTube videos still to find for study songs that have none, and the ones whose video may be another
  version (private notes).

### E. Models and measurement

#### Model habits

Corrections that make up for one model, not facts about music. A replacement model is measured without
them, and keeps only those it needs. In the code: `<model>_habits.py`, or marked "Model habit (name):" where
they live.

| Model | Habit | Correction | Where | Without it |
|---|---|---|---|---|
| YourMT3+ | names a bass note an octave high (its second harmonic) | the low band moves it down | `ymt3_habits.bass_octave` | `notes_worker.py --no-habits` |
| YourMT3+ | cuts a held note anew in each window: a later window ends it and starts it again, or moves its onset into the newest audio (a held chord comes out as repeated chords) | measured, not kept: a new note of a sustaining instrument whose pitch was heard sounding up to 0.25 s before is not sent unless the energy at its pitch rises after the onset | `ymt3_habits.held_again` (`notes_worker.py`) | off by default; on with `notes_worker.py --held-again` |
| YourMT3+ | renames a note's instrument between windows | an open note is found again by pitch and onset, the instrument only preferred | `notes_worker.py` | the open-note matching |
| YourMT3+ | singing voice as programs 100/101 | read as voice | `notes.family` | its own vocabulary |
| Beat This! | switches to double or half tempo for a while | one steady period, the speed heard longest | `BeatGrid` | beats as they come |
| Beat This! | downbeat flags come and go, or fall on beat 3 | the meter and bar start that explain the flags best (by default its downbeat probabilities) | `Meter` | bars at each flag |
| Beat This! | adds a beat now and then, then its flags put the bar back: a bar of one beat | a bar start less than 2 beats after the last one counted isn't counted (the bar before keeps the beat) | `Meter(min_bar=2)` (Display, with the probabilities) | every later bar number one ahead |
| BTC | hears a 7th or 6th on some beats and not others | the same chord keeps the name shown | the chord display in `live.py` | a line for each change |
| BTC | names some minor chords major | minor where its minor labels on the root have 0.15 of the major ones' probability over the beat, not, in a minor key shown, its own major chords (♭III, V, ♭VI, ♭VII of natural and harmonic minor) (default); or, with `--no-probs --minor-habit`, where the scale shown and some of its frames say so | `Display.minor_from_probs`, `Display.minor_in_key` | `--no-probs` |
| BTC (band mode's chords) | hears a minor home chord major on some beats | in the key path's whole-song reading, a root heard both major and minor, each at least 0.35 of its beats, counts as root and fifth | `keypath.unsure_thirds`, `BAND_THIRD_UNSURE` (`keypath_eval --source band`) | `--cost third_unsure=0` |
| Beat This! (band mode's beats) | its beat grid drifts and bars come and go in places, so arrivals on strong places are guesses | no arrival or loop votes in a stretch whose mean beat sureness is under 0.5 | `keypath.BAND_ARRIVAL_GATE`, `keypath_eval.beat_sureness` (`--source band`) | `--cost arrival_gate=0` |
| BTC | says no chord on beats where the band plays | the shown chord held through them; the predictions' history takes them as no chord (default) | `Display.through_none` | `--no-chord show` |
| BTC | spreads a chord's probability over its 7ths and 6ths (another chord's label comes first while the chord as a whole is likelier) | the beat's labels grouped by root and triad, the likeliest group wins | `Display.vote` | `--no-probs` (the label most frames name) |
| SheetSage2 | an early guess, once in its prefix, steers what follows ("no chord" or a chord's quality can last the whole song; whether it locks depends on when the steps fall) | events join the prefix 8 s after their moment; the lane is shown from re-decoded ones at 0.35 s | `live_worker.py --commit` | `--commit` equal to `--look` |
| SheetSage2 | a run of "no chord" in its prefix brings more "no chord" | "no chord" left out of the prefix, still shown | `live_worker.without_n` | the prefix as committed |

#### Scorecard

Every measurement goes in one local store (`hearsight/results.py`, the private folder's
`results/results.jsonl.gz`: commit, run label, test set, song, mode, area, metric, value, tempo found or
given, reference, tool), every change tried in `experiments.jsonl` (before, after, kept or dropped).
`scripts/scorecard.py run` measures the code on everything at once; `show`, `compare`, `diff`, `coverage`,
`history`, `runs`, `status` and `html` read it. Runs labelled `baseline-...` or `current` are official;
`try-...` stays apart until compared. To judge an engine change: `run --label try-x --only keys` (no GPU),
or `--quick` / `--songs` for band mode, then `compare baseline-... try-x`. Each score carries a hash of the
engine's code: the header counts what is stale. Scoring method: `docs/scoring.html`.
- Scorers: `scripts/score_eval.py` (both modes against a score placed on the capture: roots per beat,
  decided and on screen in real time; beats; tempo found and given; lines per bar; keys-mode notes;
  `--rendered` against each reference MIDI rendered to audio, exact answers); `key_eval.py` with
  `labels.py` (tonic, exact scale with natural / harmonic / melodic minor told apart, tempo felt, meter;
  suggested from the references and checked by ear); `chart_eval.py`, `section_eval.py`, `midi_eval.py`,
  `loop_eval.py`. Band dumps keep each beat's raw chord label and the key shown so rules can be replayed;
  the evals share one band run per capture.
- Placing a score: `align_score.py` (chroma DTW, `--refine` on the notes heard for solo piano, `--linear` for
  records at a steady tempo, where the DTW slips by whole loops); `midi_eval.py --scale` fits a tab to a
  one-loop song by its notes; `grid_check.py` folds the recording's attacks on the score's beats (a
  confirmed offset of 40 ms or more moves beats and notes; an unconfirmed grid leaves the song out of the
  beat scores; on 16 exact grids, 15 confirmed, none moved). A placement whose notes don't beat chance is
  `unreliable`; `results.placement_problem` leaves out a score squeezed to fit or with a quarter of its bars
  off tempo. A placement counts once heard (`trust.json`).
- Scorer rules that hold (each tried against the alternatives, logged in `experiments.jsonl`): the chord
  read from the notes is held across beats (each beat alone sways); written chord names are the reference
  where there are any (`score names`, else `score notes`; each score says which); the tempo map and meter of
  a MIDI, not one tempo; `beat_cmlt` and `beat_amlt` beside `beat_f`; a song's key is the key of most of its
  sections, a doubtful one scored apart; a placement's `beat_shift` moves the score's notes too; the minor
  form from the reference MIDI's notes (`labels.py forms`; `form_precision`, `form_coverage`, `form_wrong`,
  `form_overclaim`; plain "minor" is no claim); sevenths scored apart (`seventh`, `seventh_plain`); the key
  scored on the scale each mode chose (`KeyTracker.choice`, band mode's `key_log`). Dropped: leaving lead
  lines out of the notes' chord, weighting its bass, community sections placed on the score's notes.
- Notes-derived chords stay a weak reference: compare runs on it, read levels on the written chords, charts
  and sections. Section scores are band mode's upper bound (found with its own chords).
- Statistics (`hearsight/evalstats.py`): a song is the unit; means carry a 95% interval over songs;
  `compare` gives a paired sign-flip test, Holm-corrected, and a verdict ("better", "worse", "no
  evidence"). One song in three is set aside (`--holdout`, read for milestones only). Replays from a file are
  deterministic (the same scores twice), so the number of songs limits a verdict. Old dumps are rescored
  after a reference change (`BAND_DUMPS`, `SCORED_CODE`).
- Baselines: evaluation changes are committed first with the baseline they give, then a code change with
  its new baseline. Official on rendered dev songs: `baseline-2026-10-31e` (band mode's notes and the bass
  octave, the seventh scores; beats tempo found cmlt / amlt / F 80 / 84 / 88%, tempo set 92 / 92 / 91%,
  right tempo found 87%, double 5%; rendered all notes 64%, bass 53%; `seventh` band 33% (6 songs),
  `seventh_plain` 11%; keys mode 44%, 12%), then `baseline-keychoice-20261119` (the key scored on the
  scale chosen; no score moved). Minor form (rendered dev, tempo found): band mode claims a form little
  (coverage 3%, wrong 5%), keys mode none.
- Checking a placed score by eye: Sonic Visualiser imports `timed.mid` as a note layer over the recording's
  spectrogram, tempo map and all.
- Test material: rendered songs (`scripts/render_band.py`: band arrangements with known chords and beats,
  through FluidSynth and plugins; `chord_test.py`'s progressions; the references rendered to audio) and
  the real captures as private local test cases. Calibrate each plugin patch before rendering (play a known
  note, measure the pitch): the Mini V4 default sounds two octaves low.

**Open on the scorecard:**
- **New references wait for a listen** (22 placed songs): until heard, a placement that passes
  `placement_problem` is scored on `aligned.mid`. Record a full `baseline-...` (`scorecard.py run`) once the
  listening round is done; older baselines lack these songs (compare on shared songs meanwhile).
- `--listen` could keep its MIDI-only render as a file, to play beside the recording in Sonic Visualiser.
- Click-played records: `timed_score.py` could test the drums line itself (residuals of the band dump's
  beats) and propose the hint before the first listen.
- The key check's line in `timed_score.py`'s placing summary (`--key-check` exists).
- **Bug**: `score_eval.py` stops with an `IndexError` (and writes a gap) on a song whose `trust.json`
  excludes the whole recording; it should skip the song with a reason.
- `live_piano.py`'s and `ymt3_habits.py`'s usage text still say `data/` for the private folder.

#### Model choice

Choose a model per sound: the piano model for piano and Rhodes, YourMT3+ (or the MT3 family) for acoustic
instruments and mixes, Basic Pitch for synth leads; octave correction for the MT3 family on synths. Every
model measured: "Models considered, kept or rejected".

#### Latency

Most of the delay is lookahead + hop by design, not compute; free-threaded Python or a JAX port would buy
little (torch and numpy release the GIL, the piano model replays as a CUDA graph). Done and holding:
- Note post-processing streamed (`hearsight/note_stream.py`, frame by frame, identical notes): 5.6 → 0.46 ms
  a step.
- Provisional chords (`Analyzer(provisional=True)`, ▷ then ▶): shown as soon as the beat so far points to a
  chord, confirmed or corrected at its end.
- Never falling behind, idle on silence (both modes): the live loop takes every block that piled up
  (`LoopbackCapture.read_all`) and runs the model once at the last hop; a window under -80 dB skips the model
  (`SILENCE`). Files feed small blocks, so results there don't change.
- Band mode's step 38 → 13 ms: librosa's CQT filter bank kept once (15.7 → 4.8 ms), BTC and Beat This! as CUDA
  graphs (2.2 and 6.4 ms; fp16 changed nothing, launch-bound). Models every 0.09 s (`--hop-frames 1`,
  `--look-frames 1`); the chord's delay on screen comes from the display's rules, not compute.
- The ▷ guess from BTC's newest frames, not waiting for the beat (`--early-frames 1`; `--beat-guess` for
  before): 0.24 s after the change on rendered progressions. Wrong guesses rise (about 45% of guesses at
  one frame), so the guess is a quiet "next: Am?" hint; the terminal writes it at the end of the line and
  opens a line only on a confirmed chord. The page's chord lane dates a chord from the beat it began on;
  the dump keeps the beat it was decided on, so scores judge what was on screen.
- Chord frames re-labelled as more audio comes: each step re-labels BTC's last 11 frames (~1 s,
  `--revise-frames`), so a beat's chord is decided with that much audio after it (changes no longer a beat
  late). 6 frames is within a point of 11.
- Chord hold: a change shows at once on beat 1 and beat 3 of a 4/4 bar (`--no-half-bar` for the old rule),
  elsewhere after winning 2 beats (`--hold-beats N`). Without the wait the display flickers; the half-bar
  rule is the middle ground (asked).
- Notes: decoded every 0.25 s at up to 70% of the time (`--notes-hop`, `--notes-duty`), sent 0.1 s after
  their onset (`--notes-lookahead`; 0.05 loses bass); YourMT3+'s writes to its worker go through a thread
  (`models/band/feeder.py`: a write waited for the worker's step before, stalling band mode by up to 0.9 s).
- **Band mode under Linux (WSL), the default from Windows** (`--windows` for Windows; `models/band/setup_wsl.sh`;
  details in `models/sheetsage2/PLAN.md`, "The corrector"): all 379 dev scores identical to Windows; YourMT3+'s
  decoder step compiled (`torch.compile`, before the CUDA graph is recorded; Windows has no Triton for it): a
  decode 155 → 113 ms median, notes unchanged. Cost: the first start compiles (~25 s); a cold WSL start takes
  ~35 s to listen. CUDA MPS is not available in WSL.

Notes per window under the keys-mode settings (`latency_bench.py`, the 3 MAESTRO pieces and 36 rendered
progressions, live chain in 20 ms blocks; model 26.8 ms a 0.1 s step):

| Setting | Notes F1 | Note delay median / p95 | Chord delay median / p95 | Right root shown (from the real change) |
|---|---|---|---|---|
| lookahead 0.1, hop 0.1, no provisional chords | 96.2% | 175 / 219 ms | 617 / 909 ms | 60.7% |
| **Default: 0.1 / 0.1 + provisional** | **96.2%** | 175 / 219 ms | **198 / 595 ms** | **84.2%** |
| 0.1 / 0.05 + provisional | 96.1% | 148 / 173 ms | 175 / 574 ms | 84.6% |
| `--fast`: 0.05 / 0.05 + provisional | 95.2% | **97 / 123 ms** | 120 / 537 ms | 85.3% |

A shorter hop or lookahead costs exact chords (`chord_test.py`: Stage-73 sparse 98.0% → 95.0% → 80.5%; GM
arpeggio 63.9% → 60.2% → 46.1%: more phantom octaves and bass errors with less future audio). Hence 0.1/0.1
as default and `--fast` as an option. Provisional chords leave accuracy unchanged (block +0.0–0.06× lines,
arpeggio +0.3–0.4×).

End to end (`scripts/e2e_test.py`: a rendered piano progression, C G/B Am F block chords at 120 bpm, played
through the output device while a mode listens live; from the sound handed to the device to the event at
the page), current defaults:

| Mode | Notes median / p90 | Chords median / p90 |
|---|---|---|
| keys (default) | 250 / 261 ms | 250 / 261 ms |
| keys `--fast` | **155 / 196 ms** | **155 / 195 ms** |
| band, no notes | – | 641 / 731 ms (before the newest-frame guess) |
| band `--notes` (YourMT3+) | 417 / 554 ms | 323 / 375 ms |
| band `--notes piano` | 245 / 268 ms | 564 / 673 ms (before the newest-frame guess) |

A click test splits the path: ~40 ms from the device to the loopback capture (shared mode), the models'
lookahead and hop (keys ~0.18 s), ~30 ms of capture blocks and transport. Under 0.2 s today: keys mode with
`--fast`. Keys `--fast` beside band mode with notes (GPU 73-93%): notes 220 / 259 ms, chords 249 / 285 ms.

How late a note reaches the page in WSL at real speed (3 captures, 150 s each):

| Notes | median | p90 | p99 |
|---|---|---|---|
| plain | 0.55 s | 0.83 s | 1.05 s |
| **compiled (default)** | **0.47 s** | **0.64 s** | **0.77 s** |
| plain, with the corrector (hop 1) | 0.95 s | 1.51 s | 1.88 s |
| compiled, with the corrector | 0.80 s | 1.17 s | 1.68 s |

GPU share on a dense capture, 120 s at real speed, GPU alone (`load_test.py --corrector`, writes through
the feeder thread):

| Running | GPU median / p90 | Note delay median / p90 | Correction reaches the page | Corrector busy |
|---|---|---|---|---|
| band mode alone | 35% / 44% | | | |
| + notes | 40% / 95% | 0.65 / 0.93 s | | |
| + corrector | 41% / 100% | | 0.9-1.9 s after its span | 50% |
| + notes + corrector | 100% / 100% | 1.36 / 2.02 s | 1.2-2.2 s (p90 1.4-2.5) | 76% |

Both together fill the GPU; each paces itself (`--notes-duty` 0.7, the corrector's `duty` 0.8) so neither
falls behind, but notes come twice as late. The page at band mode with notes (`?perf`): 120 fps, longest
pause 9 ms. Smooth roll: drawn every frame, its edge moving by at most 2% of real time (0.96–1.03× real
time at 120 Hz, never backwards).

**SheetSage2 corrector behind band mode** (`live.py --corrector`; the model's own plan, findings and speed
work: `models/sheetsage2/PLAN.md`; "SheetSage2 live" in "Models considered"). SheetSage2 names a moment as
well 0.5-1 s after it as after 4 s (rendered root 70.0% / 70.3%), but its guess for the present is poor:
band mode stays for "now", and the corrector rewrites the chord lane behind it (`lane` event; the chord on
screen, the pads, the ▷ guess and the timing stay band mode's). The worker (`models/sheetsage2/live_worker.py`)
decodes from the committed events to now every step, commits events 8 s back (`--commit`), sends chords
0.35 s back (`--look`; with their bass). A step 0.43 s (draft decoding: the previous step's tokens checked up
to 24 at a time, `models/sheetsage2/fast.py`; the decoder's linear weights as bf16; the encoder compiled;
FlashAttention under WSL 0.36 s); a correction reaches the page 0.8-1.8 s after its chord starts. Dropped:
the decoder step as a CUDA graph (slower: bound by attention), cached grammar masks (nothing), the encoder
on the audio heard only (every chord reference lost 6-10 points: trained on padded windows), a correction
every 0.5 s (notes later for little).

**Latency roadmap**, by the gain expected:
1. *Later*: **streaming split of the piano model**: keep the forward recurrent state across steps, run the
   backward pass only over the last ~0.2 s: about 5–10× less compute, no retraining; enables a 20–50 ms hop.
   It doesn't remove the lookahead trade-off (only causal models do).
2. *Later*: provisional notes at 0 lookahead, confirmed later.
3. *Next to try*: **YourMT3+, decode only the new part of each window**: rebuild the previous decode's notes as
   tokens (the notes sounding at the window's start, then events in time order, re-timed), feed them in one
   parallel pass, generate only the last part: ~40 ms a decode, a decode every 0.1 s, notes ~0.26 s after
   they sound. Risk: the model may continue another window's tokens differently; check against today's
   decoding (`note_strategies.py`, `notes_compare.py`). Tried and dropped: exact draft decoding (the previous
   window's tokens match the new window's only for ~4%) and the previous notes forced as a prefix (2.5×
   faster but the model repeats the forced pattern: band notes F1 65 → 58% on rendered songs; patch kept
   locally).
4. Corrector: chords, beats, key and sections only, no melody, and commit by agreement (ideas 2 and 5 in
   `models/sheetsage2/PLAN.md`; ~0.04 s at most); split-key cross-attention and the encoder's CUDA graphs
   (ideas 3 and 6); then a shorter hop once a step costs well under it. The page's frame rate with notes and
   corrector together is still to check (`?perf`). Next, once the lane holds: the loop from the corrected
   lane, band mode's unsure beats steered by the corrected history, perhaps bar lines from its downbeats
   behind the playhead (not its key, not its beats).
5. Keys mode in WSL, then items 1 and 2.
6. The CQT's newest frames only (~1.3 ms a step).
7. `torch.compile` of BTC, Beat This! and YourMT3+'s encoder: little expected. MuScriptor under Linux
   (compiled, FlashAttention): study mode only.
8. Start WSL ahead of band mode (with the study server) to hide the ~35 s cold start.
9. MT3 family (compute-bound, 110–330 ms a window): CUDA graphs or `torch.compile`, fp16, only the new part.
10. *Later, long term*: distil causal (one-directional) student models, the only way to play-along latency
    (< 50 ms). Also: an asynchronous pipeline, smaller capture blocks (~30 ms), predicted beats and next
    chords from the loop.
11. **Piano notes filtered by instrument, in band mode** (next to try): the piano model's notes are fast
    (~0.2 s) but read drums, bass and voice as piano (keys F1 64.7% on rendered band mixes against 87.2% for
    YourMT3+ kept to keyboard and bass, ~1 s late). Show the piano model's notes at once only in the pitch
    ranges where YourMT3+ recently heard a keyboard; take back the ones YourMT3+ gives to drums, voice or
    bass. Measure with `band_notes_test.py` and `midi_eval.py`. On dense band passages YourMT3+'s live notes
    depend on where its 2 s window falls: the model's limit there, not the live pipeline's.
12. **Keys and bass by separation** (low priority): the piano model on a separated keys stem, a bass tracker
    on the bass stem; the obstacle is the separator's speed (HT-Demucs live: a 7.8 s window, 43% of the GPU at
    a 0.5 s hop): a faster or streaming separator first.
13. Extend the model comparison: hFT-Transformer for piano, SMD-style tests for other instruments.

Tried and dropped for band mode's key and chords: key evidence from chroma, V-I cadences, beat 1 weight, a
later first key, faster changes (all within a few points); a key prior on BTC's per-beat probabilities (BTC
has the key's habits built in; a scale penalty costs as many borrowed chords as it saves); stricter beat
rules for fewer lines (the chord came too late). Keys mode on band recordings stays at ~1.5 lines per bar
whatever its margins: band mode is the mode for band recordings.

## Keys mode measurements

### Whole file vs sliding windows on real piano

`scripts/get_maestro.py` fetches short MAESTRO v3 **test-split** pieces (never seen in training: 3 pieces, 7.9
min, 5,936 notes) into `data/maestro/`; `hearsight/piano_engine.py` simulates the live engine (fixed window, a
slice committed every hop ending `lookahead` before the newest audio, then the package's post-processing);
`scripts/window_test.py` scores both (mir_eval, onset within 50 ms).

| MAESTRO | Lag | Precision | Recall | F1 | Same notes as whole file |
|---|---|---|---|---|---|
| Whole file (offline) | — | 97.7% | 95.1% | **96.4%** | — |
| 2 s window, hop 0.1, lookahead 0 | 0.13 s | 96.3% | 71.0% | 81.7% | 83.6% |
| 2 s window, hop 0.1, lookahead 0.05 | 0.18 s | 97.3% | 94.2% | 95.7% | 97.9% |
| **2 s window, hop 0.1, lookahead 0.1** | **0.23 s** | 97.3% | 95.0% | **96.1%** | 98.8% |
| 4 s window, hop 0.25, lookahead 0.3 | 0.61 s | 97.4% | 95.2% | 96.3% | 99.3% |

| Saarland Music Data (SMD v2: 50 performances, another Disklavier and room, 151,206 notes) | Lag | Precision | Recall | F1 | Same notes as whole file |
|---|---|---|---|---|---|
| Whole file (offline) | — | 96.2% | 93.0% | **94.6%** | — |
| 2 s window, hop 0.1, lookahead 0.05 | 0.18 s | 94.8% | 90.9% | 92.8% | 95.8% |
| **2 s window, hop 0.1, lookahead 0.1** | **0.23 s** | 95.8% | 92.1% | **93.9%** | 97.3% |
| 2 s window, hop 0.1, lookahead 0.2 | 0.33 s | 96.0% | 92.5% | 94.2% | 98.0% |

- The whole-file score matches the published one (96.7% on the MAESTRO test set). Window size (2, 4 or 6 s)
  makes almost no difference; lookahead is what matters (with none, ~10–25% of notes are missed, the attack
  not yet heard). Onset error ~4 ms in every setting. On SMD most pieces are at 95–99%; very fast light
  passagework is the outlier.
- The synthetic clip (`scripts/make_test_clip.py`, 31 s, 82 known notes; `offline_test.py`): precision 100%,
  recall 78%, onset error ~7 ms (misses: repeated same-pitch notes and inner chord notes; the timbre is not a
  real piano). Whole file ~9× faster than real time.

### Live capture + live piano notes

- `hearsight/capture.py`: WASAPI loopback of the default output device (or `--device NAME`) via `soundcard`,
  48 kHz in 20 ms blocks, downmixed and resampled to 16 kHz by a streaming `soxr` resampler
  (`scripts/capture_test.py` records with a level meter; every 50 ms slice within 0.9 dB of the file, no
  dropouts). Everything the PC plays is mixed in.
- **A stream that goes deaf**: once, after a pause in the music, the capture gave exact zeros for minutes
  while another loopback reader heard the music (soundcard fills the time WASAPI sends no packets with
  zeros). Not reproduced in a controlled retest. Fix: after 3 s of exact zeros the recorder is reopened,
  every 3 s while they last, the reopen's time filled with zeros, each such silence reported on stderr.
  Checked on a made-up stuck stream and on the device in silence. **Not yet seen on the real fault**: the
  next live run's terminal says whether a reopen brought the sound back.
- `hearsight/live_piano.py`, the streaming engine: every 0.1 s it replays the 2 s window as a CUDA graph and
  commits the slice ending 0.1 s before the newest audio; notes on and off emitted once. `scripts/live_piano.py`
  prints notes and chords (`--play FILE` self-test, audible; `--log` saves audio and events; `--file` analyses
  a capture); `scripts/live_eval.py` scores a logged run.
- End to end, 40 s of a MAESTRO test piece through the speakers: note F1 98.9% (precision 100%, recall 97.8%),
  onset error 3 ms; stream lag median 168 ms; wall-clock lag median 281 ms, p95 332 ms.

### Live chords, beats, loop and key

Everything from the live engine's note events, no extra model (`hearsight/analysis.py`, **Analyzer**; without
a steady beat it decides every 0.5 s):
- `hearsight/rhythm.py`: **BeatTracker** (an onset train over the last 8 s, bass notes weigh more;
  autocorrelation with a tempo prior around 120 bpm; a comb filter for the phase; a double or half jump must
  persist); **LoopTracker** (one feature per beat, pitch classes + bass; the smallest lag of 2–16 beats at
  which the sequence best repeats); `BarTracker` (bar starts from chord changes and struck bass notes; the
  tonic chord only chooses among bar starts).
- `hearsight/harmony.py`: **BeatChordTracker** (one decision per beat against 15 chord types: a bonus when
  the bass is the root; penalties for rare types and missing tones; a lower bar for changes at a loop or bar
  start; a subset of the shown chord doesn't replace it; a beat of bass notes only keeps the chord; a quieter
  phantom an octave below another note is skipped); **KeyTracker** (Krumhansl–Kessler on how long notes
  sound, not how often they are struck, plus which keys the chords fit, the tonic and dominant chords counting
  extra; the two levels and the scales: section D).
- `scripts/chord_test.py`: progressions with known tempo, meter and loop (pop 4/4, ii–V–I, a 3/4 waltz, a
  ballad with 2 chords a bar, a 10-beat loop, pop with ±4% drift, a minor ballad, the Andalusian cadence, a
  Mixolydian vamp), in styles block, arpeggio, sparse, broken and melody, through Stage-73, Jup-8 and the GM piano;
  scored after the first loop. The latest table is under "Keys mode on perfect notes". Broken style: the beat
  locks half a beat off on steady eighths, so the bass at "beat start" is the fifth. Key right over the chord
  tests: 94/108.
- Found and handled: the Stage-73 default patch (tremolo) makes the piano model re-detect a held bass note on
  every eighth; phantoms an octave below on chord attacks; counting attacks made repeated bass notes dominate
  the key (relative-minor errors).

## Multi-instrument model comparison

Each model in its own environment: piano (ByteDance), Basic Pitch (`models/basicpitch`), YourMT3+ (YPTF.MoE+Multi,
`models/yourmt3`), MT3 (JAX/T5X in WSL, `models/mt3`). `scripts/compare_models.py run|score` runs each as a
whole file and as the live window (piano/Basic Pitch: hop 0.1 s, lookahead 0.1 s; MT3 family: hop 0.5 s,
lookahead 0.25 s). Test data: MAESTRO; `data/rendered` (SMD excerpts through GM sounds and plugins,
`scripts/render_testset.py`); BabySlakh (20 band mixes, probably in the MT3 family's and Basic Pitch's
training data, so flattering for them).

Note F1, live window (whole file within ±1 point for every model):

| Model | Lag | One window | Real piano | GM poly | GM mono | Plugin poly | Band mix (with instrument) |
|---|---|---|---|---|---|---|---|
| Piano | 0.23 s | 26 ms | **96.1%** | 55.1% | 47.2% | **53.9%** | 40.8% (–) |
| Basic Pitch | 0.21 s | | 59.8% | 40.2% | **73.5%** | 40.4% | 35.6% (–) |
| YourMT3+ | 0.86 s | 112 ms | **96.8%** | **59.7%** | **71.0%** | 39.1% | 79.3% (78.2%) |
| MT3 | 0.96 s | | **95.9%** | **61.1%** | 53.3% | 44.5% | **86.2% (84.9%)** |
| **Transkun** v2, live (hop 0.5, lookahead 0.25, 8 s window) | 1.55 s | 795 ms | **98.0%** | **66.1%** | 51.7% | 53.1% | – |
| Transkun, whole | – | – | **98.3%** | 66.1% | 51.2% | 52.8% | – |
| MuScriptor small, whole | – | – | 61.6% | 50.5% | **71.5%** | 50.8% | 43.1% (25.2%) |

- The live window costs nothing for any model.
- Piano and Rhodes: the piano model, as accurate as the big models at a quarter of the lag. Transkun is the
  best piano-family model (Stage-73 82%, Wurli 80%, nylon guitar 87%, even fingered bass 82%) but 30× the
  piano model's compute for +2 points: **study mode, not live**.
- Solo winds and strings: the MT3 family far ahead (violin 99%, flute 89%, against 34–36% for the piano model).
- Synth leads: Basic Pitch 94% on the GM saw lead; MT3 and YourMT3+ find the same notes an **octave off**
  (25% → 99% with any octave).
- Pads, string machines, organs: every model ≤ 40% (slow attacks, stacked octaves).
- Plugin mono is 3–12% for every model: the Mini V4 default patch sounds two octaves below the notes sent, so
  its answer key is wrong (calibrate each patch).
- On the Mac: Transkun whole 98.3% on MPS, Basic Pitch 60.3% / 59.8% as on Windows (8 ms a 2 s window, CPU).

**Separation on BabySlakh** (`models/sep`: HT-Demucs 4 and 6 stems, SCNet-large; `scripts/sep_test.py`;
median SDR, dB):

| Model | Mode | Bass | Drums | Other | Cost |
|---|---|---|---|---|---|
| HT-Demucs | whole | 5.44 | 10.41 | 9.19 | |
| HT-Demucs 6 stems | whole | 5.40 | 10.62 | 6.84 (other + piano + guitar) | |
| **SCNet-large** | whole | **6.50** | 10.11 | **9.34** | 11.7× real time |
| HT-Demucs | live: 7.8 s window, hop 0.5, lookahead 0.5 | 4.23 | 9.76 | 9.14 | 213 ms a window: 43% of the GPU |

- Offline: SCNet-large, best bass. Live bass by separation needs a longer hop or a streaming separator; the
  published ones (HS-TasNet, Band-SCNet) have no weights. YourMT3+ on a separated bass stem finds far more of
  the bass line than on the mix; separation didn't help a dense synth layer.
- On the Mac (16 GB, MPS, float32): SCNet-large within 0.01 dB of Windows, 2.4× real time on a 60 s mix, 7.5–7.8 GB:
  one song at a time, few other apps (float16 needs more memory: CUDA only); HT-Demucs within its own random-shift
  noise of Windows; models in one process don't free GPU memory between them; live out of reach (1077 ms a
  window).

## Models considered, kept or rejected

Every model looked at for notes and chords, with the reason, so the review isn't repeated. Update it whenever
one is tried or dismissed. "Page" means the claim comes from its authors, not from our songs. Searched: the
Hugging Face model, Space and paper listings, GitHub and the 2025–26 papers.

**Note models, measured on the dev songs** (28 rendered songs, `midi_eval.py --rendered`, onset within 80 ms;
against the official band notes, `baseline-2026-10-31d`; other models raw, without habits):

| Model | Notes F1 | Bass F1 | Compute (share of real time) | Verdict on rendered songs |
|---|---|---|---|---|
| YourMT3+ PS, live with habits (in use) | 64% | 53% | live | reference |
| YourMT3+ PS, whole song, raw | 64% | 48% | 4% | same on notes; bass lacks the habit |
| YourMT3+ noPS, whole song | 63% | 46% | 4% | no evidence; slightly below on every score |
| MIROS (`amt-os/ai4m-miros`), whole song, raw | 61% | 46% | 6% | no evidence; **worse** than MuScriptor large on all 4 scores |
| MuScriptor small, whole song | 68% | 60% | 19% | no evidence |
| MuScriptor medium, whole song | 72% | 57% | 35% | no evidence |
| **MuScriptor large, whole song** | **75%** | **75%** | 220% (46% with float16 weights) | **better** on all 4 scores |
| MuScriptor medium, live windows at live pace | 74% | 68% | a note shows 3.6 s late | better on notes F1 and precision; recall and bass no evidence yet |

- MuScriptor gains because it was trained on 170k real recordings (11k hours), where the MT3 family relies on
  synthetic audio; most on bass. Its weights are CC BY-NC: an optional download, never a dependency.
- MuScriptor medium live (the last 5 s every 2.5 s, each window alone, onsets 0.5–3 s before its end kept, at
  live pace, alone on the GPU): loses nothing against the whole song, but a window takes a median 1.01 s (p90
  2.18 s, worst 5.44 s) and a note reaches the screen 3.63 s after it sounds (p90 6.40 s): not instant notes,
  but a second layer that corrects the last bars. Limiting it to chosen instruments doesn't help (the decoder
  can run on to its 2000-token limit).
- MIROS (YourMT3+ with a MusicFM encoder, winner of the 2025 AMT Challenge on short pieces): rejected, no gain
  on our songs, weights with no licence (its checkpoints unpickle only torch, numpy and its own classes: read
  with `pickletools` before loading).
- YourMT3+ has no announced successor. We run the pitch-shift checkpoint; the authors' demo defaults to `noPS`,
  the paper reporting pitch-shift ones slipping a semitone on outside audio; our saved notes show no such slip
  on rendered songs. The paper also found Slakh's bass labelled an octave high: the octave habit may come from
  training data.

**Note models, not measured here.**

| Model | Status | Why |
|---|---|---|
| ByteDance piano | In use, keys mode | Real piano 96.1%, low delay |
| Transkun v2 | Study mode, piano | Best piano-family model (98%), 0.8 s a window: too slow live |
| MT3 | Rejected | Close to YourMT3+: ahead on BabySlakh (probably in its training data), behind on solo lines. Needs JAX in WSL |
| Basic Pitch | Rejected as the main model | No instruments; best on one synth lead, weak on mixes |
| Harmonica (BandLab, 2026) | No weights found | Page: lightweight, far above Basic Pitch, tested instrument by instrument, without instrument names |
| hFT-Transformer | Not tried | Piano only (MIT). Transkun already covers piano |
| Aria-AMT | Not tried | Piano only (Apache-2.0); same reason |
| Onsets and Frames | Rejected | Piano only, superseded |
| Mobile-AMT, streaming piano (Wei et al.) | Rejected | Piano only; the second has no code |
| Minimum-latency piano baseline (2025) | Not tried | Piano only; loses accuracy when strictly causal |
| CountEM | Rejected | A way to train on weak labels |
| `muscriptor.cpp`, `muscriptor-gguf` | To try if MuScriptor goes live | C++ port said to match the original's notes; CPU, Metal, Vulkan, no CUDA or speed figures |
| `muscriptor-medium-onnx` | Rejected | Unofficial CPU build, partial pipeline |
| `yourmt3-vocal-enhanced` | Rejected | Vocals only, needs a separated stem |
| GAME, Guitab, Separate-and-Detect | Rejected | Singing, solo guitar and drums only |
| `u-must`, `miditizer` | Unknown | Gated; nothing readable |

No open multi-instrument model that works strictly live was found: the live-capable ones are piano only.

**Chord models.**

| Model | Status | Why |
|---|---|---|
| BTC large vocabulary | In use, band mode | Baseline of the 2026 papers; live compute 15% of real time |
| ChordMini BTC weights | Rejected as default | Averaged with BTC live (`--chord-average`, off): root, chord and sevenths no evidence on rendered songs; licence unstated |
| ChordMini 2E1D weights | Downloaded, not scored | Same 170 chords, licence unstated |
| lv-chordia (Chord-CNN-LSTM line) | Replaced in study mode, candidate for live | Level with SheetSage2 on chords, nothing else; heard one song in 50 a semitone flat. Root, bass and type decided apart, 170 chords, ~28 MB, MIT code, weights' licence unstated; about 2% of real time on 8 CPU threads. Not tried live |
| BACHI | To check | Reads chords from notes (root, quality, bass); could use MuScriptor's notes. Weights not checked |
| conformer-acr | Rejected for now | MIT, but no weights and no published scores |
| Event-based model (`ACR_seq2seq`) | Parked | No public weights |
| ChordFormer | Rejected | No weights, code with no licence |
| SLASH | Can't be had | No code or weights (MIREX 2026 entry; training needs audio we don't have) |
| MuQ-BTC | Can't be had | No weights (MIREX 2026 entry; root position only) |
| ChordyV-ACE | Rejected | Far behind the Chordino baseline at MIREX 2026 |
| **SheetSage2 (m-a-p, Oct 2026)** | **In use, study mode** | One model for chords, beats, downbeats, key, sections and melody in one event sequence. About 16× real time, 3.3 GB. Live: a corrector behind band mode, not the current chord. CC BY-NC, gated, its own code (`models/sheetsage2`, pinned revision), 229 MB plus MERT-v2-FullSong 2.5 GB |
| autochord | Rejected | Major and minor only |
| `alberto-chord-crnn` | Rejected | Trained on solo guitar only |
| BTC and ChordMini ONNX or GGUF repacks | Rejected | Same weights in other formats |
| Chordify, Chord ai, Magic Chords, ACE Studio Chord Finder | Rejected | Closed apps, no model to run |

Most other chord models on Hugging Face generate chords from text.

**SheetSage2, measured on the dev songs** (rendered songs, whole song; band mode live, so the first column
shows what study mode gains, not a flaw in band mode; lv-chordia reads band mode's beats):

| Score | Band mode, live | lv-chordia | SheetSage2 | Verdict against band mode, family of `--area` |
|---|---|---|---|---|
| Root, 21 songs with chords from notes | 66% | 70% | 70% | better |
| Chord, same songs | 61% | 66% | 67% | better |
| Root, 7 songs with written names | 74% | 84% | 89% | no evidence |
| Chord, same songs | 65% | 77% | 86% | no evidence |
| Sevenths written, 6 songs | 33% | 51% | 59% | no evidence |
| Key right, firm labels, 9 songs | 89% | – | 95% | no evidence |
| Key right, community labels, 10 songs | 55% | – | 80% | no evidence |
| Beat F, 28 songs | 88% | – | 95% | better |
| Beats right at any tempo level (AMLt), 28 songs | 84% | – | 96% | better |
| Tempo right, 28 songs | 87% | – | 89% | no evidence |

- Over the whole compare only AMLt reads better (the families were chosen after looking): none of this counts
  as a gain. Against lv-chordia nothing reads better: on chords the two are level.
- In study mode the page keeps the given key's tonic and lets the notes choose its scale; where the key
  changes, it keeps the longest. Tempo lands on one level for a whole song. 16 to 18× real time, 3.3 GB.
- Its own figures (report and model card, not measured here): chords, key, downbeats and beats above the best
  listed specialist on most sets (key 77.73 against S-KEY 72.09 on GiantSteps); no ninths; notes on a
  sixteenth-note grid under one tempo (steady pop suits it, classical doesn't); a melody, not every instrument.

#### SheetSage2 live

Simulated (every HOP seconds the model hears only what was received; events accepted up
to LOOK before now go in as the decoder's prefix). How long it must hear after a chord (hop 0.5 s, look 4 s,
18 rendered songs, chords from notes):

| Chord named after hearing | Root | Chord |
|---|---|---|
| band mode, half bar (decided at the beat) | 68.2% | 64.6% |
| 4-4.5 s past it | 70.3% | 66.1% |
| 2-2.5 s | 70.3% | 66.3% |
| 1-1.5 s | 70.2% | 66.1% |
| 0.5-1 s | 70.0% | 65.9% |
| 0-0.5 s | 66.2% | 61.8% |
| nothing: the newest step's last chord, held until the next step | 38.8% on screen (band mode 58.0%) | |

The model notices a change about half a second after it and dates it back (0.5-1 s against 4 s: no evidence;
0-0.5 s: worse), but its guess for the present is poor. So it corrects what was shown within about a bar
(section E, the corrector), and band mode stays for "now". Band mode's own gap to it was mostly the 2-beat
hold.

#### MIREX 2026 and chords measured

**MIREX 2026** (result pages and abstracts; other songs and scoring than ours, a list of what to try):
ChordFormer, run as a baseline, leads sevenths and every bass score on all four sets; nothing beats it
clearly, so no entry is a reason to replace SheetSage2. Key: MusicFM-MLP best on GiantSteps (77.62) and JSIR,
code public but its 1.3 GB checkpoint not published (whole-file only: study mode). Rejected for key: Chord-LLM
(a paid LLM per song), audio LLMs (much larger, not better), ChordyV-Key and RESON (behind the CN1 baseline); K10
not checked. Beats: CASM, a decoder after Beat This!'s activations, keeps beats in phase longer (worth a look
if bars slip in study mode). Sections: SongFormer (`ASLP-lab`, CC BY 4.0, public) the candidate if SheetSage2's
sections disappoint; no scorer for section boundaries yet.

**Chords, measured on the dev songs** (whole song, voted on band mode's saved beats, paired bootstrap; rendered):

| Chords from | Root | Chord | Sevenths written in the song (6 songs) | Against BTC |
|---|---|---|---|---|
| BTC, audio (in use) | 70.5% | 65.8% | 38.9% | reference |
| lv-chordia, audio | 72.6% | 68.3% | 50.5% | root +2.1 [+0.1, +4.5], chord +2.5 [-0.1, +5.3], sevenths +11.6 [+5.8, +17.1] |
| Notes of MuScriptor large, `hearsight/study.py` | 71.2% | 68.1% | – | root +0.6, chord +2.3 |
| Notes of YourMT3+, `hearsight/study.py` | 64.4% | 59.3% | – | root -6.1, chord -6.5 |

- lv-chordia doesn't buy its sevenths by writing them everywhere (on plain chords about as many as BTC).
- Better notes close the gap between chords from notes and from audio on rendered songs, not on recordings:
  study mode's main chord line comes from audio. A chord read from one part alone can't be trusted.
- **MuScriptor's bass as a guide for lv-chordia's roots: rejected.** The bass isn't late; it plays other notes
  than the root (the true root on 58% of the beats it plays). The bass replacing the root: root -8.3, chord
  -8.7; taking whichever of BTC and lv-chordia the bass agrees with, or a bass a third below over a run: +0.0
  (best of 18 settings each). A slash chord shown from the bass wasn't tested (the scorer ignores it).
- Band mode's chords on rendered dev songs (28), right root per beat: on screen 60.3%; the decided chord as if
  shown at once 68.8%; each beat's own label 70.9%. Delay and the 2-beat rule could give ~10 points at most;
  the labels themselves are the larger loss.

#### MuScriptor large, made faster

Already half precision through autocast, plain attention, a kept decoder
state, greedy; the GPU sits at 95% while it decodes (bound by the work, so a CUDA graph wouldn't help). Idle GPU:

| Setting | 60 s of a rendered song | One full recording | Notes |
|---|---|---|---|
| Default, weights in 32 bits | 57 s | 197 s | a second run gives exactly the same notes |
| **Weights in 16 bits (`dtype="float16"`, kept)** | **31 s** | **137 s** | same on the clip, a third differ on the full song |
| Batches of 4, no forcing between chunks | 96 s | – | 36% in common, slower |
| Batches of 8, no forcing between chunks | 110 s | – | 36% in common, slower, more memory than the GPU holds |

A rounding change flips one choice and every later chunk follows, so a song can come out differently without
being worse (10 rendered dev songs: notes F1 +0.3, bass F1 -1.1, no evidence on all): kept for the speed.
46% of the song's length over those songs, 65% on the densest.

#### Services, research notes and recommendations

**Analysis services and Essentia, none measured here** (a second opinion on key and tempo after Spotify's
analysis closed): Spotify's audio features and analysis closed to new apps (November 2024), its terms forbid
training on it anyway; AcousticBrainz dumps (CC0, whole-track averages, no timeline, stopped in 2022): not
downloaded; Essentia's key (behind SheetSage2 on GiantSteps), beats (pre-deep-learning) and `ChordsDetection`
(templates): rejected; ReccoBeats (uploading would send captures to a third party), GetSongBPM (tempo and key
by name, no audio sent), Sonovault, SoundStat, Apple Music API: not tried. None gives bars, sections and
chords over time; this project computes them.

**Research notes.** Streaming piano transcription (Wei et al., 380 ms) has no code; Mobile-AMT 128–320 ms.
ChordMini (DAFx 2026, MIT) retrains BTC (on its test set root 81.9 → 83.0). An event-based chord model
(ICASSP 2026) reports tetrads 73.2 against BTC's 65.5 but publishes no weights. MuScriptor's paper figure is the
largest size on its authors' own test set. Beats: BeatNet is causal; all-in-one (sections + beats) needs
NATTEN and madmom. No existing app combines live PC audio with an Exquis layout.

**Recommendations.**
1. Notes, study mode: MuScriptor large (`scripts/study_transcribe.py`). Done.
2. Notes, live: keep YourMT3+ for instant notes. MuScriptor medium passes the live-pace test as a second,
   delayed layer that corrects the last bars, or shows them on the next pass of a loop: build it next.
3. Bass: MuScriptor's finds far more of the bass line, but don't use it to correct chord roots.
4. Chords, live: lv-chordia is fast enough to try, if it can run on a window; then BACHI on MuScriptor's notes
   if its weights are public.
5. Study mode: key, beats, tempo, sections and chords from SheetSage2, MuScriptor for the notes. Done.
6. Key, study mode: MusicFM-MLP against SheetSage2's lost keys, once its checkpoint is published. Chord weights
   (ChordFormer, SLASH, MuQ-BTC) the same way; retraining isn't possible without the songs' audio.

## Post-transcription logic on perfect notes

On real recordings keys mode's errors mix two causes: wrong notes from the transcriber, and the logic that
turns notes into beats, bars, loop, chords and key. To separate them, each test song's `reference.mid` (its
tab or score played out, `scripts/gp_to_midi.py`) is fed note by note in 20 ms steps as if live
(`scripts/midi_analysis.py`): what is still wrong is the logic's own error, an upper bound for keys mode.
The same section holds the theory code, the Lean spec and the guides that grew from it.

### The reference and the shared readers

- **Reference** (`hearsight/reference.py`): beats and bars from the MIDI's tempo map and time signatures;
  chord names from the sheets (Guitar Pro 3–5 beats, MusicXML `<harmony>` through MuseScore Studio's command
  line with repeats played out, or the song's chart placed on the MIDI's bars where its chords fit best; a
  chord name holds at most 4 bars); the key from those chords or a hand-set `key.txt`; section names. A chord
  order without bar lengths is placed on the MIDI's beats by a left-to-right alignment
  (`reference.place_order`) and scored with `--chords web` (its chord timing is flattered).
- **Chord names** (`hearsight/chordname.py`): one reader for the reference, the chart and the section scores,
  with two readings of a quality: a generous one for the reference (any spelling to maj, min, dim, aug, sus
  or 5) and an exact one for the scores (a quality `harmony.py` names, else "other": only its root scored; a
  sus2 or sus4 counts as major). **Open:** one reading for both (sus chords, `Dmin7`, `D7sus4`), each step
  measured on the scorecard.
- **Note names and model labels**: a note name is read by `pitch.note`; a chord model's label (`A:min7`,
  `G:maj/3`) by `chordname.read_label`, with `LABEL_QUALITY`, `LABEL_SHOWN`, `LABEL_TONES`, `LABEL_BUILT_ON`
  in one place. Still apart: the scoring's `MIR_KIND` (a sus chord "other") and the renderer's `MIR_QUALITY`.
- **A minor-major seventh is a minor chord** (`minmaj7` → `i(maj7)`; it was taken for a major chord in the
  key, the "same triad" test and the numeral). A fix for a rare chord, not a gain on the scores. **Open:**
  `chart_eval.py` `MIR_KIND` has no `minmaj7`, so a shown Cm(maj7) is "other" against a chart's Cmmaj7.
- **One finder for the loop while it plays**: `loop_shape.segments` and `loop_shape.repeating` for both
  modes; what each mode does next stays its own (keys mode keeps the loop a cycle longer, starts it on a bar;
  band mode starts it on the tonic chord and keeps it while 70% of the beats agree).
- **Shared pieces** (each merged from copies and compared on made-up inputs): the workers' pipe
  (`models/band/worker_pipe.py`), the audio window (`hearsight/audio_window.py`), the CUDA graph recording
  (`piano_engine.record_graph`), `analysis.feed_live`, `hearsight/midi_out.py`, the General MIDI groups
  (`hearsight/gm.py`: choir is "voice" for a reference and "strings" for band mode, because the note model
  decodes choir with the strings). Not covered by any test: the graph recording (GPU only), the worker
  client's `push` and `sync`. Not rerun since: `offline_test.py`, `run_piano.py --mode window`,
  `offchord_test.py`, `notes_compare.py`, `load_test.py`, `note_strategies.py`.
- **Known and left:** the tab reader looped for ever on two repeat-close signs with no repeat-open between
  (fixed: a tab's repeats always end, entry list below); on the rendered band songs the "voice" melody is
  never returned as voice by the note model (it comes back as keyboard, wind or string notes), so the outline
  and note tests count it against the result.

### What the checks see

`scripts/quick_check.py` runs 15 checks (about 30 s, no GPU; CLAUDE.md lists them). `scripts/mutation_test.py`
plants 1235 small mistakes in the theory, rhythm, analysis and page code, one at a time in a copy, and says
which checks notice each (the whole list about 1 h 55 on 8 copies: the split section). Mistakes caught "by the
snapshot only" are rules whose behaviour is pinned but which no test states as right or wrong: where a
known-answer test would add something. The snapshot (`scripts/theory_snapshot.py`) drives keys mode, band
mode's display, bar counter, beat grid and loop finder on made-up pieces. One mistake unnoticed: #288 (the
split section).

### The theory code and the Lean spec

The music maths is stated and proved in `spec/lean/` (core Lean only, Mathlib's names: `spec/lean/README.md`),
the Python in `hearsight/` is a copy that `scripts/spec_test.py` checks against the spec's tables, and the
browser has one copy, `hearsight/webui/theory.js` (with `util.js`), checked by `scripts/theory_js_test.py`.
What is proved, tested or neither: `docs/proofs.html`. Rules that hold:
- **Notes and distances stay apart** (`PitchClass`, `Interval`, `up`, `between`); a fact of the 12 notes says
  so where it is defined; clock laws stated for every size (`MusicSpec/Clock.lean`, `ClockLaws.lean`);
  transposition defined once (`Clock.shift`, `Clock.shiftRoot`), a chord's notes once (`chordNotes`).
- Tables written once: the seven modes' formula (`scales.step`, `steps`, `BRIGHTNESS`), `pitch.CHORDS`,
  `loop_shape.MOVES` (whence `STRONG`), `scales.major_on`, `modes.key_chords` (the mode's seven, and for a
  minor key the major V and the diminished vii). The three functions that find a set's scale are not merged:
  they answer differently by design (most shared notes, weighed notes with fewest accidentals, an exact mode).
- A chord's kind is read once from its notes (`pitch.triad`); a suspended chord counts as major for the key
  although it has no third, and an augmented chord has no say (kept, written down).
- A seven-note scale is written on seven letters where that needs no C♭, F♭, E♯, B♯ or double accidental
  (`scales.spell`); the note half an octave above the tonic is ♭5 / ♭V when it is the fifth note of a
  seven-note scale, ♯4 / ♯IV otherwise (each mode's notes named 1 to 7 once each). Still Python only: the
  names `spell` falls back on, its choice of sharps or flats for the tonic, the text of the loop line.
- The modes: 7 notes spread as evenly as 12 allow, ⌊(12k + b) / 7⌋ half steps for the note k steps up, b from 0
  (Locrian) to 6 (Lydian). Proved up to 24 notes by trying each clock, not for every clock (Mathlib's floor
  lemmas would give it once for all).

### The loop model (four slots)

The loop model of the guides and the live pages (strong and weak root moves, the four roles, the five kinds:
Cascade, Disc, all connectors, signposts and destinations, subdued) is checked point by point against its
author's published script. Ours, not his: reading the motion by the chord's root, and loops of two chords
(kind from the lengths alone). The key plays no part in the model: the home chord can take each role.
#### Four chords in another order

(`spec/lean/MusicSpec/Orders.lean`, `loop_shape.pairings`, `reorderings`.) The 24 orders of four chords are three loops; pair the four chords in the three ways and
  count the strong moves in each pairing: a loop's kind comes from its two pairings (2 and 2 all connectors,
  2 and 1 a Cascade, 1 and 1 a Disc, 2 and 0 signposts and destinations, less subdued). Proved for any notes
  and any symmetric way of calling a move strong, so it holds on a 24-note clock. On 12 notes, four different
  roots fall in 8 of the 10 cases (495 sets):

  | Strong moves in the three pairings | The three loops | Sets of four different roots (495) |
  |---|---|---|
  | 0, 0, 0 | three subdued | 3 |
  | 0, 0, 2 | two of signposts and destinations, one subdued | 18 |
  | 0, 1, 1 | a Disc, two subdued | 108 |
  | 0, 1, 2 | a Cascade, one of signposts and destinations, one subdued | 108 |
  | 1, 1, 1 | three Discs | 24 |
  | 0, 2, 2 | one all connectors, two of signposts and destinations | 54 |
  | 1, 1, 2 | two Cascades, a Disc | 144 |
  | 1, 2, 2 | two Cascades, one all connectors | 36 |

- **Where the loop rests**: read one chord later, a loop rests one slot earlier; the kind never depends on
  the chord it is read from, the slot number always does. Band mode reads the loop from the home chord, so a
  wrong key moves the slot number, not the kind. Both live pages say "rests on Am (vi)". A beat with no chord
  counts as the chord before it when the shape is read (`loop_shape.held`).
- **Loops that rest in a mode** (`hearsight/modes.py`, `MusicSpec/Scale.lean`): labels once a home note and a
  mode are chosen (the chords it rests on as numerals, borrowed or not; the home chord's role; the root move
  into it; whether the notes fit this mode only). Inside a mode a root move is strong exactly when the notes
  are 1 or 3 scale steps apart, except the tritone. A set of notes with the home note fits no other mode on
  that note exactly when it holds both notes of the tritone and one note more. Proved for any four chords: a
  reading is the same in every key and from another chord of the loop. **Still only checked, not proved:** the
  home chord's role and the way home from another chord of the loop (they hold when the loop has the home
  chord once). The seven chords of a scale make 210 loops of four different chords (80 Cascades, 40 Discs, 44
  of signposts and destinations, 22 all connectors, 24 subdued):

  | The home chord in the 120 loops from it | rested on | passed through | a start | floats |
  |---|---|---|---|---|
  | major, Dorian, Phrygian, Mixolydian, minor | 32 | 48 | 32 | 8 |
  | Lydian, Locrian (home note in the tritone) | 36 | 24 | 36 | 24 |

- Ten rules of thumb for any instrument, each a theorem restated (the weak moves from a note are the other
  notes of its augmented triad and of its diminished seventh; skipping one scale note is weak; two notes in
  common means a weak move; leave a chord by a third to rest on it; starting on another chord moves the rest,
  not the loop; four chords are three loops; both ends of the row pin the mode; brighter raises the flat end).

### Harmony trees

`hearsight/harmony_tree.py` (port `theory.js` `harmonyTrees`, page `docs/tree.html`, Tools menu): a chord progression
nested as a tree after Rohrmeier (2020), each part headed by its last chord, a cut explained when the chord before it
waits for the part's head by `waiting.dep`, else a join no rule explains. CKY keeps the three cheapest trees of each
part. The rhythm: each chord's metrical strength from the bars (0 off a bar line, then 1 plus the number of times 2
divides the bar's index, at most 5), and a cut weaker than the strongest place the part could be cut at pays
`-log2` of how often the treebank's experts cut there (the six rates published in music-conjectures,
`notes/problems/harmony-syntax.md`). The rules' costs are set by hand (1 bit a rule, 6 bits unexplained, rhythm weight
1). Costs fitted on the whole treebank stay off the public repository (its licence, CC BY-NC-SA).

Measured on the Jazz Harmony Treebank (Harasim et al., ISMIR 2020; 146 of its 150 tunes, the 4 whose leaves are not
their first chords left out), `scripts/tree_eval.py`: the share of the experts' parts of two chords or more that the
cheapest tree also has. One key per tune, from the treebank.

| Setting | Parts found |
|---|---|
| Default (rule 1, unexplained 6, rhythm 1) | 2493 / 3775 = **66.0%** |
| No rhythm (rhythm 0) | 36.0% |
| Rhythm alone (rules cost nothing, unexplained 0) | 52.9% |
| Unexplained 2 / 3 / 4 / 8 / 12 | 53.2 / 58.0 / 63.2 / 65.5 / 64.7% |
| Pop and rock steps on | 65.1% |
| Key from the head, sus chords as dominants | 66.3% |

For comparison, the certified run of music-conjectures with costs fitted on the treebank finds 70.3% with the rhythm and
56.8% without. Known gap: iiø7 V7 in a minor key (Eø7 A7 in D minor) is not explained by the waiting rules (ii before
V wants a minor ii, and A7 is not in the natural minor), so it joins unexplained; a change of the rule goes through the
Lean spec first.

The three jazz moves (2026-12, always on, tried after the rules and the pop steps as music-conjectures' `JazzRules` does:
a passing °7 a tritone above a major-like chord, a dominant seventh a half step above a dominant seventh, a maj7 a major
third above a maj7; Levine, Tymoczko, Demsey, Rohrmeier) move the scores little: default 2492 / 3775 = **66.0%** (was
2493), no rhythm 36.4% (was 36.0%), pop steps on 65.7% (was 65.1%), key from the head with sus as dominants 66.4% (was
66.3%); rhythm alone unchanged, 52.9%. On the Blues tab's forms (`tree.html`'s two new examples, `Waiting.lean`'s jazz
forms): the jazz blues closes with the pop steps (its ♯iv°7 by the passing °7), the minor blues closes, the descending
blues leaves iiø7 and vi7 waiting (the iiø7 V7 gap above, and ii before a tritone-substitute V), and the major-third cycle
closes on 12 notes only.

Not yet heard: the page's three views (tree, arcs, bands), the examples played, and whether the tree the rhythm picks
reads the phrase as the ear groups it ("Long chords" with and without "Rhythm helps").

### Still open on the theory code, the spec and the guides

Code: `hearsight/moves.py`, `hearsight/variations.py`, `hearsight/triads.py`, `hearsight/webui/theory.js`,
`spec/lean/MusicSpec/`; the guides (`docs/start.html` … `docs/proofs.html`, the sketchpad `docs/sketch.html`;
order and old addresses in `docs/guide_site.js`); checks `scripts/quick_check.py` (15 checks) and
`scripts/mutation_test.py` (1235 planted mistakes). Each entry below says what holds and what is left; the
sessions listened to nothing: every check was on text, numbers and pictures.

#### Tests the user still has to do by ear

(The guides in a browser. Each figure's "Try" line says what to click and listen for, tagged "not yet heard".)
1. **Harmony trees** (`docs/tree.html`): play "Two turnarounds" and "Long chords", tap each branch to hear its part,
   then switch "Rhythm helps" off and on: does the tree with the rhythm group the chords as you hear the phrase?
1. **Sketchpad, the playback first** (everything below is heard through it): C Am F G, played once with Voice-led off, then on; then each Feel, with one chord two bars long. Do the voices of Voice-led stay close, without a
   jump at the return to C? Does Comp keep its rhythm through the long chord? Then Eighths (does it drive?), Backbeat (does the chord answer the bass?), and
   Shuffle on the basic twelve-bar form at 60, 90 and 140: does it swing, or limp when it is fast?
1. **Sketchpad, Start empty** (key of C): Hear the six loops. In C C♯°7 Dm7 G7 (I ♯i°7 ii7 V7), does the bass pull up by half steps, C (1) C♯ (♯1) D (2)? In Em7 A7 Dm7 G7 (iii7 VI7 ii7 V7), is C still felt as home though it is never
   played? Then begin with F (IV), and Keep what songs play next until you want to stop: which chord feels like home?
1. **Sketchpad, What to try**: C Am F G, the F chosen, then Hear one change under each heading. Is Darker darker and
   Brighter brighter? Does Go home settle, and Keep moving lead on? Climb Make it richer one rung at a time: do the
   two-fives come too fast in half a chord's time? Then the same from Dm7 G7 Cmaj7, the G7 chosen.
1. **Sketchpad, Where songs go next** (under What to try): C5 B♭5 with Rock, then F5 against C5; Am7 with Soul and funk,
   then D7; in G major, Cmaj7 B7 with Neo soul, then Em7: does each next chord sound like the style named? Then two
   borrowed dominants in C: E then Am (III to vi), D then G (II to V): does the note from outside the key pull up to the next root?
1. **Sketchpad, Colour your loop**: G Em Am D in G (I vi ii V), the loop plain, then each colour: C Cm (IV iv), B7 before Em
   (III7), E7 before Am (VI7), A7 before D (II7). Is the half step named the one you hear, and does the colour still come home?
1. **Sketchpad, Inside the chords**: Dm7 G7 Cmaj7, Play the guide tones: is it a line to sing? Then tap each note to
   add: do the dashed ones (the avoid notes) rub, and the others not?
1. **Sketchpad, Another section**: C Am F G, Hear each: does the second loop sound like another part of the same song,
   and where does the new home take over (on the pivot, its V or its I)? Then open the Bird blues and loop it.
   The lifts of the same loop: a half step (A♭, then D♭ B♭m G♭ A♭), a whole step with its V and without (D Bm G A): is the
   new home felt on its V or on its I, and is the V in the way when the section loops? Away and back: is G a way home
   (V) or a home of its own?
1. **Sketchpad, How your sections follow one another**: two sections open, Hear the join: does the last chord lead to the
   first one as the line says? Is a section called darker or brighter heard so (the mark, one place, is our choice)?
1. **Sketchpad, What waits**: loop ii⁷ V⁷ Imaj⁷ (Dm7 G7 Cmaj7) and C Am F G: does the loop land where the pile
   empties? (Other note clocks stay off the page for now: the rules are ready for them, the microtonal work decides how
   they are shown.)
1. **Blues**: B1, the basic form then the quick change; B2, the blues scale over I7, IV7 and V7: do the marked notes
   rub, and is the ♭3 over I7 the sound of the blues or a wrong note? B3: each preset.
1. **Jazz**: J1, the guide tones alone then with the roots; J2, each tension against its avoid note; J3, the ladder a rung
   at a time; J4, the Coltrane changes (three homes heard, or one?); J5, each upper structure over the V7.
1. **Chord moves, "Making another progression from one"**: from each start of the menu, pick a chord, take a
   step of each heading (add in front of it, put in its place, start the loop on it), Play after each; then
   chords typed by name ("Cmaj7 Fmaj7", "D7 Dm7 G7 Cmaj7", a loop, a minor key). Does each result sound like
   what its rule's sentence says? Undo and Start again by the mouse and by the keyboard.
2. **The marks under the chords and the line of the chords left** (the progressions' strips and that
   section): does a marked chord sound as leading into the chord it names? Readings to judge, written as
   limits and not patched: D♭7 Dm7 G7 C marks D♭7 as the tritone substitute of V of C, across Dm7 G7 (a chord
   passing up a half step to Dm7 may be what is heard); B♭7 Dm7 G7 C marks B♭7 as the backdoor dominant of C
   across two chords; there is no limit of distance (on drawn charts a target can be 19 chords away). Say
   whether a limit is wanted, and which.
3. **The line of tendency tones under each chord change** (cards, minor cards, strips): follow each voice by
   ear at the three levels ("the leading note B rises to C", "the seventh F falls to E"); the tritone
   substitute said as its dominant (D♭7 → C says what G7 → C says); a major seventh on a home chord is counted
   as a seventh though it is mostly colour.
4. **The cards and the strips**: the catalogue's moves, the three minor forms as cards, the long progressions
   with the two made-up ones ("Home and IV, with applied chords", "Each dominant after its own V and ii").
5. **Theory guide figures**: the cycles of two flips, the augmented triads between the cycles, the positions
   of a loop and the two readings of a loop side by side: each drawn chord is clickable; none listened to.
   - Figure 2 (one flip on the Tonnetz): from C major, P: C and G hold, E sinks a half step to E♭; L: E and G
     hold, C sinks to B; R: C and E hold, G rises a whole step to A; from A minor, P lifts C to C♯, L lifts E to
     F, R lowers A to G.
   - Figure 2b (S, N, H): from C, S keeps E while C and G rise a half step (C♯ minor), N keeps C while E rises
     to F and G to A♭ (F minor), H keeps nothing (C and E down, G up a half step: A♭ minor); Play the chain: one
     note moves at each chord, and both chains end on the same chord.
   - Figure 2c (the Cube Dance on the Tonnetz): click C then D, Play the way: C, Cm, E♭+, E♭, E♭m, D+, D, one
     note a half step at each chord, the augmented triads sounding unsettled; the line C+ then A minor: G♯
     rises to A. Is the sound of each step what its sentence says?
   - Figure 2d (the twelve chords that share a note): from C major, click Gm (R′), then play C to A♭m on figure
     2e (H): G minor keeps G while C and E each travel a whole step (4 half steps in all), A♭ minor keeps
     nothing and moves only 3; does the shared G make G minor sound nearer? Then S, N and R′ in turn (C♯m, Fm,
     Gm): each keeps one note (the third, the root, the fifth), S and N move the others a half step, R′ a
     whole step; is R′ heard as further away? Play all: the three flips, then each corner's three chords.
   - Figure 2e (H on its own): from C major, Play (C then A♭m), then click C♯ and B on the ring after C (every
     note up, every note down a half step). All three move each note a half step; does A♭m, the only one of the
     other kind and with no note of C's, sound closer than its sharing nothing suggests, nearer than G minor
     (figure 2d), which keeps G? Then click each chord of the ring and its H across: is every pair the same
     jolt?
6. **Pad layouts guide**: the seven modes in one sweep, a chord sounding on the pads of its drawn shape, a
   progression in the smooth voicing and in the shapes of the map.

#### The user's notes on the theory guide, and the entries since

Numbered as they were asked; other files cite them by number ("PLAN.md, theory entry 8", "entry 33").

1. **Structure** (the guide read as all over the place, with a lot of text where a figure would show it).
   Done: the Lean part is its own page, `docs/proofs.html` (every id kept: `#lean`, `#read`, `#proved-*`,
   `#tie`, `#maths`, `#m-*`, `#tested`, `#code`); figures first: every section opens with one or two short
   sentences, then its figure, one "Try" line under its controls (tagged "not yet heard"), everything else in
   a closed `<details class="more">` fold, citations behind a small "i" (`<details class="src">`); a link to an
   id inside a closed fold opens it. No visible paragraph over 45 words outside the Sources. **Not heard:**
   every Try line.
2. **S, H and N on the Tonnetz** and 3. **the cube dance on the Tonnetz**: done. Figures 2 (P, L, R) and 2b
   (S, N, H) are one code, `moveFigure` (a patch of the Tonnetz round the key's home chord or its relative,
   start purple, landing green, notes kept ringed, an arrow for each note that moves; for S, N, H the chain of
   three flips after "Show the chain"); figure 2c, the Cube Dance on the Tonnetz (`danceGrid`: a parallelogram
   4 fifths by 3 major thirds holds the 24 triangles once, the four augmented triads its lines up-right), sharing
   the ring's state. The page's own rule, the pairing of the notes a move moves (the pairing that moves least,
   `noteMoves`), is listed in `docs/proofs.html`. **Not heard** (item 5 above).
4. **The cycles of two flips** drawn where they lie on figure 2's Tonnetz (`cycleGrid`: P and L along the major
   thirds, P and R along the minor thirds, L and R along the fifths). Every Tonnetz drawing in the guides has
   right +7, up-right +4, down-right +3; the Exquis-layout drawings keep +1, +4, +9. **Not heard.**
5. **A clicked triangle no longer hides its name** (three layers: triangles, names, corners).
6. **The twelve chords that share a note**, figure 2d (`#shared`): the home chord in the middle, the 12
   triangles that touch it, named (by a side, two notes kept: P, L, R; by a corner, one note kept: N, S, R′ and
   the two-flip names RL, PL, LP, RP, PR, LR). Sources: Kopp ch. 7, pp. 165-191; R′ from Morris (1998) as quoted
   by Capuzzo (2004), p. 178 and note 11 (Morris not read). Code: `triads.R_prime`, `R_PRIME_CHAIN`, `CORNERS`,
   `TWO_FLIPS`, `sharing`; `theory.js` `rPrime`, `sharing`. Proved: `MusicSpec/Sharing.lean` (R′ = L R P = P R L,
   keeps exactly the fifth of a major triad, 4 half steps, leaves the Weitzmann region; N, S, R′ are the mirrors
   through root, third and fifth, from a law on every clock `mirror_reverses_shape`; `sharing` complete,
   symmetric, never H's chord). **Not heard** (item 5).
7. **H, the far side of the cycle**, figure 2e (`#pole`; `MusicSpec/Pole.lean`): from every triad exactly
   three triads are reached with every note moving a half step (all up, all down, and H, the only one of the
   other kind); a triad and its H share no note and make the six notes of its P and L cycle, an octahedron
   whose 8 faces are the cycle's six triads and its two augmented triads; H sends every note through the
   centre to its opposite (the one note a half step away). Drawn flat (`poleFigure`) or **solid**, the default
   (`poleSolid`: turned by drag or arrow keys, a tap chooses a face); the Tonnetz strip beside it is placed by
   the cycle's first chord, never by the chord chosen (fixed grid). Code: `triads.all_half_steps`,
   `hexatonic`, `faces`, `joined`, `opposite`. **Not heard** (item 5).
8. **How often each move is used** (`scripts/move_count.py`, `triads.move_between`, `MusicSpec/MoveNames.lean`):
   the changes between consecutive chords of ChoCo chord charts, each chord reduced to its major or minor triad
   (sevenths and bass folded in; sus, diminished, augmented, power chords and N break the chain), each change
   named by the one of P, L, R, S, N, H, R′ leading there, else the pair from C. Shares of all changes:

   | Set (songs, changes) | P | L | R | S | N | H | R′ from major / from minor | fifths | steps | mediants | half steps |
   |---|---|---|---|---|---|---|---|---|---|---|---|
   | Billboard, chart pop (739, 58,589) | 0.8% | 4.9% | 7.0% | 0.13% | 2.7% | 0.02% | 2.5% / 4.3% | 42.9% | 18.4% | 3.8% | 1.5% |
   | RWC Pop, Japanese pop (100, 10,978) | 1.3% | 5.7% | 5.2% | 0.46% | 3.5% | 0.15% | 0.9% / 5.4% | 31.4% | 18.2% | 6.1% | 3.0% |
   | Real Book, jazz lead sheets (2,828, 121,567) | 2.7% | 2.4% | 4.6% | 0.74% | 7.9% | 0.23% | 2.6% / 13.6% | 35.9% | 7.2% | 5.3% | 6.0% |
   | Weimar, jazz solos (418, 18,199) | 3.4% | 2.4% | 2.7% | 1.10% | 8.8% | 0.33% | 1.6% / 17.6% | 36.0% | 4.7% | 5.9% | 6.5% |
   | Wikifonia, lead sheets of all kinds (4,374, 183,239) | 1.9% | 3.7% | 5.5% | 0.27% | 6.6% | 0.14% | 2.2% / 8.1% | 45.4% | 9.0% | 4.7% | 2.5% |
   | Nottingham, folk tunes (905, 40,877) | 0.3% | 0.8% | 3.7% | 0.09% | 2.7% | 0.00% | 0.5% / 6.6% | 64.9% | 8.1% | 1.2% | 0.7% |
   | When in Rome, classical analyses (360, 39,558) | 1.9% | 2.3% | 4.3% | 0.06% | 17.2% | 0.06% | 0.6% / 4.2% | 51.2% | 4.5% | 2.3% | 1.3% |

   Pop by set, share and songs holding the move (from major / from minor):

   | Move | Billboard (739 songs, 58,589 changes) | Isophonics (218, 14,933) | USPop 2002 (187, 17,593) | Rock Corpus (176, 15,841) |
   |---|---|---|---|---|
   | P (C Cm / Cm C) | 0.64% 89 / 0.17% 36 | 1.06% 33 / 0.18% 11 | 0.38% 21 / 0.08% 5 | 0.17% 11 / 0.03% 1 |
   | L (C Em / Cm A♭) | 1.77% 171 / 3.16% 239 | 1.69% 56 / 2.54% 71 | 2.27% 62 / 5.43% 82 | 2.01% 33 / 3.26% 50 |
   | R (C Am / Cm E♭) | 4.23% 306 / 2.74% 222 | 3.72% 93 / 2.44% 72 | 4.75% 103 / 2.40% 65 | 3.90% 58 / 2.54% 44 |
   | S (C D♭m / Cm B) | 0.04% 9 / 0.09% 18 | 0.01% 2 / 0.09% 8 | 0.04% 4 / 0.21% 11 | 0.12% 4 / 0.23% 7 |
   | N (C Fm / Cm G) | 1.88% 180 / 0.86% 100 | 3.11% 67 / 1.75% 50 | 1.64% 48 / 0.68% 27 | 2.03% 29 / 0.73% 19 |
   | H (C A♭m / Cm E) | 0.01% 4 / 0.01% 4 | 0.01% 1 / 0.03% 2 | 0.00% 0 / 0.03% 2 | 0.01% 1 / 0.01% 1 |
   | R′ (C Gm / Cm F) | 2.48% 143 / 4.25% 271 | 1.67% 47 / 4.09% 99 | 2.20% 44 / 4.79% 81 | 1.33% 23 / 2.37% 55 |
   | the seven named | 22.3% | 22.4% | 24.9% | 18.7% |
   | fifths, same kind | 42.9% (C F 20.23% 609, C G 18.49% 557) | 47.0% | 38.6% | 44.5% |
   | whole steps, same kind | 18.4% (C D 9.26% 478, C B♭ 7.15% 409) | 14.1% | 16.6% | 19.6% |
   | mediants, same kind | 3.8% (C E♭ 1.37%, C A 1.11%, C A♭ 0.66%, C E 0.45%) | 5.3% | 3.1% | 3.7% |
   | half steps, same kind | 1.5% | 1.9% | 1.3% | 1.0% |
   | tritone, same kind | 0.1% | 0.2% | 0.1% | 0.0% |
   | other kind, no name | 11.1% (C Dm 4.54% 314, Cm B♭ 3.58% 265, Cm D♭ 1.26%, C Bm 1.20%) | 9.1% | 15.5% | 12.4% |

   Read: the fifth between two chords of the same kind is the most used change by far; R and R′ come next
   among the named moves (R′ from minor is ii to V); N is the minor key's V to i (17% in the classical set);
   the whole step of the same kind is a pop and rock habit; half steps and S come with jazz; folk is fifths
   (65%); H stays under 0.4% everywhere. Limits: a loop repeated counts each time; sevenths folded; the Rock
   Corpus names no performer for many songs; 12-note names. Also run, close to their neighbours: Chordify,
   Robbie Williams, JAAH, the Jazz Corpus, Band-in-a-Box, Mozart's sonatas. Not fetched: Chordonomicon (its
   host is refused from the cloud). The guide gives the shares and 3 to 5 songs per move in the folds of
   figures 2, 2b, 2d and 2e, their "Heard in" lines (none heard). `docs/move_counts.js` holds the published counts.
9. **The Tonnetz on a torus**, figure 3b (`#torus`; `torusFigure`, `triads.torus_position`, `torus_note`,
   `torus_cell`; `MusicSpec/Torus.lean`): 3 places round the short way (major thirds) by 4 the long way (minor
   thirds), the 12 places holding the 12 notes once (12 = 3 × 4), the fifths a (3, 4) knot, on 24 notes two tori;
   the pairs of flips light their cycles; Unroll / Roll up from the flat Tonnetz to the torus. Sources: Crans,
   Fiore, Satyendra, section 5; Open Music Theory, "The Tonnetz"; the 3 by 4 reading is ours. **Not heard.**
10. **The chords a half step away**, figure 2f (`#near`; `MusicSpec/Near.lean`; `triads.largest_step`, `near`):
    `largestStep` (how far the note that moves most goes) is a distance on the 28 chords of the Cube Dance; from
    every triad exactly nine are a half step away note by note (P, L; S, N, PL, LP; H, +½, −½); at most two half
    steps in all gives seven (P, L, R, S, N, PL, LP). Sources: P(m,n) of Douthett and Steinbach (1998) as Reenan
    and Bass (MTO 2016) define it (the definition p. 243, Fig. 1 p. 244); Tymoczko (MTO 2010) for the taxicab
    distance. **Not yet heard.**

11. **The diminished seventh chords between the P and R cycles**, figures 2g and 2h (`#dim7`; `triads.DIMINISHED`,
    `OCTA`, `dim_region`, `dim_ring`, `octa_neighbours`, `octa_path`, `octatonic`, `square_faces`, `far`;
    `MusicSpec/Octatonic.lean`): the Cube Dance's build with minor thirds for major thirds: a ring of the 27 chords
    and a square antiprism of a chord's P and R cycle (no H here; a minor third is a quarter turn; on the pads a
    diminished seventh lies on one down-right line). Sources: Douthett and Steinbach 1998 (Power Towers, pp.
    255-256); Open Music Theory (the P and R cycle; tritone substitution). **Not heard.**
12. **The mirror, "negative harmony", with a movable axis**, figure 3c (`#mirror`; `pitch.reflect`,
    `triads.MIRRORS`, `mirror_of`, `home_mirror`, `flip_mirror`, `modes.mirror_mode`; `MusicSpec/Mirror.lean`): a
    mirror swaps a and b and sends x to a + (b − x); with the home chord's root and fifth it is "negative harmony"
    (C ↔ Cm, Dm ↔ B♭, G7 to C A♭ F D). For every clock: the mirror undoes itself, reverses distances, two make a
    transposition; on 12 notes it commutes with every word of flips, sends Lydian ↔ Locrian, major ↔ Phrygian,
    Mixolydian ↔ minor, Dorian ↔ Dorian. Sources: J. Hook, *Exploring Musical Spaces* (2023), pp. 191, 213-214,
    120, 310, 328-329; R. Cohn, *Audacious Euphony* (2012), p. 62; the name and the root-and-fifth axis from
    Wilkinson's introduction to Levy (entry 24). **Left:** not yet heard; chords on other clocks not in the spec
    (only the shapes), so the chord-level facts are for 12; that the mirrors are exactly the moves commuting with
    the flips (Hook's centralizer) is not proved.
13. **The theory guide on separate pages**, no change of content; then re-cut as the journey of entry 33. Shared,
    not copied: `docs/theory_pages.css` and `docs/theory_pages.js` (the key, the sound of the figures, the pads,
    the Tonnetz helpers, `TheoryPages.run`); the music only in `theory.js`. An old address `theory.html#id` goes on
    to the page that holds `id` (`docs/guide_site.js`, `MOVED`).
14. **Change a chord: one figure, several measures**, figure 2i (`change.html#change`; `triads.flips`,
    `voice_leading`, `change_name`, `changes`, `MEASURES`, `distance`, `ranked`; `MusicSpec/Change.lean`): "I am on
    this chord: where can I go, and what will it sound like?" The Tonnetz of the key, the 23 others shaded by the
    measure chosen (Notes kept, Half steps, Flips, Flips + fifths), grouped nearest first, each row with its
    numeral, short name, the voices that move, ▶ and go; a trail. Songs as an overlay (off at first, never
    reorders): each row's share in McGill Billboard (`docs/move_counts.js`, marked partial). **Left:** a run of
    `move_count.py jams ... --write` on the PC to fill every row of the songs' table; not yet heard.
15. **The mirror figure: the mode you land on, borrowed chords, Slide** (`MusicSpec/MirrorModes.lean`;
    `modes.borrowing`, `slide`, `mode_from`, `same_home_mode`, `home_chord_mirror`): a mirror sends a major scale to
    a major scale; on the same home note 7 mirrors give the 7 modes once; from the home chord's twin
    major↔minor, Mixolydian↔Dorian, Lydian↔Phrygian, Locrian↔Locrian; borrowing (the signed steps along
    Locrian…Lydian to the nearest mode holding the chord) is negated by the mirror; slides alone reach all seven
    modes; slides and mirrors a dihedral action on the 7 modes. The readout of figure 3c says the three readings
    ("Same home note", "Home chord's twin", "Home note goes to"). Borrowing decided on C and carried by moving
    the notes (all cases at once ran out of memory). **Not yet heard** (what to play under "Listen for").
16. **Fixed grids**: figure 2i's Tonnetz is the key's (tonic at [0, 0], `CC_BOX`), the same from every chord;
    figure 3c's box fixed per key and mirror. Left as explicit controls that redraw: the start-chord buttons
    (from major / minor) of 2, 2b, 2e, 2h and the cycle, mirror, loop and layout choosers. The rule is in
    CLAUDE.md. Figures 2d and 2f folded into 2i (ids `#shared`, `#near` kept as anchors). **Not yet heard.**
    *The key first (the user's direction: "explain things with the key", the Tonnetz as a visual anchor).*
    The page opens on **The key on the grid**: figure 2i starts on a view of its own, The key, the strip of the key's
    six chords (Dm F Am C Em G in C) strong round home, each numeral, the notes from outside and the root's move in the
    list. Notes kept, Half steps, Grid steps (P, L, R) and Grid steps + fifths are its other buttons. The three
    neighbours come after it, and their line says the numerals first. This replaces "the three flips first". `chains.html`
    stays the maths page: each figure's lead now says what the shape does to a key. **Not yet heard**: C E Am in figure 2i.
17. **Seventh chords and other shapes**, now the tab Richer chords (`docs/shapes.html`; `hearsight/shapes.py`, 20
    shapes; `triads.pairings`, `voices`; `MusicSpec/Shapes.lean`): the footprint (the drawing with the least sum of
    grid steps between every two notes: ours), the mirror of each shape (7 ↔ ø7, maj9 ↔ m9; m6 → 7 one way), the
    chords one voice a half step away, the triads inside each shape, the seven sevenths of each mode; figures A
    "The shapes", B "Change a seventh chord"; C "Progressions with shapes" moved to the tab Jazz as figure J1 (entry
    17b); one fixed grid per key. Sources:
    Tymoczko (Bridges 2009, p. 33; MTO 2010), Cohn (*Audacious Euphony*, pp. 6, 150-158), Douthett and
    Steinbach's P(m,n). **Left:** not heard by anyone; shapes on other clocks proved for their distances only;
    chord-scale names and voicings (drop 2, shells) not built; Tymoczko's *A Geometry of Music* not cited for it.
17b. **Jazz**, a tab after Blues (`docs/jazz.html`): figure J1, the progressions of sevenths moved from Richer
    chords (`shapes.html#progressions` forwards), with a switch "Whole chords | Guide tones only": each chord's third
    and seventh drawn and played over its root (`shapes.guide_tones`, `guide_steps`; `theory.js`'s `guideTones`,
    `guideSteps`; a suspended note or a sixth stands in where there is none, our rule). Source: Tymoczko, *A Geometry
    of Music*, §10.1, p. 353. The guide tones in `Shapes.lean` (`guideTones`, compared on every shape on every root;
    the two-five-one and the falling fifths on them proved), their steps through a progression tested only.
    Figure J2, tensions and avoid notes: the key's seven sevenths, each tension added on top, an avoid note a half
    step above a note of the chord (`shapes.tensions`, `key_tensions`; `Shapes.lean` `tensions`, `major_avoid_notes`;
    Tymoczko p. 354 after Levine, *The Jazz Piano Book*).
    Figure J3, jazz up a loop: a pop loop climbed a rung at a time, sevenths, two-fives, tritone subs, ninths
    (`variations.ladder`, `theory.js`'s `jazzLadder`; stated and checked in the spec). Figure J4, forms
    (`shapes.FORMS`): four turnarounds, the chain of dominants (the twelve-bar jazz blues after Steedman, 1984, moved to
    the Blues tab, 17c), the Coltrane changes (`coltrane_cycle`, `Shapes.lean` `coltraneCycle`, its three homes an augmented triad, proved) and
    rhythm changes, an A section and the bridge (Levine, *The Jazz Theory Book*, ch. 11, pp. 237-243; the sevenths ours). Figure J5, upper
    structures: the nine triads of the shorthand notation over the key's V7, each with the tensions it adds
    (`shapes.UPPER_STRUCTURES`, `upper_structures`; `Shapes.lean` `upperStructures`, `upperTensions`, `upper_from_C`,
    `upper_shift`; compared by `spec_test.py` on every root, `upper.tsv`; source Levine, *The Jazz Piano Book*,
    ch. 14, pp. 109-124, the tensions computed and agreeing with his chart). The tab is in French (`docs/i18n/fr/jazz.txt`).
    Math fun, figure 3f: Gollin's sevenths in three dimensions (Gollin 1998, pp. 196-200): a 2×2×2 block of his
    lattice (axes 4, 7, 10), dominant sevenths up, half-diminished down, a tap plays one and lights the sevenths
    sharing three notes (one, a whole step away: C7 and Eø7) and two; Play walks a chain of such flips
    (`shapes.seventh_flips`, `gollin_note`, `gollin_chord`; `Shapes.lean` `seventhFlips`, `gollin_edges`,
    `one_three_note_flip`, `seventh_flips_shift`; `gollin.tsv`, 95 tables). In the lattice two tetrahedra share at
    most an edge, never a face, even where their chords share three notes. Not yet heard.
    **Left:** not heard by anyone (J1-J5); voicings (drop 2, shells) not built; rhythm changes' A section only once,
    not the whole AABA.
17c. **Blues**, a tab between Other keys and Jazz (`docs/blues.html`), on the fixed Tonnetz of the key. Figure B1,
    the twelve bars as a loop (two steps a bar, a bar of one chord held for both), the basic blues or the quick change
    (Levine, *The Jazz Theory Book*, ch. 10, Figs. 10-2 and 10-3, p. 221): every chord a dominant seventh, said and
    proved. Figure B2, the blues scale or the major blues scale (`scales.SCALES`) over I7, IV7 or V7, each note the
    chord's, a tension, or rubbing a half step against a note of the chord, either way (our rule; Levine pp. 219,
    230-234; Open Music Theory v2, Lavengood, pp. 573-575; Temperley, *The Musical Language of Rock*, §5.4,
    pp. 101-107; Tymoczko §10.6, p. 374); the pads show the scale's key; "Play over the twelve bars" follows B1's form.
    Figure B3, presets: the quick change, minor blues (Fig. 10-5, p. 224; i and iv drawn as m7 and the altered
    dominants as plain 7, ours), jazz blues (Steedman 1984, moved from Jazz J4), bebop blues (Fig. 10-4, p. 222) and
    Bird blues, Levine's descending blues (Fig. 10-9, p. 228). `shapes.BLUES_FORMS`, `blues_bars`, `blues_scale`,
    `blue_notes`; `MusicSpec/Blues.lean` (`bluesForms`, `blueNotes`; `forms_twelve_bars`, `plain_blues_dominant`,
    `minor_blues_shapes`, `blue_notes_from_C`, `blue_notes_shift`, `blue_third_rubs`), `blues.tsv` (96 tables);
    `theory.js`'s `bluesBars`, `blueNotes`; the page's `barsFigure` and `blueFigure` compared by
    `guide_page_test.py` (kind "blues"); five planted mistakes. Glossary: twelve-bar blues, blues scale, blue note.
    In French (`docs/i18n/fr/blues.txt`). **Left:** not heard by anyone (B1-B3); the blue notes between the keys
    (bent, sung) cannot be played on the pads; no shuffle feel, the bars play straight.
18. **Keys and modes**, now the tab Bright and dark (`docs/keys.html`; `modes.chain`, `chain_step`, `brighter`,
    `characteristic`, `relatives`, `mixture`, `MIXTURE_LOOPS`; `MusicSpec/ModeChain.lean`): for every clock a step
    along the chain of a generator changes one note; on 12 notes each mode is a window of seven fifths; Locrian
    and Lydian differ in five notes as sets; the characteristic note (Lydian ♯4, Mixolydian ♭7, Dorian 6,
    Phrygian ♭2, Locrian ♭5) and the mixture's reading are our rules. Sources: Tymoczko, *A Geometry of Music*,
    pp. 108-112, 4-7, 169-181; Johnson, pp. 26-27. **Left:** harmonic and melodic minor's modes, and loops that
    change home, not built; figure 2's pentatonic triads not heard.
19. **Review: the half-step zone, numerals, +½ / −½**: figure 2i's Half steps is the zone of the nine chords
    where each note moves at most a half step (`triads.near(t, 1, 3)`), drawn round one copy of the chord on the
    fixed grid (`CC_BOX` 14 × 6 half edges); a chord of the same kind a third away is named by its numeral from
    the chord (`triads.change_label`, a display rule listed in `proofs.html`); T1, T11 named +½ and −½. Figure B
    of shapes.html keeps its list. **Not yet heard.**
20. **A tap plays the chord alone; the home chord stays in sight**: on every figure a tap or a row's ▶ plays
    that chord alone; sequences are buttons marked `data-seq`; the key's home chord keeps an orange outline
    (`theory_pages.js` `isHome`, `homeMarks`); three states apart: home, the chord you are on (.on), the chord
    tapped (.snd). `scripts/guide_taps.mjs` presses every control in happy-dom (`guide_page_test.py` kind
    "taps"). **Not yet heard; not yet tried on a phone.**
21. **Change a chord: a fourth measure, flips + fifths** (`triads.fifth_up`, `fifth_down`, `steps_with_fifths`,
    `fifth_path`; `MusicSpec/FifthSteps.lean`), from C. L. Krumhansl, "Perceived Triad Distance", JMT 42/2 (1998),
    pp. 266-272 (her Model 3, D, P, R, L; her data from C major only, the count from other chords ours; our D is
    Hook and Lewin's D⁻¹). Wording after A. Milne and S. Holland, J. Math. Music 10/1 (2016), p. 19 and Fig. 3,
    p. 16: with no key, notes kept fit listeners best (.88), this count .83, half steps .72; so the legend no
    longer calls this count the best fit, and the Listen-for lines give both studies, then ask. Douthett and
    Steinbach 1998 read (pp. 243-256) and second-hand citations replaced. **Not yet heard** (Try: C then G against C
    then E).
22. **Keys and modes rebuilt round the line of fifths** (`modes.line_position`, `line_place`, `line_centre`,
    `mode_window`, `SUPERMODE`, `line_reading`, `SECTION_PAIRS`; `MusicSpec/LineOfFifths.lean`), after D.
    Temperley, "Scalar Shift in Popular Music" (MTO 17(4), 2011) and *The Musical Language of Rock* (OUP 2018, ch.
    2, § 3.3, § 9.5), N. Biamonte (MTS 32(2), 2010), Clough and Douthett 1991, Carey and Clampitt 1989. A set fits a
    mode exactly when its span is 7 places or fewer; it lies in major and minor exactly when its span lies in −4
    to +5. Our rule: the window that keeps a set narrowest for ♭V/♯IV and ♭II/♯I; the centre unweighted
    (Temperley weights by frequency). Figure 1 the strip of fifths with the mode's window; figure 2 loops on the
    strip with "Compare with" (verse and chorus pairs, Temperley 2018 p. 207). **Not heard by anyone.**
23. **Play all 24 chords once: tours of the P, L, R graph**, figure 3d (`chains.html#tours`; `triads.TOURS` (LR,
    PRLR, PLPLRL, PRPRPRLR, PRPRLRLR), `tours`, `tour_kinds`, `key_stretch`; `MusicSpec/Tours.lean`), from G.
    Albini and M. P. Bernardi (MCM 2017, pp. 221, 224), R. Cohn 1997 (JMT 41/1, p. 36) and 1998 (p. 291), Krumhansl
    1998 (p. 275). 62 Hamiltonian cycles from each chord, 8 kinds up to symmetry (tested only). **Heard** (the user:
    the whole tour, fine). Left: the count has no source to compare with (Albini and Antonini 2009 not read).
24. **Sources corrected after the readings** (P. Wilkinson's introduction to E. Levy, *A Theory of Harmony*, SUNY
    2023; Levy chs. 2, 3, 5; J. Hook, "Uniform Triadic Transformations", JMT 46, 2002; Krumhansl and Kessler 1982;
    Cohn's review of Lerdahl, 2007): "negative harmony" and the root-and-fifth axis are Wilkinson's (pp. viii,
    x-xi); Levy's polarity is about the tonic (major to Phrygian, pp. 16-17), and his pairs round C are the
    root-and-fifth mirror's (`Clock.reflect_root_fifth`); two flips on triads are a schritt, not a transposition
    (Hook pp. 74, 120 n. 15); `KK_MAJOR`/`KK_MINOR`: the 1982 paper shows the profiles only as a graph (p. 343),
    the numbers' own source is not among the books read (Cohn 2007 p. 111 quotes two from Krumhansl 1990 p. 30).
25. **The chord moves as Hook's triples** (`MusicSpec/UTT.lean`, `hearsight/utt.py`; Hook 2002, pp. 63-81, 111,
    114, 120): a uniform move as ⟨sign, t⁺, t⁻⟩, its product, inverse, τ; for every clock the group laws; on 12
    notes our moves as triples, L and R making exactly the 24 triples with τ = 0, the triples commuting with every
    mirror exactly those with τ = 0 (ours), the five tour words schritts. The converse "a schritt of order 24
    tours" is false (P P P P P R). **Left:** no `theory.js` copy and no figure (`proofs.html` lists it as Python
    and Lean only).
26. **The pentatonic triads as presets of `keys.html` figure 2**, after N. Biamonte (MTS 32(2), 2010, pp. 104-106,
    Examples 20-21): her five structures (`modes.PENTATONIC_TRIADS`); a fourth window −3 to +8, where ♭VI reads as
    ♯V, taken only when strictly narrower; `root_run` (at least `ROOT_RUN` = 3, our threshold) and `two_forms`
    (her cross-relations). **Not heard:** whether 4 and 1 sound more settled than 2 and 5, whether the
    cross-relations go when the thirds go (power chords, her p. 104).
27. **"How near is another key?"**, the tab Other keys (`otherkeys.html`; `modes.key_move`, `shared_notes`,
    `LERDAHL_REGIONS`, `lerdahl_distance`, `KK_QUOTED`; `MusicSpec/KeyNear.lean`): three measures side by side,
    never added up: the slide and the notes shared (ours; shared = max(7 − |slide|, 2)), F. Lerdahl's regional
    distance as printed (*Tonal Pitch Space*, 2001, Fig. 2.27a, p. 69; from a major key only), Krumhansl and
    Kessler's correlations only as Cohn quotes them (MTS 29(1) 2007, p. 111; second hand). **Not heard:** which
    key sounds nearest after the home cadence, and whether that order matches one of the three.
28. **Chords as blocks or arpeggios, one option for every guide**: a Chords menu in every guide's bar
    (`GuideSound.controls`, `transcriptor.guideChords`, default block); `GuideSound.strike` plays an arpeggio
    bass first then rising, on the audio clock, the step min(0.23 s, half the chord's length / (notes − 1)); the
    live page unchanged. **Not heard:** nothing is claimed of how it sounds.
29. **From the user's first listening**: a scale played one note at a time (`GuideSound.step`); figure 3 of
    Other keys made plain (a legend, the cadences as two labelled rows of buttons, lit as they sound).
    **Heard** (the user's words): Bright and dark figure 1 (the modes sound darker step by step, Lydian to
    Locrian), figure 2 (loops inside the window sound closer to home than those spanning wider; its pentatonic
    triads keep their own "not yet heard"), Math fun "Play all 24 chords once" (fine), marked with a solid chip
    `.heard-mark`. Still not heard: Other keys figure 3, Flips + fifths.
30. **From the user's listening on the phone**: every sequence lights the sounding chord on its own grid
    (shapes figures B and C, the tour, figure 2i), nothing left lit at the end; arpeggios on the on-screen Exquis
    fill each note's pads as it starts (`GuideSound.onsets`, `GuideExquis.lightSteps`), dropped by the next chord or
    a stop. **Not heard:** the lights on a real Exquis not tried.
31. **A scale played as a hand plays it, legato** ("modes are still abrupt"): the shared player's
    `player.release(after, tau)` (`sound.js`: let go under a damper, exp(−t / tau)); `GuideSound.step(midis,
    shape)` with `STEP` (`docs/guide_sound.js`): beat 0.42 s, the first note alone, the last held 1.2 s then let
    go with lastTau 0.3 s, overlap 0.04 s, tau 0.09 s (never three notes at once), melody level 0.8; the layouts
    sweep the same (NOTE 0.4 s). Measured in Chromium: no drop over 1.4 dB within 10 ms on the synth. **Not heard
    yet: the values are to be tuned by ear.**
32. **Planned, not built: what a chord change does** (a separate pull request). The user, on "Change a chord":
    the measures say how near a chord is, not what going there does; he wants the notions of the chord moves
    guide there (uplift, add tension, resolve). Plan: a fifth view "What it does" on the same fixed grid, each
    reachable chord carrying one or two words computed from the two chords and the key, never written by hand:
    *resolve* and *add tension* from the tendency notes of `hearsight/moves.py` (12 notes, said so), *lift* and
    *darken* from the places on the line of fifths (`hearsight/modes.py`, every clock), *colour on the spot* (the
    root stays, one note moves a half step) and *slide* (every note moves the same way). A named move of the
    catalogue shows its name and sentence with a link, no copy. An "I want to…" filter lights the chords that do a
    thing from the chord picked. First step: the rules in Python and Lean with the table for every pair of triads
    in a key, checked against the catalogue's 28 moves; disagreements listed for the user. **Open with the user:**
    whether these six words are the ones meant, a fifth view or a second label in every view, the seventh chords
    at the same time or later.
33. **The guides as a public site a beginner can walk through** (begun; five steps done, the public build ready).
    The user: the pieces are good, the order and the first glance are not; a visitor with little music and no need
    of the maths should not be frightened; notions grow from tab to tab and none is taken for granted; something
    to play as early as possible; the maths last; the live listener a tool, not the main page.
    - *The journey* (`docs/guide_site.js`, checked by `scripts/guide_site.test.mjs`): tabs Start, Notes, Chords,
      Loops, Modes, Moves, Grid, Sevenths, Keys, Blues, Jazz, Math, Proofs (one word each in the row, the plain name as title:
      Start, Notes, Chords, Loops, Bright and dark, Moves that work, The grid of chords, Richer chords, Other keys,
      Blues, Jazz, Math fun, What is proved); pages `start.html`, `notes.html`, `chords.html`, `loops.html`, `keys.html`,
      `moves.html`, `change.html`, `shapes.html`, `otherkeys.html`, `blues.html`, `jazz.html`, `chains.html`, `proofs.html`; a Tools menu (the
      live listener, the sketchpad, the layouts; inside the app its live and study mode); Previous / Next at each
      page's foot; `theory.html` forwards every old address.
    - *Rules of a page*: the first screen is one figure to play, two sentences and one "Try", no formula,
      citation or table; a notion not yet introduced may be heard and named as a chip linking to its tab
      (`<a class="term" data-term="...">`), never used to explain; text under "More", sources behind "i"; the
      on-screen pads by default.
    - *The order kept by a test*: `GuideSite.GLOSSARY` (77 notions, each its home tab and id, a one-sentence
      definition with no claim about how anything sounds); `scripts/term_order.mjs` and
      `scripts/term_order.test.mjs` read the journey's HTML at two levels (first glance; folded) and fail on a term
      used before its home tab (a chip excepted): a **ratchet** against `scripts/term_order_baseline.json`, lowered
      with `node scripts/term_order.mjs --accept`. Early uses at first glance are zero on every tab. Limits: text a
      script writes is read only for Moves that work's cards; a word with two meanings counts in both.
    - *First screens done* for Notes, Chords, Loops, Bright and dark, Moves that work (cards of triads first,
      "With richer chords" a switch, `data-switch`), The map of chords (the key on the grid first; the three flips came first before), Start ("Learn to
      write music by ear and by shape": four loops, the journey tab by tab, Tools), Richer chords, Other keys.
    - *The public build* (`npm run site`: `out/site/`, then `scripts/site_check.py`): `build_guides.mjs --site`
      takes the single-file guides and per page (`publicPage`) removes the app's menu, sends the Tools menu's live
      listener to `docs/live.html`, links the repository's files to the public repository, adds a description
      (`GuideSite.ABOUT`), an icon and a footer (the samples' licence: Fluid R3 GM, CC BY 3.0); the technical pages
      (`architecture.html`, `scoring.html`) are built with them. `site_check.py`: every local link and anchor
      resolves (old addresses through `MOVED`); nothing loaded from another host; no absolute local path, private
      address, e-mail, root path of a server (but `/api/lights`); the private terms as
      `commit_guard.py` reads them (a song may be named); no file over 2 MB but the samples. First run: 17 pages, 0 findings.
    - *Done:* the public site is at https://hearsight.app. Vercel builds it from the
      public repository (`vercel.json`, `scripts/vercel_build.sh`: the samples, the build, `site_check`; a
      finding fails the build): production from main, a preview for every other branch and pull request. Start
      is the site's address (`index.html` is a copy of `start.html`). The private terms are looked
      for on the maintainer's computer only (the git hooks), never on GitHub. Licence: Apache-2.0.
      `GuideSite.SITE_REPO` is the public repository.
    - *A limit*: the live listener needs the program and its models on a computer; the static site shows what it
      does and how to install it.

    *Left to do, in this order* (merged as it stands; the user: "we will fix more things later"):
    1. *Math fun*: bring in the one-octave shapes (figure 3e, its own pull request, to merge after this one and
       after the piano view; whoever merges second renumbers its planted mistakes), then the tab's first screen as
       the others' (a title, two sentences, one thing to play; early uses already 0 at first glance).
    2. ~~*Three planted mistakes for Richer chords' new figures*~~ (done with the sketchpad, entry 35:
       1010-1012). None yet for `publicPage` and `site_check.py`.
    3. *Listening with the user*: every figure added in steps 3 to 5 is "not yet heard" (Notes 1 to 3, Chords 1 to
       3, Loops 1 and 2, Moves that work's "Home, and two ways back", Start's four loops, Richer chords' two). A walk
       from Start as a beginner, saying where one stumbles.
    4. *What the order check still shows*: 110 early uses inside folds (Loops 41, Moves that work 53 behind its
       switch, Notes 10); the words under each chord change on Moves that work's cards are not read; the
       glossary's 77 definitions not yet read by the user; the pentatonic triads still on Bright and dark.
       Seventeen notions have a home that does not use them yet (whole step, sharp and flat, triad, arpeggio,
       progression, Ionian, diatonic, chromatic, relative and parallel keys, subdominant, slash chord, inversion,
       voicing, modulation, transposition, pentatonic: the list at the time of the glossary; some homes since
       written).
    5. *Small things seen*: ~~Other keys' "Play home" button unstyled~~ (done, with the Jazz tab's); the guides' bar (Key, Chords, Sound) takes
       two lines on a phone and pushes the first figure down; ~~Tools lists a sketchpad "to come"~~ (built, entry
       35); the technical pages still say Transcriptor for the app. *The sketchpad's "What to try"* (the user, on
       the phone preview: "a lot of What to try are a bit useless and with verbose text"): fewer suggestions, the
       ones that change what is heard first, each a chord name and a few words, the rest folded or dropped. Done
       ("Composing: from a loop to a song"): one intention at a time, four changes, the rest folded.
    6. *Before publishing*: `uv run scripts/quick_check.py` and `npm run site` on the PC (the private terms
       can only be read there); `scripts/move_count.py --write` on the PC; the fresh public repository
       (one commit, created by the user). Done (above): the LICENCE (Apache-2.0; the
       samples are Fluid R3 GM, CC BY 3.0, credited in the footer), `GuideSite.SITE_REPO`, the host (Vercel,
       https://hearsight.app).
    7. *After the first version*: the words of the chord moves guide in The map of chords (entry 32, three
       questions open with the user); a second full run of the planted mistakes.
    8. *Start begins at the piano* (the user, 2026-12-07: musicians may not know the Tonnetz; then "more seamless,
       a wow effect when shared"): a dark stage that fills the window, held while a title and six cards scroll over
       it, the drawing a function of the scroll position (no step-by-step transitions; a camera, the viewBox, closer
       in on a tall window), in six steps (`docs/start.html`, `#st-story`): one octave of
       a piano with each key named; three notes struck together (C E G, D F A, D F♯ A: the piano does not show which
       is bright); the keys taken away; the same notes moved onto the map of chords (the loops' figure's grid, in C,
       never moved; the notes that come twice split off), C E G ringed all along so the reader follows them to their
       triangle; the triangles major (up) and minor (down) to tap; the Instrument button shown. Each step links to its
       tab. "Piano key" is a notion of its own in the glossary, so that a piano's keys are not counted as early uses
       of a key. Not yet heard, and not yet seen on a real phone. The serif of the titles is the system's (no web
       font: a font host would see every visitor; a self-hosted font is possible later).
    9. *One look for the whole site* (the user, 2026-12-07: the other tabs read as a "lab notebook"; a unified light
       and dark mode in Start's style; Start needs a cue to scroll, and its opening blur left too abruptly). Done:
       the guides' palette (`tokens.css`) is Start's, warm paper in light and a dark hall in dark, with colours by
       meaning (`--major` amber, `--minor` blue, the chord lit amber, its neighbours green, home orange); titles in the
       system serif (`--font-display`); the top block in the page's paper; on a phone the tabs on one sideways row and
       the bar on one line (Chords and Sound behind a button, `guide_sound.js`); captions led by Try and Listen for
       labels; Start's stage follows the theme, a Scroll cue, the opening blur cleared by the scroll. Loops' section 3
       told as one story (home and away, where the push lands, when the loop lands away from home), the sources kept
       behind "i"; the Japanese names no longer shown on Moves (kept in `moves.py` and the spec). Left: shorter
       captions tab by tab, each tab's opening as a stage with its first figure, other traces of how a tab began.
       Not yet seen on a real phone.

    **Open with the user:** the five tab words chosen for him (Modes, Moves, Map, Sevenths, Keys), English only at
    first, the sketchpad in the first version or after. Not seen on a real phone: the tabs, the chips' notes
    (seen at 390 px only).
34. **One-octave regions of the pads**, figure 3e (`chains.html#regions`, in Math fun; `hearsight/regions.py`;
    `MusicSpec/Regions.lean`; `theory.js` `isRegion`, `regions`, `regionSwaps`, `periodBasis`, `padCopy`): a
    one-octave region is a set of pads in one piece holding every note once (the octave under one hand),
    touching by "thirds" (four neighbours) or by "pads" (six). Enumerated on 12 notes, up to moving: 747 regions by
    "thirds", 3,487 by "pads"; on the Exquis's 61 pads with the tilted Tonnetz 4,728 and 25,212 placed regions,
    every one reached from any other by one-pad swaps; widths 5 to 11 by thirds, 4 to 11 by pads (the 3 by 4 block
    of the torus: 5); at most 12 whole triads. That swaps link every region, and the two counts, are proved with
    Mathlib in a separate repository of conjectures (sources in the module's docstring). The Pavement view: a
    region's copies moved by all periods (basis (3, 0) and (0, 4) with the pads' steps) cover the grid with no gap
    and no overlap (`copyOf_period`, `block_pavement`). **Not yet heard.**
35. **The sketchpad** (`docs/sketch.html`, in every page's Tools menu, Start's Tools list and under Loops' "Make
    a loop"): a loop of 2 to 24 chords of ½, 1 or 2 bars (8 at first), its tempo, Play once, Loop, Undo; chords by a tap on the
    map or typed by name (`Theory.typedChart`); the loop on the map as a numbered path (each chord on the copy
    nearest the one before); each move between two chords (strong or weak root move, notes held and moving); the
    readings with their sources; what to try with Hear and Keep, by intention, the chords from inside, another section
    ("Composing: from a loop to a song"); sketches kept in this browser with a heard box
    and a note, exported as a line of text. Its music logic is one function, `sketchMusic(Theory)`, checked against
    the Python by `scripts/sketch_page_test.py`; sound only through `GuideSound.strike`, the instrument panel
    through `GuideExquis.show`; no sound, MIDI or theme code of its own; a tap on the map always plays its chord,
    the grid never moves. Left out: the flip words of its first branch (`changeLabel` names the same moves). The
    map is still the page's own lattice (copies of each chord), not the shared 24-triangle figure.
    **Preferred playable Tonnetz zone (for Sketchpad and future unified Tonnetz work):**
    Around a key's home root `(0, 0)`, a playable Tonnetz should show at least **one octave below via minor thirds**
    (`−4` steps of `3`, landing at `(−4, +4)`) and **one octave above via major thirds** (`+3` steps of `4`, landing
    at `(+3, +3)`), with each octave copy of the tonic framed by its diatonic neighbourhood (major/minor chords of the
    key immediately visible around it). Two reasons drive this shape:
    - **Ear consistency:** moving strictly left along fifths drops 7 semitones per step, plunging two octaves down in a
      handful of chords; placing every root in one octave, from the IV under home to the III above it (`placeAt` in
      `docs/sketch_music.js`; F3 to E4 in C), keeps `G` beside `C` instead of pulling it up-left past `F`, and gives a chord one place
      in a key, whatever the loop. The copy nearest on the drawing, the rule before, was not the nearest in pitch: the user heard the B♭
      (♭VII) of C B♭ F an octave too low (B♭2 for B♭3). The other notes of a seventh or a sus chord stay above that octave's
      floor and within a ninth of the root, so no bass is under C2. The Tonnetz game's progressions had the same fault (C F G C, I IV V I,
      sank an octave) and follow the same rule (`Theory.outOfOctave`). **Not yet heard** again.
    - **Phone usability:** on a narrow screen, an overly wide right-hand tail forces horizontal scrolling, which fights
      the press-and-hold gesture used to build chords. Fitting `COLS = [-6, 6]`, `ROWS = [-5, 3]` removes that scroll
      conflict while keeping the preferred octave region and diatonic neighbours in view.
    - **Unified sounding, free UI/UX:** across `tonnetz.html`, `sketch.html`, and `theory_pages.js`, the shared part
      should be the **sounding** (unwrapped pitch mapping via `T.padNote("tonnetz", ...)` so moving right or up-right
      always climbs in pitch), leaving each page free to tailor its visual layout and interaction. In the sketchpad every
      sound a drawn chord has follows it: a note, a side, a triangle or a sweep on the map, a tile, the loop, Hear, all the
      sections and the MIDI file (`pitchAt`, `drawnMidis`), with no octave fold and the bass under the lowest note.
      Voice-led, off until asked for, leaves the map; the guide-tone line has its own voices. (Still to check:
      whether this compact region fits neatly on the physical Exquis's 61-pad geometry.)
    **Not yet heard:** the loop played once and round at the default tempo; each move's words against what the
    ear hears (a strong move pulling, a weak one floating); the three flips and the two other orders of a loop by
    Hear; the arpeggios at ½ bar. What to play: C Am F G, then flip the F (P, L, R) and listen for which change
    keeps the loop's pull; its two other orders, listening for where it seems to come home.

**Across the entries:**
- *Not tried on the keyboard or a phone*: the lights from the guides on the device ("Light my Exquis"), the real
  keyboard through the relay, a real phone's touch on the guides. The entries name each.
- *Not verified*: no second full run of the planted mistakes since three were rewritten (582, 630, 656; each is
  caught when run alone); the dark theme of some figures (their entries say which).
- *Known and left*:
  - in the plain triad's rule (`_triad_applies`, the spec's and the port's copies), "going to the home's root" is
    implied by the fifth between the two roots: kept as the rule's words, but no mistake planted on it can be
    caught;
  - the Python's `chord_applied_words` and `chord_left_words` take no `minor`; the port's do;
  - the passing diminished chord written ♯i° is a rule in Python only (`docs/proofs.html`, "Proved, tested, or
    neither"); `variations.read_back` is not ported to `theory.js`;
  - the song and live pages show neither the tendency tones nor the applied chords; both read chord names as a
    chart writes them (`names_tendencies_by_junction`, `names_applied_across`), ready for those pages;
  - chord names: "C(9)" is read as C9, and the half-diminished spellings, in `hearsight/chordname.py`;
  - not built among the applied chords: minor-third substitutes of a dominant, chains by major thirds, a triad
    back door, a diminished triad as an applied ii, the rhythm, a leading note that knows the key;
  - left out of the ways to make another progression: four more rules of the grammar read, the aeolian cadence
    as a replacement, the major tonic for the minor, the ii-V space;
  - an idea raised and dropped: each applied chord also naming the chord its whole chain ends on (Fmaj7 for Am7
    D7 Gm7 C7 Fmaj7). Not built; following each mark to the end gives it.
36. **Pivot chords**, figure 4 of Other keys (`otherkeys.html#pivots`; `modes.shared_chords`, `theory.js`'s
    `sharedChords`; `KeyNear.sharedChords`, `pivots_by_move`): a strip of the Tonnetz along the line of fifths, the
    home key's six triads in a row and another key's (up to three places away), the pivots both hold lit; each pivot
    plays the way in, home I, pivot, the new key's V and I. Two keys share 7, 4, 2, then no triads as the window
    slides 0, 1, 2, 3 or more places: proved on the 24 × 24 keys, and in `spec/bridge` the same as music-conjectures'
    `Pivots` count (`Bridge.pivots_agree`; there on 12, 19 and 31 notes). **Not heard:** where the new key takes
    over (on the pivot, its V or its I), and whether a pivot shared by more keys sounds smoother.

### Parked and to discuss

- **Parked: a clock of 24 notes (quarter tones), by mathematical extension** (asked, then "not now"). Nothing is
  written. The spec states 21 of its theorems for every clock size (`Clock.lean`, `ClockLaws.lean`, one in
  `Symmetric.lean`); the tendency tones, the applied chords and the variations (`Moves.lean`, `Variations.lean`)
  use 12-note numbers and are proved by trying the 12 roots, so none carries to 24 as written. The plan, in three
  layers (recommended order: 1 and 3 together, then 2):
  1. *Rules that are algebra, restated for every clock* (a new file): the tritone substitution needs an interval
     that gives 0 added twice, between the third and the seventh; a seventh falls onto the next chord's third by
     seventh + fifth − third; rotations use no clock; a chord of equal steps has `comesBack` notes.
  2. *The carry-over*: doubling puts the 12 notes inside the 24 (`twelve_inside_24`); the rules take intervals
     from a named table and are proved to give the same answer on a doubled chart. The large piece.
  3. *What is new on 24* (computed in Python, not in Lean): fifths stay in their half (`fifths_reach_half_of_24`),
     so a quarter-tone chord needs a new rule, with no source read: any such rule and name stay proposals; the
     tritone is still the only self-inverse interval; stacked neutral thirds (0 7 14 21) have no tritone
     substitute; mode mixture gains a midpoint (`even_shape_is_own_parallel`: two on 24, 7 and 19); the tendency
     rule's "a half step, else a whole step" becomes "the nearest note within a whole step" (falls of three
     quarter tones appear); equal-step chords of 8 and 12 parts; every reshuffling multiplication undoes itself
     (8 of them; 24 the largest clock where this holds, checked to 5,000); the 12 sit in the 24 by multiplication
     in four ways (2, 10, 14, 22).
- **To discuss again: theory beyond triads** (nothing built). A test song's verse, a loop of seven seventh chords
  in a minor key, gets no shape. Candidates, in rough order of value: roles and "rests on" for loops of any length
  (Tagg's positions now cover any cycle); function labels and the cadence at the loop's turn; guide-tone lines;
  sevenths drawn on the guide's Tonnetz (a seventh chord is two neighbouring triangles); the diminished sevenths
  as hubs between the P and R cycles (the augmented hubs exist); which flavour of minor each chord takes; reading a
  loop by its bass (a half-diminished chord is the minor sixth chord a third above). **Why sevenths resolve**
  (Open Music Theory v2: pp. 387, 436, 558, 511, 510, 534-535) is built as the tendency tones (below). Still open
  there: a key-aware leading note (the rule is key-free, so a triad V has none); the second degree falling to
  home; a ♭13 (read only as a raised fifth when the chord has no fifth); naming notes by their chords in a chart
  read from names (`names_tendencies_by_junction` gives A♯ for C7's B♭ in C); voices (a chart has none). The
  caution stays: classical and jazz habits; pop often leaves a seventh or a sus chord unresolved on purpose.
- Open decisions kept as they are: a suspended chord counts as major for the key and an augmented one has no say;
  a two-chord loop gets its kind from its lengths.

### The catalogue of chord moves (`hearsight/moves.py`, `MusicSpec/Moves.lean`, `docs/moves.html`)

**Status.** 27 named moves of two to four chords in five groups (coming home, a dominant for another chord,
colour on the spot, bass lines and passing chords, famous chains), each with its English and Japanese name and
one sentence, written at three levels (triads, sevenths, colour), every degree up from the major home; each move's
points (the notes that make it). Names are the textbooks' where one exists (the owner's rule: "names coming from
the open music theory or commonly accepted are fine ... let's not invent ourselves"): the tritone substitution
(OMT p. 558; Tagg p. 270), the aeolian cadence (OMT pp. 605, 631; Tagg pp. 286, 433); the back door's B♭7 → C is
Rohrmeier's backdoor dominant (2020, pp. 22-23), "the back door" with its ii the players' name; the guide's "Where
the names come from" gives book, chapter and page for each. Half-diminished written ø7 (OMT pp. 163, 532).
The guide `docs/moves.html` plays each card at three levels on 12 keys, lights the Exquis, and shows the strips
of the long progressions with labels, plain words, bass runs, tendency tones and applied-chord marks.

**Design that holds** (each a description beside the moves found, never a label or a count, unless said):
- *Reading a chart by three rules*: a chord held while its colour changes is one chord (`held`); F/G, Dm7/G read as
  a sus chord on the bass (`suspended_on_bass`); a diminished chord a half step under the next root reads as a
  rootless dominant (`rootless_dominant`). Longest move first at a junction. Limits, chosen: a minor triad over its
  fourth, a half-diminished chord leading up and a chord held across a bass change are read literally.
- *The bass steps down* (I → V/7), the 27th move, beside the bass walks down; a junction no move covers gets plain
  words ("up a 4th: strong"); bass runs of three chords or more by step add "the bass line falls by step, C B A".
  Limits: the step's first chord takes any bass; plain words read each chord's own root, not the rules' readings.
- *A chart in a minor key* (`minor=True`): three moves have a minor form under their own names (V → i, V → VI,
  iiø → V → i; OMT pp. 378, 382, 624, 546, 1231); the minor home's label wins at its junction. Limits: the guide's
  key menu has major keys only; in minor only these three have a form.
- *Tendency tones at every junction* (OMT pp. 416, 436, 511, 535, 510, 558): leading note up, sevenths and a
  dominant's ninths down by step, a sus fourth onto the third, a thirteenth down a third, a raised fifth up; a
  dominant falling a half step read as a tritone substitute; each "resolves", "stays" or "does not resolve"; notes
  named by their chord. Differs from the books where noted (a raised fifth checked a half step up).
- *Applied chords* (OMT pp. 547-559, 415, 440-447; Tagg p. 405; Rohrmeier 2020 rules (9), (18), (19)): applied
  dominant, tritone substitute, backdoor dominant, applied ii, one pass, chord against the next; then
  `applied_across` (Rohrmeier p. 18: a chord the pass leaves tried along the chain of targets: D7 Dm7 G7 C reads D7
  as V of G7 across Dm7). Not built: minor-third substitutes and chains by major thirds; IV before I as a plagal
  preparation; a diminished triad as an applied ii; a triad back door; rhythm. Limits: no distance limit
  (D♭7 Dm7 G7 C reads D♭7 as the tritone sub of V of C across two chords; a target up to 19 chords on).
- *Another progression from one you have* (`hearsight/variations.py`, `MusicSpec/Variations.lean`; the guide's
  section with a start typed by name, Undo and Start again): adding rules (applied V7, applied ii and ii-V in both
  forms, common-tone diminished seventh, the diatonic fifth, IV and ♭VI before V, the leading-tone diminished chord,
  plagal dependency), replacing rules (dominant seventh on the root, tritone, mode mixture, leading-tone chord, ii
  for IV, backdoor / ♭VII, V for VII, interrupted cadence, eleven chord, applied chord as a substitution), rotating;
  each with its source and page. `read_back` ties a rule to the finder; where it fails is listed (a ii in front
  loses its role; the minor home's ii; the chord in front becomes applied to the one added; loops; a held chord
  replaced once; the common-tone diminished seventh is read as nothing).
  Rules left out, with reasons: Rohrmeier (11) ♭ii°/X, (12) iiø7/X alone, (14) the substitution schema, (15)-(17)
  modulation; the Neapolitan before V; Tagg's ♭VI ♭VII i at once; the major tonic for the minor one; OMT's
  ii-V space (changes a chord's time); V for VII over VII's bass; the melody and rhythm conditions.
- Tried: "the side-slip" and "the climb home"; dropped for the textbooks' names. "The half-step slide" has no
  standard name (proposals list).
- **Lean, in all** (current): 34 files, 915 theorems and 710 definitions in `statements.tsv`, core Lean only; the
  spec's tables compared by `spec_test.py`. A proof found false as first stated: "the applied chords of a loop
  rotate with it" fails where a chord equals the next round the end (C G C); proved on examples only.

**Measurements** (public material: the catalogue, the guide's progressions, the spec's drawn charts):

| what is read | labelled |
|---|---|
| every move in its own chords, 3 levels × 12 keys | 1,692 of 1,692 |
| the guide's two progressions (the Canon, the Canon with two-fives) | 6 of 16 junctions |
| the minor forms in their own chords, 3 levels × 12 minor keys | 144 of 144 |
| made-up charts in minor keys | 25 of 31 read as minor |

| level | catalogue points: the tendency tone resolves as the point | not a tendency tone | disagrees |
|---|---|---|---|
| triads | 5 | 30 | 0 |
| sevenths | 19 | 15 | 1 (major-minor: the leading note F♯ taken down to F) |
| colours | 19 | 15 | 1 (the same) |

| charts (applied chords, without / with the loop) | chords | applied dominant | tritone substitute | backdoor dominant | applied ii | left | time a chart |
|---|---|---|---|---|---|---|---|
| 2,000 of movesread | 11,848 | 1,808 / 1,878 | 56 / 60 | 93 / 95 | 562 / 588 | 9,329 / 9,227 | 0.05 ms |
| 2,000 of applied shapes | 20,720 | 3,732 / 3,786 | 1,168 / 1,198 | 46 / 49 | 3,849 / 3,859 | 11,925 / 11,828 | 0.11 ms |

`applied_across` on the catalogue and minor forms: 0 of 360 readings change; on the drawn charts 6,371 chords gain
a kind (applied dominant 2,973, applied ii 2,347, tritone 970, backdoor 81), most one chord across (3,870).

Variations on the spec's 2,000 drawn charts (`variationcharts.tsv`: mean 4.35 chords, 1,000 minor, 1,013 loops):
30.46 options a chart, 4.7 ms a chart for options, form and read_back.

| rule | options | a chart | read back | read as made | chords left unchanged |
|---|---|---|---|---|---|
| applied V7 | 7,228 | 3.61 | 7,228 | 100.0% | 84.5% |
| ii-V (both forms) | 12,334 | 6.17 | 12,334 | 96.8% | 81.4% |
| applied ii (both forms) | 3,256 | 1.63 | 3,256 | 98.3% | 93.0% |
| the diatonic fifth | 5,043 | 2.52 | 63 | 95.2% | 0.0% |
| its IV (plagal) | 7,684 | 3.84 | – | – | – |
| leading-tone diminished chord | 6,301 | 3.15 | 6,301 | 100.0% | 82.2% |
| IV before V | 1,047 | 0.52 | – | – | – |
| ♭VI before V | 1,036 | 0.52 | – | – | – |
| common-tone diminished seventh | 5,114 | 2.56 | – | – | – |
| applied chord as a substitution | 1,521 | 0.76 | – | – | – |
| tritone substitution | 2,117 | 1.06 | 1,030 | 100.0% | 99.0% |

**Not yet verified / not heard (the catalogue and its guide):**
- [ ] By ear: every move's sound, the three reading rules, the bass step, the minor forms, the tendency-tone
  lines, the applied chords, the variations (phase A and the page), the electric piano by default.
- [ ] On the device: the lights from the guides (only the live page's same messages were tried); the real keyboard
  through the PC relay (`/api/lights`, `hearsight/exquis_lights.py`).
- [ ] On a real phone: the guides inside the app, the panel's resizing by touch.
- [ ] By eye: the light theme; the dark theme for the tendency lines and applied marks; a flash on theme switch;
  how the three guide bars look and wrap at 375 px (the chord moves bar may need three lines), the jump links
  landing below the bar, the sound status under it; the on-screen Exquis placements with the new bar; the
  applied marks at phone width; the variations section's start field at phone width.
- [ ] On real songs' charts: the applied chords and the variations.
- [ ] Next: the moves shown on a song's chords (study page, chart), measured against the charts.
- [ ] Open: the passing diminished chord is written ♯i° by a rule that is Python only.
- [ ] For the owner: three kinds of move with no entry (♯ivø → IV at the end of a chromatic bass, iv → iii,
  vi → II7), proposals in the local notes; the half-step slide's name; in minor, held then let go, the dominant
  with no third, the dominant's dominant and the tritone substitution have no minor form (proposals).
- [ ] For the owner of the scorers: `hearsight/chordname.py` reads B-7b5 as a minor seventh and Bhalf-dim7 as a
  major chord; its exact reading knows m7b5 and m7♭5 only.

### Pad layouts

**Status** (tried on the keyboard). The pads are one hexagonal grid that two layouts fill: the Exquis one (up-right
a major third, up-left a minor third) and the Tonnetz one (right a fifth), both on the live page (`PAD_LAYOUTS`).
`hearsight/pads.py` gives each pad's note, the same note's pad in the other layout, and each chord's shape;
`docs/layouts.html` draws the device in both layouts, every chord's shape and nine progressions, and plays them.

**Design that holds.**
- The player kept two layouts: the Exquis layout held straight, and the **tilted Tonnetz** (the Exquis app's
  isomorphic layout, 3st 4 and 4st 7, the device turned 60° clockwise): 61 pads, 70 semitones, 61 notes, bass on
  the left. Rejected: the counter-tilted Tonnetz (70 semitones, 57 notes) and a tilted Exquis (40, 37). Home on
  pad 30: the tilted Tonnetz has such a home pad in all 12 keys, the Exquis layout in 7. Proved in
  `MusicSpec/Pads.lean`.
- A chord's shape puts each tone on the nearest pad with its exact pitch (a choice, not a fact); the cards play a
  chord on the pads of its drawn shape; a progression plays the shapes of the map first, the smooth voicing (one
  octave) second, by a switch (from the user's words after listening).
- Room for chord moves (`pads.room`, `pads.line`, `best_layout.comes_back`), cycles of two flips (P and L 6
  chords, P and R 8, L and R 24: `triads.cycle`), the augmented triads between the cycles (S, N, H; Weitzmann
  regions, the Cube Dance; OMT pp. 512-522, 1142-1146; Douthett and Steinbach 1998, pp. 253-254), Tagg's home
  positions (below).
- **Which layout is best** (`hearsight/best_layout.py`, `MusicSpec/BestLayout.lean`): four measures on the 61
  pads; the tilted Tonnetz is the best balance, not the winner of each. The reach of two steps is a choice of
  the measure, not a fact about hands.

  | layout | span | notes | complete | under the hand |
  |---|---|---|---|---|
  | Exquis (4, 3) | 40 | 41 | 41 | 670 |
  | tilted Tonnetz (7, 4) | 70 | 61 | 53 | 670 |
  | 4th-across Tonnetz (5, −4) | 50 | 51 | 51 | 670 |
  | most chromatic (6, 5) | 60 | 61 | 61 | 522 |
  | counter-tilted (−3, −7) | 70 | 57 | 43 | 668 |
  | tilted Exquis (1, 4) | 40 | 37 | 35 | 670 |

- The seven modes in one sweep fit exactly on the tilted Tonnetz (pad 0 a whole step below the home note); the
  sweep's rule lives in the page and its test only.
- **Home, and the way out and back: Tagg's positions** (owner's decision: trust Tagg, *Everyday Tonality II*,
  for home; keep the loop model for the shape). `loop_shape.positions`, `shuttle`, `positions_line` ("C home · Am
  outgoing · F medial · G incoming"), pp. 371-400, 414-431, 448; `MusicSpec/Positions.lean`. The theory guide's
  section 3 keeps the two readings apart (the owner: the positions describe, they do not judge).
- Four books checked against the guide's sources (Cohn 2012, Tymoczko 2011, Johnson 2003, Hook 2023; the user's
  copies in the private folder, never committed). Leads kept: maximal evenness for any clock (the 24-note 7-set
  {0, 3, 6, 10, 13, 17, 20}); voice-leading zones (Cohn pp. 102-107); Hook's uniform triadic transformations as a
  Lean statement for every clock (pp. 301-307, 331); the Tonnetz pole W10 (Hook p. 315); a listening list for the
  "not yet heard" moves from Cohn's pieces (pp. 25-32, 62-73, 91-92, 120-123, 145-148), kept in the private notes.
- The Exquis app's files (`exquis/`, `scripts/exquis_files_test.py`) and the five symmetric scales from one rule
  (`scales.SYMMETRIC`, `MusicSpec/Symmetric.lean`); the counter-tilted Exquis is `exquis_counter` in `SETTINGS`.
- The page's own music code is checked in Node (`scripts/page_test.py`): numerals and chords of every scale on 12
  tonics, pads, chord triangles, lights. Every note of a seven-note scale is named by its step (`theory.degree_in`,
  Lean `degreeIn`); the blue note is a flat fifth; a symmetric scale lists every copy of its chords
  (`theory.scale_triads`); one spelling rule for scales of every size (`scales.spell` on `degree_in`).
- A tab's repeats always end (`reference.gp_play_order`, MusicXML `_xml_order`): a repeat-end with no start
  repeats from the bar after the previous repeat's end.

**Not yet verified / not heard (pad layouts):**
- [ ] By ear: the cards' chords on their shapes, the smooth voicing, the switch between them, the modes sweep, the
  cycles and the augmented triads' figures.
- [ ] On the keyboard: the lights for the layouts guide; "Room for chord moves" (nothing tried on the keyboard;
  the piece behind the picture was not read, only its drawing); the cycles and augmented figures.
- [ ] By eye: the figures in the dark theme; the switch's look in both themes and on a phone; real timers in a
  browser; the augmented triads' page (made without a browser: no click, sound, phone width, dark theme or
  on-screen Exquis showing an augmented chord); a minor key's cycle figure beyond the tests. Where the figure puts
  each chord is the page's alone, untested.
- [ ] Open: the modes sweep of section 2 does not land on its figure's pads on the on-screen Exquis (pad 0 on the
  home note there, a whole step below in the figure).
- [ ] Not checked: pad 0's note in the Exquis app's files (the transpose stored does not give it; the app keeps an
  anchor it does not save).
- [ ] Tagg's positions: by ear, in a browser; the count of 38 loops (private, not reproduced by a committed test).
  Waiting on other threads: the live pages showing the positions line (index.html's keys and band readouts),
  home.html's sentences, `docs/architecture.html` and `EXPLAINABILITY.md`'s wording, the docstrings of
  `hearsight/analysis.py` and `models/band/live.py` that quote the old tail, and dropping the two-chord kinds from
  the data (needs the scorers' owner: `scripts/loop_eval.py` and the scorer snapshot read the shape).
- [ ] Proposals with no name from a source: "half steps" as one number between two chords of three notes, "sides
  in a row" for the bands.
- [ ] To discuss: whether the live page shows the shape of the chord heard on the pads; the rigid mirror gives a
  third layout (up-right +4, up-left +1), not the Tonnetz one.

### Composing: from a loop to a song

The sketchpad is where the guides end: a figure explains a move, **Open in Sketchpad** carries its chords there, and
the page helps to turn them into a song. Entry 35 has the page itself; this section has what it offers a composer, what
is missing, and in which order to build it.

**What is there.** The page composes the rules of `theory.js`; the choices that are its own are said on the page and in
`docs/proofs.html`.

| A composer asks | The page answers | Theory read |
|---|---|---|
| Where do I start? | Start empty: the key alone, a first chord or an example loop; a loop from Loops, Modes, Moves, Grid, Sevenths, Keys, Blues or Jazz; a twelve-bar form; chords tapped, typed or played | `shapes.BLUES_FORMS`, the guides' figures |
| What do I change? | What to try, by intention: richer, colour, where songs go next (by style), home, keep moving, darker, brighter, swap, surprise, reorder; each with Hear and Keep | `variations.ladder`, `options`; `shapes.key_tensions`; `schemas.next_in_schemas`; `waiting.next_chords`; `modes.borrowing_notes`; `triads.P`, `L`, `R`; `loop_shape.reorderings` |
| What can I sing or play over it? | Inside the chords: the guide-tone line, the notes to add, the avoid notes | `shapes.guide_tones`, `key_tensions`; `triads.voices` |
| What comes after this loop? | Another section: a chorus for the verse, a near key through a pivot | `modes.SECTION_PAIRS`, `shared_chords` |
| Does it hold together? | What the loop does, What waits | `loop_shape`, `modes.fits`, `waiting` |

Fixed on the way (each with a test in `scripts/sketch_sections.test.mjs` that failed before): a link from a guide took
the place of the kept sections; Undo filled one section with another's chords, and a section removed was gone for good; one
chord that the waiting rules do not read (a sus chord) emptied What waits.

**Start empty** (from the user: nothing at all to begin with, since a loop in C need not play C; and a few examples for whoever has no
idea). The button takes every chord out and keeps the key; Undo brings them back. The page then offers a first chord, heard before
it is put in: the key's triads (`modes.key_triads`), then those from outside it that the stock progressions on such a home play
(`schemas.SCHEMAS`), in the most of them first: B♭ (♭VII) in C, D (IV) in A minor. Or a loop: stock progressions, a style
each, some that begin away from home, and in major one that never goes there (Em7 A7 Dm7 G7, iii7 VI7 ii7 V7), then one with a
passing diminished seventh (C C♯°7 Dm7 G7, I ♯i°7 ii7 V7: Jazz's figure J1, our V7 after it), which no stock progression here holds. Six in
each; which, and their order, are our choice. The first chord in, What to try opens on where songs go next. The parts that read a loop are hidden until there are
two chords. Not yet there: the songs' own first chords, not counted. **Not yet heard**: the first chords and the loops.

**Tried on real progressions.** `scripts/sketch_songs.py` types the private songs' sections into the page's logic and reads
What to try at every chord inside them: does another song go where the page points, and more often than to any chord of the
key? The songs set aside are not read, and the results stay in the private notes. A floor, not a verdict on the
sound: the charts are few, and nobody has listened. It showed that C Am had no F after it: the steps that follow a chord
came from the waiting rules alone (what settles, prolongs or waits), and vi to IV is none of these.

**Where songs go next** (`hearsight/schemas.py`) answers that, from two things:

- 37 stock progressions of pop, rock, soul and blues, each with its source (*Open Music Theory*'s pop schemas, Tagg,
  Biamonte, Temperley, Levine), and the chord they play after the chords so far. The styles are mostly our reading, and
  the neo soul group is ours: no book used here lists its progressions.
- Counts of songs (`scripts/next_count.py`, `hearsight/next_data.py`, `docs/next_counts.js`): how many go from a chord, or
  from two in a row, to each next one. Rock reads the Rock Corpus (199 songs), pop McGill Billboard (727), no style both
  (905). The chord most songs go to comes first, and one no book lists is added when a tenth of the songs go there. After
  C Am, 21 of 46 rock songs go to F. Soul and funk (3597), neo soul (1068) and blues (2860) read Chordonomicon by the
  artists' genres.

A loop goes round: after its last chord, the first is the one it goes to already, named and not offered. After a power chord each root comes
once: its third is not played, so a song's C and C5 are one place to go (C Am F5 gave C5 with its count and C without one).

Chordonomicon gives no key, so each song's home is guessed (`next_count.HomeGuess`: the home under which its chords are
the likeliest, learned from the rock and chart songs). Tested on those (`next_count.py --check`, each half guessed from the
other):

| Setting | Accuracy |
|---|---|
| Home note, 798 songs | 80.6% |
| Home note, and major or minor | 79.2% |
| First next chord the same with homes guessed as with true ones, major / minor | 95% / 78% |
| The same between two halves of the songs, true homes, major (for scale) | 77% |

So a wrong home for one song in five changes the order less than halving the songs does, in major; minor is less sure.
A trial with 5864 rock songs of Chordonomicon gave the Rock Corpus's first chord in 90% of 20 cases. Its authors have taken the
set down for now (their GitHub page): counted from a copy on the user's word, its SHA-256 in the script. It is
CC BY-NC 4.0, so these three tables are not for commercial use. The gain is measured on the private songs
(`scripts/sketch_songs.py`, `--style`, `--heard`) and its numbers stay out of here; the list of progressions was written
after a first look at the moves missed there, so the songs set aside have the last word, at a milestone.
By ear, **not yet heard**: C5 B♭5 with Rock (F5, the double plagal, against C5), Am7 with Soul and funk (D7, the Dorian
shuttle), Cmaj7 B7 with Neo soul in G major (Em7): does the chord sound like the style named?

**Can theory catch up with the songs?** (an experiment; steps 1 to 3 and four rules of step 4 done, `scripts/theory_songs.py`). The page has two kinds
of suggestion: theory's, with a reason, and the songs', counted, without one. The question is how much of the counts a few
rules explain. The aim is reasons, not better guesses, and the reasons come from the key first: home, the key's notes, the
degrees, how the root moves. The Tonnetz is the picture that anchors a pattern, not the explanation.

887 songs (194 rock, 693 pop, a song found in both read once), triads only, each half predicted by what the other half
taught. A model gives each next chord a chance; bits a change is how surprised it is by the song (less is better). The
rules' weights are fitted on songs. "First time": a change counts once in its song, which is closer to someone who writes.

| What it knows | Bits, every change | In the first 4 | Bits, first time | In the first 4 |
|---|---|---|---|---|
| Nothing | 4.52 | 17% | 4.52 | 17% |
| The key: its notes, home, IV, V, ♭VII | 2.85 | 77% | 3.16 | 72% |
| + how the root moves | 2.75 | 77% | 3.07 | 72% |
| + what settles (`waiting.dep`, the pop steps) | 2.72 | 78% | 3.05 | 73% |
| + the shape: notes held, half steps, P, L, R | 2.70 | 80% | 3.03 | 74% |
| The shape alone | 4.10 | 42% | 4.20 | 35% |
| Counted: how common each chord is | 2.70 | 80% | 2.99 | 74% |
| Counted: what follows each chord | 2.55 | 82% | 2.82 | 77% |

The key alone goes 84% of the way from nothing to the counts. But which chords a key uses is one question, and what follows
what another. For the second, every model is told how common each chord is, and the gap left is small (0.16 ± 0.02 bits, 0.17
± 0.02 the first time). The share of it explained:

| Rules, on top of how common each chord is | Every change | First time |
|---|---|---|
| How the root moves | 62% | 51% |
| What settles | 51% | 35% |
| The shape | 31% | 19% |
| The flips P, L, R alone | 14% | 9% |
| The root's move and what settles | 74% | 57% |
| All the rules | 87% | 68% |

**The song's own loop is the strongest rule.** 84% of a song's changes were played earlier in it. Remembering them, with no
theory at all, takes the surprise from 4.52 bits to 1.42, far under the best counts; the rules then come within 0.03 of the
counts (1.19 against 1.16). So over a whole song, what comes next is mostly what came next last time.

**But the loop does not explain what the rules miss.** The same changes are missed when each counts once a song (songs
against rules, first time; the 95% interval of each leaves out zero):

| Change | In C or A minor | Songs | Rules |
|---|---|---|---|
| III → vi | E to Am | 56% | 17% |
| II → V | D to G | 49% | 24% |
| iii → IV | Em to F | 30% | 12% |
| vi → IV | Am to F | 26% | 15% |
| V → I | G to C | 52% | 41% |
| ♭VI → ♭VII (minor) | F to G | 35% | 20% |
| V → i (minor) | E to Am | 59% | 39% |
| ♭III → IV (minor) | C to D | 17% | 4% |

Three of them say one thing in the words of the key: a major chord with a note from outside the key (E, D; E in A minor) goes a
fifth down to a chord of the key. The rules have "outside the key" and "a fifth down" but not the two together.

**With few songs, rules travel better than counts.** Learned from the 194 rock songs and tried on pop, all the rules on top of
the frequencies beat the counts by 0.08 ± 0.03 bits (0.05 ± 0.02 the first time). Learned from pop and tried on rock, the counts win by
0.05 ± 0.02. How much the counts lean on the frequencies is our choice (`PULL`), so this is a lead, not a law.

**The borrowed dominant, tried and kept** (step 4's first rule; `theory_songs.py --try`). A major chord with a note from outside
the key goes a fifth down to a chord of the key, that note, its third, climbing a half step home to the next root (*Open Music
Theory*, "Tonicization", p. 447). In C: D → G, E → Am, A → Dm, B → Em, and no other. Written down with its test before the
first run. Added to all the rules, on songs not learned from (bits, below zero is better):

| View | All songs | Rock | Pop | On the chords it speaks of (394 songs) |
|---|---|---|---|---|
| Every change | −0.005 ± 0.003 | −0.007 ± 0.005 | −0.004 ± 0.003 | −0.145 ± 0.044 |
| First time | −0.007 ± 0.003 | −0.008 ± 0.005 | −0.007 ± 0.003 | −0.139 ± 0.044 |

It moves the whole little because such chords are rare: about 7% of a song's changes leave one (8% the first time). Where it
speaks it closes about two thirds of the gap to the counts, and the rules together now explain 90% / 73% (87% / 68% before).
One half of the songs, alone, does not settle it for every change (−0.003 ± 0.005). First time, songs, rules before, rules now:

| Change | In C or A minor | Songs | Before | Now |
|---|---|---|---|---|
| II → V | D to G | 49% | 24% | 47% |
| VI → ii | A to Dm | 33% | 15% | 33% |
| III → vi | E to Am | 56% | 17% | 38% |
| V → i (minor) | E to Am | 59% | 39% | 43% |

The minor key's V stays short: E to Am comes home there, which is more than a borrowed note. The sketchpad now gives this reason
beside the count ("G♯, outside the key, climbs a half step to A, home": `schemas.borrowed_pull`, What to try). **Not yet heard**: E then Am,
D then G in C.

**The minor key's climb, tried and dropped** (the second rule). Above a minor home, a major chord on a note of the key climbs a
whole step to the major chord on the next one: ♭VI → ♭VII (F to G in A minor), ♭III → IV (C to D), and with them IV → V,
♭VII → I and I → II. The parts have sources (the aeolian cadence: *Open Music Theory*, "Modal Schemas", p. 631; the loop on
I ♭III IV: Tagg, pp. 442-444, Biamonte 2010, p. 106); that they are one habit was our reading. Added to all the rules and the
borrowed dominant:

| View | All songs | On the chords it speaks of (151 songs) |
|---|---|---|
| Every change | −0.000 ± 0.000 | +0.002 ± 0.002 |
| First time | −0.000 ± 0.000 | +0.003 ± 0.005 |

Three reasons, found after. *The rule is too wide*: songs go ♭VII → I and I → II less than the rules say, not more. *The narrow
one does not pass either*: F → G and C → D alone give −0.006 ± 0.008 on the songs with a minor home every change, −0.008 ± 0.007
the first time; F → G alone −0.001 ± 0.006 and −0.004 ± 0.005. *And there is no room*: only 163 of the 887 songs have a minor
home (42 of them rock), and there the rules already do as well as the counts, or better:

| The rules' gap to the counts, in bits | Every change | First time |
|---|---|---|
| Major homes (737 songs) | +0.04 ± 0.02 | +0.06 ± 0.01 |
| Minor homes (163 songs) | −0.10 ± 0.06 | −0.04 ± 0.05 |

So these songs cannot tell a good rule of the minor key from a useless one. It does not say that F → G is rare: 35% of the songs that
leave ♭VI go there, and the page gives that count and the name of the aeolian cadence. What is not shown is a rule behind it.

**The dominant home, tried and kept, with a caution** (the third rule). The major chord on the fifth note of the key goes to the home
chord: G to C in C, E to Am in A minor, the authentic cadence (*Open Music Theory*, "Introduction to Harmony, Cadences, and Phrase
Endings", p. 378). Written down before the first run. Added to all the rules and the borrowed dominant:

| View | All songs | Rock | Pop | On the chords it speaks of (735 songs) |
|---|---|---|---|---|
| Every change | −0.009 ± 0.004 | −0.012 ± 0.008 | −0.008 ± 0.004 | −0.027 ± 0.015 |
| First time | −0.004 ± 0.002 | −0.006 ± 0.005 | −0.004 ± 0.002 | −0.038 ± 0.009 |

Each half of the songs passes alone. The rules together now explain 95% / 75% (90% / 73% before). G → C goes from 40% to 46% by the
rules, against 52% of the songs (first time); the next chord is not among the first four more often. Above a minor home alone it shows
nothing (−0.005 ± 0.008, −0.003 ± 0.003).

*The caution, found after*: the mark is too easy for a rule of one step. Each of the 552 single steps above a major home, tried as
a rule of its own (`--steps`), gives 144 that pass, 134 of them because songs play the step less than the rules say. Ten pass
because songs play it more: VI → II, V → I, vi → IV, IV → iv, iii → ii, iii → IV, I → ♭III, i → iv, ♭VI → ♭II and IV → V. V → I is the
strongest of the ten every change, and level with VI → II the first time. So the pass says that songs play G → C more than the other rules say;
it does not show why. The reason is the book's, not the songs'. The borrowed dominant speaks of four steps, so it is less exposed.
**Said on the page**: the sketchpad no longer shows the codes "V/X" and "vii°/X". It says the note that climbs (`waiting.climb`): "B climbs
a half step to C, home" after G, "F♯, outside the key, climbs a half step to G" after D, under Go home, Keep moving and Where songs go
next, and "B → C" on the ring of What waits. Where songs go next says it for the two rules kept only, not for C to F, whose E climbs
too. Every chord and note the sketchpad names carries its degree (the user's rule: what repeats from key to key is the degree): the numerals on
the grid, the suggestions, the ring and the piles, "B (7) climbs a half step to C (1), home". The other pages are still to be read
through for names that stand alone. **Not yet heard**: G then C in C, for the B that goes up to C; then D then G, for the F♯ that goes up to G.

**The phrase order, tried and kept** (the fourth rule, the first to speak of several steps). The chords of a key go in the order of a
phrase: iii and vi (the weak predominants) to ii and IV (the strong ones), and those to V. In C: Em or Am to Dm or F, Dm or F to G.
The source is *Open Music Theory*, version 2, "Introduction to Harmony, Cadences, and Phrase Endings", "The Mediant Harmonizing Mi in
the Bass" and "La in the Bass at Beginnings, Middles, and Endings" (version 2, pp. 376-384, 433-435 and 426-432). It put right what
this plan had: iii and vi are not a home group beside I, they lead away from it. V to I is the rule above.

Written down before the first run, with a second mark because one step alone passes too easily: among the 180 ways to share the six
chords I, ii, iii, IV, V, vi out as home, dominant and two pairs, the book's must be one of the best nine (5%) in both views (`--orders`).

| View | All songs | Rock | Pop | The book's order among 180 |
|---|---|---|---|---|
| Every change | −0.011 ± 0.004 | −0.010 ± 0.007 | −0.011 ± 0.004 | 1st |
| First time | −0.007 ± 0.003 | −0.006 ± 0.005 | −0.007 ± 0.003 | 7th |

Each half of the songs passes alone. 48 of the 180 pass the first mark, so the second one is the one that says something. Each step
left out costs bits, though next to none for vi → ii and, the first time, for ii → V.

| Step (first time its song plays it) | In C | Songs | Rules before | Rules now |
|---|---|---|---|---|
| vi → IV | Am to F | 26% | 20% | 25% |
| iii → IV | Em to F | 30% | 16% | 25% |
| ii → V | Dm to G | 39% | 29% | 38% |
| iii → ii | Em to Dm | 20% | 10% | 15% |
| IV → V | F to G | 26% | 25% | 26% |

The rules now do as well as the counts on every change, on songs neither has seen (−0.00 ± 0.02 bits apart, 102% of the way; 95%
before), and go 79% of the way the first time (75% before). Above a major home alone a small gap is left (0.02 ± 0.02 and 0.05 ± 0.01).

*Limits*: these steps were seen among the misses of the same songs before the rule was written. Above a minor home the rule shows
nothing (its weight is near 0 or below), so it is a rule of the major key here. The next chord is not among the first four more often.
On the page, in a major key: "Am (vi) leaves home behind, F (IV) prepares the way back", "F (IV) prepares the way back, G (V) pulls home"
(`schemas.phrase_step`), under Where songs go next, Go home and Keep moving. **Not yet heard**: in C, Am F G C, then Em F G C, for a line that goes away, pulls and comes home.

**A limit of this step.** The rules tried are looked for in the table of what is missed, on the same songs. Their weights are
learned on the other half; the idea is not. Isophonics, not read, is the only clean test.

The steps left:

4. *One new rule at a time*, from a source with its page, written down before it is tested, kept when it lowers the bits on songs
   it has not seen with an interval that leaves out zero. The borrowed dominant, the dominant home and the phrase order are in, the minor climb is out (above). From now on a rule must speak of several
   steps, since one alone passes too easily: iii → IV (Em to F) is no longer tried by itself, `--steps` has it already. A rule of several steps is also set against
   the other ways to draw it (`--orders`). What is left above a major home: IV → I (45% against 37%), I → V (23% against 16%), V → IV (23% against
   17%), ♭VII → IV (35% against 25%), VI → II (27% against 3%), iii → vi (22% against 11%). The first and the fourth are the plagal
   motion, in the pop steps already. The minor key waits for more songs whose home is given, not guessed. Three in a row that bring nothing: stop (one so far). Isophonics, not read so far, then has the last word (songs shared with the other sets taken out).
5. *Rock against pop*: which rule changes weight is what makes the style, in the theory's words (`--styles` has the first look).
   Soul, neo soul and blues wait: their homes are guessed from what follows what, so the test would be circular.
6. *On the page*: a counted chord says its reason in the words of the key (done for the two dominants: "B climbs a half step to C, home"),
   or that songs do it and no rule here says why. The figure shows where it lies. And a loop played again is a choice the page
   can name: "stay in your loop" is what songs do most. Heard first.

**Next, in order.** Each step is heard before the next one starts.

1. *The by-ear pass* ("Tests the user still has to do by ear"). The lengths of the added chords, the pivot chosen and the
   headings are our choices: the ear may change them.
2. *Key changes: what is there and what is missing.* Another section offers three near keys (the relative, one place to the sharp and
   to the flat side), each through a shared chord and the new key's V, and a section keeps its own key. Counted in public charts
   (`scripts/key_change_count.py`; a home held for at least 4 chords, a song counted once for each distance):

   | Set | Songs that change key | The home goes up | The chord before it |
   |---|---|---|---|
   | Rock Corpus (199) | 28 (14%); 18 come back | a whole step 12, a fourth 9, a fifth 8, a minor seventh 8 | to the fourth: the old I, the new V (6 of 9); a whole step: the old I, the new ♭VII (5 of 12) |
   | Billboard (706) | 61 (9%); 48 move once and stay | a half step 32, a whole step 22 | a half step: the new V (20 of 32); a whole step: the new V (7 of 22), the old I (6 of 22) |

   So the lift, the same music a half or a whole step higher, is the commonest change in the charts. **Done**: Another section offers the loop
   lifted by each, the new key's V one bar before it (in C: A♭ then D♭, A then D), the degrees unchanged (*Open Music Theory*, version 1, "Modulation"). **Not yet heard**: whether the new home
   is felt on its V or on its I, and whether the V, played again each time the lifted section loops, is in the way.

   **The whole step without the V, done.** D. Griffiths, "Elevating Form and Elevating Modulation", *Popular Music* 34(1), 2015, pp. 22-44 (the author's copy; its
   pages) sorts the ways into a lift in four (pp. 10-17). He counts none of them; counted here in the two sets together, from the chords just before the
   first new I (`scripts/key_change_count.py`):

   | Lift | Songs | By the new V | Old I straight to new I | Old V straight to new I | By another chord, or the new I late |
   |---|---|---|---|---|---|
   | A half step | 37 | 22 (from the old I 11, the old V 6, another 5) | 3 | 3 | 9 |
   | A whole step | 34 | 12 (from the old I 2, the old V 5, another 5) | 10 | 1 | 11 |

   So the whole step is offered both ways and the half step by its V alone. A loop that ends on V needs no chord to get there, its V being
   the new IV (C Am F G, then D: G is V in C, IV in D; his examples, pp. 14 and 29). Also from him: of W. Everett's 371 lifts, 331 go up a half step (p. 27); half of the songs
   of his table lift between 62% and 80% of the way through (pp. 19-20); few come back (p. 8); the names "truck-driver" and "pump-up" are used in
   more than one sense (p. 6), so the page says the chords. He says nothing of a section a fourth or a fifth up. **Not yet heard**: C Am F G, then D Bm G A.

   **Away and back, done**: the loop a fourth or a fifth up, then the loop again. The rock songs that leave and come back do it by the two home chords,
   with no chord added: a fourth up, by the old I, the new V (4 of 6 songs), and back by the new I, the old IV (4 of 6); a fifth up, by the old I, the
   new IV (3 of 7), and back by the new I, the old V (6 of 7). In C: C F Dm B♭ C F, then home; C G Em C D G, then home. Open adds two sections, the one away and
   the loop again, so Play all comes home. Few songs, and no book read for it; that the section away plays the same loop is our choice (those songs share about half
   their degrees with the section they left). In minor the songs say nothing: the same is offered, the way back from the fifth being a minor v.
   **Not yet heard**: whether G sounds as the way home (V) or as a home of its own. Next, how one section leads to the next (3).
3. *How sections relate.* **Done**: under Another section, "How your sections follow one another" has a row for each two in a row (`joins` in
   `docs/sketch_music.js`): how many of the seven notes stay (`modes.shared_notes`), the same degrees when the second is the first on
   another home, the triads both play with their degrees in the two keys, and the join: the last chord, the first one, and why the one goes to
   the other (a dominant's climb, or the order of a phrase). Hear the join plays two chords on each side. Darker and brighter are said on the same home note
   only, from the centre of gravity on the line of fifths (Temperley 2011, [3.5]), when it moves a place or more (our choice): by the
   line alone a lift of a half step lies five places to the flat side, and it is no darker. **Not yet heard**: whether that one place is the right mark.
4. *The harmony tree of a loop.* **Done**, a link both ways: under What waits, "See your loop as a tree" opens `tree.html?loop=...` with the first
   chord again at the end (the home a loop comes back to), the tempo, and the pop steps on; "Open it in the sketchpad" comes back without that chord. A linked
   progression is written nowhere until its chords or its key change (`scripts/tree_links.test.mjs`). No tree drawn in the sketchpad itself: with the
   pop steps on and home at the end, Am Dm F E, C B♭ F C and the coloured G B7 Em E7 Am A7 D C Cm join without a gap, but C Am F G (I vi IV V)
   and C G Am F (I V vi IV) keep one join no rule explains, Am F C G two.
5. *Rhythm.* **Done**: three more feels, counted in the beats of the bar: Eighths; Shuffle, the first eighth twice the second (*Open Music
   Theory*, version 2, "Swing Rhythms", pp. 526-529: a mean, which players and tempos move; the word shuffle is not there); Backbeat, the bass
   on 1 and 3, the chord on 2 and 4 (the same, "Drumbeats", pp. 1187-1199). And chords of ¼, 3 and 4 bars, chosen on a count (`scripts/chord_length_count.py`, 723
   Billboard songs, a chord's length beside its song's usual one; the lengths that a fifth of the songs play at least twice are in):

   | Beside the usual length | 1 | 2 | ½ | 4 | 3 | ¼ | 1½ | ¾ | 8 |
   |---|---|---|---|---|---|---|---|---|---|
   | Songs | 100% | 79% | 57% | 36% | 24% | 21% | 16% | 13% | 9% |

   The Rock Corpus could not say it: ChoCo's copy drops the bars a chord is held for. Left: bars of three beats, a chord that comes in an eighth
   early (the push of rock and soul), sixteenths for funk; each needs an ear on these first. **Not yet heard**: the three feels.

**A loop coloured one chord at a time, done** ("Colour your loop", `colourLoop` in `docs/sketch_music.js`). From the user: use the chord
progressions of "All I Want for Christmas Is You" (not in the project's songs). The page starts from the loop of the bar: the loop plain, then with
one colour from outside the key, each with Hear, Keep, its degrees and the half step it moves by; once one is kept, the list starts again.
Two rules, both on the page before: the minor iv after IV (or IV iv on the way back to a I, when the loop has no IV) and the applied V7 of a
chord. In G, G Em Am D (I vi ii V) gets C Cm (IV iv, E (6) to E♭ (♭6) to D (5)), B7 before Em (III7, D♯ (♯5) to E (6)), E7 before Am (VI7, G♯ (♯1) to A (2)) and A7 before
D (II7, C♯ (♯4) to D (5)). **Not yet heard.** The song is not named on the page: that it plays these chords is **to be checked against a
source the user owns or at the piano**. Once it is, it can be named there as an example to listen to, with no chart of it. Not there: the sevenths
(Make it richer has them), and the colours a minor key borrows from the major one (IV, the major I at the end).

**Parked on purpose: the melody and the bass line** (the user: they are for the person at the keyboard to explore, not for the page to
write). So no generated line. What the page gives to explore with: the loop played round in a feel, the key's notes on the piano and the pads, the
guide tones and the notes to add under Inside the chords. If it is taken up again, first an aid and not a line: the loop without its bass, so that a
bass line can be tried under it. The notes kept from the plan: a melody starts from the guide-tone line (`guideLine`, `hearsight/scales.py`), a note a chord on its
strong beat, steps between them, the avoid notes passed through; a bass from the root on the first beat, then the fifth, a slash chord's
bass, or a step into the next root.

**Known and left.** The sketchpad's map is its own lattice, not the shared figure (entry 35). The page's suggestions change
one chord or the whole loop, never two chosen chords. `waiting` does not read sus, add and altered chords: they are
named and left out.

**Left by the review of this work** (23 December 2026), none of it in the way of a merge:

- *The live tools were not in it.* It read the guides, the sketchpad and this plan for composing. Keys mode, band mode and
  their accuracy on real songs (A, B) need a review of their own.
- *Page numbers.* Those added with "pages of the sources" (commit 1a7a58b) were not read again against the books by the
  review.
- *The planted mistakes.* The whole list was not run on the last state of the branch, only the mistakes added or touched: a job for
  the milestone.
- *`types` fails on a Mac*: ty rejects `v[0, lo:lo + n]` in `CoreMLModel.run` (`hearsight/piano_engine.py`), since the outputs of
  onnxruntime may be a list or a `SparseTensor` by its types. onnxruntime is installed on macOS only, so GitHub's check does not see it.
  To do: narrow the output to an array there, then run `scripts/types_test.py` on a Mac.

**How a chord outside the key is written.** One rule on every tab, by degree, whatever the chord goes to; it is in CLAUDE.md, "One rule for names".
A note of the scale is on the letter of its degree (`scales.spell`; `spec/lean/MusicSpec/Keys.lean`, `one_letter_rule`), a note outside it on its
degree above the tonic, ♭ but for ♯4. A chord's root is on the letter of its numeral's degree (`theory.chord_degree`, `scales.root_names`), a
diminished chord a flat degree up being the degree below raised: C♯° (♯i°), not D♭° (♭ii°), but E♭° (♭iii°) in C minor, whose scale holds E♭. Its other
notes go up by letters from the root's: E G♯ B D for E7 in C, though G♯ alone is A♭ there (`moves.chord_names`, `shapes.names_in`; in the browser
`chordNames`, `namesIn`, `nameIn`). A sentence about a move names the note that goes, or stays, as the first chord writes it and the note that comes as
the second does (`toneNames`, `triadNames`): from C to E, G up a half step to G♯. The notes drawn on a grid keep the key's names, as they belong to no chord. Moves, Jazz, Blues, Sevenths, Keys, Math fun, the sketchpad, the trees and the live tools all follow it; what
waits reads the root by that name. `scripts/theory_props_test.py` compares Moves' names and numerals with the others' for every shape on every
degree of the 12 major keys. The rule for the roots and the notes outside the scale is in Python only (`docs/proofs.html`, "Proved, tested, or neither").

Left as a possible choice for the whole site: naming by what a chord does. The tritone substitute before F in C is F♯7 (♯IV7) by the rule; by its half
step down to F it would be G♭7 (♭V7).

### The Tonnetz game (`docs/tonnetz.html`)

**Where it sits.** The site is a short tutorial (Start, the home page) that forks at its last step into the game (the
Tonnetz tab, marked "beta" on every link to it) or the docs (the journey's tabs, grouped in the Docs menu; the grid of
chords, `change.html`, stays there). Tools: the sketchpad and Transcriptor.

**Organisation.**
- The home screen, top to bottom: the options (difficulty Easy / Medium / Hard, key, scale shown), **Just play**, then
  the chapters as cards (how many of their levels are done fills each card's circle), then Review and Train my ear
  (coming). A chapter opens on its own screen (`#chapter-N`, kept on reload) with its levels and a way back; back from
  a level returns to its chapter.
- Chapter 1, Intervals: half steps up, down; octaves up, down; Quiz; fifths, major thirds, minor thirds (each up, then
  down: one direction per level, never mixed); Play a tune; Chapter 1 quiz.
- Chapter 2, Chords: power chords (a note and its fifth), two notes together (a fifth, major third or minor third:
  the grid's sides); major chords, minor chords; Quiz; Major or minor? (by ear, only the root lit); thirds of chords,
  fifths of chords (which chord has this note as its third / fifth); Around one note (root, third or fifth); Play a
  chord progression; Chapter 2 quiz. Chords are the grid's triangles, which answer taps only in chord levels.
- Level titles never give the answer away; the line under a title names the step, never where it lies on the grid.
- **Just play**: a free Tonnetz with no questions (`#play`); every note, side and triangle plays; the options sit above
  its grid. Buttons under it move the grid by a fifth, a major third or a minor third, up or down (like the Exquis's
  transpose; each arrow moves the window the way it points, a fifth higher to the right), and ↺ brings it back to the key's grid; a hold on ☆ keeps the place as the favourite (kept with the progress), a tap
  on ★ goes back to it; pitch goes with the grid (no octave
  fold), at most four octaves either way; places outside the piano, A0 to C8 (MIDI 21 to 108), are greyed and silent. The sound
  files hold that whole range; pages still decode only 36 to 79 on load, the game the rest when its moved grid shows it.
- On a wide screen the grid sits beside a column of words and buttons: the same 7 rows, drawn larger (triangles
  wider apart, at most 1.75 times, 840 by 651 px), its circles and names at their usual size (1.25 px a unit). The
  room left round it is for a bigger grid (more rows or columns) later.
- Gestures come with the chapters: Chapter 1 answers with notes only; from Chapter 2, and in Just play, the grid takes
  the site's touch (`theory_pages.js`): a side tapped plays its two notes, a press swept over triangles and sides
  builds a chord (C7, Cmaj7, sus, dim...), each note at its own height.
- A note's circle is small unless it carries a name (Easy, or a note asked, played or shown); a wider unseen ring
  takes the taps.

**Mechanics.**
- A level: a Show (the step played along the grid, arrows drawn as the notes sound), then 5 questions (a quiz 10).
  Easy questions first (the step twice from a sure place, then the wrap round the grid's edge, then random).
- The grid never moves: each dot has one fixed pitch, rising to the right and upwards (MIDI = home + 7i + 4(j − 3));
  an answer counts only at the asked height. Half steps and octaves go round the top and bottom edges.
- Right answers green, wrong red; every sound is lit on the grid. After a wrong answer the action button offers "Back to
  the lesson?" (never forced); a missed question comes back after it; a level or quiz left halfway resumes, reload
  included.
- Score: a quiz passes at 8 of 10; each level keeps its best first-try score as a ring round its circle, reset by ↺
  (tapped twice).
- Locks: quizzes are always open (a shortcut for those who know). Each chapter's lessons are open up to its first
  quiz; a lesson after a quiz of its own chapter opens once that quiz, or a later one, is passed, or every lesson
  before it is done. Passing a later quiz counts for the earlier ones.
- Difficulty: Easy names every note and lights the key's scale; Medium names the notes played and lights the scale;
  Hard rings only the home note and names only the note asked. "Scale shown" picks the key's own or any scale of
  `Theory.TABLES.scales`, used everywhere in the game (Easy and Medium).
- Focus: the site's menus and the key bar hide behind ⚙; a level fits one screen. Progress, mode, scale and runs are
  kept in localStorage `hearsight.game`.
- Tunes (public-domain melodies) are played at their exact height; progressions take any copy of a chord. Neither
  goes into quizzes.

**Installable app (PWA).** The site builds a manifest per language (opening on the game, icons drawn by `scripts/app_icons.mjs`) and
one service worker, `sw.js` (`scripts/build_guides.mjs`, `writeApp`): the game, Start and the samples are kept from
the install on, every other page once opened; pages are fetched first when online. Not yet tried on a phone.

**Not yet heard**: the whole game; Major or minor?; the resampled top C. **Known**: key spelling can show D♭ where
C♯ is meant in third questions.

**Next**: Review (spaced repetition, Leitner boxes 0/1/3/7/21 days); Train my ear; Chapter 3, chord moves (P, L, R);
composing endings; the Exquis lights following the difficulty.

### Keys mode on perfect notes and the study pages

- **Systems**: `live` (the Analyzer as the live tools run it), `study` (the whole song at once,
  `hearsight/study.py`) and `grid` (study's chords on the MIDI's own beats and bars). Feeds: every pitched
  instrument but the voice (default), with the voice, or keyboards only. Real-song numbers are in the local notes.

**Where the logic failed with perfect notes, and what changed:**

| Weakness | Cause | Change |
|---|---|---|
| Tempo 4/3 too fast on syncopated parts | a dotted-eighth riff repeats at 3/4 of the beat | the half lag must repeat too (`rhythm.py`) |
| Tempo 3× too fast on a slow running-triplet arpeggio | every note repeats in time; nothing marks the beat | a tempo prior, and the tempo set by hand on the live page (typed or tapped) |
| Beat on the off-beat | anticipations put more notes on the "and"; without drums the comb filter picks it | not fixed (drums would settle it) |
| No bar, or beat 1 misplaced | the bar was known only through the loop | `BarTracker`: beat 1 where chords change and bass notes are struck |
| Chords flicker | each beat judged alone | the lead of a new root summed over beats; mid-beat guesses kept off the shown chord's notes |
| Relative key shown as the tonality | a minor song opening on ♭VI took it as home | a Lydian home is ignored |
| Modal vamps | a ii vamp has the major key's notes | not fixed: "the loop's first chord" as tonic was right less often |

Keys mode end to end, latest (`scripts/chord_test.py`, rendered progressions through the piano model, with the
melody style and the two kept changes: an off-beat note counts half, `harmony.on_bass` names a dim or sus triad
from the bass):

| Instrument | Style | Root | Exact | Lines / real changes | Loop right |
|---|---|---|---|---|---|
| Stage-73 V2 | block | 99.8% | 97.2% | 1.06× | 9/9 |
| | arpeggio | 97.6% | 74.2% | 1.32× | |
| | sparse | 99.6% | 96.1% | 1.05× | |
| | broken | 96.1% | 64.4% | 1.30× | |
| | melody | 82.2% | 44.2% | 1.96× | |
| Jup-8 V4 | block | 99.8% | 93.4% | 1.06× | 9/9 |
| | arpeggio | 96.5% | 81.7% | 1.27× | |
| | sparse | 99.7% | 98.5% | 1.06× | |
| | broken | 94.0% | 73.9% | 1.29× | 7/9 |
| | melody | 93.4% | 75.4% | 1.41× | |
| GM grand piano | block | 100% | 100% | 1.06× | 9/9 |
| | arpeggio | 94.2% | 84.2% | 1.29× | |
| | sparse | 100% | 100% | 1.06× | |
| | broken | 97.5% | 95.6% | 1.19× | |
| | melody | 85.3% | 62.9% | 1.96× | |

Scale test (`scripts/scale_test.py`): 32/32 synthetic, 8/8 progressions. Band mode shares only `KeyTracker`.
Tried and dropped (melody): a lighter penalty for a missing 5th (worse arpeggios); a missing-root penalty and a
top-voice discount (no effect); renaming every chord from the bass (fewer right roots on real charts); off-beat
notes at a quarter (arpeggios break). Left: beats with only two notes (C and B♭ still B♭add9/C); the melody test
is instrumental, not sung.

**Study (whole song) vs live:** judging a chord over its whole length helps most (segments of 1–8 beats on the
summed notes; 9th, 11th and 13th chords as candidates). Rejected: a minor triad over its ♭3 named from the bass; a
higher live margin alone. With keyboards only, perfect notes give far fewer right roots on band songs: the bass
carries the root.

**Study pages** (`scripts/study_report.py`, data in the private folder's `out/study/data/`, drawn by the live page
in song mode): key and scale, sections as repeated chord blocks, chords bar by bar with colour tones, the bass
line's role per section, who plays chords, arpeggios or melody, the chords on the Exquis pads. Sections by
repetition find about half the boundaries the sheets write; verse and chorus on the same chords can't be told
apart by chords alone.

## Phones

Which parts of Transcriptor run on a phone, measured there. Code in `phone/`; each file's docstring says how to run
it. One live window of each model, median of 20 runs after 3 warm-ups, the best setting whose outputs match the
PC's or the Mac's. The budget is one live step: keys mode's 0.1 s; band mode's step at `live.py --hop-frames 1`
(93 ms) or 3 (279 ms, the default).

| One window | Budget | iPhone 12, app | iPhone 12, Safari | Pixel 9 Pro XL, app | Pixel 9 Pro XL, Chrome | M2 Pro, app or Python | M2 Pro, browser |
|---|---|---|---|---|---|---|---|
| Piano note half, 2 s | 100 ms | 234 ms (ONNX Runtime + Core ML) | not measured | not measured | not measured | 59 ms (ONNX Runtime + Core ML) | 103 ms (WebGPU) |
| BTC, 108 frames | 93 / 279 ms a step, with the rest | **1.1 ms** (Core ML, Neural Engine) | not measured | 8.8 ms (ONNX Runtime, CPU) | 24 ms (WebAssembly) | 0.7 ms (Core ML) | 6.0 ms (WebGPU) |
| Beat This!, 10 s | (the same step) | **91 ms** (Core ML, GPU, 16-bit); 112 ms (32-bit) | not measured | 330 ms (ONNX Runtime, CPU) | 512 ms (WebGPU) | 25 ms (Core ML) | 62 ms (WebGPU) |

Each number is the model alone. On the Pixel under load (video decoding and the chord thread) Beat This! takes
1.0–1.2 s, 450–625 ms in long runs as the phone warms. The iPhone was warm ("serious") in most runs. The M2 Pro's
live route is PyTorch on MPS (section B): BTC 16 ms, Beat This! 38 ms.

### Pixel 9 Pro XL: band mode in Chrome and in an app

**Status.** Band mode's two models run live in a small Android app (`phone/android/`, Kotlin, ONNX Runtime Android
1.22; build steps in its README), hearing other apps' sound ("This phone", AudioPlaybackCapture: YouTube is heard,
Spotify opts out) and showing band mode's display and key (`Display.kt`, `Key.kt`). The pages run in Chrome
(`phone/bench.js`, `phone/serve.py`). The Exquis on the phone's USB-C port works with the live page through Web
MIDI (the lit pads followed a replayed piece).

**Design that holds.**
- Pages reach the phone over wireless adb (`adb reverse tcp:9160`), leaving the USB-C port for the Exquis; with
  Tailscale the same pages get a certificate away from home (the microphone, Web MIDI and WebGPU need a secure page).
- The app's display and key are band mode's own rules in Kotlin, their theory as tables written by asking
  hearsight's code (`display_tables.json`, 267 KB, `phone/display_ref.py`), checked on the JVM against
  `replay.py` field for field: on the 37 rendered songs 20,133 of 20,133 decisions, 94 key changes, 4,522 beats'
  keys. Not ported: the loop shown, the extensions, the corrector, a tempo set by hand, the added notes' text.
- Beats every 3rd step in the app; chords every step.
- Tried: LiteRT (`phone/to_tflite.py`): BTC 10.1 ms, Beat This! 596 ms on 4 CPU threads, slower on its GPU;
  dropped for ONNX Runtime's CPU. XNNPACK: slower (BTC 12.1, Beat This! 711 ms). Chrome for beats: 512 ms on
  WebGPU, does not fit.

**Measurements.**

| Same answers as the PC (`phone/bench.js`, rendered songs) | Chord frames, same features | with librosa's | Beat / no beat |
|---|---|---|---|
| rock-C (39.6 s) | 100% | 100% | 100% |
| jazz-iiVI (34.4 s) | 100% | 98.9% | 100% |

| Making the beats fit (`phone/beat_options.py`, on the PC) | Beat F | Downbeat F | Beat delay before the run |
|---|---|---|---|
| 10 s window, every step (band mode now) | 96.0% | 88.3% | 579 ms |
| 10 s, every 2nd step | 96.3% | 88.3% | 857 ms |
| 10 s, every 3rd step | 96.3% | 88.8% | 1,136 ms |
| 7.5 s, every step | 96.2% | 85.6% | 579 ms |
| 5 s, every step | 97.1% | 77.3% | 579 ms |
| 10 s, every step, 16-bit | 96.0% | 88.1% | 579 ms |

| The app, step 279 ms, Beat This! | Chord step (median) | Beat run (median) | Average step | Time for the clip | Chords as on the PC | Beat or not as on the PC |
|---|---|---|---|---|---|---|
| every step, rock-C | 23 ms | 351 ms | 381 ms | 80.7 s for 39.6 s | 100% | 100% |
| every 2nd step, rock-C | 52 ms | 625 ms | 374 ms | 52.0 s for 39.6 s | 100% | 98.6% |
| every 3rd step, rock-C | 41 ms | 496 ms | **211 ms** | **30.6 s for 39.6 s** | 100% | 99.0% |
| every 3rd step, jazz-iiVI | 42 ms | 490 ms | **210 ms** | **26.9 s for 34.4 s** | 100% | 96.2% |
| step 93 ms, every 9th step, rock-C | 22.1 ms | 353 ms | **62 ms** | 28.4 s for 39.6 s | | |

| The display on the phone (bench, beats every 3rd step) vs live.py | Beats with the same chord | Time with the same chord on screen | Chord changes (PC, phone) | Later on the phone (mean, max) |
|---|---|---|---|---|
| rock-C | 98.5% of 65 | 84.9% | 17, 17 | 0.34 s, 1.11 s |
| jazz-iiVI | 95.7% of 70 | 84.4% | 17, 17 | 0.30 s, 0.56 s |

**Not yet verified / not tested:**
- [ ] The app with that display on the Pixel: not installed yet (the `display_tables.json` format changed; the old
  app cannot read the new file).
- [ ] Pages and adb over Tailscale: not yet opened from the phone, nor `adb pair`/`adb connect` over its Tailscale
  address.
- [ ] The microphone in Chrome (`phone/mic.html` is written: rates at 22,050 and 16,000 Hz, delays, a round trip).
- [ ] The piano model's note half and Basic Pitch on the phone.
- [ ] The log-mel front end on the phone's GPU (~116 → ~30 ms expected).

#### Still open on the Pixel

For the next session. Build and install steps are in `phone/android/README.md`; the
device's adb name and the real-song notes are in the private notes (`phone.md`).
- [ ] On the phone, with the user (each device step needs their go-ahead): install the app with the key and push
  the new `display_tables.json` (the app refuses to start without it); run the live bench (`--es bench live`) to
  get the key on the phone against the PC's `key_log`, write the PC's `<song>.display.json` again with
  `display_ref.py` and refresh the table above; then listen to a real song with "This phone" and the floating
  window (YouTube in front): the chord should hold where the raw labels flickered, with the ▷ guesses, bar · beat,
  the key and the numeral.
- [ ] The 93 ms step's chords against their own reference (`--ei hop 1` reads `<song>.ref-hop1.json`,
  `phone/export.py --hop-frames 1`); measured so far only against the 279 ms step's reference.
- [ ] Faster beats: a 16-bit Beat This! made from PyTorch or litert-torch (the onnxconverter route, `phone/to_fp16.py`, never
  finished), checked for beat F on the PC first (16-bit is wrong on the Mac's GPU, right on the iPhone's); Beat
  This!'s small checkpoint (a download: ask); beats on the GPU while the chords use the CPU.
- [ ] The loop on the phone, as the key was done: the estimation in Kotlin, `loop_shape` as tables from Python,
  checked against `replay.py` on the rendered steps.
- [ ] The microphone in Chrome (`phone/mic.html`), and the Exquis's own notes (MIDI input) in the live page.

**What a phone app would need**: the loop, the note analysis and theory code ported (`analysis.py`, `harmony.py`,
`pitch.py`, `loop_shape.py`, `rhythm.py`, the chord, scale and pad modules, ~3,100 lines), checked by the Lean
spec's and `theory_snapshot.py`'s tables; other apps' sound only natively (a page gets the microphone only).

### iPhone 12: Core ML in a native app

**Status.** A test app (`phone/ios/Bench`, Objective-C++, signed by a free personal team through Xcode and a
cable) runs the three models: ONNX Runtime and Core ML packages (`phone/ios/to_coreml.py`).

**Design that holds.** The smallest path that works: a native app with Core ML packages, Beat This! in 32 bits on
the GPU (16 bits after a check on each phone), BTC in 16 bits on the Neural Engine. Band mode fits: Beat This!
(91–112 ms) and BTC (1.1 ms) take under half the 279 ms step, so beats could run every step. Keys mode does not
fit the 0.1 s step on any route (234 ms at best, 283 ms warm); a ~0.3 s step would, with ~0.2 s more lag. The
piano model's front end overflows 16 bits ("mixed" precision keeps it in 32); its GRUs run best on ONNX Runtime's
split route (Core ML for the convolutions, CPU for the GRUs).
Tried: the full Beat This! in 16 bits on the Neural Engine did not load in 10 minutes, twice (after that, every
Neural Engine load waits until a restart); cut into pieces, the A14's compiler takes 54 s on the first front-end
block: slow, not stuck. Paused with the phone "critical".

**Not measured yet:**
- [ ] Safari on the phone (`phone/ios/web`, `phone/ios/serve.py`): WebGPU, Web MIDI, the microphone and its
  secure context.
- [ ] The last three pieces of Beat This! and the plan of the full model; the front ends in an app.
- [ ] Cool runs repeated (most were "serious", two "critical"; Beat This! on 4 CPU threads 344 ms cool, 530 hot).
- [ ] Beat This! at `--hop-frames 1` (every 2nd step, ~50 ms a step); keys mode end to end at a ~0.3 s step.
- [ ] The Exquis: a Lightning port, so a USB adapter and CoreMIDI in an app.
- [ ] Other apps' sound: the candidate is a ReplayKit broadcast extension.

## Known risks

- Dense mixes (drums, vocals, reverb) give noisy notes. Mitigate with thresholds, a pitch-range filter,
  chroma-based chords and source separation.
- Chord names don't tell the exact voicing. Notes and chords complement each other.
- TensorFlow on Windows is heavy and fragile: Basic Pitch runs on its ONNX backend.
- `madmom` / `essentia` Windows installs may fail. They are optional.

