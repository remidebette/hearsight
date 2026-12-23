/* The browser's music theory (hearsight/webui/theory.js) next to tonal's (the npm package, MIT; a test-only
   dependency, never loaded by a page), on its 12-note tables: a second opinion, as scripts/theory_libs_test.py is
   with music21 and pychord for the Python. Ours stays the reference: theory.js is the copy of the Python and of the
   Lean spec (scripts/theory_js_test.py), and where the two differ by convention this file says so instead of
   changing ours. Run by `npm test` (Vitest), part of the quick checks' `npm` (scripts/npm_test.py).

   What is compared, every case of each:
     triads      chordNotes of the 48 triads (12 roots, 4 kinds) against Chord.getChord's notes, as pitch classes;
                 chordName with sharps against tonal's symbol and against Chord.detect of the same notes (its first
                 answer, the root position)
     major       MAJOR against the C major scale's intervals in half steps
     modes       each of the seven modes' steps against Mode.get's intervals, its chords' kinds against Mode.triads,
                 and modeChords on the 12 home notes against Mode.triads on that tonic (roots and kinds)
     degrees     degree of each note of each mode against the mode's interval names (3m: ♭3, 4A: ♯4, 5d: ♭5)
     numerals    numeral of each chord of each mode on the 12 tonics (the tonic spelled as our key names it)
                 against Progression.toRomanNumerals of tonal's chord names; the 48 triads on each of the 12 roots in
                 C major (outside the scale too: the root spelled as C major's names spell it)
     keys        the names of the 84 keys' scale notes (NAMES, 7 modes on 12 tonics) against Scale.get's spelling
                 of the same scale on the tonic as we spell it: equal but for the KNOWN differences below

   Conventions that differ, not compared as such (each normalised before the comparison):
     - accidentals: ours ♯ and ♭, tonal's # and b;
     - a major triad's name: ours C, tonal's symbol CM (the M its type's first alias; its Mode.triads writes C);
     - numerals: ours give the quality by case and a sign (ii, vii°, ♭VI+: the Python's theory.numeral), tonal's
       are upper case with the chord's own symbol (IIm, VIIdim, bVI+): the degree and the accidental are compared,
       and the quality read from each;
     - spelling: ours is one row of 12 names per key (the Python's scales.spell on the key signature of the major
       key with the same notes), tonal spells each scale on its seven letters: see KNOWN.

   Limits: tonal knows 12 notes to the octave only (its pitch-class sets are 12 bits), so a clock of 24 has no second
   opinion here; triads only, as theory.js. */
import { describe, expect, test } from "vitest";
import { Chord, Mode, Note, Progression, Scale } from "tonal";
import * as Theory from "../hearsight/webui/theory.js";

const plain = (name) => name.replace(/♯/g, "#").replace(/♭/g, "b");
const TYPE = { maj: "major", min: "minor", dim: "diminished", aug: "augmented" };
const TONAL_MODE = { Locrian: "locrian", Phrygian: "phrygian", minor: "aeolian", Dorian: "dorian",
  Mixolydian: "mixolydian", major: "ionian", Lydian: "lydian" };
const ROOTS = [...Array(Theory.N).keys()];
// A tonal chord symbol's kind: "", "M" major; "m"; "dim"; "aug" or "+"
const KIND_OF = { "": "maj", M: "maj", m: "min", dim: "dim", aug: "aug", "+": "aug" };
// [accidentals, roman number, kind] of a numeral: ours (case and sign) and tonal's (upper case and symbol)
function ourNumeral(n) {
  const [, acc, roman, sign] = n.match(/^([♭♯]*)([ivxIVX]+)(°|\+)?$/);
  const kind = sign === "°" ? "dim" : sign === "+" ? "aug" : roman === roman.toUpperCase() ? "maj" : "min";
  return [plain(acc), roman.toUpperCase(), kind];
}
function tonalNumeral(n) {
  const [, acc, roman, symbol] = n.match(/^([b#]*)([IVX]+)(.*)$/);
  return [acc, roman, KIND_OF[symbol]];
}

// Where our key names and tonal's spelling of the same scale differ, each with its reason: "<tonic> <mode>: <the
// scale degree's name, ours> / <tonal's>". A new difference fails, and so does one that no longer occurs.
const SIX_FLATS = "the key of six flats (G♭ major's notes) names C♭ B: the Python's 12-name rows have no C♭";
const KNOWN = {
  "Gb major: B / Cb": SIX_FLATS, "Db Mixolydian: B / Cb": SIX_FLATS, "Ab Dorian: B / Cb": SIX_FLATS,
  "Eb minor: B / Cb": SIX_FLATS, "Bb Phrygian: B / Cb": SIX_FLATS, "F Locrian: B / Cb": SIX_FLATS,
  ...Object.fromEntries(["Db / C#", "Eb / D#", "F / E#", "Gb / F#", "Ab / G#", "Bb / A#"].map((d) => [`B Lydian: ${d}`,
    "B Lydian is G♭ major's notes from its fourth, written with that key's six flats (its tonic B, not C♭); tonal "
    + "spells it on B's letters, with sharps"])),
};

describe("theory.js next to tonal, 12 notes to the octave", () => {
  test("triads: the notes of the 48", () => {
    for (const r of ROOTS) for (const k of Theory.KINDS) {
      expect(Theory.chordNotes(r, k), `${Theory.SHARPS[r]} ${k}`)
        .toEqual(Chord.getChord(TYPE[k], plain(Theory.SHARPS[r])).notes.map(Note.chroma));
    }
  });

  test("triads: the names of the 48", () => {
    for (const r of ROOTS) for (const k of Theory.KINDS) {
      const ours = plain(Theory.chordName(Theory.SHARPS, r, k)), major = (s) => s.replace(/M$/, "");
      expect(ours).toBe(major(Chord.getChord(TYPE[k], plain(Theory.SHARPS[r])).symbol));
      const notes = Theory.chordNotes(r, k).map((x) => plain(Theory.SHARPS[x]));
      expect(ours, notes.join(" ")).toBe(major(Chord.detect(notes)[0]));
    }
  });

  test("the major scale", () => {
    expect(Theory.MAJOR).toEqual(Scale.get("C major").intervals.map((i) => Note.chroma(Note.transpose("C", i))));
  });

  test("the seven modes: steps, chords, chords on each home note", () => {
    expect(Theory.MODES.map((m) => m.name).sort()).toEqual(Object.keys(TONAL_MODE).sort());
    for (const m of Theory.MODES) {
      const tm = Mode.get(TONAL_MODE[m.name]);
      expect(m.steps, m.name).toEqual(tm.intervals.map((i) => Note.chroma(Note.transpose("C", i))));
      for (const home of ROOTS) {
        const theirs = Mode.triads(TONAL_MODE[m.name], plain(Theory.SHARPS[home])).map((name) => {
          const c = Chord.get(name);
          return [Note.chroma(c.tonic), KIND_OF[name.slice(c.tonic.length)]];
        });
        expect(Theory.modeChords(home, m.name), `${Theory.SHARPS[home]} ${m.name}`).toEqual(theirs);
      }
    }
  });

  test("the degrees of each mode's notes", () => {
    for (const m of Theory.MODES) {
      const theirs = Mode.get(TONAL_MODE[m.name]).intervals.map((i) => {
        const [, number, quality] = i.match(/^(\d+)([PMmdA])$/);
        return ({ m: "♭", d: "♭", A: "♯" }[quality] || "") + number;
      });
      expect(m.steps.map((d) => Theory.degree(d, 0, m.steps)), m.name).toEqual(theirs);
    }
  });

  test("numerals: each mode's chords on the 12 tonics", () => {
    for (const m of Theory.MODES) for (const t of ROOTS) {
      const tonic = plain(Theory.NAMES[m.name][t][t]), scale = m.steps.map((d) => Theory.up(t, d));
      const ours = Theory.modeChords(t, m.name).map(([r, k]) => ourNumeral(Theory.numeral(r, k, t, scale)));
      const theirs = Progression.toRomanNumerals(tonic, Mode.triads(TONAL_MODE[m.name], tonic)).map(tonalNumeral);
      expect(ours, `${tonic} ${m.name}`).toEqual(theirs);
    }
  });

  test("numerals: the 48 triads in C major, outside the scale too", () => {
    const names = Theory.NAMES.major[0];
    for (const r of ROOTS) for (const k of Theory.KINDS) {
      const chord = plain(Theory.chordNames([r, Theory.TABLES.quality[k]], 0, Theory.MAJOR, names)[r]) + { maj: "", min: "m", dim: "dim", aug: "aug" }[k];
      expect(ourNumeral(Theory.numeral(r, k, 0, Theory.MAJOR)), chord)
        .toEqual(tonalNumeral(Progression.toRomanNumerals("C", [chord])[0]));
    }
  });

  test("the 84 keys' names of their scale notes, but for KNOWN", () => {
    const differ = {};
    for (const m of Theory.MODES) for (const t of ROOTS) {
      const names = Theory.NAMES[m.name][t], tonic = plain(names[t]);
      const theirs = Scale.get(`${tonic} ${TONAL_MODE[m.name]}`).notes;
      m.steps.forEach((d, i) => {
        const ours = plain(names[Theory.up(t, d)]);
        if (ours !== theirs[i]) differ[`${tonic} ${m.name}: ${ours} / ${theirs[i]}`] = KNOWN[`${tonic} ${m.name}: ${ours} / ${theirs[i]}`] || "not known";
        else expect(Note.chroma(theirs[i])).toBe(Theory.up(t, d));
      });
    }
    expect(differ).toEqual(KNOWN);
  });
});
