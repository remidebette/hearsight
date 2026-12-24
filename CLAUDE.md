# CLAUDE.md

Guidance for Claude Code sessions in this repository. Start with README.md (setup, use, layout);
PLAN.md has the status, the design, every measurement so far, and the roadmap (its index says which
section belongs to which tool: read your tool's section, not the whole file).

## What Hearsight is for

Tools to learn music composition. Every change should serve one of these:

- **Learning to compose**, not only analysing: a tool that explains a song should also help write one
  (a loop, a progression, its variations), and say what to try on the keyboard.
- **Grounded in listening.** Theory is checked against music people made, and a claim about how
  something sounds is checked by ear with the user. Sessions can't listen: when a change needs ears,
  say exactly what to play and what to listen for, and leave it marked as not yet heard.
- **Show before telling.** Prefer an interactive, playable figure (Tonnetz, hexagonal pads, piano,
  guitar as a reference) to a paragraph.
- **The key explains, the Tonnetz anchors.** A page gives its reasons with the key first: home, the key's notes, the
  degrees, how the root moves. The Tonnetz is the picture that makes a pattern easy to remember. Neo-Riemannian theory
  (P, L, R) builds the grid and stays in the theory pages: do not lead an explanation or a suggestion with it.
- **The degree beside the name.** A chord or a note shown as part of a pattern or a reason carries its degree: G (V) to C (I),
  B (7) to C (1). The patterns that repeat are in degrees, whatever the key; a name alone, or a numeral alone, is half of it.
- **One rule for names.** A note or a chord is written by its degree in the key, never by hand and never by where it goes: a
  note of the scale on the letter of its degree, a note outside it on its degree above the tonic, ♭ but for ♯4; a chord's root
  on the letter of its numeral (D♭7, ♭II7; F♯7, ♯IV7, in C), a diminished chord outside the scale being the degree below raised
  (C♯°, ♯i°, not D♭°), its other notes on the letters up from its root (E G♯ B D for E7). In the code: `scales.spell`,
  `theory.chord_degree`, `shapes.names_in` or `moves.spelled`; on a page `Theory.nameIn` and `Theory.namesIn`, or
  `Theory.chordNames`, not `names[root]` with a quality after it; the notes in a sentence about a chord from `Theory.toneNames`
  or `Theory.triadNames` (from C to E, G up to G♯), not `names[note]`. What of it is proved: `docs/proofs.html`.
- **Cite the work built on** (books, papers, with pages), in the code where the rule lives and in the
  guide that shows it.
- **Lean for the foundations** (the section on theory code below), and room for other clock sizes.
- **Fixed grids.** Tonnetz and pad figures keep their grid fixed when a chord is picked (a tap, "go"): only the
  highlight and colours move, so the geometry of the moves can be seen. The grid may follow the key; re-centring
  only by an explicit control. On a Tonnetz that sounds what it shows (`T.padNote("tonnetz", ...)`, unwrapped), where
  a chord is drawn is its pitch: a chord's root is in the octave from the IV under home to the III above it (F3 to E4
  in C: G and B♭ under C, not the higher ones, nor an octave lower), so in one place whatever the loop, with room for a left hand on the
  lower octave, even when a flip is then drawn apart from its neighbour. One copy of the rule, for every page: `Theory.outOfOctave`; never
  "the copy nearest the chord before", which drifts by octaves.
- **The Exquis is optional hardware**: every page works without it; with it, the pads show the same.
- **State of the art as it comes**: new models or papers are measured against the current ones
  before they are adopted.

## How work is done here

- **Measure before and after.** Every change to the engine, chords, beats or models gets checked
  against known answers with the existing scripts, and the numbers go in PLAN.md (tables with the
  setting, accuracy and delay). Don't report a gain that wasn't measured.
  - Record runs in the results store (`--record LABEL` on the test scripts, or
    `scripts/scorecard.py run --label ...` for the whole battery) and add each change tried, kept
    or dropped, to `<private>/results/experiments.jsonl` with its before and after
    (`scripts/scorecard.py history` lists them).
  - Real songs: `scripts/score_eval.py` (placed score), `chart_eval.py`, `section_eval.py`,
    `key_eval.py` (labels: `scripts/labels.py`); synthetic: `score_eval.py --rendered`,
    `key_eval.py --rendered`, `midi_eval.py --rendered` (band mode's notes)
  - Judging a change: record under `try-...`, then `scripts/scorecard.py compare baseline-... try-...`:
    a gain counts when the verdict says "better". Only `baseline-...` and `current` runs are official;
    `--holdout` reads the songs set aside, for milestones only. `scorecard.py diff A B` lists the exact
    differences between two runs (no statistics); a change to a scorer shows in
    `scripts/scorer_snapshot.py --check` (part of the quick checks) and is accepted on purpose.
  - Notes: `scripts/window_test.py`
  - Keys-mode chords: `scripts/chord_test.py`
  - Scale shown with the key: `scripts/scale_test.py`
  - Loop shape: `scripts/loop_shape_test.py`
  - Band mode: `scripts/band_test.py`
  - Delay: `scripts/latency_bench.py`
  - Model comparison: `scripts/compare_models.py score`
- **Real recordings are the final check.** Rendered test material is cleaner than real productions
  (keys mode scored 84% on rendered band songs and much worse on real ones).
  Each real song has a folder `<private>/songs/<song>/`, in the private folder (`HEARSIGHT_PRIVATE`, default
  `data/`: `hearsight/paths.py`, README), with its capture from `live_piano.py --log`, sheets,
  reference MIDI, chord chart (`hearsight/songs.py`). They are private local test cases: analyse
  captures with `--file`, never re-play them, never commit or quote the sheets. Real-song results
  go in the local notes (`<private>/notes/`), not in PLAN.md.
- **Live means no future audio.** Live simulations feed audio in 20 ms blocks and may only use what
  has been received; any model that looks ahead (CQT kernels, bidirectional layers) must be run on the
  received window only.
- The user is learning music on an Exquis keyboard. Explain results in musical terms (chords, loop,
  key) as well as numbers.

## Environments (uv, one per model family; dependencies conflict)

| Project | Path | Run from the repo root |
|---|---|---|
| Keys mode, tests, rendering | `.` | `uv run scripts/...` |
| Band mode (BTC + Beat This!) | `models/band` | `uv run --project models/band models/band/live.py` |
| Band mode in WSL (all its models; capture on Windows) | WSL `~/bandwork/venv`, `~/ss2work/venv` | `uv run --project models/band models/band/live.py --wsl` (setup: `models/band/setup_wsl.sh`) |
| Basic Pitch (ONNX, TensorFlow excluded) | `models/basicpitch` | `cd models/basicpitch; uv run run.py ...` |
| YourMT3+ (numpy 1.26, transformers 4.45) | `models/yourmt3` | `cd models/yourmt3; uv run run.py ...` |
| MT3 (JAX/T5X) | WSL `~/mt3work/venv` | `wsl -d Ubuntu-24.04 -- bash -c "cd /mnt/c/.../models/mt3 && ~/mt3work/venv/bin/python run.py ..."` |

- The warning "`VIRTUAL_ENV=...` does not match the project environment" when calling a sub-project
  from the root is harmless.
- PyTorch comes from the `pytorch-cu128` index (declared in each pyproject). Add packages with
  `uv add` inside the right project.
- Third-party code is ignored by git and fetched by the README setup: `models/band/btc` (BTC repo,
  2019) and `models/yourmt3/space`. Don't edit it; work around it in our runners (`run.py` restores
  NumPy aliases and loads the YAML config itself).

## Platform pitfalls (Windows 11, PowerShell)

- Use `Select-Object -First/-Last` on long outputs, but **not on a running live tool**: it stops the
  pipeline and kills the process early. Redirect to a file instead (`*> out\x.txt`).
- Scripts print ♭ ♯ ▶: they call `sys.stdout.reconfigure(encoding="utf-8")`. Keep it in new scripts.
- `git commit -m $msg` with a here-string variable; piping a here-string to `git commit -F -` fails.
- WSL paths: `/mnt/c/Users/<you>/...`. Strip CRLF before running shell scripts in WSL (`*.sh` is
  committed with LF via `.gitattributes`).
- The live tools capture the default output device (a Focusrite) by WASAPI loopback. Everything the
  PC plays is mixed in. `--play` self-tests are **audible**; prefer `--file` for checks.
- GPU timings are only meaningful when nothing else runs on the GPU: run benchmarks one after
  another, never in parallel.

## Code conventions

- Match the surrounding style: module docstrings that explain the method and its limits, short
  comments on the non-obvious, no dead code. Shared logic lives in `hearsight/`; `scripts/` are
  entry points and tests.
- Each script has a usage block in its docstring. Outputs go to `out/` (ignored), inputs and
  checkpoints to `data/` (ignored), the real songs and what names or scores them to the private folder,
  read through `hearsight/paths.py` (or `hearsight/songs.py`), never as a path under `data/`. What a tool
  makes from the real songs goes to `paths.OUT` (the private folder's `out/`), never `ROOT / "out"`.
- A correction that makes up for one model's behaviour, rather than a fact about music, is written
  as a **Model habit**: in `<model>_habits.py` when it stands alone (`models/band/ymt3_habits.py`),
  or marked "Model habit (name):" where it lives, and listed in PLAN.md (section E, Model habits).
  Models get replaced: a new one is measured without them, and keeps only those it needs.
- Keep PLAN.md current (results tables, the roadmap) and README.md when usage changes.
- **Guide scripts and state.** A new `docs/*.js` file goes in the `GUIDE` list of `scripts/study_web.py`, or the app
  serves a 404 (the guide check's `served` part catches it). A link into a page (`sketch.html?loop=...`) is built from
  `Theory`'s letter names and English `major`/`minor`, never from translated labels or Do Ré Mi. A page that keeps
  work in `localStorage` is tried after a reload and after arriving by a link: a link never overwrites saved work,
  and what it opens stays in memory until the user edits it.

## Theory code and the Lean spec

The music maths (notes, distances, chord moves, loop shapes) is stated and proved in `spec/lean/`
and explained in the guides, tabs of one journey (`docs/start.html`, `notes.html`, `chords.html`, `loops.html`, `keys.html`,
`moves.html`, `change.html`, `shapes.html`, `otherkeys.html`, `blues.html`, `jazz.html`, `chains.html`, `proofs.html`, with the sketchpad `sketch.html`
and the Tonnetz game `tonnetz.html` as tabs of their own; their order, top block and old
addresses in `docs/guide_site.js`, checked by `scripts/guide_site.test.mjs`, with the glossary that gives each notion its
home tab and the chips that name one early, `<a class="term" data-term="mode">`; shared code `docs/theory_pages.js`); what is proved, tested or neither, and the mathematics behind it,
is on its own page, `docs/proofs.html`. The Python in `hearsight/` must stay a copy of it that can be
checked, and both must stay ready for a clock of another size (the user may extend to 24 notes to
the octave, quarter tones).

- **Spec and code change together.** A new rule or table of the music maths gets its definition in
  `spec/lean/` and a table compared by `scripts/spec_test.py`, in the same change as the Python.
  A rule that only exists in Python is listed as such in `docs/proofs.html` ("Proved, tested, or neither").
  What the spec states is pinned in `spec/lean/statements.tsv` (every theorem's statement, every
  definition): `spec_test.py` fails when it differs, and on a `sorry` or a `native_decide`. A
  statement or definition changed on purpose is taken with `spec_test.py --accept`, in the same
  commit, and the change of that file is said in the commit message.
  The browser has one copy of the music theory, `hearsight/webui/theory.js` (with `util.js`), run
  by the live page, its on-screen Exquis and the guides (loaded by `docs/guide_theory.js`):
  its tables are written from the Python (`scripts/theory_js_test.py --write`), its functions are
  ports of the Python's, and `scripts/theory_js_test.py` compares both with the Python and the
  spec's tables. When `loop_shape.py`, the numerals, the modes, the pads or the spelling change,
  run `--write`, and port a changed function; the test fails until it agrees. A page keeps no copy
  of its own: a new rule a page needs goes into `theory.js`, with its Python or a line in that list
  of `docs/proofs.html`.
  The theory guide's JSON blocks `loop-rule` (in `loops.html`, its `best_layouts` in `change.html`) hold counts and
  sample loops only (checked by `scripts/theory_props_test.py`).
- **Notes and distances stay apart.** Use `PitchClass`, `Interval`, `up(note, distance)` and
  `between(low, high)` from `hearsight/pitch.py`; never add two notes. `uv run scripts/types_test.py` (ty and ruff, as strict
  as mypy's strict mode was) must stay clean on the modules listed in `pyproject.toml`.
- **No new bare 12.** In theory code, wrap with `up` and `between`, not with `% 12`. A fact that
  depends on there being 12 notes (the strong root moves, the chord and scale tables, the pads'
  steps, note names) says so where it is defined; a fact that does not is written without the 12
  and, in the spec, stated for every clock size in `MusicSpec/Clock.lean`.
- **Mathlib's names, not Mathlib.** The spec uses core Lean only. Where Mathlib has the structure,
  follow its names and shapes (`ZMod n`, `AddTorsor`, `DihedralGroup`, `Cycle`: the list in
  `spec/lean/README.md`) so a later move to it is mechanical. Adding Mathlib is a download of
  several GB: ask first, and put that work in a second, optional Lean project.
- **Checks before and after** a change to theory code: `scripts/quick_check.py` (about 30 s, no
  GPU) runs 15 checks: `scripts/types_test.py`, `scripts/theory_props_test.py`, `scripts/spec_test.py`,
  `scripts/theory_libs_test.py`, the loop shape and scale tests and `scripts/theory_snapshot.py
  --check` (behaviour unchanged, or each difference explained, then `--accept`: the digests file
  changes in the same commit as the behaviour), `scripts/theory_js_test.py` (the browser's music theory,
  `theory.js`, in Node against the Python and the spec), `scripts/page_test.py` (the page's own JavaScript in Node,
  `index.html`, `exquis_pads.js` and the panel's host and link: numerals, pads, chord triangles, the Exquis lights, the pop-out), `scripts/exquis_files_test.py` (the files in
  `exquis/`), `scripts/guide_page_test.py` (the chord moves guide's own JavaScript in Node against
  `hearsight/moves.py`), `scripts/sketch_page_test.py` (the sketchpad's music logic, `docs/sketch.html`, in Node
  against the Python), `scripts/tree_page_test.py` (the harmony trees page's logic, `docs/tree.html`, in Node against
  `hearsight/harmony_tree.py`), `scripts/npm_test.py` (TypeScript over the browser files and the Vitest tests, among them
  the order of notions along the guides, `scripts/term_order.test.mjs`: a ratchet against `scripts/term_order_baseline.json`,
  lowered with `node scripts/term_order.mjs --accept` once a page uses fewer notions before their tab,
  `theory.js` against tonal and the elements `<exquis-view>` and `<instrument-panel>` in happy-dom; needs `npm ci` once) and `scripts/scorer_snapshot.py --check` (the scorers on made-up
  inputs). Then the test
  scripts above.
- **A new function of the theory, rhythm or analysis code gets cases in the snapshot**
  (`scripts/theory_snapshot.py`), on made-up inputs, in the same change. `scripts/mutation_test.py`
  plants a list of small mistakes in that code and says which checks notice each: add a mistake for a
  new rule, and a test when one goes unnoticed. Day to day, run only the mistakes a change adds or
  touches (`--only N ...`); the whole list (1235 mistakes; 1164 took about 1 h 55 on 8 copies, no GPU) only at
  milestones or when the user asks (PLAN.md, the split section: making it faster is planned).

## Content rules

- The repository may become public. A song or an artist may be named (a guide's example, a reference), as long as no
  full proprietary material goes with it: no recording, sheet, chart or lyrics (the owner's rule).
  Results on the private test songs, and the sites their scores and tabs come from, still stay out of committed code,
  docs and commit messages. Public datasets (MAESTRO, SMD, BabySlakh) and our own
  rendered songs are fine.
- The git hooks check this on every commit and push (`.githooks/`, `git config core.hooksPath
  .githooks` once per clone): `scripts/commit_guard.py` on the staged changes and the message, the
  quick checks the pushed changes concern before a push (`quick_check.py --push`; all of them for a push to main,
  `HEARSIGHT_ALL_CHECKS=1` for all on a branch; a check whose files are as when it last passed is not run again,
  `--fresh` runs it). Run all of them before a milestone or a merge. Run `commit_guard.py --range main..BRANCH` before merging a branch.
  Never skip them with `--no-verify` without the user's go-ahead. The terms it looks for live in
  the private folder (`<private>/private_terms.txt`), never in the repository.

- **Other languages.** Every page and script string shown on the site is translated in `docs/i18n/<lang>/` (method in
  `scripts/i18n.mjs`; new pieces: `node scripts/i18n.mjs update fr`, fill them, then `check fr` and `terms fr`). Follow
  that language's own rules, `docs/i18n/<lang>/README.md` (in French: *tu* in prose, the infinitive on buttons, menus
  and level titles, French typography, note names as letters) and its words for each notion, `docs/i18n/terms.tsv`.
  A script's string is the literal first argument of `t(...)`, or it is not found. Only the translated lines (`fr:`) are edited, never the `en:`/`js:` lines
  (they are the page's own words: changed, the translation no longer reaches the page). To confirm, run `update fr`
  again: `git diff docs/i18n` then shows only the `fr:` lines filled (`check fr` and `missing fr` do not see it).
- No reproduction of copyrighted material: no song lyrics, no published scores or chord charts. For
  reference charts, the user types their own from a source they own (planned: bars + chords file
  and an aligner).
- Datasets with licences (MAESTRO and SMD are CC BY-NC-SA) stay in `data/`, never committed.
- Downloads of new models or datasets: ask the user first, with source and size.
