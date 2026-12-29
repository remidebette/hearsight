"""The analysis after transcription, on perfect notes: each song's reference MIDI fed as if live.

Keys mode is two things: a note model, then the logic that turns notes into beats, bars, loop,
chords and key (hearsight/analysis.py). On real recordings the two errors mix. Here the notes are
perfect: the song's reference.mid (hearsight/reference.py; drums left out) is fed note by note, in
time order, in 20 ms steps, each note at its exact onset and offset. What is still wrong is the
logic's own error: an upper bound for keys mode (the notes come with no delay and no mistakes).

Systems:
  live    hearsight/analysis.py Analyzer as the live tools run it (provisional chords on)
  study   hearsight/study.py: the whole song at once (global tempo, beats by dynamic programming,
          chords by Viterbi over the beats, key from everything heard)
  grid    study's chords on the MIDI's own beats and bars (chord labelling alone, no beat error)

Feeds (--feed): which instruments are heard
  novoice   every pitched instrument but the voice (default: what band mode's note page shows)
  pitched   every pitched instrument, voice included
  keys      keyboards only (piano, organ, synths, mallets): keys mode's ideal case
  chords    chord instruments and the bass (no voice, no lead lines: synth leads, reeds, brass)

Reference (hearsight/reference.py): beats and bars from the MIDI's tempo map and time signatures;
chords from the chord names in the tab or score, or the song's chart (--chords web: the chord
order of the sheet source in chords.json, a chord sheet without bar lengths, aligned on the MIDI's beats;
it is placed with the same template scores the analysis uses, so its timing flatters the chord
scores a little, but which chords and in what order is the sheet's); the key from those
chords (or <private>/songs/<song>/key.txt, one line such as "A minor" or "B♭ Dorian", which wins;
"none" when the key is too ambiguous to score).

Scores (on the MIDI's beats):
  tempo      the tempo found vs the MIDI's: right (within 4%), or the ratio (×2, ×½, ×1.5...)
  beat F     beats found within 70 ms of the MIDI's (mir_eval); AMLt allows double/half tempo and
             the off-beat
  downbeat F the beats shown as beat 1 of a bar vs the MIDI's bar lines; bar ok = share of beats
             whose shown bar has the MIDI's length
  loop       share of beats where the loop shown has the length of the chords' own repeat
             (the smallest period over which the reference roots repeat locally); ×n = a multiple
  root, triad  at the middle of each beat with a reference chord: the chord decided for that beat
             (decision) and the chord on screen at that moment (screen: includes the display
             delay, live only)
  7th        on beats with the triad right, the 7th (none, 7, maj7, 6...) right too
  lines/chg  chord lines shown per reference chord change (1.0 = no flicker; a new 7th counts)
  Chord means are over the songs whose chord symbols cover half the song or more (a tab that
  names chords only now and then gives no fair count of changes) and that have more than a bass
  part; the others are marked in the table.
  key        the key shown vs the reference, per beat (after the first is shown) and at the end;
             tonic = the tonality's tonic note right (A minor and A Dorian agree)
  key lines  key changes shown (0 = it never moved after the first)

Usage:
  uv run scripts/midi_analysis.py [my_song ...] [--systems live study grid] [--feed novoice]
      [--chords sheet|web] [--json out/midi_analysis/results.json] [--record LABEL]
  With no song, every song with a reference.mid. Results per song are printed; --json keeps them,
  --record adds them to the results store (hearsight/results.py, scripts/scorecard.py).
"""

import argparse
import json
import sys
import time
from collections import Counter, namedtuple
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import mir_eval
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from hearsight import modes, reference, results as store, songs  # noqa: E402
from hearsight.analysis import Analyzer  # noqa: E402
from hearsight.pitch import PitchClass, note  # noqa: E402
from hearsight.study import local_loops  # noqa: E402

STEP = 0.02
MIN_COVERAGE = 0.5  # chord means only over songs whose chord symbols cover half the song or more
MIN_WEB_FIT = 0.55  # --chords web: songs whose aligned chord order fits the notes this well
Event = namedtuple("Event", "kind pitch velocity time")
FEEDS = {
    "novoice": lambda f: f != "voice",
    "pitched": lambda f: True,
    "keys": lambda f: f in ("piano", "organ", "synth pad", "synth lead", "mallets"),
    "chords": lambda f: f not in ("voice", "synth lead", "reed", "brass"),
}
# Analyzer chord quality -> (triad kind, seventh), as reference.RefChord has them
QUALITY = {"": ("maj", ""), "m": ("min", ""), "dim": ("dim", ""), "aug": ("aug", ""), "sus2": ("sus", ""),
           "sus4": ("sus", ""), "5": ("5", ""), "7": ("maj", "7"), "maj7": ("maj", "maj7"), "m7": ("min", "7"),
           "m7♭5": ("dim", "m7♭5"), "6": ("maj", "6"), "m6": ("min", "6"), "dim7": ("dim", "dim7"),
           "add9": ("maj", "")}
# A label's mode, lower case -> (minor family, the mode as hearsight/scales.py names it)
MODES = {"major": (False, "major"), "minor": (True, "minor"), "dorian": (True, "Dorian"),
         "phrygian": (True, "Phrygian"), "lydian": (False, "Lydian"), "mixolydian": (False, "Mixolydian"),
         "locrian": (True, "Locrian")}
NAMES = ["C", "C♯", "D", "E♭", "E", "F", "F♯", "G", "A♭", "A", "B♭", "B"]


def events_of(notes):
    notes = [n for n in notes if not n.between]   # the live logic knows the 12 pitch classes only
    ev = [Event("on", n.pitch, n.velocity, n.onset) for n in notes]
    ev += [Event("off", n.pitch, 0, n.offset) for n in notes]
    return sorted(ev, key=lambda e: (e.time, e.kind == "on"))


def as_chord(c):
    """Analyzer Chord -> (root, kind, seventh) or None (no chord, bass only)."""
    if c is None or c.quality == " (bass)":
        return None
    kind, seventh = QUALITY.get(c.quality, ("other", ""))
    return c.root, kind, seventh


# ---------- systems: each returns the same dict of outputs ----------

def run_live(notes, end):
    """Feed the notes in 20 ms steps; log every beat decision and every screen change."""
    an = Analyzer(provisional=True)
    ev = events_of(notes)
    i, t = 0, 0.0
    screen, beats = [], []  # screen: (time shown, chord, new line)
    while t < end + 1.0:
        t += STEP
        batch = []
        while i < len(ev) and ev[i].time <= t:
            batch.append(ev[i])
            i += 1
        n0 = len(an.timeline)
        for c in an.update(batch, t):
            screen.append((t, as_chord(c.chord), not c.refines))
        for index, start, chord in an.timeline[n0:]:
            info = an.loop_info()
            pos = an.display_position(index)
            beats.append({"t": start, "chord": as_chord(chord), "loop": info[0] if info else None,
                          "bar": info[2] if info else None, "pos": pos[1] if pos else None,
                          "key": (an.key.key.tonic, an.key.key.minor) if an.key.key else None,
                          "tonic": an.key.choice[0] if an.key.key else None})
    return {"tempo": an.tempo(), "beats": beats, "screen": screen, "key_changes": an.key.changes,
            "tonality": an.key.tonality(), "scale": an.key.scale_text()}


def run_study(notes, end, grid=None):
    from hearsight import study
    res = study.analyse(notes, grid=grid)
    beats = []
    for k, t in enumerate(res.beats):
        beats.append({"t": float(t), "chord": as_chord(res.chords[k]), "loop": res.loops[k],
                      "bar": res.beats_per_bar, "pos": int(res.beat_in_bar[k]) if res.beat_in_bar is not None else None,
                      "key": (res.key.tonic, res.key.minor), "tonic": res.tonic})
    screen, last = [], "start"
    for b in beats:
        if b["chord"] != last:
            screen.append((b["t"], b["chord"], True))
            last = b["chord"]
    return {"tempo": res.bpm, "beats": beats, "screen": screen, "key_changes": 0,
            "tonality": res.tonality, "scale": res.scale_text}


# ---------- scoring ----------

def key_reference(ref):
    """(tonic, minor, parent major) of the reference key, from the labels you or the community
    gave (scripts/labels.py review), key.txt or the chords, or None."""
    f = songs.folder(ref.song) / "key.txt"
    lab = songs.folder(ref.song) / "labels.json"
    lab = json.loads(lab.read_text(encoding="utf-8")) if lab.exists() else {}
    mode = {"harmonic minor": "minor", "melodic minor": "minor", "minor + leading tone": "minor"}.get(lab.get("scale"), str(lab.get("scale")))
    if lab.get("sources", {}).get("key") in ("validated by ear", "community analysis", "review proposal") and mode.lower() in MODES:
        text = f"{lab['tonic']} {mode}".replace("♭", "b").replace("♯", "#")
    elif f.exists():
        text = f.read_text(encoding="utf-8").split("  #")[0].strip().replace("♭", "b").replace("♯", "#")
    else:
        text = None
    if text:
        if text == "none":
            return None  # too ambiguous to score
        name, mode = text.split()[:2]
        tonic = note(name)
        minor, mode = MODES[mode.lower()]
        return tonic, minor, modes.parent(tonic, mode)
    if ref.key is None:
        return None
    tonic, minor = ref.key
    return tonic, minor, modes.parent(PitchClass(tonic), "minor" if minor else "major")


def score(ref, out):
    rb = ref.beats
    mids = (rb[:-1] + rb[1:]) / 2
    truth = [ref.chord_at(m) for m in mids]
    est_t = np.array([b["t"] for b in out["beats"]])
    res = {}

    # Tempo: the reference's median tempo over the beats with notes
    ref_bpm = float(np.median(ref.bpm))
    if out["tempo"]:
        ratio = out["tempo"] / ref_bpm
        named = min((1, 2, 0.5, 1.5, 2 / 3, 3, 1 / 3, 4, 0.25), key=lambda r: abs(np.log(ratio / r)))
        res["tempo"] = (out["tempo"], ratio, named if abs(ratio / named - 1) < 0.04 else None)
    else:
        res["tempo"] = (None, None, None)

    # Beats (only where the reference has notes: no beats are expected in silence)
    first, last = ref.notes[0].onset, max(n.offset for n in ref.notes)
    ref_in = rb[(rb >= first - 0.05) & (rb <= last)]
    est_in = est_t[(est_t >= first - 0.05) & (est_t <= last)]
    res["beat_f"] = mir_eval.beat.f_measure(ref_in, est_in)
    res["amlt"] = mir_eval.beat.continuity(ref_in, est_in)[3] if len(est_in) > 1 else 0.0

    # Downbeats and bar length
    downs = np.array([b["t"] for b in out["beats"] if b["bar"] and b["pos"] is not None and b["pos"] % b["bar"] == 0])
    ref_down = ref.downbeats[(ref.downbeats >= first - 0.05) & (ref.downbeats <= last)]
    res["down_f"] = mir_eval.beat.f_measure(ref_down, downs[(downs >= first - 0.05) & (downs <= last)]) if len(downs) else 0.0
    bar_ok = []
    for b in out["beats"]:
        k = np.searchsorted(rb, b["t"] + 1e-6) - 1
        if first <= b["t"] <= last and 0 <= k < len(rb):
            bar_ok.append(b["bar"] == ref.beats_per_bar[k])
    res["bar_ok"] = float(np.mean(bar_ok)) if bar_ok else 0.0

    def est_at(t):
        k = np.searchsorted(est_t, t, side="right") - 1
        return out["beats"][k] if k >= 0 else None

    # Loop
    roots = [c.root if c is not None else None for c in truth]
    loops = local_loops(roots) if any(roots) else []
    loop_hits = Counter()
    for k, p in enumerate(loops):
        if p is None:
            continue
        b = est_at(mids[k])
        shown = b["loop"] if b else None
        loop_hits["n"] += 1
        if shown is not None:
            # the shown loop counts in its own beats: convert with the tempo ratio
            r = res["tempo"][2] or 1
            shown_ref = shown / r
            loop_hits["right"] += abs(shown_ref - p) < 0.5
            loop_hits["multiple"] += abs(shown_ref - p) >= 0.5 and (
                abs(shown_ref / p - round(shown_ref / p)) < 0.01 or abs(p / shown_ref - round(p / shown_ref)) < 0.01)
    res["loop"] = (loop_hits["right"] / loop_hits["n"], loop_hits["multiple"] / loop_hits["n"]) if loop_hits["n"] else None

    # Chords: decision and screen, at each beat's middle
    screen_t = np.array([s[0] for s in out["screen"]])

    def screen_at(t):
        k = np.searchsorted(screen_t, t, side="right") - 1
        return out["screen"][k][1] if k >= 0 else None
    c = Counter()
    for m, ref_c in zip(mids, truth):
        if ref_c is None:
            continue
        b = est_at(m)
        dec = b["chord"] if b else None
        scr = screen_at(m)
        c["n"] += 1
        c["root"] += dec is not None and dec[0] == ref_c.root
        c["screen_root"] += scr is not None and scr[0] == ref_c.root
        if ref_c.triad:
            c["tn"] += 1
            ok = dec is not None and (dec[0], dec[1]) == ref_c.triad
            c["triad"] += ok
            c["screen_triad"] += scr is not None and (scr[0], scr[1]) == ref_c.triad
            if ok:
                c["sn"] += 1
                c["seventh"] += dec[2] == ref_c.seventh
    res["chords"] = {k: c[k] / c[d] if c[d] else None for k, d in
                     (("root", "n"), ("screen_root", "n"), ("triad", "tn"), ("screen_triad", "tn"), ("seventh", "sn"))}
    res["chord_beats"] = c["n"]
    # Lines per change, over the time the reference has chords
    if ref.chords:
        changes = sum(1 for (s0, e0, a), (s1, e1, b) in zip(ref.chords, ref.chords[1:])
                      if abs(e0 - s1) < 0.01 and (a.root, a.kind, a.seventh) != (b.root, b.kind, b.seventh))
        covered = [(s, e) for s, e, _ in ref.chords]
        lines = sum(1 for t, _, new in out["screen"] if new and any(s <= t < e + 0.5 for s, e in covered))
        res["lines_per_change"] = lines / max(changes, 1)
    else:
        res["lines_per_change"] = None

    # Key
    kr = key_reference(ref)
    res["key_ref"] = kr
    if kr:
        tonic, minor, parent = kr
        shown = [b for b in out["beats"] if b["key"] is not None]
        res["key"] = float(np.mean([b["key"] == (tonic, minor) for b in shown])) if shown else 0.0
        res["key_relative"] = float(np.mean([(b["key"][0] + (3 if b["key"][1] else 0)) % 12 == parent
                                             for b in shown])) if shown else 0.0
        res["tonic"] = float(np.mean([b["tonic"] == tonic for b in shown])) if shown else 0.0
        res["key_final"] = shown[-1]["key"] == (tonic, minor) if shown else False
        res["key_first_s"] = shown[0]["t"] - first if shown else None
    res["key_changes"] = out["key_changes"]
    res["tonality"] = out["tonality"]
    res["scale"] = out["scale"]
    return res


def run_song(args):
    song, systems, feed, chords = args
    ref = reference.load(song, chords=chords)
    notes = [n for n in ref.notes if FEEDS[feed](n.family)]
    if not notes:
        return song, None
    end = max(n.offset for n in notes)
    coverage = sum(e - s for s, e, _ in ref.chords) / (ref.beats[-1] - ref.beats[0])
    bass_only = all(n.family == "bass" for n in notes)
    results = {"source": ref.chord_source, "meter": ref.meter_source, "bpm": float(np.median(ref.bpm)),
               "chords_scored": coverage >= MIN_COVERAGE and not bass_only and (ref.chord_fit is None or ref.chord_fit >= MIN_WEB_FIT),
               "coverage": coverage, "bass_only": bass_only}
    for system in systems:
        t0 = time.time()
        if system == "live":
            out = run_live(notes, end)
        elif system == "study":
            out = run_study(notes, end)
        else:
            out = run_study(notes, end, grid=(ref.beats, ref.beat_in_bar, ref.beats_per_bar))
        r = score(ref, out)
        r["seconds"] = time.time() - t0
        results[system] = r
    return song, results


def fmt(x, pct=True):
    if x is None:
        return "  -  "
    return f"{100 * x:4.0f}%" if pct else f"{x:5.2f}"


def ratio_text(t):
    bpm, ratio, named = t
    if bpm is None:
        return "none"
    if named == 1:
        return f"{bpm:.0f} ok"
    if named:
        return f"{bpm:.0f} ×{named:.3g}"
    return f"{bpm:.0f} ({ratio:.2f})"


def key_text(k):
    if k is None:
        return "-"
    tonic, minor = k[:2]
    return NAMES[tonic] + ("m" if minor else "")


def record(label, results, systems, feed, chords):
    """The scores into the results store (hearsight/results.py), per song and system."""
    rows = []
    for song, res in results.items():
        if res is None:
            continue
        for system in systems:
            r = res[system]
            kw = dict(options=f"{system}, feed {feed}", reference=f"midi, {chords} chords", tool="midi_analysis")
            add = lambda area, metric, v, n=None: rows.append(store.row("reference-midi", song, "logic", area, metric, v, n, **kw))
            add("tempo", "tempo_right", r["tempo"][2] == 1)
            add("tempo", "tempo_metrical", r["tempo"][2] is not None)
            add("beats", "beat_f", r["beat_f"])
            add("beats", "amlt", r["amlt"])
            add("beats", "downbeat_f", r["down_f"])
            add("beats", "bar_ok", r["bar_ok"])
            if res["chords_scored"]:
                for k in ("root", "triad", "screen_root", "seventh"):
                    add("chords", k, r["chords"][k], r["chord_beats"])
                add("display", "lines_per_change", r["lines_per_change"])
                add("chords", "loop_right", r["loop"][0] if r["loop"] else None)
            if r.get("key_ref"):
                for k in ("key", "key_relative", "tonic", "key_final"):
                    add("key", k, r[k])
                add("key", "key_changes", r["key_changes"])
    store.record(label, rows)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("songs", nargs="*")
    ap.add_argument("--systems", nargs="+", default=["live", "study", "grid"])
    ap.add_argument("--feed", default="novoice", choices=list(FEEDS))
    ap.add_argument("--chords", default="sheet", choices=["sheet", "web"],
                    help="reference chords: the sheets' chord names, or the sheet source.txt aligned on the beats")
    ap.add_argument("--json", type=Path)
    ap.add_argument("--jobs", type=int, default=6)
    ap.add_argument("--record", metavar="LABEL", help="also save the scores in the results store under this run label")
    args = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    every = songs.need()   # without the private songs: one line, and out
    names = args.songs or [d.name for d in every if (d / "reference.mid").exists()]
    with ProcessPoolExecutor(args.jobs) as pool:
        results = dict(pool.map(run_song, [(s, args.systems, args.feed, args.chords) for s in names]))
    print(f"feed: {args.feed}, chords: {args.chords}")
    head = (f"{'song':<24}{'sys':<6}{'tempo':>11}{'beatF':>6}{'AMLt':>6}{'downF':>6}{'bar':>6}{'loop':>6}{'×n':>5}"
            f"{'root':>6}{'triad':>6}{'scrR':>6}{'7th':>6}{'l/chg':>6}{'key':>6}{'tonic':>6}  key shown / ref")
    print(head)
    for song, res in results.items():
        if res is None:
            continue
        for system in args.systems:
            r = res[system]
            ch = r["chords"]
            loop = r["loop"] or (None, None)
            flag = "" if res["chords_scored"] or not r["chord_beats"] else " (bass only)" if res["bass_only"] else f" (chords {res['coverage']:.0%})"
            print(f"{song[:23]:<24}{system:<6}{ratio_text(r['tempo']):>11}{fmt(r['beat_f'])}{fmt(r['amlt'])}"
                  f"{fmt(r['down_f'])}{fmt(r['bar_ok'])}{fmt(loop[0])}{fmt(loop[1])}"
                  f"{fmt(ch['root'])}{fmt(ch['triad'])}{fmt(ch['screen_root'] if system == 'live' else None)}"
                  f"{fmt(ch['seventh'])}{fmt(r['lines_per_change'], False)}{fmt(r.get('key'))}{fmt(r.get('tonic'))}"
                  f"  {r['tonality'] or '-'} / {key_text(r['key_ref'])}{flag}")
    # Means over the songs with each score
    print()
    for system in args.systems:
        rows = [res[system] for res in results.values() if res]
        mean = lambda f: np.mean([v for v in map(f, rows) if v is not None]) if any(f(r) is not None for r in rows) else None
        tempo_ok = np.mean([r["tempo"][2] == 1 for r in rows])
        tempo_metrical = np.mean([r["tempo"][2] is not None for r in rows])
        print(f"{system:<6} songs {len(rows)}: tempo right {tempo_ok:.0%} (a metrical multiple {tempo_metrical:.0%}), "
              f"beat F {mean(lambda r: r['beat_f']):.0%}, AMLt {mean(lambda r: r['amlt']):.0%}, "
              f"downbeat F {mean(lambda r: r['down_f']):.0%}, bar ok {mean(lambda r: r['bar_ok']):.0%}")
        crow = [res[system] for res in results.values() if res and res["chords_scored"]]
        if crow:
            m = lambda k: np.mean([r["chords"][k] for r in crow if r["chords"][k] is not None])
            lp = [r["loop"][0] for r in crow if r["loop"]]
            print(f"       {len(crow)} songs with chords: root {m('root'):.0%}, triad {m('triad'):.0%}, "
                  f"screen root {m('screen_root'):.0%}, 7th {m('seventh'):.0%}, "
                  f"lines/change {np.mean([r['lines_per_change'] for r in crow]):.2f}, loop right {np.mean(lp) if lp else 0:.0%}")
        krow = [r for r in rows if r.get("key_ref")]
        if krow:
            print(f"       {len(krow)} songs with a key: key right {np.mean([r['key'] for r in krow]):.0%} of beats, "
                  f"relative/mode same notes {np.mean([r['key_relative'] for r in krow]):.0%}, tonic {np.mean([r['tonic'] for r in krow]):.0%}, "
                  f"final {np.mean([r['key_final'] for r in krow]):.0%}, key changes {np.mean([r['key_changes'] for r in krow]):.1f}/song")
    if args.record:
        record(args.record, results, args.systems, args.feed, args.chords)
    if args.json:
        args.json.parent.mkdir(parents=True, exist_ok=True)
        args.json.write_text(json.dumps({"feed": args.feed, "results": results}, default=str, indent=1))


if __name__ == "__main__":
    main()
