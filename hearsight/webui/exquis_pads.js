/* The on-screen Exquis's drawing: the keyboard's 61 pads in an SVG with their note names and degrees, the key's scale and
tonic, the chord as borders (thick on its root) with the notes sounding as fills, the chord triangles and the key's own
chords (Tonnetz), the buttons under the pads (the notes moved by an octave, a 5th, a 3rd or a semitone, turned a
quarter, following the song, the triangles, the note layout), the legend and the settings. The element <exquis-view>
(exquis_view.js) holds the markup and the look and hands its shadow root here; this file draws in it and answers its
buttons and menus. It uses no framework, so that scripts/page_test.js runs it in Node with a stand-in root.

  const pads = exquisPads(root, { store, layout, follow, arrowNote, onShape, onSettings, onMove, handColour });
    root          where the view's markup is (exquis_view.js's template), found by class: querySelector and
                  querySelectorAll are all this reads of it
    store         {get(key, default), set(key, value)}: where the settings are kept between visits
    layout        the settings, an object shared with the page ({base, bottom, labels, rotation, auto, unisons,
                  tonnetz, pads}): the page reads it, the view changes it when a setting or a button does
    follow        true (default): "follow the song" is shown and layout.auto obeyed (the page places pad 0, told by
                  onSettings, through setBase); false: the pads are only placed by hand
    arrowNote()   what the pitch arrow's tooltip adds while the pads follow the song ("": its own words)
    onShape(wide) after each drawing: whether the view is wider than tall
    onSettings(place)   after a setting changed here; place: following the song was turned on, or the note layout
                  changed while following, so pad 0 is to be placed again
    onMove(base, by)    pad 0 moved to the MIDI note base, by "hand" (a button, a menu), "page" (setBase) or "keyboard"
                  (followDevice)
    handColour(h) the fill of a note played by the hand "L" or "R" (default: the CSS custom property --left or --right)
  pads.setKey({tonic, scale, altered, added, leans, names, label}), pads.setChord(chord, pointed), pads.setHeld(levels, hands,
  colourHands), pads.draw(), pads.setBase(base), pads.showBaseInfo(), pads.reset(), pads.followDevice(notes),
  pads.padNotes(set), pads.setHands(on), pads.layout: what exquis_view.js documents as the element's.
  pads.parts: the drawing's own functions and constants, for scripts/page_test.js.

Limits: the SVG's hatchings have fixed ids (off-held, off-left, off-right), which the drawing's fills refer to: they are
found in the same shadow root, so several views on one page are fine. The music theory (note names, triads and flips,
degrees and numerals, the key's chords, the layouts' steps) is theory.js's (Theory), whose facts are those of 12 notes
to the octave. */
import * as Theory from "./theory.js";
import { esc } from "./util.js";

const handVar = (hand) => `var(--${hand === "L" ? "left" : "right"})`;

/**
 * @param {any} root   the shadow root, or a stand-in answering querySelector and querySelectorAll
 * @param {{store: {get(k: string, d?: any): any, set(k: string, v: any): void}, layout: any, follow?: boolean,
 *   arrowNote?: () => string, onShape?: (wide: boolean) => void, onSettings?: (place: boolean) => void,
 *   onMove?: (base: number, by: string) => void, handColour?: (hand: string) => string}} options
 */
export function exquisPads(root, { store, layout, follow = true, arrowNote = () => "", onShape = () => {},
                                   onSettings = () => {}, onMove = () => {}, handColour = handVar }) {
  const SHARPS = Theory.SHARPS;
  const q = (sel) => root.querySelector(sel);
  const noteName = (p) => Theory.noteName(p, names);   // MIDI's octaves: 60 is C4

  // ---------- what the view shows (handed over by the page) ----------
  let names = SHARPS;                 // the key's spelling of the 12 notes
  let tonic = null, scale = [];       // the key's tonic and the pitch classes of its scale
  let altered = [];                   // its notes outside plain major / natural minor (F♯ in A Dorian…)
  let added = [];                     // the notes shown beside the scale, [pc, role] (a minor key's leading tone…)
  const addedPcs = () => added.map(([p]) => p);
  let leans = null;                   // the form of minor the added notes lean towards (scales.leans), or null
  let keyLabel = "–";                 // the key's name, for the tooltips ("C major")
  let chord = null, hoverChord = null;   // the chord playing {name, root, pcs}, and a chord pointed at
  const playedChord = () => chord, viewChord = () => hoverChord || chord;
  let held = new Map();               // MIDI note → fill level (0–1) of the notes sounding, each frame
  let heldHand = new Map();           // MIDI note → "L" / "R"
  let colourHands = false;
  let fillPads = [];                  // the Exquis note fills, {el, label, note, level, …}
  let padSpan = { lo: 0, hi: 0 };     // the lowest and highest notes on the pads
  const offPads = { below: false, above: false };   // a note sounding below / above them (the octave buttons light)
  const REACH_NOTE = ". Lit: ";       // what an octave button's tooltip says while it is lit

  // ---------- Exquis layout ----------
  // 61 pads in 11 rows of 6 and 5 on the instrument, numbered 0 (bottom left) to 60 (top right) row by row.
  // On screen, x in half pads and r in rows, pad 0 at (0, 0): a pad is a = (x + r) / 2 steps up-right and
  // b = (r - x) / 2 steps up-left of pad 0, always whole, and its note is base + ur·a + ul·b. Each note layout
  // has its steps, in semitones as the player sees the pads (they depend on there being 12 notes to the octave),
  // and its turns: how far the keyboard is held turned clockwise, in turns of 60° (Theory.PAD_LAYOUTS, from
  // hearsight/pads.py: STEPS and the settings' turns).
  // - exquis, the instrument's own, held straight: up-right a major 3rd, up-left a minor 3rd, so right = +1 and
  //   two rows up = +7; a note comes back 3.5 pads left and a row up;
  // - tonnetz, the tilted Tonnetz: the keyboard held turned 60° clockwise, so its long diagonal (11 pads, pad 0
  //   to pad 60) runs left to right, and set in the Exquis app as an isomorphic layout with up-left (3st) = 4 and
  //   up-right (4st) = 7. To the player: right = +7 (a 5th), up-right = +4 (a major 3rd), down-right = +3 (a
  //   minor 3rd). Pad 0 is the lowest note, pad 60 the highest, 70 semitones up (about 6 octaves); 61 notes,
  //   each on one pad only.
  const PAD_LAYOUTS = Theory.PAD_LAYOUTS;
  // The pads for the settings as they are, or for others ({pads, base, bottom})
  function padNotes(set = layout) {
    const { ur, ul, turns } = PAD_LAYOUTS[set.pads], pads = [];
    const sixFirst = set.bottom === 6, x0 = sixFirst ? 0 : 1;
    for (let r = 0; r < 11; r++) {
      const six = (r % 2 === 0) === sixFirst;
      const xs = six ? [0, 2, 4, 6, 8, 10] : [1, 3, 5, 7, 9];
      for (const x of xs) {
        // The instrument's pad, from pad 0, turned with the keyboard: 60° clockwise sends up-right (1, 1) to
        // right (2, 0) and up-left (-1, 1) to up-right (1, 1)
        let [u, v] = [x - x0, r];
        for (let t = 0; t < turns; t++) [u, v] = [(u + 3 * v) / 2, (v - u) / 2];
        const a = (u + v) / 2, b = (v - u) / 2;
        pads.push({ id: pads.length, x: u, r: v, note: set.base + ur * a + ul * b });
      }
    }
    return pads;
  }
  // Where the pads go in the SVG: their box (an upright one for the instrument held straight, a turned one for
  // the tilted Tonnetz), with half a pad around it, and each pad's centre
  function padFrame(pads) {
    const xs = pads.map((p) => p.x), rs = pads.map((p) => p.r);
    const xMin = Math.min(...xs), rMin = Math.min(...rs);
    const W = (Math.max(...xs) - xMin + 1) * HALF + 2 * HALF, H = (Math.max(...rs) - rMin) * ROW + 2 * HEX + 8;
    return { W, H, at: (p) => [HALF + (p.x - xMin) * HALF + HALF / 2, H - HEX - 4 - (p.r - rMin) * ROW] };
  }
  // The nearest pad `by` semitones up in the layout, as [half pads right, rows up] (by distance on screen)
  function padStep(by) {
    const { ur, ul } = PAD_LAYOUTS[layout.pads];
    let best = null;
    for (let a = -12; a <= 12; a++) for (let b = -12; b <= 12; b++) {
      if (ur * a + ul * b !== by) continue;
      const d = Math.hypot((a - b) * HALF, (a + b) * ROW);
      if (!best || d < best.d) best = { d, step: [a - b, a + b] };
    }
    return best.step;
  }
  // Pads sit side by side in horizontal rows, each row shifted by half a pad: pointy-topped hexagons.
  const HEX = 24;                                   // hexagon "radius" in SVG units
  const HALF = Math.sqrt(3) * HEX / 2;              // half a pad's width
  const ROW = 1.5 * HEX;                            // row spacing
  function hexPath(cx, cy, s) {
    const p = [];
    for (let i = 0; i < 6; i++) { const a = Math.PI / 6 + Math.PI / 3 * i; p.push(`${(cx + s * Math.cos(a)).toFixed(1)},${(cy + s * Math.sin(a)).toFixed(1)}`); }
    return "M" + p.join("L") + "Z";
  }
  // Chord triangles: in the Tonnetz layout the pads are the Tonnetz itself, in the Exquis layout the Tonnetz
  // sheared. A major or minor chord's three pads always make a triangle: the root, the nearest pad a major 3rd
  // (major) or a minor 3rd (minor) up, and the nearest pad a 5th up. Tonnetz: three pads side by side, pointing
  // up for a major chord (C, E up-right, G right), down for a minor one (A, C down-right, E right); Exquis: the
  // 3rd up-right (major) or up-left (minor), the 5th two rows up. The three chords one flip away (neo-Riemannian
  // P, L, R) keep two of its notes and move the third by a half or whole step: on the pads they share a side with
  // it, their third pad being the one left out, mirrored across that side. A seventh chord holds two triads side by side (Cmaj7 = C + Em, Am7 = Am + C);
  // a dominant 7th, a diminished, augmented or sus chord has no triangle of its own.
  const triShape = (kind) => [[0, 0], padStep(kind === "major" ? 4 : 3), padStep(7)];   // root, 3rd, 5th: (half pads, rows)
  // The view's names of a triad's kind, and Theory's (pitch.Kind)
  const KIND = { maj: "major", min: "minor", dim: "dim", aug: "aug" }, THEORY_KIND = { major: "maj", minor: "min", dim: "dim", aug: "aug" };
  const FLIP_NAME = { P: "parallel", L: "leading-tone exchange", R: "relative" };
  const STEP_TEXT = { 1: "up a half step", 11: "down a half step", 2: "up a whole step", 10: "down a whole step" };
  let triAnchor = null;   // where the last triangle was, so it stays put while nothing is played
  function triadOf(ch) {   // "major" or "minor": the triad on the chord's root, if it has one
    if (!ch || ch.root === null || ch.root === undefined || !ch.pcs) return null;
    const has = (d) => ch.pcs.includes(Theory.up(ch.root, d));
    const [, majorThird, fifth] = Theory.TRIADS.maj, minorThird = Theory.TRIADS.min[1];
    return !has(fifth) ? null : has(majorThird) ? "major" : has(minorThird) ? "minor" : null;
  }
  // A label's box in the pads' frame: the text stays upright on screen, so a quarter turn swaps its width and height
  const textBox = (x, y, w, h, rot) => (rot === 90 || rot === 270 ? { x, y, w: h, h: w } : { x, y, w, h });
  const overlaps = (a, b) => Math.abs(a.x - b.x) < (a.w + b.w) / 2 && Math.abs(a.y - b.y) < (a.h + b.h) / 2;
  // Returns the shapes, the labels, and where they went ({at, vs, boxes}: the triangle's centre and pads, the
  // labels' boxes) for the key's chords to go around
  function chordTriangles(ch, hv, pads, at, rot) {
    const kind = triadOf(ch);
    if (!kind) return ["", "", null];
    const byPos = new Map(pads.map((p) => [`${p.x},${p.r}`, p]));
    const pcOf = (p) => Theory.pc(p.note);
    const mirror = (a, b, c) => byPos.get(`${a.x + b.x - c.x},${a.r + b.r - c.r}`);
    const centre = (vs) => vs.map(at).reduce(([x, y], [u, v]) => [x + u / 3, y + v / 3], [0, 0]);
    // Which of the root's pads: nearest the chord's notes being played, else where the triangle last was (same
    // chord), else, once the key is known, where the key's chords sit at home (keyChords): a chord of the key on
    // its copy there, another on its root's note among theirs (else the nearest note), so the chords of a song keep
    // their places and the tonic always comes back to the same pad; else the middle of the pads. A place where a
    // neighbour falls off the edge counts as two pads further.
    const playing = [...chosenPad.values()].filter((g) => ch.pcs.includes(Theory.pc(g.note)));
    const anchored = triAnchor && triAnchor.root === ch.root && triAnchor.kind === kind;
    const home = playing.length || anchored ? null : keyChords(pads, at)?.home;
    const own = home && home.chosen.find((c) => c.t.root === ch.root && c.t.kind === kind);
    const target = !home ? null : own ? own.vs[0].note : home.w + Theory.up(ch.root, -home.w);   // the root's note
    const ref = playing.length ? [playing.reduce((s, g) => s + g.x, 0) / playing.length, playing.reduce((s, g) => s + g.y, 0) / playing.length]
      : anchored ? triAnchor.at : home ? (own ? own.c : home.at) : midPoint(pads.map(at));
    let best = null;
    const shape = triShape(kind);
    for (const p of pads) {
      if (pcOf(p) !== ch.root) continue;
      const vs = shape.map(([dx, dr]) => byPos.get(`${p.x + dx},${p.r + dr}`));
      if (vs.some((v) => !v)) continue;
      const [cx, cy] = centre(vs);
      const missing = [0, 1, 2].filter((i) => !mirror(vs[(i + 1) % 3], vs[(i + 2) % 3], vs[i])).length;
      const score = Math.hypot(cx - ref[0], cy - ref[1]) + 4 * HALF * missing + (target === null ? 0 : 1e4 * Math.abs(p.note - target));
      if (!best || score < best.score) best = { vs, score, at: [cx, cy] };
    }
    if (!best) return ["", "", null];
    // Placed by the key's arrangement, and still there: the key's chords stay at home around it (keyTriangles)
    const placed = !playing.length && (anchored ? !!triAnchor.home : !!home);
    triAnchor = { root: ch.root, kind, at: best.at, note: best.vs[0].note, home: placed };
    const poly = (vs, cls) => `<polygon class="tri${cls}" points="${vs.map((v) => at(v).map((n) => n.toFixed(1)).join(",")).join(" ")}"/>`;
    let shapes = "", labels = "";
    const boxes = [];
    const vs = best.vs;
    for (let i = 0; i < 3; i++) {
      const a = vs[(i + 1) % 3], b = vs[(i + 2) % 3], gone = vs[i], next = mirror(a, b, gone);
      if (!next) continue;
      // the flip that leaves out the note of the pad `gone` (Theory.flip: triads.P, L, R)
      const flipped = /** @type {const} */ (["P", "L", "R"]).map((f) => /** @type {[string, [number, any]]} */ ([f, Theory.flip(ch.root, /** @type {any} */ (THEORY_KIND[kind]), f)]))
        .find(([, [r, k]]) => !Theory.chordNotes(r, k).includes(pcOf(gone)));
      const letter = flipped[0], name = Theory.chordName(names, ...flipped[1]);
      const inside = [a, b, next].every((v) => ch.pcs.includes(pcOf(v)));   // part of a seventh chord
      shapes += poly([a, b, next], inside ? ` in${hv}` : ` next${hv}`);
      // The label on the far edge of the pad the flip moves to, clear of the pad's own name
      const [nx, ny] = at(next), dx = nx - best.at[0], dy = ny - best.at[1], d = Math.hypot(dx, dy) || 1;
      const x = nx + dx / d * HEX * 0.8, y = ny + dy / d * HEX * 0.8;
      const tr = rot ? ` transform="rotate(${-rot} ${x.toFixed(1)} ${y.toFixed(1)})"` : "";
      const step = STEP_TEXT[Theory.between(pcOf(gone), pcOf(next))];
      // each note as its own chord writes it (Theory.triadNames)
      const own = Theory.triadNames([ch.root, /** @type {any} */ (THEORY_KIND[kind])], names), its = Theory.triadNames(flipped[1], names);
      const tip = `${letter} (${FLIP_NAME[letter]}): ${ch.name || names[ch.root]} → ${name}. Keeps ${own[pcOf(a)]} and ${own[pcOf(b)]}; `
        + `${own[pcOf(gone)]} moves ${step} to ${its[pcOf(next)]}.` + (inside ? ` Both triads are in ${ch.name || "the chord"}.` : "");
      labels += `<text class="tri-label${hv}" x="${x.toFixed(1)}" y="${y.toFixed(1)}"${tr}><title>${esc(tip)}</title>${letter} ${name}</text>`;
      boxes.push(textBox(x, y, `${letter} ${name}`.length * 5.6 + 4, 11, rot));
    }
    return [shapes + poly(vs, hv), labels, { at: best.at, vs, boxes, home: placed }];
  }
  // The key's own chords: every triad whose three notes are in the scale, faint around the chord's triangle, with
  // its numeral. A major or minor one is a triangle; a diminished or augmented one, stacked minor or major 3rds,
  // is three pads in a line along that 3rd. The pads hold each chord several times, and one copy of each is drawn,
  // chosen to keep them close in pitch: their roots within one octave, and side by side where they can be. A
  // major key's six triangles could make one strip, each an R or L flip from the next (Dm F Am C Em G), but its
  // roots would spread over an 11th (17 semitones) and its notes two octaves, so ii then V would jump an octave.
  // Kept in an octave of roots, the strip breaks in two groups (in C major Am C Em G beside Dm F, or Dm F Am C
  // beside Em G, as the pads allow), the notes within an octave and a 4th. Harmonic minor's are in groups anyway.
  // A note's degree and a root's numeral in the key, as the chord panel reads them (theory.degree and numeral, through
  // Theory): from the semitones above the tonic, not from the names shown. In a seven-note scale the k-th note up
  // from the tonic is degree k (G♭ the 5th of C Locrian, ♭5 and ♭V; C♯ the 7th of D harmonic minor); in a scale of
  // another size each note keeps its plain degree (♯IV, ♭VI), but the note half an octave up is a flat 5th when the
  // scale also holds the perfect 4th (G♭ in C blues). The numeral's signs are read against the major scale on the
  // tonic: ♭III for C in A minor, ♭VII for F in G Mixolydian, ♯IV for B in F Lydian.
  const degreeNumeral = (root) => Theory.numeral(root, "maj", tonic, scale);
  const degreeName = (pc) => Theory.degree(pc, tonic, scale);
  // The chords the scale lists (theory.scale_triads, spec/lean/MusicSpec/Symmetric.lean `scaleTriads`): a triad whose
  // notes are in the scale, its 3rd and 5th two and four degrees up from its root, or such a triad moved by a distance
  // that moves the scale onto itself (the whole-tone scale's six augmented triads, where the degrees alone find two).
  // With the leading tone added beside the scale, the V and vii° it makes too (Theory.keyChords, modes.key_triads):
  // A minor lists its nine, E and G♯° with the seven, and no C+.
  // In the scale's order, then the added notes', then major, minor, diminished, augmented: the order the labels are
  // placed in.
  function keyTriads() {
    if (tonic === null || !scale.length) return [];
    const listed = new Set(Theory.keyChords(tonic, scale, addedPcs()).map(([root, kind]) => root + kind)), triads = [];
    for (const root of [...scale, ...addedPcs()]) for (const kind of Theory.KINDS) {
      if (!listed.has(root + kind)) continue;
      triads.push({ root, kind: KIND[kind], name: Theory.chordName(names, root, kind), numeral: Theory.numeral(root, kind, tonic, scale) });
    }
    return triads;
  }
  const OCTAVE = Theory.N;   // semitones: the key's chords keep their roots within one octave
  const midPoint = (/** @type {number[][]} */ pts) => pts.reduce(([x, y], [u, v]) => [x + u / pts.length, y + v / pts.length], [0, 0]);
  const isTriangle = (c) => c.t.kind === "major" || c.t.kind === "minor";
  const sharedPads = (a, b) => a.vs.filter((v) => b.vs.includes(v)).length;
  // The key's triads, every copy of them on the pads ({t, vs: its pads, the root's first, c: its centre}), and
  // their arrangement at home (arrangeKey): around the copy of the tonic's chord nearest the middle of the pads
  // (else the tonic's pad nearest it), so it depends only on the key and the pads. Null without a key.
  function keyChords(pads, at) {
    const triads = keyTriads();
    if (!triads.length) return null;
    const byPos = new Map(pads.map((p) => [`${p.x},${p.r}`, p]));
    const line = (s) => [[0, 0], s, [2 * s[0], 2 * s[1]]];
    const SHAPE = { major: triShape("major"), minor: triShape("minor"), dim: line(padStep(3)), aug: line(padStep(4)) };
    const copies = [];
    for (const t of triads) for (const p of pads) {
      if (Theory.pc(p.note) !== t.root) continue;
      const vs = SHAPE[t.kind].map(([dx, dr]) => byPos.get(`${p.x + dx},${p.r + dr}`));
      if (vs.every(Boolean)) copies.push({ t, vs, c: midPoint(vs.map(at)) });
    }
    const middle = midPoint(pads.map(at)), far = (c) => Math.hypot(c[0] - middle[0], c[1] - middle[1]);
    const first = copies.filter((c) => c.t.root === tonic).sort((a, b) => +isTriangle(b) - +isTriangle(a) || far(a.c) - far(b.c))[0];
    const pad = first ? first.vs[0] : pads.filter((p) => Theory.pc(p.note) === tonic).sort((a, b) => far(at(a)) - far(at(b)))[0];
    const near = first ? first.c : at(pad);
    const seed = first && isTriangle(first) ? first : null;   // a diminished tonic (Locrian) is no triangle to grow from
    return { triads, copies, home: { ...arrangeKey(triads, copies, pad.note, near, seed), note: pad.note, at: near } };
  }
  // One copy of each of the key's chords, their roots within an octave that holds the root note refNote. Of the
  // 12 such windows, the one that misses the fewest chords, then has them in the fewest groups, then spans the
  // fewest semitones, then is centred nearest refNote, then nearest `ref` on screen. The pads are a band, not a
  // whole plane, so a window can miss a chord whose copies there are cut off by the edge (on the tilted Tonnetz,
  // C major's vii° around C4): it is drawn all the same, its copy with the root nearest the window, and
  // counts in the span. Returns {w (the window's lowest note), chosen}.
  function arrangeKey(triads, copies, refNote, ref, own) {
    const far = (c) => Math.hypot(c[0] - ref[0], c[1] - ref[1]);
    let best = null;
    for (let w = refNote - OCTAVE + 1; w <= refNote; w++) {
      const off = (c) => Math.max(w - c.vs[0].note, c.vs[0].note - (w + OCTAVE - 1), 0);   // semitones out of it
      const inside = copies.filter((c) => !off(c));
      const { chosen, groups } = pickCopies(triads, inside, far, inside.includes(own) ? own : null);
      const missing = triads.filter((t) => !chosen.some((c) => c.t === t));
      for (const t of missing) {
        const c = copies.filter((c) => c.t === t).sort((a, b) => off(a) - off(b) || far(a.c) - far(b.c))[0];
        if (c) chosen.push(c);
      }
      const notes = chosen.flatMap((c) => c.vs.map((v) => v.note));
      const score = [missing.length, groups, notes.length ? Math.max(...notes) - Math.min(...notes) : 0,
        Math.abs(w + (OCTAVE - 1) / 2 - refNote), chosen.length ? far(midPoint(chosen.map((c) => c.c))) : 0];
      const i = best ? score.findIndex((s, k) => s !== best.score[k]) : 0;
      if (i >= 0 && (!best || score[i] < best.score[i])) best = { w, chosen, score };
    }
    return best;
  }
  // One copy of each chord among `copies`. Triangles: grown from a seed over shared sides, one copy of each chord,
  // the one nearest `ref` first (far: the distance to it). The seed that reaches the most chords wins (a copy cut
  // off by the edge loses), then the group nearest `ref`; `own`, the chord's own triangle, is the first seed when
  // it is one of the key's. What is left is another group: no copy of its chords touches the first. Lines: the
  // copy sharing the most pads with those triangles, then the nearest them, then `ref`.
  function pickCopies(triads, copies, far, own) {
    const left = new Set(copies.filter(isTriangle).map((c) => c.t.name)), chosen = [];
    const grow = (seed) => {
      const got = [seed], have = new Set([seed.t.name]);
      for (;;) {
        const next = copies.filter((c) => isTriangle(c) && left.has(c.t.name) && !have.has(c.t.name) && got.some((g) => sharedPads(g, c) === 2))
          .sort((a, b) => far(a.c) - far(b.c))[0];
        if (!next) return got;
        got.push(next); have.add(next.t.name);
      }
    };
    let groups = 0;
    for (let seeds = own ? [own] : null; left.size; seeds = null, groups++) {
      let best = null;
      for (const seed of seeds || copies.filter((c) => isTriangle(c) && left.has(c.t.name))) {
        const got = grow(seed), score = far(midPoint(got.map((g) => g.c))) - 1e4 * got.length;
        if (!best || score < best.score) best = { got, score };
      }
      for (const g of best.got) { chosen.push(g); left.delete(g.t.name); }
    }
    const tris = chosen.slice();
    for (const t of triads.filter((t) => t.kind === "dim" || t.kind === "aug")) {
      let best = null;
      for (const c of copies.filter((c) => c.t === t)) {
        const near = tris.length ? Math.min(...tris.map((g) => Math.hypot(c.c[0] - g.c[0], c.c[1] - g.c[1]))) : 0;
        const score = near + far(c.c) / 10 - 1e4 * Math.max(0, ...tris.map((g) => sharedPads(g, c)));
        if (!best || score < best.score) best = { c, score };
      }
      if (best) chosen.push(best.c);
    }
    return { chosen, groups };
  }
  function keyTriangles(pads, at, rot, drawn) {
    const { triads, copies, home } = keyChords(pads, at) || {};
    if (!triads) return ["", ""];
    // Around the chord drawn (else the last one, else the tonic's at home): at home when it was put there with
    // nothing played (chordTriangles), or its root is among the home chords' octave of roots and, if it is one of
    // the key's chords, it is their copy; else in the octave of roots around it
    const own = drawn && copies.find((c) => isTriangle(c) && c.vs.every((v) => drawn.vs.includes(v)));
    const [refNote, ref, placed] = drawn ? [drawn.vs[0].note, drawn.at, drawn.home]
      : triAnchor ? [triAnchor.note, triAnchor.at, triAnchor.home] : [home.note, home.at, true];
    const atHome = placed || refNote >= home.w && refNote < home.w + OCTAVE && (!own || home.chosen.includes(own));
    const chosen = atHome ? home.chosen : arrangeKey(triads, copies, refNote, ref, own).chosen;
    // Numerals: kept clear of the pads' names and degrees, the flips' labels and each other (else left out)
    const taken = drawn ? [...drawn.boxes] : [];
    if (layout.labels !== "none") for (const p of pads) {
      const [x, y] = at(p);
      if (layout.labels === "both") taken.push(textBox(x, y - 4, 16, 11, rot), textBox(x, y + 8, 14, 9, rot));
      else taken.push(textBox(x, y, 16, 11, rot));
    }
    const key = keyLabel, pt = (v) => at(v).map((n) => n.toFixed(1)).join(",");
    let shapes = "", labels = "";
    for (const c of chosen) {
      const ps = c.vs.map(at), tri = isTriangle(c);
      const tip = esc(`${c.t.name} (${c.t.numeral}) in ${key}`
        + (tri ? "" : `: ${c.t.kind === "dim" ? "minor" : "major"} 3rds stacked, so its three pads are in a line`));
      let spots;
      if (tri) {
        shapes += `<polygon class="tri key" points="${c.vs.map(pt).join(" ")}"><title>${tip}</title></polygon>`;
        // Its centre, else the middle of a side, the longest first (the Exquis layout's triangles are long and thin)
        const len = (/** @type {number[][]} */ [a, b]) => Math.hypot(b[0] - a[0], b[1] - a[1]);
        spots = [c.c, ...[0, 1, 2].map((i) => [ps[i], ps[(i + 1) % 3]]).sort((s, u) => len(u) - len(s)).map(midPoint)];
      } else {
        // Through the three pads, broken around each pad's name
        const [ax, ay] = ps[0], d = Math.hypot(ps[1][0] - ax, ps[1][1] - ay), ux = (ps[1][0] - ax) / d * 11, uy = (ps[1][1] - ay) / d * 11;
        const seg = (a, b) => `M${(a[0] + ux).toFixed(1)},${(a[1] + uy).toFixed(1)}L${(b[0] - ux).toFixed(1)},${(b[1] - uy).toFixed(1)}`;
        shapes += `<path class="key-line" d="${seg(ps[0], ps[1])}${seg(ps[1], ps[2])}"><title>${tip}</title></path>`;
        // Between two of its pads, else a little to one side (off a triangle's numeral there)
        const halves = [midPoint([ps[0], ps[1]]), midPoint([ps[1], ps[2]])], px = -uy / 11 * 8, py = ux / 11 * 8;
        spots = [...halves, ...halves.flatMap(([x, y]) => [[x + px, y + py], [x - px, y - py]])];
      }
      const w = c.t.numeral.length * 4.6 + 2;
      const spot = spots.find(([x, y]) => !taken.some((b) => overlaps(b, textBox(x, y, w, 9, rot))));
      if (!spot) continue;
      taken.push(textBox(spot[0], spot[1], w, 9, rot));
      const [x, y] = spot.map((n) => n.toFixed(1)), tr = rot ? ` transform="rotate(${-rot} ${x} ${y})"` : "";
      labels += `<text class="tri-label key" x="${x}" y="${y}"${tr}><title>${tip}</title>${c.t.numeral}</text>`;
    }
    return [shapes, labels];
  }
  function drawExquis() {
    const svg = q(".exquis-pads");
    const pads = padNotes(), { W, H, at } = padFrame(pads);
    // Rotation (clockwise), to match how the instrument sits: the pads turn, the names stay upright
    const rot = layout.rotation || 0, side = rot === 90 || rot === 270, M = ARROW_ROOM;
    const bw = side ? H : W, bh = side ? W : H;   // the pads' box, turned
    // The pitch arrow's strip: on the left when the arrow runs up or down the screen, on top when it runs across
    const arrowRot = (rot + pitchQuarter()) % 360, across = arrowRot === 90 || arrowRot === 270;
    const vw = across ? bw : bw + M, vh = across ? bh + M : bh;
    svg.setAttribute("viewBox", `0 0 ${vw.toFixed(0)} ${vh.toFixed(0)}`);
    const turn = { 0: "", 90: `translate(${H} 0) rotate(90)`, 180: `translate(${W} ${H}) rotate(180)`, 270: `translate(0 ${W}) rotate(270)` }[rot];
    // A view wider than tall (the pads turned sideways, or the tilted Tonnetz): the page may give it a wider column
    onShape(vw > vh);
    // A chord pointed at (song mode) has its own look, dashed in its own colour; the chord playing stays
    // underneath, faint, so the two are never confused
    const ch = viewChord(), hov = !!hoverChord, played = hov ? playedChord() : null;
    const tones = new Set(ch && ch.pcs ? ch.pcs : []);
    const rootPc = ch ? ch.root : null;
    const playedTones = new Set(played && played.pcs ? played.pcs : []), playedRoot = played ? played.root : null;
    const hv = hov ? " hover" : "";
    // Layers, bottom to top: the pads (scale tint), the sounding notes' fills, the chord's borders, the labels
    let html = "", fillHtml = "", ringHtml = "", labelHtml = "", padIndex = -1;
    for (const p of pads) {
      padIndex++;
      const [cx, cy] = at(p);
      const pc = Theory.pc(p.note);
      const isTonic = tonic !== null && scale.length > 0 && pc === tonic;
      let cls = "pad";
      const isAdded = !scale.includes(pc) && addedPcs().includes(pc);   // beside the scale: a plain pad, marked
      if (scale.includes(pc)) cls += altered.includes(pc) ? " scale altered" : " scale";
      else if (isAdded) cls += " added";
      if (isTonic) cls += " tonic";
      else if (pc === rootPc && tones.has(pc)) cls += ` root${hv}`;
      html += `<path class="${cls}" d="${hexPath(cx, cy, HEX - 1)}"><title>${noteName(p.note)}</title></path>`;
      const off = scale.length && !scale.includes(pc) ? " off" : "";   // a sounding note outside the scale: hatched
      fillHtml += `<path class="fill${off}" data-note="${p.note}" data-x="${cx.toFixed(1)}" data-y="${cy}" d="${hexPath(cx, cy, HEX - 1)}"/>`;
      // Inside to outside: the altered line, then the chord's border on the pad's edge (thick on the root, dotted
      // on a chord note outside the scale), kept clear of the next pad
      if (scale.includes(pc) && altered.includes(pc) || isAdded) {   // shown while the note is in the chord or sounding (updateFills)
        const inChord = tones.has(pc) || playedTones.has(pc);
        ringHtml += `<path class="alt-line${inChord ? " on" : ""}" data-pad="${padIndex}"${inChord ? ' data-chord="1"' : ""} d="${hexPath(cx, cy, HEX - 6)}"/>`;
      }
      const outside = scale.length && !scale.includes(pc) ? " outside" : "";
      const ring = (cls, isRoot) => `<path class="ring${cls}${outside}${isRoot ? " root" : ""}" d="${hexPath(cx, cy, isRoot ? HEX - 3 : HEX - 2)}"/>`;
      if (playedTones.has(pc)) ringHtml += ring(" faint", pc === playedRoot);
      if (tones.has(pc)) ringHtml += ring(hv, pc === rootPc);
      labelHtml += "<g>";   // one group per pad (empty without labels): a filled pad darkens its labels
      if (layout.labels !== "none") {
        const lc = pc === rootPc && tones.has(pc) ? `pad-label root${hv}` : tones.has(pc) ? `pad-label tone${hv}`
          : scale.length && !scale.includes(pc) ? "pad-label out" : "pad-label";
        const on = isTonic ? " on-tonic" : "";
        const tr = rot ? ` transform="rotate(${-rot} ${cx} ${cy})"` : "";
        const deg = tonic !== null && scale.length ? degreeName(pc) : null;   // the key's, not the chord's
        if (layout.labels === "both" && deg) {
          labelHtml += `<text class="${lc}${on}" x="${cx}" y="${cy - 4}"${tr}>${names[pc]}</text>`
            + `<text class="pad-degree${on}" x="${cx}" y="${cy + 8}"${tr}>${deg}</text>`;
        } else {
          labelHtml += `<text class="${lc}${on}" x="${cx}" y="${cy}"${tr}>${layout.labels === "degrees" && deg ? deg : names[pc]}</text>`;
        }
      }
      labelHtml += "</g>";
    }
    const stripes = "<defs>" + ["held", "left", "right"].map((c) => `<pattern id="off-${c}" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">`
      + `<rect class="off-a ${c}" width="6" height="6"/><rect class="off-b" width="2" height="6"/></pattern>`).join("") + "</defs>";
    const shift = across ? `translate(0 ${M})` : `translate(${M} 0)`;   // the pads, past the arrow
    const [triHtml, triLabels, drawn] = layout.tonnetz
      ? chordTriangles(ch, hv, pads, at, rot) : ["", "", null];
    // The key's chords lie on the pads, under the sounding notes and the chord's triangles
    const [keyHtml, keyLabels] = layout.tonnetz ? keyTriangles(pads, at, rot, drawn) : ["", ""];
    svg.innerHTML = `${stripes}${pitchArrow(arrowRot, across ? bw : bh)}<g transform="${shift}"><g transform="${turn}">${html}${keyHtml}${fillHtml}${ringHtml}${triHtml}`
      + `<g class="labels">${labelHtml}</g>${keyLabels}${triLabels}</g></g>`;
    const labelGroups = svg.querySelector(".labels").children;
    fillPads = [...svg.querySelectorAll(".fill")].map((el, i) => ({ el, label: labelGroups[i], note: Number(el.dataset.note),
      x: Number(el.dataset.x), y: Number(el.dataset.y), level: -1, hand: null, lit: false, alt: null, altChord: false, altOn: false }));
    const padNoteList = pads.map((p) => p.note);
    padSpan = { lo: Math.min(...padNoteList), hi: Math.max(...padNoteList) };
    for (const el of svg.querySelectorAll(".alt-line")) {
      const on = !!el.dataset.chord;
      Object.assign(fillPads[Number(el.dataset.pad)], { alt: el, altChord: on, altOn: on });
    }
    for (const [note, old] of chosenPad) {   // redrawn pads: keep each note on the same pad
      const pad = fillPads.find((g) => g.note === note && g.x === old.x && g.y === old.y);
      pad ? chosenPad.set(note, pad) : chosenPad.delete(note);
    }
    if (!focus.L.x) { focus.L = { x: W * 0.4, y: H * 0.7 }; focus.R = { x: W * 0.55, y: H * 0.4 }; }
    updateFills();
    showBaseInfo();
    updateLegend(ch);
  }
  // Which way pitch goes up on the pads, shown rather than told: an arrow in a strip beside them, from the lowest
  // pad's note to the highest. It points the main way pitch rises on the upright pads (up in the Exquis layout,
  // a half step per pad across against a 5th per two rows; right in the Tonnetz one, the other way round), so
  // it turns with the pads, a quarter more in the Tonnetz layout.
  const ARROW_ROOM = 24;
  function pitchQuarter() {   // clockwise from up: 0, 90, 180 or 270
    const { ur, ul } = PAD_LAYOUTS[layout.pads];
    const across = (ur - ul) / 2 / HALF, up = (ur + ul) / 2 / ROW;   // semitones per unit on screen
    return Math.abs(across) > Math.abs(up) ? (across > 0 ? 90 : 270) : up > 0 ? 0 : 180;
  }
  const padRange = () => { const ns = padNotes().map((p) => p.note); return [Math.min(...ns), Math.max(...ns)]; };
  // Pad 0, the instrument's bottom-left pad, by where it is on screen (the left end when the keyboard is tilted)
  const pad0Name = () => (PAD_LAYOUTS[layout.pads].turns ? "pad 0 (the left end; the Exquis's bottom-left pad)" : "the bottom-left pad");
  function arrowTip() {
    // The lowest and highest pads: pad 0 and the last one (60, or 59 with five pads at the bottom) in both layouts
    const pads = padNotes(), last = pads.length - 1, tilted = PAD_LAYOUTS[layout.pads].turns;
    const low = pads.reduce((a, b) => (b.note < a.note ? b : a)), high = pads.reduce((a, b) => (b.note > a.note ? b : a));
    const where = (p) => (p.id === 0 ? pad0Name() : p.id !== last ? `pad ${p.id}`
      : tilted ? `pad ${last} (the right end; the Exquis's top-right pad)` : "the top-right pad");
    return `Higher notes this way: ${noteName(low.note)} on ${where(low)} up to ${noteName(high.note)} on ${where(high)}.`
      + (lead ? " Laid out as on the keyboard, read from it (key on my Exquis): its own buttons move them."
        : !follow ? "" : layout.auto ? arrowNote() || " The pads follow the song." : " Placed by hand (follow the song is off).");
  }
  function pitchArrow(rot, len) {   // rot: the arrow's turn clockwise from up (pitchQuarter and the pads')
    const m = ARROW_ROOM / 2, [lowNote, highNote] = padRange();
    const at = (t, o = 0) => (rot === 90 || rot === 270 ? `${t},${m + o}` : `${m + o},${t}`);   // t runs along the strip
    const low = rot === 0 || rot === 270 ? len : 0, dir = low ? -1 : 1, high = len - low;
    const tip = high - dir * 18, [x1, y1] = at(low + dir * 18).split(","), [x2, y2] = at(tip - dir * 6).split(",");
    const name = (t, n) => { const [x, y] = at(t, 0).split(","); return `<text x="${x}" y="${Number(y) + 3}">${noteName(n)}</text>`; };
    const hitW = rot === 90 || rot === 270 ? `width="${len}" height="${ARROW_ROOM}"` : `width="${ARROW_ROOM}" height="${len}"`;
    return `<g class="pitch-arrow"><title>${arrowTip()}</title><rect class="hit" x="0" y="0" ${hitW}/>`
      + `<line x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}"/>`
      + `<polygon points="${at(tip)} ${at(tip - dir * 8, -4.5)} ${at(tip - dir * 8, 4.5)}"/>`
      + name(low + dir * 8, lowNote) + name(high - dir * 8, highNote) + "</g>";
  }
  // The legend names the song's own notes: its tonic, its altered notes (against plain major or natural
  // minor, the one with the scale's 3rd), the notes added beside the scale with their roles or the form of minor
  // they lean towards ("added G♯ (leading tone, as in harmonic minor)"), and the chord's root
  function updateLegend(ch) {
    const known = tonic !== null && scale.length > 0;
    q(".lg-tonic").innerHTML = known ? `tonic <i>${names[tonic]}</i>` : "tonic";
    const plain = scale.includes(Theory.up(tonic, Theory.TRIADS.maj[1])) ? "major" : "minor";   // a major 3rd up
    q(".lg-altered").style.display = known && altered.length ? "" : "none";
    q(".lg-altered").innerHTML = `altered <i>${altered.map((pc) => names[pc]).join(" ")}</i> (not in plain ${known ? names[tonic] : ""} ${plain})`;
    q(".lg-added").style.display = known && added.length ? "" : "none";
    q(".lg-added").innerHTML = `added <i>${added.map(([pc]) => names[pc]).join(" ")}</i> (${esc(Theory.addedWords(added, leans))})`;
    q(".lg-root").innerHTML = ch && ch.root !== null && ch.root !== undefined ? `root <i>${names[ch.root]}</i>` : "root";
  }

  // ---------- one pad per played note ----------
  // A note sits on one to three pads in the Exquis layout (it comes back 3.5 pads left and a row up), on one only
  // in the tilted Tonnetz. Each sounding note is
  // shown on one of them: the pad nearest to where that hand has been playing (a "focus" that
  // follows the chosen pads), kept for as long as the note sounds. Its other pads fill faintly.
  const chosenPad = new Map();        // MIDI note → filled pad, while the note sounds
  const focus = { L: { x: 0, y: 0 }, R: { x: 0, y: 0 } };
  function choosePads() {
    for (const note of [...chosenPad.keys()]) if (!held.has(note)) chosenPad.delete(note);
    const fresh = [...held.keys()].filter((n) => !chosenPad.has(n)).sort((a, b) => a - b);
    for (const note of fresh) {
      const f = focus[heldHand.get(note) || "R"];
      const pads = fillPads.filter((g) => g.note === note);
      if (!pads.length) continue;
      const pad = pads.reduce((a, b) => (Math.hypot(a.x - f.x, a.y - f.y) <= Math.hypot(b.x - f.x, b.y - f.y) ? a : b));
      chosenPad.set(note, pad);
      f.x += 0.3 * (pad.x - f.x); f.y += 0.3 * (pad.y - f.y);
    }
  }
  function updateFills() {
    choosePads();
    for (const g of fillPads) {
      let lv = held.get(g.note) || 0;
      const main = layout.unisons === "all" || chosenPad.get(g.note) === g;
      if (!main) lv *= 0.25;   // the same note on another pad: faint
      const hand = colourHands ? heldHand.get(g.note) || null : null;
      if (g.alt) {   // an altered note's line, while it's in the chord or sounding on this pad
        const on = g.altChord || (main && lv > 0.05);
        if (on !== g.altOn) { g.altOn = on; g.alt.classList.toggle("on", on); }
      }
      if (Math.abs(lv - g.level) < 0.04 && hand === g.hand) continue;   // fades update in 0.04 steps
      g.level = lv;
      g.el.style.opacity = lv.toFixed(2);
      // Dark labels on a filled pad (held notes included, so they don't switch while the fill dims),
      // the pad's own colours on a faint one
      const lit = main && lv >= 0.3;
      if (lit !== g.lit) { g.lit = lit; g.label.classList.toggle("lit", lit); }
      if (hand !== g.hand) {   // a note outside the scale keeps its stripes, in the hand's colour
        g.hand = hand;
        g.el.style.fill = g.el.classList.contains("off") ? (hand ? `url(#off-${hand === "L" ? "left" : "right"})` : "")
          : hand ? handColour(hand) : "";
      }
    }
    updateOctaveButtons();
  }
  // As on the instrument: a note sounding below the lowest pad lights the octave-down button in green, one above
  // the highest the octave-up button, until it ends. Notes between the two are on a pad, but for the few semitones
  // the tilted Tonnetz leaves out: no button lights for those
  function updateOctaveButtons() {
    let below = false, above = false;
    for (const [note, lv] of held) if (lv > 0.05) { below ||= note < padSpan.lo; above ||= note > padSpan.hi; }
    for (const [side, by, on] of [["below", -12, below], ["above", 12, above]]) {
      if (offPads[side] === on) continue;
      offPads[side] = on;
      const b = q(`.pad-bar button[data-move="base"][data-by="${by}"]`);
      if (!b) continue;
      b.classList.toggle("reach", on);
      const plain = b.title.split(REACH_NOTE)[0];   // the move's own tooltip (updateMoveButtons)
      b.title = on ? `${plain}${REACH_NOTE}a note sounding ${side} the pads, which this brings on` : plain;
    }
  }
  // ---------- pad 0: placed by the page (following the song) or by hand ----------
  function setBase(base) {
    if (base === layout.base) return;
    layout.base = base;
    store.set("base", layout.base);
    q('[name="base-note"]').value = String(Theory.pc(layout.base)); q('[name="base-oct"]').value = String(Theory.octave(layout.base));
    drawExquis();
    onMove(base, "page");
  }
  function showBaseInfo() {
    const t = q(".exquis-pads .pitch-arrow title");
    if (t) t.textContent = arrowTip();
    q(".pad-bar").style.setProperty("--turn", `${layout.rotation || 0}deg`);
    q('[name="base-note"]').disabled = q('[name="base-oct"]').disabled = !!lead || (follow && layout.auto);
    // What the keyboard decides while it leads (followDevice) can't be changed here meanwhile
    for (const el of root.querySelectorAll('[name="bottom"], [name="pad-layout"], [name="base-auto"], .pad-bar [data-move="base"], '
      + '.pad-bar [data-move="follow"], .pad-bar [data-move="layout"]')) el.disabled = !!lead;
    if (follow) q('[data-move="follow"]').setAttribute("aria-pressed", String(layout.auto));
    updateMoveButtons();
  }
  // The move buttons under the pads: each arrow points the way the notes go, to the nearest pad that far in the
  // note layout (the bottom-left pad going up moves the notes down), and its tip says so
  const MOVE_NAME = { 12: "an octave", 7: "a 5th", 4: "a major 3rd", 3: "a minor 3rd", 1: "a semitone" };
  let movesFor = null;   // the note layout the buttons were set for
  function padWay([dx, dr]) {   // a move in words, from [half pads right, rows up]
    const count = (k, one) => `${k} ${one}${k === 1 ? "" : "s"}`;
    const h = dx > 0 ? "right" : "left", v = dr > 0 ? "up" : "down", pads = Math.abs(dx) / 2, rows = Math.abs(dr);
    if (!dr) return `${count(pads, "pad")} ${h}`;
    if (!dx) return `${count(rows, "row")} ${v}`;
    if (Math.abs(dx) === rows) return `${count(rows, "pad")} ${v}-${h}`;
    return `${count(rows, "row")} ${v} and ${count(pads, "pad")} ${h}`;
  }
  function updateMoveButtons() {
    if (movesFor === layout.pads) return;
    movesFor = layout.pads;
    for (const b of root.querySelectorAll('.pad-bar button[data-move="base"]')) {
      const by = Number(b.dataset.by), step = padStep(-by), k = Math.abs(by);
      const angle = Math.round(Math.atan2(-step[1] * ROW || 0, step[0] * HALF) * 180 / Math.PI);
      b.querySelector(".dir").style.setProperty("--a", `${angle}deg`);
      b.title = `The notes move ${padWay(step)} (${MOVE_NAME[k]}): ${pad0Name()} goes ${k} semitone${k === 1 ? "" : "s"} ${by > 0 ? "up" : "down"}`;
      b.classList.remove("reach");
    }
    offPads.below = offPads.above = false;   // the tooltips are new: light the octave buttons again
    updateOctaveButtons();
  }
  function showSettings() {   // the menus as the settings are: at the start, and when the keyboard leads or stops
    q('[name="base-note"]').value = String(Theory.pc(layout.base));
    q('[name="base-oct"]').value = String(Theory.octave(layout.base));
    q('[name="bottom"]').value = String(layout.bottom);
    q('[name="labels"]').value = layout.labels;
    q('[name="rotation"]').value = String(layout.rotation);
    if (follow) q('[name="base-auto"]').checked = layout.auto;
    q('[name="unisons"]').value = layout.unisons;
    q('[data-move="tonnetz"]').setAttribute("aria-pressed", String(layout.tonnetz));
    q('[name="pad-layout"]').value = layout.pads;
    q('[data-move="layout"]').setAttribute("aria-pressed", String(layout.pads === "tonnetz"));
  }
  function initSettings() {
    const bn = q('[name="base-note"]'), bo = q('[name="base-oct"]');
    bn.innerHTML = SHARPS.map((n, i) => `<option value="${i}">${n}</option>`).join("");
    bo.innerHTML = [0, 1, 2, 3, 4, 5].map((o) => `<option value="${o}">${o}</option>`).join("");
    showSettings();
    const apply = () => {
      const wasAuto = layout.auto, wasPads = layout.pads, wasBase = layout.base;
      layout.base = (Number(bo.value) + 1) * 12 + Number(bn.value);
      layout.bottom = Number(q('[name="bottom"]').value);
      layout.labels = q('[name="labels"]').value;
      layout.rotation = Number(q('[name="rotation"]').value);
      if (follow) layout.auto = q('[name="base-auto"]').checked;
      layout.unisons = q('[name="unisons"]').value;
      layout.pads = q('[name="pad-layout"]').value;
      q('[data-move="layout"]').setAttribute("aria-pressed", String(layout.pads === "tonnetz"));
      const own = lead || layout;   // while the keyboard leads, what it decides is not the user's to keep
      store.set("base", own.base); store.set("bottom", own.bottom); store.set("labels", layout.labels);
      store.set("rotation", layout.rotation); store.set("unisons", layout.unisons);
      store.set("padLayout", own.pads);
      if (follow) store.set("baseAuto", own.auto);   // a page without it never changes it
      drawExquis();
      // Placed again when following the song is turned on or the notes change pads; other settings leave them
      onSettings(follow && layout.auto && (!wasAuto || layout.pads !== wasPads));
      if (layout.base !== wasBase) onMove(layout.base, "hand");
    };
    [bn, bo, q('[name="bottom"]'), q('[name="labels"]'), q('[name="rotation"]'), q('[name="base-auto"]'), q('[name="unisons"]'), q('[name="pad-layout"]')]
      .forEach((el) => { if (el) el.onchange = apply; });
    q(".gear").onclick = () => q(".settings").classList.toggle("open");
    // The buttons under the pads, as on the instrument: the notes moved on the pads by an octave, a 5th, a major
    // or a minor 3rd or a semitone, the way the arrow points (they stop following the song), a quarter turn left
    // or right, and back to following the song
    q(".pad-bar").onclick = (e) => {
      const b = e.target.closest("button[data-move]");
      if (!b) return;
      const by = Number(b.dataset.by);
      if (b.dataset.move === "turn") q('[name="rotation"]').value = String((layout.rotation + by + 360) % 360);
      else if (b.dataset.move === "follow") q('[name="base-auto"]').checked = !layout.auto;
      else if (b.dataset.move === "layout") q('[name="pad-layout"]').value = layout.pads === "tonnetz" ? "exquis" : "tonnetz";
      else if (b.dataset.move === "tonnetz") {
        layout.tonnetz = !layout.tonnetz;
        store.set("tonnetz", layout.tonnetz);
        b.setAttribute("aria-pressed", String(layout.tonnetz));
        drawExquis();
        onSettings(false);
        return;
      } else {
        const base = Math.max(12, Math.min(83, layout.base + by));   // the menus' range: C0 to B5
        bn.value = String(Theory.pc(base)); bo.value = String(Theory.octave(base));
        if (follow) q('[name="base-auto"]').checked = false;
      }
      apply();
    };
  }

  // ---------- the keyboard's own layout ----------
  // While the panel shows the page's key on the keyboard ("key on my Exquis"), its link reads the keyboard's note on
  // each pad and the panel hands them here (followDevice), so that the pads here and there hold the same notes. The page's note layout that
  // gives every one of them from pad 0's (with the device's bottom row of 6) is taken, with pad 0's note: the keyboard
  // leads. Its slot, its transpose and its octave buttons move pad 0, so following the song stops meanwhile, and the
  // settings it decides are greyed out (showBaseInfo); the rotation, the labels and the rest stay the user's. What it
  // decides is never stored: the user's own settings come back when it stops leading (followDevice(null): the switch
  // off, the device gone) and when it holds a layout the page doesn't draw (a drum layout, other steps), which a note
  // under the buttons says, with its steps. Drawn again only when a setting changed.
  const LED = ["pads", "base", "bottom", "auto"];   // the settings the keyboard decides
  const DEVICE_BOTTOM = 6;   // the instrument's bottom row: 6 pads, so pad 6 is up-right of pad 0 and up-left of pad 1
  const LAYOUT_NAME = { exquis: "the Exquis layout", tonnetz: "the tilted Tonnetz" };
  let lead = null;           // while the keyboard leads: the user's own settings, to put back
  // The settings that put the keyboard's notes (pad 0 to 60, as the device numbers them) on the same pads, or null
  function deviceLayout(notes) {
    const pads = Object.keys(PAD_LAYOUTS).find((name) => {
      const got = padNotes({ pads: name, base: notes[0], bottom: DEVICE_BOTTOM });
      return got.length === notes.length && got.every((p) => p.note === notes[p.id]);
    });
    return pads ? { pads, base: notes[0], bottom: DEVICE_BOTTOM, auto: false } : null;
  }
  function followDevice(notes) {
    const got = notes ? deviceLayout(notes) : null;
    const step = (from, to, way) => `${notes[to] < notes[from] ? "" : "+"}${notes[to] - notes[from]} ${way}`;
    const text = !notes ? "" : got ? `Laid out as on the keyboard: ${LAYOUT_NAME[got.pads]}, pad 0 on ${noteName(got.base)}.`
      : `The keyboard's layout isn't one the page draws: ${step(0, 1, "right")}, ${step(0, DEVICE_BOTTOM, "up-right")}, `
        + `${step(1, DEVICE_BOTTOM, "up-left")} from pad 0. The pads keep the page's settings.`;
    const note = q(".device-note");
    if (note && note.textContent !== text) { note.textContent = text; note.hidden = !text; }
    const want = got || lead, led = !!lead;
    if (!want) return;   // not leading, and nothing to take
    if (!got) lead = null;
    else if (!lead) lead = Object.fromEntries(LED.map((k) => [k, layout[k]]));
    if (led === !!lead && LED.every((k) => layout[k] === want[k])) return;
    const wasBase = layout.base;
    Object.assign(layout, want);
    showSettings();
    drawExquis();
    if (layout.base !== wasBase) onMove(layout.base, "keyboard");
  }

  // ---------- the view, set up ----------
  initSettings();
  return {
    layout, draw: drawExquis, setBase, showBaseInfo, padNotes, followDevice,
    setKey(k) {
      names = k.names || SHARPS; tonic = k.tonic ?? null; scale = k.scale || []; altered = k.altered || [];
      added = k.added || []; leans = k.leans || null; keyLabel = k.label || "–";
    },
    setChord(c, pointed = null) { chord = c; hoverChord = pointed; },
    setHeld(notes, hands, byHand) { held = notes; heldHand = hands; colourHands = byHand; updateFills(); },
    reset() { tonic = null; scale = []; altered = []; added = []; leans = null; held = new Map(); heldHand = new Map(); chosenPad.clear(); },
    setHands(on) { q(".legend").classList.toggle("hands-on", on); },
    // For scripts/page_test.js: the drawing's parts, the chord triangle's last place forgotten, notes put on pads
    parts: { padFrame, chordTriangles, keyTriads, keyChords, keyTriangles, degreeName, degreeNumeral, PAD_LAYOUTS, HALF, ROW,
      resetAnchor() { triAnchor = null; },
      play(ns) { chosenPad.clear(); for (const p of ns) chosenPad.set(p.note, p); } },
  };
}
