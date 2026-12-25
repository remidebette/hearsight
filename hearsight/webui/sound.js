/* The notes' sound in the browser: one player for the live pages (hearsight/webui/index.html, its replay) and the
   guides (docs/start.html and the other tabs of the journey, docs/layouts.html, through docs/guide_sound.js, which builds their
   Sound menu on it). What differs between them is options: where the samples come from, the instruments, the
   levels, the simple synth's voice, a MIDI output.

   The method. An instrument is a file of gleitz/midi-js-soundfonts (SOUNDFONTS: Fluid R3 GM, CC BY 3.0, or Musyng
   Kite, CC BY-SA 3.0): a script setting MIDI.Soundfont.<instrument> = {"A0": "data:audio/mp3;base64,…", …}, one
   mp3 per note from A0 to C8, named with flats, C4 = MIDI note 60. It is read as JSON, never run (parse), fetched
   once and kept in the browser's Cache API (CACHE: offline after that; outside localhost or https there is no
   Cache API and it is fetched on each visit). A page published where it cannot fetch other sites carries the notes
   it plays as cut files beside it, <beside><cut>.js, each setting GUIDE_SOUNDS[cut] = {MIDI note: base64 mp3}
   (scripts/guide_sounds.py builds them): with the option `beside` and an instrument's `cut` name, that file is
   tried first, the soundfont's site after. A note's mp3 is decoded the first time it is asked for (a whole
   instrument decoded would take some 100 MB), on an OfflineAudioContext when the browser has one (no tap needed,
   so a page can have its notes ready before the first one; its buffers play in any context), else on the page's.
   Every note sounds through one chain: a compressor (so that a full chord doesn't clip), the notes' volume (a
   gain, the square of the volume given, so a slider's low half is not all faint), a limiter (threshold `limit`:
   the volume can lift the notes up to a record's loudness) and a trim of 2 dB (Chrome's compressor adds its own
   make-up gain, measured to reach 0 dB). A note with no sample at hand plays on the simple synth (the option
   `synth`: a few oscillators struck and fading). A MIDI output, when one is given, gets notes sent to it instead
   (a program change when the channel's changes, Note On, Note Off at the end, channel volume).

   The smplr trial (the option `engine`: "own", the default, is the above). With engine "smplr", the samples are
   loaded and played by smplr (MIT, danigb: its Soundfont, the local copy vendor/smplr.min.js made by
   scripts/vendor_smplr.mjs, imported the first time an instrument is asked for): the same soundfont file at the same
   address (its instrumentUrl: the page's choice, Fluid R3 GM in the guides, never smplr's own default kit, Musyng
   Kite), kept under the same Cache API name (CACHE: one copy for both), every note of the instrument decoded at once
   on the page's audio context (made then, before a tap: suspended until start()), each note started at the same time
   as ours and released over the same fade, into the same chain; the level of a note is its velocity (smplr's gain is
   velocity² / 127², times SMPLR_GAIN). What stays ours: the simple synth, the MIDI output, the volume, the chain.
   What it does not do: the cut files beside a page (a published guide fetches from the soundfont's site), a note
   still being decoded ("late": smplr has every note once ready), stop()'s own fade (each note fades over its fade).
   A page turns it on with ?sound-engine=smplr in its address (engineFrom); nothing is stored.

   The player, SoundPlayer(options); every option may be left out:
     ahead    s: how long after the call a note starts. 0 (the live page): at once, nothing added; the guides
              0.02, so that the notes of a chord start together
     fade     s: a sample's fade after its length (samples ring for seconds)
     limit    dB: the limiter's threshold
     volume   the notes' volume at first (1: their own level)
     synth    the simple synth: {partials: [[multiple of the note's frequency, amplitude, wave], …], attack (s to
              the peak), decay (s to the sustain level, at most the note's length), sustain (a fraction of the
              peak; 1: no decay), release (s after the note's length to silence)}
     beside   the folder of the cut files ("sounds/"); none: the soundfont's site only
     onState  called when an instrument starts loading, is loaded or fails (a page's status line)
     engine   "own" (default) or "smplr": who loads and plays the samples (ENGINES)
   - player.instrument(url, label, cut): the instrument of this soundfont file, {url, label, state, ready},
     fetched the first time it is asked for (cut: the name of its cut file beside the page). state "loading",
     "ready" or "failed"; ready: a promise, settled once it is one of the two last.
   - player.start(): makes the audio context, or resumes it; false without Web Audio. A page calls it from a tap.
   - player.load(ins, midis): a promise of true once every one of these notes is decoded, false if one cannot be.
   - player.has(ins, midis): true when every one of these notes is decoded already.
   - player.play(ins, midi, seconds, level, delay): sounds a note `delay` s from now (0 if left out; then `ahead`)
     for `seconds` (then its fade), at the peak level {sample, synth} of the way it is played, and says how:
     "sample"; "late", a note still being decoded, which starts once it is (at its time if that is still to come),
     for what is left of its length, unless stop() came meanwhile; "silent", the instrument
     still downloading (a page that would rather hear the synth asks has() first, the guides do); "synth", for an
     instrument that failed, a note outside its range or ins null; "none" without Web Audio. With level.drive
     ({gain, tone, level}: keep one object per sound), a sampled note goes through a guitar amplifier's drive first
     (driven): every note driven alike goes through the same one, summed, so a chord is driven harder than a note
     alone, and a note struck cleans up as it dies away. A soft clipping, tanh(gain · x) / gain, then a low-pass at
     `tone` Hz (a loudspeaker's), times `level`. A note between two
     MIDI numbers (a note of a 19- or 31-note clock: 60.63) plays the nearest one's sample retuned, the synth at
     its own frequency; load and has ask for the nearest one's.
   - player.send(midi, seconds, {ch, program, vel}): the note to the MIDI output, now: false with none, or when it
     fails. Never ahead: a Note On timed for later can't be taken back where the browser has no MIDIOutput.clear().
   - player.midi(output): the MIDI output (null: none); another one silences the one before.
   - player.stop(fade): every note sounding fades out over `fade` s (0.1 by default), a note still to start never
     does, and every channel used on the MIDI output gets All Notes Off.
   - player.release(after, tau): every note sounding is let go `after` s from now (past `ahead`), as a key let up
     under a damper: from then its level falls as exp(-t / tau) (setTargetAtTime, the way a struck string's damper
     takes it), and it is stopped at 6 tau (some -52 dB); a note that would start after then never does; a note
     already let go keeps the sooner of the two. Nothing
     else: the context, the MIDI output (whose notes end on their own Note Off) and later notes are untouched. For
     a melody played legato (the guides' scales: docs/guide_sound.js, GuideSound.step). Where the browser cannot
     hold a parameter at a time to come (no cancelAndHoldAtTime: Firefox), the curve starts from the note's own
     level then as its envelope gives it. smplr's notes: stopped at that time over their own release (ampRelease,
     the option `fade`), smplr's curve, not this one.
   - player.volume(v): the notes' volume (1: their own level), the channel volume of the MIDI output's channels.
   - player.retry(): the instruments that failed are fetched again when next asked for.
   - player.instruments: the instruments asked for, url → its record (for a status line).
   - SoundPlayer.parse(text): {MIDI note: base64 mp3} of a soundfont file; SoundPlayer.fetchText(url): a file's text
     from the cache, else fetched and kept there; SoundPlayer.SOUNDFONTS: the two soundfonts' sites;
     SoundPlayer.engineFrom(search): the engine a page's address asks for ("smplr" for ?sound-engine=smplr, else
     "own"); SoundPlayer.ENGINES.

   Limits: smplr's notes have no drive (they play clean). An ES module (no build step) that imports nothing when it is loaded (smplr's copy only for engine "smplr"),
   loadable in Node (the browser's objects, window among them, are looked up only inside functions). One audio context
   per player. General MIDI and the soundfonts have 12 notes to the octave (NOTES): another tuning would need other
   samples. A note decoded on the offline context is resampled when played (44.1 kHz in a context at the device's
   rate); a browser without an offline context decodes on the page's, once start() has made it. The MIDI output's
   notes are timed by the browser's own clock, not the audio context's. */
const SOUNDFONTS = { fluid: "https://gleitz.github.io/midi-js-soundfonts/FluidR3_GM/",
                     musyng: "https://gleitz.github.io/midi-js-soundfonts/MusyngKite/" };
const CACHE = "transcriptor-sounds-v1";   // the browser's Cache API store, one for every page (and either engine)
// The soundfonts name their notes with flats, 12 to the octave (General MIDI), C4 = MIDI note 60
const NAMES = ["C", "Db", "D", "Eb", "E", "F", "Gb", "G", "Ab", "A", "Bb", "B"], NOTES = NAMES.length;
const QUIET = 0.0001;   // an exponential ramp's floor (it cannot reach 0)
const ENGINES = ["own", "smplr"];
const SMPLR = "./vendor/smplr.min.js";   // smplr's local copy, beside this file (a variable: imported only when asked)
const SMPLR_GAIN = 2;   // smplr's gain after the velocity's (extraGain): a note's level up to 2 is a velocity up to 127
const DEFAULTS = {
  ahead: 0, fade: 0.2, limit: -8, volume: 1, beside: null, onState: null, engine: "own",
  // a triangle and its octave as a sine, struck, falling to a third of its peak, then fading (the live page's)
  synth: { partials: [[1, 1, "triangle"], [2, 0.25, "sine"]], attack: 0.008, decay: 0.5, sustain: 0.35, release: 0.25 },
};
const win = () => (typeof window !== "undefined" ? window : globalThis);
const now = () => (typeof performance !== "undefined" ? performance.now() : Date.now());
const isPromise = (x) => !!x && typeof x.then === "function";

// ---------------------------------------------------------------- the soundfont files
function parse(text) {
  const at = text.indexOf("MIDI.Soundfont."), start = text.indexOf("{", at), end = text.lastIndexOf("}");
  if (at < 0 || start < 0 || end < start) throw new Error("not a soundfont file");
  const notes = {};
  for (const [n, uri] of Object.entries(JSON.parse(text.slice(start, end + 1).replace(/,\s*}$/, "}")))) {   // a trailing comma isn't JSON
    const m = n.match(/^([A-G]b?)(-?\d+)$/), comma = typeof uri === "string" ? uri.indexOf(";base64,") : -1;
    if (m && NAMES.includes(m[1]) && uri.startsWith("data:audio/") && comma > 0) {
      notes[(+m[2] + 1) * NOTES + NAMES.indexOf(m[1])] = uri.slice(comma + ";base64,".length);
    }
  }
  return notes;
}
async function fetchText(url) {   // from the browser's cache, else downloaded and kept there
  let cache = null;
  try {
    cache = await caches.open(CACHE);   // no `caches` outside localhost or https: a plain fetch
    const hit = await cache.match(url);
    if (hit) return await hit.text();
  } catch (e) { cache = null; }
  const r = await fetch(url);
  if (!r.ok) throw new Error(String(r.status));
  if (cache) try { await cache.put(url, r.clone()); } catch (e) { /* not kept */ }
  return r.text();
}
function fromBeside(folder, cut) {   // <folder><cut>.js, which sets GUIDE_SOUNDS[cut]; null when it is not there
  if (typeof document === "undefined" || !document.head) return Promise.resolve(null);
  return new Promise((done) => {
    const s = document.createElement("script");
    s.onload = () => done((win().GUIDE_SOUNDS || {})[cut] || null);
    s.onerror = () => { s.remove && s.remove(); done(null); };
    s.src = `${folder}${cut}.js`;
    document.head.appendChild(s);
  });
}
// The engine a page's address asks for: ?sound-engine=smplr, else our own
function engineFrom(search) {
  return new URLSearchParams(search || "").get("sound-engine") === "smplr" ? "smplr" : "own";
}

export function SoundPlayer(options) {
  const opt = Object.assign({}, DEFAULTS, options || {});
  const voice = Object.assign({}, DEFAULTS.synth, opt.synth || {});
  const smplr = opt.engine === "smplr";
  const instruments = new Map();   // url → {url, label, cut, state, ready, notes, buffers: midi → AudioBuffer | promise | null; sf: smplr's}
  const drives = new Map();        // a level's drive → the node its notes go into
  let audio = null, dec = null, vol = opt.volume, generation = 0, lib = null;
  const voices = new Set();        // the notes sounding, {srcs, g}
  let out = null;                  // the MIDI output
  const used = new Set(), programs = new Map();   // the output's channels used, and the program each was given
  const changed = () => { if (opt.onState) opt.onState(); };

  // ---------------------------------------------------------------- the audio context and its chain
  function context() {   // made once, not resumed (false without Web Audio)
    const W = win(), Ctx = W && (W.AudioContext || W.webkitAudioContext);
    if (!Ctx) return false;
    if (!audio) {
      const ctx = new Ctx(), comp = ctx.createDynamicsCompressor(), gain = ctx.createGain();
      const limit = ctx.createDynamicsCompressor(), trim = ctx.createGain();
      limit.threshold.value = opt.limit; limit.knee.value = 0; limit.ratio.value = 20; limit.attack.value = 0; limit.release.value = 0.1;
      trim.gain.value = 0.8;
      gain.gain.value = vol * vol;
      comp.connect(gain); gain.connect(limit); limit.connect(trim); trim.connect(ctx.destination);
      audio = { ctx, out: comp, gain };
    }
    return true;
  }
  function start() {
    if (!context()) return false;
    if (audio.ctx.state === "suspended") audio.ctx.resume();
    return true;
  }
  // Where notes are decoded: an offline context (no tap needed; its buffers play in any context), else the page's
  function decoder() {
    const W = win(), Off = W && (W.OfflineAudioContext || W.webkitOfflineAudioContext);
    if (!dec && Off) try { dec = new Off(1, 1, 44100); } catch (e) { dec = null; }
    return dec || (audio && audio.ctx);
  }

  // ---------------------------------------------------------------- the instruments
  function instrument(url, label, cut) {
    let s = instruments.get(url);
    if (!s) {
      s = { url, label, cut: cut || null, state: "loading", notes: null, buffers: new Map(), sf: null };
      instruments.set(url, s);
      s.ready = (smplr ? smplrLoad(s)
        : (opt.beside && s.cut ? fromBeside(opt.beside, s.cut) : Promise.resolve(null))
          .then((t) => t || fetchText(url).then(parse))
          .then((t) => { s.notes = t; }))
        .then(() => { s.state = "ready"; }, () => { s.state = "failed"; })
        .then(changed);
      changed();
    }
    return s;
  }
  // smplr's Soundfont for this file, every note decoded, into our chain (a promise, rejected when it cannot be)
  async function smplrLoad(s) {
    const m = await (lib || (lib = import(SMPLR)));
    if (!context()) throw new Error("no Web Audio");
    s.sf = m.Soundfont(audio.ctx, { instrumentUrl: s.url, destination: audio.out, storage: m.CacheStorage(CACHE),
                                    extraGain: SMPLR_GAIN, volume: 127 });   // volume 127: the channel's gain 1
    await s.sf.ready;
  }
  function retry() { for (const [url, s] of instruments) if (s.state === "failed") instruments.delete(url); }
  // A note's AudioBuffer, a promise of it while it is decoded, or null: outside the instrument's range, or nothing
  // to decode with yet (then not kept: asked again later)
  function buffer(s, note) {
    const midi = Math.round(note);   // a note between two plays the nearest one's sample, retuned
    if (s.buffers.has(midi)) return s.buffers.get(midi);
    if (!s.notes) return null;
    const data = s.notes[midi], ctx = data ? decoder() : null;
    if (!data) { s.buffers.set(midi, null); return null; }
    if (!ctx) return null;
    const p = new Promise((done) => {
      let over = false;
      const got = (b) => { if (!over) { over = true; done(b || null); } };
      try {
        const bin = atob(data), bytes = new Uint8Array(bin.length);
        for (let i = 0; i < bin.length; i++) bytes[i] = bin.charCodeAt(i);
        const r = ctx.decodeAudioData(bytes.buffer, got, () => got(null));   // the callbacks for older Safari
        if (isPromise(r)) r.then(got, () => got(null));
      } catch (e) { got(null); }
    }).then((b) => { s.buffers.set(midi, b); return b; });
    s.buffers.set(midi, p);
    return p;
  }
  // The note whose sample plays a note (rounded to the nearest whole note): itself, or for a note the cut files do not
  // hold the nearest one they hold, up to an octave away, retuned to the note's pitch (2^(cents/1200))
  function near(s, note) {
    const midi = Math.round(note);
    if (!s.notes || s.notes[midi]) return midi;
    for (let d = 1; d <= 12; d++) for (const m of [midi - d, midi + d]) if (s.notes[m]) return m;
    return midi;
  }
  async function load(s, midis) {
    await s.ready;
    if (s.state !== "ready") return false;
    if (s.sf) return true;   // smplr: every note decoded once ready
    const got = await Promise.all(Array.from(midis, (m) => buffer(s, near(s, m))));
    return got.every(Boolean);
  }
  function has(s, midis) {
    if (s && s.sf) return s.state === "ready";
    return !!s && s.state === "ready" && Array.from(midis).every((m) => { const b = s.buffers.get(near(s, m)); return !!b && !isPromise(b); });
  }

  // ---------------------------------------------------------------- the notes
  // The input of a drive's amplifier, made the first time one of its notes plays: soft clipping, a low-pass, the chain
  function driven(d) {
    let into = drives.get(d);
    if (!into) {
      const ctx = audio.ctx, tone = ctx.createBiquadFilter(), g = ctx.createGain();
      into = ctx.createWaveShaper();
      into.curve = Float32Array.from({ length: 4097 }, (_, i) => Math.tanh(d.gain * (i / 2048 - 1)) / d.gain);
      into.oversample = "4x";   // else the harmonics above half the sample rate fold back as false notes
      tone.type = "lowpass"; tone.frequency.value = d.tone;
      g.gain.value = d.level;
      into.connect(tone); tone.connect(g); g.connect(audio.out);
      drives.set(d, into);
    }
    return into;
  }
  // A note sounding: its sources, its gain, when it starts, and its level at a time as its envelope gives it (for
  // release where the parameter cannot be held)
  function keep(srcs, g, t, level) {
    const v = { srcs, g, t, level };
    voices.add(v);
    srcs[0].onended = () => voices.delete(v);
  }
  function sampleNote(buf, seconds, level, t, cents = 0, drive = null) {
    const ctx = audio.ctx, src = ctx.createBufferSource(), g = ctx.createGain();
    src.buffer = buf;
    if (cents) src.playbackRate.value = 2 ** (cents / 1200);   // retuned (playbackRate: also where detune is missing)
    g.gain.setValueAtTime(level, t);
    g.gain.setValueAtTime(level, t + seconds);
    g.gain.linearRampToValueAtTime(0, t + seconds + opt.fade);
    src.connect(g); g.connect(drive ? driven(drive) : audio.out);
    src.start(t);
    src.stop(t + seconds + opt.fade + 0.05);   // silent by then
    keep([src], g, t, (at) => (at <= t + seconds ? level : level * Math.max(0, 1 - (at - t - seconds) / opt.fade)));
  }
  function synthNote(midi, seconds, peak, t) {
    const ctx = audio.ctx, g = ctx.createGain(), f = 440 * 2 ** ((midi - 69) / NOTES), end = t + seconds + voice.release;
    g.gain.setValueAtTime(QUIET, t);
    g.gain.exponentialRampToValueAtTime(peak, t + voice.attack);
    // the decay ends within the note, never before the attack's end
    const held = t + Math.max(voice.attack + 0.012, Math.min(seconds, voice.decay)), floor = peak * voice.sustain;
    if (voice.sustain < 1) g.gain.exponentialRampToValueAtTime(floor, held);
    g.gain.exponentialRampToValueAtTime(QUIET, end);
    g.connect(audio.out);
    const srcs = voice.partials.map(([mult, amp, type]) => {
      const o = ctx.createOscillator(), og = ctx.createGain();
      o.type = type; o.frequency.value = f * mult; og.gain.value = amp;
      o.connect(og); og.connect(g);
      o.start(t); o.stop(end + 0.05);
      return o;
    });
    // its level at a time: the exponential ramps above (the attack's taken as reached)
    const top = voice.sustain < 1 ? floor : peak, from = voice.sustain < 1 ? held : t + voice.attack;
    keep(srcs, g, t, (at) => (at <= from ? top : top * (QUIET / top) ** Math.min(1, (at - from) / (end - from))));
  }
  function play(s, midi, seconds, level, delay) {
    if (!start()) return "none";
    const t = audio.ctx.currentTime + opt.ahead + (delay || 0), cents = (midi - Math.round(midi)) * 100;
    const synth = () => { synthNote(midi, seconds, level.synth, t); return "synth"; };
    if (!s || s.state === "failed") return synth();
    if (s.state === "loading") return "silent";
    if (s.sf) {   // smplr: its gain is velocity² / 127² times SMPLR_GAIN
      const velocity = Math.min(127, 127 * Math.sqrt(Math.max(0, level.sample) / SMPLR_GAIN));
      s.sf.start({ note: Math.round(midi), detune: cents, velocity, time: t, duration: seconds, ampRelease: opt.fade });
      return "sample";
    }
    const from = near(s, midi), shift = (midi - from) * 100;   // cents from the sample played to the note
    const b = buffer(s, from);
    if (b === null) return synth();
    if (!isPromise(b)) { sampleNote(b, seconds, level.sample, t, shift, level.drive); return "sample"; }
    const gen = generation;
    b.then((got) => {   // at its time, or as soon as it can: then shorter by the time lost
      const at = Math.max(t, audio.ctx.currentTime + opt.ahead), late = at - t;
      if (got && gen === generation && late < seconds) sampleNote(got, seconds - late, level.sample, at, shift, level.drive);
    });
    return "late";
  }
  function stop(fade) {
    const f = fade === undefined ? 0.1 : fade;
    generation++;   // the notes still being decoded stay silent
    if (audio) {
      const t = audio.ctx.currentTime;
      for (const { srcs, g } of voices) {
        const p = g.gain;
        if (p.cancelAndHoldAtTime) p.cancelAndHoldAtTime(t);
        else { p.cancelScheduledValues(t); p.setValueAtTime(p.value, t); }
        p.linearRampToValueAtTime(0, t + f);
        for (const src of srcs) try { src.stop(t + f); } catch (e) { /* already stopped */ }
      }
    }
    voices.clear();
    for (const s of instruments.values()) if (s.sf) s.sf.stop();   // smplr's notes: each over its own fade
    midiAllOff();
  }

  function release(after, tau) {
    const end = tau * 6;   // e^-6: some -52 dB, inaudible under what plays
    if (audio) {
      const t = audio.ctx.currentTime + opt.ahead + (after || 0);
      for (const v of [...voices]) {
        const p = v.g.gain;
        if (v.off !== undefined && v.off <= t) continue;   // silent by then already
        if (v.t >= t) {   // not started by then: never
          for (const src of v.srcs) try { src.stop(v.t); } catch (e) { /* already stopped */ }
          p.cancelScheduledValues(v.t); p.setValueAtTime(0, v.t);
          voices.delete(v);
          continue;
        }
        // let go at t (a release asked for later, a note's own ring, is brought forward; one asked for sooner stays)
        if (v.off !== undefined && v.let <= t) continue;
        if (p.cancelAndHoldAtTime) p.cancelAndHoldAtTime(t);
        else { p.cancelScheduledValues(t); p.setValueAtTime(v.level(t), t); }
        p.setTargetAtTime(0, t, tau);
        v.let = t; v.off = t + end;
        for (const src of v.srcs) try { src.stop(t + end); } catch (e) { /* already stopped */ }
      }
      for (const s of instruments.values()) if (s.sf) s.sf.stop({ time: t });   // smplr's notes: over their own release
    }
  }

  // ---------------------------------------------------------------- the MIDI output
  // GM channel volume is already a curve in decibels (40·log10(cc/127)): the volume as it is, at most full; above
  // 1 the notes are struck harder instead
  function channelVolume(ch) { try { out.send([0xB0 | ch, 7, Math.round(127 * Math.min(1, vol))]); } catch (e) { /* the output failed */ } }
  function send(midi, seconds, { ch, program, vel }) {
    if (!out) return false;
    const v = Math.max(1, Math.min(127, Math.round((vel || 90) * Math.max(1, vol))));
    try {
      if (programs.get(ch) !== program) { out.send([0xC0 | ch, program]); programs.set(ch, program); channelVolume(ch); }
      out.send([0x90 | ch, midi, v]);
      out.send([0x80 | ch, midi, 0], now() + seconds * 1000);
    } catch (e) { return false; }
    used.add(ch);
    return true;
  }
  function midiAllOff() {   // All Notes Off on every channel used (the Note Offs still to come dropped where the browser can)
    if (out) {
      try { out.clear(); } catch (e) { /* not in every browser */ }
      for (const ch of used) try { out.send([0xB0 | ch, 123, 0]); } catch (e) { /* the output failed */ }
    }
    used.clear();
  }
  function midi(output) {
    if ((output && output.id) === (out && out.id)) return;
    midiAllOff();
    out = output || null;
    programs.clear();
  }
  function volume(v) {
    vol = v;
    if (audio) audio.gain.gain.setTargetAtTime(vol * vol, audio.ctx.currentTime, 0.02);
    if (out) for (const ch of used) channelVolume(ch);
  }

  return { instrument, start, load, has, play, send, midi, stop, release, volume, retry, instruments };
}
SoundPlayer.parse = parse;
SoundPlayer.fetchText = fetchText;
SoundPlayer.SOUNDFONTS = SOUNDFONTS;
SoundPlayer.CACHE = CACHE;
SoundPlayer.ENGINES = ENGINES;
SoundPlayer.engineFrom = engineFrom;
