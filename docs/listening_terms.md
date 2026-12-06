# Words for what is wrong in a listening file

A listening file (`uv run scripts/timed_score.py --listen my_song`, written to `<private>/out/listen/my_song.mp3`) plays the
recording in the left ear and the song's placed score (`timed.mid`) in the right ear. Each problem heard in it has
a name here, so a report can be short. Each entry gives what it sounds like, its usual cause, and the fix that
worked before. Most fixes go in `<private>/songs/<song>/hints.json` (`<private>`: the private folder, `HEARSIGHT_PRIVATE`,
default `data/`). Its keys are listed at the end, and
`scripts/timed_score.py`'s docstring describes them in full.

**Reporting a problem:** give the term, the time in the recording (m:ss), and the part if you know it. For example:
"scrambled run, my_song, 2:33, the synth solo" or "seam bump at 0:38".

**Fixing a problem:**
1. Back up every file you change to `old/<file>.before_<date>.*`.
2. Re-place the song (`uv run scripts/timed_score.py my_song`).
3. Re-score under a `try-...` label.
4. Add the change to `<private>/results/experiments.jsonl`.
5. Send a short clip of the span for the user to hear.

A clip of only some parts must go through `timed_score.listen`: the sampled renderer leaves the drums out.

**The scan finds some of these before anyone listens.** `scripts/listen_scan.py` runs after each placement and lists
suspects in `<private>/out/listen_scan/latest.md`, with `--record LABEL` adding them to `<private>/results/suspects.jsonl`. It
looks for scrambled runs, snapped notes, seam bumps, catch-ups, part lag, drift, early and late starts, short and
long endings, missing sections (the gaps the placement reports), detuned records, octave slips (parts above the
bass only), phantom parts (weak) and entry slips.
- A suspect is a span to hear first, not a verdict. Each verdict, heard or found by ear, goes in
  `<private>/results/verdicts.jsonl` with `listen_scan.py verdict`, false alarms included: they tell the detectors'
  limits.
- `--control` plants known mistakes and counts how many the scan finds.
- The other terms (grid slip, missing part, different figure, wrong sound) still need an ear.

## The whole song's timing

**Early start / late start**
- *Heard:* the MIDI sounds before the record has started, or it comes in seconds after the record does.
- *Cause:* silence at the start of the capture, or an intro the score doesn't have, or one the record doesn't have.
- *Fix:* the map now starts where the sound starts. If an intro still misses, place it with a `"segments"` stretch,
  or pin its first chord (`"pins"`).

**Drift** (the MIDI "wanders")
- *Heard:* the MIDI slowly falls behind or gets ahead of the record, then catches up.
- *Cause:* the path through the score follows the record's tempo loosely.
- *Fix:* for a record played to a click, put the score on the drum line (`"drums"`: the first beat and the
  seconds per beat, measured with Beat This!). Otherwise give the passage a `"straight"` or `"pinned"` segment.

**Catch-up** (the MIDI accelerates or slows down)
- *Heard:* the MIDI hurries or drags for a few bars to get back in time.
- *Cause:* the path skipped or squeezed bars at a junction, often where the score is missing bars.
- *Fix:* `"segments"` with measured ends across the junction. If the record plays bars the score lacks, see
  *missing section*.

**Seam bump** (also "hiccup", "blurp")
- *Heard:* a short stumble of a beat or two, after which everything is fine again.
- *Cause:* two placed stretches meet, or the path runs a few beats fast and then slow.
- *Fix:* a pin over the span, onto the record's span at the tempo of the bars around it:
  `"pins": [[score from, to, record from, to, why]]`.

**Section swap**
- *Heard:* the MIDI plays the chorus where the record plays a verse, or plays parts in the wrong order.
- *Cause:* the record plays the sections in another order than the score, or two sections sound alike and the
  path took the wrong repeat.
- *Fix:* `"segments"` in the record's order, checked with chroma. For a record played to a click, use `"form"`
  with the bars in the order the record plays them.

**Missing section** (the MIDI is silent, or plays the next part too early)
- *Heard:* the record plays a bridge, a breakdown or loops that the MIDI doesn't play.
- *Cause:* the score lacks those bars. `timed.json` lists them as `"gaps"`. Often the record plays a block of
  bars once more than the score (a third time through a two-times loop): the placement then stretches bars over
  the extra block (a *catch-up* or *seam bump*), and a pin at the tempo around leaves it silent.
- *Fix:* if the record repeats bars the score has, play them again: `"repeats"` (score span, record span), or
  `"form"` on the drum line. Otherwise leave the span out of the scores in `trust.json`.

**Short ending / long ending**
- *Heard:* the MIDI stops while the record keeps looping, the MIDI plays on after the record has faded, or the
  last bars slow down too much.
- *Cause:* the score's written ending doesn't match the record's, or the last stretch stops short and the notes
  after it are pushed past the end.
- *Fix:* loops: `"form"`. A slow ending: pinned `"segments"` for the last bars. A fade: leave the end out in
  `trust.json`.

## One part against the others

**Part lag / part push**
- *Heard:* the whole song through, one part (often the keys) sits steadily behind or ahead of the drums.
- *Cause:* players push or lay back on the beat, and the note search can't measure that in a dense mix.
- *Fix:* `"leads"`, which gives the part a constant shift, measured on that part's own pitches. A lead can also
  cover only a span.

**Grid slip**
- *Heard:* a part plays the right pattern, but a whole 16th or 8th off, in some sections only.
- *Cause:* the score writes the pattern on another subdivision than the record plays it. The measured "best
  shift" repeats every 8th, so it can't tell which shift is right.
- *Fix:* a lead over that span, with the direction decided by ear. Check the part's own pitch onsets (CQT at its
  pitches), not the attack fit: the hi-hats dominate that measure, so a whole 16th off can score as well as on time.

**Wobbly ostinato**
- *Heard:* a riff that repeats unchanged on the record jumps around a little in the MIDI.
- *Cause:* each note was placed on its own, and weak attacks pulled some of them off.
- *Fix:* automatic. A part that keeps to a motif moves each place in the loop by the median of its repeats
  (`keep_motif`). If it still wobbles, check that the part repeats often enough to count as a motif.

**Swing**
- *Heard:* the record swings (off-beats late) and the MIDI plays them straight.
- *Cause:* the score writes the rhythm straight.
- *Fix:* drums settle by their place in the loop (automatic). For other parts, leave the notes as they are: the
  note scores' 80 ms tolerance absorbs the swing.

## Single notes and runs

**Entry slip**
- *Heard:* the first chord or hit after silence comes slightly early or late; the rest is fine.
- *Cause:* nothing before it gives the timing, and onset detection reads about 40 ms late.
- *Fix:* a pin onto the record's attack, measured with the attack fit (not with librosa's onsets).

**Snapped note**
- *Heard:* one stroke lands a hair early or late, on the attack next to it.
- *Cause:* the note search took the neighbouring attack (within NEAR, 0.12 s).
- *Fix:* a pin back onto the map's place, for that track only (the pin's 6th field names it).

**Scrambled run**
- *Heard:* the notes of a fast solo, arpeggio or grace-note figure pile up on top of each other or come out of
  order. This is what makes a solo sound "flimsy".
- *Cause:* the note search moves each note to the nearest attack, and several notes of the run pick the same
  drum or hi-hat hit.
- *Check:* count the part's notes that sit within 30 ms of the note before them, against the score's smallest gap.
- *Fix:* `"written": [[track name, why]]`. The part follows the song's map but keeps the score's own spacing.
  This leaves keys mode's note score a little lower: the search had pulled notes onto attacks keys mode also hears.

**Rolled chord**
- *Heard:* the record spreads a chord out over half a second, and the MIDI strikes it at once (or the reverse).
- *Fix:* a pin of the chord's span onto the record's spread.

**Held over**
- *Heard:* a chord the MIDI keeps holding while the record moves on to the next chords.
- *Cause:* a pinned note kept the end the map gave it, past a span the record plays and the score doesn't.
- *Fix:* automatic now: a pinned note lasts no longer than written, at the pin's pace.

## What is played

**Octave slip**
- *Heard:* the right notes, an octave too high or too low.
- *Check:* `octave_test` (how far the chord's notes stand above their neighbours, at each octave shift) on the mix
  and on the stems.
- *Fix:* move the track in `reference.mid`, after a backup. When the score keeps a reading copy of a part an
  octave off, drop the copy instead.

**Phantom part**
- *Heard:* the MIDI plays a part the record doesn't have (a doubled copy, a choir that never comes).
- *Fix:* `"drop": [[track name, why]]`, which removes the part before placing; with a score span
  (`[track, why, score from, score to]`) only the notes struck in it (a solo's last bars the record doesn't play).

**Missing part**
- *Heard:* the record plays a part the score doesn't have.
- *Fix:* add a track to `reference.mid` from what the user describes (bars, beats, chords; e.g. the piano's chords
  on beats 2 and 4 in the verses), kept as written. Ask the user for entry times before building it. Until a track
  is added, leave it out of the note scores with `trust.json` `"missing_parts"`: `[from s, to s, low pitch, high
  pitch, why]` (the models' notes there that no score note explains aren't counted as extra).

**Different figure**
- *Heard:* at that moment the score plays other notes than the record (stabs where the record plays an arpeggio).
- *Cause:* the score's own version of the passage. Timing can't fix it.
- *Fix:* leave the span out of the note scores in `trust.json`. A pin can line the two up roughly. Never write
  what a model heard into the reference: the reference would then be scoring itself.

**Wrong sound**
- *Heard:* a part plays on the wrong instrument (a guitar as piano, a synth bass as piano).
- *Fix:* listening only: `--track-program "Track=N"` or `--program N` for one file; `"sounds"` in hints.json keeps
  the song's choice (`{"Track": {"program": N, "db": -6, "why": ...}}`: a sound, or a part heard too loud). If the track is misnamed in the score
  (a part keys mode is scored on), rename the track and set its program in `reference.mid`, and note it in
  `trust.json`.

**Clipped notes**
- *Heard:* long notes stop short.
- *Cause:* the listening renderer, not the placement.
- *Fix:* `--ring SECONDS`. The renderer also loops a sample's second half for held notes.

**Detuned record**
- *Heard:* everything sounds slightly sour against the record, all the way through.
- *Cause:* the record is tuned between semitones (librosa's `estimate_tuning` reads ±0.3 to 0.5 semitone).
- *Fix:* a `"tuning"` entry in the song's labels. Keep the key the song is heard in. Move the score files only
  when the sheet is in the other key.

## hints.json keys

| Key | Shape | For |
|---|---|---|
| `segments` | `[[rec from, rec to, score from, score to, "pinned" or "straight"]]` | section swap, drift, catch-up, endings; replaces the path |
| `pins` | `[[score from, to, rec from, to, why(, track)]]` | seam bump, entry slip, snapped note, rolled chord; applied last |
| `leads` | `[[track, seconds, why(, rec from, rec to)]]`, negative = earlier | part lag, grid slip |
| `written` | `[[track, why]]` | scrambled run |
| `repeats` | `[[score from, to, rec from, to, why(, track)]]` | missing section where the record plays bars again |
| `drop` | `[[track, why(, score from, to)]]` | phantom part, reading copies, notes the record doesn't play |
| `drums` | `[first beat s, s per beat, why]` | drift on a record played to a click |
| `sounds` | `{track: {"program": N, "db": gain, "why": ...}}` | wrong sound, a part too loud: listening only |
| `form` | `[[from bar, to bar], ...]` | section swap, loops past the written ending |
