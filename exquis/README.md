# Exquis layouts and scales

Files for the Exquis app (Intuitive Instruments). To use them, copy them into
`Documents\Intuitive Instruments\Exquis\Layouts` and `...\Scales`; the app lists them there.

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
