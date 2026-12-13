"""The cadential-set reading of the key (hearsight/cadential.py) on made-up chord sequences.

Checks the counts proved in music-conjectures (MusicConjectures/CadentialSets.lean, `minimalCadential_tertian_twelve`:
five minimal cadential sets of a major key, B° alone and one of F, Dm with one of G, Em in C major), that natural minor
has five too, that a set moved to another key stays cadential there (Flieder, arXiv:2609.22975, Proposition 5.4,
p. 52), and the tracker on short progressions, strict and tolerant.

Usage:
  uv run scripts/cadential_test.py
"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from hearsight import cadential as cad, modes  # noqa: E402
from hearsight.modes import CLOCK, Chord  # noqa: E402
from hearsight.pitch import Interval, PitchClass, note, up  # noqa: E402


def ch(name: str) -> Chord:
    """'C', 'Am', 'B°' -> (root, kind)."""
    if name.endswith("°"):
        return note(name[:-1]), "dim"
    if name.endswith("m"):
        return note(name[:-1]), "min"
    return note(name), "maj"


def run(names: str, **options: float) -> tuple[float | None, PitchClass | None, PitchClass | None, cad.CadentialTracker]:
    return cad.follow([(float(i), ch(n) if n != "-" else None, 1.0) for i, n in enumerate(names.split())], **options)


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[attr-defined]
    failures: list[str] = []

    def check(what: str, ok: bool) -> None:
        print(("ok  " if ok else "FAIL") + "  " + what)
        if not ok:
            failures.append(what)

    C, G, A = note("C"), note("G"), note("A")
    major = cad.minimal_sets(modes.MAJOR)
    check("major: the five minimal cadential sets of CadentialSets.lean",
          set(major) == {frozenset(s) for s in ({6}, {3, 4}, {3, 2}, {1, 4}, {1, 2})} and len(major) == 5)
    minor = cad.minimal_sets(modes.MINOR)
    check("natural minor: five, ii° alone or one of iv, VI with one of v, VII",
          set(minor) == {frozenset(s) for s in ({1}, {5, 6}, {5, 4}, {3, 6}, {3, 4})})
    check("C F G is cadential for C major", cad.is_cadential([ch("C"), ch("F"), ch("G")], C, modes.MAJOR))
    check("B° alone is cadential for C major", cad.is_cadential([ch("B°")], C, modes.MAJOR))
    check("C Am Em is not: G major holds them too", not cad.is_cadential([ch("C"), ch("Am"), ch("Em")], C, modes.MAJOR)
          and cad.holding([ch("C"), ch("Am"), ch("Em")], modes.MAJOR) == [C, G])
    check("a chord outside the key is not cadential for it", not cad.is_cadential([ch("C"), ch("F"), ch("D")], C, modes.MAJOR))
    check("Dm Em is cadential for A minor", cad.is_cadential([ch("Dm"), ch("Em")], A, modes.MINOR))
    on_c = [ch("F"), ch("G")]
    check("moved to every key, F G stays cadential (Proposition 5.4)",
          all(cad.is_cadential([(up(r, t), k) for r, k in on_c], up(C, t), modes.MAJOR) for t in map(Interval, range(CLOCK))))
    check("with nothing heard, every key holds the chords", len(cad.holding([], modes.MAJOR)) == CLOCK)

    t, first, last, _ = run("C F G")
    check("C F G settles C major on G", t == 2.0 and first == C and last == C)
    t, first, last, _ = run("C Am Em")
    check("C Am Em settles nothing (C or G major)", t is None and last is None)
    t, first, last, _ = run("C Am Em D")
    check("C Am Em D settles G major on D", t == 3.0 and first == G)
    t, _, last, _ = run("C F G E")
    check("strict: a chord outside every key unsettles for good", t == 2.0 and last is None)
    t, _, last, _ = run("C F G E C F G C F G C", tolerance=0.1)
    check("tolerant: one E in eleven chords keeps C major", last == C)
    t, _, last, _ = run("C - F - G")
    check("chords with no triad count for nothing", last == C and t == 4.0)
    t, _, last, _ = run("C C C F F F G", min_weight=2)
    check("min_weight: G heard once does not count yet", last is None)
    t, _, last, _ = run("C C C F F F G G", min_weight=2)
    check("min_weight: G heard twice settles C major", t == 7.0 and last == C)
    _, _, _, tr = run("Am Am Am F G C")
    check("the relative minor read when its tonic chord was heard longer", cad.major_or_minor(tr, C))
    _, _, _, tr = run("C C Am F G")
    check("major when its tonic chord was heard longer", not cad.major_or_minor(tr, C))
    check("triad_of: G7 is G, Bm7♭5 is B°, Csus4 and Caug are none",
          cad.triad_of(G, "7") == (G, "maj") and cad.triad_of(note("B"), "m7♭5") == (note("B"), "dim")
          and cad.triad_of(C, "sus4") is None and cad.triad_of(C, "aug") is None and cad.triad_of(C, "xyz") is None)

    print(f"\n{len(failures)} failed" if failures else "\nall passed")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
