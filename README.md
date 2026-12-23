# Hearsight

Tools to learn music composition: recent music theory and its mathematics, always checked against
music people actually made, and grounded in listening. Showing often builds intuition better than
telling, so the tools are visual and playable. The key gives the reasons: home, the notes of the key,
how the root moves. The Tonnetz, a grid of notes where every triangle is a chord, is the picture that
makes a pattern easy to remember, on the screen and on an isomorphic hexagonal keyboard (the Exquis is
optional hardware; the layouts stay open to other clock sizes, such as quarter tones).

The parts:

- **The guides** (`docs/`): playable pages on the theory (chords, keys and modes, loop shapes, the
  Tonnetz and its geometry), the pad layouts, chord moves with "another progression from one", and a sketchpad to write a chord loop
  of your own. Served by the app
  (menu Theory) or alone by `scripts/guides.py`.
- **Transcriptor**, the listen tool: it breaks music down into key, chords, beats and loop.
  - **Live mode** follows whatever the PC plays, including you playing. **Keys mode** (solo piano,
    Rhodes, keyboard-led parts) reads notes from a piano model (~0.1–0.2 s delay), then beats, loop,
    chords and key. **Band mode** (full mixes) uses a chord model (BTC) and a beat tracker (Beat This!)
    on the audio.
  - **Study mode** prepares a chosen recording offline: notes, chart, sections, a study page.
- **The Exquis link**: the on-screen Exquis in every page, the keyboard's lights and key from the
  browser (Web MIDI).
- **The spec** (`spec/lean/`): the music maths stated and proved in Lean; the Python and the
  browser's copy are checked against it. What it proves, in plain words: `docs/proofs.html`.
- **Measurement**: the scorecard, the score placer and the tests that check every change against
  known answers.
- **Phone apps** (`phone/`, experimental): band mode live on a phone.

The sources the theory builds on are cited where it is used (the guides, `hearsight/variations.py`,
the spec's README).

[PLAN.md](PLAN.md) has the design, every measurement so far, and the roadmap
(study mode, web UI and Exquis display, latency work, model choices).
[models/sheetsage2/PLAN.md](models/sheetsage2/PLAN.md) covers SheetSage2, and
[EXPLAINABILITY.md](EXPLAINABILITY.md) the plan for explaining modes, chord roles and what the models listen to.

## Requirements

- Windows 11 with an NVIDIA GPU (developed on an RTX 3080 Ti, CUDA 12.8 wheels).
- [uv](https://docs.astral.sh/uv/) and `ffmpeg` on the PATH.
- [Node.js](https://nodejs.org/) with npm (developed on Node 26, npm 11), for the checks of the browser code
  (the pages themselves need no install and no build).
- Optional, for some tests: WSL with Ubuntu 24.04 (FluidSynth renders, Google's MT3), and VST3
  instruments (test data is rendered through Arturia plugins with `pedalboard`).
- macOS (Apple silicon) runs part of it: `uv sync` (torch from PyPI there, the CUDA index elsewhere;
  `onnxruntime` there only), the quick checks with Lean, study pages from a song's `reference.mid`,
  the docs, MIDI with the Exquis from Python and from Chrome (one port, "Exquis"), and keys mode's
  piano model on files (`live_piano.py --file`, `latency_bench.py`). There the live engine runs the
  model's note half through Core ML; its first run exports it to ONNX next to the checkpoint (99 MB).
  Live capture (macOS 14.2+) goes through a Core Audio process tap: `hearsight/mac_tap.swift`, built
  with `swiftc` (Xcode's command line tools) into `out/mac_tap` on first use. macOS then asks once
  whether "mac_tap" can record the system audio. Signed with an Apple Development certificate (the
  keychain's first, or `$TRANSCRIPTOR_SIGN_IDENTITY`), a new build keeps that access; signed ad hoc
  (no certificate), each new build asks again. Band mode's chords and
  beats (BTC, Beat This!) run on the Mac's GPU (MPS), fast enough for live, also with `--notes piano`
  (its model runs in a worker thread when live: 75-81% of real time on an M2 Pro); the other notes and
  the corrector need CUDA.
  Separation (`models/sep`) runs on whole songs on the Mac's GPU, with the Windows scores: HT-Demucs
  at ~10× real time, SCNet-large at 2.4× on one song on an M2 Pro (16 GB: it needs ~7.7 GB, so many
  songs at once or other big apps push it into swap); live separation is too slow there. Run one
  model per process: the GPU's memory is not freed between models. Study mode from a
  recording (`study_transcribe.py`: SheetSage2, then MuScriptor) runs on the Mac's GPU too; tested
  with MuScriptor small (`--size small`), whose notes equal Windows'. The upload page (`/study`) uses
  study mode's default, MuScriptor large (5.5 GB download). Transkun and Basic Pitch (comparison
  models) run there too, with Windows' scores. YourMT3+, MT3 and SheetSage2's live corrector need
  CUDA or WSL, so they stay on Windows.

## Setup

Each model runs in its own uv environment, because their dependencies conflict.

**Keys mode** (main environment, project root):

```bash
uv sync
mkdir data
curl -L -o "data/note_F1=0.9677_pedal_F1=0.9186.pth" "https://zenodo.org/record/4034264/files/CRNN_note_F1%3D0.9677_pedal_F1%3D0.9186.pth?download=1"
```

The piano model checkpoint is 172 MB. The package's own download step uses `wget`, which Windows
doesn't have, so it's fetched manually.

**Browser code's tools** (once per clone, and again when `package.json` changes): `npm ci` in the root
installs the versions pinned in `package-lock.json` into `node_modules/` (TypeScript for the types written
as JSDoc in the browser files, Vitest and happy-dom for their tests, rolldown, Lit and smplr for the pages' copies
of Lit and smplr, Vite and vite-plugin-singlefile for the single-file guides; nothing a page loads from there). After that the checks run without the network: `npm run typecheck`,
`npm test`, or both as the quick checks' `npm` (`scripts/npm_test.py`). The pages need no install: they load
Lit from its copy in `hearsight/webui/vendor/` (one file, `lit-core.min.js`, with its BSD-3 licence), through
an import map, never from a CDN; the notes' player imports smplr's copy (`smplr.min.js`, MIT) only for its trial.
After a Lit or smplr update in `package.json`, `npm run vendor` writes the copies again (`scripts/vendor_lit.mjs`,
`scripts/vendor_smplr.mjs`); `npm test` fails until they match the versions installed. The elements' manifest
(`custom-elements.json`, committed: each element's properties, events, slots, parts and the tokens it reads, from the
JSDoc on its class) is written by `npm run manifest` (the Custom Elements Manifest analyzer,
`custom-elements-manifest.config.mjs`); `npm test` fails until it matches the elements (`scripts/manifest.test.mjs`).

**A guide as one file** (to publish it, or to read it opened from disk): `npm run guides` builds
`out/guides/start.html` with the other tabs of the journey (`notes.html`, `chords.html`, `loops.html`, `keys.html`, `moves.html`,
`change.html`, `shapes.html`, `otherkeys.html`, `blues.html`, `jazz.html`, `chains.html`), the sketchpad `sketch.html` and `layouts.html`, and `proofs.html`, the old `theory.html`, the
technical pages (`architecture.html`, `scoring.html`) and the live listener's page (`live.html`) beside them (publish them together: they link to each other by name) (`scripts/build_guides.mjs`, Vite with
vite-plugin-singlefile), each with its stylesheets, scripts, the music theory, the instrument panel and Lit inside it:
a double click opens it, figures, sounds and on-screen Exquis included (the guides as written need the app or
`scripts/guides.py`). The instrument samples stay beside it, `sounds/<name>.js` (about 1.2 to 1.5 MB each): run
`uv run scripts/guide_sounds.py` first and the build copies them to `out/guides/sounds/`; without them the guide fetches
the soundfont's site, else is silent and says so. To publish, the page and its `sounds/` folder go together.

**The public site**: `npm run site` builds `out/site/`, a folder to put as it is on any static host, then checks it.
The build (`scripts/build_guides.mjs --site`) is the guides above made fit for the public: the app's menu left out (no
link to `/` or `/study`), the Tools menu's live listener leading to `live.html` (what it does, that it runs on your own
computer, the setup's link), links to the repository's files (`../README.md#setup`) sent to the public repository,
each page its description (`GuideSite.ABOUT` in `docs/guide_site.js`), an icon inside it and a footer with the
repository's link and the samples' licence, `index.html` a copy of Start (the site opens on it) and `vercel.json`
sending `start.html` on to the site's address. The repository's address is one constant, `GuideSite.SITE_REPO` (empty,
the links to the repository's files would be plain words). It is online at **https://hearsight.app**: Vercel builds it
from this repository (`vercel.json`, `scripts/vercel_build.sh`: the samples fetched, the build, the check; a finding
fails the build), production from `main` and a preview for every other branch and pull request (a fork's waits for the
owner's approval in Vercel; no token is kept in GitHub). The private terms are looked for on the
maintainer's computer only, by the commit hook (`commit_guard.py`) and by the site check run there with the private folder. The check
(`scripts/site_check.py`, also alone: `uv run --no-sync scripts/site_check.py out/site`) reads every page: every local
link and anchor resolves (old addresses through their forwards), nothing is loaded from another host, no local path,
`localhost`, private or Tailscale address, e-mail address, or private term (as `commit_guard.py` reads
them; a song may be named: without the private folder it says those were not checked), no file over 2 MB but the samples; it lists the
hosts the files name and link to, and the server paths a script names. Not part of the quick checks (it needs a build).

**Other languages** (French so far): the English pages stay the source, and each language keeps one catalogue per page
of the English pieces of text and their translations, `docs/i18n/<lang>/<page>.txt` (`_shared.txt` for the top bar, the
glossary and the scripts' words), plain text: an `en:` (or `js:`) line, then its `fr:` line, empty until translated.
The site's build writes each page again under `fr/`, every translated piece in its place, the rest left in English, and
a switch EN | FR in the bar (the choice kept; a first visit with a French browser goes to French). A script writes its
words through `GuideSite.t("English {name}", {name})`. After changing a page's English, `node scripts/i18n.mjs update fr`
brings the catalogues up to date (new pieces added empty, old ones kept at the end for reuse), `status fr` counts what is
translated, `missing fr notes.html` lists what is left, and `check fr` (also in `scripts/i18n.test.mjs`) refuses a
translation whose tags, links or `{names}` differ from its English. The words chosen for each notion, one column per
language, are in `docs/i18n/terms.tsv`; `terms fr` lists the translations that use none of them (a report to read).

**Git hooks** (once per clone): `git config core.hooksPath .githooks`. Before each commit,
`scripts/commit_guard.py` checks the staged changes and the message against the content rules (the
terms of `<private>/private_terms.txt`, your e-mail address,
data and binary files); before each push, `scripts/quick_check.py --push` runs the checks the pushed changes concern (all of them for a push to
main, or with `HEARSIGHT_ALL_CHECKS=1`), less those whose files are as when they last passed (noted in `out/quick_check_passed.json`). Before merging a branch:
`uv run --no-sync scripts/commit_guard.py --range main..BRANCH`.

**The private folder** (optional). The real test songs and everything that names or scores them stay apart from
the code and the downloads, in one folder, written `<private>` in this README and in the scripts' usage lines: the
song folders (`songs/<song>/`, see *Test songs*), the notes on their results (`notes/`), the results store
(`results/`), the commit guard's private terms (`private_terms.txt`), books kept locally (`books/`) and what the
tools make from the real songs (`out/`: listening files, scan reports, renders of their scores, model outputs on
their captures, the scorecard's page; kept out of git there too; without a private folder set, the code's `out/`).
It is, in
this order: the environment variable `HEARSIGHT_PRIVATE`; else the path written on one line in `.hearsight-private`
at the repository root (git-ignored; relative to the root; a worktree without one reads the main checkout's); else
`data/`, beside the downloads (`hearsight/paths.py`).

```powershell
$env:HEARSIGHT_PRIVATE = "D:\private"             # for this shell
Set-Content .hearsight-private "..\private"         # for this checkout, kept
uv run python -m hearsight.paths                     # where each path resolved and how, with counts (no song names)
```

Without it, what doesn't read the real songs works as before: the quick checks, the guides, the live page in both
modes, the tests on made-up and downloaded material (`band_test.py`, `chord_test.py`, `window_test.py`...), and the
made-up songs of `scripts/demo_songs.py` (study mode and the `--rendered` tests read them). A tool that needs the
real songs stops with one line saying so, the study page lists none, and the commit guard notes that it has no private
terms to look for and runs its other checks. A private folder that was set but is missing makes the guard fail.

**Score converters** (optional, for turning a score you own into a song's `reference.mid`, the score placer's first
step): MuseScore Studio 4 (from MuseHub) for .gp, .gpx, .mscz and MusicXML; Audiveris 5 for PDFs; and for Power Tab
(.ptb) TuxGuitar 2.1.1, a download you install yourself: the portable Windows zip from its release page,
<https://github.com/helge17/tuxguitar/releases/tag/2.1.1>, unpacked into `data/tools/tuxguitar/` (it unpacks to
`tuxguitar-2.1.1-windows-swt-x86_64/`, with its own Java), or anywhere given by `gp_to_midi.py --tuxguitar DIR`. A JDK
17 or later (`javac` on the PATH or in `JAVA_HOME`) builds `tools/ptb_convert/PtbToGp5.java` once, into
`data/tools/ptb_convert/`; TuxGuitar's Java runs it.

**Band mode** (`models/band`):

```bash
git clone --depth 1 https://github.com/jayg996/BTC-ISMIR19.git models/band/btc
cd models/band && uv sync
```

The BTC checkpoints come with the clone. Beat This! downloads its `final0` checkpoint (77 MB)
into the torch hub cache on first use.
- With python.org's Python (macOS), the download fails its certificate check: that Python reads
  no keychain. Give it `certifi`'s CA bundle: `SSL_CERT_FILE=$(uv run python -m certifi)`.
- If its server (cloud.cp.jku.at) fails, as it once did with HTTP 500, copy the file from another
  machine's cache to `~/.cache/torch/hub/checkpoints/beat_this-final0.ckpt`. Check it: 81,058,141
  bytes, sha256 `8c328b45f59d8dd3dff219253ff6a8d6482be57d0133a29140e2febbf8eb8331`.

**Optional models**, used by the model comparison only:

- Basic Pitch: `cd models/basicpitch && uv sync` (ONNX backend; TensorFlow is excluded).
- YourMT3+: `cd models/yourmt3 && uv sync`, then fetch the Space code and the checkpoint:
  ```bash
  uvx --from huggingface_hub hf download mimbres/YourMT3 --repo-type space --include "amt/**" "*.py" "requirements.txt" --local-dir models/yourmt3/space
  uvx --from huggingface_hub hf download mimbres/YourMT3 "logs/2024/mc13_256_g4_all_v7_mt3f_sqr_rms_moe_wf4_n8k2_silu_rope_rp_b80_ps2/checkpoints/model.ckpt" --local-dir models/yourmt3/space/amt
  ```
- MT3 (JAX, in WSL): `bash models/mt3/setup_wsl.sh` inside WSL. It sets up `~/mt3work` with a
  venv, the repo and both checkpoints.
- Band mode in WSL (`live.py` runs there by default, else on Windows): set band mode (and SheetSage2, for `--corrector`) up on Windows
  first (below), then `bash models/band/setup_wsl.sh` inside WSL (needs `uv` there). It syncs the same
  locks into `~/bandwork/venv` and `~/ss2work/venv` and copies the Beat This! and SheetSage2 model files
  from the Windows caches.
- Transkun (piano): `cd models/transkun && uv sync`. The weights come with the package.
- MuScriptor (multi-instrument, weights CC BY-NC): accept its terms on Hugging Face, then
  `uvx --from huggingface_hub hf auth login` and `cd models/muscriptor && uv sync`. The small model
  (412 MB) downloads on first use.
- Separation (HT-Demucs, SCNet-large): `cd models/sep && uv sync`. HT-Demucs downloads on first
  use, from the Hugging Face hub with demucs 4.1 (adefossez/HTDemucs 160 MB, HTDemucs-6s 105 MB),
  else from dl.fbaipublicfiles.com. For SCNet:
  ```bash
  git clone --depth 1 https://github.com/ZFTurbo/Music-Source-Separation-Training.git models/sep/msst
  curl -L -o models/sep/weights/SCNet-large_starrytong_fixed.ckpt --create-dirs https://github.com/ZFTurbo/Music-Source-Separation-Training/releases/download/v1.0.9/SCNet-large_starrytong_fixed.ckpt
  curl -L -o models/sep/weights/config_musdb18_scnet_large_starrytong.yaml https://github.com/ZFTurbo/Music-Source-Separation-Training/releases/download/v1.0.9/config_musdb18_scnet_large_starrytong.yaml
  ```

## Use

**Keys mode, live** (chords, beats/loop, key; `--notes` also prints every note):

```bash
uv run scripts/live_piano.py
```

Options:
- `--web`: also serve the live page at <http://localhost:8765> (see below).
- `--file FILE`: analyse a file without playing it (with `--web`, at real speed).
- `--log <private>/songs/<song>/capture.json`: save the captured audio (`capture.wav`, 16 kHz mono as
  the models use it; `capture_full.wav`, the device's 48 kHz stereo, for separation and later
  models) and every note, for later tests (see *Test songs* below).
- `--record-only --log <private>/songs/<song>/capture.json`: save the two recordings only, with no model
  and no GPU (for a capture while the GPU runs something else). The notes come afterwards from
  `--file <private>/songs/<song>/capture.wav --log <private>/songs/<song>/capture.json`; that log has no
  wall-clock timings, so `live_eval.py` can't use it.
- `--device NAME`: listen to another output device.
- `--fast`: notes ~0.1 s after they sound instead of ~0.18 s, but exact chords (7ths, slash
  bass) are less reliable. `--lookahead` and `--hop` set the same trade-off by hand.
- `--no-provisional`: show a chord only once its beat is over.

The output has one line per chord change: time, `loop · beat/length`, tempo, chord and key.
▷ marks a guess from the beat so far; it's rewritten as ▶ when the beat ends. When you stop,
it prints the tempo, the loop, the key and its scale, and the notes heard.

**Band mode, live:**

```bash
uv run --project models/band models/band/live.py
```

It takes `--file FILE`, `--device NAME` and `--web` (page at <http://localhost:8766>) too.
One line per chord change, with bar · beat, tempo and key.

Add `--notes` for notes on full songs: YourMT3+ runs in a worker process and names the instrument of
each note, so the page shows the pitched instruments without the drums and voice that confuse keys
mode. Notes arrive about 0.4 s after they're played (decoded every 0.25 s), with toggles per instrument family on the page
(all but voice ticked by default: YourMT3+ often calls synths "guitar" or "strings").
The note model is the heaviest part (a decode takes ~0.13 s on an RTX 3080 Ti, its decoder replayed as a
CUDA graph, `models/band/ymt3_graph.py`); it paces itself to
stay under about 70% of the GPU's time (the page stays at full frame rate), and `uv run scripts/load_test.py <private>/songs/<song>/capture.wav`
measures the load.
Open the page as <http://localhost:8766/?perf> to see the page's frame rate and pauses next to the
models' load.
This needs the YourMT3+ code and checkpoint from the optional setup.

With `--notes`, the notes also add **extensions** to the chord: the chord model names chords only
up to 7ths and 6ths, and the 9ths, 11ths and 13ths heard over it (in chord instruments, not the
voice or bass) rewrite its line, e.g. G7 → G13 or Dm7 → Dm9, about 1.3 s into the chord.
`--no-extensions` turns this off.

`--notes piano` takes the notes from the piano model instead (exact for piano, ~0.2 s late) while the
chords come from the band models: the best combination for solo piano recordings.

Band-mode chords are decided per beat (majority of the chord model's frames) and held. The
chord model's frames of the last second are re-read as more audio comes (`--revise-frames 11`):
read with almost no audio after it, the first beat of a new chord sounded like the old one, so
changes came a beat late. A new chord
appears as a guess as soon as the chord model's newest frame says it (about 0.3-0.4 s after the
change): `▷ next: Cm?` at the end of the current line in the terminal, a quiet "next" hint on the
page. A new line opens only when the beat confirms it (▶); a wrong guess just goes away. (Guesses
used to open their own lines, about 2.2-2.4 lines per chord change on the chord charts; now 1.04-1.06.)
A newer guess replaces a pending one (`--keep-guess`: none until the beat settles it, as before), and
when the song repeats, the chord that followed the last two times the same 16 beats of chords came is
shown as the guess on its beat, before the chord model hears it (`--predict 16`; `--predict 0` off,
`--predict loop` the loop's length; `--predict-yields` lets the chord model's guess replace it). On the
page this foreseen chord takes the big chord, dimmed, until its beat confirms it.
`--hold-guess` is calmer: a guess from frames already in the next beat waits for that beat's vote.
Each beat's chord comes from the chord model's probabilities, not only the label most of its frames name: its
labels grouped by chord (C, C7, Cmaj7, C6 together), a move the song's loops make often (by a 4th or 5th) a little
favoured, the history's chord where the model hesitates between two, and a major chord shown minor where the model
gives the minor one at least 15% of the major's weight (not, in a minor key, its own major chords: ♭III, V, ♭VI, ♭VII). Bars come from the beat tracker's
downbeat probabilities, counted from the first beat (taken as beat 1 until they say where bars start;
`--bars-wait` waits for them, a beat or two). `--no-probs` gives the display of before, from the labels and the yes/no downbeat flags
(`--minor-habit` then adds its minor rule).
`models/band/replay.py` replays the display on the CPU from what the models gave (`--steps FILE`, with the
models' scores beside it in `<song>.probs.npz`), in seconds a song, to try these rules without the GPU. `--beat-guess --hop-frames 3 --look-frames 3 --early-frames 2` gives the guess of before
(about 0.6 s, fewer wrong guesses), `--early-frames 0` waits for the end of the beat (about 1.2 s),
and `--no-provisional` shows only confirmed chords (calmest, latest). A new chord is confirmed at a
bar start or on beat 3 of a 4/4 bar, or once it has won 2 beats in a row: `--hold-beats 1` confirms every
beat's vote (more often right, but it flickers), and `--no-half-bar` waits on beat 3 too (steadier, later).
After a second of silence (a song paused, a gap between songs) the chord shows "N.C." at once: there are
no beats in silence, so the last chord used to stay on screen. Otherwise a beat where the chord model hears no
chord keeps the chord shown (it says so on some beats where the band plays): `--no-chord show` shows N.C. there.
Beats are kept at the
song's tempo and bars counted in 4 (or 3), even when the beat tracker briefly doubles or halves the
tempo; the loop is the repeating chord sequence ("8 beats: Dm7 ×2 | G7 ×2 | Cmaj7 ×4"), with its shape
under it: how each chord pushes on and where the push arrives ("Cascade loop (balanced): Dm7 connector · G7
connector · Cmaj7 destination · Cmaj7 signpost — arrives on Cmaj7 (Imaj7)", or "— keeps moving",
`hearsight/loop_shape.py`, after 12tone's chord-loop model). The chord it arrives on carries its numeral once a key is
shown, a beat with no chord counts as the chord before it, and keys mode shows the same shape line under its loop.
The theory guide also reads each chord against the key's home chord, after Tagg (home, outgoing, medial, incoming:
"C home · Am outgoing · F medial · G incoming"; two chords as a shuttle, "C home ↔ F: a plagal shuttle";
`loop_shape.positions_line`); the live pages do not show that line yet.

`--corrector` adds SheetSage2 behind band mode (experimental): it rewrites the page's chord lane and
the chord history 1-2 s behind the music, with slash chords (C/E). Corrected chords are underlined.
SheetSage2 names a chord better than the chord model once it has heard a third of a second past it, but it
can't name the chord playing now, so the big chord, the pads and the "next" hint stay band mode's. It runs in its own
environment (`models/sheetsage2`, see the optional setup) and process, steps every second
(`--corrector-hop`) and takes about half the GPU's time; `?perf` shows its load. With `--notes` as well
the GPU is full: both keep up, but notes come ~1.4 s late instead of ~0.65 s and corrections ~0.3 s later.

Band mode runs all of itself, its models and the page, under Linux in WSL when it is set up (optional
setup; `--wsl DISTRO` picks the distribution, `--windows` runs it on Windows, as it does when WSL isn't set
up); the PC's audio is still captured on Windows and piped in (about 0.15 ms). Same chords, beats, key and
sections as on Windows, and band mode's own chord is no later; Ctrl+C stops it with its summary as usual.
There the notes' decoder step is compiled (`--no-notes-compile` to skip it; ~25 s more the first start, then
cached): notes reach the screen ~0.1 s sooner (median ~0.47 s after they start instead of ~0.55 s, and the
slowest 1% within ~0.8 s instead of ~1.05 s). SheetSage2's steps are faster too and
keep up beside `--notes` at `--corrector-hop 0.5`: corrected chords reach the page ~1.5 s after their moment
instead of ~2.1 s. (SheetSage2 alone in WSL made band mode's own chord ~0.1 s later: Windows programs wait for
the GPU work WSL has queued.) The page is at <http://localhost:8766> as usual.

**Which mode?**

| Music | Run |
|---|---|
| Solo piano | `uv run --project models/band models/band/live.py --web --notes piano` |
| Full band (drums, bass, voice) | `uv run --project models/band models/band/live.py --web --notes` |
| Fastest notes, keyboard only | `uv run scripts/live_piano.py --web` (keys mode: chords from notes, ~0.2 s) |

To score a mode on a capture against its chord chart (bars + chords, in the song's `chords.json`):
`uv run scripts/chart_eval.py my_song --systems keys band-live --blocks`.

**Live page** (`--web` on either tool, open the printed address in a browser). On a computer screen it
fits the window: the Exquis view on the right at full height, the chord above the notes on the left.
- the current chord, big, and its notes. A ▷ guess for the next chord only shows beside it as a
  quiet "next: Am?"; it becomes the big chord when the end of its beat confirms it and simply goes
  away when it was wrong, so the big chord, the pads and the history follow confirmed chords only.
  The exception is band mode's chord foreseen from the song's history (`--predict`): it takes the big
  chord on the beat it is expected, dimmed with a dashed border, and turns solid when the beat confirms
  it (or the chord before comes back); the pads and the history still wait for the confirmation.
  Next to the chord, its
  **numeral in the key** (ii7 for Dm7 in C, V7 for E7 in A minor, ♭VII for B♭ in C), and when the
  chord leaves the scale, why it works (the dominant of a minor key with its leading tone,
  "probably V of G", a chord borrowed from the parallel minor, a diminished passing chord...);
- **Off the chord**: the notes heard over the chord shown that are not in it (a pitch class struck
  twice within the chord, counted 0.3 s after it is struck so the next chord's notes are not
  pinned on this one; sung notes and drums left out), each with its degree in the key. Scale
  notes are small chips (the 9th, the 13th, passing); notes **outside the key's scale** get a row
  of their own with what they do: leading tone, blue note (♭3, ♭5, ♭7), a minor key's raised
  6th, a major key's ♭6 borrowed from minor, a half-step approach to a chord tone, or plain
  chromatic. It only informs: the chord shown never changes because of these notes. In band
  mode it needs `--notes`;
- the beat in the loop or bar, the chord history, the loop, the notes heard;
- tempo, key and scale (E Phrygian dominant, D Dorian...). A minor key is shown with natural minor's
  seven notes, and the notes the song adds beside them, with the form of minor they lean towards:
  "A B C D E F G, with G♯ (leading tone, as in harmonic minor)" whether the song uses G♯ alone or both
  Gs, "with F♯ G♯ (raised 6th and 7th, as in melodic minor)" when it raises the 6th too. The key
  stays "A minor", with "leaning to harmonic minor" beside it;
- in keys mode, a 10 s piano roll and an 88-key strip of the sounding notes;
- the **Exquis layout**: the chord is a border on its pads (thick on the root, thin on the other
  chord tones), scale notes tinted, a minor key's added note (its leading tone) outlined with a
  dashed line, sounding notes fill their pad; a sounding note outside the
  scale is hatched, in the same colour (its hand's, when hands are coloured). Each pad shows its note and,
  under it, its degree in the key (*Labels*: names and degrees, names, degrees or none). The key,
  the bottom-left pad and the degrees stay put through chord changes, so a chord's shape reads in
  the key; only a key change moves them. A struck note fills its pad at once, fully, then dims
  to half within about a second while it's held, so the latest notes stand out from the ones still
  sounding; it fades out when it ends. The 88-key strip fills its keys the same way. Piano notes are
  coloured by hand (left amber, right cyan; "colour by hand" to turn it off). The hand is a
  guess from where the notes are, so crossed hands come out wrong.
  The buttons under the pads move the notes on them by an octave (three pads diagonally), a 5th
  (two rows), a major 3rd (one pad up-right or down-left), a minor 3rd (the other diagonal) or a
  semitone (one pad sideways) in the Exquis layout, the way each arrow points, and turn the pads a quarter left or right,
  to match your keyboard and how it sits in front of you. The arrows turn with the pads. Moving them by hand stops them
  following the song, and *follow the song* turns that back on. As on the instrument, a note sounding below the
  lowest pad lights the octave-down button in green, and one above the highest the octave-up button, until it
  ends. *More settings* has the same as menus,
  plus whether the bottom row has 6 or 5 pads and the labels. The browser remembers it.
  - **Tonnetz layout** (the button under the pads, or *Note layout* in *More settings*): the tilted
    Tonnetz. Hold the Exquis turned 60° clockwise, so its long diagonal (11 pads, from pad 0 at its
    bottom left to pad 60 at its top right) runs left to right, and set it in the Exquis app as an
    isomorphic layout with up-left (3st) = 4 and up-right (4st) = 7. The page draws the pads the way
    you then see them: a 5th from each pad to the next on the right, a major 3rd up-right, a minor
    3rd down-right, so every major chord is a triangle pointing up and every minor chord one pointing
    down. The pads span 70 semitones (about 6 octaves), every note on one pad only, from pad 0 at the
    left end (the lowest, the one that follows the song) to pad 60 at the right end. Ready-made
    layout and scale files for the Exquis app are in `exquis/` (see its README).
  - **Chord triangles** (the button under the pads): the chord playing as a triangle through its
    three pads, and the three chords one flip away (P, L, R: two notes kept, one moved by a half or
    whole step) dashed beside it. Once the key is known, the key's own chords (the chords made only
    of the scale's notes) are shaded faintly around it, each with its Roman numeral read against the
    major scale on the tonic, like the chord panel and the pads' degrees: I ii iii IV V vi vii° in a
    major key, i ii° ♭III iv v ♭VI ♭VII in a minor one, ♭VII in Mixolydian, ♯iv° in Lydian. The pads
    hold each chord several times; the copies drawn keep their roots within one octave, so the chords
    sound close together, and sit side by side (one flip from the next) where they can. In C major
    Dm F Am C Em G could make one row of triangles, but its notes would span two octaves and ii then
    V would jump an octave: kept within an octave of roots, they split into two groups (Am C Em G
    beside Dm F, or Dm F Am C beside Em G, as the pads allow), all within an octave and a 4th.
    In a minor key with its leading tone, V and vii° join the seven (E and G♯° in A minor; E stands
    apart from Dm F Am anyway). A diminished or augmented chord (ii°, vii°) is three pads in a
    line, drawn dashed. With nothing played, the chord
    playing goes to its copy among the key's chords (a chord outside the key to its root in their
    octave), so the key's chords stay put while the song moves between them and the I chord always
    comes back to the same pad; play the chord elsewhere and they follow it. Point at a numeral or a
    triangle for the chord's name. In the Exquis layout the triangles are long and thin, the rows
    columns.
  - **Follow the song** (on by default): once the key is found, the bottom-left pad goes on its
    tonic, in the octave that puts the most notes played on the pads, and stays there. A key with
    the same notes (the relative minor, another mode) only renames the degrees. A new key with
    other notes moves it, and so does a part that leaves most notes off the pads for 20 s. The
    arrow beside the pads shows it: it points the way pitch goes up, from the bottom-left pad's
    note (A1) to the top one. Set your Exquis to match, or untick to freeze the pad you chose.
  - **Repeated notes**: a note sits on 1–3 pads (on one in the Tonnetz layout). By default each sounding note fills one
    of them (the one nearest to where that hand is playing) and its other pads fill faintly.
- **light my Exquis** (under the pads) lights the notes sounding on the keyboard itself, in green,
  wherever your layout puts them (every pad of a note), about 0.15 s behind the music. Open the page
  in Chrome or Edge (the Claude app's browser pane has no MIDI), which asks once to use MIDI devices.
  It sends plain notes on channel 1, so the pads keep playing and the Exquis app can stay connected.
  The keyboard only shows one green, so the root, the key and the next chord stay on the page. While
  paused, it shows the notes under the cursor. Pointing at a chord (dashed in magenta on the page's
  pads) lights that chord's notes on every pad instead, to find its shapes on the keyboard. The
  setting is kept for the next visit.
- **key on my Exquis** (beside it) shows the page's key on the keyboard's own scale display: its tonic
  and scale light as when you set a key on the Exquis, and follow the key the page shows (sent only when
  it changes). It uses the Exquis's Developer Mode on its other buttons only, so the pads play as usual
  (velocity, pressure, MPE), and only the lights move, never the notes under your fingers. The browser
  asks once more, to allow SysEx (Chrome or Edge). It reads the keyboard's own key when switched on and
  puts it back when switched off or when the page closes. Not alongside the Ableton Live script, which
  drives the same display. The setting is kept for the next visit. Not tried on the device yet.
  While it is on, the on-screen Exquis also follows the keyboard's **note layout**: the page reads the
  note on each of its pads (when switched on, when you leave its settings menu, and every 2 s, for the
  octave buttons) and, when it is the Exquis layout or the tilted Tonnetz, draws that layout with pad 0
  on the keyboard's note, so the same notes sit on the same pads here and there. Following the song stops
  meanwhile and the layout, pad 0 and bottom-row settings are greyed out (move the pads on the keyboard);
  a note under the buttons says what was taken, or that the keyboard's layout is one the page doesn't
  draw (with its steps). Switched off, your own settings come back.
- **key from my Exquis** (next to it; one of the two at a time) goes the other way: the on-screen Exquis
  shows the key your keyboard lights, read from it (with the Exquis app open, the app's key, as the pads
  show it), named when its scale has a name ("A minor", "E harmonic minor") and by its degrees otherwise,
  with "key from your Exquis: …" under the buttons. The page's key is never sent to the keyboard, and it
  follows the keyboard's layout as above. The song and live pages keep the key they hear in their text; the
  guides set their own key menu to it (the chord moves guide, which has major keys only, to the major key of
  the same notes: A minor gives C major). Same browser and SysEx question as above. You can change the key
  in the keyboard's own menu while it is on: in this mode the keyboard would put its own Developer Mode key
  back when the menu closes, so the page sends it the key with your change, as the manufacturer's Ableton
  script does; any order of your scale list works (the page sends back the number the menu gave). The menu
  may open on another key than the pads showed (D, or the keyboard's own). Tried on the device (firmware 3.1)
  with and without the Exquis app; the menu only without it.
- **One page drives the key at a time.** Turning either key switch on in a page (or opening one with it left
  on) switches it off in the other pages open at the same address, with a note under their buttons saying so;
  the keyboard's own key is handed over, so it still comes back at the end. A page left on "key on my Exquis"
  would otherwise send its key over every change made in the keyboard's menu.
- **play from my keyboard** (in the guides only): the notes you hold on any MIDI keyboard plugged into the
  computer or phone (an Exquis or another, whatever **Keyboard** says) sound, show on the panel as one chord,
  named ("C major"), and light up on the page where it shows notes (the Start page's story). Chrome or Edge,
  which ask once to use MIDI devices; not Safari, so not on an iPhone. No sustain pedal yet.
- **Which keyboard**: all the switches use the device chosen in **More settings**, **Keyboard**. Automatic (the
  default) takes the first one whose name holds "Exquis"; choose yours when several are connected or when its
  name differs (a hub, a port renamed). The list fills once a switch has asked for MIDI, and keeps your choice
  while it is unplugged. A device not named Exquis may be chosen but is marked, and the tooltips warn that it
  gets the lights' notes (a synth would play them) and the key's SysEx. The key also reads the device's input:
  the one of the same name, else the only one named Exquis. The switches' tooltips say which device they use,
  or list the devices there are when none is found. **None** sends nothing to any keyboard and never asks the
  browser for MIDI: the two switches are greyed out (a switch left on stays on, and starts again when you
  choose a keyboard).
- **The same switches on every page**: the song page, the two live pages and the guides show the same
  instrument panel under their pads (`<instrument-panel>`, `hearsight/webui/instrument_panel.js`), with the same two switches, the same
  tooltips and the same **Keyboard** choice; the settings are shared between them (a guide's lights switch kept
  from before comes back on). The pages never talk to the keyboard themselves: the panel's link
  (`exquis_link.js`) does.
- **The guides light it too**: open them from the app's menu (**Guides**, see the home page below)
  and press **light my Exquis** under the on-screen Exquis's pads, as here: each chord a guide plays is lit on the keyboard, in the
  same green, on every pad of its notes on the keyboard's own layout, until the next chord (a chord pointed at
  is not lit in a guide). Inside the app the PC the keyboard is plugged into does the lighting (the page tells
  the app which notes, `/api/lights`), so it works from any browser, **a phone on the home Wi-Fi too** (the app
  started with `--host`; with Automatic chosen); the line under the button says "through the PC". Alone, with
  `uv run scripts/guides.py` (`--page theory`, `layouts` or `sketch`; it serves `docs/` on 127.0.0.1:8790, which Web MIDI
  needs), Chrome or Edge on the PC light it "from this browser". A guide hidden behind another tab puts its
  lights out, so the guide in front lights the keyboard. **key on my Exquis** works in the guides as here
  (Chrome or Edge on the PC; not through the PC yet): the key of the figure or the home note chosen shows on
  the keyboard's scale display, and the pads take the keyboard's layout.
- **The guides show the Exquis on screen** too, the same pads as this page: each chord a guide plays
  fills its pads, in the key the guide is in (its scale and degrees on the pads; a chord heard alone
  in the key already on the pads, so they stay put), and pointing at a chord of the moves guide shows it dashed. It is
  a column on the right of a wide screen, a card in the corner of a laptop's (× closes it, the
  **Exquis** button brings it back), and closed on a phone. **Resize it** by its grip: the column's
  left edge, the card's top-left corner, the phone sheet's top bar (drag it up for big pads, down to a
  strip); the arrow keys too once the grip has the focus, a double click or double tap for the
  default size. The pads grow with it, and each placement keeps its size for the next visit. It shares this page's pad settings
  (layout, turn, bottom row, labels, Tonnetz lines, repeated notes): change them on either side.
  With **Follow the song** on, a guide puts the bottom-left pad on its key's tonic, near the octave
  you use, without saving it.
- **⏸ Pause** (above the notes, or Space) freezes the view to look back at what was played; the
  analysis goes on in the background. The page keeps the last 10 minutes. Scroll or drag the roll,
  use the slider under the keyboard strip, or ← → (Shift for 5 s) to move. Click a chord in the
  history to jump to it. Pointing at a chord in the history, or on the paused roll's chord lane,
  shows it on the Exquis, dashed in magenta, with the chord playing faint under it. While paused, a cursor stands on the roll (at its right edge; click the
  roll to put it elsewhere), and the chord panel, the Exquis and the keyboard strip show the chord
  and the notes sounding under it.
- **▶ Play** (or Space while paused) plays the notes again from the cursor, silently: they slide
  under it at real speed, or at 0.75×, 0.5× or 0.25×, and the Exquis, the keyboard strip and the
  chord show them again as they come. Tick **sound** to also hear them (on the sound chosen next to
  it, see the study page below), to check the notes found; while the replay sounds, the live tool ignores the PC's audio, so the
  replay isn't transcribed again (music playing meanwhile isn't analysed either). **● Live** (or
  Escape, or the slider's right end) returns to the music.
- **⧉ Pop out** (Chrome or Edge 116+, Firefox 151+ on a computer; hidden elsewhere, Safari included) moves the
  chord panel to a small window that stays on top of every other window, so the chord, its numeral and notes,
  the guess for the next one, the key and tempo and the last chords show while YouTube, Spotify or any app is
  in front (the phone app's floating window, on the computer). Click it again or close that window to bring
  the panel back; the window's size is remembered. Tooltips and the keyboard keys stay with the page.
- **↺ New song** clears chords, key, loop and notes and starts the analysis over, without restarting
  the tool or reloading the models. The key is then re-found after ~8 s of the new song.
- **Tempo**: when the tempo shown is wrong (a slow piece with running notes is often taken at
  three times its pulse), type the right one next to it, or click **Tap** in time with the beat
  (from the third tap). The tempo then shows "(set)": the beats keep that spacing and only where
  they fall is still found, and chords are judged per beat at that tempo. **Auto** goes back to
  the tempo found. A set tempo stays for the next song; `--tempo BPM` sets it at start.

It uses the standard library only (Server-Sent Events, `hearsight/webui`), so it runs in each model
environment.

**A recording as a chord chart in bars:**

```bash
cd models/band && uv run run.py ../../out/charts ../../out/song.wav
uv run scripts/show_chart.py out/charts/song.json
```

**The easy way: the home page.** This opens <http://localhost:8767>:

```bash
uv run scripts/study_web.py
```

With no songs of your own yet (real songs are never committed), `uv run scripts/demo_songs.py` writes four
made-up ones to study (`<private>/songs/demo_*`), and `--clip` adds a made-up recording (`demo_clip`) for study
mode's transcription.

From there you can:
- start live mode (band mode, band mode with the piano model's notes, or keys mode) and open its page;
- send a song to study mode (`/study`): drop an audio file (MP3, WAV, FLAC, M4A...) or pick a captured
  recording and watch it go through the steps. Songs are read one at a time, and uploads stay in `<private>/out/study/uploads/`;
- read the guides (**Guides** in the menu): the guides of `docs/`, with the on-screen Exquis beside them,
  each under the app's own bar (its name leads back home, as on every page: **Transcriptor** on the app's pages, **Hearsight**, the guides' site, on the guides; there is no Home entry);
- open any song already studied. This reads its saved data and never uses the GPU. Each song shows once and opens
  its latest version; hover it for the others (from the sheet, from the recording, a recording sent again). Songs
  are grouped by scale (major, minor, Dorian...: one shape on the Exquis whatever the tonic), by key, by loop shape
  (Cascade, Disc, extreme, subdued: how the loop pushes on or rests), or not at all.

**From a phone or another computer at home:** `uv run scripts/study_web.py --host <this PC's home-network address>`
(for example `192.168.1.10`; `ipconfig` shows it), then open `http://<that address>:8767` there. Live mode works
too: the app passes the live page's ports (8765, 8766) on to the live tool, also when band mode runs in WSL. The
music is still what this PC plays. Anyone on the home network can use the pages, and Windows' firewall must let
Python in on private networks. Such an address isn't a secure page, so the browser gives it no MIDI (no Exquis
lights from the live page, no MIDI output) and no pop-out; the guides' "Light my Exquis" goes through the PC.

**A study page** is the live page with the whole song loaded, in one window:
- Header: the key, tempo, meter and length. Hover the key for the scale and the notes outside it, and the source
  badge for where the chords and bars come from.
- Chord panel: the chord at the cursor, the song's loop and its shape (hover it for the terms), and the chords it
  uses most. When the block heard most is a long progression rather than a loop, the shape comes from the next
  block that repeats (choruses first), and names it.
- Under the roll: the song's chords bar by bar, sliding with the roll. Under that, the sections, which are also
  the seek bar. Hover a section for its bars, chords and bass line.
- Pointing at any chord shows it on the Exquis pads.
- Playing: Space plays or pauses. Click or drag the roll or the sections to jump, ← → move 1 s (Shift: 5 s), and
  clicking a chord goes to it. Play at 1×, 0.75×, 0.5× or 0.25×, and choose what you hear: the recording, the notes
  (for the instrument families ticked) or both.
- **Across / Falling** (beside the roll, remembered): the notes from left to right as on a piano roll, or falling
  towards the keyboard strip as in Synthesia or Guitar Hero: each note comes from the distance down its key's lane
  (5 s ahead at the top, drawn in perspective) and reaches its key when it sounds; bars and beats cross the road,
  each chord's name stands where it starts. Drag left or right or scroll to move; click a note to bring its start to
  the keys. Study pages only (live, the notes to come aren't known).
- The notes' sound, chosen in the select next to these buttons (the live page's too):
  - **Instruments** (the default): a recorded instrument per family, chosen in a small select beside the family's
    tick box: piano or electric piano for keys, six basses, seven guitars, a choir for voice; strings, flute and a
    warm pad have one each. Each is downloaded from GitHub Pages the first time its family plays (2 to 3 MB), then
    kept in the browser's cache, so it works offline after that. The page loads the song's instruments when it
    opens and Play waits for them (10 s at most); a note whose instrument is still loading stays silent, and one
    that can't be downloaded plays on the simple synth.
  - **System MIDI synth**: the notes go to a MIDI output, Windows' built-in synth by default (never the Exquis
    unless you choose it), one channel per family. The browser asks for MIDI first (Chrome or Edge); refused or
    missing, the instruments play instead. Windows' synth answers a little late.
  - **Simple synth**: a plain electronic tone, nothing to download.

  Instrument samples: Fluid R3 GM soundfont (CC BY 3.0) and Musyng Kite soundfont (CC BY-SA 3.0), pre-rendered by
  [gleitz/midi-js-soundfonts](https://github.com/gleitz/midi-js-soundfonts).
- A song from a sheet plays its notes only, because the sheet isn't in the recording's time.
- **From YouTube.** A song in a recording's time (from the recording, or a test reference) can play from its YouTube
  video instead of the capture. Paste a link to the *same recording* (not a live version or a radio edit) in the
  YouTube video panel. The page shows the capture's chords, pads, loop and bars at the video's time. It never
  hears the video, so line it up yourself: while it plays, tap **Tap on beat 1** (or the B key) on a few bar
  starts you hear. Taps that agree are averaged. **−50/+50** and **−bar/+bar** move the chords, and **first note
  here**, pressed when you hear the song's first note in the video, gives a first rough line-up (a new video starts
  with the capture's first note at the video's 0:00, since a capture often begins with some silence). The offset is saved in
  `<private>/songs/my_song/youtube.json`, `{"id": ..., "offset": the video's time at the capture's 0:00}`. **Capture /
  YouTube** chooses what plays when both exist. Play, Pause, the speed and clicks on the song then act on the
  YouTube player, and its own buttons drive the page. With **Both**, the **vol** slider beside the sound sets the
  notes' volume (also on a MIDI output; 100% is their own level, some 10 dB under a mastered record, up to 300% to
  match one), and the video's own slider in its player sets the video's.

  The page keeps YouTube's API terms (developers.google.com/youtube/terms): nothing drawn over the player, which
  stays at least 200×200 px with YouTube's own controls and links; only the documented player calls; the video
  never downloaded, captured or analysed (the analysis is from your capture); no playback you didn't start; the
  HTTP Referer kept. A public version would also need a privacy policy that names the YouTube API Services and
  links Google's privacy policy, a link to YouTube's Terms of Service, and the Made For Kids lookup of each video.

**The same steps by hand.** A song with a tab or score (its `reference.mid`, see *Test songs*) needs only its data.
That data is the key and scale, the sections from repeated chord blocks, the chords bar by bar with the colour tones
the chord instruments play (7ths, 9ths, 13ths), the bass line's role and who plays the chords. It is private, in
`<private>/out/study/data/my_song.json`:

```bash
uv run scripts/study_report.py my_song
```

With no song, the data for every song with a `reference.mid`.

For a song with no tab or score, transcribe its capture first (about half the song's length on the GPU). This
runs MuScriptor for the notes and SheetSage2 for the key, beats, sections and chords. Both weights are CC BY-NC:
MuScriptor's 5 GB download on first use; SheetSage2's 229 MB and MERT-v2-FullSong's 2.5 GB are gated, so accept the
terms of both repositories on Hugging Face and log in first. The result, `<private>/out/study/data/my_song_transcribed.json`,
is a draft with wrong and missing notes:

```bash
uv run --project models/muscriptor scripts/study_transcribe.py my_song
uv run scripts/study_report.py my_song --transcribed
```

A test song (one whose score is placed on its capture, as the scores read it) also has its test reference,
`<private>/out/study/data/my_song_test.json`. That is what the scores take as right: the placed notes with their beats and
bars on the recording, the chords, the key once heard, and the loop shapes read from the agreed chart. It plays
with the recording (Recording, Notes or Both). The home page lists them under "test references only":

```bash
uv run scripts/study_report.py my_song --test
```

The data holds facts only and the page draws them, so improving the page doesn't mean making the data again. When
the data's format changes (`DATA_VERSION` in `study_report.py`), the home page remakes it on the CPU the first
time the song is opened, in under a second.

### The score placer (working name)

For a score you own (a sheet, a tab or a MIDI file) and a recording of the same song: it places the score's notes
on the recording and gives a cleaned MIDI, `timed.mid`, with every note of the score once, pitches and velocities
as written, each at the time the record plays it, and a tempo that follows the record, so a DAW shows the bars on
the music. The scorers use it as the answer key of a real song once it has been heard right; it is also a way to
play along with a record from its score. `scripts/place_score.py` is one entry for the steps, each a subcommand
calling the script that does it (the scripts work on their own too):

| Step | What it does | Writes in the song's folder |
|---|---|---|
| `convert` | the score to MIDI: a PDF through Audiveris, a Guitar Pro, MuseScore or MusicXML file, a Power Tab file through TuxGuitar (see *Setup*), a MIDI as it is; `--recording FILE` takes any audio file as the recording | `reference.mid`, `capture.wav` |
| `align` | the score on the recording, chroma against chroma (`align_score.py`; `--linear` for a record played to a click) | `aligned.mid`, `aligned.align.json` |
| `time` | each stroke on its attack, the tempo beat by beat, the fixes heard written in `hints.json` (`timed_score.py`) | `timed.mid`, `timed.json`, `timed_notes.json` |
| `pins`, `check` | pins measured on keys mode's log of the recording (`capture.json`), printed for `hints.json`; the score's key against the recording's and the placement against the log | (prints) |
| `listen`, `scan` | the listening file, the recording left and `timed.mid` right (`<private>/out/listen/<song>.mp3`), and the spans to hear first (`<private>/out/listen_scan/latest.md`) | |
| `verdict`, `heard` | what was heard of a span (`<private>/results/verdicts.jsonl`); the placement heard right, with the spans heard off | `trust.json` |
| `status` | per song: which outputs are there and newer than their inputs, scanned or not, verdicts, heard or not | |

A song is a name of `<private>/songs/` or any folder that holds a score (in `sheets/`, or a `reference.mid`) and a
recording (`capture.wav`, or given to `convert`); no GPU. `time` renders the score through FluidSynth (in WSL, see
*Requirements*) to compare sound with sound; `listen` needs `ffmpeg`. A worked example on a made-up
song, the pop loop of `scripts/demo_songs.py`, whose recording is its own score played 4% slower after 1.5 s of
silence (FluidSynth), in a folder of its own:

```bash
uv run scripts/place_score.py convert out/place_score_test/demo_placer --recording out/place_score_test/recording.wav
uv run scripts/place_score.py align out/place_score_test/demo_placer
uv run scripts/place_score.py time out/place_score_test/demo_placer
uv run scripts/place_score.py listen out/place_score_test/demo_placer      # <private>/out/listen/demo_placer.mp3
uv run scripts/place_score.py status out/place_score_test/demo_placer
```

`convert` copies `sheets/my_score.mid` to `reference.mid` and the recording to `capture.wav`; `time` prints where
its notes went (`placed 100%`, attacks matched 1.64 against 0.53 for `aligned.mid`), and `status` then shows `ok` for `convert`, `align` and `time`. `scripts/place_score_test.py`
makes that song and runs these steps, then compares each note of `timed.mid` with its known time:
every note of the score once, 10 ms off at the median, 24 ms at 90%, 97% within 50 ms (about a minute). `aligned.mid`
alone is 395 ms off at the median: on a loop song the chroma path can slip by a loop, and `time` keeps to the
recording's attacks. For a real song, the listening file comes next: `scan` lists the spans to hear first, `verdict` keeps
what was heard, `hints.json` takes the fixes (`timed_score.py`'s docstring lists them; `pins` measures some), `time`
again, and `heard` once it sounds right.

## Layout

| Path | What |
|---|---|
| `hearsight/capture.py` | WASAPI loopback capture of the PC's output, resampled to the model rate (`LoopbackCapture`; on a Mac, `mac_capture.TapCapture`) |
| `hearsight/mac_capture.py`, `hearsight/mac_tap.swift`, `hearsight/mac_tap.plist` | The Mac's capture: a Core Audio process tap of everything the Mac plays, streamed by a small Swift program (its own Info.plist, so macOS asks for system audio access for it alone) and read as `LoopbackCapture` |
| `hearsight/live_piano.py` | Live piano engine: sliding window, the model on each window (`piano_engine.window_model`), note events |
| `hearsight/note_stream.py` | The piano package's note post-processing, streamed frame by frame |
| `hearsight/piano_engine.py` | Model loading, the model on one window for the live engine (a CUDA graph; on a Mac, the note half through Core ML), and the sliding-window simulation used by the tests |
| `hearsight/rhythm.py` | Beat tracking from note onsets; bar (beat 1) from chord changes and bass notes; loop length |
| `hearsight/harmony.py` | Chord per beat, key, notes heard |
| `hearsight/scales.py` | The scale shown with the key: 27 candidates, chosen from the notes heard |
| `hearsight/analysis.py` | Ties beats, loop, chords and key together for the live display |
| `hearsight/theory.py` | Degrees and Roman numerals in the key; why a chord or a note outside the scale works |
| `hearsight/loop_shape.py` | A chord loop's shape (12tone's model): each chord a connector, signpost, destination or island; Cascade, Disc, extreme or subdued loop; and Tagg's positions of its chords against the home chord (home, outgoing, medial, incoming) and his two-chord shuttles |
| `hearsight/modes.py` | The seven modes from one formula, their chords, their tritone and their notes a fifth apart; a loop of four chords read from a home chord (where it rests, the home chord's role, the way home, the modes it fits). Used by the theory guide's figure, not by the live pages |
| `hearsight/moves.py` | A catalogue of 27 named chord moves (the resolution, the two-five-one, the crying turn, the royal road…) written up from the major home with triads, sevenths and colour notes, and a finder that labels the moves in a list of chords or of chord names as charts write them (`find`, `find_names`, `by_junction`), reading a chart by three rules (a chord held while its colour changes is one chord; a slash chord with no third, F/G or Dm7/G, is a suspended chord on its bass, which takes a dominant's place; a diminished chord leading up a half step is a dominant without its root); the bass steps down (I → V/7) beside its longer form, the bass walks down (I → V/7 → vi); a change no move covers says its root move in words, apart from the labels (`plain_by_junction`); told that the key is minor (`minor=True`), it also reads from the minor home, where the resolution V → i, the two-five-one iiø → V → i and the false ending V → VI have a form of their own under their names (`MINOR_FORMS`); at every change, the tendency tones of the chord before and what the next chord does with each ("the leading note B rises to C", "the seventh B♭ falls to A", "the seventh G stays"; a dominant falling a half step read as the tritone substitute, D♭7 → C saying what G7 → C says; `tendencies_by_junction`, `names_tendencies_by_junction`, `tendency_words`, `chord_tendency_words`, each note named by its chord), a description apart from the labels; the applied chords, each chord read as added in front of the next one or not (its applied dominant, the tritone substitute of it, the backdoor dominant ♭VII7 → I, its applied ii) and the chords left without them (`applied_by_chord`, `names_applied_by_chord`, `left_chords`, `loop=True` for a loop; the words `applied_words`, `applied_mark`, `chord_applied_words`, `chord_left_words`: "V of F", "Left without the applied chords: Cmaj7 Fmaj7"), a description too, never a label; told that the key is minor (`minor=True`), the minor home's minor chord is never an applied ii (Am7 D7 in A minor is i → IV); stated and proved in `spec/lean/MusicSpec/Moves.lean`. Nothing calls it yet |
| `hearsight/waiting.py` | Chords left waiting, on any note clock whose fifth makes a chain (12, 19 and 31 notes): which chord waits for which, by Rohrmeier's rules (roots and families only) and, as an option, five pop and rock steps (`dep`); the pile read left to right and what waits (`pile`, `waiting`); a loop as a ring of steps (`ring`) and the key it leans to (`home`, a score of this program); the endings (`ending`); the chords offered next from a pile (`candidates`, `next_chords`, `way_home`); chords as places on the chain of fifths from C, so C♯ and D♭ stay two notes on 19 and 31 (`name`, `place_of_name`, `chord_of` for a 12-note chord, `semitones` for the pitch). Stated in `spec/lean/MusicSpec/Waiting.lean` (the rules, the pile, the ring, the home, the endings); ported to `theory.js` and shown on the sketchpad's What waits |
| `hearsight/schemas.py` | Stock progressions of pop, rock, soul and blues, each with its source and the styles it is listed under, and the chord they would play after a chart's last one, with how many songs of the style go there (`hearsight/next_data.py`): the sketchpad's Where songs go next. |
| `hearsight/variations.py` | Another progression from one you have: the ways the textbooks give, each a `Rule` with its source and page, in three families: chords added in front of a chord (its applied V7, its ii-V and its applied ii, each in both forms, m7 and ø7, the diatonic fifth, its IV as a plagal step, the leading-tone diminished chord, IV and ♭VI before the key's V, its common-tone diminished seventh; the same chords at the same place offered once, under the rule listed first), a chord replaced (the dominant seventh on its root before a chord a fifth below, the tritone substitute, mode mixture in a major key, the leading-tone chord, ii for IV, the backdoor dominant and ♭VII for V, V for VII in a minor key, the interrupted cadence, the eleven chord), a loop started on another of its chords. `options(chart, home_minor, loop)` lists each rule where the chords allow it, `apply` gives the new chart and where it changed, `rotations` every rotation, `words` says it ("C7 added before F: the applied V7 of F"), `read_back` what the finder (`moves.applied_by_chord`) reads on the new chart; never a chord played twice in a row. `STARTS` the guide's five starting progressions at three levels; `typed_chart` a progression typed by name ("Cmaj7 Fmaj7", "Am | Dm -> E7") placed in a key, with the names it could not read (the quality read by `moves.name_quality`). Stated and proved in `spec/lean/MusicSpec/Variations.lean`; ported to the browser in `theory.js` and used by the chord moves guide's section "Making another progression from one" |
| `hearsight/best_layout.py` | Which layout of the device is best: span, different notes, complete range (the longest run of semitones all on some pad) and notes under the hand (within two pads) for any steps; the tilted Tonnetz (7, 4) is the best balance (53 semitones in a row, 670 notes under the hand); proved in `spec/lean/MusicSpec/BestLayout.lean`, shown in `docs/change.html` ("Which layout is best") |
| `hearsight/pads.py` | The two pad layouts on one hexagonal grid: the Exquis one (up-right +4, up-left +3) and the Tonnetz one (+4, −3), the note on a pad, the same note's pad in the other layout, and each chord type's shape (the nearest pad for each chord tone); the device's 61 pads and how it is held: the Tonnetz layout is the tilted Tonnetz (set in the Exquis app as 3st 4, 4st 7, the device turned 60° clockwise: 70 semitones, 61 notes each on one pad, against 40 held straight), with the settings considered and their ranges. Drawn in `docs/layouts.html` (Pad layouts: the whole device in both layouts, how to set up the tilted Tonnetz, the mirror between them, the circle of fifths, every chord's shape on one patch of pads, each card playing its chord, common progressions with their root moves, each chord and its shape playable, and a play button; one Home note, in a bar that stays at the top, names the pads, roots the shapes and keys the progressions); not used by the live pages |
| `hearsight/audio_window.py`, `gm.py`, `midi_out.py` | Small shared pieces: the audio window both live modes step through, the General MIDI instrument groups (with the reference's and band mode's views of them), and writing a MIDI file |
| `hearsight/exquis_lights.py` | The Exquis lights through the PC, for the guides served by the app (`/api/lights` of `scripts/study_web.py`): the notes a page wants lit, sent to the keyboard plugged in here as plain Note On / Off on channel 1, only what changes (the same rule as the panel's Web MIDI, `hearsight/webui/exquis_link.js`) |
| `hearsight/offchord.py` | The live page's "off the chord" widget: notes heard off the shown chord and what each does |
| `hearsight/paths.py`, `hearsight/songs.py` | Where the data lives: the downloads in `data/`, the private folder (`HEARSIGHT_PRIVATE`, `.hearsight-private`, else `data/`) with the real songs, notes and results; a song's folder and files by name |
| `hearsight/results.py`, `hearsight/evalstats.py` | The results store, the song split, each stage's code hash; intervals and paired tests over songs |
| `hearsight/reference.py` | A song's `reference.mid` as perfect notes, beats and bars, with the chord names and section names written in its tab, score or chart in `chords.json` |
| `hearsight/chordname.py` | A written chord name (`Am7`, `F#7sus4`, `Bbmaj7/D`, `C6/9`, `G7?`) read into root, quality, bass and guess: the one reader behind the reference, the chart scores and the section scores, with the two readings of the quality they were built on. Also the one reader of the chord models' labels (`A:min7`, `G:maj/3`) and their tables, for band mode and the scripts that score it; a note name alone is `pitch.note` |
| `hearsight/study.py` | Whole-song analysis (study mode): beats, chords as segments, key; chord chart, sections, bass role, who plays the harmony |
| `hearsight/webui/` | Live page: event server (`server.py`), events (`events.py`), the page (`index.html`, also the study page in song mode) and its instrument panel, shared with the guides (`instrument_panel.js`, the element `<instrument-panel>` the page hands the key, chord and notes as properties, which hosts the view and, through `panel_host.js`, the keyboard's switches, the Keyboard chooser and the link; `exquis_view.js`, the on-screen Exquis as the element `<exquis-view>` (Lit: its markup, look, parts and slots; properties in, events out), drawn by `exquis_pads.js` (the pads, the chord triangles, the key's chords, the buttons and settings, no framework); `exquis_link.js`, the only code that talks to the physical Exquis: the lights, the key, the layout read, the keyboard chosen) and its notes' player, shared with the guides too (`sound.js`: the soundfont files read and kept in the browser's cache, the decoding, the simple synth, the notes' scheduling, the volume, the compressor and limiter, the MIDI output's messages; an ES module the page imports; with `?sound-engine=smplr` in a page's address, smplr loads and plays the samples instead, a trial, off by default: same soundfont file, cache, timing and chain); the browser's one copy of the music theory, shared with the guides too (`theory.js`: note names, triads and P, L, R, degrees and numerals, the triads of a scale, strong moves and loop shapes, the modes and a loop's reading, the keys' spellings, the pad layouts, another progression from one (`variationOptions`, `variationApply`, `rotations`, `variationWords`, `variationForm`) and a progression typed by name (`readChordName`, `nameQuality`, `typedChart`); its tables written from the Python, checked by `scripts/theory_js_test.py`) and small helpers (`util.js`: `esc`), all ES modules: the page's own script, a module, imports `theory.js`, `util.js`, `sound.js` and `instrument_panel.js`, which imports the rest, and sets no globals; home and study mode pages (`home.html`, `study.html`, `pages.css`) served by `scripts/study_web.py`; the design tokens every page links first (`tokens.css`: the colours and fonts the pages and the elements share, the app's palette and the guides', light and dark, each defined there only; `scripts/guide_page_test.py`'s tokens kind checks it) |
| `models/band/` | Band mode: BTC + Beat This! runner (`run.py`), live terminal (`live.py`), its display replayed on the CPU from saved model outputs (`replay.py`), YourMT3+ notes (`notes.py` + `notes_worker.py`), the SheetSage2 corrector's client (`corrector.py`; its worker is `models/sheetsage2/live_worker.py`); the messages between band mode and both workers, for both ends, are in `worker_pipe.py` |
| `models/sheetsage2/` | SheetSage2: whole-song runner for study mode (`run.py`), the corrector's live worker (`live_worker.py`), its own plan with every finding (`PLAN.md`) |
| `models/basicpitch/`, `models/yourmt3/`, `models/mt3/`, `models/transkun/`, `models/muscriptor/` | Runners for the model comparison |
| `models/sep/` | Source separation runner (HT-Demucs, SCNet-large), whole file or live windows |
| `phone/` | Band mode on a phone, in its browser and in an app: ONNX export of BTC and Beat This! with the PC's answers (`export.py`), the models' inputs in JavaScript (`frontend.js`, checked by `frontend_test.mjs`), the bench and microphone pages (`bench.html`/`bench.js`, `mic.html`), their server (`serve.py`, reached through `adb reverse`), the same models on the PC (`pc_bench.py`), both models as LiteRT for native Android (`to_tflite.py`, in WSL), the bench's files for a claude.ai artifact (`pack_artifact.py`), Beat This! in 16 bits (`to_fp16.py`), beat options scored on the rendered songs (`beat_options.py`), and a minimal Android app (`android/`, its own README: live chords and beats from the microphone or other apps' sound, and the bench); results in PLAN.md, "Phones" |
| `docs/` | The guides, stand-alone pages, as tabs of one journey a beginner walks through, each a plain name with the classic term beside it (their order, the top block and the old addresses in `guide_site.js`; checked by `scripts/guide_site.test.mjs`; also in `guide_site.js` the glossary, each notion of the journey with its words, its home tab and a one-sentence definition, from which a chip, `<a class="term" data-term="mode">modes</a>`, gets its link and a note opened by a tap; `scripts/term_order.mjs` lists the notions each page uses before the tab that introduces them, at first glance and in its folds, to `out/term_order.tsv`, and `scripts/term_order.test.mjs` keeps those counts to the baseline `scripts/term_order_baseline.json`, a ratchet: a new early use fails, and fewer fail too until the baseline is lowered with `node scripts/term_order.mjs --accept`): Start (`start.html`: a story on a stage that fills the window while its cards scroll over it (in the site's light or dark theme, a Scroll cue at its foot, the opening's soft focus cleared by the scroll), the drawing following the scroll continuously: a title, one octave of a piano with each key named, three notes struck together, the keys fading and the same notes gliding onto the map of chords, its lines drawing in, its triangles major (warm) and minor (cool) to tap, the Instrument button shown, a rail of the steps; the Instrument panel starts closed there (`<body data-gx-closed>`); then four loops to play at once on the map of chords, the journey with one line per tab on what it lets you do, the tools), Notes (`notes.html`: the twelve notes on a clock to play, steps, sharps and flats, a scale and a key, the circle of fifths), Chords (`chords.html`: a chord on a root picked, major or minor, the seven chords of a key, all 24 chords on one map), Loops (`loops.html`: a loop to play and change, the same loop as names and numerals in any key, then where a loop leans: each chord's place against home, and where the push of its root moves lands), Bright and dark (`keys.html`: the modes, keys side by side, the loops in a mode), Moves that work (`moves.html`: home and two ways back to it, the moves of triads, more behind "With richer chords"), The map of chords (`change.html`: the three flips first, then the whole map and where a chord can go, with the Exquis pads and the best pad layout), Richer chords (`shapes.html`: a triad then the same chord with a seventh, the shapes, the same notes over another bass), Other keys (`otherkeys.html`: how near another key is, a cadence at home then in the key tapped; modulation, transposition, the pentatonic), Blues (`blues.html`: the twelve bars as a loop, the quick change, the minor, jazz, bebop and Bird blues; the blues scale over each chord, which notes rub), Jazz (`jazz.html`: guide tones, tensions, a loop jazzed up, forms, upper structures), Math fun (`chains.html`), What is proved (`proofs.html`, with the full list of sources); a Tools menu at the row's end (the live listener and study mode inside the app, the sketchpad, the pad layouts, the technical pages); Previous and Next at each page's foot; the old first page `theory.html` and old links (`theory.html#id`, `keys.html#kn-fig`, `loops.html#all-24`) go on to the page that now holds the part. In detail: `change.html`: The map of chords; `chains.html`: Chains and cycles (ending on the tours that play all 24 chords once, stepped or played on the fixed Tonnetz); `shapes.html`: Richer chords (a triad and its seventh on a clock, the shapes on the Tonnetz, the same notes over another bass, changing a seventh chord, progressions with shapes); `keys.html`: Bright and dark (a mode as a key's seven notes on another home, the names of the seven, relative and parallel keys; the line of fifths: the seven modes as windows of seven places, each one note from the next, and their centre of gravity; a loop's chords on the line, the stretch they cover, the mode they fit or the notes past it, inside major and minor or not, and two loops compared as a verse and a chorus; the loops in a mode, moved from Loops); `loops.html`: Loops; their shared style and code in `theory_pages.css` and `theory_pages.js`), with what is proved about it on a page of its own (`proofs.html`: the Lean spec's theorems in plain words, the mathematical objects, what is proved, tested or neither, the code files; text only, no sound), the pad layouts (`layouts.html`) and the chord moves (`moves.html`: every move of `hearsight/moves.py` on small pianos in the 12 major keys, with triads, sevenths or colour notes, which notes stay and which move a half step, and two long progressions read move by move, each to hear; then "Making another progression from one": a start chosen at the page's key and level, or chords typed by name in the page's key (a loop or not, in the major key or its relative minor; a name not read is said and nothing starts), the chart as tiles to hear and play, a tile also choosing its chord, the steps the textbooks give for the chosen chord under Add in front of it, Put in its place and Start the loop on it, each one button naming the chords it gives, the steps taken in words with Undo on the last, Start again, nothing stored), the sketchpad (`sketch.html`, in the Tools menu: a loop of 2 to 24 chords, each ½, 1 or 2 bars, in up to eight sections, in the key of the bar's Key menu, as tiles to select, add, remove, move (dragged, or Move buttons from the keyboard) and replace, played once or looped at its own tempo with the bar's Chords and Sound menus, the sounding chord lit and handed to the instrument panel; chords put in by tapping the map of chords (a tap plays the chord, a second tap puts it in) or typed by name (`Theory.typedChart`, a name not read said); the loop drawn on the map as a numbered path, each chord on the copy nearest the one before, the move back marked, the selected chord's P, L and R beside it, a chord other than a triad as note dots, the home chord outlined, the grid fixed; each move between two chords: the root move strong or weak, its short name (`Theory.changeLabel`), the notes held and moving; the readings, each with its source behind "i": numerals, the loop's shape, Tagg's line (`theory_pages.js`'s `loopLines`), the modes it fits, the reading from home; what to try, by what is wanted (richer, colour, home, keep moving, darker, brighter, swap, surprise, reorder), each with Hear and Keep, Undo for each section; inside the chords, the guide-tone line and the notes the key adds to the chosen chord, the avoid notes marked; another section, a chorus for the verse or a near key through a pivot chord, and the twelve-bar forms; a loop sent from a guide opens as a new section, kept once it is changed; sketches kept in this browser (`localStorage`) with a heard box and a note, exported and imported as one line; what to play and listen for, marked not yet heard; What waits (`hearsight/waiting.py` through `theory.js`): the loop as a ring of steps that settle, hold or move on in the bar's key, the key it leans to with no key given, the chords left waiting after each chord read once, a chord the rules do not read named and left out; a switch for the pop and rock steps (the rules are written for any note clock, the page reads 12 notes); its music logic in one function, `sketchMusic(Theory)`, checked by `scripts/sketch_page_test.py`), the harmony trees (`tree.html`, in the Tools menu: a chord progression typed by name or chosen among examples, 2 to 24 chords of ½ to 4 bars, drawn as the tree of which chord waits for which (`hearsight/harmony_tree.py` through `theory.js`: Rohrmeier's rules as `waiting.py` reads them, the strong bars helping choose), as a tree, arcs over the chords or nested bands, with its three cheapest readings, a switch for the rhythm and one for the pop and rock steps, each branch tapped to hear its part; its logic in `treeMusic(Theory)`, checked by `scripts/tree_page_test.py`), all in one look, light and dark (the palette and the serif of the titles in `tokens.css`, the colours by meaning: major amber, minor blue), each beginning with the same top block (the app's bar, then the row of the journey's tabs and the Tools menu; its look in `guide.css`, linked by each page and published beside it, after the tokens `../hearsight/webui/tokens.css`; each guide's `<html>` has the class `guide`, which gives it the guides' palette; inside the app the bar shows the app's menu, outside it the name and ◐ only), then a bar that stays at the top while the page scrolls, with the page's key (the theory guide's Key, the pad layouts' Home note, the chord moves' Key and level) and the Chords and Sound menus at its right end, with one script for their sound (`guide_sound.js`: the Chords picker, block chords by default or arpeggios, a scale played note by note each note fading as the next starts, each chord's notes one after another from the bass up, ringing on to the chord's end, within its slot of a loop, the choice kept for every guide; the instrument picker, the electric piano by default, the recorded samples or a simple synth, played by the live page's player `hearsight/webui/sound.js`, loaded from there or from beside a published guide; the sticky bar's height for the pages' layout) and one that imports the browser's music theory before the page's figures are drawn (`guide_theory.js`: the modules `hearsight/webui/theory.js` and `util.js`, from there or from beside a published guide, and the page's import map for the copy of Lit, `vendor/lit-core.min.js` in either place; a module does not run from a page opened from disk, so a guide opened that way says to read it through the app or `scripts/guides.py`), one for the instrument panel (`guide_exquis.js`: the live page's panel, `<instrument-panel>` of `hearsight/webui/instrument_panel.js` with its on-screen Exquis and its link to the keyboard, handed the chord and key as properties, shown beside the text with the chord played and its key, sharing the live page's pad settings and keyboard switches: "light my Exquis" lights the notes of each chord played, through the app on the PC or through Web MIDI, "key on my Exquis" shows the page's key on the keyboard, the Keyboard chooser picks the device or None); served by the app (`scripts/study_web.py`, **Guides** in its menu) or alone (`scripts/guides.py`), or built into one file each by `npm run guides` (`scripts/build_guides.mjs`, with `guide_modules.js` as the bundle's entry: the modules handed to `guide_theory.js`, which then imports nothing); the architecture guide (`architecture.html`), how the scoring works (`scoring.html`), and two pages on SheetSage2 (`ml_sheetsage2.html`, `ml_speedups.html`) |
| `scripts/` | Live tools, test-data rendering, benchmarks (below) |
| `package.json`, `package-lock.json`, `tsconfig.json`, `tsconfig.views.json`, `vitest.config.mjs` | The browser code's development tools from npm, pinned (TypeScript, Vitest, happy-dom, tonal for a test, rolldown), and Lit, the pages' copy's source: the types of the browser files listed in `tsconfig.json` (strict) and `tsconfig.views.json` (the views' modules, not strict) and the Vitest tests in `scripts/*.test.mjs`; `node_modules/` (not in git) from `npm ci` |
| `hearsight/webui/vendor/` | The pages' copy of Lit (`lit-core.min.js`, its licence `LICENSE-lit.txt`): one ES module made from `node_modules/lit` by `npm run vendor` (`scripts/vendor_lit.mjs`), found through the pages' import map (the live page's own, the guides' written by `docs/guide_theory.js`), served by the three servers; `scripts/vendor_lit.test.mjs` checks it is the Lit installed. The copy of smplr (`smplr.min.js`: its `Soundfont` and `CacheStorage` only, `LICENSE-smplr.txt`), made the same way by `scripts/vendor_smplr.mjs`, imported by `sound.js` for its trial only; `scripts/vendor_smplr.test.mjs` checks it, `scripts/sound_smplr.test.mjs` the trial behind the player |
| `phone/ios/` | The iPhone tests (below): the test app (`Bench/`, Objective-C++, ONNX Runtime and Core ML), Core ML conversion (`to_coreml.py`), the Mac's reference timings (`mac_bench.py`), the browser bench and its server (`web/`, `serve.py`), Safari over the cable (`inspect.mjs`) |

## Tests and benchmarks

All the tests compare against known answers. Results are in [PLAN.md](PLAN.md), and every
measurement can go in the **results store** (`hearsight/results.py`, `<private>/results/`, local: it holds
the real-song results) so runs and changes can be compared:

```bash
uv run scripts/scorecard.py run
```

runs the battery on today's code and records it (the reference MIDIs as perfect notes, then every
capture against its placed score, chord chart, sections and labels, in both modes; band mode replays
each capture once, ~1 h; `--reuse` keeps its runs). `--only` picks parts: `keys` (keys mode alone,
no GPU), `rendered` (each reference MIDI rendered to audio: exact answers for every song, recorded or
not), `band-given` (band mode with the tempo set), `band-notes` (its notes). `--songs` or `--quick`
(the songs of `<private>/results/quick.txt`) run a few songs.
`scorecard.py show` prints where each song stands per mode and area (notes, chords, key, tempo,
beats, lines on screen), `compare A B` two runs on the songs both have (how to judge a change),
`coverage` what each song is scored on and why not, `history` the changes tried with their before
and after, `runs` the runs in the store, and `html` all of it as a page (`<private>/out/scorecard.html`). Runs
labelled `baseline-...` or `current` are official; a label such as `try-my-change` stays apart until
compared. Every test script takes `--record LABEL`.

Scores are per song, and `±` is a 95% interval over songs. `compare` gives each change its interval,
an exact paired test corrected for the number of scores read, and a verdict: better, worse, no
evidence, or too few songs. One song in three is set aside (`<private>/results/split.json`) and read only
with `--holdout`, at milestones. `status` shows each stage (note recognition, chords from notes, band
mode) and what its code left stale; `watch` reruns what needs no GPU when the chord code changes.

| Script | Measures |
|---|---|
| `scripts/offline_test.py` | Piano model on one file, GPU timing per window |
| `scripts/get_maestro.py`, `scripts/window_test.py` | Whole-file vs live-window transcription on MAESTRO / SMD |
| `scripts/render_testset.py`, `scripts/compare_models.py` | Six note models on real piano, rendered instruments and band mixes |
| `scripts/sep_test.py` | Separation quality (SDR per stem) on BabySlakh, whole file vs live windows |
| `scripts/chord_test.py` | Keys-mode chords, tempo, loop and key on rendered progressions; `--replay`: the piano model's saved notes fed to the Analyzer on the CPU (1 min instead of 19 with the GPU, same scores), for changes to the analysis only |
| `scripts/scale_test.py` | The scale shown with the key (leading tone, harmonic minor, modes, Phrygian dominant...) |
| `scripts/loop_shape_test.py` | The loop shape on hand-made loops (I–V–vi–IV, I–vi–IV–V, ii–V–I, 3- and 5-chord loops...) |
| `scripts/theory_props_test.py` | Rules the theory helpers must keep for every input (a loop's kind in every key, chord names read back, spelling), exhaustive or sampled with Hypothesis; known defects listed in the script. Also checks the counts of loops and the sample loops that `docs/loops.html` carries (the best layouts: `docs/change.html`) (`--block` writes that data to `out/loop_rule.json`), the two pad layouts and their chord shapes, the device's pads, its turn and the settings' ranges (`hearsight/pads.py`) with the data `docs/layouts.html` carries (`--block`: `out/pad_layouts.json`), and study mode on songs too short to show a tempo |
| `uv run scripts/types_test.py` | Type check of the typed modules, by ty (`uv run ty check`) and ruff, as strict as mypy's strict mode was (no value of unknown type returned as a typed one, every function annotated): all of `hearsight/` but the results store (the theory helpers, the keys-mode engine and analyser, the readers of reference material, the capture, the WSL bridge and the page's server) and band mode's `live.py`. The list is in `pyproject.toml`; the scripts and band mode's other files are not typed |
| `scripts/theory_libs_test.py` | Our chord tables next to music21 and pychord on every root: the differences are listed with their reason, a new one fails |
| `scripts/theory_snapshot.py` | What the theory helpers, the keys-mode analyser fed made-up notes in 20 ms blocks, band mode's display fed made-up chord labels and beats, and the readers of MIDI and chord files return on fixed inputs (no audio, no GPU). `--check` compares with the committed digests (`scripts/theory_snapshot.digests.json`) and prints the cases that differ; `--accept` makes the current behaviour the committed one |
| `scripts/move_count.py` | How often each chord move is used: the changes between consecutive chords of chord charts, each chord reduced to its major or minor triad (sevenths folded in; sus, diminished, augmented and power chords break the chain), named by `triads.move_between` (P, L, R, S, N, H, R′ from major and from minor, else the pair written from C, "C G"), with each move's share of all changes and the songs holding it. `jams FOLDER ...` reads JAMS chord annotations, one column per folder, e.g. four ChoCo partitions (about 45 MB by git sparse checkout into `data/choco`: the docstring); `--examples N` lists the songs that use each move most, with the two chords as annotated. `songs` counts the private songs' chords.json (printed only). `--write docs/move_counts.js` (with `jams`) writes the table the theory guide reads (figure 2i's Songs, the "Heard in" numbers; committed for now with the published numbers only). Results: PLAN.md, the theory guide's "Heard in" lines |
| `scripts/mutation_test.py` | How much the quick checks see: plants a list of small mistakes in the theory code, one at a time in each of several copies side by side (`--jobs`, default 8: about 1 h 55 for the 1143 mistakes, so run rarely and `--only` the ones a change touches; one alone about 50 s), and says which checks notice each. A mistake no check catches marks code that nothing holds |
| `scripts/theory_js_test.py` | The browser's one copy of the music theory (`hearsight/webui/theory.js`, run by the live page, its on-screen Exquis and the guides), in Node without a browser (the module loaded as it is), about 6 s: its tables against the Python, and each function against the Python and the spec's tables (`out/spec`, when `spec_test.py` has written them) on every input where they are finite: all 20,736 four-root loops, the 24 flips, R′ and the 12 chords sharing a note with each triad, the seven modes, 150,000 readings, degrees, numerals and the triads of a scale on all 4,096 sets of notes, the 84 keys' spellings, the pads; another progression from one: the 19 rules, the options and their words on the catalogue and minor forms at three levels, the progressions and 2,000 drawn charts (4,201 charts), 180 chains of four steps in the 12 keys, and the spec's `variations.tsv` and `variationcharts.tsv`; chord names read (`chordname.read` and `moves.name_quality`) on 4,259 names and 18 typed progressions; `up` and `between` on clocks of 12 and 24; `util.js`'s `esc`. `--write` puts the tables back as the code gives them. Needs Node (says so and passes without it) |
| `scripts/quick_check.py` | All of the checks that need no audio and no GPU, side by side, 15 checks (`--changed`: only those the files changed since the branch left main concern): types, properties, the Lean spec, the library comparison, loop shape, scale, the snapshot, the browser's music theory (`theory.js`), the page's own JavaScript, the Exquis app files, the chord moves guide's JavaScript, the sketchpad's music logic, the harmony trees page's logic, the browser code's npm tools and the scorers, a line each |
| `scripts/npm_test.py`, `npm run typecheck`, `npm test` | The browser code's development tools (`package.json`, installed by `npm ci`): TypeScript checks the browser files listed in `tsconfig.json` (`checkJs`, `strict`, nothing written: the types are JSDoc comments, the files run as they are) and the views' modules in `tsconfig.views.json` (not strict), and Vitest runs `scripts/*.test.mjs` (`vitest.config.mjs`): `exquis_view.test.mjs` the element `<exquis-view>` in happy-dom (the same pads as its drawing, its properties, events, stored settings, parts, slots and theme); `instrument_panel.test.mjs` the element `<instrument-panel>` (the view hosted and its parts exported, the properties handed on before and after it is connected, the page's slots passed on, the view's events let through, the keyboard's switches only with a link); `term_order.test.mjs` the order of notions along the guides (above, `docs/`) and the chips; `build_guides.test.mjs` builds the three single-file guides (one file each, no other file referred to but the samples, the styles and scripts in their place, the modules and Lit inside) and runs their loader in happy-dom (the bundled modules taken, the panel built, nothing imported); `theory_tonal.test.mjs` sets `theory.js` beside tonal (MIT, test only) on its 12-note tables, the triads' notes and names, the modes and their chords, degrees, numerals and the 84 keys' spellings, the differences of convention written in the file; `moves_variations.test.mjs` the chord moves guide's section "Making another progression from one" in happy-dom (the page's own scripts on its markup: the starts, a chord chosen by its tile and outlined, its steps under their headings in their order with both forms of the ii, the chains from ii V I, a step taken by its row and the chords it changed marked, the chord chosen after it, Undo on the last step's line, Start again, the key changed keeping steps and chord, the level changed, a rotation, the minor start's numerals, a start typed by name (in the key shown and another, a loop, a minor key, the separators, a name not read), a tile struck, Play and Stop); `sketch_sections.test.mjs` the sketchpad's sections in happy-dom (a loop from a link never written over the kept ones, Undo for each section, a section removed brought back); `sketch_links.test.mjs` every Open in Sketchpad link, in every key, read back by the sketchpad as the chords its figure shows; `jazz_page.test.mjs` the guide tones played alone and over their root (the three through `guide_page.mjs`, which opens a guide in happy-dom). Needs Node (says so and passes without it); fails, saying to run `npm ci`, when the tools are missing or not at the pinned versions |
| `spec/bridge/` | A second, optional Lean project, with Mathlib: it requires `spec/lean` and the music-conjectures repository and shows that some of the spec's definitions are special cases of definitions proved on there, so the general theorems apply to them: the scales of `Scale.lean` are Clough and Douthett's J-function, maximally even, of two step sizes, and on a coprime clock Myhill's and generated, on every clock; the loop shapes' strong move and destinations are those of music-conjectures' note clocks, so settling steps are strong; the pile of `Waiting.lean` is its general pile, so it closes exactly on what the grammar of its rules derives, and its rules are music-conjectures' `WaitingClock` on every clock, so they hold the same in every key, settling steps are strong and the endings hold exactly when the fifth goes round the clock in at least 4 steps but not 5; the pivot chords two keys share are its general count on the chain of fifths; the shortest distance is its own, and three rotations suffice for `halfSteps`; `flipSteps` is the distance of its flip graph, twice the root steps on the folded Tonnetz between major triads (and minor ones), at most 5, so every triad is within five flips; the moves that keep a symmetric scale are its stabiliser, so limited transposition, stacks and the seven-note scales (on every clock) follow from its modes of limited transposition; Hearsight's UTTs are Hook's on every clock (Hook's theorem); a map of the triads commutes with P, L, R exactly when it is a transposition or a mirror; the flips have 62 Hamiltonian cycles; Lerdahl's printed table agrees with its computed one but at ♯IV (`Bridge.lean` lists every link). `cd spec/bridge; lake build`: the first build downloads Mathlib's cache (several GB). The quick checks do not run it; the workflow `Lean bridge` builds it on GitHub when a file under `spec/` changes |
| `scripts/spec_test.py`, `spec/lean/` | The loop model and the P, L, R chord moves stated and proved in Lean 4 (no Mathlib), compared with `loop_shape` on every root pair and every four-root loop (its kind, and the three loops the same four chords make in other orders), and with `hearsight/triads.py` (P, L, R and a chord's notes) on all 24 chords, and with `hearsight/modes.py` (the seven modes, their chords and tritone; the chords of a key; a loop read from a home chord on 80,000 loops), with `pitch.triad` (a chord's kind, on every set of notes), `theory.degree` and `numeral` (with and without a scale), the chords a scale lists (`theory.scale_triads`) and the letters a scale is written on (`scales.spell`: a note of the scale on its degree's letter, every set of notes holding the tonic), the catalogue of chord moves and its finder (`moves.py`), the two pad layouts, the nearest pads of a chord's shape, and the device's 61 pads with the turn and each setting's notes (`pads.py`); the programs on lists of chords (`slots`, `cycle`, `shape`, and the loop found while it plays) compared on every small input and 8,000 longer ones. Also checks that what the spec states is the committed list (`spec/lean/statements.tsv`: every theorem's statement, every definition) and that nothing rests on a proof left out or on `native_decide`; `--accept` takes a change that is meant |
| `scripts/page_test.py`, `scripts/page_test.js` | The live page's own JavaScript, run in Node without a browser (the loader pulls the sections out of `hearsight/webui/index.html`'s module script by their comment lines, so the page needs no build, and imports the on-screen Exquis's drawing `exquis_pads.js`, `theory.js` and `util.js` as they are; the keyboard's switches run through the panel's host and link, `panel_host.js` and `exquis_link.js`, imported too), about 5 s: the chords' Roman numerals and the chords listed for every scale on every tonic (and on made-up scales) against `theory.numeral`, `theory.scale_triads` and `modes`; every note's degree and numeral, and the pads' degree labels, against `theory.degree` and `theory.numeral`; the notes on the 61 pads in both layouts, at each rotation, against `pads.py`; the chord triangles (every copy, root position, the touching pads of the Tonnetz); the key's chords kept within an octave of roots and their pitch span; C F G Am Dm G C bringing C back to its pad; the drawing unchanged with the triangles off; "light my Exquis" against a fake MIDI output; "key on my Exquis" against a fake MIDI access whose input answers as the device does (the exact SysEx bytes), and the pads following the keyboard's note layout from its answers; the "Keyboard" chooser of More settings with both switches, against a fake access holding several devices, and None (nothing sent, no MIDI asked, the switches inert until a keyboard is chosen again); the page itself holds no device code; the chord panel's pop-out window (its own copy of the panel, the page's changes carried over, nothing moved between the documents); the notes' player (`sound.js`, on stand-ins for Web Audio, the Cache API, fetch and the cut files beside a page: the soundfont file read against `scripts/guide_sounds.py`'s reading, the instrument kept and found again, the cut file first, the synth while an instrument fails, a note silent while its instrument downloads and late while it decodes, the chain, the volume, the MIDI output's messages) and the page's notes through it, started at once. Needs Node (says so and passes without it); `-v` lists every difference, `--page` checks a copy of the page |
| `scripts/guide_page_test.py` | The chord moves guide's own JavaScript (`docs/moves.html`), run in Node without a browser, in about 2 s: every move of `hearsight/moves.py` at the three levels in the 12 major keys, and the three long progressions: chord names, numerals, the name of every note, the notes of each chord, each root move (distance, strong or weak, words) against the Python; every voicing holds exactly the chord's notes with the bass lowest, on the drawn keyboard; every note shown as staying is shared; every half step the catalogue names shows as an accented chip; the progressions' labels are the table's; the line of tendency tones under each junction of the cards, the minor forms' cards and the strips is the Python's words, each note named by its chord; on the strips, each applied chord's mark and words and the line of the chords left are the Python's (`chord_applied_words`, `chord_left_words`), and no card is marked; the section "Making another progression from one" (`#variations`): for each chord chosen, the steps listed under it against `variations.options` at its place (the chords given as `moves.spelled` names them, the rule, `words`), every option once over all chords, on each of the five starts and four typed ones in the 12 keys at the three levels; chains of steps taken by choosing a chord and pressing its row, the chord chosen after each, Undo back to the start, Start again; each tile handing the on-screen Exquis its chord's notes; the shared player at rest after Stop; no Hear button; the guides' lights through the instrument panel (`docs/guide_exquis.js` building it with the guides' link settings) against a stand-in Exquis (only Note On 0x90 velocity 127 and Note Off on channel 1, all off when the keyboard is found, after each chord exactly its notes lit, a shared note not sent again, a chord pointed at sending nothing, none left when switched off, the earlier `guideLights` switch carried over); a key chosen in a guide reaching the keyboard with "key on my Exquis" on (the exact SysEx bytes) and nothing with it off or with None; the three guides loading `docs/guide_theory.js` (the browser's music theory, the modules `hearsight/webui/theory.js` and `util.js`, imported before their own scripts run: from the repository, beside a published page, missing, and from disk, where the guide says to use the app or `scripts/guides.py`; the live page imports them and the instrument panel in its one module script and sets no globals; the three servers send scripts as `text/javascript`, the type a module needs) and `docs/guide_sound.js` with no oscillator and no device code of their own, the live page and the guides playing through one player (`hearsight/webui/sound.js`), the guides' Sound menu on it in Node from the repository, published beside the page, missing, and with the soundfont's site out of reach (the synth until the samples are decoded, never half a chord sampled); the bar's Chords menu on it (block chords exactly as before, arpeggios bass first then rising within half the chord's length and ending together, the choice kept and read by another page, an arpeggio still starting stopped by the next chord), and the theory guide's figures pressed again with arpeggios (a scale's notes never ringing together, the cadences of the keys page's figure 3 lit chord by chord with their key); what each chord hands the on-screen Exquis (`docs/guide_exquis.js`: root, notes, voicing, the key's tonic, scale, note names and name) against the Python, the component and that script loaded in Node, the bottom-left pad placed on the tonic nearest the octave in use; the lights through the app (`/api/lights`, stand-ins for the app and the keyboard: the notes posted after each chord, in order, the fallback to Web MIDI) and `hearsight/exquis_lights.messages` against the page's own rule; the theory guide's keyless figures keeping the key on the pads (its own `sound`, cut from the page); the pad layouts guide's chord shape cards on the 12 home notes (each card's chord and the home note's major key, from its own functions cut from the page), its keys only from the home note, every chord shape drawn by its own `drawShape` cut to its own shape with the lit pads and the lines between them on the pads' grid, and one Home note menu; the electric piano as the default sound, a reader's choice kept; the panel's size rules (limits per placement, what is stored); the guides' top block (`docs/guide.css` against `hearsight/webui/pages.css`, the bar against `home.html`'s, the block the same in the three guides but for the current one, first in the body, the stylesheet and the stored theme in each head; in each guide one sticky bar right after it with the page's key and the Sound menu, its height kept in `--guide-bar-h`); `scripts/study_web.py`'s handler on a spare port: the guides' files, `guide.css` and the component's answer, the app's mark on the pages it serves, paths out of `docs/` and files off its list are refused, `/api/lights` with a stand-in output (what it is sent, the refusals). `--write-block` puts `moves.as_json()` into the page after a change of the catalogue. Needs Node (says so and passes without it) |
| `scripts/sketch_page_test.py` | The sketchpad's music logic (`docs/sketch.html`'s `sketchMusic`, which reads every rule from `theory.js`), run in Node on seeded made-up loops (the 12 tonics major and minor, every quality, slash chords, 2 to 14 chords of ½ to 2 bars) against the Python, about 7 s: the map's lattice and each chord's place on it, the moves between the chords (`triads.change_label`, `voices`, strong or weak), the names and numerals (`shapes.name`, `key_chord`), the shape, modes and reading, the three orders, what to try (`triads.P`, `L`, `R`, `modes.key_triads`, `loop_shape.reorderings`, `variations`), the same under its intention with the ladder (`variations.ladder`), the guide tones and tensions (`shapes`), the loops for another section (`modes`) and the blues forms, what waits on 12, 19 and 31 notes (`waiting.py`: the chords read on the chain, ring, home, piles, next chords), the line of text, the edits, the sketches kept (a storage that throws or holds something else included), and that the page keeps no theory, sound or keyboard of its own. Its presses (a tap plays one chord, the grid fixed, the chord sounding lit) are `guide_page_test.py`'s. Needs Node (says so and passes without it) |
| `scripts/sketch_songs.py` | What the sketchpad offers on real progressions: each section of the private songs' charts typed into its music logic (in Node), and What to try read at every chord inside it, in place of the chord and after it. Counts how often another song goes there, against the key's own chords and against every triad, and lists the songs' moves it does not offer; its report, with a link that opens each section in the sketchpad, goes to the private folder's `out/`. `--style rock`: Where songs go next with that style only; `--heard`: only the songs with a listening verdict; `--pop`: with the pop and rock steps. Needs Node and the private folder |
| `scripts/next_count.py` | Which chord songs go to next: counts the songs of the Rock Corpus and McGill Billboard (ChoCo, fetched into `data/` as `scripts/move_count.py` says), and for soul, neo soul and blues of Chordonomicon (CC BY-NC 4.0, each song's home guessed), that go from a chord, or two in a row, to each next one. `--write` makes `hearsight/next_data.py` and `docs/next_counts.js`; `--check` tests the guess; `C Am` prints what follows C Am. |
| `scripts/key_change_count.py` | How often songs change key, how far the home moves and which chord leads there, on the Rock Corpus and Billboard songs (ChoCo). No GPU, 2 s. |
| `scripts/chord_length_count.py` | How long songs hold a chord beside their usual chord length, on Billboard's charts (the lengths the sketchpad offers) |
| `scripts/theory_songs.py` | How much of what songs play next a few rules of theory explain (the key, the root's move, what settles, the shape), against counts, on the Rock Corpus and Billboard songs (ChoCo): `--misses` the changes the rules miss, `--memory` what the song's own loop explains, `--styles` rock against pop, `--try` what a new rule adds (the borrowed dominant, kept; the dominant home G to C, kept; the phrase order Em or Am, Dm or F, G, kept; the minor key's climb F to G, C to D, dropped), `--steps` how many single steps would pass as rules, `--orders` the phrase order against every other way to share out the key's chords, `--check` the method on made-up songs. No GPU, under 20 s. |
| `scripts/tree_page_test.py` | The harmony trees page's logic (`docs/tree.html`'s `treeMusic`, which reads every rule from `theory.js`), run in Node on its examples and seeded made-up progressions (the 12 tonics major and minor, every quality, slash chords, 2 to 12 chords of ½ to 4 bars, 3 or 4 beats a bar, the rhythm and pop steps on and off) against `hearsight/harmony_tree.py`, under a second: the strengths and the three cheapest trees, the line of text, where the tree, arcs and bands are drawn, the edits, and that the page keeps no theory, sound or keyboard of its own. Needs Node (says so and passes without it) |
| `scripts/tree_eval.py` | The harmony trees against the Jazz Harmony Treebank (a public dataset, CC BY-NC-SA, kept in the private folder: `--treebank`): the share of the experts' parts the cheapest tree also has, with the costs given, without the rhythm and with the rhythm alone (PLAN.md, Harmony trees) |
| `scripts/guides.py` | The guides alone, without the app (which serves them too, **Guides** in its menu): serves `docs/`, the instrument panel's five files (`hearsight/webui/instrument_panel.js`, `panel_host.js`, `exquis_view.js`, `exquis_pads.js`, `exquis_link.js`), the notes' player (`sound.js`), the music theory (`theory.js`, `util.js`) and the copies of Lit and smplr (`vendor/lit-core.min.js`, `vendor/smplr.min.js`) on 127.0.0.1 (port 8790, `--port`) and opens a guide in the browser (`--page start|moves|layouts|...`, the start page by default, `--no-browser`): a real address, which the music theory (an ES module), the Exquis lights (Web MIDI) and the browser's cache of the samples need. Standard library only; Ctrl+C stops it |
| `scripts/build_guides.mjs`, `npm run guides` | The guides' six pages as one standalone HTML file each, in `out/guides/` (`--out DIR`): Vite and vite-plugin-singlefile, one build per page; each linked stylesheet and classic script put inline in its place, `<html>` marked `data-guide-bundle`, `docs/guide_modules.js` bundled with what it imports (Lit: the pages' copy) and inlined; the samples of `out/guide_sounds/` copied to `sounds/` beside them. Opened from disk, they draw, play and show the on-screen Exquis |
| `scripts/site_check.py`, `npm run site` | The public site (`out/site/`, `build_guides.mjs --site`) checked before publishing: every local link and anchor resolves, nothing loaded from another host, no local path, `localhost` or private address, e-mail, private term or song name (what it could not check said), no file over 2 MB but the samples; the hosts named and linked listed (README, The public site) |
| `scripts/guide_sounds.py` | The guides' instrument sounds as small files (`sounds/<name>.js`: piano, electric piano, strings, the notes the pages play) for a guide published where it cannot fetch the soundfont's site itself, or a single-file guide (`npm run guides` copies them beside it) (published with `hearsight/webui/sound.js` beside it, as `guide_exquis.js` needs the panel's four files); opened from the repository, the page fetches the instrument from that site the first time it plays and the browser keeps it |
| `scripts/exquis_files_test.py` | The Exquis app's layout and scale files in `exquis/` against the code, under a second: each layout's steps a setting of `pads.py`, every pad's stored note, the README's span and note counts, the name inside each file, each scale's notes (`scales.SYMMETRIC`) and its strip on the tilted Tonnetz (proved in `spec/lean/MusicSpec/Symmetric.lean`) |
| `scripts/render_band.py`, `scripts/band_test.py` | Band mode on rendered full-band songs (mir_eval chord and beat scores) |
| `scripts/demo_songs.py` | Made-up songs to study (four of `render_band.py`'s, as `<private>/songs/demo_*/reference.mid`; `--clip`: the synthetic piano clip as a recording), for a checkout with no real songs |
| `scripts/band_notes_test.py` | Keys/bass notes on band mixes: piano model vs YourMT3+ filtered by instrument |
| `scripts/note_strategies.py` | Which live windows band mode keeps its notes from (lookahead, voting) vs known notes |
| `scripts/notes_compare.py` | Band mode's live notes vs YourMT3+ on the whole song, on a capture |
| `scripts/midi_eval.py` | Notes on a capture vs a MIDI of the song (the song's `reference.mid`), aligned automatically: YourMT3+ on the whole song, band mode live, keys mode live (`--no-live`: skip band mode's live run); `--rendered` and `--placed`: band mode's notes for the scorecard |
| `scripts/melody_eval.py` | A melody transcription (`melody_full.lab`: start, end, MIDI pitch, track, as SheetSage2 writes it) vs the rendered song's melody track (lead vocal, or `--ref lead`): note F1 by onset, with offsets, and with the octave ignored |
| `scripts/gp_to_midi.py` | A Guitar Pro tab, MuseScore score or Power Tab file (`--ptb`, through TuxGuitar) to the song's `reference.mid`, one track per instrument, repeats played out |
| `scripts/midi_analysis.py` | The analysis after transcription on perfect notes: each `reference.mid` fed as if live (and the study analysis on the whole song), scored on tempo, beats, bars, loop, chords and key against the MIDI's bars and the sheet's chord names |
| `scripts/chart_eval.py` | A mode on a real capture vs a chord chart: root/chord accuracy, lines per chord change; for band mode also the bar counter, the loop, how soon a new chord is on screen, and with `--notes` its extensions |
| `scripts/section_eval.py` | Chords on a capture vs reference sections (intro, verse, chorus... with chords in beats, the community sections of its `chords.json`), each found where it plays: band mode and keys mode |
| `scripts/score_eval.py` | Both modes on a capture vs its placed score (`aligned.mid`): root and chord per beat against the written chords or the score's notes (decided and on screen in real time), beats, tempo (found or given), lines per bar, keys-mode notes; `--rendered` on the reference MIDIs rendered to audio |
| `scripts/place_score.py`, `scripts/place_score_test.py` | The score placer (working name): a score and a recording to a cleaned MIDI placed on the recording, one subcommand per step (`convert`, `align`, `time`, `pins`, `check`, `listen`, `scan`, `verdict`, `heard`, `status`); its test runs it end to end on a made-up song |
| `scripts/timed_score.py` | A song's MIDI with its times taken from the recording: every note exactly once, pitches and velocities unchanged, tempo following the record (`timed.mid`), and the sections the two don't share (`timed.json`): sound against sound, no note model; the scorers read it for the songs whose `trust.json` says so; `--listen`: the recording left, `timed.mid` right on the study page's recorded instruments (`scripts/sampled_render.py`), to judge by ear (`--aligned`: `aligned.mid` instead); `--control`, `--control-notes`: known answers on rendered songs |
| `scripts/grid_check.py` | Does a placed score's beat grid sit on the recording's attacks? `--write` stores the offset and the verdict in `aligned.align.json` (run it after placing a score); `--rendered`: the control on exact beats |
| `scripts/key_eval.py` | The key, exact scale (natural / harmonic / melodic minor, modes) and tempo both modes show, on a capture or a rendered reference, vs the song's labels; a doubtful key is scored apart |
| `scripts/labels.py` | Each song's labels (key, exact scale, tempo, meter): suggested from its references, set by hand once checked by ear; `forms`: each minor song's form from its notes, what `key_eval.py` scores `form_*` against |
| `scripts/scorecard.py` | Runs the tests into the results store; shows scores per song and mode, compares runs with their statistics, each stage's status, coverage and why not, the changes tried |
| `scripts/outline_test.py` | Band mode's Exquis pads at chord changes on the rendered songs: outlined notes vs the chord lit, how long outlines last after notes end, chord delay on screen (`--early-frames` alone: notes only) |
| `scripts/ext_test.py` | Band mode's chord extensions from the notes (9ths, 11ths, 13ths) on the rendered songs: right, false, delay |
| `scripts/offchord_test.py` | The live page's "off the chord" widget in keys mode on a capture: notes listed per chord, share outside the scale and explained, notes counted against the wrong chord (live delay), events a minute, for several thresholds |
| `scripts/latency_bench.py` | Per-stage timing, note and chord delay |
| `scripts/e2e_test.py` | End-to-end delay: a test file played through the speakers while a mode listens live, until its notes and chords reach the page (audible) |
| `scripts/load_test.py` | Band mode's GPU load and note delay at real speed |
| `scripts/capture_test.py`, `scripts/live_eval.py` | Capture check; scoring a logged live run against a file's notes |

### iPhone tests

The three live models timed on an iPhone (results in PLAN.md, Phones). They need a Mac with Xcode, a free
Apple account in Xcode (its "personal team"), the phone on a cable with Developer Mode on, and the
models' files in the main checkout's `data/` (a worktree passes `--data`, `--root` or `TRANSCRIPTOR_DATA`):

```bash
uv run phone/ios/mac_bench.py --write-ref
uv run --project models/band --group coreml phone/ios/to_coreml.py --precision fp16 fp32
uv run --project models/band --group coreml phone/ios/to_coreml.py --only piano --precision mixed
phone/ios/Bench/run.sh <team id> --models piano,btc,beat
```

The first writes the inputs and the Mac's answers (`data/phone/ref/`) and times ONNX Runtime on the Mac.
The second converts the models to Core ML packages (`data/phone/coreml/`; `--pieces`: Beat This! in pieces).
The third builds the app, installs it, runs it and copies its report to `out/ios/phone/`. It needs
ONNX Runtime's iOS package unzipped in `data/phone/ort-ios/` (from download.onnxruntime.ai,
`pod-archive-onnxruntime-c-1.30.0.zip`). The first launch asks to trust the account on the phone
(Settings, General, VPN & Device Management). The app's arguments are in `phone/ios/Bench/Bench/main.mm`.
`phone/ios/serve.py` serves the browser bench (`phone/ios/web`) to the phone over the Wi-Fi.

### Test songs

Real recordings are the final check. Each test song has a folder, `<private>/songs/<song>/`
(`hearsight/songs.py`):

| File | What |
|---|---|
| `capture.wav`, `capture.json` | The recording: `live_piano.py --log <private>/songs/<song>/capture.json` while it plays |
| `capture_full.wav` | The same recording at full quality (48 kHz stereo) |
| `sheets/` | Scores and tabs you own: PDFs, Guitar Pro or MuseScore files |
| `reference.mid` | The song's notes, one track per instrument |
| `score.musicxml` | The score, when there is one (chord symbols, bars) |
| `chords.json` | The song's chords, one entry per source (a chart in bars, sections in beats with their keys, a chord sheet's order, typed notes), each with its origin and whether it is validated, and the song's form when known (`hearsight/chordfile.py`); `"placed"`: those chords laid on the sheet's bars section by section, with hand `edits` (`place_chords.py my_song --listen` checks them against the sheet's notes and writes `<private>/out/listen/<song>_chords.mp3`: the recording left, the chords right) |
| `aligned.mid` | `reference.mid` placed on the capture (`align_score.py`; `--refine` on the notes the capture heard, for solo piano; `--linear` one straight line for a record at a steady tempo; `aligned.align.json` keeps the time map, the bar lines on the recording, and `unreliable` with the reason when the notes don't confirm it; `results.placement_problem` also rejects a map that squeezed the score) |
| `timed.mid`, `hints.json` | `reference.mid` with its times taken from the recording (`timed_score.py`); `hints.json`: sections heard in another order than the score's, or stretches to place at one tempo (`"straight"`); `"leads"`: a part the record plays ahead of or behind the drums all through, moved by a measured amount; `"pins"`: chords placed by ear, set last; `"drop"`: a track the record doesn't play (a part written an octave off for reading, a part heard absent), left out; `"drums"`: a record played to a click, the score's beats put on its drum line (first beat, seconds a beat); `"form"`: the bars in the order the record plays them, a loop played past the score's ending copied; `"written"`: a track whose strokes are too close for the note search (grace notes, a fast run), kept as the score spaces them |
| `trust.json` | What the real scores read, from listening: `"placement": "timed"` once `timed.mid` has been heard right (else `aligned.mid`), and `"exclude"`: recording spans not scored, each with why (the score lacks the music there, or its notes were heard off) |
| `labels.json` | The answers the key, scale, tempo and meter are scored against (`scripts/labels.py`; `sure` unless the key is in doubt, `also` for the other readings of an ambiguous song, `key_changes` for a song that keeps moving key, `checked` once checked by ear) |

If the next track started before Ctrl+C, `uv run scripts/trim_capture.py my_song` cuts the
capture in the silence between the two (all three files; the originals are kept). Add
`--spill 65` when about 65 s of the next track were recorded, `--dry-run` to only see the cut.

The test scripts take the song's name: `chart_eval.py my_song`, `midi_eval.py my_song`,
`notes_compare.py my_song`. A Guitar Pro tab or a MuseScore score in `sheets/` becomes the
reference with `uv run scripts/gp_to_midi.py my_song` (.gp5/.gp4/.gp3 read directly; .gp, .mscz
and MusicXML through MuseScore Studio's command line; .ptb through TuxGuitar, `--ptb`). Tabs are often written at another tempo,
so give `midi_eval.py` a wider tempo range (`--scale 0.88 0.94` for an 80 bpm tab of an 88 bpm
record). `midi_eval.py` needs YourMT3+'s whole-song notes first:
`cd models/yourmt3; uv run run.py ../../out/ymt3_whole/my_song <private>/songs/my_song/capture.wav --mode whole`.
Its keys-mode column reads the notes keys mode finds on the file as live:
`uv run scripts/live_piano.py --file <private>/songs/my_song/capture.wav --log <private>/out/keys_notes/my_song.json`.

## Data and licences

Nothing in `data/`, `out/` or the private folder (`HEARSIGHT_PRIVATE`, default `data/`) is part of the repository.
- **Datasets:** MAESTRO and SMD are CC BY-NC-SA, and BabySlakh is from Zenodo. Each script that
  downloads one says from where.
- **Counts in the repository:** `hearsight/next_data.py` and `docs/next_counts.js` hold counts of which chord follows
  which. Those for soul, neo soul and blues come from Chordonomicon (S. Kantarelis et al., arXiv 2410.22046, 2024),
  CC BY-NC 4.0: these two files are not for commercial use, whatever the licence of the code. The others come from the
  Rock Corpus (T. de Clercq and D. Temperley, CC BY 4.0) and McGill Billboard (J. A. Burgoyne, J. Wild and I. Fujinaga, CC0),
  read through ChoCo (CC BY 4.0). No chart is in them.
- **Models:** the piano transcription model (ByteDance), BTC (MIT) and Beat This! (MIT) are
  third-party, with their own licences. MuScriptor's weights are non-commercial (CC BY-NC).
- **Your captures and sheets:** recordings, sheets and MIDI files stay local, in `<private>/songs/`.
