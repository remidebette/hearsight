/* The guides' sound: their Sound menu, on the live page's player. One copy for the theory guide's pages
   (docs/start.html and the other tabs of the journey) and docs/layouts.html. (The Exquis lights are the instrument panel's, beside the pads: hearsight/webui/exquis_link.js,
   through docs/guide_exquis.js.)

   The sound. A chord is a list of MIDI notes, the first its bass (a little louder). It plays on the shared player,
   hearsight/webui/sound.js (SoundPlayer: the soundfont files read and kept in the browser's cache, the decoding, the
   notes' scheduling, the compressor and the limiter), with the guides' options (OPTIONS): a recorded instrument of
   Fluid R3 GM (CC BY 3.0), pre-rendered one mp3 per note by gleitz/midi-js-soundfonts, electric piano by default
   (first in the menu), piano, strings, trumpet, or an electric guitar, clean or gritty (the same samples
   through the player's drive, DRIVE: a light overdrive); or the simple synth (one triangle wave, the guides' own voice), only when
   chosen: it never stands in for a recorded instrument. The samples come from sounds/<name>.js beside the page when it is there (a
   page published where it cannot fetch other sites; scripts/guide_sounds.py builds those files), else from the
   soundfont's site, else the guide is silent and the status line says so (the next chord tries again). Notes are decoded once, so that a page can
   have them ready before the first tap; the audio context starts on a tap, as browsers require. A chord sounds
   only when every one of its notes is decoded, its notes together, 20 ms after the call; struck before that, it
   sounds as soon as they are, unless another chord was struck or stop() was called meanwhile.
   Block or arpeggio. A chord (three notes or more) is struck as a block, or, when the reader chose arpeggio in the
   bar's Chords menu, as an arpeggio: the bass first, then the other notes from the lowest up, each started on the
   audio clock (the player's `delay`, never a timer, so a loop keeps its time) and ringing on to the chord's end, so
   that every note ends with the others and the whole chord is heard at its end. Its step is ARP_STEP, or less when
   the chord is short: every note has started by half its length (ARP_SPREAD), so it fits in its slot of a loop. A
   note alone or two (a scale, an interval) are as they are. Anything struck while an arpeggio has notes still to
   start stops it first (stop()), so that no arpeggio runs on under the next chord; a chord struck as a block with
   none running is exactly as before. The choice holds from the next chord struck (a loop playing goes on).
   The shared player is an ES module, loaded with the guides' music theory (docs/guide_theory.js, which imports it and
   sets it as the global SoundPlayer): when it cannot be had, the guides are silent and the status line says so. A
   chord struck in the moment before it has loaded is not heard. Its engine is its own, or smplr's for the trial of it
   when the page's address asks (?sound-engine=smplr: hearsight/webui/sound.js).

   - GuideSound.ready(midis): a promise of these notes' samples ({name}) for strike, or of null when there are
     none (the synth chosen, no audio, or the samples could not be had). Call it from the tap: it starts the audio. For a
     page whose first chord waits for the samples ("Loading the electric piano…" after 0.3 s).
   - GuideSound.strike(midis, seconds, got): sounds the notes now for `seconds` (then a short fade), on the samples
     when every note is decoded already, else as soon as they are, the instrument fetched and decoded meanwhile
     (a loop on a timer goes on, silent until then). got === null (ready() had no samples): silent, unless the
     synth is the sound chosen.
     Returns when each note starts (onsets: [{midi, at, seconds}], `at` in s from the call, the player's `ahead`
    included, the bass first), for the on-screen Exquis to light each note's pad as it sounds (docs/guide_exquis.js);
    null when nothing sounds (no player, no audio, no samples to be had).
  - GuideSound.onsets(midis, seconds): that list, as a chord struck now would play: an arpeggio's notes one after
    another (Chords: arpeggio, three notes or more), else all at once. The one rule both the sound and the lights
    follow.
  - GuideSound.stop(): fades what sounds. GuideSound.onStop(listener): listener() on each stop (the pads' lights of an
    arpeggio still to come are dropped then: a stop within strike, an arpeggio cut by the next chord, too).
  - GuideSound.step(midis, shape, got): a note of a melody (a scale played note by note), as a hand plays it
    legato (STEP, beside OPTIONS): the key before is let up STEP.overlap after these notes start, and what it
    sounded falls under a damper, exp(-t / STEP.tau) (player.release: no linear ramp from full level), so that two
    neighbouring notes are both at full level for STEP.overlap only, and the one before that is some -38 dB down
    by the next note: never three at once. shape {beats, first, last}: beats a note is held (1 by default; a
    scale's first note, home with its bass under it, keeps the beat, the bass let go with it under the same damper);
    first and last a touch stronger (STEP.accent, the others STEP.level, against a chord's 1); last: held STEP.last
    s, then let go under a slower damper (STEP.lastTau), never cut. GuideSound.hold(shape): how long a note of that
    shape is held, s (a page's timer to the next note: the note's beats times STEP.beat). One note, or two (a
    scale's first with its bass): never an arpeggio.
   - GuideSound.controls(element, {status, notes, onChange}): builds into `element` the Tonnetz picker (which chords a
     press on a Tonnetz builds), the Chords picker (block or arpeggio), the Sound picker and its
     status line (role="status", hidden while empty; into `status` instead when given: the guides give the one
     that floats under their sticky bar). `notes`: MIDI notes the page plays beyond KEPT (MIDI 36 to 79, decoded on
     every page), fetched and decoded at once so that the first tap is sampled. `onChange`: called when another sound is chosen (a page stops its loop there).
   The choice of sound is kept in localStorage under transcriptor.guideSound, one for all the guides (the
   chord moves guide's earlier key, moves.sound, is read when that one is not set); with neither, the electric
   piano. A reader who chose a sound keeps it. The Chords choice likewise, under transcriptor.guideChords ("block",
   the default, or "arpeggio"), so that it holds on every guide, and the Tonnetz choice under
   transcriptor.tonnetzChords (TONNETZ: "triads", "sevenths", the default, "extensions" or "all"; read by
   GuideSound.tonnetz(), at each press on a Tonnetz, docs/theory_pages.js).

   The bar's height. The Sound menu is in each guide's sticky bar (.guide-bar, docs/guide.css), which wraps to two
   lines on a narrow window. This script keeps --guide-bar-h on the root element equal to the bar's height (a
   ResizeObserver, from DOMContentLoaded), for the pages' contents columns and the headings jumped to, which stay
   below it; guide.css has a value for before that. Here, not in docs/guide_exquis.js, so that it holds when the
   on-screen Exquis cannot be loaded. On a phone the Chords and Sound menus fold behind a button (.gs-toggle, added
   here), so that the bar holds on one line.

   Limits: a classic script, loadable in Node (the document is touched only inside functions; module.exports when
   there is a `module`); there, the shared player is the global SoundPlayer when one is defined before this script, or
   once GuideTheory.ready has set it. */
var GuideSound = (function () {
  "use strict";
  const W = typeof window !== "undefined" ? window : null;
  // The words in the page's language (docs/guide_site.js, GuideSite.t); the English where there is none (Node)
  const t = (s, v) => (typeof GuideSite === "object" && GuideSite.t ? GuideSite.t(s, v)
    : v ? s.replace(/\{(\w+)\}/g, (m, k) => String(v[k])) : s);
  // The menu's list, the default first
  const SOUNDS = [["epiano", "Electric piano"], ["piano", "Piano"], ["strings", "Strings"], ["trumpet", "Trumpet"],
    ["clean", "Clean guitar"], ["grit", "Gritty guitar"],
    ["synth", "Simple synth"]];
  const FILES = { piano: "acoustic_grand_piano", epiano: "electric_piano_1", strings: "string_ensemble_1", trumpet: "trumpet",
    clean: "electric_guitar_clean", grit: "electric_guitar_clean" };
  const CUTS = { grit: "clean" };   // a sound on another one's cut file: fetched and decoded once for both
  // The notes decoded when a page loads, among those the cut files beside the pages hold (scripts/guide_sounds.py's
  // default, --low 21 --high 108, the whole soundfont: the outer notes only for the game's moved grid, decoded when shown): the instrument file comes from the browser's cache after the first visit, but decoded notes do
  // not outlive the page, and a chord waits for its notes not yet decoded
  const KEPT = Array.from({ length: 79 - 36 + 1 }, (_, i) => 36 + i);
  // Bass, the other notes. These samples peak near -20 dB: set so that a chord is about as loud as the synth's
  // (measured on rendered chords: -22 to -24 dB RMS, peaks under -7 dB); to tune by ear. The trumpet: seven triads with their bass
  // measured -27 dB RMS with the strings' levels, between the strings (-28) and the electric piano (-26). Below a real
  // trumpet's range (E3, MIDI 52: the guides' basses) the soundfont gives its lowest sample slowed down.
  // The clean guitar's seven triads: -25 dB.
  const LEVEL = { piano: [1.55, 1.05], epiano: [0.75, 0.52], strings: [0.9, 0.6], trumpet: [0.9, 0.6],
    clean: [1.1, 0.85], grit: [1.1, 0.85] }, SYNTH_LEVEL = [0.22, 0.13];
  // The clean guitar's low strings are recorded some 6 dB louder at the attack than the rest: brought down below E3
  // (MIDI 52), by a third of a dB a half step, 5 dB at most
  const EVEN = (midi) => 10 ** (-Math.max(0, Math.min(5, (52 - midi) / 3)) / 20);
  const EVENED = ["clean", "grit"];
  // The gritty guitar's drive (hearsight/webui/sound.js, driven): the edge of breaking up, not a full overdrive.
  // Worked out on the same triads: what the clipping adds is some 14 dB under the chord, 18 dB under a note alone;
  // `level` brings it back to the clean guitar's loudness. To tune by ear: `gain` (6: barely there; 20: a crunch)
  const DRIVE = { grit: { gain: 12, tone: 5000, level: 1.15 } };
  // The shared player's options for the guides: notes 20 ms ahead (a chord's notes start together), a sample's fade
  // of 0.25 s once its chord is over, the limiter at -6 dB, the cut files beside the page, one triangle wave struck
  // and fading over the chord's length
  const OPTIONS = { ahead: 0.02, fade: 0.25, limit: -6, beside: ((typeof window !== "undefined" && window.GUIDE_I18N && window.GUIDE_I18N.base) || "") + "sounds/",
                    synth: { partials: [[1, 1, "triangle"]], attack: 0.02, sustain: 1, release: 0.4 } };
  // A melody played as a hand plays it legato (step(); to tune by ear). beat: s a note (0.32 heard as hurried);
  // (a first note held longer was not wanted: every note of the run keeps the beat); last: s the last note is held
  // before it is let go; overlap: s the key before is let up after the next one sounds (fingers overlap); tau: s,
  // the damper's time constant once a key is let up (the level falls as exp(-t / tau): -38 dB a beat later; a
  // linear fade of 0.03 s, then of 0.25 s, from full level was heard as a chop); lastTau: the last
  // note's, left to ring out; level and accent: a melody note's level against a chord's, and the first and last's
  const STEP = { beat: 0.42, last: 1.2, overlap: 0.04, tau: 0.09, lastTau: 0.3, level: 0.8, accent: 0.9 };
  const LEN = 1.1, STOP_FADE = 0.15;   // s: a chord's length when none is given; the fade of stop()
  const SOUND_KEY = "transcriptor.guideSound", OLD_SOUND_KEY = "moves.sound";
  // The Chords menu, the default first; an arpeggio's step at most (s) and the part of the chord's length by which
  // its last note has started
  const CHORDS = [["block", "Block chords"], ["arpeggio", "Arpeggios"]], CHORDS_KEY = "transcriptor.guideChords";
  const ARP_STEP = 0.23, ARP_SPREAD = 0.5;
  // The Tonnetz menu: which chords a press on a drawing of the Tonnetz can build (docs/theory_pages.js, touch), the
  // smallest first: a named chord of three notes swept (the triangles, °, +, sus); of up to four (the default); of any
  // size; or anything, a note, a side, any notes swept, named or not
  const TONNETZ = [["triads", "Tonnetz: triads"], ["sevenths", "Tonnetz: sevenths"], ["extensions", "Tonnetz: extensions"],
    ["all", "Tonnetz: all"]], TONNETZ_DEFAULT = "sevenths";
  const TONNETZ_KEY = "transcriptor.tonnetzChords";

  function load(k) { try { return localStorage.getItem(k); } catch (e) { return null; } }
  function keep(k, v) { try { localStorage.setItem(k, v); } catch (e) { /* no storage */ } }
  const known = (name) => SOUNDS.some((s) => s[0] === name);
  const labelOf = (name) => SOUNDS.find((s) => s[0] === name)[1].toLowerCase();
  // The menus' words as shown, in the page's language (SOUNDS and CHORDS keep the English, the player's names)
  const shown = (label) => ({ "Electric piano": t("Electric piano"), Piano: t("Piano"), Strings: t("Strings"),
    Trumpet: t("Trumpet"),
    "Clean guitar": t("Clean guitar"), "Gritty guitar": t("Gritty guitar"),
    "Simple synth": t("Simple synth"), "Block chords": t("Block chords"), Arpeggios: t("Arpeggios"),
    "Tonnetz: triads": t("Tonnetz: triads"), "Tonnetz: sevenths": t("Tonnetz: sevenths"),
    "Tonnetz: extensions": t("Tonnetz: extensions"), "Tonnetz: all": t("Tonnetz: all") })[label] || label;

  // ---------------------------------------------------------------- the status line and the controls
  const views = [];          // {select, status}: each set of controls built
  let soundText = "", loadingSaid = false;   // loadingSaid: the line says a sound is loading (in any language)
  function say(text, loading) { soundText = text; loadingSaid = !!loading; render(); }

  // ---------------------------------------------------------------- the shared player
  let Player = null, player = null;   // SoundPlayer, and the guides' player once it has loaded
  const loaded = () => (typeof SoundPlayer === "function" ? SoundPlayer : null);
  const shared = (loaded() ? Promise.resolve(loaded())
    : typeof GuideTheory === "object" ? GuideTheory.ready.then(loaded) : Promise.resolve(null)).then((P) => {
    if (P) { Player = P; player = P(Object.assign({ engine: W ? P.engineFrom(W.location && W.location.search) : "own" }, OPTIONS)); }
    else if (W) say(t("The sound could not be loaded (hearsight/webui/sound.js): the guide is silent."));
    return player;
  });

  // ---------------------------------------------------------------- the sound
  let soundName = null;      // read from storage on first use
  function current() {
    if (soundName === null) {
      const kept = load(SOUND_KEY) || load(OLD_SOUND_KEY);
      soundName = known(kept) ? kept : SOUNDS[0][0];
    }
    return soundName;
  }
  const asked = new Set();     // every note asked for, decoded again when the sound changes
  // The sound's instrument on the player (its cut file beside the page has the menu's name)
  const instrumentOf = (name) => player.instrument(`${Player.SOUNDFONTS.fluid}${FILES[name]}-mp3.js`, labelOf(name), CUTS[name] || name);
  // These notes decoded in the sound chosen: {name}; null: there are none (the synth chosen, or not to be had). An
  // instrument that failed is asked for again, so that the sound comes back with the connection
  async function samples(midis, quiet) {
    const name = current();
    if (name === "synth") return null;
    if (instrumentOf(name).state === "failed") player.retry();
    const label = shown(SOUNDS.find((s) => s[0] === name)[1]).toLowerCase(), ins = instrumentOf(name);
    const slow = quiet ? 0 : setTimeout(() => say(t("Loading the {label}…", { label }), true), 300);
    const ok = await player.load(ins, midis);
    clearTimeout(slow);
    if (!ok) {
      if (!quiet || ins.state !== "ready") say(t("The {label} could not be loaded: try again, or choose another sound in the Sound menu.", { label }));
      return null;
    }
    if (!quiet || loadingSaid) say("");
    return { name };
  }
  // the MIDI numbers to load: a note between two (on 19 or 31 notes) plays the nearest one's sample, retuned
  const cleanNotes = (midis) => [...new Set(Array.from(midis, (m) => Math.round(Number(m))))].filter((m) => Number.isInteger(m) && m >= 0 && m < 128);
  function ready(midis) {
    const ms = cleanNotes(midis);
    ms.forEach((m) => asked.add(m));
    if (!player) return shared.then((p) => (p ? ready(ms) : null));   // the shared player still loading
    if (!player.start()) return Promise.resolve(null);   // within the tap, before anything is awaited
    return samples(ms, false);
  }
  let chordsName = null;    // read from storage on first use
  function chords() {
    if (chordsName === null) {
      const kept = load(CHORDS_KEY);
      chordsName = CHORDS.some((c) => c[0] === kept) ? kept : CHORDS[0][0];
    }
    return chordsName;
  }
  let tonnetzName = null;   // read from storage on first use
  function tonnetz() {
    if (tonnetzName === null) {
      const kept = load(TONNETZ_KEY);
      tonnetzName = TONNETZ.some((c) => c[0] === kept) ? kept : TONNETZ_DEFAULT;
    }
    return tonnetzName;
  }
  // An arpeggio of these notes over `seconds`: the bass (the first) at 0, then the others from the lowest up, a step
  // apart (ARP_STEP, less for a short chord: the last starts by ARP_SPREAD of the length), each to the chord's end
  function arpeggio(midis, seconds) {
    const notes = Array.from(midis, Number), order = [notes[0], ...notes.slice(1).sort((a, b) => a - b)];
    const step = order.length > 1 ? Math.min(ARP_STEP, (seconds * ARP_SPREAD) / (order.length - 1)) : 0;
    return order.map((midi, i) => ({ midi, delay: i * step, seconds: seconds - i * step }));
  }
  // When each note of a chord struck now starts (s from the call, the player's `ahead` in), and for how long
  function onsets(midis, seconds) {
    const notes = Array.from(midis, Number), len = seconds > 0 ? seconds : LEN;
    if (notes.length >= 3 && chords() === "arpeggio")
      return arpeggio(notes, len).map((n) => ({ midi: n.midi, at: OPTIONS.ahead + n.delay, seconds: n.seconds }));
    return notes.map((midi) => ({ midi, at: OPTIONS.ahead, seconds: len }));
  }
  const clock = () => (typeof performance !== "undefined" ? performance.now() : Date.now()) / 1000;
  let arpUntil = 0;            // when the arpeggio struck last has started its last note (clock())
  let turn = 0;                // the last chord struck, or stop(): a chord waiting for its samples gives way to it
  function strike(midis, seconds, got) { return sound(midis, seconds, got, 1, false); }
  // `gain`: the levels' factor (a melody's notes softer than chords); `melody`: the last note the tune, at a chord's
  // upper notes' level, the one before it (a bass) at the bass's, so that a note alone is never struck as a bass
  function sound(midis, seconds, got, gain, melody) {
    const notes = Array.from(midis, Number);
    notes.forEach((m) => asked.add(m));
    if (!player || !player.start()) return null;
    if (clock() < arpUntil) stop();   // an arpeggio still starting its notes
    const name = current(), ins = name === "synth" ? null : instrumentOf(name);
    const mine = ++turn;
    if (ins && got === null) return null;   // no samples to be had: silent, as the status line says
    const level = (first, midi) => {
      const bass = melody ? first && notes.length > 1 : first;
      return { synth: gain * SYNTH_LEVEL[bass ? 0 : 1], sample: ins ? gain * LEVEL[name][bass ? 0 : 1] * (EVENED.includes(name) ? EVEN(midi) : 1) : 0,
        drive: DRIVE[name] };
    };
    const plan = onsets(notes, seconds), last = plan[plan.length - 1];
    const play = () => {
      if (last && last.at > plan[0].at) {   // an arpeggio
        plan.forEach((n, i) => player.play(ins, n.midi, n.seconds, level(!i, n.midi), n.at - OPTIONS.ahead));
        arpUntil = clock() + last.at;
      } else plan.forEach((n, i) => player.play(ins, n.midi, n.seconds, level(!i, n.midi)));
    };
    if (!ins || player.has(ins, notes)) play();
    else samples(notes, false).then((ok) => { if (ok && mine === turn) play(); });
    return plan;
  }
  const stopped = [];
  function onStop(listener) { stopped.push(listener); }
  function stop(fade) {
    arpUntil = 0; turn++;
    stopped.forEach((f) => f());
    if (player) player.stop(fade === undefined ? STOP_FADE : fade);
  }
  // A melody's note: what sounds is let go STEP.overlap after these notes start, under the damper (player.release),
  // then they are struck, held for their beats (a last note: STEP.last, then let go under its own damper); the
  // note's length runs past its hold, so that the next note's release, not its own end, is what takes it
  function hold(shape) { return shape && shape.last ? STEP.last : ((shape && shape.beats) || 1) * STEP.beat; }
  function step(midis, shape, got) {
    arpUntil = 0;
    stopped.forEach((f) => f());
    if (player) player.release(STEP.overlap, STEP.tau);
    const last = !!(shape && shape.last), held = hold(shape);
    const plan = sound(midis, held + STEP.overlap + 6 * STEP.tau, got, last || (shape && shape.first) ? STEP.accent : STEP.level, true);
    if (plan && last) player.release(held, STEP.lastTau);
    return plan;
  }
  function choose(name, onChange) {
    stop(); say("");
    soundName = name;
    keep(SOUND_KEY, name);
    if (onChange) onChange(name);
    if (player && name !== "synth") { if (asked.size) samples([...asked], true); else instrumentOf(name); }   // ready for the next chord
  }

  // ---------------------------------------------------------------- the controls
  function render() {
    for (const v of views) {
      v.status.textContent = soundText;
      v.status.hidden = !soundText;
    }
  }
  // A labelled menu for the bar: its <label> (class `cls`), its <select> of `list` showing `value`, `change(v)` on a change
  function menu(cls, text, list, value, change) {
    const label = document.createElement("label");
    label.className = cls;
    label.append(text);
    const select = document.createElement("select");
    select.innerHTML = list.map(([v, l]) => `<option value="${v}">${shown(l)}</option>`).join("");
    select.value = value;
    select.addEventListener("change", () => change(select.value));
    label.appendChild(select);
    return { label, select };
  }
  function controls(element, options) {
    const opt = options || {};
    const { label, select } = menu("gs-sound", t("Sound"), SOUNDS, current(), (v) => {
      for (const w of views) w.select.value = v;
      choose(v, opt.onChange);
    });
    // Block or arpeggio: from the next chord struck (the Chords picker, beside the sound's)
    const arp = menu("gs-chords", t("Chords"), CHORDS, chords(), (v) => {
      for (const w of views) w.chords.value = v;
      chordsName = v;
      keep(CHORDS_KEY, v);
    });
    // What a press on a Tonnetz builds: from the next press
    const tz = menu("gs-tonnetz", "Tonnetz", TONNETZ, tonnetz(), (v) => {
      for (const w of views) w.tonnetz.value = v;
      tonnetzName = v;
      keep(TONNETZ_KEY, v);
    });
    tz.select.title = t("What a press on a Tonnetz plays: triads (a triangle, or a sweep of three notes: dim, aug, sus), sevenths (sweep a named chord of up to four notes), extensions (a named chord of any size), or all (single notes too, any notes swept). A tap on a side plays its two notes. On a touch screen one finger on the Tonnetz plays, two fingers scroll");
    element.appendChild(tz.label);
    element.appendChild(arp.label);
    element.appendChild(label);
    let status = opt.status;
    if (!status) { status = document.createElement("p"); status.className = "gs-status"; element.appendChild(status); }
    status.setAttribute("role", "status");
    views.push({ select, status, chords: arp.select, tonnetz: tz.select });
    render();
    shared.then((p) => {   // fetched and decoded now, every note the cut files hold: no first tap that waits
      if (!p || current() === "synth") return;
      cleanNotes([...KEPT, ...(opt.notes || [])]).forEach((m) => asked.add(m));
      samples([...asked], true);
    });
    return { select, status, chords: arp.select, tonnetz: tz.select };
  }

  // ---------------------------------------------------------------- the bar's height
  function followBar() {
    if (!W || typeof document === "undefined" || typeof document.querySelector !== "function") return;
    const bar = document.querySelector(".guide-bar");
    if (!bar) return;
    // On a phone the Chords and Sound menus fold behind one button, so that the bar holds on one line (guide.css)
    const place = typeof bar.querySelector === "function" ? bar.querySelector(".gs-place") : null;
    if (place && place.id && !bar.querySelector(".gs-toggle")) {
      const fold = document.createElement("button");
      fold.type = "button";
      fold.className = "gs-toggle";
      fold.setAttribute("aria-controls", place.id);
      fold.setAttribute("aria-expanded", "false");
      fold.textContent = t("Sound");
      fold.addEventListener("click", () => {
        const open = bar.classList.toggle("gs-open");
        fold.setAttribute("aria-expanded", String(open));
      });
      place.before(fold);
    }
    const set = () => document.documentElement.style.setProperty("--guide-bar-h", Math.ceil(bar.getBoundingClientRect().height) + "px");
    set();
    if (W.ResizeObserver) new W.ResizeObserver(set).observe(bar);
  }
  if (W && typeof document !== "undefined") {
    if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", followBar); else followBar();
  }

  return { SOUNDS, CHORDS, TONNETZ, STEP, tonnetz, ready, strike, step, hold, stop, onStop, onsets, controls, shared };
})();
if (typeof module !== "undefined") module.exports = GuideSound;
