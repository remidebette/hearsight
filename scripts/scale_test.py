"""Test the scale choice (hearsight/scales.py) offline, on note shares with known answers.

1. Synthetic songs: each scale played with typical weights (tonic, fifth and third heaviest),
   ~1% noise on the other notes, and the cases that matter most: a minor song using both 7ths,
   harmonic minor with no natural 7th, and early in a song (8 s, few notes heard).
2. Chord progressions fed to KeyTracker: the tonality shown (minor, Mixolydian, Phrygian
   dominant from the home chord...), the scale chosen and the scale shown (a minor key's as the
   natural minor's seven with its leading tone added and the form it leans towards: "A B C D E F G,
   with G♯ (leading tone, as in harmonic minor)"); then the scale shown for scales chosen by hand
   (scales.shown, spelled as KeyTracker spells it) and the form of minor its added notes lean towards
   (scales.leans).
3. The note histograms saved by scripts/chord_test.py (out/chord_test/keys.json): the scale shown
   before (7-note diatonic sets, hearsight/harmony.py at first) and now.

Usage:
  uv run scripts/scale_test.py [--keys out/chord_test/keys.json] [--record LABEL]
"""

import argparse
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from hearsight import scales  # noqa: E402
from hearsight.harmony import SHARP_NAMES  # noqa: E402

A, C, E = 9, 0, 4


def song(tonic, intervals, noise=0.12, weights=None):
    """Shares for a song using `intervals` on `tonic`: tonic 3, fifth and third 2, others 1."""
    w = np.full(12, noise)
    for i in intervals:
        w[(tonic + i) % 12] = (weights or {}).get(i, 3 if i == 0 else 2 if i in (3, 4, 7) else 1)
    return w / w.sum()


def old_choice(share, tonic, minor):
    """The previous rule: the key's own diatonic set unless another covers the notes 0.1 better."""
    sets = {p: scales.major_on(p) for p in range(12)}
    fit = {p: sum(share[pc] for pc in s) - sum(share[pc] for pc in range(12) if pc not in s) for p, s in sets.items()}
    own = tonic if not minor else (tonic + 3) % 12
    best = max(fit, key=fit.get)
    parent = best if fit[best] - fit[own] > 0.1 else own
    degree = (tonic - parent) % 12
    if degree not in scales.MAJOR_SCALE:
        return "(tonic outside)"
    return scales.DIATONIC[scales.MAJOR_SCALE.index(degree)]


def synthetic():
    cases = []
    for name in scales.SCALES:
        intervals = scales.SCALES[name][0]
        minor = 3 in intervals and 4 not in intervals
        cases.append((f"{name} on A", song(A, intervals), A, minor, 90, name))
    S = scales.SCALES
    # A minor ballad: G and G# both about 7%
    cases.append(("A minor, both 7ths", song(A, S["minor + leading tone"][0], weights={10: 1, 11: 1}), A, True, 90, "minor + leading tone"))
    # G# at model-noise level (~1% noise + 0.5%): not a leading tone
    cases.append(("A minor, rare G# (1.5%)", song(A, S["minor"][0]) * 0.995 + np.eye(12)[8] * 0.005, A, True, 90, "minor"))
    # Early on, only G# heard: harmonic minor until a G is heard (then "minor + leading tone")
    cases.append(("harmonic minor, 8 s", song(A, S["harmonic minor"][0]), A, True, 8, "harmonic minor"))
    # Early in a song: only Am and F heard (A C E F): no scale beyond the key's own yet
    cases.append(("Am F only, 8 s", song(A, (0, 3, 7, 8)), A, True, 8, "minor"))
    cases.append(("C major, 8 s, no B yet", song(C, (0, 2, 4, 5, 7, 9)), C, False, 8, "major"))
    # Pentatonic needs the left-out notes absent after enough music
    cases.append(("minor pentatonic, 20 s", song(A, S["minor pentatonic"][0]), A, True, 20, "minor"))
    ok = 0
    print(f"{'case':<34}{'expected':<28}{'now':<28}{'before'}")
    for label, share, tonic, minor, heard, want in cases:
        got = scales.choose(share, tonic, minor, heard)
        ok += got == want
        print(f"{label:<34}{want:<28}{got:<28}{old_choice(share, tonic, minor)}{'' if got == want else '   <-- NO'}")
    print(f"\nsynthetic: {ok}/{len(cases)} as expected")
    return ok / len(cases), len(cases)


def progressions():
    """Chord progressions fed beat by beat to KeyTracker (chord tones, the root doubled): the
    tonality and scale it shows at the end, tonic from the home chord included."""
    from hearsight.harmony import Chord, KeyTracker
    D, F, G = 2, 5, 7
    # name, [(root, quality)], beats per chord, loops, expected tonality, scale chosen, scale shown (scales.shown: a
    # minor key's family as the natural minor's seven, its other notes added with the form they lean towards)
    lt = ", with G♯ (leading tone, as in harmonic minor)"
    cases = [
        ("Am F C E (minor ballad)", [(A, "m"), (F, ""), (C, ""), (E, "")], 8, 6, "A minor",
         "minor + leading tone", "A B C D E F G" + lt),
        # no G heard: harmonic minor chosen, shown as A minor with G♯ added
        ("Am Dm E7 Am", [(A, "m"), (D, "m"), (E, "7"), (A, "m")], 3, 10, "A minor", "harmonic minor", "A B C D E F G" + lt),
        ("Am G F E (Andalusian)", [(A, "m"), (G, ""), (F, ""), (E, "")], 4, 8, "A minor",
         "minor + leading tone", "A B C D E F G" + lt),
        ("G F C G", [(G, ""), (F, ""), (C, ""), (G, "")], 4, 8, "G Mixolydian", "Mixolydian", "G A B C D E F"),
        ("E F E E G F E Am (flamenco)", [(E, ""), (F, ""), (E, ""), (E, ""), (G, ""), (F, ""), (E, ""), (A, "m")], 2, 8,
         "E Phrygian dominant", "Phrygian dominant", "E F G♯ A B C D, also G"),
        # the leading tone of D minor on C's letter, as harmonic minor spells it
        ("Dm A7 Dm B♭", [(D, "m"), (A, "7"), (D, "m"), (10, "")], 4, 8, "D minor", "harmonic minor",
         "D E F G A B♭ C, with C♯ (leading tone, as in harmonic minor)"),
        ("C G Am F", [(C, ""), (G, ""), (A, "m"), (F, "")], 4, 8, "C major", "major", "C D E F G A B"),
        ("Cm F", [(C, "m"), (F, "")], 4, 12, "C Dorian", "Dorian", "C D E♭ F G A B♭"),
    ]
    ok = 0
    print(f"\n{'progression':<30}{'expected':<22}{'shown':<22}{'chosen':<22}scale")
    for name, prog, beats, loops, want, chosen, text in cases:
        kt, t = KeyTracker(), 0.0
        for _ in range(loops):
            for root, quality in prog:
                chord = Chord(root, quality, root)
                profile = np.zeros(12)
                profile[list(chord.pitch_classes)] = 1
                profile[root] += 1
                for _ in range(beats):
                    kt.add_beat(profile, chord, t)
                    t += 0.5
        got = kt.tonality()
        assert kt.choice is not None  # set with the key
        right = got == want and kt.choice[1] == chosen and kt.scale_text() == text
        ok += right
        print(f"{name:<30}{want:<22}{got:<22}{kt.choice[1]:<22}{kt.scale_text()}{'' if right else f'   <-- NO ({chosen}: {text})'}")
    print(f"\nprogressions: {ok}/{len(cases)} as expected")
    return ok / len(cases), len(cases)


def shown_cases():
    """The scale shown for a scale chosen (scales.shown), on A and on C♯: the seven notes, the added ones
    and the form of minor they lean towards (scales.leans), against the answers written out here."""
    from hearsight.harmony import Key, KeyTracker
    CS = 1
    cases = [  # tonic, scale chosen, minor key, the scale shown spelled as KeyTracker spells it, the form leant to
        (A, "minor", True, "A B C D E F G", None),   # nothing added, nothing said
        (A, "minor + leading tone", True, "A B C D E F G, with G♯ (leading tone, as in harmonic minor)", "harmonic minor"),
        (A, "minor + raised 6th and 7th", True, "A B C D E F G, with F♯ G♯ (raised 6th and 7th, as in melodic minor)", "melodic minor"),
        (A, "harmonic minor", True, "A B C D E F G, with G♯ (leading tone, as in harmonic minor)", "harmonic minor"),
        (A, "melodic minor", True, "A B C D E F G, with F♯ G♯ (raised 6th and 7th, as in melodic minor)", "melodic minor"),
        # its leading tone named as harmonic minor's spelling names it: B♯ needs the next rule, which says C
        (CS, "harmonic minor", True, "C♯ D♯ E F♯ G♯ A B, with C (leading tone, as in harmonic minor)", "harmonic minor"),
        (A, "Dorian", True, "A B C D E F♯ G", None),          # a mode stays as it is
        (A, "harmonic minor", False, "A B C D E F G♯", None),  # in a major key, the scale as it is
        (A, "diminished (whole-half)", True, "A B C D E♭ F F♯ G♯", None),   # eight notes of its own, nothing added
    ]
    ok = 0
    print(f"\n{'chosen':<34}{'key':<7}{'expected':<70}shown")
    for tonic, name, minor, want, form in cases:
        kt = KeyTracker()  # no notes heard: nothing "also" heard outside
        kt.key = Key(tonic, minor)
        kt._show((tonic, name))
        got = kt.scale_text()
        right = got == want and kt.leans == form
        ok += right
        print(f"{SHARP_NAMES[tonic] + ' ' + name:<34}{'minor' if minor else 'major':<7}{want:<70}{got}"
              f"{'' if right else f'   <-- NO (leaning to {kt.leans}, expected {form})'}")
    print(f"\nshown: {ok}/{len(cases)} as expected")
    return ok / len(cases), len(cases)


def chord_test_runs(path):
    runs = json.loads(Path(path).read_text(encoding="utf-8"))
    print(f"\n{'run':<44}{'key':<9}{'before':<22}{'now'}")
    for r in runs:
        if not r["key"]:
            continue
        tonic, minor = r["key"]
        share = np.array(r["total"]) / max(sum(r["total"]), 1e-9)
        got = scales.choose(share, tonic, minor, 90)
        label = f"{r['instrument']} {r['style']} {r['name']}"
        key = SHARP_NAMES[tonic] + ("m" if minor else "")
        print(f"{label:<44}{key:<9}{old_choice(share, tonic, minor):<22}{got}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--keys", default=str(ROOT / "out" / "chord_test" / "keys.json"))
    ap.add_argument("--record", metavar="LABEL", help="also save the scores in the results store under this run label")
    args = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    scores = {"synthetic": synthetic(), "progressions": progressions(), "shown": shown_cases()}
    if Path(args.keys).exists():
        chord_test_runs(args.keys)
    if args.record:
        from hearsight import results as store
        store.record(args.record, [store.row("scale-test", name, "logic", "key", "scale_right", share, n, reference="answer key", tool="scale_test")
                                   for name, (share, n) in scores.items()])


if __name__ == "__main__":
    main()
