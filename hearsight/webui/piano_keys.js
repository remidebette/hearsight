/* The on-screen piano's keys: which MIDI notes the keyboard shows, where each key sits and what it shows (the key's
scale and tonic, the chord, the notes sounding), as plain data, so that scripts/page_test.js checks it in Node and the
element <piano-view> (piano_view.js) only turns it into SVG.

The method. A piano's keyboard, drawn from a C (the "from" setting) for a whole number of octaves, with the C above
the last octave so that a chord on the top note still has its key. White keys are one unit wide, side by side; a
black key is BLACK_W wide, centred on the line between its two white neighbours, as most drawings of a keyboard do
(a real keyboard shifts C♯, D♯ and F♯, A♯ a little apart; the centred drawing is the one beginners' charts use).
What a key shows is the same as a pad of the on-screen Exquis (exquis_pads.js), so that the two views read alike:
- the key's scale tints the key, its tonic is marked by a dot, an altered note (outside plain major / natural minor)
  and a note added beside the scale (a minor key's leading tone) are marked as on the pads;
- the chord: every key of its pitch classes, in every octave, gets a border (thick on the root), dotted when the
  note is outside the scale, as the pads' rings; a chord pointed at is dashed in its own colour, the chord playing
  faint under it;
- the notes sounding: the exact MIDI notes, filled (by hand when the page colours by hand); a note sounding below or
  above the keys shown lights the arrow at that end (the pads' octave buttons do the same), so nothing heard is lost.

  pianoKeys(from, octaves)   [{midi, pc, black, x, w}]: the keys, white ones first (drawn under the black ones);
                    x and w in white-key units from the left edge
  keyLooks(keys, shown)      the looks of each key, [{midi, classes: [...], ring, fill, label, degree}] (see below),
                    from shown = {tonic, scale, altered, added (pitch classes), chord, pointed ({root, pcs} or null),
                    levels (MIDI -> 0-1), hands (MIDI -> "L"/"R"), byHand, names (12 note names), degree(pc)}
  beyond(keys, levels)       {below, above}: the notes sounding outside the keys shown, counted per side
  RANGE                     the "from" and "octaves" choices of the settings (MIDI of the C, whole octaves)

Limits: a piano is an instrument of 12 notes to the octave: which pitch classes are black keys (BLACK_PCS), the white
keys' order and the octave of MIDI are its facts, said here where they are defined; the pitch classes themselves are
theory.js's (pc). A clock of another size (24 notes to the octave) would need another keyboard drawing. */
import { pc } from "./theory.js";

// Facts of the piano (12 notes to the octave): the pitch classes of its black keys, the width of a black key in
// white-key units, MIDI's octave
export const OCTAVE = 12;
export const BLACK_PCS = [1, 3, 6, 8, 10];
export const BLACK_W = 0.6;
// The settings' choices: the C the keyboard starts on (C1 to C5) and how many octaves it shows; by default C3 to C6,
// where the guides voice their chords (MIDI 48 to 76), wide enough to read on a phone
export const RANGE = { from: [24, 36, 48, 60, 72], octaves: [1, 2, 3, 4, 5], defaults: { from: 48, octaves: 3 } };

/** @param {number} from MIDI note of a C @param {number} octaves */
export function pianoKeys(from, octaves) {
  const whites = [], blacks = [];
  for (let m = from, x = 0; m <= from + octaves * OCTAVE; m++) {
    const p = pc(m);
    if (BLACK_PCS.includes(p)) blacks.push({ midi: m, pc: p, black: true, x: x - BLACK_W / 2, w: BLACK_W });
    else { whites.push({ midi: m, pc: p, black: false, x, w: 1 }); x += 1; }
  }
  return [...whites, ...blacks];
}

// What each key shows. classes: "scale", "altered", "added", "tonic", "root", "tone" (in the chord), "outside" (a chord
// note outside the scale), "pointed" (in the chord pointed at), "faint" (the chord playing under a chord pointed at);
// ring: "root", "tone" or null (the border, the pointed chord's when there is one); fill: null, or {level, hand,
// off} for a note sounding (hand "L"/"R" when coloured by hand, off: outside the scale, drawn hatched)
export function keyLooks(keys, shown) {
  const { tonic = null, scale = [], altered = [], added = [], chord = null, pointed = null, levels = new Map(),
          hands = new Map(), byHand = false, names = [], degree = () => null } = shown;
  const ringOf = (c, p) => (!c ? null : c.root === p ? "root" : c.pcs.includes(p) ? "tone" : null);
  return keys.map((k) => {
    const classes = [];
    const inScale = scale.includes(k.pc);
    if (inScale) classes.push(altered.includes(k.pc) ? "altered" : "scale");
    else if (added.includes(k.pc)) classes.push("added");
    if (tonic !== null && k.pc === tonic) classes.push("tonic");
    const playing = ringOf(chord, k.pc), aimed = ringOf(pointed, k.pc);
    const ring = aimed || playing;
    if (aimed) classes.push("pointed");
    else if (playing && pointed) classes.push("faint");
    if (ring) classes.push(ring);
    if (ring && scale.length && !inScale) classes.push("outside");
    const level = levels.get(k.midi) || 0;
    const fill = level > 0 ? { level, hand: byHand ? hands.get(k.midi) || null : null, off: scale.length > 0 && !inScale } : null;
    return { midi: k.midi, classes, ring, fill, label: names[k.pc] || "", degree: tonic !== null && scale.length ? degree(k.pc) : null };
  });
}

/** @param {{midi: number}[]} keys @param {Map<number, number>} levels */
export function beyond(keys, levels) {
  const low = Math.min(...keys.map((k) => k.midi)), high = Math.max(...keys.map((k) => k.midi));
  let below = 0, above = 0;
  for (const [m, level] of levels) if (level > 0) { if (m < low) below++; else if (m > high) above++; }
  return { below, above };
}
