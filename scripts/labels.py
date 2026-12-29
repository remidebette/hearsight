"""Each song's labels: the answers its key, scale, tempo and meter are scored against.

<private>/songs/<song>/labels.json (local, like the rest of the song's folder):
  {"tonic": "G", "scale": "harmonic minor", "tempo": 104, "meter": 4,
   "sources": {"key": "key.txt", "scale": "reference MIDI's notes", "tempo": "reference MIDI"},
   "checked": false}
  scale    a name from hearsight/scales.py SCALES: "minor" (natural), "harmonic minor",
           "melodic minor", "minor + leading tone" (both 7ths heard), "Dorian", "major",
           "Mixolydian"...
  tempo    the pulse you'd tap (bpm): a song felt in half time has the half tempo here
  sure     false while the key itself is in doubt (two candidate homes on the same notes, sources
           that disagree): scored apart, as "labels unsure"
  also     the other readings good ears can hold on a settled song, [{"tonic": "C", "scale": "minor"}]:
           the label stays the main answer, the song is scored apart as "labels ambiguous", and
           key_any accepts these too. Written from the ear, before reading what a mode answers
  key_changes  a song that keeps moving key, by ear, in seconds on its recording:
           [{"at": 0, "tonic": "C♯", "scale": "minor"}, {"at": 24, "tonic": "B", "scale": "major"}].
           The tonic and scale above stay the song's home key; the song is scored against the key
           in force, as "labels by time". A short detour (a bridge, a solo) stays out: one key is
           fair there
  validated  the points checked by ear so far, ["key", "scale", "tempo", "meter"]
  checked  true once you've checked the labels by ear: `suggest` then leaves them alone

suggest   fills labels.json from the references: the key from key.txt, else the test sheet's Key
          column when it is sure of it (<private>/notes/sheet_key_check.json), else the community
          analysis (chords.json, the key of the most bars of its sections: a song's intro may
          be in another key); the scale's variant from the reference MIDI's notes
          (drums left out, weighted by length): in minor, the raised 7th against the natural one
          and the raised 6th against the natural one (harmonic: raised 7th, natural 6th; melodic:
          both raised; both 7ths used: "minor + leading tone"; raised 6th only: Dorian); in major,
          the ♭7 (Mixolydian) and ♯4 (Lydian). Tempo and meter from the MIDI's tempo map and time
          signatures (the beat unit: a dotted quarter in 12/8), else the community analysis.
show      prints every song's labels.
set       changes one song's labels and marks them checked:
          labels.py set my_song --tonic G --scale "harmonic minor" --tempo 104
also      gives the song its other readings (none: takes them away), leaving the labels as they are:
          labels.py also my_song "C minor"
changes   gives the song its key timeline (none: takes it away), leaving the labels as they are:
          labels.py changes my_song "0:00 C♯ minor" "0:24 B major"
review    takes the labels from the review tab, saved as JSON ({"values": rows}, <private>/notes/label_review.json):
          a point you validated wins; any other point follows the community analysis (the key and
          scale holding most of the beats, the tempo and meter of the most beats), then the tab's
          proposal; a point none of them gives stays as it is.
          A tempo that is twice or half the one held stays: the same pulse, counted differently,
          for you to tap
forms     prints each minor song's form, the reference key_eval.py scores form_* against. A scale label
          can't judge the form: a community "minor" doesn't mean natural. So the form comes from the
          reference MIDI's notes on the labelled tonic (drums left out, by the time held): natural when
          neither the raised 6th nor the raised 7th is used, harmonic when only the 7th is, melodic when
          both are, undecided otherwise (both 7ths in use, a raised 6th alone...). The limits are
          scale_variant's, fixed before anything was scored. Harmonic or melodic validated by ear wins
          over the notes, and the line says so when they disagree. A plain "minor" validated by ear
          speaks of the key, not its form: notes that say otherwise leave the song undecided, for you
          to settle

Usage:
  uv run scripts/labels.py suggest [my_song ...] [--force]
  uv run scripts/labels.py show
  uv run scripts/labels.py forms
  uv run scripts/labels.py set my_song [--tonic G] [--scale "harmonic minor"] [--tempo 104] [--meter 4]
  uv run scripts/labels.py also my_song ["C minor" ...]
  uv run scripts/labels.py changes my_song ["0:00 C♯ minor" ...]
  uv run scripts/labels.py review <private>/notes/label_review.json [--write]
"""

import argparse
import json
import sys
from collections import Counter
from pathlib import Path

import mido
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from hearsight import chordfile, paths, reached, reference, songs  # noqa: E402
from hearsight.pitch import note  # noqa: E402
from hearsight.scales import MINOR_FAMILY, SCALES  # noqa: E402

NAMES =["C", "C♯", "D", "E♭", "E", "F", "F♯", "G", "A♭", "A", "B♭", "B"]
PCS = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}
MINOR = {"minor", "aeolian", "dorian", "phrygian", "locrian", "harmonic minor", "melodic minor"}
COMMUNITY_SCALES = {"harmonicminor": "harmonic minor", "melodicminor": "melodic minor", "phrygiandominant": "Phrygian dominant"}
POINTS = ("key", "scale", "tempo", "meter")
NOT_RAISED, RAISED = 0.15, 0.6  # a raised 6th or 7th's share of the time held by both: below, not used; above, the song's


def pc(name):
    return note(name)


def local(name):
    f = paths.NOTES / name
    return json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}


# Keys from the test sheet's Key column for songs with no other key reference (local files);
# KEY_CHECK: that column as written, "?" where it is unsure
SHEET_KEYS = {k: tuple(v) for k, v in local("sheet_keys.json").items()}
KEY_CHECK = local("sheet_key_check.json")


def path(song):
    return songs.folder(song) / "labels.json"


def load(song):
    p = path(song)
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else None


def reference_key(folder):
    """(tonic name, mode word, source) from key.txt or the community analysis, or None."""
    words = (folder / "key.txt").read_text(encoding="utf-8").split("#")[0].split(None, 1) if (folder / "key.txt").exists() else []
    if len(words) == 2 and words[0][0].upper() in PCS:
        return words[0], words[1].strip().lower(), "key.txt"
    sheet = KEY_CHECK.get(folder.name, "")
    if sheet and "?" not in sheet:
        tonic, mode = sheet.split(None, 1)
        return tonic, mode.lower(), "test sheet"
    bars = Counter()
    for tonic, scale, chords in chordfile.keys(folder):
        bars[(tonic, scale.lower())] += chords or 1
    if bars:
        return (*bars.most_common(1)[0][0], "community analysis")
    return None


def midi_profile(midi):
    """Pitch-class weights (note lengths, drums left out; a bent note counts where it rests, not at all between two
    pitches: hearsight/reached.py), tempo (bpm) and meter of a MIDI file."""
    m = mido.MidiFile(midi)
    wheels = reached.wheels(reference.in_ticks(m))
    w = np.zeros(12)
    tempo, sigs, last = None, Counter(), None   # time signatures weighted by how long they last
    for tr in m.tracks:
        t, on = 0, {}
        for msg in tr:
            t += msg.time
            if msg.type == "set_tempo" and tempo is None:
                tempo = 60e6 / msg.tempo
            elif msg.type == "time_signature":
                if last:
                    sigs[last[1]] += t - last[0]
                last = (t, msg.numerator if msg.denominator == 4 else msg.numerator * 4 // msg.denominator)
            elif msg.type in ("note_on", "note_off") and msg.channel != 9:
                if msg.type == "note_on" and msg.velocity > 0:
                    on[msg.note] = t
                elif msg.note in on:
                    t0 = on.pop(msg.note)
                    p = reached.reached(msg.note, wheels.get(msg.channel, []), t0, t)
                    if p is not None:
                        w[p % 12] += t - t0
    if last:
        sigs[last[1]] += max(1, m.ticks_per_beat * 4)
    return w, tempo, (sigs.most_common(1)[0][0] if sigs else None)


def time_held(midi):
    """Seconds each pitch class is held in a MIDI file, tempo map included, drums left out; bent notes as in
    midi_profile."""
    held, on, t, played = np.zeros(12), {}, 0.0, []
    for m in mido.MidiFile(midi):
        t += m.time
        played.append((t, m))
    wheels = reached.wheels(played)
    for t, m in played:
        if m.type in ("note_on", "note_off") and m.channel != 9:
            if m.type == "note_on" and m.velocity:
                on.setdefault((m.channel, m.note), t)
            elif (m.channel, m.note) in on:
                t0 = on.pop((m.channel, m.note))
                p = reached.reached(m.note, wheels.get(m.channel, []), t0, t)
                if p is not None:
                    held[p % 12] += t - t0
    return held


def scale_variant(w, tonic, minor):
    """The scale's name from the note weights on a known tonic and third (see the docstring)."""
    share = lambda hi, lo: w[(tonic + hi) % 12] / max(w[(tonic + hi) % 12] + w[(tonic + lo) % 12], 1e-9)
    if minor:
        r7, r6 = share(11, 10), share(9, 8)
        if r7 > RAISED:
            return "melodic minor" if r6 > RAISED else "harmonic minor"
        if r7 > NOT_RAISED:
            return "minor + leading tone"
        return "Dorian" if r6 > RAISED else "minor"
    if share(10, 11) > RAISED:
        return "Mixolydian"
    if share(6, 5) > RAISED:
        return "Lydian"
    return "major"


def minor_form(song):
    """A song in a minor key: {"form": "natural", "harmonic", "melodic" or None (undecided), "why": ...,
    "r6", "r7": the raised note's share of the time held by both 6ths, both 7ths in its reference MIDI,
    "ear": the form you validated or None}; None for a song in no minor key (see the docstring)."""
    lab = load(song) or {}
    if not lab.get("tonic") or lab.get("scale") not in MINOR_FAMILY:
        return None
    t = pc(lab["tonic"])
    r6 = r7 = None
    notes = None
    midi = songs.folder(song) / "reference.mid"
    if midi.exists():
        w = time_held(midi)
        share = lambda hi, lo: float(w[(t + hi) % 12] / max(w[(t + hi) % 12] + w[(t + lo) % 12], 1e-9))
        r6, r7 = share(9, 8), share(11, 10)
        notes = ("natural" if r7 <= NOT_RAISED else "harmonic" if r7 > RAISED else None) if r6 <= NOT_RAISED else \
            "melodic" if r6 > RAISED and r7 > RAISED else None
    ear = {"natural minor": "natural", "harmonic minor": "harmonic", "melodic minor": "melodic"}.get(lab["scale"]) if "scale" in lab.get("validated", []) else None
    plain = lab["scale"] == "minor" and "scale" in lab.get("validated", [])  # said of the key, not of its form
    if ear:
        form, why = ear, "by ear" + ("" if notes == ear else f", notes say {notes or 'undecided'}")
    elif not midi.exists():
        return None
    elif plain and notes not in ("natural", None):
        form, why = None, f"minor by ear, notes say {notes}"
    else:
        form, why = notes, "notes" if notes else "notes undecided"
    return {"form": form, "why": why, "r6": r6, "r7": r7, "ear": ear}


def suggest(song, force=False):
    folder = songs.folder(song)
    old = load(song) or {}
    if (old.get("checked") or old.get("validated")) and not force:
        return old
    lab = {"tonic": None, "scale": None, "tempo": None, "meter": None, "sources": {}, "sure": "?" not in KEY_CHECK.get(song, "?"), "checked": False}
    key = reference_key(folder)
    midi = folder / "reference.mid"
    w, tempo, meter = midi_profile(midi) if midi.exists() else (None, None, None)
    if midi.exists():
        ref = reference.load(song)   # the beat the score counts (12/8: a dotted quarter)
        tempo = tempo and float(np.median(ref.bpm))
    if key:
        tonic, mode, src = key
        lab["tonic"] = NAMES[pc(tonic)]
        lab["sources"]["key"] = src
        minor = mode in MINOR or mode.endswith("minor")
        named = {"dorian": "Dorian", "phrygian": "Phrygian", "lydian": "Lydian", "mixolydian": "Mixolydian",
                 "locrian": "Locrian", "harmonic minor": "harmonic minor", "melodic minor": "melodic minor"}
        if mode in named:
            lab["scale"], lab["sources"]["scale"] = named[mode], src
        elif w is not None and w.sum():
            lab["scale"], lab["sources"]["scale"] = scale_variant(w, pc(tonic), minor), "reference MIDI's notes"
        else:
            lab["scale"], lab["sources"]["scale"] = ("minor" if minor else "major"), src
    if tempo:
        lab["tempo"], lab["sources"]["tempo"] = round(tempo, 1), "reference MIDI"
        al = folder / "aligned.align.json"
        a = json.loads(al.read_text()) if al.exists() else None
        if isinstance(a, dict) and "map" in a and not a.get("unreliable") and not a.get("identity"):
            mx, ax = np.array(a["map"][0]), np.array(a["map"][1])
            stretch = float(np.median(np.diff(ax) / np.maximum(np.diff(mx), 1e-9))) if len(mx) > 1 else 1.0
            if 0.5 < stretch < 2:   # the record's tempo: the sheet's, through its placement
                lab["tempo"], lab["sources"]["tempo"] = round(tempo / stretch, 1), "reference MIDI placed on the recording"
    if meter:
        lab["meter"], lab["sources"]["meter"] = meter, "reference MIDI"
    secs = chordfile.sections(folder)
    if secs and lab["tempo"] is None and secs[0].get("bpm"):
        lab["tempo"], lab["sources"]["tempo"] = secs[0]["bpm"], "community analysis"
    if secs and lab["meter"] is None and secs[0].get("beats_per_bar"):
        lab["meter"], lab["sources"]["meter"] = secs[0]["beats_per_bar"], "community analysis"
    sheet = SHEET_KEYS.get(song)
    if lab["tonic"] is None and sheet:   # our own analysis, written in the test sheet: to check
        lab["tonic"], lab["scale"] = sheet
        lab["sources"]["key"] = lab["sources"]["scale"] = "test sheet (from the analysis)"
    if not any(lab[k] for k in ("tonic", "tempo")):
        return None
    for k in ("also", "key_changes"):
        if old.get(k):
            lab[k] = old[k]
    path(song).write_text(json.dumps(lab, ensure_ascii=False, indent=1), encoding="utf-8")
    return lab


def read_point(point, value):
    """A value of the review tab as labels.json holds it, None when it isn't one yet ("to tap")."""
    v = value.strip().lstrip("'")
    if not v:
        return None
    if point == "key":
        return NAMES[pc(v)] if len(v) <= 2 and v[0].upper() in PCS and v[1:] in ("", "#", "b", "♯", "♭") else None
    if point == "scale":
        return next((s for s in SCALES if s.lower() == v.lower()), None)
    if point == "tempo":
        try:
            return float(v.replace(",", "."))
        except ValueError:
            return None
    n, _, unit = v.partition("/")
    if not n.isdigit() or not unit:
        return None
    return int(n) // 3 if unit == "8" and int(n) % 3 == 0 else int(n)   # 12/8: four dotted-quarter beats


def community(song):
    """{point: the value of the most beats in the community sections}, {} when there are none."""
    tally = {p: Counter() for p in POINTS}
    for s in chordfile.sections(songs.folder(song)):
        keys = sorted(s.get("keys", []), key=lambda k: k.get("beat", 1))
        for c in s["chords"]:
            k = next((k for k in reversed(keys) if k.get("beat", 1) <= c["beat"]), keys[0] if keys else None)
            if k:
                tally["key"][NAMES[pc(k["tonic"])]] += c["beats"]
                name = next((n for n in SCALES if n.lower() == k["scale"].lower()), None)
                tally["scale"][name or COMMUNITY_SCALES.get(k["scale"].lower())] += c["beats"]
            tally["tempo"][s.get("bpm")] += c["beats"]
            per_bar = s.get("beats_per_bar")
            tally["meter"][per_bar // 3 if per_bar == 12 else per_bar] += c["beats"]
    # a key or scale must hold most of the beats: a tab can be a short loop written out at length
    return {p: t.most_common(1)[0][0] for p, t in tally.items()
            if t and t.most_common(1)[0][0] and (p in ("tempo", "meter") or t.most_common(1)[0][1] > sum(t.values()) / 2)}


def review(file, write):
    """Validated points from the review tab, the community analysis elsewhere (see the docstring)."""
    rows = json.loads(Path(file).read_text(encoding="utf-8"))["values"]
    col = {name: i for i, name in enumerate(rows[0])}
    cell = lambda r, name: r[col[name]] if col[name] < len(r) else ""
    told, proposed = {}, {}
    for r in rows[1:]:
        if cell(r, "Point") in POINTS:
            proposed[(cell(r, "Song"), cell(r, "Point"))] = read_point(cell(r, "Point"), cell(r, "Proposed") or " ")
        if cell(r, "Point") in POINTS and cell(r, "Validated") == "TRUE":
            v = read_point(cell(r, "Point"), cell(r, "Proposed"))
            if v is None:
                print(f"{cell(r, 'Song')} {cell(r, 'Point')}: ticked, but {cell(r, 'Proposed')!r} isn't a value: skipped")
            else:
                told.setdefault(cell(r, "Song"), {})[cell(r, "Point")] = v
        if cell(r, "Point") == "key" and cell(r, "Ambiguous") == "TRUE" and cell(r, "Also accepted"):
            told.setdefault(cell(r, "Song"), {})["also"] = cell(r, "Also accepted")
    field = {"key": "tonic", "scale": "scale", "tempo": "tempo", "meter": "meter"}
    for song in [d.name for d in songs.need()]:
        lab = load(song) or {"tonic": None, "scale": None, "tempo": None, "meter": None, "sources": {}, "sure": False, "checked": False}
        new, moved = json.loads(json.dumps(lab)), []
        mine, theirs = told.get(song, {}), community(song)
        new.pop("validated", None)
        if any(p in mine for p in POINTS):
            new["validated"] = [p for p in POINTS if p in mine]
        for p in POINTS:
            f, v = field[p], mine.get(p)
            src = "validated by ear"
            if v is None and p in theirs:
                v, src = theirs[p], "community analysis"
                held = lab.get(f)
                if p == "tempo" and held and any(abs(v * m / held - 1) < 0.06 for m in (2, 0.5)):
                    continue
            elif v is None and proposed.get((song, p)) is not None:
                v, src = proposed[(song, p)], "review proposal"
            if v is not None:
                if v != lab.get(f):
                    moved.append(f"{p} {lab.get(f)} -> {v}")
                new[f] = v
                new.setdefault("sources", {})[p] = src
        if "also" in mine:
            tonic, scale = mine["also"].split(None, 1)
            new["also"] = [{"tonic": NAMES[pc(tonic)], "scale": read_point("scale", scale)}]
        new["checked"] = lab.get("checked") or all(p in mine for p in POINTS)
        if new != lab:
            print(f"{song:<26} {'; '.join(moved) or 'sources only'}")
            if write:
                path(song).write_text(json.dumps(new, ensure_ascii=False, indent=1), encoding="utf-8")


def text(lab):
    if not lab:
        return "-"
    key = f"{lab['tonic']} {lab['scale']}" if lab.get("tonic") else "key ?"
    state = "checked" if lab.get("checked") else "to check" if lab.get("sure") else "key unsure"
    if lab.get("also"):
        state = "ambiguous, also " + ", ".join(f"{a['tonic']} {a['scale']}" for a in lab["also"])
    if lab.get("key_changes"):
        state = f"{len(lab['key_changes'])} keys by time"
    return (f"{key:<26} {lab.get('tempo') or '?':>6} bpm  {lab.get('meter') or '?'}/4  "
            f"{state}  ({', '.join(f'{k}: {v}' for k, v in lab.get('sources', {}).items())})")


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("suggest")
    p.add_argument("songs", nargs="*")
    p.add_argument("--force", action="store_true", help="also redo labels marked checked")
    sub.add_parser("show")
    p = sub.add_parser("set")
    p.add_argument("song")
    p.add_argument("--tonic")
    p.add_argument("--scale", choices=sorted(SCALES))
    p.add_argument("--tempo", type=float)
    p.add_argument("--meter", type=int)
    p = sub.add_parser("also")
    p.add_argument("song")
    p.add_argument("readings", nargs="*", help='"C minor"')
    p = sub.add_parser("changes")
    p.add_argument("song")
    p.add_argument("changes", nargs="*", help='"0:24 B major"')
    p = sub.add_parser("review")
    p.add_argument("file")
    p.add_argument("--write", action="store_true", help="save the labels (without it: only show the changes)")
    sub.add_parser("forms")
    args = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    every = [d.name for d in songs.need()]   # without the private songs: one line, and out
    if args.cmd == "suggest":
        for song in args.songs or every:
            print(f"{song:<24} {text(suggest(song, args.force))}")
    elif args.cmd == "show":
        for song in every:
            print(f"{song:<24} {text(load(song))}")
    elif args.cmd == "forms":
        forms = [(song, minor_form(song)) for song in every if minor_form(song)]
        print(f"{'song':<26}{'label':<26}{'raised 6th':>11}{'raised 7th':>11}  form")
        for song, f in sorted(forms, key=lambda x: (x[1]["form"] or "~", x[0])):
            raised = "".join(f"{v:>11.0%}" if v is not None else f"{'-':>11}" for v in (f["r6"], f["r7"]))
            print(f"{song:<26}{load(song)['scale']:<26}{raised}  {f['form'] or 'undecided'} ({f['why']})")
        print(", ".join(f"{sum(f['form'] == n for _, f in forms)} {n or 'undecided'}" for n in ("natural", "harmonic", "melodic", None)))
    elif args.cmd == "review":
        review(args.file, args.write)
    elif args.cmd == "also":
        lab = load(args.song)
        lab.pop("also", None)
        also = [dict(zip(("tonic", "scale"), r.split(None, 1))) for r in args.readings]
        for a in also:
            if a["scale"] not in SCALES:
                ap.error(f"unknown scale: {a['scale']}")
            a["tonic"] = NAMES[pc(a["tonic"])]
        if also:
            lab["also"] = also
        path(args.song).write_text(json.dumps(lab, ensure_ascii=False, indent=1), encoding="utf-8")
        print(f"{args.song:<24} {text(lab)}")
    elif args.cmd == "changes":
        lab = load(args.song)
        lab.pop("key_changes", None)
        changes = []
        for c in args.changes:
            at, tonic, scale = c.split(None, 2)
            if scale not in SCALES:
                ap.error(f"unknown scale: {scale}")
            m, s = at.split(":")
            changes.append({"at": int(m) * 60 + float(s), "tonic": NAMES[pc(tonic)], "scale": scale})
        if changes:
            lab["key_changes"] = sorted(changes, key=lambda c: c["at"])
        path(args.song).write_text(json.dumps(lab, ensure_ascii=False, indent=1), encoding="utf-8")
        print(f"{args.song:<24} {text(lab)}")
    else:
        lab = load(args.song) or {"sources": {}}
        for k in ("tonic", "scale", "tempo", "meter"):
            v = getattr(args, k)
            if v is not None:
                lab[k] = NAMES[pc(v)] if k == "tonic" else v
                lab.setdefault("sources", {})[k] = "set by hand"
        lab["checked"] = True
        path(args.song).write_text(json.dumps(lab, ensure_ascii=False, indent=1), encoding="utf-8")
        print(f"{args.song:<24} {text(lab)}")


if __name__ == "__main__":
    main()
