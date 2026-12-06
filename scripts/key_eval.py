"""Score the key, scale and tempo both modes show against the song's labels, on a real recording
or (--rendered) on its reference MIDI rendered to audio (scripts/score_eval.py --rendered).

Reference (first found): the song's labels.json (scripts/labels.py: tonic, exact scale, tempo, meter;
checked by ear or suggested from the references), else key.txt ("G minor", set by hand), else the
community theory analysis's first section (chords.json: tonic and scale). A key you validated counts
as "labels", one that only follows the community analysis as "labels community" (crowd-made: a
default until checked). Labels whose key is in doubt are recorded apart as "labels unsure": a mode
isn't wrong for naming one of two defensible homes. A settled song with other readings good ears can hold (labels.json "also") is recorded apart
as "labels ambiguous", whether checked or not. A song that keeps moving key (labels.json "key_changes")
is scored against the key in force and recorded apart as "labels by time"; the seconds in its timeline
are the recording's, so rendered audio keeps its home key. On rendered audio the tempo is the MIDI's
own. Shown keys:
  keys   the Analyzer as live, on the notes the capture logged (capture.json), with the tempo found
         and with the tempo given (the label: the tempo a user would set)
  band   band mode's dump (models/band/live.py --dump, "key_log"; shared with chart_eval.py and
         section_eval.py in <private>/out/chart_eval/band_live/, made here if missing), and its dump with
         --tempo when scripts/score_eval.py made one (--band-given makes those that are missing)
Scored from 15 s into the recording and from 15 s after each key change (a key is set after ~8-16 s),
as shares of the time:
  key_right   same tonic and same third (minor or major family: Dorian counts as minor,
              Mixolydian as major)
  key_any     key_right accepting the song's other readings too - on "labels ambiguous" only, next
              to the strict key_right
  same_notes  the scale shown has the reference's notes (its relative or another mode of them:
              C Dorian for G minor); judged on the 7-note parent scale (a minor's raised 6th or 7th
              aside)
  key_final   the key shown at the end is right (1 or 0)
  scale_right the scale chosen is the labelled one, note for note (natural, harmonic and melodic
              minor told apart; "minor + leading tone" is both 7ths) - with labels.json only
  key_lag_s   how long the new key takes to be shown after a change (median; a change it never
              follows counts its whole length) - with key_changes only
  tempo_right the tempo shown is the labelled one (within 8%); tempo_double / tempo_half: twice or
              half of it - with a labelled tempo only
The form of a minor key is scored on what the score's notes say, not on the scale label (a community
"minor" doesn't mean natural, and plain "minor" must be free to mean "not sure"): the song's form comes
from scripts/labels.py forms, reference "minor form". A form is claimed by the scale names in CLAIMS; any
other name claims nothing, so plain "minor" and "minor + leading tone" are neither right nor wrong.
Within a key: only the time the right tonic and a minor scale are shown counts, 10 s of it at least
(key_right judges the rest), and a song with key_changes is left out.
  form_precision  of the time a form is claimed (5 s at least), the share it is the song's
  form_coverage   the share of the time the song's form is claimed
  form_wrong      the share of the time another form is claimed: defined with no claim at all, so a
                  change that claims less can't leave the test (form_precision has no value there)
  form_overclaim  the share of the time a form is claimed on a song whose notes leave it undecided
Precision and coverage are read together: claiming nothing has no wrong claim and no coverage, and
always claiming "natural" has the coverage and precision of how many songs are natural.
Melodic minor has no test song yet: no song raises both notes.
Every score reads the scale each mode chose, by its name (KeyTracker.choice; band mode's key_log name), and its
notes (scales.pcs), not the notes a page shows for it: a minor key may be shown as its natural minor's seven
with the leading tone or raised 6th labelled apart, and the choice under it is what is measured.

Usage:
  uv run scripts/key_eval.py [my_song ...] [--rendered] [--band-given] [--record LABEL]
      (no song: every capture with a reference key, or every rendered song)
"""

import argparse
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import numpy as np  # noqa: E402

from hearsight import chordfile, paths, reference as score, results as store, scales, songs  # noqa: E402
from hearsight.pitch import note  # noqa: E402
from hearsight.scales import SCALES  # noqa: E402
from hearsight.analysis import Analyzer  # noqa: E402
from hearsight.live_piano import NoteEvent  # noqa: E402
from labels import minor_form  # noqa: E402

MINOR = {"minor", "aeolian", "dorian", "phrygian", "locrian", "harmonic minor", "melodic minor"}
MAJOR_SCALE = (0, 2, 4, 5, 7, 9, 11)
MODE_STEP = {"major": 0, "ionian": 0, "dorian": 2, "phrygian": 4, "lydian": 5, "mixolydian": 7, "minor": 9,
             "aeolian": 9, "locrian": 11}
CLAIMS = {"natural minor": "natural", "harmonic minor": "harmonic", "melodic minor": "melodic"}  # the scale names that claim a form
RENDERED = paths.OUT / "reference_render"
START = 15.0
MIN_IN_KEY, MIN_CLAIMED = 10.0, 5.0  # seconds, for a form score to mean something


def pc(name):
    return note(name)


def reference(song, rendered=False):
    """(tonic, minor?, parent major pc or None, source, exact scale pcs or None, tempo or None,
    other readings [(tonic, minor?)], key timeline [(from, tonic, minor?, parent, exact)] or []) or None."""
    folder = songs.folder(song)
    lab = folder / "labels.json"
    if lab.exists():
        lab = json.loads(lab.read_text(encoding="utf-8"))
        if lab.get("tonic") and lab.get("scale") in SCALES:
            t = pc(lab["tonic"])
            exact = frozenset(scales.pcs(t, lab["scale"]))
            src = ("labels ambiguous" if lab.get("also") else
                   "labels" if lab.get("checked") or "key" in lab.get("validated", []) else
                   "labels community" if lab.get("sources", {}).get("key") == "community analysis" else
                   "labels" if lab.get("sure") else "labels unsure")
            others =[(pc(a["tonic"]), family(pc(a["tonic"]), frozenset(scales.pcs(pc(a["tonic"]), a["scale"])))) for a in lab.get("also", [])]
            changes = []
            for c in ([] if rendered else lab.get("key_changes", [])):
                k, p = pc(c["tonic"]), frozenset(scales.pcs(pc(c["tonic"]), c["scale"]))
                changes.append((c["at"], k, family(k, p), shown_parent(k, p), p))
                src = "labels by time"
            return t, family(t, exact), shown_parent(t, exact), src, exact, lab.get("tempo"), others, changes
    if (folder / "key.txt").exists():
        tonic, scale = folder.joinpath("key.txt").read_text(encoding="utf-8").split("#")[0].split(None, 1)
        src = "key.txt"
    elif chordfile.keys(folder):
        tonic, scale, _ = chordfile.keys(folder)[0]
        src = "community analysis"
    else:
        return None
    t, scale = pc(tonic), scale.strip().lower()
    parent = (t - MODE_STEP[scale]) % 12 if scale in MODE_STEP else None
    return t, scale in MINOR, parent, src, None, None, [], []


def family(tonic, pcs):
    """Minor (True) if the scale has the minor third over its tonic and not the major one."""
    return (tonic + 3) % 12 in pcs and (tonic + 4) % 12 not in pcs


def parent_of(pcs):
    """The major scale with exactly these 7 notes (its tonic), or None (harmonic minor and others)."""
    s = set(pcs)
    for p in range(12):
        if s == {(p + i) % 12 for i in MAJOR_SCALE}:
            return p
    return None


def shown_parent(tonic, pcs):
    """The 7-note parent of a shown scale; a minor with raised 6th or 7th (harmonic, melodic) has its
    relative major's notes, a major scale with one altered note its own."""
    p = parent_of(pcs)
    if p is not None:
        return p
    return (tonic + 3) % 12 if family(tonic, pcs) else tonic


def score_form(timeline, end, ref, form):
    """timeline: [(time, tonic, pitch classes, scale name)]; form: the song's or None (undecided).
    -> {metric: share} on the time the right tonic and a minor scale are shown, {} with too little."""
    claimed, in_key = {}, 0.0
    for (t, tonic, pcs, name), nxt in zip(timeline, timeline[1:] + [(end,)]):
        held = nxt[0] - max(t, START)
        if held > 0 and tonic == ref[0] and family(tonic, pcs):
            in_key += held
            if name in CLAIMS:
                claimed[CLAIMS[name]] = claimed.get(CLAIMS[name], 0.0) + held
    if in_key < MIN_IN_KEY:
        return {}
    every = sum(claimed.values())
    if form is None:
        return {"form_overclaim": every / in_key}
    out = {"form_coverage": claimed.get(form, 0.0) / in_key, "form_wrong": (every - claimed.get(form, 0.0)) / in_key}
    if every >= MIN_CLAIMED:
        out["form_precision"] = claimed.get(form, 0.0) / every
    return out


def score_key(timeline, end, ref):
    """timeline: [(time, tonic, pitch classes, ...)] from each change. -> {metric: share}."""
    tonic_r, minor_r, parent_r, _, exact_r, _, others, changes = ref
    timeline = [x[:3] for x in timeline]
    keys = changes or [(0.0, tonic_r, minor_r, parent_r, exact_r)]
    spans = []   # (seconds, shown tonic, shown pitch classes, key in force)
    for key, nxt_key in zip(keys, keys[1:] + [(end,)]):
        for (t, tonic, pcs), nxt in zip(timeline, timeline[1:] + [(end, None, None)]):
            a, b = max(t, key[0] + START), min(nxt[0], nxt_key[0])
            if b > a:
                spans.append((b - a, tonic, pcs, key))
    total = sum(s[0] for s in spans)
    if not total:
        return None
    shows = lambda t, p, k: t == k[1] and family(t, p) == k[2]
    right = sum(d for d, t, p, k in spans if shows(t, p, k)) / total
    same = sum(d for d, t, p, k in spans if k[3] is not None and shown_parent(t, p) == k[3]) / total
    last, final = timeline[-1], keys[-1]
    out = {"key_right": right, "same_notes": same if final[3] is not None else None, "key_final": float(shows(last[1], last[2], final))}
    if others:
        out["key_any"] = sum(d for d, t, p, k in spans if (t, family(t, p)) in [k[1:3], *others]) / total
    if final[4] is not None:
        out["scale_right"] = sum(d for d, t, p, k in spans if t == k[1] and frozenset(p) == k[4]) / total
    if len(changes) > 1:
        lags = []
        for key, nxt_key in zip(changes[1:], changes[2:] + [(end,)]):
            found = [t for t, tonic, p in timeline if key[0] <= t < nxt_key[0] and shows(tonic, p, key)]
            held = any(t <= key[0] and shows(tonic, p, key) for (t, tonic, p), nxt in zip(timeline, timeline[1:] + [(end,)]) if nxt[0] > key[0])
            lags.append(0.0 if held else (found[0] if found else nxt_key[0]) - key[0])
        out["key_lag_s"] = float(np.median(lags))
    return out


def tempo_shares(bpms, label):
    """Shares of the time (after START) the shown tempo is the labelled one, twice or half of it."""
    r = np.array([b / label for t, b in bpms if t >= START and b])
    if not len(r):
        return {}
    return {"tempo_right": float(np.mean(np.abs(r - 1) < 0.08)), "tempo_double": float(np.mean(np.abs(r / 2 - 1) < 0.08)),
            "tempo_half": float(np.mean(np.abs(r * 2 - 1) < 0.08))}


def keys_timeline(events, given=None):
    batches = {}
    for e in events:
        batches.setdefault(round(e["emitted_at"], 2), []).append(
            NoteEvent(e["kind"], int(e["pitch"]), e["velocity"], e["time"], e["emitted_at"]))
    a, out, bpms, now = Analyzer(provisional=True), [], [], 0.0
    a.beats.fixed = given
    for now in sorted(batches):
        a.update(batches[now], now)
        if a.beats.period:
            bpms.append((now, 60 / a.beats.period))
        if a.key.key is not None:
            tonic, name = a.key.choice
            shown = (int(tonic), tuple(sorted(int(p) for p in scales.pcs(tonic, name))), name)
            if not out or out[-1][1:] != shown:
                out.append((now,) + shown)
    return out, now, bpms


def band_timeline(dump):
    d = json.loads(dump.read_text())
    e = np.array([b[0] for b in d["beats"]])
    bpms = [(e[i + 8], 60 / np.median(np.diff(e[i:i + 9]))) for i in range(len(e) - 8)]
    if "key_log" not in d:
        return None, None, bpms
    end = d["beats"][-1][0] if d["beats"] else 0.0
    # the choice's own notes, from its name (a dump's logged notes may be those shown: see the docstring)
    return [(t, tonic, tuple(sorted(int(x) for x in scales.pcs(tonic, name))) if name in SCALES else tuple(p), name)
            for t, tonic, name, p in d["key_log"]], end, bpms


def band_run(song, wav, dump, bpm=None):
    """Band mode's dump, made when missing (or, in the battery, made from other code or audio; the tempo given may
    be score_eval.py's, which reads it otherwise: any options do)."""
    options = ["--tempo", f"{bpm:.2f}"] if bpm else []
    if not store.keep(dump, "band", [wav], None if bpm else [*options, *store.band_args()], reuse=True):
        dump.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(store.band_live(wav, dump, *options), cwd=ROOT, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        store.stamp(dump, "band", [wav], [*options, *store.band_args()])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("songs", nargs="*")
    ap.add_argument("--rendered", action="store_true", help="on the rendered references (<private>/out/reference_render/)")
    ap.add_argument("--band-given", action="store_true", help="run band mode with the tempo given where that run is missing")
    ap.add_argument("--record", metavar="LABEL", help="also save the scores in the results store under this run label")
    args = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    set_ = "reference-render" if args.rendered else "real"
    place = (lambda s: RENDERED / s) if args.rendered else songs.folder
    every = [d.name for d in songs.need() if (place(d.name) / "capture.json").exists() and reference(d.name)]
    rows = []
    for song in args.songs or every:
        ref = reference(song, args.rendered)
        if ref is None:
            print(f"{song}: no reference key")
            continue
        tempo = float(np.median(score.load(song).bpm)) if args.rendered and (songs.folder(song) / "reference.mid").exists() else ref[5]
        given = dict(keys=[("auto", None)] + ([("given", tempo)] if tempo else []))
        events = json.loads((place(song) / "capture.json").read_text())["events"]
        runs = [("keys", t, keys_timeline(events, 60 / bpm if bpm else None)) for t, bpm in given["keys"]]
        dump = store.band_dump(song, args.rendered)
        band_run(song, place(song) / "capture.wav", dump)
        runs.append(("band", "auto", band_timeline(dump)))
        dump = store.band_dump(song, args.rendered, given=True)
        if tempo and args.band_given:
            band_run(song, place(song) / "capture.wav", dump, tempo)
        if dump.exists():
            runs.append(("band", "given", band_timeline(dump)))
        line = f"{song:<24} ref {'minor' if ref[1] else 'major'} on {ref[0]:>2} ({ref[3]})"
        form = minor_form(song) if not ref[7] else None
        for mode, tempo_kind, (tl, end, bpms) in runs:
            r = (score_key(tl, end, ref) if tl else None) or {}
            if tl and form:
                r.update(score_form(tl, end, ref, form["form"]))
            if tempo:
                r.update(tempo_shares(bpms, tempo))
            if not r:
                line += f"   {mode}/{tempo_kind}: -"
                continue
            line += f"   {mode}/{tempo_kind}:" + "".join(f" {k} {v:.0%}" for k, v in r.items() if v is not None)
            rows += [store.row(set_, song, mode, "tempo" if k.startswith("tempo") else "key", k, v, tempo=tempo_kind,
                               reference="minor form" if k.startswith("form") else "midi" if args.rendered and k.startswith("tempo") else ref[3],
                               tool="key_eval")
                     for k, v in r.items()]
        print(line, flush=True)
    if args.record:
        store.record(args.record, rows)


if __name__ == "__main__":
    main()
