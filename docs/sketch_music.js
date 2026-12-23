// ---------------------------------------------------------------- the sketch (pure functions, run in Node by
// scripts/sketch_page_test.py)
// A sketch is a key (tonic, minor), a tempo and up to 24 chords (a twelve-bar form with its two-fives has 20), none when it is started
// from nothing, two at least to make a loop, each {root, q, bass, bars}: its root and bass as pitch
// classes (bass null: the root), its quality as hearsight/webui/theory.js's tables write it ("", "m", "7", "maj7"...)
// and its length in bars. Every rule of music is Theory's (T): the qualities' notes, the chords' names (shapeName) and
// numerals (keyChord, numeral), the flips (flip), the short name of a move (changeLabel), the voices that move
// (voices), strong and weak moves, the shape, the modes that fit and a loop read in a mode, the key's chords, the three
// orders and the pairings (reorderings, rootPairings), the steps of another progression (variationOptions, Apply,
// Words), the ladder of a loop jazzed up (jazzLadder), a chord's guide tones and tensions (guideTones, keyTensions),
// how far a chord is borrowed (borrowingNotes), the chords two keys share (sharedChords), the pairs of sections and the
// blues forms (SECTION_PAIRS, BLUES_FORMS), the reading of typed names (typedChart, readChordName). What is the page's
// own: which intention a suggestion is listed under (tries), the lengths of the chords a two-five adds (ladder), which
// keys a second section is offered in and through which pivot (otherSections), the voicing (the bass low,
// the other notes each at one pitch, as the guides' figures play them), the drawing of the map (from Theory's Tonnetz
// pad layout, padNote), which copy of a chord the path takes, the line of text a sketch is written as, the edits and
// the kept list. Limits: the shape is read for four chords of the same length (theory.js's shape takes one root a
// slot); the modes' reading for triads only; a chord of a quality the shapes do not list (6/9, 7♭9...) gets its
// triad's numeral, its quality after it.
function sketchMusic(T) {
  "use strict";
  const Q = T.TABLES.qualities, VT = T.TABLES.variations;
  // Bars a chord may last: beside a song's usual length, those that at least a fifth of the Billboard songs play (scripts/chord_length_count.py)
  const LENGTHS = [0.25, 0.5, 1, 2, 3, 4], HALF = 0.5;
  const LOOP = 2, MAX = 24, BEATS = 4;    // chords in a loop, at least (fewer: one being started) and at most; beats a bar
  const TEMPO = { low: 40, high: 200, start: 120 };
  const START = "C Am F G";                                       // the made-up loop a first visit starts with
  const MODES = ["major", "minor"];
  const VOICE = { bass: 36, upper: 55, from: 7 };   // MIDI: the bass from C2; the other notes from G3 (pitch class 7) to F♯4
  // the words in the page's language (Util.t); none where Node runs this function alone: the English
  const t = typeof Util === "object" ? Util.t : (s, v) => (v ? s.replace(/\{(\w+)\}/g, (m, k) => String(v[k])) : s);

  // ---- chords
  const chord = (root, q, bass = null, bars = 1) => ({ root, q, bass, bars });
  const sameChord = (a, b) => a.root === b.root && a.q === b.q && a.bass === b.bass;
  const sortedText = (xs) => [...xs].sort((a, b) => a - b).join();
  // The triad a quality is (its notes exactly a triad's), or null; the triad it holds (the first kind, Theory.KINDS'
  // order, whose notes it has), for the numeral of a quality the shapes do not list
  const kindOf = (q) => T.KINDS.find((k) => sortedText(T.TRIADS[k]) === sortedText(Q[q].tones)) || null;
  const triadIn = (q) => T.KINDS.find((k) => T.TRIADS[k].every((d) => Q[q].tones.includes(d))) || null;
  const tonesOf = (c) => Q[c.q].tones.map((d) => T.up(c.root, d));
  const notesOf = (c) => [...new Set([c.bass === null ? c.root : c.bass, ...tonesOf(c)])];   // the bass first
  // [root, kind] of a triad with no bass of its own outside it, else null; of a major or minor one only (flips)
  const triadOf = (c) => {
    const k = kindOf(c.q);
    return k && (c.bass === null || tonesOf(c).includes(c.bass)) ? [c.root, k] : null;
  };
  const flipOf = (c) => { const t = triadOf(c); return t && (t[1] === "maj" || t[1] === "min") ? t : null; };
  const midisOf = (c) => [VOICE.bass + (c.bass === null ? c.root : c.bass), ...tonesOf(c).map((p) => VOICE.upper + T.between(VOICE.from, p))];
  // Smooth voice leading: keep each bass in the bass register, move each upper tone to the nearest octave around the
  // previous chord's upper voices (clamped to a comfortable keyboard range, MIDI 48..79)
  function nearestPitch(pc, target) {
    const low = 48, high = 79;
    let best = null, bestDist = Infinity;
    for (let m = low; m <= high; m++) {
      if (T.pc(m) !== pc) continue;
      const d = Math.abs(m - target);
      if (d < bestDist) { bestDist = d; best = m; }
    }
    return best === null ? VOICE.upper + T.between(VOICE.from, pc) : best;
  }
  // `tones(c)`: the notes above the bass (all the chord's; its guide tones only, guideMidis)
  function voiceLedMidis(chords, tones = tonesOf) {
    const out = [];
    let prevUpper = null;
    for (const c of chords) {
      const bass = VOICE.bass + (c.bass === null ? c.root : c.bass);
      if (!prevUpper) {
        const m = [bass, ...tones(c).map((p) => VOICE.upper + T.between(VOICE.from, p))];
        prevUpper = m.slice(1);
        out.push(m);
        continue;
      }
      const center = prevUpper.reduce((a, b) => a + b, 0) / prevUpper.length;
      const upper = tones(c).map((p) => nearestPitch(p, center)).sort((a, b) => a - b);
      prevUpper = upper;
      out.push([bass, ...upper]);
    }
    return out;
  }
  // Convert held MIDI notes to a chord using GuideExquis's event detail ({root, shape}) when provided, else Theory's qualities table
  function midisToChord(midis, detail = null) {
    const uniq = [...new Set(midis.filter((m) => Number.isFinite(m)))].sort((a, b) => a - b);
    if (!uniq.length) return null;
    const bassPc = T.pc(uniq[0]);
    if (detail && typeof detail.root === "number" && typeof detail.shape === "string" && detail.shape in Q) {
      return chord(detail.root, detail.shape, detail.root === bassPc ? null : bassPc, 1);
    }
    const pcs = [...new Set(uniq.map((m) => T.pc(m)))];
    if (pcs.length < 2) return null;
    const pcsKey = sortedText(pcs);
    const qualities = Object.keys(Q);
    const roots = [bassPc, ...pcs.filter((p) => p !== bassPc)];
    for (const root of roots) {
      for (const q of qualities) {
        const qKey = sortedText(Q[q].tones.map((d) => T.up(root, d)));
        if (qKey === pcsKey) return chord(root, q, root === bassPc ? null : bassPc, 1);
      }
    }
    return null;
  }
  // Standard MIDI File (Format 0, single track, 480 PPQ) as a Uint8Array — zero dependencies, works offline
  function vlq(n) {
    const bytes = [n & 0x7f];
    let v = n >>> 7;
    while (v > 0) { bytes.unshift((v & 0x7f) | 0x80); v >>>= 7; }
    return bytes;
  }
  // Playback / export feel patterns (fractions of a chord's length):
  //   block  single sustained chord (default)
  //   pulse  steady quarter-chord hits per bar with anchored bass on beat 1
  //   comp   light syncopated groove, each bar (beat 1 full + bass, beat 2.5 push, beat 4 pickup)
  // and three counted in the beats of the bar, `from` the beat the chord starts on (0 to 3), the bass where the chord starts
  // and on each beat 1 (Open Music Theory, version 2, "Swing Rhythms", pp. 526-529, the first eighth about twice the second, more or less with the
  // player and the tempo, and "Drumbeats", pp. 1187-1199, the kick on 1 and 3, the backbeat on 2 and 4). The name
  // shuffle, the chords put on those beats and how long each strike lasts are our choice:
  //   eighths   the chord on every eighth, all the same length
  //   shuffle   the same two strikes a beat, the first twice as long as the second (SWING)
  //   backbeat  the bass on beats 1 and 3, the chord on 2 and 4; a chord starting on 2 or 4, or lasting one beat, is struck whole
  const FEELS = ["block", "pulse", "comp", "eighths", "shuffle", "backbeat"], SWING = 2 / 3;
  function feelEvents(c, len, notes, feel = "block", from = 0) {
    const bass = notes.slice(0, 1), upper = notes.slice(1);
    const beats = Math.round(c.bars * BEATS), beat = len / beats, some = upper.length ? upper : notes;
    const first = (i) => i === 0 || (from + i) % BEATS === 0;
    if (feel === "eighths" || feel === "shuffle") {
      const second = feel === "shuffle" ? SWING : 1 / 2;
      return Array.from({ length: beats }, (_, i) => [
        { at: i * beat, dur: second * beat * 0.88, midis: first(i) ? notes : some, bassHit: first(i) },
        { at: (i + second) * beat, dur: (1 - second) * beat * 0.88, midis: some, bassHit: false },
      ]).flat();
    }
    if (feel === "backbeat") {
      return Array.from({ length: beats }, (_, i) => {
        const back = (from + i) % 2 === 1, whole = beats === 1 || (i === 0 && back);
        return { at: i * beat, dur: beat * (back ? 0.5 : 0.88), midis: whole ? notes : back ? some : bass, bassHit: whole || !back };
      });
    }
    if (feel === "pulse" && c.bars >= 0.5) {
      const steps = Math.max(2, Math.round(c.bars * BEATS));
      const step = len / steps;
      return Array.from({ length: steps }, (_, i) => ({
        at: i * step,
        dur: step * 0.88,
        midis: i === 0 ? notes : upper.length ? upper : notes,
        bassHit: i === 0,
      }));
    }
    if (feel === "comp" && c.bars >= 0.5) {
      const hits = [
        { f: 0, d: 0.34, full: true },
        { f: 0.375, d: 0.34, full: false },
        { f: 0.75, d: 0.22, full: false },
      ];
      const bars = Math.max(1, Math.round(c.bars)), bar = len / bars;
      return Array.from({ length: bars }, (_, b) => hits.map((h) => ({
        at: (b + h.f) * bar,
        dur: h.d * bar,
        midis: h.full || !upper.length ? notes : upper,
        bassHit: h.full,
      }))).flat();
    }
    return [{ at: 0, dur: len, midis: notes, bassHit: true }];
  }
  function midiFile(st, opts = {}) {
    const ppq = 480;
    const seq = opts.chords || st.chords || [];
    const feel = FEELS.includes(opts.feel) ? opts.feel : "block";
    const voicings = opts.voiceLead ? voiceLedMidis(seq) : opts.voicings || drawnMidis(st, seq);
    const events = [];
    const tempoChanges = [];
    let cursor = 0, from = 0;
    let curTempo = null;
    for (let i = 0; i < seq.length; i++) {
      const t = Math.max(TEMPO.low, Math.min(TEMPO.high, seq[i]._tempo || st.tempo || TEMPO.start));
      if (t !== curTempo) {
        tempoChanges.push({ tick: cursor, tempo: t });
        curTempo = t;
      }
      const lenTicks = Math.max(1, Math.round(seq[i].bars * BEATS * ppq));
      const hits = feelEvents(seq[i], lenTicks, voicings[i], feel, from);
      for (const h of hits) {
        const start = Math.round(cursor + h.at);
        const end = Math.max(start + 1, Math.round(cursor + h.at + h.dur));
        h.midis.forEach((m, j) => {
          const note = Math.max(0, Math.min(127, Math.round(m)));
          const vel = h.bassHit && j === 0 ? 98 : 78;
          events.push({ tick: start, kind: 2, on: true, note, vel });
          events.push({ tick: end, kind: 1, on: false, note, vel: 0 });
        });
      }
      cursor += lenTicks;
      from = (from + seq[i].bars * BEATS) % BEATS;
    }
    for (const tc of tempoChanges) {
      events.push({ tick: tc.tick, kind: 0, tempo: tc.tempo });
    }
    events.sort((a, b) => a.tick - b.tick || a.kind - b.kind);
    const track = [];
    let lastTick = 0;
    for (const ev of events) {
      if (ev.kind === 0) {
        const usPerBeat = Math.round(60000000 / ev.tempo);
        track.push(...vlq(ev.tick - lastTick), 0xff, 0x51, 0x03, (usPerBeat >>> 16) & 0xff, (usPerBeat >>> 8) & 0xff, usPerBeat & 0xff);
      } else {
        track.push(...vlq(ev.tick - lastTick), ev.on ? 0x90 : 0x80, ev.note, ev.vel);
      }
      lastTick = ev.tick;
    }
    track.push(0x00, 0xff, 0x2f, 0x00);
    const u32 = (v) => [(v >>> 24) & 0xff, (v >>> 16) & 0xff, (v >>> 8) & 0xff, v & 0xff];
    const u16 = (v) => [(v >>> 8) & 0xff, v & 0xff];
    const header = [0x4d, 0x54, 0x68, 0x64, ...u32(6), ...u16(0), ...u16(1), ...u16(ppq)];
    const mtrk = [0x4d, 0x54, 0x72, 0x6b, ...u32(track.length), ...track];
    return new Uint8Array([...header, ...mtrk]);
  }
  // The loop's page of its tree (docs/tree.html): its line with its first chord again at the end, the home it comes back to, where
  // a tree still has room for it, and the pop and rock steps on: IV or iv to I is one of them, and loops come home by it
  function treeLink(st) {
    const back = st.chords.length < MAX ? [{ ...st.chords[0], bars: 1 }] : [];
    return "tree.html?" + new URLSearchParams({ loop: line({ ...st, chords: [...st.chords, ...back] }), tempo: st.tempo, pop: 1 });
  }
  // How a figure's element says its chord (as the guides' triangles do): "0M", "9m" for a major or minor triad, else
  // its root and notes
  const chordId = (c) => { const t = flipOf(c); return t ? t[0] + (t[1] === "maj" ? "M" : "m") : c.root + ":" + notesOf(c).join("."); };

  // ---- the key and names
  const modeOf = (st) => (st.minor ? "minor" : "major");
  const keyOf = (st) => ({ ...T.key(st.tonic, modeOf(st)), mode: modeOf(st) });
  // The major home the steps of another progression count from: the key's tonic, or the relative major of a minor key
  const majorHome = (st) => (st.minor ? T.up(st.tonic, -VT.degrees.minorHome) : st.tonic);
  // The key's names as the chord writes its notes (Theory.chordNames): C♯°7, not D♭°7, in C; E G♯ B D for E7
  const namesOf = (key, c) => T.chordNames([c.root, c.q], key.tonic, key.scale, key.names);
  const nameOf = (key, c) => { const ns = namesOf(key, c); return T.shapeName([c.root, c.q], ns) + (c.bass === null ? "" : "/" + ns[c.bass]); };
  function numeralOf(key, c) {
    let base;
    if (T.SHAPES.includes(c.q)) base = T.keyChord([c.root, c.q], key.tonic, key.mode).numeral;
    else if (c.q === "5") base = T.countWord(T.between(key.tonic, c.root), "open");   // "IV5", as the stock progressions write it
    else {
      const k = triadIn(c.q);
      base = (k ? T.numeral(c.root, k, key.tonic, key.scale) : T.degree(c.root, key.tonic, key.scale)) + ` (${c.q})`;
    }
    if (c.bass === null) return base;
    // the bass on the letter the chord writes it on, III7/♯5: read on C, so that the key's own spelling changes nothing
    const onC = { ...T.key(0, key.mode), mode: key.mode }, from = (p) => T.between(key.tonic, p);
    return base + "/" + degreeOf(onC, namesOf(onC, { ...c, root: from(c.root) })[from(c.bass)]);
  }
  // The degree beside each name: the pattern is in the degrees, whatever the key. A chord with its numeral, "G (V)"; chords
  // with theirs, "F G (IV V)"; a note, from its name in the key, with its number above the home note, "B (7)", spelled as
  // the name is (Theory.placeDegree)
  const withNumeral = (key, c) => `${nameOf(key, c)} (${numeralOf(key, c)})`;
  const numeralsOf = (key, cs) => cs.map((c) => numeralOf(key, c)).join(" ");
  const degreeOf = (key, note) => T.placeDegree(T.placeOfName(note) - T.placeOfName(key.names[key.tonic]));
  const withDegree = (key, note) => `${note} (${degreeOf(key, note)})`;
  const inKey = (key, c) => notesOf(c).every((p) => key.scale.includes(p));
  const panelChord = (key, c) => ({ name: nameOf(key, c), root: c.root, pcs: notesOf(c), notes: midisOf(c) });

  // ---- lengths, the line of text
  const barsText = (b) => (b < 1 ? "1/" + Math.round(1 / b) : String(b));
  const barsWords = (b) => (b === 1 ? t("1 bar") : b === HALF ? t("½ bar") : b < 1 ? t("¼ bar") : t("{n} bars", { n: b }));
  function readBars(s) {
    const m = /^(\d+)(?:\/(\d+))?$/.exec(s.replace("½", "1/2"));
    if (!m) return null;
    const v = m[2] ? +m[1] / +m[2] : +m[1];
    return LENGTHS.includes(v) ? v : null;
  }
  const seconds = (st, c) => (c.bars * BEATS * 60) / st.tempo;
  const SEPARATORS = /(?:->|=>|→|[|,\s])+/;   // as Theory.typedChart splits a progression
  // "A minor" -> {tonic, minor}; a tonic alone is major; null when not read
  function readKey(text) {
    const words = text.trim().split(/\s+/).filter(Boolean);
    if (!words.length || words.length > 2) return null;
    const tonic = T.readChordName(words[0][0].toUpperCase() + words[0].slice(1));
    const mode = (words[1] || "major").toLowerCase();
    if (!tonic || tonic.quality || tonic.bass !== null || !MODES.includes(mode)) return null;
    return { tonic: tonic.root, minor: mode === "minor" };
  }
  // Chords typed by name, each read by Theory.typedChart, a length after * ("Am*2", "G*1/2"), a key before a colon
  // ("A minor: Am F C G"): {key (or null), chords, unread}
  function parse(text) {
    let key = null, body = text;
    const unread = [], chords = [], colon = text.indexOf(":");
    if (colon >= 0) {
      key = readKey(text.slice(0, colon));
      if (!key) unread.push(text.slice(0, colon).trim() + ":");
      body = text.slice(colon + 1);
    }
    for (const word of body.split(SEPARATORS).filter(Boolean)) {
      const [name, len, ...more] = word.split("*");
      const bars = len === undefined ? 1 : readBars(len);
      const got = T.typedChart(name, 0);
      if (more.length || bars === null || got.unread.length || got.chart.length !== 1) { unread.push(word); continue; }
      const [root, q, bass] = got.chart[0];
      chords.push(chord(root, q, bass, bars));
    }
    return { key, chords, unread };
  }
  // The sketch as one line: "C major: C Am*2 F G*1/2"
  const line = (st) => keyOf(st).label + ": "
    + st.chords.map((c) => nameOf(keyOf(st), c) + (c.bars === 1 ? "" : "*" + barsText(c.bars))).join(" ");

  // ---- the state and its edits: each edit gives a new state, or null where it is not allowed
  const copy = (st) => ({ ...st, chords: st.chords.map((c) => ({ ...c })) });
  function start(tonic = 0, minor = false) {
    return { tonic, minor, tempo: TEMPO.start, chords: parse(START).chords, sel: 0 };
  }
  const edits = {
    select(st, i) { return i >= 0 && i < st.chords.length ? { ...copy(st), sel: i } : null; },
    bars(st, i, b) {
      if (!LENGTHS.includes(b) || st.chords[i].bars === b) return null;
      const out = copy(st);
      out.chords[i].bars = b;
      return out;
    },
    move(st, i, by) {
      const j = i + by;
      if (j < 0 || j >= st.chords.length || i === j) return null;
      const out = copy(st);
      [out.chords[i], out.chords[j]] = [out.chords[j], out.chords[i]];
      out.sel = j;
      return out;
    },
    // chord i taken out and put back at place j (a drag): the chords between shift by one
    moveTo(st, i, j) {
      if (i === j || Math.min(i, j) < 0 || Math.max(i, j) >= st.chords.length) return null;
      const out = copy(st);
      out.chords.splice(j, 0, ...out.chords.splice(i, 1));
      out.sel = j;
      return out;
    },
    remove(st, i) {
      if (!st.chords[i]) return null;
      const out = copy(st);
      out.chords.splice(i, 1);
      out.sel = Math.max(0, Math.min(i, out.chords.length - 1));
      return out;
    },
    // Every chord taken out, the key and the tempo kept: a sketch to start from nothing
    clear(st) { return st.chords.length ? { ...st, chords: [], sel: 0 } : null; },
    insert(st, at, c) {
      if (st.chords.length >= MAX || at < 0 || at > st.chords.length) return null;
      const out = copy(st);
      out.chords.splice(at, 0, { ...c });
      out.sel = at;
      return out;
    },
    // A chord put in place of another keeps that one's length
    replace(st, i, c) {
      if (sameChord(st.chords[i], c)) return null;
      const out = copy(st);
      out.chords[i] = { ...c, bars: st.chords[i].bars };
      out.sel = i;
      return out;
    },
    chords(st, chords, sel = 0) {
      if (!chords.length || chords.length > MAX) return null;
      return { ...copy(st), chords: chords.map((c) => ({ ...c })), sel: Math.max(0, Math.min(sel, chords.length - 1)) };
    },
  };

  // ---- the moves between successive chords, and back from the last to the first
  // The short name of a move between two major or minor triads (Theory.changeLabel: P, L, R, S, N, H, R′, +½, −½, or
  // the numeral of a mediant counted from the first chord's root), with its words; null when it has none
  const MOVE_WORDS = { P: t("parallel"), L: t("leading tone"), R: t("relative"), S: t("slide"), N: t("Nebenverwandt"), H: t("hexpole"),
    "R′": t("one note kept"), "+½": t("a half step up"), "−½": t("a half step down") };
  function moveName(key, a, b) {
    const fa = flipOf(a), fb = flipOf(b);
    if (!fa || !fb) return null;
    const label = T.changeLabel(fa, fb);
    return !label ? null : label in MOVE_WORDS ? `${label} (${MOVE_WORDS[label]})` : t("{label} of {note} (a mediant)", { label, note: key.names[a.root] });
  }
  function junction(key, a, b) {
    const d = T.between(a.root, b.root), xs = notesOf(a), ys = notesOf(b);
    const na = namesOf(key, a), nb = namesOf(key, b);   // each note as its own chord writes it, a held one as the first
    return { from: nameOf(key, a), to: nameOf(key, b), distance: d, move: T.TABLES.moves[d], strong: T.strong(a.root, b.root),
      name: moveName(key, a, b), held: xs.filter((p) => ys.includes(p)).map((p) => na[p]),
      voices: T.voices(xs, ys).map((v) => ({ from: na[v.from], to: nb[v.to], steps: v.steps, up: v.up })) };
  }
  // A junction's notes in words, each with its degree: "C (1) E (3) held; G (5) up to A (6)"
  function noteWords(key, j) {
    const moved = j.voices.map((x) => { const v = { from: withDegree(key, x.from), to: withDegree(key, x.to) };
      return x.up ? t("{from} up to {to}", v) : t("{from} down to {to}", v); }).join(", ");
    return [j.held.length ? t("{notes} held", { notes: j.held.map((x) => withDegree(key, x)).join(" ") }) : t("no note held"), moved].filter(Boolean).join("; ");
  }
  function junctions(st) {
    const key = keyOf(st), n = st.chords.length;
    return st.chords.map((c, i) => ({ ...junction(key, c, st.chords[(i + 1) % n]), at: i, back: i === n - 1 }));
  }

  // ---- the map: Theory's Tonnetz pad layout (padNote: a steps up-right, b up-left) drawn flat, the tonic in the
  // middle. Columns c = a - b, rows r = a + b: one column right is a fifth up, one row up a major third up-right.
  // Every small triangle is a triad: pointing up, major (root bottom-left), pointing down, minor (root top-left)
  // Compact playable region around the root: at least 1 octave below via minor thirds (-4, +4) and
  // 1 octave above via major thirds (+3, +3), with playable major/diatonic neighbours visible around each C.
  const SIDE = 52, HIGH = (SIDE * Math.sqrt(3)) / 2, COLS = [-6, 6], ROWS = [-5, 3];
  const xy = (c, r) => [(c * SIDE) / 2, -r * HIGH];
  const even = (x) => Math.abs(x % 2) === 0;
  const pcAt = (tonic, c, r) => T.up(tonic, T.padNote("tonnetz", (c + r) / 2, (r - c) / 2));
  // Where a note is drawn is its pitch: the home note in the middle (G3 to F♯4), every step right or up higher, never folded
  // back by an octave (theory_pages.js's tonnetzMidi, the game's grid too). The whole drawing stays on a piano's keys
  const pitchAt = (tonic, c, r) => VOICE.upper + T.between(VOICE.from, tonic) + T.padNote("tonnetz", (c + r) / 2, (r - c) / 2);
  const cornersOf = (tri) => tri.corners.map((k) => k.split(",").map(Number));
  const triMidis = (tonic, tri) => cornersOf(tri).map(([c, r]) => pitchAt(tonic, c, r));
  // The drawing's [column, row] at a point of it (a corner of a sweep, in the drawing's own units)
  const cellAt = ([x, y]) => [Math.round((2 * x) / SIDE), Math.round(-y / HIGH)];
  // A left hand under notes drawn: the bass note's nearest pitch below the lowest (a triad's root, an octave down)
  const withBass = (notes, bass) => { const low = Math.min(...notes); return [low - (T.between(bass, T.pc(low)) || T.N), ...notes]; };
  const VIEW = { x: (COLS[0] - 1.2) * SIDE / 2, y: -(ROWS[1] + 0.7) * HIGH, w: (COLS[1] - COLS[0] + 2.4) * SIDE / 2,
                 h: (ROWS[1] - ROWS[0] + 1.4) * HIGH };
  function lattice(tonic) {
    const points = [], tris = [];
    for (let r = ROWS[0]; r <= ROWS[1]; r++) {
      for (let c = COLS[0]; c <= COLS[1]; c++) if (even(c + r)) points.push({ c, r, pc: pcAt(tonic, c, r), at: xy(c, r) });
    }
    const tri = (kind, corners) => {
      const pts = corners.map(([c, r]) => xy(c, r)), mid = [0, 1].map((d) => (pts[0][d] + pts[1][d] + pts[2][d]) / 3);
      tris.push({ i: tris.length, kind, root: pcAt(tonic, ...corners[0]), notes: corners.map(([c, r]) => pcAt(tonic, c, r)), pts, mid,
                  corners: corners.map(([c, r]) => c + "," + r) });
    };
    for (let r = ROWS[0]; r < ROWS[1]; r++) {
      for (let c = COLS[0]; c <= COLS[1] - 2; c++) {
        if (even(c + r)) tri("maj", [[c, r], [c + 1, r + 1], [c + 2, r]]);
        else tri("min", [[c, r + 1], [c + 1, r], [c + 2, r + 1]]);
      }
    }
    // A triangle inside the drawing has its three neighbours drawn (each shares two corners with it): a chord of the
    // path is drawn on one of those, so that its flips are always beside it
    for (const t of tris) t.inner = tris.filter((u) => u.corners.filter((k) => t.corners.includes(k)).length === 2).length === 3;
    return { points, tris };
  }
  const dist = (p, q) => Math.hypot(p[0] - q[0], p[1] - q[1]);
  const nearest = (items, at, pos) => items.reduce((best, it) => (!best || dist(pos(it), at) < dist(pos(best), at) - 1e-9 ? it : best), null);
  // Where a chord is drawn near the point `at`: the copy of its triangle nearest (inside the drawing); for another chord, dots on its
  // notes: those of a triangle it holds on its root (Dm7's Dm; else one holding the root; the copy nearest), each other note's dot
  // nearest that triangle, so that the triangles the dots make (`inside`: Dm7's Dm and F, Cmaj7's C and Em) are filled as the
  // loop's; with no such triangle, the root's dot nearest and each other note's dot nearest it
  function placeAt(lat, c, at) {
    const t = flipOf(c);
    if (t) {
      const tri = nearest(lat.tris.filter((x) => x.inner && x.root === t[0] && x.kind === t[1]), at, (x) => x.mid);
      return { tri: tri.i, dots: null, inside: [], mid: tri.mid };
    }
    const notes = notesOf(c), held0 = lat.tris.filter((x) => x.inner && x.notes.every((pc) => notes.includes(pc)));
    const anchor = nearest(held0.filter((x) => x.root === c.root), at, (x) => x.mid)
      || nearest(held0.filter((x) => x.notes.includes(c.root)), at, (x) => x.mid);
    const point = (key) => lat.points.find((p) => p.c + "," + p.r === key);
    const root = anchor ? point(anchor.corners[anchor.notes.indexOf(c.root)]) : nearest(lat.points.filter((p) => p.pc === c.root), at, (p) => p.at);
    const from = anchor ? anchor.mid : root.at;
    const dots = notes.map((pc) => (pc === c.root ? root : anchor && anchor.notes.includes(pc) ? point(anchor.corners[anchor.notes.indexOf(pc)])
      : nearest(lat.points.filter((p) => p.pc === pc), from, (p) => p.at)));
    const mid = [0, 1].map((d) => dots.reduce((s, p) => s + p.at[d], 0) / dots.length);
    const held = new Set(dots.map((p) => p.c + "," + p.r));
    const inside = lat.tris.filter((x) => x.corners.every((k) => held.has(k))).map((x) => x.i);
    return { tri: null, dots: dots.map((p) => [p.c, p.r]), inside, mid };
  }
  // The loop's path: where a chord is drawn is the pitch it sounds at (T.padNote, unwrapped), so each chord goes to
  // the copy nearest an anchor half a side left and a row and a half below the first chord: G under C, not the G
  // beside it, which sounds too high, and room for a left hand on the lower octave. A flip is then not always drawn
  // on the triangle next to the chord before (C to Em). The first chord's copy is the one whose path stays nearest
  // the middle of the drawing (then the shortest); `anchor`, the point used; `back`, the first chord again.
  function place(st) {
    const lat = lattice(st.tonic), cs = st.chords;
    if (!cs.length) return { lattice: lat, path: [], anchor: null, back: null };
    const first = cs[0], t = flipOf(first);
    const starts = t ? lat.tris.filter((x) => x.inner && x.root === t[0] && x.kind === t[1]).map((x) => ({ tri: x.i, dots: null, inside: [], mid: x.mid }))
      : lat.points.filter((p) => p.pc === first.root).map((p) => placeAt(lat, first, p.at));
    const anchorOf = (s) => [s.mid[0] - SIDE * 0.5, s.mid[1] + HIGH * 1.5];
    let best = null;
    for (const s of starts) {
      const anchor = anchorOf(s);
      const path = [s];
      for (let i = 1; i < cs.length; i++) path.push(placeAt(lat, cs[i], anchor));
      const far = Math.max(...path.map((p) => dist(p.mid, [0, 0])));
      const length = path.slice(1).reduce((sum, p, i) => sum + dist(p.mid, path[i].mid), 0);
      if (!best || far < best.far - 1e-9 || (Math.abs(far - best.far) < 1e-9 && length < best.length - 1e-9)) best = { path, far, length, anchor };
    }
    const path = best.path;
    return { lattice: lat, path, anchor: best.anchor, back: placeAt(lat, first, path[0].mid) };
  }
  // The notes of the loop `chords` (the sketch's, a variation of it) as the map draws it: each chord's at its place on the
  // path, low to high, with its bass under them
  function drawnMidis(st, chords = st.chords, placed = place({ ...st, chords })) {
    return placed.path.map((p, i) => {
      const cells = p.tri === null ? p.dots : cornersOf(placed.lattice.tris[p.tri]);
      const notes = cells.map(([c, r]) => pitchAt(st.tonic, c, r)).sort((a, b) => a - b);
      return withBass(notes, chords[i].bass === null ? chords[i].root : chords[i].bass);
    });
  }
  // The three chords one flip from chord i, each at its copy beside the chord's (they share an edge with it)
  function neighbours(st, placed, i) {
    if (!st.chords[i]) return [];
    const t = flipOf(st.chords[i]), at = placed.path[i];
    if (!t || at.tri === null) return [];
    return ["P", "L", "R"].map((letter) => {
      const [root, kind] = T.flip(t[0], t[1], letter);
      const tri = nearest(placed.lattice.tris.filter((x) => x.root === root && x.kind === kind), at.mid, (x) => x.mid);
      return { letter, root, kind, tri: tri.i };
    });
  }

  // ---- readings of the whole loop (Tagg's positions and the shape's words: theory_pages.js's loopLines, the page's)
  function readings(st) {
    const key = keyOf(st), cs = st.chords, roots = cs.map((c) => c.root);
    const evenBars = cs.every((c) => c.bars === cs[0].bars);
    const shape = cs.length === 4 && evenBars ? T.shape(roots) : null;
    const noShape = shape ? null : cs.length !== 4 ? "four" : !evenBars ? "lengths" : "still";
    const heard = [...new Set(cs.flatMap(notesOf))];
    const triads = cs.map(triadOf), mode = modeOf(st);
    const reading = shape && triads.every((t) => t && t[1] !== "aug") ? T.reading(triads, key.tonic, mode) : null;
    return { key, numerals: cs.map((c) => numeralOf(key, c)), names: cs.map((c) => nameOf(key, c)), shape, noShape,
      arrives: shape ? cs.map((c, i) => i).filter((i) => shape.roles[i] === "destination") : [],
      home: key.names[key.tonic], fits: T.fits(heard, key.tonic), mode, reading,
      pairings: cs.length === 4 ? T.rootPairings(roots) : null };
  }

  // The loop as the variations write it, up from the major home, and a chord of it back in the sketch's key
  function chartOf(st) {
    const home = majorHome(st);
    return { chart: st.chords.map((x) => [T.between(home, x.root), x.q, x.bass === null ? null : T.between(home, x.bass)]),
      back: ([r, q, b], bars = 1) => chord(T.up(home, r), q, b === null || b === undefined ? null : T.up(home, b), bars) };
  }

  // ---- what to try from the chosen chord: each item the loop it gives ({chords, sel}) and its words
  const familyOf = (id) => T.VARIATION_RULES.find((r) => r.id === id).family;
  function suggestions(st) {
    const key = keyOf(st), i = st.sel, c = st.chords[i], n = st.chords.length, name = (x) => nameOf(key, x), groups = [];
    const replaced = (nc) => { const e = edits.replace(st, i, nc); return e && { chords: e.chords, sel: i }; };
    const tri = flipOf(c);
    if (tri) {
      groups.push({ id: "flips", items: ["P", "L", "R"].map((letter) => {
        const [root, kind] = T.flip(tri[0], tri[1], letter), nc = chord(root, T.TABLES.quality[kind]);
        return { label: `${letter}: ${name(nc)}`, words: t("{from} becomes {to}, {numeral}", { from: name(c), to: name(nc), numeral: numeralOf(key, nc) }), ...replaced(nc) };
      }) });
    }
    const raised = T.TABLES.raisedSeventh, added = st.minor ? [T.up(key.tonic, raised[raised.length - 1][0])] : [];
    groups.push({ id: "key", items: T.keyChords(key.tonic, key.scale, added).map(([root, kind]) => chord(root, T.TABLES.quality[kind]))
      .filter((nc) => !sameChord(nc, c)).map((nc) => ({ label: name(nc), words: numeralOf(key, nc), ...replaced(nc) })) });
    if (n === 4) {
      const own = (o) => o.map((j) => st.chords[j].root);
      groups.push({ id: "orders", items: T.reorderings([0, 1, 2, 3]).slice(1).map((o) => {
        const sh = st.chords.every((x) => x.bars === c.bars) ? T.shape(own(o)) : null;
        return { label: o.map((j) => name(st.chords[j])).join(" "), words: sh ? sh.label : t("no shape read"),
          chords: o.map((j) => ({ ...st.chords[j] })), sel: o.indexOf(i) };
      }) });
    }
    const { chart, back } = chartOf(st);
    const chartName = (m) => name(back(m));
    const steps = [];
    for (const o of T.variationOptions(chart, st.minor, true).filter((x) => x.at === i)) {
      const v = T.variationApply(chart, o), fam = familyOf(o.rule), g = o.gives.length;
      if (v.chart.length > MAX) continue;
      // lengths: an added chord one bar, a chord put in place the length of the one it replaces, a rotation turns them
      const bars = fam === "adding" ? [...st.chords.slice(0, o.at).map((x) => x.bars), ...o.gives.map(() => 1), ...st.chords.slice(o.at).map((x) => x.bars)]
        : fam === "replacing" ? [...st.chords.slice(0, o.at).map((x) => x.bars), ...o.gives.map(() => c.bars), ...st.chords.slice(o.at + 1).map((x) => x.bars)]
        : [...st.chords.slice(o.at), ...st.chords.slice(0, o.at)].map((x) => x.bars);
      const rule = T.VARIATION_RULES.find((r) => r.id === o.rule);
      steps.push({ family: fam, ...(fam === "rotating" ? {} : { numerals: numeralsOf(key, o.gives.map((m) => back(m))) }), label: (fam === "rotating" ? v.chart : o.gives).map(chartName).join(" "), rule: rule.name, source: rule.source,
        words: T.variationWords(chartName, chart, o, st.minor, true, t),
        chords: v.chart.map((m, k) => ({ ...back(m), bars: bars[k] })),
        sel: { adding: o.at + g, replacing: o.at, rotating: 0 }[fam] });
    }
    groups.push({ id: "steps", items: steps });
    return groups.map((gr) => ({ ...gr, items: gr.items.filter((x) => x.chords) }));
  }

  // ---- what waits: Theory's waiting rules (hearsight/waiting.py), written for any note clock whose fifth makes a
  // chain; the page reads them on 12 notes (the tests on 12, 19 and 31). A chord is read on the chain of fifths from
  // its name in the key (so C♯ and D♭ are two places), its triad's family and its seventh (Theory.waitChordOf); a chord
  // holding no major, minor or diminished triad (sus, aug) is not read. Read in the key of the bar, and as a loop with
  // no key given (Theory.waitHome).
  const CLOCKS = Object.keys(T.TABLES.waiting.clocks).map(Number);   // 12, 19, 31
  const clockOf = (n) => T.TABLES.waiting.clocks[String(n)];
  const waitKey = (st) => ({ tonic: T.placeOfName(keyOf(st).names[st.tonic]), mode: modeOf(st) });
  const waitChord = (key, c) => T.waitChordOf(namesOf(key, c)[c.root], Q[c.q].tones);
  const CLOCK = T.TABLES.clock;   // the note clock the sketch's chords are written on
  const fromWait = (w) => chord(T.clockNote(w.place, clockOf(CLOCK)), T.waitQuality(w));   // a sketch's chord, one bar
  // A step of the ring: "cadence" (into the tonic by V/X, vii°/X or a tritone substitute), "settles", "holds", "on"
  const stepKind = (why, next, key, cl) => (!why ? "on" : why === "prolongs" ? "holds"
    : T.TABLES.waiting.cadential.includes(why) && T.isTonic(next, key, cl) ? "cadence" : "settles");
  // Why a dominant goes there, in the words of the key (Theory.waitClimb): the note that climbs a half step and the root it
  // climbs to, named, their `degrees` (7 and 1 when it comes home), `home` when it does, and the words that say it; null for the other steps
  const climbOf = (y, x, key, cl) => {
    const c = T.waitClimb(y, x, key, cl), said = (p) => T.placeName(p), num = (p) => T.placeDegree(p - key.tonic);
    const v = c && { from: `${said(c.note)} (${num(c.note)})`, to: `${said(c.root)} (${num(c.root)})` };
    return v && { from: said(c.note), to: said(c.root), degrees: [num(c.note), num(c.root)], home: c.home, outside: c.outside, words: c.outside
      ? (c.home ? t("{from}, outside the key, climbs a half step to {to}, home", v) : t("{from}, outside the key, climbs a half step to {to}", v))
      : c.home ? t("{from} climbs a half step to {to}, home", v) : t("{from} climbs a half step to {to}", v) };
  };
  // Why a chord of a major key goes on to another, by the order of a phrase (Theory.phraseStep): iii or vi leaves home, ii or
  // IV prepares V, V comes home (climbOf); {phrase, words}, else null
  function phraseOf(st, a, b) {
    const key = keyOf(st), up = (c) => [T.between(st.tonic, c.root), c.q, null], step = st.minor ? null : T.phraseStep(up(a), up(b));
    const v = { from: withNumeral(key, a), to: withNumeral(key, b) };
    return step && { phrase: step, words: step === "away" ? t("{from} leaves home behind, {to} prepares the way back", v)
      : t("{from} prepares the way back, {to} pulls home", v) };
  }
  // A chord not read is left out and the rest read without it: `at`, the places of the chords read, each list following
  // them (a step goes to the next chord read); fewer than two read, only `unread` and `at`
  function waits(st, n = 12, pop = false) {
    const key = keyOf(st), wk = waitKey(st), cl = clockOf(n), all = st.chords.map((c) => waitChord(key, c));
    const at = all.flatMap((w, i) => (w ? [i] : [])), ws = at.map((i) => all[i]);
    const unread = st.chords.filter((c, i) => !all[i]).map((c) => nameOf(key, c));
    if (ws.length < 2) return { key: wk, clock: n, unread, at };
    const ring = T.waitRing(ws, wk, cl, pop), [home, score] = T.waitHome(ws, cl, pop, wk.tonic);
    // what comes after the chosen chord: from its pile, or from the last chord read before it
    const from = at.filter((i) => i <= st.sel).length - 1;
    const piles = T.waitPile(ws, wk, cl, pop), nx = from < 0 ? { resolve: [], prolong: [], tension: [], home: [] } : T.nextChords(piles[from], wk, cl, pop);
    const item = (it) => ({ chords: it.chords.map(fromWait), why: it.why, waits: it.waits });
    // the first of two steps is the one an item's `why` names: from the last chord read, or between the two it adds
    const because = (it) => { const [y, x] = [ws[from], ...it.chords].slice(-2);
      return { ...item(it), pull: climbOf(y, x, wk, cl) || phraseOf(st, it.chords.length === 1 ? st.chords[at[from]] : fromWait(y), fromWait(x)) }; };
    return { key: wk, clock: n, unread, at, chords: ws, home, score,
      steps: ring.map((why, i) => ({ why, kind: stepKind(why, ws[(i + 1) % ws.length], wk, cl), climb: climbOf(ws[i], ws[(i + 1) % ws.length], wk, cl) })),
      homeSteps: T.waitRing(ws, home, cl, pop).map((why, i) => ({ why, kind: stepKind(why, ws[(i + 1) % ws.length], home, cl) })),
      piles: piles.map((p) => ({ chords: p.map((w) => T.placeName(w.place) + T.waitQuality(w)), numerals: p.map((w) => numeralOf(key, fromWait(w))), waits: T.waitCount(p, wk, cl) })),
      ending: T.waitEnding(ws[ws.length - 2] || ws[0], ws[ws.length - 1], wk, cl),
      next: { resolve: nx.resolve.map(because), prolong: nx.prolong.map(item), tension: nx.tension.map(because), home: nx.home.map(item) } };
  }
  // A key of the rules in words: "D major", "B♭ dorian" (Theory.placeName)
  const waitKeyName = (k) => T.placeName(k.tonic) + " " + k.mode;

  // ---- a chord from inside: its guide tones, and the notes the key can add to it
  // A chord as Theory's shapes name it, [root, shape], or null for a quality they do not list (6/9, 7♭9...)
  const shapedOf = (c) => (T.SHAPES.includes(c.q) ? [c.root, c.q] : null);
  const guidesOf = (c) => { const s = shapedOf(c); return s ? T.guideTones(s) : tonesOf(c); };
  // The line the guide tones draw under the loop: each chord's (Theory.guideTones; every note of a chord the shapes do
  // not list), and how they move to the next chord's, the last to the first's (Theory.voices)
  function guideLine(st) {
    const key = keyOf(st), g = st.chords.map(guidesOf), ns = st.chords.map((c) => namesOf(key, c)), n = g.length;
    return st.chords.map((c, i) => ({ name: nameOf(key, c), numeral: numeralOf(key, c), guides: g[i].map((p) => ns[i][p]), degrees: g[i].map((p) => degreeOf(key, ns[i][p])),
      voices: T.voices(g[i], g[(i + 1) % n]).map((v) => ({ from: ns[i][v.from], to: ns[(i + 1) % n][v.to], steps: v.steps, up: v.up })) }));
  }
  // The guide tones to play, each chord's root low under them, every tone near the ones before
  const guideMidis = (chords) => voiceLedMidis(chords.map((c) => ({ ...c, bass: null })), guidesOf);
  // A chord's notes to play with one more on top, the first above its highest
  function withNote(c, note, m = midisOf(c)) {
    const top = Math.max(...m);
    return [...m, top + T.between(T.pc(top), note)];
  }
  // The chosen chord with one note of the key on top (Theory.keyTensions), the avoid notes last: the note, its name,
  // and the chord it makes when the tables have a name for it on the same root (Cmaj7 and 9: Cmaj9), else null. []
  // for a chord with a note outside the key
  function colours(st) {
    const key = keyOf(st), c = st.chords[st.sel], s = shapedOf(c), ts = s && T.keyTensions(s, key.tonic, key.mode);
    return (ts || []).map((x) => {
      const made = T.builtChord(c.root, [...tonesOf(c), x.note]);
      return { name: x.name, note: x.note, avoid: x.avoid,
        chord: made && made.bass === null && made.chord[0] === c.root && made.chord[1] in Q ? chord(c.root, made.chord[1], c.bass, c.bars) : null };
    }).sort((a, b) => a.avoid - b.avoid);
  }

  // ---- the loop jazzed up a rung at a time (Theory.jazzLadder), without the rungs that change nothing: [{id, chords,
  // changed}]. The two-fives go in the time of the chord before them: every chord's time is doubled, and one followed
  // by a two-five gives it the second half (C, then Bm7♭5 E7 before Am: C a bar, the two others half a bar each); where
  // that needs a length a chord cannot have, or less than half a bar, the chords keep theirs and each one added lasts half a bar. Our rule
  function ladder(st) {
    const { chart, back } = chartOf(st), rungs = T.jazzLadder(chart, st.minor, true);
    const added = new Set(rungs.find((r) => r.id === "ii-v").changed), slots = [];
    rungs.find((r) => r.id === "ii-v").chart.forEach((_, k) => { if (added.has(k)) slots[slots.length - 1].push(k); else slots.push([k]); });
    const shared = slots.flatMap((ks, i) => { const b = st.chords[i].bars; return ks.length === 1 ? [2 * b] : [b, ...ks.slice(1).map(() => b / (ks.length - 1))]; });
    const plain = slots.flatMap((ks, i) => [st.chords[i].bars, ...ks.slice(1).map(() => HALF)]);
    const long = !added.size ? st.chords.map((c) => c.bars) : shared.every((b) => b >= HALF && LENGTHS.includes(b)) ? shared : plain;
    return rungs.slice(1).filter((r) => r.changed.length && r.chart.length <= MAX).map((r) => ({ id: r.id, changed: r.changed,
      chords: r.chart.map((m, k) => back(m, r.chart.length === st.chords.length ? st.chords[k].bars : long[k])) }));
  }

  // ---- what to try, by what it does to the loop: [{id, items}], the ones with nothing left out. Each item gives the
  // whole loop it makes ({chords, sel}) and the part of it to hear (`from`, `to`: all of a loop of up to HEAR chords,
  // else two chords round what changed). The rules that make the items are Theory's; which intention one is listed
  // under is this page's:
  //   richer    the whole loop with sevenths, two-fives, their tritone substitutes, ninths (ladder)
  //   colour    the chosen chord with a note of the key on top (colours), or held on in another colour
  //   songs     after it: where songs go next (Theory.songsNext, on the chords up to it): what they play most, counted,
  //             and what the stock progressions of pop, rock, soul and blues play, of one style when one is given; always there, empty when none goes on from it. The
  //             chord the loop goes to already, its first after its last, is not offered but named (`there`, with its `pull`). A chord here can be under another
  //             heading too: it is another reason to play it. What a dominant pulls to says so, and what comes next in a phrase (`pull`: climbOf, phraseOf)
  //   home      after it: what settles what waits (waits: resolve, then the shortest way home)
  //   moving    in front of it: what leads into it (the steps that add); after it: a tension and its answer
  //   darker, brighter, swap    another chord in its place, by how far it is borrowed (shade) against the chord there
  //   surprise  another chord in its place, or the same with a note, that no mode on the home note holds
  //   order     the same chords in another order, or begun on another
  const HEAR = 8;
  // docs/next_counts.js, loaded beside this file; without it nothing is counted
  const COUNTS = typeof NEXT_COUNTS === "undefined" ? {} : NEXT_COUNTS;
  // How far a chord leans from the key: 0 inside it (a minor key's raised seventh too), below 0 darker, above 0
  // brighter (Theory.borrowingNotes: the places along the chain of modes), null when no mode on the home note holds it
  function ownNotes(st) {
    const key = keyOf(st), raised = T.TABLES.raisedSeventh;
    return st.minor ? [...key.scale, T.up(key.tonic, raised[raised.length - 1][0])] : key.scale;
  }
  function shade(st, c) {
    const key = keyOf(st), notes = notesOf(c), own = ownNotes(st);
    return notes.every((p) => own.includes(p)) ? 0 : T.borrowingNotes(notes, key.tonic, key.mode);
  }
  function tries(st, pop = false, style = "") {
    const key = keyOf(st), i = st.sel, name = (x) => nameOf(key, x), out = { songs: [] }, seen = new Set([JSON.stringify(serial(st).chords)]);
    const put = (id, item) => {
      if (!item.chords || item.chords.length > MAX) return;
      const k = JSON.stringify(item.chords.map((c) => [c.root, c.q, c.bass, c.bars]));
      if (seen.has(k)) return;
      seen.add(k);
      const whole = item.chords.length <= HEAR || id === "richer" || id === "order", grown = Math.max(0, item.chords.length - st.chords.length);
      (out[id] = out[id] || []).push({ ...item, from: whole ? 0 : Math.max(0, i - 2), to: whole ? item.chords.length : Math.min(item.chords.length, i + grown + 3) });
    };
    const groups = Object.fromEntries(suggestions(st).map((g) => [g.id, g.items])), w = waits(st, CLOCK, pop);
    // why songs go from the chosen chord to `c`: the dominant that comes home, a borrowed one (Theory.borrowedPull), or the
    // order of a phrase (phraseOf), the three that songs play more than the other rules say (scripts/theory_songs.py); C to F, whose E climbs too, is neither
    const pullTo = (c) => {
      const home = majorHome(st), own = st.chords[i], y = waitChord(key, own), x = waitChord(key, c);
      const climb = y && x && climbOf(y, x, waitKey(st), clockOf(CLOCK));
      return climb && (climb.home || T.borrowedPull([T.between(home, own.root), own.q, null], [T.between(home, c.root), c.q, null])) ? { pull: climb }
        : phraseOf(st, own, c) ? { pull: phraseOf(st, own, c) } : {};
    };
    const n = st.chords.length, beside = [st.chords[(i + n - 1) % n], st.chords[(i + 1) % n]];
    const after = (it) => { const e = it.chords.reduce((s, c, k) => s && edits.insert(s, i + 1 + k, c), st);
      return { label: it.chords.map(name).join(" "), numerals: numeralsOf(key, it.chords), why: it.why, waits: it.waits, ...(it.pull ? { pull: it.pull } : {}), ...(e ? { chords: e.chords, sel: i + it.chords.length } : {}) }; };
    const same = (a, b) => a.root === b.root && a.q === b.q && a.bass === b.bass;
    const inPlace = (it) => {
      const x = it.chords[i];
      if (beside.some((c) => same(c, x))) return;   // it would only play its neighbour twice
      const a = shade(st, st.chords[i]), b = shade(st, it.chords[i]);
      put(b === null ? "surprise" : b < (a || 0) ? "darker" : b > (a || 0) ? "brighter" : "swap", it);
    };
    for (const r of ladder(st)) put("richer", { label: r.id, rung: r.id, changed: r.changed, chords: r.chords, sel: 0 });
    for (const x of colours(st)) {
      if (x.chord) put("colour", { label: name(x.chord), tension: x.name, note: key.names[x.note], avoid: x.avoid, ...edits.replace(st, i, x.chord) });
    }
    for (const it of groups.flips || []) inPlace(it);
    for (const it of groups.steps) if (it.family === "replacing") inPlace(it);
    for (const it of groups.key) inPlace(it);
    for (const it of groups.steps) if (it.family === "adding") put("moving", it);
    if (w.next) {
      // the chord the loop goes to already, alone, would only play it twice; past the last chord that is the loop's first
      const goes = (it) => it.chords.length === 1 && same(it.chords[0], beside[1]);
      for (const it of [...w.next.resolve, ...w.next.home]) if (!goes(it)) put("home", after(it));
      for (const it of w.next.tension) if (!goes(it)) put("moving", after(it));
      // held on in another colour: the two chords named, and no note from outside the key but the chosen chord's own
      const own = st.chords[i], notes = [...ownNotes(st), ...notesOf(own)];
      for (const it of w.next.prolong) {
        if (goes(it) || !it.chords.every((c) => notesOf(c).every((p) => notes.includes(p)))) continue;
        put("colour", { ...after(it), label: [own, ...it.chords].map(name).join(" "), numerals: numeralsOf(key, [own, ...it.chords]) });
      }
    }
    const { chart, back } = chartOf(st), before = new Set(seen);
    const heard = st.chords.slice(0, i + 1), family = (c) => T.thirdFamily(c.q);
    const played = heard.filter((c, k) => !k || c.root !== heard[k - 1].root || family(c) !== family(heard[k - 1]));
    let there = { there: null };
    seen.clear();
    for (const x of T.songsNext(chart.slice(0, i + 1), st.minor, style, COUNTS)) {
      const c = back(x.chord);
      if (c.root === beside[1].root && T.thirdFamily(c.q) === T.thirdFamily(beside[1].q)) { there = { there: name(beside[1]), ...pullTo(c) }; continue; }
      put("songs", { ...after({ chords: [c] }), ...pullTo(c), schemas: x.schemas.map((at) => T.SCHEMAS[at]),
        songs: x.songs, among: x.among, played: x.after ? played.slice(-x.after).map(name) : [], degrees: x.after ? numeralsOf(key, played.slice(-x.after)) : "" });
    }
    for (const k of before) seen.add(k);
    for (const it of groups.orders || []) put("order", it);
    for (const it of groups.steps) if (it.family === "rotating") put("order", it);
    return ["richer", "colour", "songs", "home", "moving", "darker", "brighter", "swap", "surprise", "order"].filter((id) => out[id]).map((id) => ({ id, items: out[id], ...(id === "songs" ? there : {}) }));
  }

  // ---- another section: loops to set beside this one, each {id, tonic, minor, chords}, and why
  // "pair": the chorus of each of Theory.SECTION_PAIRS whose verse begins like this key (major or minor), on the same
  // home note. "key": a near key through a chord both keys own (Theory.sharedChords), as figure 4 of Other keys plays
  // it: the pivot, the new key's V, its home chord held; the keys: the relative, then one place to the sharp and to
  // the flat side of the line of fifths. The pivot taken is the one that is the new key's ii (iv in a minor key),
  // else its IV, else its vi, else the first, never its home chord nor on its V's root (our choice: chords that lead to a V)
  // "lift": the same loop a half or a whole step up (`up`), so the same degrees above a new home, the new key's V one bar before
  // it, with its numerals in both keys; no V where the loop begins on it or is as long as a loop can be. The whole step comes a
  // second time without the V (`straight`: the loop's last chord, {chord, here, there}): songs go straight there almost as often,
  // and the old V is the new IV. The commonest change of key in the charts (scripts/key_change_count.py); the ways in are D.
  // Griffiths's, "Elevating Form and Elevating Modulation", Popular Music 34(1), 2015, pp. 22-44 (the author's copy, pp. 10-17)
  // "away": the same loop a fourth or a fifth up, then your loop again. The home chords do the joining, as in the rock songs
  // that leave and come back (scripts/key_change_count.py, 6 and 7 songs): the old one leads in (`lead`: the new V, or the
  // new IV), the new one leads back (`back`: the old IV, or the old V), each {chord, here, there}, its numerals in the two
  // keys. Each is added for a bar unless the loop already ends on it; no such section when the loop is too long for them
  const LEAD = { ii: 0, iv: 0, IV: 1, vi: 2 }, LIFTS = [1, 2], STRAIGHT = 2;
  function otherSections(st) {
    const out = [], own = JSON.stringify(serial(st).chords.map((c) => c.slice(0, 2)));
    const loopOf = (numerals) => T.MIXTURE_LOOPS.find((l) => l.name === numerals).chords;
    for (const [pair, verse, chorus] of T.SECTION_PAIRS) {
      if ((loopOf(verse)[0][1] === "m") !== st.minor) continue;
      const cs = loopOf(chorus).map(([d, q]) => chord(T.up(st.tonic, d), q));
      if (JSON.stringify(cs.map((c) => [c.root, c.q])) === own) continue;
      out.push({ id: "pair", pair, numerals: chorus, tonic: st.tonic, minor: loopOf(chorus)[0][1] === "m", chords: cs });
    }
    const parent = T.keyParent(st.tonic, st.minor), fifth = T.TABLES.fifth;
    const higher = (up) => st.chords.map((c) => chord(T.up(c.root, up), c.q, c.bass === null ? null : T.up(c.bass, up), c.bars));
    const both = (c, tonic) => ({ chord: c, here: numeralOf(keyOf(st), c), there: numeralOf(keyOf({ ...st, tonic }), c) });
    for (const up of LIFTS) {
      const tonic = T.up(st.tonic, up), five = T.up(tonic, fifth);
      const chords = higher(up);
      const way = chords[0].root !== five && chords.length < MAX
        ? { here: T.numeral(five, "maj", st.tonic), there: T.numeral(five, "maj", tonic), chords: [chord(five, ""), ...chords] } : { chords };
      out.push({ id: "lift", up, tonic, minor: st.minor, ...way });
      if (up === STRAIGHT && way.here) out.push({ id: "lift", up, tonic, minor: st.minor, chords, straight: both(st.chords[st.chords.length - 1], tonic) });
    }
    for (const up of [T.between(fifth, 0), fifth]) {
      const tonic = T.up(st.tonic, up), loop = higher(up), homeOf = (t) => chord(t, st.minor ? "m" : "");
      const ends = (cs, t) => cs[cs.length - 1].root === t;
      const chords = [...(ends(st.chords, st.tonic) ? [] : [homeOf(st.tonic)]), ...loop, ...(ends(loop, tonic) ? [] : [homeOf(tonic)])];
      if (chords.length > MAX) continue;
      out.push({ id: "away", up, fourth: up !== fifth, tonic, minor: st.minor, chords, back: both(chords[chords.length - 1], tonic),
        lead: both(ends(st.chords, st.tonic) ? st.chords[st.chords.length - 1] : chords[0], tonic) });
    }
    const near = [[parent, !st.minor], [T.up(parent, fifth), st.minor], [T.up(parent, -fifth), st.minor]]
      .map(([major, minor]) => [minor ? T.up(major, T.between(T.keyParent(0, true), 0)) : major, minor]);
    for (const [tonic, minor] of near) {
      const shared = T.sharedChords(st.tonic, st.minor, tonic, minor).filter(([r]) => r !== tonic && r !== T.up(tonic, fifth))
        .map(([r, k]) => ({ r, k, here: T.numeral(r, k, st.tonic), there: T.numeral(r, k, tonic) }));
      const best = shared.reduce((a, b) => ((LEAD[b.there] ?? 3) < (LEAD[a.there] ?? 3) ? b : a));
      out.push({ id: "key", tonic, minor, here: best.here, there: best.there,
        chords: [chord(best.r, T.TABLES.quality[best.k]), chord(T.up(tonic, fifth), ""), chord(tonic, minor ? "m" : "", null, 2)] });
    }
    return out;
  }
  // ---- colour your loop: one chord from outside the key at a time, on the loop as it is, each {id, label, numerals, near, home,
  // words, chords, sel}; `chords` is the whole loop with the colour in it, `sel` the colour's place, `near` the chord it goes with
  //   "iv"        a major key's IV, then the minor iv (Theory.VARIATION_RULES, "mode mixture"), after the first IV not followed by
  //               it; a loop that starts on I and has no IV gets both at its end, on the way back (the schema "plagal sigh")
  //   "dominant"  the applied V7 of a chord (the rule "applied V7") whose climbing note is outside the key (climbOf), before the
  //               chord, at the loop's end for its first chord; only for a chord whose triad is the key's (so no dominant of a
  //               colour, without end), and not where a chord that climbs there already stands
  // Each colour once, at its first place; an added chord lasts a bar, as elsewhere here
  const START_LOOP = "I vi ii V";
  function colourLoop(st) {
    const key = keyOf(st), wk = waitKey(st), cl = clockOf(CLOCK), P = T.TABLES.waiting.places, n = st.chords.length, out = [], cs = st.chords;
    const { chart, back } = chartOf(st), said = (place) => `${T.placeName(wk.tonic + place)} (${T.placeDegree(place)})`;
    const put = (id, at, added, near, home, words) => {
      const label = added.map((c) => nameOf(key, c)).join(" ");
      if (n + added.length > MAX || out.some((x) => x.label === label)) return;
      out.push({ id, label, numerals: numeralsOf(key, added), near: withNumeral(key, near), home, words, chords: [...cs.slice(0, at), ...added, ...cs.slice(at)], sel: at + added.length - 1 });
    };
    const own = (c) => { const k = triadIn(c.q); return !!k && shade(st, chord(c.root, T.TABLES.quality[k])) === 0; };
    const is = (c, root, family) => c.root === root && T.thirdFamily(c.q) === family;
    if (!st.minor) {
      const root = T.up(st.tonic, -T.TABLES.fifth), minor = chord(root, "m"), v = { from: said(P.fourth + P["major third"]), to: said(P["flat six"]), last: said(P.fifth) };
      const at = cs.findIndex((c, i) => is(c, root, "maj") && !is(cs[(i + 1) % n], root, "min")), next = at < 0 ? cs[0] : cs[(at + 1) % n];
      const words = notesOf(next).includes(T.up(st.tonic, T.TABLES.fifth)) ? t("{from} falls a half step to {to}, then to {last}", v) : t("{from} falls a half step to {to}", v);
      if (at >= 0) put("iv", at + 1, [minor], cs[at], false, words);
      else if (is(cs[0], st.tonic, "maj") && !cs.some((c) => c.root === root)) put("iv", n, [chord(root, ""), minor], cs[0], true, words);
    }
    for (const o of T.variationOptions(chart, st.minor, true).filter((x) => x.rule === "applied-v7")) {
      const added = back(o.gives[0]), y = waitChord(key, added), x = waitChord(key, cs[o.at]), before = waitChord(key, cs[(o.at + n - 1) % n]);
      const climb = y && x && climbOf(y, x, wk, cl);
      if (climb && climb.outside && own(cs[o.at]) && !(before && climbOf(before, x, wk, cl))) put("dominant", o.at || n, [added], cs[o.at], !o.at, climb.words);
    }
    return out;
  }
  // A loop to start from, on the key's home note in a major key, else null; startWords names it, "G Em Am D (I vi ii V)"
  const startLoop = (st) => (st.minor ? null : START_LOOP.split(" ").map((r) => T.keyChords(st.tonic, keyOf(st).scale, []).find(([root, kind]) => T.numeral(root, kind, st.tonic) === r))
    .map(([root, kind]) => chord(root, T.TABLES.quality[kind])));
  const startWords = (st) => { const cs = startLoop(st); return cs && `${cs.map((c) => nameOf(keyOf(st), c)).join(" ")} (${START_LOOP})`; };
  // ---- two sections, one played after the other: what changes and how the first leads into the second
  //   steps    half steps from the first home note up to the second
  //   notes    how many of the seven notes of the first key the second keeps (Theory.sharedNotes)
  //   lean     on the same home note only: "darker" or "brighter" when the centre of gravity of the second section's notes on
  //            the line of fifths (Theory.linePlace, lineCentre) is at least one place away, a mode's step; else "level". Null on
  //            another home note: a loop lifted a half step lies five places to the flat side, and nobody would call it darker
  //   degrees  the first section's numerals when the second, on another home note, plays them all in a row; else null
  //   shared   the triads both play (a seventh chord by its triad), each {name, here, there}, its numerals in the two keys
  //   last, first   the two chords of the join, the same way, and `pull`, why the one goes to the other in the second key:
  //            the dominant's climb (climbOf) or the order of a phrase (phraseOf); null for the others
  function joins(a, b) {
    const ka = keyOf(a), kb = keyOf(b), home = a.tonic === b.tonic;
    const both = (c) => ({ name: nameOf(kb, c), here: numeralOf(ka, c), there: numeralOf(kb, c) });
    const triads = (st) => new Map(st.chords.flatMap((c) => { const k = triadIn(c.q); return k ? [[`${c.root} ${k}`, chord(c.root, T.TABLES.quality[k])]] : []; }));
    const centre = (st) => T.lineCentre(T.linePlace(st.chords.flatMap(notesOf).map((p) => T.between(st.tonic, p))));
    const [[an, ad], [bn, bd]] = [centre(a), centre(b)], further = bn * ad - an * bd, place = ad * bd;   // the centres are fractions
    const na = a.chords.map((c) => numeralOf(ka, c)), nb = b.chords.map((c) => numeralOf(kb, c));
    const last = a.chords[a.chords.length - 1], first = b.chords[0], y = waitChord(kb, last), x = waitChord(kb, first), theirs = triads(b);
    return { steps: T.between(a.tonic, b.tonic), notes: T.sharedNotes(a.tonic, a.minor, b.tonic, b.minor),
      lean: !home ? null : further >= place ? "brighter" : further <= -place ? "darker" : "level",
      degrees: !home && nb.some((_, i) => na.every((n, j) => nb[i + j] === n)) ? na : null,
      shared: [...triads(a)].filter(([id]) => theirs.has(id)).map(([, c]) => both(c)),
      last: both(last), first: both(first), pull: (y && x && climbOf(y, x, waitKey(b), clockOf(CLOCK))) || phraseOf(b, last, first) };
  }
  // The twelve-bar forms on the key's home note (Theory.BLUES_FORMS), a chord for each bar, or two of half a bar:
  // [{name, chords}]
  const forms = (st) => T.BLUES_FORMS.map((f) => ({ name: f.name,
    chords: T.bluesBars(f, st.tonic).flatMap((bar) => bar.map(([root, q]) => chord(root, q, null, 1 / bar.length))) }));

  // ---- an empty sketch: what to begin with, on its key alone. The home chord need not be there: a loop can stay away from it
  // firstChords: {own, others}, the key's triads in the order of the scale (a minor key's V and vii° too), and the triads from
  // outside it that the stock progressions on such a home play (Theory.SCHEMAS), those in the most of them first
  function firstChords(st) {
    const key = keyOf(st), triad = (root, family) => chord(root, T.TABLES.quality[family]), found = new Map();
    for (const s of T.SCHEMAS.filter((x) => x.minor === st.minor)) {
      for (const id of new Set(s.chords.map(([d, q]) => `${d} ${T.thirdFamily(q)}`))) found.set(id, (found.get(id) || 0) + 1);
    }
    return { own: T.keyChords(key.tonic, key.scale, ownNotes(st).slice(key.scale.length)).map(([root, kind]) => triad(root, kind)),
      others: [...found].map(([id, n]) => { const [d, family] = id.split(" "); return { n, c: triad(T.up(st.tonic, +d), family) }; })
        .filter((x) => shade(st, x.c) !== 0).sort((a, b) => b.n - a.n).map((x) => x.c) };
  }
  // A few loops for whoever has no idea yet, by their names in Theory.SCHEMAS (which ones, and their order, are our choice: a
  // style each, some that begin away from home, one that never goes there), then, in major, one with a diminished chord, which no
  // stock progression here holds: Jazz's I ♯i°7 ii7 (shapes.PROGRESSIONS), our V7 after it to bring it round: {name, styles, source, numerals, chords, home:
  // the place of the home chord, -1 when it is not played}
  const EXAMPLES = { major: ["double plagal", "three-chord loop, backwards", "doo-wop", "hopscotch", "two two-fives"],
    minor: ["Aeolian shuttle", "Dorian shuttle", "singer/songwriter in minor", "hopscotch in minor", "dominants into i and ♭VI", "ii-V-i in minor"] };
  const PASSING = "I ♯i°7 ii7";
  function examples(st) {
    const passing = { name: t("a passing diminished chord"), styles: ["jazz"], numerals: `${PASSING} V7`,
      source: t("The tab Jazz, figure J1, and the tab Moves that work, \"The passing diminished\"; the V7 that brings it round is our choice."),
      chords: [...T.PROGRESSIONS.find((p) => p.name === PASSING).chords, [T.TABLES.fifth, "7"]] };
    return [...EXAMPLES[modeOf(st)].map((name) => T.SCHEMAS.find((s) => s.name === name)), ...(st.minor ? [] : [passing])].map((x) => {
      const { name, styles, source, numerals, chords } = x;
      return { name, styles, source, numerals, chords: chords.map(([d, q]) => chord(T.up(st.tonic, d), q)), home: chords.findIndex(([d]) => d === 0) };
    });
  }

  // ---- by ear: what to play and what to listen for, from the loop as it is (claims of the theory, not heard)
  function earTips(st) {
    const r = readings(st), key = r.key, tips = [], c = st.chords[st.sel], tri = flipOf(c);
    tips.push({ play: t("Loop {chords} four times round.", { chords: `${st.chords.map((x) => nameOf(key, x)).join(" ")} (${numeralsOf(key, st.chords)})` }),
      listen: r.shape ? (r.arrives.length ? t("Whether it comes to rest on {chords}, as its shape says.", { chords: [...new Set(r.arrives.map((i) => r.names[i]))].join(" " + t("and") + " ") })
        : t("Whether it keeps moving without a place to rest, as its shape says."))
        : t("Where it seems to rest, and whether {home} feels like home.", { home: r.home }) });
    if (tri) {
      const [root, kind] = T.flip(tri[0], tri[1], "P"), p = chord(root, T.TABLES.quality[kind]);
      const j = junction(key, c, p), x = j.voices[0], v = { from: withDegree(key, x.from), to: withDegree(key, x.to) };
      tips.push({ play: t("Play {chord}, then {other} (its P), then {chord} again.", { chord: withNumeral(key, c), other: withNumeral(key, p) }),
        listen: x.up ? t("Only {from} moves, a half step up to {to}: the colour turns while the root stays.", v)
          : t("Only {from} moves, a half step down to {to}: the colour turns while the root stays.", v) });
    }
    const js = junctions(st).filter((j) => j.held.length === 2 && !j.back);
    if (js.length) {
      const j = js[0];
      tips.push({ play: t("Play {from} → {to} slowly and sing {notes} through the change.", { from: withNumeral(key, st.chords[j.at]), to: withNumeral(key, st.chords[j.at + 1]),
        notes: j.held.map((x) => withDegree(key, x)).join(" " + t("or") + " ") }),
        listen: t("The held notes glue the two chords: the sung note never has to move.") });
    }
    if (st.chords.length === 4) {
      tips.push({ play: t("Hear the two other orders under What to try, Reorder it, each played as long as yours."),
        listen: t("Whether the loop still comes to rest where it did: the shape changes with the order, the chords do not.") });
    }
    return tips;
  }

  // ---- keeping: the sketch as plain data, and the list kept in a storage (localStorage, or a stand-in)
  const serial = (st) => ({ tonic: st.tonic, minor: !!st.minor, tempo: st.tempo,
    chords: st.chords.map((c) => [c.root, c.q, c.bass, c.bars]) });
  const isPc = (x) => Number.isInteger(x) && x >= 0 && x < T.N;
  function unserial(o) {
    if (!o || !isPc(o.tonic) || !Array.isArray(o.chords) || o.chords.length > MAX) return null;
    const chords = o.chords.map((c) => (Array.isArray(c) && isPc(c[0]) && Object.hasOwn(Q, c[1]) && (c[2] === null || isPc(c[2]))
      && LENGTHS.includes(c[3]) ? chord(c[0], c[1], c[2], c[3]) : null));
    if (chords.includes(null)) return null;
    const tempo = Number.isFinite(o.tempo) ? Math.min(TEMPO.high, Math.max(TEMPO.low, Math.round(o.tempo))) : TEMPO.start;
    return { tonic: o.tonic, minor: !!o.minor, tempo, chords, sel: 0 };
  }
  function shelf(storage, place = "transcriptor.sketches") {
    const read = () => {
      try {
        const v = JSON.parse(storage.getItem(place));
        return v && typeof v === "object" && !Array.isArray(v) ? v : {};
      } catch (e) { return {}; }
    };
    const write = (all) => { try { storage.setItem(place, JSON.stringify(all)); return true; } catch (e) { return false; } };
    return {
      list: () => Object.entries(read()).map(([name, v]) => ({ name, heard: !!(v && v.heard), note: String((v && v.note) || ""),
        saved: v && v.saved, sketch: unserial(v && v.sketch) })).filter((x) => x.sketch).sort((a, b) => a.name.localeCompare(b.name)),
      save(name, st, now = "") {
        const all = read(), old = all[name] || {};
        all[name] = { sketch: serial(st), heard: false, note: String(old.note || ""), saved: now };   // changed: not heard again
        return write(all);
      },
      mark(name, fields) {
        const all = read();
        if (!all[name]) return false;
        if ("heard" in fields) all[name].heard = !!fields.heard;
        if ("note" in fields) all[name].note = String(fields.note);
        return write(all);
      },
      remove(name) { const all = read(); delete all[name]; return write(all); },
    };
  }

  return { treeLink, LENGTHS, LOOP, MAX, BEATS, TEMPO, START, VOICE, VIEW, SIDE, COLS, ROWS, chord, sameChord, kindOf, flipOf, triadOf,
    tonesOf, notesOf, midisOf, voiceLedMidis, midisToChord, FEELS, feelEvents, midiFile, chordId, keyOf, majorHome, nameOf, numeralOf, withNumeral, withDegree, inKey, panelChord, barsText, barsWords, readBars,
    seconds, readKey, parse, line, start, copy, edits, junction, junctions, noteWords, moveName, lattice, pcAt, pitchAt, triMidis, cellAt, withBass, placeAt, place, drawnMidis,
    neighbours, readings, suggestions, guideLine, guideMidis, withNote, colours, ladder, shade, tries, otherSections, joins, colourLoop, startLoop, startWords, forms, firstChords, examples, earTips, serial, unserial, shelf, CLOCKS, waitKey, waitChord, fromWait, waits, waitKeyName };
}
if (typeof module !== "undefined") module.exports = sketchMusic;
