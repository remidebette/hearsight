"""Lay a song's chord chart on its sheet's bars, section by section, and check it against the sheet's notes.

The community source (hearsight/chordfile.py: sections with chords in beats) says what each section
plays, not where the song plays it; the sheet (reference.mid) has the bars and, in a Guitar Pro tab,
section markers ("Verse 1", "Chorus 2"; the one-letter rehearsal marks are left out). Where the tab has
none, the parts heard on the recording can be given instead: the placed source's "form", [[seconds, part,
[loops allowed]]], each part starting at the bar line nearest its time and filled with its own loops only
(no chord before the first); "loops" adds loops written out by hand, {name: [[chord, beats]]} (a chord
sheet's line at the rhythm the tab plays it). Each marked section (the whole song when there is neither) is filled with whole passes of the community sections'
loops, and of the chord sheet's sections at the community's usual chord length or 4 or 8 beats a chord
(it gives no lengths: this is for a section the community lacks), the passes that fit the sheet's notes best: a Viterbi over
the beats, SWITCH to start another loop than the one just played, X_COST a beat on no chord where
nothing fits. A section may also enter a loop part-way (at ENTRY), for a marker a bar off where the
community's section starts. Then each chord takes the community's name on the same root and triad, or the
chord sheet's colour where the sheet's notes prefer it by COLOUR (a 7add6 the notes play as a 7#5) and
play its tones (the community's colours are kept even where the tab leaves them out: heard, they were right): a tab's
voicing can be wrong (one wrote a minor third where the record, heard, and both sources have a major
chord), so the notes only choose among names a source gives. Last the hand edits kept in the placed
source (`edits`: [[bar, beat in bar, beats, name or "X", why(, "guess")]]), for what a listen heard or no
source has; a name "loop <loop>" (as the check prints it) lays that loop's passes from its first chord
there instead, before the names are chosen, where a listen heard the loop start again; "guess" marks a chord named from the sheet's notes alone, played by --listen but not
scored until heard. The result is chords.json's "placed" source, validated: false until heard; score_eval.py
reads it before any other chord reference.

A chord's fit on a beat: the share of the sheet's note time (voice left out) on the chord's tones,
+0.1 when the lowest note is its root. The check printed: each section's mean fit and loops, and the
stretches where the placed chord holds under half the notes or another named chord fits much better
(DOUBT), in the sheet's bars and on the recording.
Limits: a loop is laid in beats, so a short bar the source doesn't write shifts it, and a section
neither source has is filled with what fits least badly: the doubtful stretches show it, and an X edit takes it out.

--listen writes <private>/out/listen/<song>_chords.mp3 to judge by ear: the recording on the left, the placed
chords on the right (an electric piano on the chord, a bass on its root), each struck once where it starts
and held to the next: where a loop writes a change half a beat into a beat, it is played there, though
the chart, a chord a beat, can't hold it.

Usage:
  uv run scripts/place_chords.py my_song              place, write chords.json's "placed" source, print the check
  uv run scripts/place_chords.py my_song --listen     and the mp3
"""

import argparse
import json
import sys
from pathlib import Path

import mido
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
from hearsight import chordfile, paths, reference, songs  # noqa: E402

SWITCH = 0.3        # cost of starting another loop than the one just played
ENTRY = 3.0         # cost of a section entering a loop part-way (SWITCH let riff-heavy sections hop between loops)
X_COST = 0.55       # a beat on no chord: taken where no loop's chord holds 45% of the notes
COLOUR = 0.05       # the chord sheet's colour on the same root replaces the community's when it fits this much better
DOUBT = 0.25        # another named chord fitting this much better marks a beat doubtful (and a fit under 0.5)
BASS_BONUS = 0.1
NAMES = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]
TRIADS = {"maj": (0, 4, 7), "min": (0, 3, 7), "dim": (0, 3, 6), "aug": (0, 4, 8), "sus": (0, 5, 7), "5": (0, 7)}
SEVENTHS = {"7": 10, "maj7": 11, "m7♭5": 10, "dim7": 9, "6": 9}


def tones(name):
    """A chord name -> (root, intervals above it): triad, seventh, and the colours the name writes."""
    c = reference.parse_name(name)
    q = name[1 + (len(name) > 1 and name[1] in "#b"):].split("/")[0]
    out = set(TRIADS.get(c.kind, (0, 4, 7)))
    if c.seventh in SEVENTHS:
        out.add(SEVENTHS[c.seventh])
    if "#5" in q:
        out = (out - {7}) | {8}
    out |= {8} if "b13" in q else {9} if "13" in q or "add6" in q else set()
    out |= {3} if "#9" in q else {1} if "b9" in q else {2} if "9" in q else set()
    out |= {6} if "#11" in q else {5} if "11" in q else set()
    return c.root, tuple(sorted(out))


def transpose(name, by):
    """A chord name by semitones (a capo's), its slash bass with it."""
    if not by or name == "X":
        return name
    head, _, bass = name.partition("/")
    k = 1 + (len(head) > 1 and head[1] in "#b")
    out = NAMES[(reference.parse_name(head).root + by) % 12] + head[k:]
    return out + ("/" + NAMES[(reference.parse_name(bass).root + by) % 12] if bass else "")


class Beats:
    """The sheet's notes per beat: pitch-class time and the lowest note."""

    def __init__(self, ref):
        b = np.asarray(ref.beats)
        self.n = len(b) - 1
        self.prof, self.bass = np.zeros((self.n, 12)), np.full(self.n, -1)
        notes = [x for x in ref.notes if x.family != "voice" and not x.between]
        for i in range(self.n):
            low = None
            for x in notes:
                if x.onset < b[i + 1] and x.offset > b[i]:
                    self.prof[i, x.pitch % 12] += min(x.offset, b[i + 1]) - max(x.onset, b[i])
                    low = x.pitch if low is None else min(low, x.pitch)
            self.bass[i] = -1 if low is None else low % 12

    def fit(self, i, name):
        if name == "X" or self.prof[i].sum() == 0:
            return None
        root, iv = tones(name)
        f = self.prof[i][[(root + k) % 12 for k in iv]].sum() / self.prof[i].sum()
        return float(f) + (BASS_BONUS if self.bass[i] == root else 0.0)

    def heard(self, i, j, name):
        """Does the sheet play each tone the name adds to its triad (5% of beats i..j's note time)? A richer
        name never fits worse, so a colour is only taken where it sounds."""
        root, iv = tones(name)
        p = self.prof[i:j].sum(axis=0)
        triad = TRIADS.get(reference.parse_name(name).kind, (0, 4, 7))
        return all(p[(root + k) % 12] >= 0.05 * p.sum() for k in iv if k not in triad)

    def notes(self, i):
        p = self.prof[i]
        return " ".join(NAMES[j] for j in np.argsort(-p) if p[j] > 0.05 * p.sum())


def markers(song, ref):
    """[(beat index, name)] of the sheet's section markers; [(0, "song")] when it has none."""
    mid = mido.MidiFile(songs.folder(song) / "reference.mid")
    out = []
    for track in mid.tracks:
        tick = 0
        for e in track:
            tick += e.time
            if e.type == "marker" and len(e.text.strip()) > 1:
                out.append((int(np.searchsorted(ref.beats, ref.tick_to_s(tick) - 1e-3)), e.text.strip()))
    return sorted(set(out)) or [(0, "song")]


def merged(chords):
    """Pieces of one chord in a row (a rhythm written out) as one chord."""
    out = []
    for c in chords:
        if out and out[-1]["name"] == c["name"]:
            out[-1] = {**out[-1], "beats": out[-1]["beats"] + c["beats"]}
        else:
            out.append(c)
    return out


def shape(chords):
    """[(start, end, name)] in beats from the loop's start, N as X: where its chords are struck, half beats
    included, and a chord written in pieces (Bb for a bar, then Bb again for a beat and a half) struck at each."""
    ends = np.cumsum([c["beats"] for c in chords])
    return [(float(e - c["beats"]), float(e), "X" if c["name"] == "N" else c["name"]) for c, e in zip(chords, ends)]


SHAPES = {}     # loop -> shape(), filled by loops(): the listening file plays a loop's changes where it writes them


def per_beat(chords):
    """[{"name", "beats"}] -> a chord per beat: the one holding most of it (pieces of one chord in a row count
    as one). A beat split evenly goes to the chord sounding at its start, so a chord pushed half a beat early
    (3.5 + 4.5 beats) counts from the next beat; split evenly with a passing chord under a beat (a bass walking
    D C A under Dm, named Dm7/C for a beat and Dm/A for half) it is X, as is N: neither can be placed on the beats."""
    chords = merged(chords)
    ends = np.cumsum([c["beats"] for c in chords])
    starts = ends - [c["beats"] for c in chords]
    out = []
    for j in range(int(round(ends[-1]))):
        on = [k for k in range(len(chords)) if starts[k] < j + 1 - 1e-6 and ends[k] > j + 1e-6]
        held = {k: min(ends[k], j + 1) - max(starts[k], j) for k in on}
        most = max(on, key=held.get)
        if held[most] > 0.5 + 1e-6:
            k = most
        else:
            k = None if any(chords[i]["beats"] < 1 for i in on) else on[0]
        out.append("X" if k is None or chords[k]["name"] == "N" else chords[k]["name"])
    return out


def heard_form(song, ref, form):
    """The placed source's "form", the parts heard on the recording [[seconds, part, [loops allowed]]] ->
    [(beat index, part, loops allowed)], each at the bar line nearest its time; before the first part, no chord.
    In the sheet's order: a recording that plays the sheet's bars in another order puts its parts there."""
    times = recording_times(song, ref)
    down = np.flatnonzero(ref.beat_in_bar == 0)
    at = np.nan_to_num(times[down], nan=1e9)
    return [(0, "before", [])] + sorted((int(down[np.argmin(np.abs(at - sec))]), part, allowed) for sec, part, allowed in form)


def loops(folder):
    """{name: chord per beat} of the community sections and of the chord sheet's, and the chord names each
    source uses. A chord sheet gives no lengths: each of its sections is offered at the community's usual
    chord length and at 4 and 8 beats a chord, and the notes choose."""
    data = chordfile.load(folder)
    com = chordfile.source(data, "community")
    sheet = chordfile.source(data, "sheet")
    out, named = {}, set()
    lengths = []
    for s in com["sections"] if com else []:
        if s["chords"]:
            out[s["name"]], SHAPES[s["name"]] = per_beat(s["chords"]), shape(s["chords"])
            lengths += [c["beats"] for c in s["chords"]]
            named |= {c["name"] for c in s["chords"] if c["name"] != "N"}
    placed = chordfile.source(data, "placed") or {}
    for name, chords in placed.get("loops", {}).items():    # written out by hand: a source's chords at the tab's rhythm
        written = [{"name": n, "beats": b} for n, b in chords]
        out[name], SHAPES[name] = per_beat(written), shape(written)
        named |= {n for n, _ in chords if n != "N"}
    each = max(2, int(round(np.median(lengths)))) if lengths else 4
    capo = sheet.get("capo", 0) if sheet else 0
    sheet_names = set()
    for s in sheet["sections"] if sheet else []:
        names = [transpose(c["name"], capo) for c in s["chords"] if reference.parse_name(c["name"])]
        for k in sorted({each, 4, 8}) if names else []:
            out[f"sheet {s['name']} ({k})"] = [n for n in names for _ in range(k)]
            SHAPES[f"sheet {s['name']} ({k})"] = shape([{"name": n, "beats": k} for n in names])
        sheet_names |= set(names)
    return out, named, sheet_names


def viterbi(beats, lo, hi, loops_):
    """The loop passes that fit beats lo..hi best -> [(loop, position)] a beat."""
    states = [(name, p) for name, ch in loops_.items() for p in range(len(ch))] + [("X", 0)]
    at = {s: k for k, s in enumerate(states)}
    chord = ["X" if name == "X" else loops_[name][p] for name, p in states]
    ends = [at[(name, len(ch) - 1)] for name, ch in loops_.items()] + [at[("X", 0)]]
    starts = [at[(name, 0)] for name in loops_] + [at[("X", 0)]]

    def cost(i):
        fits = {c: beats.fit(i, c) for c in set(chord) - {"X"}}
        return np.array([X_COST if c == "X" else 0.5 if fits[c] is None else 1 - min(fits[c], 1.0) for c in chord])

    D = np.full((hi - lo, len(states)), np.inf)
    back = np.zeros((hi - lo, len(states)), int)
    D[0] = cost(lo) + ENTRY       # a section may enter a loop part-way: a marker a bar off the loop's start
    D[0, starts] = cost(lo)[starts]
    for t in range(1, hi - lo):
        c = cost(lo + t)
        for k, (name, p) in enumerate(states):
            options = []
            if name == "X":
                options.append((D[t - 1, k], k))
            elif p > 0:
                options.append((D[t - 1, k - 1], k - 1))
            if p == 0:      # a new pass, after the end of any loop or after no chord
                options += [(D[t - 1, j] + (0 if states[j][0] == name else SWITCH), j) for j in ends]
            best = min(options)
            D[t, k], back[t, k] = best[0] + c[k], best[1]
    k = int(np.argmin(D[-1]))
    path = [k]
    for t in range(hi - lo - 1, 0, -1):
        k = back[t, k]
        path.append(k)
    return [states[k] for k in reversed(path)]


def place(song):
    """-> (ref, Beats, [chord name per beat], [(loop, position) per beat], [section per beat], edits)."""
    folder = songs.folder(song)
    ref = reference.load(song)
    beats = Beats(ref)
    loops_, com_names, sheet_names = loops(folder)
    old = chordfile.source(chordfile.load(folder), "placed")
    marks = heard_form(song, ref, old["form"]) if old and old.get("form") else [(b, sec, None) for b, sec in markers(song, ref)]
    names, states, sections = [], [], []
    for (lo, sec, allowed), (hi, _, _) in zip(marks, marks[1:] + [(beats.n, "", None)]):
        if hi <= lo:
            continue
        mine = loops_ if allowed is None else {k: v for k, v in loops_.items() if any(k == a or k.startswith(a + " (") for a in allowed)}
        for name, p in viterbi(beats, lo, hi, mine):
            names.append("X" if name == "X" else loops_[name][p])
            states.append((name, p))
            sections.append(sec)
    edits = old.get("edits", []) if old else []
    starts = np.flatnonzero(ref.beat_in_bar == 0)
    for bar, at, length, name, *_ in edits:     # a loop heard starting again there: its passes from its first chord
        if name.startswith("loop "):
            b0, loop = starts[bar - 1] + at, loops_[name[5:]]
            for k in range(b0, min(b0 + length, len(names))):
                names[k], states[k] = loop[(k - b0) % len(loop)], (name[5:], (k - b0) % len(loop))
    # chord by chord, the community's name on the same root and triad (the chord sheet's loops are
    # only there for where it lacks a section), the chord sheet's colour where the notes prefer it
    same = lambda a, b: (reference.parse_name(a).root, reference.parse_name(a).kind) == (reference.parse_name(b).root, reference.parse_name(b).kind)
    i = 0
    while i < len(names):
        j = i + 1
        while j < len(names) and names[j] == names[i] and states[j][0] == states[i][0] and states[j][1] > 0:
            j += 1
        if names[i] != "X":
            mean = lambda n: np.mean([beats.fit(k, n) or 0 for k in range(i, j)])
            best = lambda cands: max(((mean(n), -len(tones(n)[1]), -len(n), n) for n in cands), default=None)   # a tie: the plainer name
            com = (mean(names[i]), 0, 0, names[i]) if names[i] in com_names else best(n for n in com_names if same(n, names[i]))
            sheet = best(n for n in sheet_names if same(n, names[i]) and beats.heard(i, j, n))
            if com and not (sheet and sheet[0] >= com[0] + COLOUR):
                names[i:j] = [com[3]] * (j - i)
            elif sheet and sheet[0] >= mean(names[i]) + COLOUR:
                names[i:j] = [sheet[3]] * (j - i)
        i = j
    guessed, edited = [False] * len(names), set()
    for bar, at, length, name, *rest in edits:     # rest: why, and "guess" for a chord named from the sheet's notes
        if name.startswith("loop "):
            continue
        b0 = starts[bar - 1] + at
        names[b0:b0 + length] = [name] * len(names[b0:b0 + length])
        guessed[b0:b0 + length] = ["guess" in rest[1:]] * len(guessed[b0:b0 + length])
        edited |= set(range(b0, min(b0 + length, len(names))))
    return ref, beats, names, guessed, states, sections, edits, pieces(names, states, edited)


def pieces(names, states, edited):
    """Per beat, the chords to play in it [(fraction of the beat, name, struck)]: the loop's own changes, half
    beats included, under the names the beats were given (struck: a piece the loop starts there, played again
    even if it is the same chord); a beat edited by hand, or on no loop, plays its name (struck: None, on a change)."""
    def own(i):     # [(from, to, name, starts here)] within the beat
        loop, p = states[i]
        return [(max(s, p) - p, min(e, p + 1) - p, n, s >= p - 1e-6) for s, e, n in SHAPES.get(loop, [])
                if s < p + 1 - 1e-6 and e > p + 1e-6]
    most = lambda ps: max(ps, key=lambda x: x[1] - x[0])
    rename = {}
    for i, name in enumerate(names):
        if i not in edited and name != "X" and own(i):
            rename.setdefault(most(own(i))[2], name)
    out = []
    for i, name in enumerate(names):
        ps = own(i) if i not in edited else []
        if not ps:
            out.append([(0.0, name, None)])
            continue
        top = most(ps) if name != "X" else None
        out.append([(a, name if (a, b, n, s) == top else n if n == "X" else rename.get(n, n), s) for a, b, n, s in ps])
    return out


def spans(ref, names, guessed=None):
    """Runs of the same chord -> [(bar, at, beats, name, guessed)] on the sheet's bars."""
    guessed = guessed or [False] * len(names)
    bar = np.cumsum(ref.beat_in_bar == 0)[:len(names)]
    out, i = [], 0
    while i < len(names):
        j = i
        while j < len(names) and (names[j], guessed[j]) == (names[i], guessed[i]):
            j += 1
        out.append((int(bar[i]), int(ref.beat_in_bar[i]), j - i, names[i], guessed[i]))
        i = j
    return out


def scored(ref, chords):
    """The chord a placed source scores on each beat: a guess reads X. Chords past the sheet's end (a chart placed
    on a longer sheet) are not counted."""
    starts = np.flatnonzero(ref.beat_in_bar == 0)
    out = ["X"] * len(ref.beats)
    for c in chords:
        if c["bar"] > len(starts):
            continue
        b0 = starts[c["bar"] - 1] + c["at"]
        out[b0:b0 + c["beats"]] = ["X" if c.get("guess") else c["name"]] * len(out[b0:b0 + c["beats"]])
    return out


def write(song, ref, names, guessed, edits):
    """chords.json's placed source; a listen recorded on it (validated, heard) stays while the chords it
    scores are the same (guesses aside: they wait for their own listen)."""
    folder = songs.folder(song)
    data = chordfile.load(folder)
    old = chordfile.source(data, "placed") or {}
    chords = [{"bar": b, "at": a, "beats": n, "name": name, **({"guess": True} if g else {})}
              for b, a, n, name, g in spans(ref, names, guessed)]
    same = scored(ref, old.get("chords", [])) == scored(ref, chords)
    data["sources"] = [s for s in data.get("sources", []) if s["id"] != "placed"] + [{
        "id": "placed", "validated": same and old.get("validated", False),
        "note": "the community and chord sheet sources laid on reference.mid's bars by scripts/place_chords.py",
        **({"heard": old["heard"]} if same and "heard" in old else {}),
        **{k: old[k] for k in ("form", "form_note", "loops", "loops_note") if k in old},
        "edits": edits, "chords": chords}]
    (folder / chordfile.FILE).write_text(json.dumps(data, indent=1, ensure_ascii=False), encoding="utf-8")


def recording_times(song, ref):
    """Each of the sheet's beats on the recording (nan where the placed score doesn't hold it), or None."""
    import score_eval
    try:
        return score_eval.placed_score(song, ref)[0]
    except (FileNotFoundError, ValueError, KeyError):
        return None


def check(song, ref, beats, names, states, sections, times):
    _, com_names, sheet_names = loops(songs.folder(song))
    every = com_names | sheet_names
    bar = np.cumsum(ref.beat_in_bar == 0)
    where = lambda i: f"{bar[i]}.{ref.beat_in_bar[i] + 1}"
    when = lambda i: "" if times is None or np.isnan(times[i]) else f"{times[i]:.1f} s"
    cuts = [0] + [i for i in range(1, len(sections)) if sections[i] != sections[i - 1]] + [len(sections)]
    for a, b in zip(cuts, cuts[1:]):
        sec, idx = sections[a], list(range(a, b))
        fits = [f for i in idx if (f := beats.fit(i, names[i])) is not None]
        passes = []
        for i in idx:   # the loop passes, "X" runs counted once
            if i == idx[0] or states[i][1] == 0 and not (states[i][0] == "X" == states[i - 1][0]):
                passes.append([states[i][0], 0])
            passes[-1][1] += 1
        print(f"bars {bar[idx[0]]:3d}-{bar[idx[-1]]:3d}  {when(idx[0]):>8}  {sec:<16} fit {np.mean(fits) if fits else float('nan'):.2f}  "
              + ", ".join(f"{name} ({n} beats)" for name, n in passes))
    print("\nDoubtful (placed chord, its fit, the best named chord, its fit, the sheet's notes, lowest first):")
    for i in range(len(names)):
        f = beats.fit(i, names[i])
        if f is None:
            continue
        alt = max((beats.fit(i, n) or 0, n) for n in every)
        if f < 0.5 or alt[0] - f > DOUBT:
            low = NAMES[beats.bass[i]] if beats.bass[i] >= 0 else "-"
            print(f"  bar {where(i):>6} {when(i):>8}  {sections[i]:<14} {names[i]:<8} {f:.2f}   {alt[1]:<8} {alt[0]:.2f}   bass {low:<2} {beats.notes(i)}")


def listen(song, ref, names, times, parts=None):
    """<private>/out/listen/<song>_chords.mp3: the recording left, the placed chords right. parts: pieces() per beat, so a
    loop's change half a beat into a beat is played there; each chord is struck once and held to the next."""
    import render_band
    import timed_score
    out = paths.OUT / "listen"
    out.mkdir(parents=True, exist_ok=True)
    mid = mido.MidiFile(ticks_per_beat=480)
    track = mido.MidiTrack([mido.MetaMessage("set_tempo", tempo=500000, time=0),     # 960 ticks a second
                            mido.Message("program_change", channel=0, program=4), mido.Message("program_change", channel=1, program=32)])
    parts = parts or [[(0.0, n, None)] for n in names]
    changes, gap = [], np.nanmedian(np.diff(times))
    for i in range(min(len(parts), len(times) - 1)):
        if np.isnan(times[i]):
            continue
        length = times[i + 1] - times[i] if not np.isnan(times[i + 1]) else gap
        changes += [(times[i] + f * length, n, s) for f, n, s in parts[i]]
        if np.isnan(times[i + 1]):      # the next beat isn't on the recording: the chord stops with this one
            changes.append((times[i] + length, "X", None))
    played = [c for k, c in enumerate(changes) if k == 0 or c[1] != changes[k - 1][1] or c[2]]
    events = []
    for (t0, name, _), (t1, _, _) in zip(played, played[1:] + [(played[-1][0] + gap, "X", None)]):
        if name == "X":
            continue
        root, iv = tones(name)
        pitches = [(1, 36 + root)] + [(0, 55 + (root + k - 7) % 12) for k in iv]    # the chord between G3 and F#4
        events += [(int(t0 * 960), 1, mido.Message("note_on", channel=c, note=p, velocity=70 if c == 0 else 85)) for c, p in pitches]
        events += [(int(t1 * 960) - 20, 0, mido.Message("note_off", channel=c, note=p, velocity=0)) for c, p in pitches]
    last = 0
    for t, _, m in sorted(events, key=lambda e: (e[0], e[1])):
        track.append(m.copy(time=t - last))
        last = t
    mid.tracks.append(track)
    path, wav = out / f"{song}_chords.mid", out / f"{song}_chords.wav"
    mid.save(path)
    render_band.fluidsynth(path, wav)
    path.unlink()
    return timed_score.left_right(songs.folder(song) / "capture.wav", wav, out / f"{song}_chords.mp3")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("song")
    ap.add_argument("--listen", action="store_true", help="<private>/out/listen/<song>_chords.mp3 to judge by ear")
    args = ap.parse_args()
    ref, beats, names, guessed, states, sections, edits, parts = place(args.song)
    write(args.song, ref, names, guessed, edits)
    times = recording_times(args.song, ref)
    check(args.song, ref, beats, names, states, sections, times)
    if args.listen:
        print(listen(args.song, ref, names, times, parts))
