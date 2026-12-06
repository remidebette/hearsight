"""The PC's answers for the phone's copy of band mode's display (phone/android/.../Display.kt and Key.kt), and the
tables of music theory it reads (the copy holds no theory of its own): models/band/live.py run on the rendered clips
with the phone's live settings, its steps, the models' scores and the chords and key it showed, for the app's JVM
test (phone/android/app/src/test/.../DisplayTest.kt), which feeds the same steps to the Kotlin copy and compares.

The phone's settings are StreamingBand's: a step every 3 BTC frames (~0.28 s), chord frames committed 3 frames
before the newest audio and never re-labelled (live.py's command line steps 1 frame, looks 1 ahead and revises 11).
The display's options are live.py's defaults: the models' probabilities decide (Display.vote, minor_from_probs,
Meter). live.py runs on Windows (--windows): its beats and chords come from the GPU there, but the test only needs
what they were, saved in the steps and scores files.

The clips are replayed again from the same steps (models/band/replay.py's replay, in this process): to trace the
key shown after each beat (its tonality, the note names, the shown chord's numeral), which live.py's dump does not
hold; without the probabilities (--no-probs); and with harder scores (make_noisy). --more replays other steps files
(live.py --steps at any settings, each with its .probs.npz) the same way, for a broader test.

Runs in band mode's environment, from the project root:
  uv run --project models/band phone/display_ref.py [--songs rock-C jazz-iiVI] [--root PATH] [--out out/phone/display]
      [--skip-live] [--more NAME=DIR ...]
      --root: the checkout holding data/band/<song>.wav, if not this one (a worktree). This checkout's
      models/band/btc must be there (the README's setup, or a link to the other checkout's).
      --skip-live: the steps and live dumps already in --out: only the replays and the files made from them.
      --more NAME=DIR: every DIR/<song>.steps.json, to --out/NAME/ (the terminal names no song).

Writes to --out:
  <song>.steps.json    live.py --steps: per block, stream time, loudest sample, the tracker's new beats, the BTC
                       frames the step set (models/band/replay.py reads it); beside it <song>.probs.npz
  live/<song>.json     live.py --dump: the decisions shown (time, label, new line, stream time shown, provisional,
                       quality shown), bars, the key shown from each change (key_log), ...
  replay/<song>.json   the replay's dump (the terminal says whether it is live/'s), and replay/<song>.keys.json:
                       the key as shown after each beat where it changed [beat time, tonality, the note names, the
                       numeral of the chord shown]
  noprobs/<song>.json  the same, replayed with --no-probs (the earlier display), with its .keys.json
  noisy/<song>-noisy.json  the same from the same steps with harder scores (make_noisy), beside
                       <song>-noisy.steps.json and its .probs.npz
  <song>.writes.json   the models' scores as the steps wrote them, in order: "frames" [[block, frame, [8 likeliest
                       label indices], [their probabilities, float16 as stored]]] and "beats" [[block, frame, beat
                       logit, downbeat logit]]
  NAME/                for --more: <song>.steps.json, <song>.writes.json, replay/<song>.json and .keys.json
  top_labels.json      made-up probability vectors and live.top_labels of each, to check the phone's copy
  <song>.log.txt       live.py's terminal lines
and display_tables.json (to --out and to this checkout's data/phone/, pushed to the phone with the models): see
tables() and key_tables(). The app's bench compares the chords and key the phone's display shows with
live/<song>.json, pushed as <song>.display.json (phone/android/README.md).
"""

import argparse
import contextlib
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Iterable, cast

import numpy as np

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE / "models" / "band"))
sys.path.insert(0, str(HERE))
import live  # noqa: E402
import replay  # noqa: E402
from live import CHANGES, LOOP_PULL, MOTION, built_on, label_notes, parse, probs_path, top_labels  # noqa: E402

from hearsight import loop_shape, scales, theory  # noqa: E402
from hearsight.chordname import LABEL_QUALITY, LABEL_SHOWN, LABEL_TONES  # noqa: E402
from hearsight.harmony import (ACCIDENTALS, CHORDS, FLAT_MAJOR, KK_MAJOR, KK_MINOR, Key, KeyTracker,  # noqa: E402
                              chord_kind)
from hearsight.pitch import (FLAT_NAMES, SHARP_NAMES, Interval, PitchClass, ScaleName, between, is_minor,  # noqa: E402
                            triad, up)

PHONE = ["--hop-frames", "3", "--look-frames", "3", "--revise-frames", "0"]
NOTES = [PitchClass(p) for p in range(len(SHARP_NAMES))]  # the clock's notes


def tables(labels: list[str]) -> dict[str, object]:
    """What Display reads from music theory: per BTC label its root (None for no chord), number of tones (richer),
    kind (chord_kind of the chord it is built on: same_triad, the key's chords), triad (its third and fifth: vote's
    groups, minor_from_probs), notes (label_notes, also the notes the key counts for its beat), quality shown and
    quality for the numeral (live.py's degree); the distance up from each note to each (pitch.between); the motion of
    the root move by each distance up (root_motion); the loop's pull per motion after the last change's motion
    ("any": none); the key tracker's tables (key_tables)."""
    rows: list[dict[str, object]] = []
    for label in labels:
        p = parse(label)
        if p is None:
            rows.append({"label": label, "root": None, "tones": 0, "kind": None, "triad": None, "notes": [],
                         "shown": None, "quality": None})
            continue
        root, quality = p
        tones = LABEL_TONES.get(quality, CHORDS[""])
        rows.append({"label": label, "root": int(root), "tones": len(tones), "kind": chord_kind(built_on(quality)),
                     "triad": triad(tones), "notes": sorted(int(n) for n in label_notes(label)),
                     "shown": LABEL_SHOWN.get(quality, quality),
                     "quality": LABEL_QUALITY.get(quality, LABEL_SHOWN.get(quality, quality))})
    kinds = sorted({str(r["kind"]) for r in rows if r["kind"] is not None})
    qualities = sorted({str(r["quality"]) for r in rows if r["quality"] is not None})
    return {"labels": rows, "between": [[int(between(a, b)) for b in NOTES] for a in NOTES],
            "motion": [MOTION[loop_shape.MOVES[Interval(d)]] for d in range(len(loop_shape.MOVES))],
            "changes": list(CHANGES),
            "loop_pull": {("any" if last is None else last): pull for last, pull in LOOP_PULL.items()},
            "key": key_tables(kinds, qualities)}


def key_tables(kinds: list[str], qualities: list[str]) -> dict[str, object]:
    """What the phone's key tracker (Key.kt: harmony.KeyTracker's estimation) reads from music theory, each entry from
    hearsight's own code, mostly by asking a KeyTracker:
      keys      the 24 keys in the order KeyTracker._update scores them: tonic, minor, the Krumhansl-Kessler profile
                on the tonic; per chord kind and root, how many times _chord_fit counts the chord for the key (one of
                its chords, its tonic chord, its dominant); its tonic chord (the first chord's bonus); per chord kind
                and root, whether home() takes that chord as the music's home (null: never; else whether it is
                minor); the scales scales.choose weighs on that tonic and quality, in its order: the choice,
                cost(name, minor), the notes BOTH_HEARD needs heard, whether it is the key's own scale
      choices   each (tonic, scale name) that can be chosen: its notes, the choice whose notes are shown when it is
                chosen for a minor key (shown_minor: the natural minor for the minor family; KeyTracker.scale,
                key_log, the numerals), the roots whose
                major chord minor_from_probs keeps major when the scale is minor (keeps_major), and its spelling
                and tonality text for each key it can be shown with (KeyTracker._show, tonality: the spelling
                follows the key's signature): by_key, in the order of keys, an index into spellings
      parents   the major scale on each note (KeyTracker._best_parent, for the names before a key is shown): its
                notes, accidentals, and the names spelled from it (KeyTracker.names)
      names     the names before any note is heard
      numerals  per scale name, per distance of the root above the tonic, per quality: theory.numeral
      scale_score  scales.score's FLOOR, UNUSED and FULL_EVIDENCE_S"""
    order = [Key(k, m) for k in NOTES for m in (False, True)]
    names = list(scales.SCALES)
    choices = [(tonic, name) for tonic in NOTES for name in names]

    def fit(key: Key, root: PitchClass, kind: str) -> int:
        tracker = KeyTracker()
        tracker.chords = {(root, kind): 2.0}  # type: ignore[dict-item]  (two beats: _chord_fit needs 2)
        got = tracker._chord_fit(key.tonic, key.minor)
        assert got == int(got)
        return int(got)

    def tonic_chord(key: Key) -> list[object]:
        bonus = []
        for kind in kinds:
            tracker = KeyTracker()
            tracker.chords = {(key.tonic, kind): 2.0}  # type: ignore[dict-item]
            plain = tracker._chord_fit(key.tonic, key.minor)
            tracker.first_chord = (key.tonic, kind)  # type: ignore[assignment]
            if tracker._chord_fit(key.tonic, key.minor) > plain:
                bonus.append(kind)
        assert len(bonus) == 1
        return [int(key.tonic), bonus[0]]

    def home(key: Key, root: PitchClass, kind: str) -> bool | None:
        tracker = KeyTracker()
        tracker.key = key
        tracker.chords = {(root, kind): 1.0}  # type: ignore[dict-item]
        tracker.first_chord = (root, kind)  # type: ignore[assignment]
        found = tracker.home()
        return None if found is None else found[1]

    def spellings(tonic: PitchClass, name: str) -> tuple[list[int], list[dict[str, object]]]:
        found: list[dict[str, object]] = []
        by_key = []
        for key in order:
            tracker = KeyTracker()
            tracker.key = key
            tracker._show((tonic, name))
            row = {"names": list(tracker.names), "tonality": tracker.tonality()}
            if row not in found:
                found.append(row)
            by_key.append(found.index(row))
        return by_key, found

    def numerals(name: str) -> list[dict[str, str]]:
        def on(tonic: PitchClass) -> list[dict[str, str]]:
            notes = scales.pcs(tonic, name)
            return [{q: theory.numeral(up(tonic, Interval(off)), q, tonic, notes) for q in qualities}
                    for off in range(len(NOTES))]
        found = on(NOTES[0])
        assert all(on(t) == found for t in NOTES)  # it depends on the root's distance above the tonic only
        return found

    keys = []
    for key in order:
        keys.append({
            "tonic": int(key.tonic), "minor": key.minor,
            "profile": [float(x) for x in np.roll(KK_MINOR if key.minor else KK_MAJOR, key.tonic)],  # as _update
            "fit": {kind: [fit(key, r, kind) for r in NOTES] for kind in kinds},
            "tonic_chord": tonic_chord(key),
            "home": {kind: [home(key, r, kind) for r in NOTES] for kind in kinds},
            "choose": [{"choice": choices.index((key.tonic, name)), "cost": scales.cost(name, key.minor),
                        "both": [int(up(key.tonic, i)) for i in scales.BOTH_HEARD.get(name, ())],
                        "own": name == scales.own_scale(key.minor)} for name in names]})
    def keeps_major(tonic: PitchClass, notes: Iterable[PitchClass]) -> list[int]:
        """The roots whose major chord minor_from_probs keeps major with this scale shown: when it is minor, those
        major in the minor key's own scales (Display.minor_key_scales: ♭III, V, ♭VI, ♭VII)."""
        if not is_minor({between(tonic, p) for p in notes}):
            return []
        own = [set(scales.SCALES[name][0]) for name in live.Display.minor_key_scales]
        return [int(r) for r in NOTES
                if any({between(tonic, up(r, i)) for i in CHORDS[""]} <= s for s in own)]

    def shown_minor(tonic: PitchClass, name: ScaleName) -> int:
        """The choice whose notes are shown when this one is chosen for a minor key (scales.shown): the natural
        minor on its tonic for the minor family, else itself (and itself when chosen for a major key)."""
        found = choices.index((tonic, scales.MINOR if name in scales.MINOR_FAMILY else name))
        assert scales.pcs(*choices[found]) == scales.shown(tonic, name, True)[0]
        assert scales.shown(tonic, name, False)[0] == scales.pcs(tonic, name)
        return found

    rows = []
    for tonic, name in choices:
        notes = scales.pcs(tonic, name)
        by_key, found = spellings(tonic, name)
        rows.append({"tonic": int(tonic), "name": name, "notes": [int(p) for p in notes],
                     "shown_minor": shown_minor(tonic, name), "keeps_major": keeps_major(tonic, notes),
                     "by_key": by_key, "spellings": found})
    return {"keys": keys, "choices": rows,
            "parents": [{"notes": sorted(int(n) for n in scales.major_on(p)), "accidentals": ACCIDENTALS[p],
                         "names": FLAT_NAMES if p in FLAT_MAJOR else SHARP_NAMES} for p in NOTES],
            "names": KeyTracker().names,
            "numerals": {name: numerals(name) for name in names},
            "scale_score": {"floor": scales.FLOOR, "unused": scales.UNUSED, "full_evidence_s": scales.FULL_EVIDENCE_S}}


def export(steps: Path, out: Path) -> None:
    """<song>.writes.json for a steps file (its .probs.npz beside it)."""
    song = steps.name.removesuffix(".steps.json")
    with np.load(probs_path(steps)) as z:
        frames = [[int(k), int(g), [int(i) for i in top], [float(p) for p in prob.astype(np.float32)]]
                  for k, g, top, prob in zip(z["frame_block"], z["frame"], z["top_label"], z["top_prob"])]
        beats = [[int(k), int(g), float(b), float(d)]
                 for k, g, b, d in zip(z["beat_block"], z["beat_frame"], z["beat_logit"], z["down_logit"])]
    (out / f"{song}.writes.json").write_text(json.dumps({"frames": frames, "beats": beats}))


def make_noisy(steps: Path) -> Path:
    """<song>-noisy: the same steps with the models' scores made harder, so that the rules the clean rendered songs
    seldom reach are checked too. BTC's 8 likeliest labels: the last two replaced by the minor labels on the first
    one's root (those it lacks), then all flattened and shuffled (p ** 0.1-0.3 a frame, times 0.3-1 at random,
    renormalised): unsure beats, minor labels with weight (minor_from_probs), the loop's pull deciding. Noise on the
    downbeat logits (sd 8): the bars from the probabilities. The labels committed (BTC's likeliest) and the beats
    stay. (Chosen so that the test notices minor_share 0.2, the Meter's decay 0.9 and the pull on held notes.)"""
    z = replay.load_probs(steps)
    labels = json.loads(steps.read_text())["labels"]
    minors: dict[int, list[int]] = {}  # root -> its minor labels
    for k, label in enumerate(labels):
        p = parse(label)
        if p is not None and triad(LABEL_TONES.get(p[1], CHORDS[""])) == "min":
            minors.setdefault(int(p[0]), []).append(k)
    top = z["top_label"].astype(np.int64)
    for row in top:
        first = parse(labels[row[0]])
        if first is not None:
            extra = [k for k in minors[int(first[0])] if k not in row][:2]
            row[len(row) - len(extra):] = extra
    rng = np.random.default_rng(1)
    flatten = rng.uniform(0.1, 0.3, (len(top), 1))
    p = z["top_prob"].astype(np.float64) ** flatten * rng.uniform(0.3, 1.0, z["top_prob"].shape)
    z["top_label"] = top.astype(z["top_label"].dtype)
    z["top_prob"] = (p / p.sum(axis=1, keepdims=True)).astype(np.float16)
    z["down_logit"] = (z["down_logit"] + rng.normal(0, 8, len(z["down_logit"]))).astype(np.float32)
    out = steps.with_name(steps.name.removesuffix(".steps.json") + "-noisy.steps.json")
    out.write_text(steps.read_text())
    np.savez_compressed(probs_path(out), **z)
    return out


def traced_replay(steps: Path, out: Path, no_probs: bool = False) -> dict[str, object]:
    """replay.py's replay of a steps file with live.py's default options (or --no-probs), dumped to out/<song>.json,
    and the key as shown after each beat, where it changed, to out/<song>.keys.json: [beat time, tonality (None
    before a key is shown), the note names, the numeral of the chord shown ("" without)]. Returns the dump."""
    ap = argparse.ArgumentParser()
    live.display_options(ap)
    args = ap.parse_args(["--no-probs"] if no_probs else [])
    trace: list[list[object]] = []
    on_beat = live.Display.on_beat

    def traced(self: live.Display, t: float, downbeat: bool, prev_t: float | None, now: float | None = None) -> None:
        on_beat(self, t, downbeat, prev_t, now)
        row = [self.key.tonality(), list(self.names()), self.degree(self.shown) if self.shown else ""]
        if not trace or trace[-1][1:] != row:
            trace.append([t, *row])

    live.Display.on_beat = traced  # type: ignore[method-assign]
    try:
        with open(os.devnull, "w", encoding="utf-8") as quiet, contextlib.redirect_stdout(quiet):
            display = replay.replay(json.loads(steps.read_text()), args, None if no_probs else replay.load_probs(steps))
    finally:
        live.Display.on_beat = on_beat  # type: ignore[method-assign]
    song = steps.name.removesuffix(".steps.json")
    display.dump(out / f"{song}.json")
    (out / f"{song}.keys.json").write_text(json.dumps(trace, ensure_ascii=False), encoding="utf-8")
    return cast(dict[str, object], json.loads((out / f"{song}.json").read_text()))


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--songs", nargs="+", default=["rock-C", "jazz-iiVI"])
    ap.add_argument("--root", type=Path, default=HERE)
    ap.add_argument("--out", type=Path, default=HERE / "out" / "phone" / "display")
    ap.add_argument("--skip-live", action="store_true", help="reuse the steps and dumps of live.py already in --out")
    ap.add_argument("--more", nargs="*", default=[], metavar="NAME=DIR", help="other steps files to replay")
    args = ap.parse_args()
    (args.out / "live").mkdir(parents=True, exist_ok=True)
    labels: list[str] = []
    for song in args.songs:
        steps = args.out / f"{song}.steps.json"
        cmd = [sys.executable, str(HERE / "models" / "band" / "live.py"), "--windows",
               "--file", str(args.root / "data" / "band" / f"{song}.wav"), *PHONE,
               "--steps", str(steps), "--dump", str(args.out / "live" / f"{song}.json")]
        if not args.skip_live:
            print(" ".join(cmd), flush=True)
            with open(args.out / f"{song}.log.txt", "w", encoding="utf-8") as log:
                subprocess.run(cmd, stdout=log, stderr=subprocess.STDOUT, check=True)
        labels = json.loads(steps.read_text())["labels"]
        dump = json.loads((args.out / "live" / f"{song}.json").read_text())
        export(steps, args.out)
        mine = traced_replay(steps, args.out / "replay")
        diff = [k for k in dump if mine.get(k) != dump[k]]
        traced_replay(steps, args.out / "noprobs", no_probs=True)
        noisy = make_noisy(steps)
        traced_replay(noisy, args.out / "noisy")
        export(noisy, args.out)
        print(f"{song}: {len(dump['decisions'])} decisions, {len(dump['beats'])} beats, {len(dump['key_log'])} keys "
              f"shown; replayed: {'identical' if not diff else 'differs in ' + ', '.join(diff)}", flush=True)
    for more in args.more:
        name, folder = more.split("=", 1)
        out = args.out / name
        (out / "replay").mkdir(parents=True, exist_ok=True)
        files = sorted(Path(folder).glob("*.steps.json"))
        for steps in files:
            shutil.copy(steps, out / steps.name)
            export(steps, out)
            traced_replay(steps, out / "replay")
        print(f"{name}: {len(files)} songs replayed", flush=True)
    text = json.dumps(tables(labels), ensure_ascii=False)
    (args.out / "display_tables.json").write_text(text, encoding="utf-8")
    (HERE / "data" / "phone").mkdir(parents=True, exist_ok=True)
    (HERE / "data" / "phone" / "display_tables.json").write_text(text, encoding="utf-8")
    rng = np.random.default_rng(0)  # made-up BTC frames: peaked, flat, with ties, and tiny values (float16 subnormals)
    vectors = [rng.dirichlet(np.full(len(labels), a)).astype(np.float32) for a in (0.05, 0.3, 1.0, 5.0) for _ in range(25)]
    vectors += [np.full(len(labels), 1 / len(labels), np.float32), np.geomspace(1e-9, 1, len(labels)).astype(np.float32)]
    (args.out / "top_labels.json").write_text(json.dumps([
        {"p": [float(x) for x in v], "top": [int(i) for i in top_labels(v)[0]], "prob": [float(x) for x in top_labels(v)[1]]}
        for v in vectors]))


if __name__ == "__main__":
    main()
