# Exquis layouts and scales

Files for the Exquis app (Intuitive Instruments). To use them, copy them into its user folders; the app lists them
under User in its Layouts and Scales tabs (a double click loads one on the keyboard):

- Windows: `Documents\Intuitive Instruments\Exquis\Layouts` and `...\Scales`;
- macOS: `~/Documents/Intuitive Instruments/Exquis/Layouts` and `.../Scales` (app 3.1.0, keyboard firmware 3.1.1):

  ```bash
  cp -n exquis/layouts/*.xqilayout ~/Documents/"Intuitive Instruments/Exquis/Layouts/"
  cp -n exquis/scales/*.xqiscale ~/Documents/"Intuitive Instruments/Exquis/Scales/"
  ```

Opening the app sends its project's layout to the keyboard: a layout set on the keyboard before (the tilted Tonnetz,
say) is replaced by the app's (on the Mac, "Exquis with duplicates" in a new project) until you load yours again.

## On the keyboard itself (standalone slots)

The keyboard holds its own list of scales and layouts, set in the app under Menu > Standalone Settings (tabs Scales
and Layouts), and steps through them without the app. The controls (User Guide 3.1.0, pages 5 and 6; the encoders
are counted from the left):

- **Root**: hold Settings (1), the first button of the bottom row (gear icon), and turn the 2nd encoder.
- **Scale**: hold Settings (1) and turn the 3rd encoder. Click it for a random slot, hold the click for slot 1.
- **Layout**: hold Settings (2), the second button of the bottom row, and turn the 3rd encoder. Hold the click for
  slot 1.

The user's slots, read in the app on 2026-12-20 (layouts as reordered that day):

| Slot | Scale | Layout |
|---|---|---|
| 1 | Major | Exquis with duplicates |
| 2 | Dorian | Tonnetz tilted |
| 3 | Phrygian | Tonnetz counter-tilted |
| 4 | Lydian | Tonnetz |
| 5 | Mixolydian | 4x4 Drum (36-51) |
| 6 | Natural Minor | Gen. MIDI Perc. (35-81) |
| 7 | Locrian | 0-60 rainbow |
| 8 | Harmonic Minor | Chromatic |
| 9 | Melodic Minor | |
| 10 | Major Pentatonic | |
| 11 | Minor Pentatonic | |
| 12 | Phrygian Dominant | |
| 13 | Whole Tone | |
| 14 | Chromatic | |

Developer Mode's scale number (`07`, `hearsight/webui/exquis_link.js`) counts these slots from 0: 5 is slot 6.

## Layouts (`layouts/*.xqilayout`)

All are isomorphic layouts: each pad is a fixed distance from its neighbours. In the app,
3st is the step to the pad up-left and 4st the step to the pad up-right, in semitones, with the
keyboard held straight. A tilted layout is meant to be played with the keyboard turned so that one
of its two long diagonals (11 pads) runs left to right:

- *tilted*: turned 60° clockwise, so the diagonal from pad 0 (bottom left) to pad 60 (top right)
  runs left to right;
- *counter-tilted*: turned 60° counter-clockwise, so the diagonal from the top-left pad to the
  bottom-right pad runs left to right.

| File | 3st | 4st | Held | To the player | Span (semitones) | Different notes |
|---|---|---|---|---|---|---|
| Tonnetz | −3 | 4 | straight | 5th right, major 3rd up-right, minor 3rd down-right | 40 | 41 |
| Tonnetz tilted | 4 | 7 | tilted | the same directions | 70 | 61 (each note once) |
| Tonnetz counter-tilted | −7 | −3 | counter-tilted | the same directions | 70 | 57 |
| Tonnetz 4th-across | −4 | 5 | tilted | 4th right, major 3rd down to the up-right; triads in inversion | 50 | 51 (every note in the span) |
| Exquis tilted | 4 | 1 | tilted | semitone right, major 3rd up-right, minor 3rd up-left | 40 | 37 |
| Exquis counter-tilted | −1 | 3 | counter-tilted | the same directions | 30 | 29 |

In a Tonnetz layout every major and minor chord is a small triangle of neighbouring pads. The
tilted Tonnetz is the one the study page draws (its *Tonnetz layout*), and the theory guide
(`docs/change.html`, "Which layout is best") compares the layouts (what is proved about them: `docs/proofs.html`). The note list stored in each file is what the app saved
with it: the pads' notes from 3st, 4st and the transpose at the time.

## Scales (`scales/*.xqiscale`)

Scales the keyboard's built-in list lacks: the ones that run along the Tonnetz's 3rd axes. Each
file lists the notes above the home note; the home note itself is chosen on the keyboard.

| File | Notes on C | On the tilted Tonnetz |
|---|---|---|
| Augmented (hexatonic) | C E♭ E G A♭ B | a strip two pads wide, running up-right |
| Augmented inverse (hexatonic) | C D♭ E F A♭ A | the same strip, home note on its other line |
| Diminished half-whole (octatonic) | C D♭ E♭ E G♭ G A B♭ | a strip two pads wide, running down-right |
| Diminished whole-half (octatonic) | C D E♭ F G♭ A♭ A B | the same strip, home note on its other line |
| Messiaen mode 3 | C D E♭ E G♭ G A♭ B♭ B | a strip three pads wide, running up-right |
