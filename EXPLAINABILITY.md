# Explainability plan: what makes music sound the way it does, and what the models listen to

Two questions from learning (asked):
1. **Modes**: what makes a song sound Dorian, Phrygian, Mixolydian, Lydian rather than plain major or minor?
2. **Chord roles**: how a chord is typically used in a key, e.g. where a iii chord goes in a major song: what comes
   before and after it, where in the bar and the phrase, in which sections.

And a third from the models: what SheetSage2 (and BTC) rely on when they name a chord or a key, to explain their
mistakes and to show the learner *why* a chord got its name.

Three kinds of evidence, each checking the others. A model's insides say what that model relies on, which isn't
necessarily what a listener hears; counting labelled songs says what songs do; changing one note and listening says
what makes the difference to the ear.

## A. Counting labelled songs (no GPU; first)

Sources (local, labels only, never committed; `data/chord_labels/README.md`):
- McGill Billboard, 890 song folders: tonic, metre, sections (intro, verse, chorus, bridge), chords per bar.
- Isophonics, 225 files, with key files; MARL, 295 chord files (RWC-Pop, uspop2002).
- Our studied songs (`<private>/songs/`, the private folder): placed charts, reference MIDI with the melody; results stay in the local notes.
  The sets overlap and Billboard repeats songs: duplicates removed by title before counting.

Method:
- Every chord as a Roman numeral against the song's tonic (`hearsight/theory.py`), its quality kept (iii, III, iii7).
  Major or minor context from the chords (Billboard gives the tonic, not the mode), sections where the key changes
  set apart.
- For each numeral: how often (share of songs, share of bars), what precedes and follows it (pairs and threes), the
  bass motion into and out of it, where it falls (bar 1 of a phrase, the bar before a cadence, the last bar),
  which sections, how long it lasts, and whether it replaces a more usual chord in a repeat of the same phrase
  (iii where the first time had I or V says what it stands in for).
- For modes: songs tagged by the chords that leave major and minor, each the signature of a mode:
  - Mixolydian: ♭VII in a major context (I-♭VII-IV, ♭VII-I);
  - Dorian: a major IV in a minor context (i-IV vamps), the 6th raised;
  - Phrygian: ♭II in a minor context (♭II-i);
  - Lydian: a major II in a major context (I-II);
  then how much of the song uses them (a passing ♭VII or a song built on it), in which progressions, and
  whether the song's tonic chord is still the most frequent (a "modal" song or a borrowed chord).
- Every figure with how many songs it rests on and its interval (`hearsight/evalstats.py`); the patterns shown with
  examples to listen to from our studied songs (local pages only).
- Limits, said with each result: chord labels carry the harmony, not the melody, and a mode often lives in the
  melody (a Dorian tune over an i-IV vamp) or in a single note; Billboard's charts are pop and rock.

## B. Change one note and listen (rendered songs; CPU, then the user's ear)

We render our own MIDI (`scripts/render_band.py`, `scripts/render_testset.py`), so a song can be changed one note
at a time:
- Make a Dorian passage Aeolian (♮6 -> ♭6 everywhere), a Mixolydian one major (♭7 -> 7), a Phrygian one Aeolian
  (♭2 -> 2); re-render both versions.
- The user hears A against B (mp3s, as for the chord checks): what the one note changes in the sound, which is the
  answer to "what makes it sound Dorian".
- A ready set of progressions for the same tests: free-midi-chords (github.com/ldrolez/free-midi-chords, MIT),
  ~50 major, ~60 minor and ~90 modal progressions written as Roman numerals (modal ones relative to the major
  scale: ♭VII, ♭II, IV in minor), each with crowd-written mood tags ("Romantic Nostalgic"), and every one in all 12
  keys. Its 287-line list (`chords.py`) is enough: we render the progressions ourselves, in every key, which is the
  material the cross-key probes in C need. Not evidence for A: the progressions are chosen by contributors, with no
  counts from songs and no place in a phrase or section; the mood tags are opinions, not measurements.
- The models hear them too: does `scales.py` name the mode from the notes? Do SheetSage2's and band mode's key and
  chords change? Which edits flip them, and how much of the song must carry the note before they do.

## C. Inside the models (GPU; after SheetSage2's speed work)

On SheetSage2 first (its chords and key are the best we have; `models/sheetsage2/PLAN.md`), BTC after:
1. **Its vocabulary**: which keys and modes it can name at all (its key tokens; probably major and minor only, so
   modes come from A and B and from its chords).
2. **Where it listens**: cross-attention when it writes a chord or a key token: which moments, how far back and
   ahead; for the key, whether it rests on cadences, the tonic chord, the start or the end.
3. **What it listens for**: take parts away and see what changes: the bass register, the drums or vocals (Demucs
   stems), one pitch class (notch filters or, on rendered songs, the MIDI). Does the third decide major against
   minor? The bass a slash chord? The leading tone the key?
4. **Its second choices**: at each chord it writes (teacher-forced on its own output), the next most likely chords.
   Which chords it hesitates between (iii against I or V, which share two notes) is a map of how alike chords
   sound and work; compared with the swaps found in A.
5. **Its harmonic habits**: the decoder also learned which chord follows which. With the audio fixed, how much do
   the previous chords move the next one? Compared with A's pairs.
6. **Does a mode or a chord's role exist inside the model at all?** Neither was ever a training target: the key
   tokens are (probably) major or minor, and the chords are absolute names. A representation that only holds
   absolute pitches (C, E♭, A) would tell C Dorian from C Aeolian, but not "Dorian" in every key. The test is
   generalisation across keys:
   - mode: B's one-note pairs (Dorian / Aeolian, Mixolydian / major) rendered in several keys; a linear probe on
     each layer trained on some keys and tested on the others. If it holds on unseen keys, the layer carries the
     mode relative to the tonic; if it fails, only the notes are there;
   - chord role: the decoder's state at each chord token, probed for its Roman numeral and for the next chord's
     numeral, trained and tested on different keys (and on songs transposed by pitch shifting);
   - a probe can find what the model never uses (Hewitt and Liang 2019: compared with a probe on shuffled labels),
     so a positive result is confirmed causally: patch that layer's state from the Dorian version into the Aeolian
     one and see whether the outputs move (its chords' spelling, its key).
   Likely outcome, to be checked: the tonal centre and the notes are there (key and chords are what it was trained
   on; probes of its MERT encoder in the MERT and MARBLE papers read key and chords well); a mode as such, less
   likely in the encoder, more in the decoder, which spells chords from the local key and writes sections, so it
   needs the tonic and something like the chord's function.
7. Cheaper looks: `model.layer_weight` (which encoder layers the decoder reads); linear probes on the encoder layers
   for pitch classes, beat position and key; the logit lens on the decoder layers (where a decision settles).
8. Bigger projects, if the above is worth it: activation patching between versions of a passage (transposed,
   re-voiced, B's one-note edits) to find what carries key and chord quality; sparse autoencoders on the encoder's
   activations for musical features.
- Attention is a hint, not proof (Jain and Wallace 2019): every finding in C checked by perturbing the input (3).

## D. What the learner gets

- A **harmony patterns page** (study mode): per numeral, how it is used, its usual progressions with counts, and
  examples from the songs studied, each a click away from hearing it; per mode, its signature chords and notes and
  B's A/B recordings; free-midi-chords' progressions as a library to play on the Exquis, found by numeral or mood.
- On the study page and live: a chord out of the plain key named with its role ("♭VII: the Mixolydian chord, here
  going back to I"); `theory.py` already names borrowed chords, so this adds the counted context.
- Where a model was wrong, why, when C can say (a minor chord named major because the third is only in the vocal).

## Order

1. A on Billboard and Isophonics: the numeral tables, iii in major first, then the four modal signatures.
2. B on two or three rendered songs with a clear mode; the user listens.
3. C after SheetSage2's speed measurements: 1, 2, 3, 4 first (hooks and perturbations, no training), then 6 on
   B's renders.
4. D once A and B have results worth showing.

The natural / harmonic / melodic minor naming stays parked (out/minor_form.patch) unless asked; A's minor-context
counts would give it evidence if it comes back.
