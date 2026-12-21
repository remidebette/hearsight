"""The key path (hearsight/keypath.py) on made-up progressions: tags, a change of key and its pivots, borrowed chords
that do not make a change, the cadential check, and the live reader's rules.

Usage:
  uv run scripts/keypath_test.py
"""

import itertools
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from hearsight import keypath as kp  # noqa: E402
from hearsight.pitch import PitchClass, note  # noqa: E402

FAILS: list[str] = []


def check(what: str, ok: bool) -> None:
    print(("ok   " if ok else "FAIL ") + what)
    if not ok:
        FAILS.append(what)


def chords(names: str, beats: float = 4.0) -> list[kp.Heard]:
    out = []
    for n in names.split():
        h = kp.heard(n, beats)
        assert h is not None, n
        out.append(h)
    return out


def place(text: str) -> kp.Place:
    tonic, mode = text.split(" ", 1)
    return kp.Place(PitchClass(note(tonic)), mode)  # type: ignore[arg-type]


def names(reading: kp.Reading) -> list[str]:
    return [k.name() if k else "-" for k in reading.keys]


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[attr-defined]
    c = place("C major")
    tag = {n: kp.tag(h, c) for n, h in zip("C Bb Fm Ab D E F#m Db Gsus4 C#".split(), chords("C Bb Fm Ab D E F#m Db Gsus4 C#"),
                                          strict=True)}
    check("in C major: C in key", tag["C"] == "in key")
    check("in C major: B♭ and Fm and A♭ borrowed (Mixolydian, minor)", tag["Bb"] == tag["Fm"] == tag["Ab"] == "borrowed")
    check("in C major: B♭ from Mixolydian, Fm from minor",
          kp.borrowed_from((PitchClass(10), "maj"), c) == "Mixolydian" and kp.borrowed_from((PitchClass(5), "min"), c) == "minor")
    check("in C major: D is borrowed from Lydian (F♯), E is the dominant of Am", tag["D"] == "borrowed" and tag["E"] == "secondary")
    check("in C major: C♯ (D♭) is borrowed from Phrygian", kp.borrowed_from((PitchClass(1), "maj"), c) == "Phrygian")
    check("in C major: Gsus4 has no triad", tag["Gsus4"] == "no triad")
    check("in A minor: E is borrowed from harmonic minor", kp.borrowed_from((PitchClass(4), "maj"), place("A minor")) == "harmonic minor")
    check("in C major: F♯m (flips F♯, D, A) is outside", tag["F#m"] == "outside")
    check("in C major: D♭ and C♯ are the same chord, borrowed", tag["Db"] == tag["C#"] == "borrowed")
    check("meant: E♭ in C major (flips E♭m, Gm, Cm) has no key triad near", kp.meant((PitchClass(3), "maj"), c) is None)
    check("meant: B♭m in C major is suspect, meant as D♭? no: its flips B♭, G♭, D♭: none", kp.meant((PitchClass(10), "min"), c) is None)
    check("meant: C♯m in C major (flips C♯, A, E) has none; G♯m (G♯, E, B) neither; F♯ (F♯m, A♯m, D♯m) neither",
          all(kp.meant(x, c) is None for x in ((PitchClass(1), "min"), (PitchClass(8), "min"), (PitchClass(6), "maj"))))
    check("meant: E♭m in C major (flips E♭, B, G♭) has none, Gm meant as G (P)",
          kp.meant((PitchClass(3), "min"), c) is None and kp.meant((PitchClass(7), "min"), c) == (PitchClass(7), "maj"))

    r = kp.read(chords("C F G C Am F G C Bb F C C F G C"))
    check("a I-IV-V loop with one ♭VII stays in C major", set(names(r)) == {"C major"} and r.tags[8] == "borrowed")
    r = kp.read(chords("C Bb F C C Bb F C"))
    check("a I-♭VII-IV loop reads as C Mixolydian", set(names(r)) == {"C Mixolydian"})
    r = kp.read(chords("Am F C G Am F C E Am"))
    check("Am F C G ... E Am reads as A minor, E borrowed", set(names(r)) == {"A minor"} and r.tags[7] == "borrowed")
    r = kp.read(chords("C F G C C F G C C F G C C Em G C D G Em C G Am D G G C D G Em G D G"))
    check("C major to G major: the change at D, the G and C before it pivots (not the Em before them: two at most)",
          names(r)[15] == "C major" and names(r)[16] == "G major" and r.tags[13:16] == ["in key", "pivot", "pivot"])
    r = kp.read(chords("C F G C Ab Bb Ab Bb C F G C"))
    check("a run of borrowed chords (♭VI ♭VII) is no change of key", set(names(r)) == {"C major"})
    loop = chords("C Fm G C C Fm G C C F G C C F Bb C")
    r = kp.read(loop, kp.Costs(repeats=1.0))
    check("repeats: an Fm that comes back each time stays borrowed, a B♭ heard once (one flip from Dm) is suspect",
          r.tags[1] == r.tags[5] == "borrowed" and r.tags[14] == "suspect" and kp.read(loop).tags[14] == "borrowed")
    check("is_settled: F and G settle C major", kp.is_settled(chords("F G"), c))
    check("is_settled: C and Am do not", not kp.is_settled(chords("C Am"), c))

    live = kp.follow(chords("C F G C Am F G C D G Em C Am D G D G C"), lag=8.0)
    check("live: nothing shown before a cadential set is heard", live.keys[0] is None)
    check("live: C major shown once F and G are heard", live.keys[2] is not None and live.keys[2].name() == "C major")
    live = kp.follow(chords("Am F C G Am F C G C F G C"), lag=8.0)
    check("live: the home read first is kept against the relative key",
          len({k.name() for k in live.keys if k is not None}) == 1)
    song = "C F G C " * 2 + "Am Dm Am E Am Dm Am E Am Dm E Am Am Dm E Am"
    kept = kp.follow(chords(song), lag=8.0)
    moved = kp.follow(chords(song), lag=8.0, rethink=4.0)
    check("rethink: off, the C major read first stays over an A minor half",
          {k.name() for k in kept.keys if k is not None} == {"C major"})
    check("rethink: on, the home moves to A minor once Am leads C by 4 votes",
          moved.keys[-1] is not None and moved.keys[-1].name() == "A minor" and moved.keys[4] == kept.keys[4])
    from dataclasses import replace
    opened = [replace(h, opens=i % 4 == 0) for i, h in enumerate(chords("Am F C G Am F C G"))]
    check("section: sections opening on Am vote for A minor over C major",
          kp.votes(opened, c, kp.Costs(section=2.0))[place("A minor")]
          - kp.votes(opened, c, kp.Costs())[place("A minor")] == 4.0)
    strong = [replace(h, strength=3 if i % 4 == 0 else 0) for i, h in enumerate(chords("Am F C G Am F C G"))]
    check("metre: chords on strong places weigh more in the home vote (Am on bar 1 of each group)",
          kp.votes(strong, c, kp.Costs(metre=1.0), False)[place("A minor")] > kp.votes(strong, c, kp.Costs(metre=1.0), False)[c]
          and kp.votes(strong, c, kp.Costs(), False)[place("A minor")] == kp.votes(strong, c, kp.Costs(), False)[c])
    landing = [replace(h, strength=3 if i % 4 == 3 else 0) for i, h in enumerate(chords("Am F G C Am F G C"))]
    check("arrival: C landing on a strong place from G votes for C major, the Am that opens does not count",
          kp.votes(landing, c, kp.Costs(arrival=1.0), False)[c] - kp.votes(landing, c, kp.Costs(), False)[c] == 2.0
          and kp.votes(landing, c, kp.Costs(arrival=1.0), False)[place("A minor")]
          == kp.votes(landing, c, kp.Costs(), False)[place("A minor")])
    mixo = [replace(h, strength=[2, 0, 1, 0][i % 4]) for i, h in enumerate(chords("G F G F G F G F"))]
    g = place("G Mixolydian")
    check("arrival levels: F-G counts once on a two-bar place at level 2, three times on any bar line at level 1, never without ♭VII",
          kp.votes(mixo, g, kp.Costs(arrival=1.0), False)[g] - kp.votes(mixo, g, kp.Costs(), False)[g] == 1.0
          and kp.votes(mixo, g, kp.Costs(arrival=1.0, arrival_level=1), False)[g]
          - kp.votes(mixo, g, kp.Costs(), False)[g] == 3.0
          and kp.votes(mixo, g, kp.Costs(arrival=1.0, arrival_step=0.0), False)[g] == kp.votes(mixo, g, kp.Costs(), False)[g])
    cadence = chords("F G7 C F G7 C")
    check("resolve: a loop settling by G7 into C points to C major, not to F Lydian or G Mixolydian",
          kp.resolve_score(kp.as_loop(cadence), c) > max(kp.resolve_score(kp.as_loop(cadence), place(n)) or -99
                                                          for n in ("F Lydian", "G Mixolydian"))
          and kp.resolve_score(kp.as_loop(cadence), place("B Locrian")) is None and len(kp.as_loop(cadence)) == 6
          and len(kp.as_loop(chords("C C G C"))) == 3)
    turn = chords("C Am F G")
    check("ending: a stretch ending on G votes for C major (G leads to C), not for G Mixolydian or A minor",
          kp.votes(turn, c, kp.Costs(ending=2.0), False)[c] - kp.votes(turn, c, kp.Costs(), False)[c] == 2.0
          and kp.votes(turn, c, kp.Costs(ending=2.0), False)[place("G Mixolydian")]
          == kp.votes(turn, c, kp.Costs(), False)[place("G Mixolydian")]
          and kp.votes(turn, c, kp.Costs(ending=2.0), False)[place("A minor")] == kp.votes(turn, c, kp.Costs(), False)[place("A minor")]
          and kp.votes(chords("F C Gm"), place("F major"), kp.Costs(ending=2.0), False)[place("C Mixolydian")]
          == kp.votes(chords("F C Gm"), place("F major"), kp.Costs(), False)[place("C Mixolydian")])
    loop = [replace(h, strength=s) for h, s in zip(chords("G F C C"), (3, 1, 2, 1))]
    turned = loop[2:] + loop[:2]
    def gain(hs: list[kp.Heard], p: str, **kw: float) -> float:
        return kp.votes(hs, c, kp.Costs(**kw), False)[place(p)] - kp.votes(hs, c, kp.Costs(), False)[place(p)]
    check("cycle: G F C C read round (strengths 3 1 2 1) gives C major 2 (F to C) and G Mixolydian 3 (C back to G), "
          "the same wherever the loop is cut; averaged inner steps; ending_open drops the ending when the stretch opens home",
          gain(loop, "C major", cycle=1.0) == 2.0 and gain(loop, "G Mixolydian", cycle=1.0) == 3.0
          and gain(turned, "C major", cycle=1.0) == 2.0 and gain(turned, "G Mixolydian", cycle=1.0) == 3.0
          and gain(loop, "C major", cycle=1.0, cycle_bar=2.0) == 1.0 and gain(loop, "C major", cycle=1.0, cycle_bar=1.0) == 1.0
          and abs(gain(loop, "C major", cycle=1.0, cycle_norm=1.0) - 2.0 / 3) < 1e-9
          and gain(turn, "C major", ending=2.0, ending_open=1.0) == 0.0
          and gain(chords("Am F G"), "C major", ending=2.0, ending_open=1.0) == 2.0)
    hm = kp.Place(place("A minor").tonic, "harmonic minor")
    H = lambda names: [kp.Heard(t, frozenset()) for t in names]   # noqa: E731
    _, _, caug, dm, e, f_, _ = kp.degree_triads(hm)
    sets = [s for r in (1, 2) for s in itertools.combinations(kp.degree_triads(hm), r) if kp.is_settled(H(s), hm)]
    minimal = [s for s in sets if not any(set(o) < set(s) for o in sets)]
    check("harmonic minor: A harmonic minor's triads Am B° C+ Dm E F G♯°, its 14 minimal settling pairs against the 12 major "
          "and 12 harmonic minor keys (music-conjectures SettlingKeys.lean), E alone not settling; E Phrygian dominant its fifth mode",
          [k for _, k in kp.degree_triads(hm)] == ["min", "dim", "aug", "min", "maj", "maj", "dim"]
          and len(minimal) == 14 and all(len(s) == 2 for s in minimal) and not kp.is_settled(H([e]), hm)
          and kp.is_settled(H([e, f_]), hm) and kp.is_settled(H([caug, dm]), hm)
          and kp.scale(kp.Place(e[0], "Phrygian dominant")) == kp.scale(hm) and hm.minor
          and not kp.Place(e[0], "Phrygian dominant").minor)
    song = chords("Am E Am Dm E Am G♯dim Am")
    check("harmonic minor: off, a minor song with E and G♯° reads A minor (natural), E as harmonic minor's V; on, "
          "A harmonic minor with every chord in key",
          {k for k in kp.read(song).keys} == {place("A minor")}
          and {k for k in kp.read(song, kp.Costs(harmonic=1.0)).keys} == {hm}
          and set(kp.read(song, kp.Costs(harmonic=1.0)).tags) == {"in key"})
    sung = [replace(h, tune=((place("A minor").tonic, 3.0), (c.tonic, 1.0))) for h in chords("C Am F G")]
    check("melody: a tune resting on A votes for A minor, three times the stretch's weight per share",
          kp.votes(sung, c, kp.Costs(melody=1.0), False)[place("A minor")] - kp.votes(sung, c, kp.Costs(), False)[place("A minor")]
          == 0.75 * sum(math.sqrt(h.beats) for h in sung)
          and kp.votes(chords("C Am F G"), c, kp.Costs(melody=1.0), False) == kp.votes(chords("C Am F G"), c, kp.Costs(), False))
    mixed = chords("C A♭ B♭ Cm C A♭ B♭ C Cm A♭ B♭ C")
    check("third unsure: C heard major and minor, between A♭ and B♭: off, A♯ Mixolydian; on, the others choose C minor, "
          "live too; a root heard one way only is left alone",
          kp.read(mixed).keys[0] == place("A♯ Mixolydian") and set(kp.read(mixed, kp.Costs(third_unsure=0.25)).keys) == {place("C minor")}
          and kp.follow(mixed, 16.0, kp.Costs(third_unsure=0.25)).keys[-1] == place("C minor")
          and not any(h.unsure for h in kp.unsure_thirds(chords("C F G C"), 0.25))
          and [h.unsure for h in kp.unsure_thirds(chords("C Cm C"), 0.25, causal=True)] == [False, True, True]
          and kp.candidates(mixed, [kp.KEYS.index(place("C minor"))] * len(mixed), kp.Costs(third_unsure=0.25))[0].homes[0][0] == place("C minor"))
    shaky = [replace(h, strength=2, sure=0.2) for h in chords("G C G C F C")]
    check("arrival gate: landings on C from G and F vote for C major on sure beats, also with one unsure beat; in a stretch whose beats are unsure "
          "(mean sure under the gate) they do not",
          kp.votes([replace(h, sure=1.0) for h in shaky], c, kp.Costs(arrival=1.0, arrival_gate=0.5), False)[c]
          - kp.votes(shaky, c, kp.Costs(arrival=1.0, arrival_gate=0.5), False)[c] == 3.0
          and kp.votes(shaky, c, kp.Costs(arrival=1.0, arrival_gate=0.5), False) == kp.votes(shaky, c, kp.Costs(), False)
          and kp.votes([replace(h, sure=1.0 if i else 0.2) for i, h in enumerate(shaky)], c, kp.Costs(arrival=1.0, arrival_gate=0.5), False)[c]
          - kp.votes(shaky, c, kp.Costs(), False)[c] == 3.0)
    loop = chords("Am F C G Am F C G")
    st = kp.candidates(loop, [kp.KEYS.index(k) for k in kp.read(loop).keys if k is not None])
    check("candidates: one stretch, A minor first, C major among the homes offered",
          len(st) == 1 and st[0].homes[0][0].name() == "A minor" and any(h[0] == c for h in st[0].homes))
    if FAILS:
        sys.exit(f"{len(FAILS)} failed")
    print("all passed")


if __name__ == "__main__":
    main()
