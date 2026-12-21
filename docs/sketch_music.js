// ---------------------------------------------------------------- the sketch (pure functions, run in Node by
// scripts/sketch_page_test.py)
// A sketch is a key (tonic, minor), a tempo and 2 to 8 chords, each {root, q, bass, bars}: its root and bass as pitch
// classes (bass null: the root), its quality as hearsight/webui/theory.js's tables write it ("", "m", "7", "maj7"...)
// and its length in bars. Every rule of music is Theory's (T): the qualities' notes, the chords' names (shapeName) and
// numerals (keyChord, numeral), the flips (flip), the short name of a move (changeLabel), the voices that move
// (voices), strong and weak moves, the shape, the modes that fit and a loop read in a mode, the key's chords, the three
// orders and the pairings (reorderings, rootPairings), the steps of another progression (variationOptions, Apply,
// Words), the reading of typed names (typedChart, readChordName). What is the page's own: the voicing (the bass low,
// the other notes each at one pitch, as the guides' figures play them), the drawing of the map (from Theory's Tonnetz
// pad layout, padNote), which copy of a chord the path takes, the line of text a sketch is written as, the edits and
// the kept list. Limits: the shape is read for four chords of the same length (theory.js's shape takes one root a
// slot); the modes' reading for triads only; a chord of a quality the shapes do not list (6/9, 7♭9...) gets its
// triad's numeral, its quality after it.
function sketchMusic(T) {
  "use strict";
  const Q = T.TABLES.qualities, VT = T.TABLES.variations;
  const LENGTHS = [0.5, 1, 2], MIN = 2, MAX = 8, BEATS = 4;      // bars a chord may last; chords in a loop; beats a bar
  const TEMPO = { low: 40, high: 200, start: 90 };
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
  function voiceLedMidis(chords) {
    const out = [];
    let prevUpper = null;
    for (const c of chords) {
      const bass = VOICE.bass + (c.bass === null ? c.root : c.bass);
      if (!prevUpper) {
        const m = midisOf(c);
        prevUpper = m.slice(1);
        out.push(m);
        continue;
      }
      const center = prevUpper.reduce((a, b) => a + b, 0) / prevUpper.length;
      const upper = tonesOf(c).map((p) => nearestPitch(p, center)).sort((a, b) => a - b);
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
  //   comp   light syncopated groove (beat 1 full + bass, beat 2.5 push, beat 4 pickup)
  const FEELS = ["block", "pulse", "comp"];
  function feelEvents(c, len, notes, feel = "block") {
    const bass = notes.slice(0, 1), upper = notes.slice(1);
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
      return hits.map((h) => ({
        at: h.f * len,
        dur: h.d * len,
        midis: h.full || !upper.length ? notes : upper,
        bassHit: h.full,
      }));
    }
    return [{ at: 0, dur: len, midis: notes, bassHit: true }];
  }
  function midiFile(st, opts = {}) {
    const ppq = 480;
    const seq = opts.chords || st.chords || [];
    const feel = FEELS.includes(opts.feel) ? opts.feel : "block";
    const voicings = opts.voiceLead !== false ? voiceLedMidis(seq) : seq.map(midisOf);
    const events = [];
    const tempoChanges = [];
    let cursor = 0;
    let curTempo = null;
    for (let i = 0; i < seq.length; i++) {
      const t = Math.max(40, Math.min(200, seq[i]._tempo || st.tempo || 90));
      if (t !== curTempo) {
        tempoChanges.push({ tick: cursor, tempo: t });
        curTempo = t;
      }
      const lenTicks = Math.max(1, Math.round(seq[i].bars * BEATS * ppq));
      const hits = feelEvents(seq[i], lenTicks, voicings[i], feel);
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
  // How a figure's element says its chord (as the guides' triangles do): "0M", "9m" for a major or minor triad, else
  // its root and notes
  const chordId = (c) => { const t = flipOf(c); return t ? t[0] + (t[1] === "maj" ? "M" : "m") : c.root + ":" + notesOf(c).join("."); };

  // ---- the key and names
  const modeOf = (st) => (st.minor ? "minor" : "major");
  const keyOf = (st) => ({ ...T.key(st.tonic, modeOf(st)), mode: modeOf(st) });
  // The major home the steps of another progression count from: the key's tonic, or the relative major of a minor key
  const majorHome = (st) => (st.minor ? T.up(st.tonic, -VT.degrees.minorHome) : st.tonic);
  const nameOf = (key, c) => T.shapeName([c.root, c.q], key.names) + (c.bass === null ? "" : "/" + key.names[c.bass]);
  function numeralOf(key, c) {
    let base;
    if (T.SHAPES.includes(c.q)) base = T.keyChord([c.root, c.q], key.tonic, key.mode).numeral;
    else {
      const k = triadIn(c.q);
      base = (k ? T.numeral(c.root, k, key.tonic, key.scale) : T.degree(c.root, key.tonic, key.scale)) + ` (${c.q})`;
    }
    return base + (c.bass === null ? "" : "/" + T.degree(c.bass, key.tonic, key.scale));
  }
  const inKey = (key, c) => notesOf(c).every((p) => key.scale.includes(p));
  const panelChord = (key, c) => ({ name: nameOf(key, c), root: c.root, pcs: notesOf(c), notes: midisOf(c) });

  // ---- lengths, the line of text
  const barsText = (b) => (b < 1 ? "1/" + Math.round(1 / b) : String(b));
  const barsWords = (b) => (b === 1 ? t("1 bar") : b < 1 ? t("½ bar") : t("{n} bars", { n: b }));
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
      if (st.chords.length <= MIN) return null;
      const out = copy(st);
      out.chords.splice(i, 1);
      out.sel = Math.min(i, out.chords.length - 1);
      return out;
    },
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
      if (chords.length < MIN || chords.length > MAX) return null;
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
    const names = (ps) => ps.map((p) => key.names[p]);
    return { from: nameOf(key, a), to: nameOf(key, b), distance: d, move: T.TABLES.moves[d], strong: T.strong(a.root, b.root),
      name: moveName(key, a, b), held: names(xs.filter((p) => ys.includes(p))),
      voices: T.voices(xs, ys).map((v) => ({ from: key.names[v.from], to: key.names[v.to], steps: v.steps, up: v.up })) };
  }
  // A junction's notes in words: "C E held; G up to A"
  function noteWords(j) {
    const moved = j.voices.map((v) => (v.up ? t("{from} up to {to}", v) : t("{from} down to {to}", v))).join(", ");
    return [j.held.length ? t("{notes} held", { notes: j.held.join(" ") }) : t("no note held"), moved].filter(Boolean).join("; ");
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
  // Unwrapped MIDI pitch of a Tonnetz point (same rule as tonnetz.html): moving right (+7) or up-right (+4) climbs octaves.
  // Extreme corners outside [36, 79] are shifted as a whole triad by octaves (T.N) so every tapped triangle stays audible.
  const midiAt = (tonic, c, r) => VOICE.upper + T.between(VOICE.from, tonic) + T.padNote("tonnetz", (c + r) / 2, (r - c) / 2);
  function triMidis(tonic, corners) {
    const raw = corners.map((k) => {
      const [c, r] = typeof k === "string" ? k.split(",").map(Number) : k;
      return midiAt(tonic, c, r);
    });
    let shift = 0;
    while (raw[0] + shift < 36) shift += T.N;
    while (raw[0] + shift > 72) shift -= T.N;
    return raw.map((m) => m + shift);
  }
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
    const lat = lattice(st.tonic), cs = st.chords, first = cs[0], t = flipOf(first);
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
  // The three chords one flip from chord i, each at its copy beside the chord's (they share an edge with it)
  function neighbours(st, placed, i) {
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
    const home = majorHome(st);
    const chart = st.chords.map((x) => [T.between(home, x.root), x.q, x.bass === null ? null : T.between(home, x.bass)]);
    const back = ([r, q, b]) => chord(T.up(home, r), q, b === null ? null : T.up(home, b));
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
      steps.push({ label: (fam === "rotating" ? v.chart : o.gives).map(chartName).join(" "), rule: rule.name, source: rule.source,
        words: T.variationWords(chartName, chart, o, st.minor, true),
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
  const waitChord = (key, c) => T.waitChordOf(key.names[c.root], Q[c.q].tones);
  const fromWait = (w) => chord(T.clockNote(w.place, clockOf(12)), T.waitQuality(w));   // a sketch's chord, one bar
  // A step of the ring: "cadence" (into the tonic by V/X, vii°/X or a tritone substitute), "settles", "holds", "on"
  const stepKind = (why, next, key, cl) => (!why ? "on" : why === "prolongs" ? "holds"
    : T.TABLES.waiting.cadential.includes(why) && T.isTonic(next, key, cl) ? "cadence" : "settles");
  function waits(st, n = 12, pop = false) {
    const key = keyOf(st), wk = waitKey(st), cl = clockOf(n), ws = st.chords.map((c) => waitChord(key, c));
    const unread = st.chords.filter((c, i) => !ws[i]).map((c) => nameOf(key, c));
    if (unread.length) return { key: wk, clock: n, unread };
    const ring = T.waitRing(ws, wk, cl, pop), [home, score] = T.waitHome(ws, cl, pop, wk.tonic);
    const piles = T.waitPile(ws, wk, cl, pop), nx = T.nextChords(piles[st.sel], wk, cl, pop);
    const item = (it) => ({ chords: it.chords.map(fromWait), why: it.why, waits: it.waits });
    return { key: wk, clock: n, unread, chords: ws, home, score,
      steps: ring.map((why, i) => ({ why, kind: stepKind(why, ws[(i + 1) % ws.length], wk, cl) })),
      homeSteps: T.waitRing(ws, home, cl, pop).map((why, i) => ({ why, kind: stepKind(why, ws[(i + 1) % ws.length], home, cl) })),
      piles: piles.map((p) => ({ chords: p.map((w) => T.placeName(w.place) + T.waitQuality(w)), waits: T.waitCount(p, wk, cl) })),
      ending: T.waitEnding(ws[ws.length - 2] || ws[0], ws[ws.length - 1], wk, cl),
      next: { resolve: nx.resolve.map(item), prolong: nx.prolong.map(item), tension: nx.tension.map(item), home: nx.home.map(item) } };
  }
  // A key of the rules in words: "D major", "B♭ dorian" (Theory.placeName)
  const waitKeyName = (k) => T.placeName(k.tonic) + " " + k.mode;

  // ---- by ear: what to play and what to listen for, from the loop as it is (claims of the theory, not heard)
  function earTips(st) {
    const r = readings(st), key = r.key, tips = [], c = st.chords[st.sel], tri = flipOf(c);
    tips.push({ play: t("Loop {chords} four times round.", { chords: st.chords.map((x) => nameOf(key, x)).join(" ") }),
      listen: r.shape ? (r.arrives.length ? t("Whether it comes to rest on {chords}, as its shape says.", { chords: [...new Set(r.arrives.map((i) => r.names[i]))].join(" " + t("and") + " ") })
        : t("Whether it keeps moving without a place to rest, as its shape says."))
        : t("Where it seems to rest, and whether {home} feels like home.", { home: r.home }) });
    if (tri) {
      const [root, kind] = T.flip(tri[0], tri[1], "P"), p = chord(root, T.TABLES.quality[kind]);
      const j = junction(key, c, p), v = j.voices[0];
      tips.push({ play: t("Play {chord}, then {other} (its P), then {chord} again.", { chord: nameOf(key, c), other: nameOf(key, p) }),
        listen: v.up ? t("Only {from} moves, a half step up to {to}: the colour turns while the root stays.", v)
          : t("Only {from} moves, a half step down to {to}: the colour turns while the root stays.", v) });
    }
    const js = junctions(st).filter((j) => j.held.length === 2 && !j.back);
    if (js.length) {
      const j = js[0];
      tips.push({ play: t("Play {from} → {to} slowly and sing {notes} through the change.", { from: j.from, to: j.to, notes: j.held.join(" " + t("or") + " ") }),
        listen: t("The held notes glue the two chords: the sung note never has to move.") });
    }
    if (st.chords.length === 4) {
      tips.push({ play: t("Hear the two other orders under What to try, each played as long as yours."),
        listen: t("Whether the loop still comes to rest where it did: the shape changes with the order, the chords do not.") });
    }
    return tips;
  }

  // ---- keeping: the sketch as plain data, and the list kept in a storage (localStorage, or a stand-in)
  const serial = (st) => ({ tonic: st.tonic, minor: !!st.minor, tempo: st.tempo,
    chords: st.chords.map((c) => [c.root, c.q, c.bass, c.bars]) });
  const isPc = (x) => Number.isInteger(x) && x >= 0 && x < T.N;
  function unserial(o) {
    if (!o || !isPc(o.tonic) || !Array.isArray(o.chords) || o.chords.length < MIN || o.chords.length > MAX) return null;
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

  return { LENGTHS, MIN, MAX, BEATS, TEMPO, START, VOICE, VIEW, SIDE, COLS, ROWS, chord, sameChord, kindOf, flipOf, triadOf,
    tonesOf, notesOf, midisOf, voiceLedMidis, midisToChord, FEELS, feelEvents, midiFile, chordId, keyOf, majorHome, nameOf, numeralOf, inKey, panelChord, barsText, barsWords, readBars,
    seconds, readKey, parse, line, start, copy, edits, junction, junctions, noteWords, moveName, lattice, pcAt, triMidis, placeAt, place,
    neighbours, readings, suggestions, earTips, serial, unserial, shelf, CLOCKS, waitKey, waitChord, fromWait, waits, waitKeyName };
}
if (typeof module !== "undefined") module.exports = sketchMusic;
