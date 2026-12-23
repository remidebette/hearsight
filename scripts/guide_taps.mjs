/* The theory guide's figures tapped, in Node: a page (docs/change.html, chains.html, shapes.html, keys.html,
   loops.html) loaded in happy-dom with its own scripts and theory_pages.js, the music theory
   (hearsight/webui/theory.js, util.js) imported, and stand-ins for the shared sound and the on-screen Exquis
   (GuideSound, GuideExquis: each chord struck recorded as GuideExquis.show receives it) and for the clock (the
   timers run by hand, so that a sequence plays out at once). Each run: a page in a key, the controls `setup` pressed
   first (a measure chosen), then every triangle and other tappable shape of its figures' drawings ([role=button] in
   an <svg>) and then every button of its figures pressed in turn, the clock run on 60 s after each, and written out
   for each press (a run with `chords` set, "block" or "arpeggio", loads the guides' own docs/guide_sound.js instead of
   its stand-in, with that choice and the simple synth stored and a stand-in player that records each note it is
   asked for: its strikes (GuideSound.strike or step, `how`), each the notes given, its length (a step: its shape)
   and time (s), for every note played {midi, delay, seconds, level (the synth's)}, whether the player was stopped by
   it and with what fade, and the releases it asked for {after, tau}):
   - the chords it sounded, in order (a sequence's whole), what was lit as each sounded (the cadences of keys.html's
     figure 3: the chord .now, the key .snd on its grid), and with `chords` the strikes;
   - whether it is marked as a sequence asked for (data-seq on it or round it: "Play the trail", "Play the loop");
   - for each drawing of its figure (an <svg> with triangles, .tr), before and after: whether its grid is the same
     (its viewBox and its triangles' corners, each with its chord) and the chords it is on (.on), how many triangles it has, how many of them are
     the key's home chord and how many are marked so (.home), the triangles marked wrongly, the home outlines drawn
     (.home-mark) and the triangles whose chord cannot be read.
   A triangle's chord: data-chord ("0M", "9m"), data-c ("0maj"), data-root and data-min, or its aria-label ("C major").
   Each press's result carries `run`, its run's `index` (else its place in `runs`): the checker splits the runs among
   several copies of this script, side by side, and puts the results back in order by it.
   Read by scripts/guide_page_test.py (the kind "taps"), which says what is wrong. Usage:
     node scripts/guide_taps.mjs < '{"docs": "docs", "theory": ".../theory.js", "util": ".../util.js",
       "runs": [{"page": "change.html", "key": {"tonic": 0, "minor": false}, "setup": ["#cc-fig [data-measure=halfSteps]"],
                 "chords": "arpeggio"}]}'
   Limits: happy-dom draws no layout (sizes are 0), runs no animation frame and has no IntersectionObserver here, so
   the spinning solids stay still; a control is pressed by a click event, one after the other on the same page (so a
   press can change what the next one finds: the rows of a list drawn again). */
import { readFileSync } from "node:fs";
import { join } from "node:path";
import { pathToFileURL } from "node:url";
import { Window } from "happy-dom";

const input = JSON.parse(readFileSync(0, "utf8"));
const Theory = await import(pathToFileURL(input.theory).href);
const Util = await import(pathToFileURL(input.util).href);

// The scripts of a page in order, the executable ones taken out of the HTML (the JSON blocks stay in it)
function split(html) {
  const scripts = [];
  const rest = html.replace(/<script(\s[^>]*)?>([\s\S]*?)<\/script>/g, (all, attrs = "", body) => {
    if (/type="application\/json"/.test(attrs)) return all;
    const src = /src="([^"]+)"/.exec(attrs);
    scripts.push(src ? { src: src[1] } : { body });
    return "";
  });
  return { rest, scripts };
}

async function load(page, key, chords) {
  const w = new Window({ url: `http://localhost/docs/${page}`, width: 1280, height: 900, settings: {
    enableJavaScriptEvaluation: true, disableJavaScriptFileLoading: true, disableCSSFileLoading: true,
    suppressCodeGenerationFromStringsWarning: true, navigator: { userAgent: "guide_taps" } } });
  const { rest, scripts } = split(readFileSync(join(input.docs, page), "utf8"));
  w.document.write(rest);
  // The clock: every timer kept, run by hand (run(ms))
  let now = 0, next = 1;
  const timers = new Map();
  w.setTimeout = (f, ms = 0) => { timers.set(next, { f, at: now + ms, every: 0 }); return next++; };
  w.setInterval = (f, ms = 0) => { timers.set(next, { f, at: now + ms, every: Math.max(ms, 1) }); return next++; };
  w.clearTimeout = w.clearInterval = (id) => { timers.delete(id); };
  w.requestAnimationFrame = () => 0;
  // Math.random seeded (a page's random pick, chains.html's next chord, the same on every run: runs comparable)
  let seed = 1;
  w.Math.random = () => ((seed = (seed * 16807) % 2147483647) - 1) / 2147483646;
  w.cancelAnimationFrame = () => {};
  delete w.IntersectionObserver;
  const run = (ms) => {
    const end = now + ms;
    for (;;) {
      let id = null, t = null;
      for (const [i, x] of timers) if (x.at <= end && (!t || x.at < t.at)) { id = i; t = x; }
      if (!t) break;
      now = t.at;
      if (t.every) t.at += t.every; else timers.delete(id);
      t.f();
    }
    now = end;
  };
  const struck = [];
  w.Theory = Theory;
  w.Util = Util;
  w.GuideTheory = { run(fn) { fn(); }, ready: Promise.resolve(true) };
  w.GuideSound = { controls() {}, strike() {}, step() {}, stop() {}, ready: () => Promise.resolve(null), STEP: { first: 2 },
    hold: (shape) => (shape && shape.last ? 1.2 : ((shape && shape.beats) || 1) * 0.42) };
  // With `chords`: the guides' own sound, on a stand-in player (the simple synth: no samples asked for), the clock
  // its own (performance.now: the timers' clock, so that an arpeggio is still starting or over as in a browser)
  const strikes = [];
  if (chords) {
    w.localStorage.setItem("transcriptor.guideSound", "synth");
    w.localStorage.setItem("transcriptor.guideChords", chords);
    Object.defineProperty(w, "performance", { configurable: true, value: { now: () => now } });
    const P = () => ({ start: () => true, has: () => false, load: async () => false, instrument: () => null,
      play(ins, midi, seconds, level, delay) { if (strikes.length) strikes[strikes.length - 1].notes.push({ midi, seconds, delay: delay || 0, level: level.synth }); return "synth"; },
      release(after, tau) { if (strikes.length) strikes[strikes.length - 1].released.push({ after, tau }); },
      stop(fade) { if (strikes.length) Object.assign(strikes[strikes.length - 1], { stopped: true, fade }); } });
    w.SoundPlayer = Object.assign(P, { engineFrom: () => "own", SOUNDFONTS: { fluid: "" } });
  }
  // each chord struck with what is lit then: in a figure of keys.html (the cadence's chord .now, the key .snd on its
  // grid), and in every figure the elements marked sounding (.snd, .now), each with its chord when it says one
  // (one walk over the elements marked .snd or .now, each list read from it in the document's order)
  let activeFig = null, activeFigId = null;
  const setActiveFig = (fig, id) => { activeFig = fig; activeFigId = id; };
  const markedIn = (els) => els.flatMap((e) => {
    const f = e.parentElement && e.parentElement.closest("figure");
    return f ? [{ fig: figId(f), chord: chordOf(e) }] : [];
  });
  const lit = () => {
    const els = sounding(activeFig || w.document);
    return { now: els.filter((e) => e.classList.contains("now") && e.hasAttribute("data-cad")).map((e) => +e.dataset.cad),
      sounding: els.filter((e) => e.classList.contains("snd") && e.classList.contains("kn-key") && e.parentElement && e.parentElement.closest("svg"))
        .map((e) => e.dataset.chord),
      marked: activeFig ? els.map((e) => ({ fig: activeFigId, chord: chordOf(e) })) : markedIn(els) };
  };
  const marked = () => {
    const els = sounding(activeFig || w.document);
    return activeFig ? els.map((e) => ({ fig: activeFigId, chord: chordOf(e) })) : markedIn(els);
  };
  // (and the onsets handed with it: when its notes start, for the pads)
  w.GuideExquis = { show(c, k, o) { if (c && !(o && o.pointed)) struck.push({ root: c.root, pcs: [...c.pcs], name: c.name, t: now,
    notes: c.notes ? [...c.notes] : null, onsets: o && o.onsets ? o.onsets.map((x) => ({ midi: x.midi, at: x.at })) : null, ...lit() }); },
    onDeviceKey() {}, baseFor: (t, low) => low - ((low - t) % 12 + 12) % 12, padLayout: () => "exquis", hand() {} };
  for (const s of scripts) {
    if (s.src && (chords ? /^guide_(theory|exquis)\.js$/ : /^guide_(theory|sound|exquis)\.js$/).test(s.src)) continue;
    w.eval(s.src ? readFileSync(join(input.docs, s.src), "utf8") : s.body);
  }
  if (chords) {
    await w.GuideSound.shared;
    for (const how of ["strike", "step"]) {
      const real = w.GuideSound[how];
      w.GuideSound[how] = (midis, seconds, got) => {
        strikes.push({ how, given: [...midis], seconds: how === "step" ? null : seconds, shape: how === "step" ? seconds || {} : null,
          at: now / 1000, notes: [], stopped: false, fade: null, released: [] });
        return real(midis, seconds, got);
      };
    }
  }
  const doc = w.document;
  if (key && doc.getElementById("pl-tonic")) {
    doc.getElementById("pl-tonic").value = String(key.tonic);
    doc.getElementById("pl-mode").value = key.minor ? "1" : "0";
    doc.getElementById("pl-tonic").dispatchEvent(new w.Event("change"));
  }
  run(5000);
  struck.length = 0;
  strikes.length = 0;
  return { w, doc, run, struck, strikes, marked, setActiveFig, clock: () => now };
}

// The elements below `root` that `pred` takes, in the document's order (`first`: the first one alone), walked by hand:
// the test's own look-ups run after every chord struck, and happy-dom's selector matching (with the cache notes it
// leaves on each element visited) cost about half of the run's time
function below(root, pred, first = false) {
  const out = [];
  const go = (e) => {
    for (let c = e.firstElementChild; c; c = c.nextElementSibling) {
      if (pred(c)) { out.push(c); if (first) return true; }
      if (go(c)) return true;
    }
    return false;
  };
  go(root);
  return out;
}
// The microtasks queued meanwhile run (the page's MutationObservers told, its promises taken further), as a browser
// runs them after each event: the presses follow each other in one go, so without it they waited for the end of the
// run, their records holding every element drawn and taken away (gigabytes after a few hundred presses)
const settle = () => new Promise((r) => setImmediate(r));
function sounding(root) {
  const out = [];
  const go = (parent) => {
    for (let c = parent.firstElementChild; c; c = c.nextElementSibling) {
      const cls = c.getAttribute("class");
      if (cls && ((cls.includes("snd") && c.classList.contains("snd")) || (cls.includes("now") && c.classList.contains("now")))) {
        out.push(c);
      }
      go(c);
    }
  };
  go(root);
  return out;
}
const inSvg = (e) => !!(e.parentElement && e.parentElement.closest("svg"));

function pickControl(fig, selKind, targetIdx) {
  let seen = 0;
  if (selKind === "button") {
    const go = (parent) => {
      for (let el = parent.firstElementChild; el; el = el.nextElementSibling) {
        if (el.tagName === "BUTTON" && seen++ === targetIdx) return el;
        const hit = go(el);
        if (hit) return hit;
      }
      return null;
    };
    return go(fig);
  }
  const go = (parent, insideSvg) => {
    for (let el = parent.firstElementChild; el; el = el.nextElementSibling) {
      if (insideSvg && el.getAttribute("role") === "button" && seen++ === targetIdx) return el;
      const hit = go(el, insideSvg || el.tagName.toLowerCase() === "svg");
      if (hit) return hit;
    }
    return null;
  };
  return go(fig, false);
}

// A triangle's chord, "0M" or "9m" (its root's pitch class, M major, m minor; "" when it says none): from data-chord,
// data-root and data-min, data-c ("0maj", "9min") or the start of its aria-label ("C major", "A minor")
const LETTER = { C: 0, D: 2, E: 4, F: 5, G: 7, A: 9, B: 11 };
function chordOf(el) {
  const d = el.dataset;
  if (d.chord) return d.chord;
  if (d.root !== undefined && d.min !== undefined) return `${d.root}${d.min === "1" || d.min === "true" ? "m" : "M"}`;
  const c = /^(\d+)([a-z]\w*)$/.exec(d.c || "");
  if (c) return c[1] + ({ maj: "M", min: "m" }[c[2]] || c[2]);
  const a = /^([A-G])([♭♯]*) (major|minor)\b/.exec(el.getAttribute("aria-label") || "");
  if (!a) return "";
  const pc = ((LETTER[a[1]] + [...a[2]].reduce((s, x) => s + (x === "♯" ? 1 : -1), 0)) % 12 + 12) % 12;
  return pc + (a[3] === "minor" ? "m" : "M");
}

// A chord struck as the on-screen Exquis is handed it, as chordOf reads a triangle: "0M", "9m", else its notes
function idOf(c) {
  const has = (d) => c.pcs.includes((c.root + d) % 12);
  return c.pcs.length === 3 && has(7) && (has(3) || has(4)) ? `${c.root}${has(3) ? "m" : "M"}` : `${c.root}:${c.pcs.join(".")}`;
}

// A drawing's grid: its viewBox and its triangles (corners and chord), the triangles marked as the key's home chord
// (.home), those that are that chord, the home marks drawn (.home-mark) and the triangles whose chord cannot be read
function drawing(svg, home) {
  const grid = [], wrong = [], on = [];
  let tris = 0, marked = 0, homes = 0, marks = 0, outlined = 0, unread = 0;
  const visit = (parent, inHomeMarks) => {
    for (let el = parent.firstElementChild; el; el = el.nextElementSibling) {
      const cls = el.getAttribute("class") || "";
      let nextHomeMarks = inHomeMarks;
      if (cls.includes("tr") || cls.includes("home-mark") || cls.includes("home-marks")) {
        const cl = el.classList;
        nextHomeMarks = inHomeMarks || cl.contains("home-marks");
        if (cl.contains("home-mark")) marks++;
        if (cl.contains("tr")) {
          const ch = chordOf(el);
          const pts = el.getAttribute("points");
          if (pts && !nextHomeMarks) {
            grid.push(pts.trim().split(/\s+/).sort().join(" ") + "|" + ch);
            tris++;
          }
          const isHome = cl.contains("home");
          const wantHome = ch === home;
          if (isHome) marked++;
          if (wantHome) homes++;
          if (isHome !== wantHome && wrong.length < 4) wrong.push(ch || "?");
          if (cl.contains("on")) on.push(ch);
          if (wantHome && pts && !cl.contains("back")) outlined++;
          if (!ch && !cl.contains("twin")) unread++;
        }
      }
      visit(el, nextHomeMarks);
    }
  };
  visit(svg, (svg.getAttribute("class") || "").includes("home-marks") && svg.classList.contains("home-marks"));
  grid.sort();
  on.sort();
  return { grid: (svg.getAttribute("viewBox") || "") + "#" + grid.join(";"), tris, marked, wrong, homes,
    on: on.join(" "), marks, outlined, unread };
}

const figId = (f) => f.id || (below(f, (el) => !!el.id, true)[0] || {}).id || "?";
const label = (el) => (el.getAttribute("aria-label") || el.textContent || "").trim().replace(/\s+/g, " ").slice(0, 50);

// Every control of a figure: the buttons (not the key bar's, the sound menu's or the theme's) and the triangles and
// other tappable shapes of its drawings ([role=button] in an <svg>)
function controls(doc, figs = null) {
  const figSet = figs ? new Set(figs) : null;
  const out = [];
  for (const fig of doc.querySelectorAll("figure")) {
    if (!fig.querySelector("svg .tr, svg [role=button], button")) continue;
    const id = figId(fig);
    if (figSet && !figSet.has(id)) continue;
    fig.querySelectorAll("svg [role=button]").forEach((b, i) => out.push({ fig: id, kind: "tap", sel: ["svg [role=button]", i] }));
    fig.querySelectorAll("button").forEach((b, i) => out.push({ fig: id, kind: "button", sel: ["button", i] }));
  }
  return out;
}

// How long the clock runs after a press, ms: longer than the longest sequence one can start (the sketchpad's loops, a chord lasting four bars)
const PRESS = 60000;
const results = [];
for (const [i, { page, key, setup = [], chords = null, figs = null, index = i }] of input.runs.entries()) {
  const { w, doc, run, struck, strikes, marked, setActiveFig, clock } = await load(page, key, chords);
  for (const sel of setup) { doc.querySelector(sel).dispatchEvent(new w.MouseEvent("click", { bubbles: true })); run(30000); }
  const home = `${key.tonic}${key.minor ? "m" : "M"}`;
  const figsById = new Map(below(doc, (f) => f.tagName === "FIGURE").map((f) => [figId(f), f]));
  let prevFig = null, prevAfter = null;
  for (const c of controls(doc, figs)) {
    let fig = figsById.get(c.fig);
    if (!fig || !fig.isConnected) {
      fig = below(doc, (f) => f.tagName === "FIGURE").find((f) => figId(f) === c.fig);
      if (fig) figsById.set(c.fig, fig);
    }
    const el = fig && pickControl(fig, c.sel[0], c.sel[1]);
    const res = { run: index, page, key, setup, mode: chords, fig: c.fig, kind: c.kind, label: el ? label(el) : "", played: [], seq: false, drawings: [] };
    if (!el || el.disabled) continue;   // gone with a list drawn again, or not to be pressed now
    res.seq = !!el.closest("[data-seq]");
    const svgs = () => below(fig, (s) => s.tagName.toLowerCase() === "svg").filter((s) => below(s, (el) => el.classList.contains("tr"), true).length);
    const before = (c.fig === prevFig && prevAfter !== null) ? prevAfter : svgs().map((s) => drawing(s, home));
    struck.length = 0;
    strikes.length = 0;
    setActiveFig(fig, c.fig);
    try {
      el.dispatchEvent(new w.MouseEvent("click", { bubbles: true, cancelable: true }));
      run(PRESS);
    } catch (e) { res.error = String(e && e.stack || e).slice(0, 300); }
    await settle();
    res.played = struck.map((s) => s.name);
    res.lit = struck.map((s) => ({ now: s.now, sounding: s.sounding }));
    // the figure's elements marked sounding as each chord struck, and after the press (the clock 60 s on): how long
    // after the last chord struck
    res.marks = struck.map((s) => s.marked.filter((m) => m.fig === c.fig).map((m) => m.chord));
    res.after = marked().filter((m) => m.fig === c.fig).map((m) => m.chord);
    setActiveFig(null, null);
    res.quiet = struck.length ? (clock() - struck[struck.length - 1].t) / 1000 : null;
    if (chords) {
      res.strikes = strikes.map((s) => ({ ...s, notes: [...s.notes] }));
      res.shown = struck.map((s) => ({ notes: s.notes, onsets: s.onsets, at: s.t / 1000 }));
    }
    res.chords = struck.map((s) => idOf(s));
    res.tapped = c.kind === "tap" && el.classList.contains("tr") && /^\d+[Mm]$/.test(chordOf(el)) ? chordOf(el) : "";
    const afterList = svgs().map((s) => [s, drawing(s, home)]);
    res.drawings = afterList.map(([s, a], idx) => ({ svg: s.id || "", same: !!before[idx] && before[idx].grid === a.grid,
      onSame: !!before[idx] && before[idx].on === a.on,
      tris: a.tris, homes: a.homes, marked: a.marked,
      wrong: a.wrong, marks: a.marks, outlined: a.outlined, unread: a.unread }));
    prevFig = c.fig;
    prevAfter = afterList.map(([, a]) => a);
    results.push(res);
  }
  w.happyDOM.abort();
  await w.happyDOM.close();
}
process.stdout.write(JSON.stringify(results));
