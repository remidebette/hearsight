/* What the pages of the guides share (docs/start.html, notes.html, chords.html, loops.html, keys.html, change.html,
   shapes.html, otherkeys.html, blues.html, jazz.html, chains.html, the sketchpad sketch.html and the scale network scales.html): the light / dark button, the Sound menu, the folds a link opens and
   the contents' highlight, then, once the music theory has loaded, the key chosen in the bar at the top and what the
   figures of several pages use. One copy, so that no page keeps its own (each page's own figures are in its own
   script).

   The method. A classic script, read at the end of each page's <body>, before the page's own script. Once
   hearsight/webui/theory.js has loaded (GuideTheory.run, docs/guide_theory.js), it builds the key and the helpers and
   hands them to each page's script as `g` (TheoryPages.run(fn): fn(g), at once if they are there, else when they are):
   - the music helpers: N, up, between, kindOf, chord, nameIn, name, key, tones, FLIPS, chain (the shortest chain of
     flips), board (the taps and the light of the playable Tonnetz), numeralIn, numeral, gridNote (a note of the
     Tonnetz drawn round a root), noteMoves (what the notes do from one chord to another), moveStart (the chord a
     figure of moves starts from), isHome and homeMarks (the key's home chord kept in sight on every drawing of
     chords), shapeGrid (a chord of any shape drawn on the grid round the key's home note: docs/shapes.html, jazz.html,
     blues.html), sketchLink (a figure's "Open in Sketchpad"), loopLines (the two lines under a loop: Tagg's positions, the shape and where it arrives);
   - the clock of the twelve notes, drawn once and lit (clock: docs/notes.html, chords.html, shapes.html);
   - the sound: sound(chord, key) (docs/guide_sound.js, shown on the on-screen Exquis, docs/guide_exquis.js), a note
     alone (soundNote),
     modeKey, ownKey, playKey; playSeq and stopExtra, one sequence of chords at a time on the page, g.extra the one
     playing; g.beforePlay(f): f runs before a sequence starts (loops.html stops its own "Play the loop");
   - the key: g.names, g.tonic, g.minor (read when the key changes); g.onKey(f): f runs after a new key is set (the
     menus, or the keyboard's own key), in the order the pages registered them.
   Limits: needs the bar's #pl-tonic and #pl-mode; without the music theory (a page opened from disk, its modules
   not found) nothing is built and the figures stay as written in the HTML. */

// Theme toggle (shared with the other guides) and table-of-contents highlight
(function () {
  // The ◐ button: one light / dark choice for the whole app (transcriptor.theme, kept as JSON as the app's pages keep
  // it), set when the page loads by the script in <head>
  const root = document.documentElement;
  document.getElementById("theme-btn").onclick = () => {
    const dark = root.dataset.theme ? root.dataset.theme === "dark" : matchMedia("(prefers-color-scheme: dark)").matches;
    root.dataset.theme = dark ? "light" : "dark";
    try { localStorage.setItem("transcriptor.theme", JSON.stringify(root.dataset.theme)); } catch (e) {}
  };
  // The sound menu in the bar at the top, its status under it (the lights' switch is on the on-screen Exquis); every
  // note the figures play is among those GuideSound decodes when the page loads (MIDI 36 to 79), so that the first
  // chord is sampled
  GuideSound.controls(document.getElementById("guide-sound"), { status: document.getElementById("guide-sound-status") });
  // A link to a part folded in a "More" opens the folds round it and goes there: on load (once every figure is
  // drawn, so the place does not move after), on a change of the hash, and on a link to the hash already set
  const reveal = (id, always) => {
    const el = id && document.getElementById(id);
    if (!el) return;
    let shut = false;
    for (let d = el.closest("details"); d; d = d.parentElement.closest("details")) if (!d.open) { d.open = true; shut = true; }
    if (shut || always) el.scrollIntoView();
  };
  const hashId = () => decodeURIComponent(location.hash.slice(1));
  addEventListener("DOMContentLoaded", () => reveal(hashId(), true));
  addEventListener("hashchange", () => reveal(hashId(), false));
  document.addEventListener("click", (e) => {
    const a = e.target.closest('a[href^="#"]');
    if (a && a.getAttribute("href") === location.hash) reveal(hashId(), false);
  });
  const links = [...document.querySelectorAll('nav.toc a[href^="#"]')];
  const targets = links.map((a) => document.querySelector(a.getAttribute("href"))).filter(Boolean);
  if (!("IntersectionObserver" in window)) return;
  const io = new IntersectionObserver((entries) => {
    for (const e of entries) if (e.isIntersecting) {
      links.forEach((a) => a.classList.toggle("on", a.getAttribute("href") === "#" + e.target.id));
    }
  }, { rootMargin: "0px 0px -75% 0px" });
  targets.forEach((t) => io.observe(t));
})();

// The pages' scripts wait here for the key and the helpers
var TheoryPages = (function () {
  let shared = null;
  const waiting = [];
  return {
    run(fn) { if (shared) fn(shared); else waiting.push(fn); },
    start(g) { shared = g; for (const fn of waiting.splice(0)) fn(g); },
  };
})();

GuideTheory.run(function () {
  if (!document.getElementById("pl-tonic")) return;
  const N = Theory.N;  // notes on the clock: Theory's tables are all for 12
  let names = Theory.NAMES.major[0];  // the 12 notes as the key chosen spells them: C major to begin with
  const { up, between } = Theory;
  // A chord's kind: major, minor or, in the two figures of loops only, diminished (no triangle is diminished)
  const kindOf = (c) => (c.aug ? "aug" : c.dim ? "dim" : c.min ? "min" : "maj");   // aug: the Cube Dance's and H's figures
  const chord = (root, kind) => ({ root, min: kind === "min", dim: kind === "dim" });
  // dim7: a diminished seventh chord, in the two figures of the P and R cycles only; shape: a chord of any shape
  // (Theory.SHAPES: "maj7", "m7♭5", "sus4"...), the page of shapes (docs/shapes.html)
  const shaped = (c) => typeof c.shape === "string";
  const nameIn = (spelling, c) => (shaped(c) ? Theory.shapeName([c.root, c.shape], spelling)
    : spelling[c.root] + (c.dim7 ? "°7" : c.aug ? "+" : c.dim ? "°" : c.min ? "m" : ""));
  // A chord's name in the key `k` (Theory.key), its root on the letter of its degree (Theory.chordNames): C♯°7, not D♭°7, in C
  const qualityOf = (c) => (shaped(c) ? c.shape : c.dim7 ? "dim7" : Theory.TABLES.quality[kindOf(c)]);
  const nameInKey = (k, c) => nameIn(Theory.chordNames([c.root, qualityOf(c)], k.tonic, k.scale, k.names), c);
  const name = (c) => nameInKey(playKey(), c);
  const key = (c) => (shaped(c) ? c.root + ":" + c.shape : c.root + (c.dim7 ? "s" : c.aug ? "a" : c.dim ? "d" : c.min ? "m" : "M"));
  const tones = (c) => (shaped(c) ? Theory.shapeNotes([c.root, c.shape]) : c.dim7 ? Theory.octaNotes([c.root, "dim7"]) : Theory.chordNotes(c.root, kindOf(c)));
  const flipOf = (letter) => (c) => chord(...Theory.flip(c.root, kindOf(c), letter));
  const FLIPS = { P: flipOf("P"), L: flipOf("L"), R: flipOf("R") };

  // The shortest chain of flips from a to b: breadth first over the 24 triads ("" for the same chord)
  function chain(a, b) {
    const seen = { [key(a)]: "" };
    for (let layer = [a]; layer.length;) {
      const next = [];
      for (const c of layer) {
        if (key(c) === key(b)) return seen[key(c)];
        for (const f in FLIPS) {
          const d = FLIPS[f](c);
          if (!(key(d) in seen)) { seen[key(d)] = seen[key(c)] + f; next.push(d); }
        }
      }
      layer = next;
    }
    return "";
  }

  // Sound: the root low, and the three notes each at its one pitch between G3 and F♯4, so that a note two
  // chords share does not move. Played by docs/guide_sound.js: it never waits for the samples, so the loops keep
  // their time. The chord is shown on the on-screen Exquis (docs/guide_exquis.js), and lit on the keyboard when its
  // switch is on, in the key `k` of its figure; a figure with no key shows it in the key the pads already
  // show (pads.for), so that its chords do not move the pads: a new tonic places pad 0 again.
  // Struck as a block or an arpeggio as the bar's Chords menu says (GuideSound); the pads fill as its notes start.
  // Unified Tonnetz sounding (shared by theory_pages.js, tonnetz.html and sketch.html):
  //   tonnetzNoteMidi(pc)                   single pitch in the home octave (G3..F♯4, MIDI 55..66)
  //   tonnetzChordMidis(root, pcs)          bass at C2..B2 (36..47) + upper tones in G3..F♯4
  //   tonnetzMidi(tonic, offset)            unwrapped pitch on the Tonnetz (every step right or up is higher, no octave fold)
  const TONNETZ_BASS = 36, TONNETZ_UPPER = 55, TONNETZ_FROM = 7;
  const tonnetzNoteMidi = (pc) => TONNETZ_UPPER + between(TONNETZ_FROM, pc);
  const tonnetzChordMidis = (root, pcs) => [TONNETZ_BASS + root, ...pcs.map(tonnetzNoteMidi)];
  const tonnetzMidi = (tonic, offset = 0) => tonnetzNoteMidi(tonic) + offset;
  function sound(c, k, seconds = 1.1) {
    const notes = tonnetzChordMidis(c.root, tones(c)), inside = pads.for(c, k);
    const onsets = GuideSound.strike(notes, seconds);
    GuideExquis.show({ name: nameInKey(inside, c), root: c.root, pcs: tones(c), notes }, inside, { onsets });
  }
  // One note alone (the clocks of docs/notes.html), struck at its one pitch among the chords' notes (G3 to F♯4) and
  // shown on the on-screen Exquis as a chord of that one note, in the key `k` (none: the key the pads show). Pure with
  // `sound`: scripts/guide_page_test.py runs it in Node.
  function soundNote(pc, k) {
    const midi = tonnetzNoteMidi(pc), inside = pads.for({ root: pc, min: false }, k);
    const onsets = GuideSound.strike([midi], 1.1);
    GuideExquis.show({ name: inside.names[pc], root: pc, pcs: [pc], notes: [midi] }, inside, { onsets });
  }
  // The key on the pads: a figure's own key when it has one, else the key already shown, else (nothing shown yet)
  // the chord's own key (own(c)); the key used is kept. set(key): a key put on the pads (the "Play it" menu).
  // Pure: scripts/guide_page_test.py runs it, with `sound`, in Node.
  function padKeys(own) {
    let shown = null;
    return {
      for(c, k) { shown = k || shown || own(c); return shown; },
      set(k) { shown = k; return k; },
    };
  }
  // A key for the on-screen Exquis: a home note and a mode (its scale and its spelling)
  const modeKey = (home, mode) => Theory.key(home, mode);
  // A chord with no key around it, before any key is on the pads: its root as the tonic of the major scale (a major
  // chord) or of the natural minor one (a minor or diminished chord, whose flat fifth then shows outside the scale)
  const ownKey = (c) => modeKey(c.root, c.min || c.dim || c.dim7 ? "minor" : "major");
  const pads = padKeys(ownKey);

  // The key chosen in the bar at the top (#pl-tonic, #pl-mode: the key of every page of the guide)
  const tonicEl = document.getElementById("pl-tonic"), modeEl = document.getElementById("pl-mode");
  let tonic = 0, minor = false;
  // A chord's numeral, its root's plain degree above `home` (theory.numeral with no scale: ♯IV, ♭VI); `scale`: the
  // notes of a mode, whose own notes take their steps (the Locrian ♭V)
  const numeralIn = (home, c, scale) => Theory.numeral(c.root, kindOf(c), home, scale);
  const numeral = (c) => numeralIn(tonic, c);
  const playKey = () => modeKey(tonic, minor ? "minor" : "major");   // the key chosen, for the on-screen Exquis
  for (let t = 0; t < N; t++) tonicEl.appendChild(document.createElement("option")).value = t;

  function setKey() {
    const mode = minor ? "minor" : "major";
    names = Theory.NAMES[mode][tonic];
    [...tonicEl.options].forEach((o, t) => { o.textContent = Theory.NAMES[mode][t][t]; });
    // The key chosen goes on the pads, nothing struck: the figures with no key then stay in it
    GuideExquis.show(null, pads.set(playKey()));
  }

  // What the figures play: one sequence of chords at a time on a page, never together with "Play the loop" (loops.html).
  // steps: [{chord, key, ...}], one a beat, round and round or once (key: the figure's, for the on-screen Exquis;
  // none: the key the pads already show; `play`: a step's own sound in place of the chord's, as Jazz's guide tones);
  // show(step) lights what sounds, done() clears it.
  let extra = null;
  function stopExtra() {
    if (!extra) return;
    clearInterval(extra.timer);
    const done = extra.done;
    extra = null;
    done();
  }
  // `ms`: each chord's time (Start's loops are slower than the figures' 1.1 s)
  function playSeq(steps, round, show, done, ms = 1100) {
    stopExtra();
    for (const f of beforePlay) f();
    let i = 0;
    const tick = () => {
      if (i >= steps.length) {
        if (!round) { stopExtra(); return; }
        i = 0;
      }
      show(steps[i]);   // lit first, so that what is lit is what sounds
      if (steps[i].play) steps[i].play(); else sound(steps[i].chord, steps[i].key, ms / 1000);
      i += 1;
    };
    extra = { timer: setInterval(tick, ms), done };
    tick();
  }

  // The note at [x, y] of the Tonnetz drawn round a chord's root at [0, 0]: [half edges across, rows up], so a fifth
  // is [2, 0], a major third [1, 1], a minor third [1, -1]. Read as the pads of the Tonnetz layout (Theory.padNote:
  // up-right a major third, up-left a minor third down). Pure: run in Node with moveFigure, danceGrid and changeFigure.
  function gridNote(root, at) {
    return Theory.up(root, Theory.padNote("tonnetz", (at[0] + at[1]) / 2, (at[1] - at[0]) / 2));
  }
  // What the notes do from chord a to chord b ([root, kind]), with the key's note names `names`, from theory.js
  // (Theory.held, halfSteps, voiceLeading): the notes kept; each note that goes paired with a note that comes, one
  // each, the pairing that moves least in all (the first in order on a tie: C to F, E to F and G to A), how far and
  // which way (Theory.voiceLeading, triads.voice_leading: the steps add up to the half steps, checked); the half steps
  // in all; and the words "keeps C and G, the root and the fifth; E moves down a half step to E♭: 1 half step in all".
  // A note that goes is named as the first chord writes it, a note that comes as the second does (Theory.triadNames): from
  // C to E, G up a half step to G♯. Pure: run in Node with moveFigure.
  function noteMoves(a, b, names) {
    // the words in the page's language (Util.t); none where Node runs this function alone: the English
    const t = typeof Util === "object" ? Util.t : (s, v) => (v ? s.replace(/\{(\w+)\}/g, (m, k) => String(v[k])) : s);
    const notes = Theory.chordNotes(...a), kept = Theory.held(a, b), total = Theory.halfSteps(a, b);
    const list = (xs) => (xs.length < 2 ? xs.join("") : t("{a} and {b}", { a: xs.slice(0, -1).join(", "), b: xs[xs.length - 1] }));
    const moves = Theory.voiceLeading(a, b), own = Theory.triadNames(a, names), its = Theory.triadNames(b, names);
    const role = ["root", "third", "fifth"], how = (n) => (n === 1 ? t("a half step") : n === 2 ? t("a whole step") : t("{n} half steps", { n }));
    const the = { root: t("the root"), third: t("the third"), fifth: t("the fifth") };
    const keeps = kept.length ? t("keeps {notes}, {roles}", { notes: list(kept.map((p) => own[p])), roles: list(kept.map((p) => the[role[notes.indexOf(p)]])) })
      : t("keeps no note");
    const went = moves.map((m, i) => {
      const v = { from: own[m.from], how: how(m.steps), to: its[m.to] };
      if (i) return m.up ? t("{from} up {how} to {to}", v) : t("{from} down {how} to {to}", v);
      return m.up ? t("{from} moves up {how} to {to}", v) : t("{from} moves down {how} to {to}", v);
    });
    const said = { keeps, went: list(went), total };
    return { kept, moves, total, words: total === 1 ? t("{keeps}; {went}: 1 half step in all", said) : t("{keeps}; {went}: {total} half steps in all", said) };
  }
  // The chord a figure of moves starts from: the key's home chord, or the chord R of it when the other kind is
  // chosen ("from major", "from minor"); the figures of moves, H and the antiprism
  function moveStart(m) {
    const home = [tonic, minor ? "min" : "maj"], c = !m.from || m.from === home[1] ? home : Theory.flip(tonic, home[1], "R");
    return { root: c[0], min: c[1] === "min" };
  }

  // Building a chord by hand on a drawing of the Tonnetz (every drawing whose triangles are .tr polygons with
  // data-root and data-min, a fifth to the right and a major third up to the right). What a finger or the mouse can
  // touch: a note (round each corner), a side (a band along it: two notes, a fifth or a third) or a triangle (its
  // middle, away from its sides: a major or minor chord). A quick tap on a triangle is left to the drawing's own
  // click, as before; a tap on a note or a side, or a press held and swept over more of them, builds a chord of every
  // note touched, named from the left note of the first thing touched (Theory.builtChord: C triangle then the side
  // G-B♭ is C7, two minor thirds in a row C°, the side C-G then F Csus4; our rule). With a mouse or a finger the sweep
  // starts at once: one finger on the drawing plays it, as on an instrument (touch-action none, set before the first
  // press), and two fingers scroll the page, or the drawing's box when it is wider than the screen. A hold of 180 ms
  // was too long for a quick sweep: a finger moving sooner scrolled the page. Start's story (data-tz-hold) keeps that
  // hold (HOLD ms without moving), since a swipe there turns its steps. The sweep is silent, its parts drawn and the chord's name shown as they come; on release the chord sounds
  // once: the drawing's own onBuilt(b) runs, with b: {tonic,
  // notes, items, chord: builtChord's answer or null, name} (set by onBuilt(svg, f)), or, without one, the chord plays and its name shows.
  // The touched parts are drawn over the triangles (.tz-built) until the next tap. Pure geometry: tzGeometry, tzHit.
  // The bar's Tonnetz menu (GuideSound.tonnetz(), read at each press) narrows this, so that a slip does not play
  // something else: "triads", a sweep that names a chord of three notes (°, +, sus2, sus4 besides the triangles);
  // "sevenths" (the default), of up to four notes; "extensions", of any size; "all", everything, a lone note and
  // notes that name nothing. Outside "all", a sweep keeps the longest start of it that names a chord (tzNamed). A tap
  // on a note plays that note, and a tap on a side its two notes, under every choice. A note drawn on the Tonnetz
  // takes the whole of its drawn circle, not only the zone round the corner (a finger's tap is wide).
  const HOLD = 180, TZ = { node: 0.17, band: 0.12 };
  const TZ_MOST = { triads: 3, sevenths: 4, extensions: Infinity, all: Infinity };
  const tzMode = () => (typeof GuideSound !== "undefined" && GuideSound.tonnetz ? GuideSound.tonnetz() : "sevenths");
  // The corners of a triangle and their notes: a major triangle points up, a minor one down; of its two corners on a
  // level, the left one is the root and the right one the fifth, the third the corner alone
  function tzCorners(pts, root, min) {
    const lone = min ? pts.reduce((a, b) => (b[1] > a[1] ? b : a)) : pts.reduce((a, b) => (b[1] < a[1] ? b : a));
    const [l, r] = pts.filter((p) => p !== lone).sort((a, b) => a[0] - b[0]);
    const notes = Theory.chordNotes(root, min ? "min" : "maj");
    return [{ at: l, pc: notes[0] }, { at: lone, pc: notes[1] }, { at: r, pc: notes[2] }];
  }
  // The triad a triangle stands for, as the drawings write it: data-root and data-min (Start, Chords, Loops, the
  // sketchpad), data-chord "2m" (Modes, Map, Sevenths, Keys) or data-c "9min" (Math fun); null for none
  function tzChord(el) {
    const d = el.dataset;
    if (d.root !== undefined && d.min !== undefined) return { root: +d.root, min: d.min === "1" };
    const m = /^(\d+)(M|m|maj|min)$/.exec(d.chord || d.c || "");
    return m ? { root: +m[1], min: m[2] === "m" || m[2] === "min" } : null;
  }
  // Whether a drawing is a flat Tonnetz the touch can read: six triangles or more, each with its triad, a major one
  // pointing up and a minor one down, two of its corners level (not a drawing in perspective, a strip turned)
  function tzFlat(svg) {
    const tris = [...svg.querySelectorAll(".tr")];
    return tris.length >= 6 && tris.every((el) => {
      const c = tzChord(el), raw = el.getAttribute("points");
      if (!c || !raw) return false;
      const ys = raw.trim().split(/\s+/).map((q) => +q.split(",")[1]).sort((a, b) => a - b);
      return ys.length === 3 && (c.min ? Math.abs(ys[0] - ys[1]) < 0.5 && ys[2] - ys[1] > 1 : Math.abs(ys[1] - ys[2]) < 0.5 && ys[1] - ys[0] > 1);
    });
  }
  // Whether a triangle can be seen and tapped now: not faded out (its opacity and its groups', as Start's story fades
  // its triangles in over the piano), hidden, or out of the pointer's reach
  function tzShown(el, svg) {
    const st = getComputedStyle(el);
    if (st.visibility === "hidden" || st.pointerEvents === "none") return false;
    let o = 1;
    for (let n = el; n && n !== svg.parentNode; n = n.parentNode) o *= +getComputedStyle(n).opacity;
    return o > 0.1;
  }
  // Every part of the drawing that can be touched, in screen pixels: notes, sides (each once, its left note first) and
  // triangles, from the polygons' points as drawn now (their place on the screen: getScreenCTM)
  function tzGeometry(svg) {
    const nodes = new Map(), sides = new Map(), tris = [];
    const at = (p) => Math.round(p[0]) + "," + Math.round(p[1]);
    let size = 0;
    for (const el of svg.querySelectorAll(".tr")) {
      const c = tzChord(el);
      if (!c || el.getClientRects().length === 0 || !tzShown(el, svg)) continue;
      const m = el.getScreenCTM();
      if (!m) continue;
      const pts = el.getAttribute("points").trim().split(/\s+/).map((q) => q.split(",").map(Number))
        .map(([x, y]) => [m.a * x + m.c * y + m.e, m.b * x + m.d * y + m.f]);
      const cs = tzCorners(pts, c.root, c.min);
      size = Math.max(size, Math.hypot(pts[0][0] - pts[1][0], pts[0][1] - pts[1][1]));
      for (const c of cs) nodes.set(at(c.at), c);
      for (let i = 0; i < 3; i++) for (let j = i + 1; j < 3; j++) {
        const [a, b] = [cs[i], cs[j]].sort((u, v) => u.at[0] - v.at[0] || v.at[1] - u.at[1]);
        sides.set(at(a.at) + "|" + at(b.at), { a, b });
      }
      tris.push({ el, pts, cs, chord: c });
    }
    return { size, nodes: [...nodes.values()], sides: [...sides.entries()].map(([id, s]) => ({ id, ...s })), tris };
  }
  // The triangle the point [x, y] (screen pixels) is in, sides and corners included, or undefined
  function tzTri(geo, x, y) {
    const inside = (p) => p.every((_, i) => {
      const [a, b] = [p[i], p[(i + 1) % 3]], c = p[(i + 2) % 3];
      const s = (q) => (b[0] - a[0]) * (q[1] - a[1]) - (b[1] - a[1]) * (q[0] - a[0]);
      return s([x, y]) * s(c) >= 0;
    });
    return geo.tris.find((t) => inside(t.pts));
  }
  // What is under the point [x, y] (screen pixels): a note, else a side, else a triangle, else null
  function tzHit(geo, x, y) {
    const near = (p) => Math.hypot(p[0] - x, p[1] - y);
    const node = geo.nodes.find((n) => near(n.at) < TZ.node * geo.size);
    if (node) return { kind: "note", id: "n" + node.at.join(","), notes: [node.pc], left: node.pc, at: [node.at] };
    const off = (s) => {
      const [ax, ay] = s.a.at, [bx, by] = s.b.at, dx = bx - ax, dy = by - ay, t = ((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy);
      return t < 0 || t > 1 ? Infinity : Math.abs((x - ax) * dy - (y - ay) * dx) / Math.hypot(dx, dy);
    };
    const side = geo.sides.find((s) => off(s) < TZ.band * geo.size);
    if (side) return { kind: "side", id: "s" + side.id, notes: [side.a.pc, side.b.pc], left: side.a.pc, at: [side.a.at, side.b.at] };
    const tri = tzTri(geo, x, y);
    return tri ? { kind: "triangle", id: "t" + tri.chord.root + (tri.chord.min ? "m" : "M"), notes: tri.cs.map((c) => c.pc),
      left: tri.cs[0].pc, at: tri.cs.map((c) => c.at), tri } : null;
  }
  // The chord of the parts touched: every note once, in the order touched, named from the left note of the first
  function tzBuilt(items, k) {
    const notes = [...new Set(items.flatMap((h) => h.notes))], tonic = items[0].left, b = Theory.builtChord(tonic, notes);
    const spelled = b ? Theory.chordNames(b.chord, k.tonic, k.scale, k.names) : k.names;
    const name = b ? Theory.shapeName(b.chord, spelled) + (b.bass === null ? "" : "/" + spelled[b.bass])
      : notes.map((p) => spelled[p]).join(" ");
    return { tonic, notes, items, chord: b, name };
  }
  // The parts kept under a menu choice that wants a named chord ("sevenths", "extensions"): the longest start of
  // `items` whose notes name one; none ([]) when no start does. Under "all" every part.
  function tzNamed(items, mode) {
    if (mode === "all") return items;
    for (let n = items.length; n > 0; n--) {
      const notes = [...new Set(items.slice(0, n).flatMap((h) => h.notes))];
      if (n === 1 ? items[0].kind === "triangle" : Theory.builtChord(items[0].left, notes)) return items.slice(0, n);
    }
    return [];
  }
  // Sound: a built chord, its root low (the tonic's when its name is on another root) and every note at its one pitch
  // between G3 and F♯4, as `sound` plays a triad; shown on the on-screen Exquis with its name. A lone note is played
  // alone, unless a chord names it: a chord's one guide tone (Jazz, G of C) keeps its root under it. On a drawing that
  // sounds what it shows, the notes are its own (b.midis, set by the `voice` given to onBuilt)
  function soundBuilt(b, k) {
    if (b.notes.length === 1 && !b.chord && !b.midis) { soundNote(b.notes[0], k); return; }
    const root = b.chord && b.chord.bass === null ? b.chord.chord[0] : b.tonic;
    const notes = b.midis || tonnetzChordMidis(root, b.notes), inside = pads.for({ root, min: false }, k);
    const onsets = GuideSound.strike(notes, 1.1);
    GuideExquis.show({ name: b.name, root, pcs: b.notes, notes }, inside, { onsets });
  }
  // The drawings' own use of a chord built on them (onBuilt(svg, f, voice)): f(b) in place of playing it; `voice(b, at)`,
  // where a drawing's places are pitches: the MIDI notes of what is built, from the points touched (the drawing's units),
  // each note's first. A triangle's own tap is given to it too, for the button that plays it again
  const builtBy = new WeakMap(), voiced = new WeakMap(), touched = new WeakSet();
  const onBuilt = (svg, f, voice) => { builtBy.set(svg, f); if (voice) voiced.set(svg, voice); };
  // Every flat Tonnetz of the page takes the touch, from its first press (the drawings are made by the pages' own
  // scripts, some after a key or a choice)
  // scripts, some after a key or a choice), and each is marked as soon as it is drawn, so that a finger's first press
  // already finds it taking the touch (touch-action is read when a finger lands)
  const take = (svg) => { if (svg && !touched.has(svg) && tzFlat(svg)) { touched.add(svg); touch(svg); } };
  for (const type of ["pointerdown", "touchstart"]) {
    document.addEventListener(type, (e) => take(e.target instanceof Element ? e.target.closest("svg") : null),
      { capture: true, passive: true });
  }
  let scan = 0;
  const scanAll = () => { scan = 0; for (const svg of document.querySelectorAll("svg")) take(svg); };
  new MutationObserver(() => { if (!scan) scan = requestAnimationFrame(scanAll); })
    .observe(document.documentElement, { childList: true, subtree: true });
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", scanAll); else scanAll();
  function touch(svg) {
    const ns = "http://www.w3.org/2000/svg";
    const layer = document.createElementNS(ns, "g");
    layer.setAttribute("class", "tz-built");
    layer.setAttribute("aria-hidden", "true");
    let geo = null, items = [], mode = "sevenths", swallowUntil = 0, start = null, timer = 0, held = false;
    const toSvg = (p) => { const m = svg.getScreenCTM().inverse(); return [m.a * p[0] + m.c * p[1] + m.e, m.b * p[0] + m.d * p[1] + m.f]; };
    const mk = (tag, attrs) => { const e = layer.appendChild(document.createElementNS(ns, tag)); for (const k in attrs) e.setAttribute(k, attrs[k]); return e; };
    function draw(label) {
      layer.replaceChildren();
      // every triangle whose three notes are all touched, by its middle or by two of its sides (C-E then E-G draws C)
      const hit = new Set(items.flatMap((h) => h.at.map((p) => p.join(","))));
      for (const tr of geo.tris.filter((x) => x.cs.every((c) => hit.has(c.at.join(",")))))
        mk("polygon", { points: tr.cs.map((c) => toSvg(c.at).join(",")).join(" "), class: "tz-tri" });
      // and every side whose two ends are touched, swept or not (C then G draws the fifth C-G)
      const sides = new Set();
      for (const tr of geo.tris) for (let k = 0; k < 3; k++) {
        const ends = [tr.cs[k].at, tr.cs[(k + 1) % 3].at], ks = ends.map((p) => p.join(","));
        const key = ks.slice().sort().join("|");
        if (sides.has(key) || !ks.every((x) => hit.has(x))) continue;
        sides.add(key);
        const [a, b] = ends.map(toSvg);
        mk("line", { x1: a[0], y1: a[1], x2: b[0], y2: b[1], class: "tz-side" });
      }
      const seen = new Set();
      for (const p of items.flatMap((h) => h.at)) {
        const k = p.join(",");
        if (seen.has(k)) continue;
        seen.add(k);
        const q = toSvg(p);
        mk("circle", { cx: q[0], cy: q[1], r: (TZ.node * geo.size) / svg.getScreenCTM().a, class: "tz-note" });
      }
      if (label) {
        const top = items[0].at.map(toSvg).reduce((a, b) => (b[1] < a[1] ? b : a));
        const vb = svg.viewBox.baseVal, y = Math.max(vb.y + 14, top[1] - (0.45 * geo.size) / svg.getScreenCTM().a);
        const t = mk("text", { x: top[0], y, "text-anchor": "middle", "dominant-baseline": "central", class: "tz-name" });
        t.textContent = label;
      }
      // over the triangles, under the notes and names
      const all = svg.querySelectorAll(".tr"), last = all[all.length - 1], group = last.parentNode === svg ? last : last.parentNode;
      if (layer.previousSibling !== group) group.parentNode.insertBefore(layer, group.nextSibling);
    }
    function clear() { items = []; layer.replaceChildren(); }
    // the name of the last chord played by a press on the drawing, a triangle's tap too, in a line under it; set
    // once the page's own handlers have run, under the drawing then in place (a page may draw it again on a tap).
    // The name is a button that plays the chord again, `again()`, so that a chord found by a sweep can be heard
    // again without another sweep (only its sound: the page's own use of a tap, a sketch's pick, is not repeated)
    function say(text, again) {
      const host = svg.parentNode;
      setTimeout(() => {
        const now = svg.isConnected ? svg : host && host.querySelector("svg");
        if (!now) return;
        const next = now.nextElementSibling;
        const line = next && next.classList.contains("tz-played") ? next : document.createElement("p");
        if (line !== next) {
          line.className = "tz-played";
          line.setAttribute("aria-live", "polite");
          now.after(line);
        }
        const button = document.createElement("button");
        button.type = "button";
        button.className = "tz-again";
        button.title = typeof GuideSite === "object" && GuideSite.t ? GuideSite.t("Play it again") : "Play it again";
        button.textContent = "▶ " + text;
        button.addEventListener("click", again);
        line.replaceChildren(button);
      });
    }
    function add(x, y) {
      const h = tzDrawnNote(x, y) || tzHit(geo, x, y);
      if (!h || items.some((i) => i.id === h.id)) return;
      // a part that brings no new note is passed over (the way from a triangle to one of its corners)
      const before = new Set(items.flatMap((i) => i.notes)), fresh = h.notes.filter((p) => !before.has(p));
      if (items.length && !fresh.length) return;
      if (before.size + fresh.length > TZ_MOST[mode]) return;   // past the menu's size
      items.push(h);
      if (items.length > 1) draw(label());
    }
    // the name shown while sweeping: the chord that a release would play now
    function label() { const kept = tzNamed(items, mode); return kept.length ? tzBuilt(kept, playKey()).name : ""; }
    // A note drawn on the drawing (an element with data-pc) under the point, as the corner it stands on: the whole
    // drawn circle is the note's, a finger's tap on its edge too; null when none is there
    function tzDrawnNote(x, y) {
      const el = document.elementFromPoint(x, y)?.closest("[data-pc]");
      if (!el || !svg.contains(el) || el.matches(".tr")) return null;
      const pc = +el.dataset.pc, near = (n) => Math.hypot(n.at[0] - x, n.at[1] - y);
      const node = geo.nodes.filter((n) => n.pc === pc && near(n) < 0.35 * geo.size).sort((a, b) => near(a) - near(b))[0];
      return node ? { kind: "note", id: "n" + node.at.join(","), notes: [node.pc], left: node.pc, at: [node.at] } : null;
    }
    function begin(x, y) {
      mode = tzMode();
      geo = tzGeometry(svg); clear(); add(x, y); return items.length > 0;
    }
    // the end of a press: a lone triangle is the drawing's own tap (its click, sent here when the press held it back);
    // anything else is a chord built
    function end(sendClick) {
      const got = items;
      if (!got.length) return;
      // a lone triangle, or a lone note drawn as a button of its own, keeps the drawing's own tap; another lone note
      // plays alone (below)
      const button = got.length === 1 && got[0].kind === "note"
        ? document.elementFromPoint(...got[0].at[0])?.closest('[data-pc][role="button"]') : null;
      const lone = got.length > 1 ? null : got[0].kind === "triangle" ? got[0].tri.el : button;
      if (lone && svg.contains(lone)) {
        clear();
        // a mouse's own click lands on what is under it, maybe a note or a side drawn over the triangle: sent here
        // (and a click the browser still makes of a long touch is not a second tap)
        if (sendClick) {
          lone.dispatchEvent(new MouseEvent("click", { bubbles: true }));
          swallowUntil = performance.now() + 500;
        }
        return;
      }
      swallowUntil = performance.now() + 500;
      // a lone note or side plays its notes whatever the menu; a sweep that names nothing plays nothing unless it says "all"
      const kept = got.length > 1 ? tzNamed(got, mode) : got;
      if (!kept.length) { clear(); return; }
      items = kept;
      const b = tzBuilt(kept, playKey()), voice = voiced.get(svg);
      if (voice) {
        const first = new Map();
        for (const h of kept) h.notes.forEach((pc, i) => { if (!first.has(pc)) first.set(pc, toSvg(h.at[i])); });
        b.midis = voice(b, [...first.values()]);
      }
      draw(b.name);
      say(b.name, () => soundBuilt(b));
      const own = builtBy.get(svg);
      // a drawing that lights the chord itself (its f answers true) keeps only the sides drawn, which it cannot light
      if (own) { if (own(b) === true) for (const e of layer.querySelectorAll(":not(.tz-side)")) e.remove(); }
      else soundBuilt(b);
    }
    // a click right after a press that built a chord is not the triangle's tap
    svg.addEventListener("click", (e) => {
      if (e.isTrusted && performance.now() < swallowUntil) { e.stopPropagation(); e.preventDefault(); swallowUntil = 0; }
      else if (e.target.closest && e.target.closest(".tr")) {
        layer.replaceChildren();
        const tr = e.target.closest(".tr"), c = tzChord(tr), voice = voiced.get(svg);
        // its corners as drawn, read now: the page may draw it again on this tap
        const at = voice && (tr.getAttribute("points") || "").trim().split(/\s+/).map((p) => p.split(",").map(Number));
        const midis = voice && voice({ notes: tones(c), chord: null }, at);
        if (c) say(name(c), midis ? () => soundBuilt({ notes: tones(c), chord: null, tonic: c.root, name: name(c), midis }) : () => sound(c));
      }
    }, true);
    // mouse and pen: the sweep starts at once
    svg.addEventListener("pointerdown", (e) => {
      if (e.pointerType === "touch" || e.button !== 0 || !begin(e.clientX, e.clientY)) return;
      held = true;
      const move = (ev) => add(ev.clientX, ev.clientY);
      const up = () => { removeEventListener("pointermove", move); removeEventListener("pointerup", up); held = false; end(false); };
      addEventListener("pointermove", move);
      addEventListener("pointerup", up);
    });
    // touch: one finger sweeps at once (Start's story: after a hold, a finger that moves first scrolls); two scroll
    const hold = svg.closest("[data-tz-hold]") !== null;
    let pan = null;
    const grab = () => {
      held = true;
      // the drawing's focus (a triangle focused by an earlier tap) is let go, so that it does not hold the press
      if (document.activeElement && svg.contains(document.activeElement)) document.activeElement.blur();
      draw(items.length > 1 ? label() : "");
    };
    const mid = (ts) => ({ x: (ts[0].clientX + ts[1].clientX) / 2, y: (ts[0].clientY + ts[1].clientY) / 2 });
    svg.addEventListener("touchstart", (e) => {
      clearTimeout(timer);
      if (e.touches.length !== 1) {
        // a second finger: what the first had started is let go, and the two scroll
        start = null; held = false; clear();
        pan = !hold && e.touches.length === 2 ? mid(e.touches) : null;
        return;
      }
      const t = e.touches[0];
      start = { x: t.clientX, y: t.clientY };
      held = false;
      if (!begin(t.clientX, t.clientY)) { start = null; return; }
      if (hold) timer = setTimeout(grab, HOLD); else grab();
    }, { passive: true });
    // the page's scroll by two fingers, which touch-action none leaves to us: sideways the nearest box that scrolls
    // sideways (a drawing wider than the screen), up and down the page; at once, each step following the fingers
    // (the pages' smooth scrolling would start an animation that the next move cuts short: a scroll far slower
    // than the fingers)
    function scrollBy2(dx, dy) {
      let box = svg.parentElement;
      while (box && !(box.scrollWidth > box.clientWidth && /auto|scroll/.test(getComputedStyle(box).overflowX))) box = box.parentElement;
      if (box && dx) box.scrollBy({ left: -dx, behavior: "instant" });
      if (dy) window.scrollBy({ top: -dy, behavior: "instant" });
    }
    svg.addEventListener("touchmove", (e) => {
      if (pan) {
        if (e.touches.length !== 2) return;
        e.preventDefault();
        const m = mid(e.touches);
        scrollBy2(m.x - pan.x, m.y - pan.y);
        pan = m;
        return;
      }
      if (!start) return;
      const t = e.touches[0];
      if (!held) {
        if (Math.hypot(t.clientX - start.x, t.clientY - start.y) > 10) { clearTimeout(timer); start = null; clear(); }
        return;
      }
      e.preventDefault();
      add(t.clientX, t.clientY);
    }, { passive: false });
    svg.addEventListener("touchend", (e) => {
      clearTimeout(timer);
      if (pan) { if (e.touches.length < 2) pan = null; e.preventDefault(); return; }
      if (!start) return;
      start = null;
      // the press is ours: no click is made of it (a lone triangle gets its own, sent by `end`)
      e.preventDefault();
      held = false;
      end(true);
    });
    // a browser that takes a long touch for itself cancels it: a press already held still ends as one
    svg.addEventListener("touchcancel", () => {
      clearTimeout(timer);
      pan = null;
      const was = held && start;
      start = null; held = false;
      if (was) end(true); else clear();
    });
    // no menu nor selection from a long touch on the drawing
    svg.addEventListener("contextmenu", (e) => e.preventDefault());
    svg.classList.add("tz-touch");
    if (!hold) svg.classList.add("tz-sweep");
    return { clear };
  }

  // One drawing of the 24 triangles (the playable Tonnetz: figure 3 of docs/chords.html, its copy in loops.html's
  // "Play it"): calls onPick(chord) on a click, returns show(chord) to light it with the three chords one flip away;
  // with `flips` false (docs/chords.html, before the flips are met) the chord alone, with its notes
  function board(svg, onPick, flips = true) {
    const tris = [...svg.querySelectorAll(".tr")];
    const chordOf = (el) => ({ root: +el.dataset.root, min: el.dataset.min === "1" });
    for (const el of tris) {
      el.addEventListener("click", () => onPick(chordOf(el)));
      el.addEventListener("keydown", (e) => {
        if (e.key === "Enter" || e.key === " ") { e.preventDefault(); onPick(chordOf(el)); }
      });
    }
    return (c) => {
      const near = {};
      if (flips) for (const f in FLIPS) near[key(FLIPS[f](c))] = f;
      for (const el of tris) {
        const k = key(chordOf(el));
        el.classList.toggle("on", k === key(c));
        el.classList.toggle("nb", k in near);
        svg.querySelector('.tf[data-for="' + k + '"]').textContent = k in near ? " · " + near[k] : "";
      }
      // shared edges: the lit triangles are drawn last so that their outline is not covered
      for (const el of svg.querySelectorAll(".tr.nb")) el.parentNode.appendChild(el);
      for (const el of svg.querySelectorAll(".tr.on")) el.parentNode.appendChild(el);
      for (const g of svg.querySelectorAll("[data-pc]")) g.classList.toggle("snd", tones(c).includes(+g.dataset.pc));
    };
  }


  // The two lines under a loop (docs/loops.html, keys.html): Tagg's positions against the home chord (theory.js positionsLine: "C home · Am
  // outgoing · F medial · G incoming", "" without the home chord in the loop), then for four chords the shape and
  // where it arrives ("arrives on Am (vi)", "keeps moving"; null without a shape). label(c) names a chord, mark(c)
  // (optional) its numeral. Pure: scripts/guide_page_test.py runs it in Node against loop_shape.positions_line and
  // the tail of loop_shape.describe.
  function loopLines(loop, home, label, mark) {
    const roots = loop.map((c) => c.root), names = {};
    for (const c of loop) if (!(c.root in names)) names[c.root] = label(c);
    const shape = loop.length === 4 ? Theory.shape(roots) : null;
    const at = shape ? [...new Set(loop.filter((c, i) => shape.roles[i] === "destination")
      .map((c) => label(c) + (mark ? " (" + mark(c) + ")" : "")))] : [];
    // the words in the page's language (Util.t); none where Node runs this function alone: the English
    const t = typeof Util === "object" ? Util.t : (s, v) => (v ? s.replace(/\{(\w+)\}/g, (m, k) => String(v[k])) : s);
    return { home: Theory.positionsLine(roots, home.root, names, !!home.min), shape,
      arrives: shape ? (at.length ? t("arrives on {chords}", { chords: at.reduce((x, y) => t("{a} and {b}", { a: x, b: y })) }) : t("keeps moving")) : null };
  }

  // Tagg's line (Theory.positionsLine: "C home · Am outgoing · F medial · G incoming", or a shuttle's name) in the
  // page's language
  const POSITION_WORDS = { home: GuideSite.t("home"), outgoing: GuideSite.t("outgoing"), medial: GuideSite.t("medial"),
    incoming: GuideSite.t("incoming"), and: GuideSite.t("and") };
  const SHUTTLE_WORDS = { phrygian: GuideSite.t("phrygian"), supertonic: GuideSite.t("supertonic"), mediantal: GuideSite.t("mediantal"),
    plagal: GuideSite.t("plagal"), quintal: GuideSite.t("quintal"), submediantal: GuideSite.t("submediantal"),
    aeolian: GuideSite.t("aeolian"), subtonic: GuideSite.t("subtonic") };
  const positionsWord = (s) => {
    if (!s) return s;
    const m = /^(.+) home ↔ (.+): (?:(an?) (\w+) shuttle|a shuttle with no type name)$/.exec(s);
    if (!m) return s.replace(/\b(home|outgoing|medial|incoming|and)\b/g, (w) => POSITION_WORDS[w]);
    const v = { home: m[1], other: m[2], kind: SHUTTLE_WORDS[m[4]] || m[4] };
    return !m[3] ? GuideSite.t("{home} home ↔ {other}: a shuttle with no type name", v)
      : m[3] === "an" ? GuideSite.t("{home} home ↔ {other}: an {kind} shuttle", v) : GuideSite.t("{home} home ↔ {other}: a {kind} shuttle", v);
  };

  // A clock of the twelve notes (docs/notes.html, chords.html, shapes.html): C at the top, round by half steps or, with `fifths`,
  // round by fifths (each note a fifth above the one before), drawn once into `svg` and never moved: the ring, a
  // triangle joining a chord's notes, and each note a button (data-pc) that calls onTap(pc). Returns paint(names,
  // look, chord): each note's name, its classes (look(pc): "in", "home", "on", "snd", or ""), and the chord's notes
  // (pitch classes) joined as a triangle, hidden for none. The figure's own lights only: the notes stay where they are.
  const CLOCK = { cx: 140, cy: 140, r: 108, dot: 20 };
  function clock(svg, onTap, fifths) {
    const ns = "http://www.w3.org/2000/svg", place = {};
    const make = (tag, attrs, parent) => {
      const el = document.createElementNS(ns, tag);
      for (const k in attrs) el.setAttribute(k, attrs[k]);
      return parent.appendChild(el);
    };
    svg.setAttribute("viewBox", `0 0 ${2 * CLOCK.cx} ${2 * CLOCK.cy}`);
    svg.replaceChildren(...[...svg.childNodes].filter((n) => n.nodeName === "title"));
    make("circle", { cx: CLOCK.cx, cy: CLOCK.cy, r: CLOCK.r, class: "ring" }, svg);
    const tri = make("polygon", { class: "tri-c clock-chord", points: "" }, svg);
    const dots = [];
    for (let i = 0; i < N; i++) {
      const pc = fifths ? up(0, 7 * i) : i;   // a fifth is 7 half steps (the clock of 12)
      const a = (2 * Math.PI * i) / N, x = Math.round(CLOCK.cx + CLOCK.r * Math.sin(a)), y = Math.round(CLOCK.cy - CLOCK.r * Math.cos(a));
      place[pc] = [x, y];
      const dot = make("g", { class: "nd", "data-pc": pc, role: "button", tabindex: 0 }, svg);
      make("circle", { cx: x, cy: y, r: CLOCK.dot }, dot);
      make("text", { x, y, "text-anchor": "middle", "dominant-baseline": "central", class: "nt" }, dot);
      dot.addEventListener("click", () => onTap(pc));
      dot.addEventListener("keydown", (e) => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); onTap(pc); } });
      dots.push(dot);
    }
    return (names, look, chord) => {
      for (const dot of dots) {
        const pc = +dot.dataset.pc, cls = look(pc);
        dot.setAttribute("class", "nd" + (cls ? " " + cls : ""));
        dot.setAttribute("aria-label", names[pc]);
        dot.querySelector("text").textContent = names[pc];
      }
      tri.setAttribute("points", chord ? chord.map((pc) => place[pc].join(",")).join(" ") : "");
      tri.style.display = chord ? "" : "none";
    };
  }

  // The key's home chord, kept in sight on every drawing of chords while others are tapped, lit or sounding, so that
  // the key is always seen: isHome(c) says the chord c ({root, min}) is the triad on the tonic of the key in the bar
  // (C in C major, Am in A minor). homeMarks(svg), called by a figure each time it has drawn: every triangle (.tr) of
  // the drawing that is the home chord, copies included, marked .home (its chord read from data-chord "0M" or "9m",
  // data-c "0maj" or "9min", or data-root and data-min), and an outline inside each of those that has corners, a copy
  // shrunk towards its middle (HOME_INSET, .home-mark in theory_pages.css, the key's colour), drawn after the
  // triangles and before the names and notes, under no pointer; a face at the back of a solid (.back) gets none, a
  // face drawn as a path its sides in that colour (the CSS). Three things then read apart: the home chord (this
  // outline, steady), the chord a figure is on (.on) and the chord tapped or sounding (.snd).
  const HOME_INSET = 0.74;
  const isHome = (c) => !!c && c.root === tonic && !!c.min === minor && !c.aug && !c.dim && !c.dim7 && !shaped(c);
  function chordData(el) {
    const d = el.dataset, c = /^(\d+)(maj|min|M|m)$/.exec(d.chord || d.c || "");
    if (c) return { root: +c[1], min: c[2] === "min" || c[2] === "m" };
    return d.root !== undefined && d.min !== undefined ? { root: +d.root, min: d.min === "1" || d.min === "true" } : null;
  }
  function homeMarks(svg) {
    if (!svg) return;
    for (const old of svg.querySelectorAll(".home-marks")) old.remove();
    const all = [...svg.querySelectorAll(".tr")];
    for (const el of all) el.classList.toggle("home", isHome(chordData(el)));
    const tris = all.filter((el) => el.classList.contains("home") && el.getAttribute("points") && !el.classList.contains("back"));
    if (!tris.length) return;
    const ns = "http://www.w3.org/2000/svg", marks = document.createElementNS(ns, "g");
    marks.setAttribute("class", "home-marks");
    marks.setAttribute("aria-hidden", "true");
    for (const el of tris) {
      const p = el.getAttribute("points").trim().split(/\s+/).map((s) => s.split(",").map(Number));
      const mid = [0, 1].map((d) => p.reduce((s, a) => s + a[d], 0) / p.length);
      const mark = marks.appendChild(document.createElementNS(ns, "polygon"));
      mark.setAttribute("points", p.map((a) => a.map((v, d) => Math.round((mid[d] + (v - mid[d]) * HOME_INSET) * 10) / 10).join(",")).join(" "));
      mark.setAttribute("class", "home-mark");
    }
    // after the group of the last triangle (or that triangle, when the drawing has no groups): over every triangle
    const group = all[all.length - 1].parentNode, after = group === svg ? all[all.length - 1] : group;
    after.parentNode.insertBefore(marks, after.nextSibling);
  }

  // ---- a chord of any shape drawn on the grid round the key's home note (docs/shapes.html, jazz.html, blues.html: g.shapeGrid)
  const shapeGrid = (function () {
    const SH = Theory.TABLES.shapeTables;
    // The patch of the grid: [half edges across, rows up], the key's home note at [0, 0]; it holds every shape on every
    // root (checked): the same grid whatever chord is chosen
    const SH_BOX = { left: -6, right: 6, bottom: -3, top: 3 };
    const W = 54, H = 47, M = 16;
    const asGrid = (p) => [p[0] - p[1], p[0] + p[1]];   // a pad (up-right, up-left) as [half edges across, rows up]
    const keyOf = (ps) => ps.map((a) => a.join(",")).sort().join(" ");
    const inBox = (p) => p[0] >= SH_BOX.left && p[0] <= SH_BOX.right && p[1] >= SH_BOX.bottom && p[1] <= SH_BOX.top;
    const size = (n) => (n === 1 ? "½" : n % 2 ? `${(n - 1) / 2}½` : `${n / 2}`);   // half steps as steps: ½, 1, 1½
    // A chord for the shared sound: its root, shape and whether minor or diminished (theory.kind of the shape)
    const chordObj = (c) => { const k = SH.kind[c[1]]; return { root: c[0], shape: c[1], min: k === "min", dim: k === "dim" }; };
    // The grid of the key: its triangles (major up, minor down) and its notes, by gridNote
    function gridPatch(tonic) {
      const tris = [], notes = [], b = SH_BOX;
      for (let y = b.bottom; y < b.top; y++) for (let x = b.left; x + 2 <= b.right; x++) {
        const up = (x - y) % 2 === 0;
        tris.push({ root: gridNote(tonic, up ? [x, y] : [x, y + 1]), min: !up,
          corners: up ? [[x, y], [x + 1, y + 1], [x + 2, y]] : [[x, y + 1], [x + 1, y], [x + 2, y + 1]] });
      }
      for (let y = b.bottom; y <= b.top; y++) for (let x = b.left; x <= b.right; x++) if ((x - y) % 2 === 0) notes.push({ pc: gridNote(tonic, [x, y]), at: [x, y] });
      return { box: b, tris, notes };
    }
    // Where the chord c ([root, shape]) is drawn on the key's grid: the copy of its root, with its whole drawing
    // (Theory.footprint) on the patch, nearest the place `prefer` (rows weigh as the drawing's height), the first from
    // the top left on a tie. Its notes [{pc, at, root, ringed}], the triangles inside it and its other sides
    // (Theory.shapeTriangles, shapeLines, ringed), as places on the grid
    function place(c, tonic, prefer) {
      const offs = Theory.footprint(c[1]).map(asGrid);
      let at = null, best = Infinity;
      for (let y = SH_BOX.top; y >= SH_BOX.bottom; y--) for (let x = SH_BOX.left; x <= SH_BOX.right; x++) {
        if ((x - y) % 2 !== 0 || gridNote(tonic, [x, y]) !== c[0] || !offs.every((o) => inBox([x + o[0], y + o[1]]))) continue;
        const d = (x - prefer[0]) ** 2 + 3 * (y - prefer[1]) ** 2;
        if (d < best) { best = d; at = [x, y]; }
      }
      const move = (p) => { const q = asGrid(p); return [at[0] + q[0], at[1] + q[1]]; };
      const ring = new Set(Theory.ringed(c[1]).map((p) => move(p).join(",")));
      return { at, notes: Theory.footprint(c[1]).map((p, i) => ({ pc: Theory.shapeNotes(c)[i], at: move(p), root: i === 0, ringed: ring.has(move(p).join(",")) })),
        tris: Theory.shapeTriangles(c[1]).map((t) => ({ key: keyOf(Theory.triangleCorners(t).map(move)), triad: [Theory.up(c[0], t.triad[0]), t.triad[1]] })),
        lines: Theory.shapeLines(c[1]).map(([p, q]) => [move(p), move(q)]) };
    }
    const CENTRE = [0, 0];
    // The copy of the note `pc` on the patch nearest the place `from` (a chord's root), rows weighing as in place; the
    // first from the top left on a tie
    function nearNote(pc, tonic, from) {
      let at = null, best = Infinity;
      for (let y = SH_BOX.top; y >= SH_BOX.bottom; y--) for (let x = SH_BOX.left; x <= SH_BOX.right; x++) {
        if ((x - y) % 2 !== 0 || gridNote(tonic, [x, y]) !== pc) continue;
        const d = (x - from[0]) ** 2 + 3 * (y - from[1]) ** 2;
        if (d < best) { best = d; at = [x, y]; }
      }
      return at;
    }
    const px = (a) => M + (a[0] - SH_BOX.left) * W / 2, py = (a) => M + (SH_BOX.top - a[1]) * H;
    // The grid drawn: every triangle and note; `lit`: drawings [{foot, cls}] painted over it (cls "on" the chord, "to"
    // another, "past" one gone by), with arrows [[from, to]] and numbers [[at, text]]
    function drawGrid(svgEl, patch, lit, arrows = [], marks = [], title = "") {
      const width = 2 * M + (SH_BOX.right - SH_BOX.left) * W / 2, height = 2 * M + (SH_BOX.top - SH_BOX.bottom) * H;
      svgEl.setAttribute("viewBox", `0 0 ${width} ${height}`);
      const filled = new Map(), notes = new Map();
      const first = (cls) => cls === "on" || cls === "snd";   // over the others (snd, sounding, drawn last, over on)
      for (const { foot, cls } of lit) {
        for (const t of foot.tris) if (!filled.has(t.key) || first(cls)) filled.set(t.key, cls);
        for (const n of foot.notes) if (!notes.has(n.at.join(",")) || first(cls)) notes.set(n.at.join(","), { cls, n });
      }
      let tris = "", lines = "", dots = "", heads = "";
      patch.tris.forEach((t, k) => {
        const key = keyOf(t.corners), cls = filled.has(key) ? ` fp ${filled.get(key)}` : "";
        tris += `<polygon points="${t.corners.map((a) => px(a) + "," + py(a)).join(" ")}" class="tr${t.min ? " min" : ""}${cls}" ` +
          `data-k="${k}" data-chord="${t.root}${t.min ? "m" : "M"}"/>`;
      });
      for (const { foot, cls } of lit) for (const [p, q] of foot.lines)
        lines += `<line x1="${px(p)}" y1="${py(p)}" x2="${px(q)}" y2="${py(q)}" class="sh-line ${cls}"/>`;
      for (const [a, b] of arrows) {
        const x1 = px(a), y1 = py(a), x2 = px(b), y2 = py(b), len = Math.hypot(x2 - x1, y2 - y1) || 1, r = 13;
        heads += `<line x1="${Math.round(x1 + (x2 - x1) * r / len)}" y1="${Math.round(y1 + (y2 - y1) * r / len)}" x2="${Math.round(x2 - (x2 - x1) * (r + 3) / len)}" ` +
          `y2="${Math.round(y2 - (y2 - y1) * (r + 3) / len)}" class="mv-arrow" marker-end="url(#${svgEl.id}-ah)"/>`;
      }
      for (const n of patch.notes) {
        const k = n.at.join(","), on = notes.get(k), cls = on ? ` in ${on.cls}${on.n.root ? " root" : ""}${on.n.ringed ? " ringed" : ""}` : "";
        dots += `<g class="nd${cls}" data-pc="${n.pc}" data-at="${k}" role="button" tabindex="0" aria-label="${names[n.pc]}"><circle cx="${px(n.at)}" cy="${py(n.at)}" r="12"/>` +
          `<text x="${px(n.at)}" y="${py(n.at)}" text-anchor="middle" dominant-baseline="central" class="ns">${names[n.pc]}</text></g>`;
      }
      const nums = marks.map(([a, t]) => `<text x="${px(a) - 13}" y="${py(a) - 13}" text-anchor="middle" dominant-baseline="central" class="sh-num">${t}</text>`).join("");
      svgEl.innerHTML = `<title>${Util.esc(title)}</title><defs><marker id="${svgEl.id}-ah" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="5" markerHeight="5" orient="auto">` +
        `<path d="M0 0L10 5L0 10z" class="mv-head"/></marker></defs><g>${tris}</g><g>${lines}</g><g class="mv-arrows">${heads}</g><g class="mv-dots">${dots}</g><g>${nums}</g>`;
      homeMarks(svgEl);
    }
    // The arrows of the voices that move from one drawing to the next: each from the note's place in the first to the
    // place of the note it goes to in the second
    const voiceArrows = (from, to, moves) => moves.map((m) => [from.notes.find((n) => n.pc === m.from).at, to.notes.find((n) => n.pc === m.to).at]);
    const voicesText = (moves, nm, to = nm) => moves.map((m) => `${nm[m.from]}→${to[m.to]} ${m.up ? "↑" : "↓"}${size(m.steps)}`).join(", ");
    return { SH, SH_BOX, chordObj, gridPatch, place, CENTRE, nearNote, drawGrid, voiceArrows, voicesText, size };
  })();

  // The "Open in Sketchpad" link `id` of a figure: its href the loop as docs/sketch.html reads it (?loop=C major: C Am
  // F G*2), hidden for a loop the sketchpad cannot take. `chords`: [root, shape] or [root, shape, bars], bars 1/2, 1 or
  // 2; in letters and English whatever the page's language and its note names
  const SKETCH_MAX = 24;   // docs/sketch_music.js's MAX
  function sketchLink(id, chords) {
    const el = document.getElementById(id), en = Theory.key(tonic, minor ? "minor" : "major").names;
    el.hidden = chords.length < 2 || chords.length > SKETCH_MAX;
    el.href = "sketch.html?loop=" + encodeURIComponent(`${en[tonic]} ${minor ? "minor" : "major"}: ` +
      chords.map(([root, shape, bars = 1]) => Theory.shapeName([root, shape], en) + (bars === 1 ? "" : bars === 0.5 ? "*1/2" : `*${bars}`)).join(" "));
  }

  // A new key: the names and the pads, then each page's figures (g.onKey)
  const keyed = [], beforePlay = [];
  function keyChanged() {
    tonic = +tonicEl.value;
    minor = modeEl.value === "1";
    setKey();
    stopExtra();
    for (const f of keyed) f();
  }
  tonicEl.onchange = keyChanged;
  modeEl.onchange = keyChanged;

  // The keyboard's own key ("key from my Exquis" on the pads): its tonic, major or minor by its third
  GuideExquis.onDeviceKey((k) => { tonicEl.value = k.tonic; modeEl.value = k.minor ? "1" : "0"; keyChanged(); });
  document.addEventListener("visibilitychange", () => {
    if (document.hidden) stopExtra();
  });
  setKey();
  TheoryPages.start({
    N, up, between, kindOf, chord, nameIn, name, key, tones, FLIPS, chain, sound, soundNote, clock,
    tonnetzNoteMidi, tonnetzChordMidis, tonnetzMidi,
    modeKey, ownKey, numeralIn, numeral, playKey, stopExtra, playSeq, gridNote, noteMoves, moveStart,
    isHome, homeMarks, board, onBuilt, soundBuilt, tzBuilt, loopLines, positionsWord, shapeGrid, sketchLink, get names() { return names; },
    get dimNames() { const k = playKey(); return k.names.map((_, r) => Theory.chordNames([r, "dim7"], k.tonic, k.scale, k.names)[r]); }, get tonic() { return tonic; }, get minor() { return minor; }, get extra() { return extra; },
    onKey: (f) => { keyed.push(f); }, beforePlay: (f) => { beforePlay.push(f); },
  });
});
