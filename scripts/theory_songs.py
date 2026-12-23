"""How much of what songs play next do a few rules of theory explain? The rules against counts, on songs neither has seen.

A song is read as runs of triads above its home (next_count.runs), from the Rock Corpus and McGill Billboard (ChoCo). A
model gives each of the 23 other triads a chance of coming next. Its score is the surprise of the songs' real next chord,
in bits (less is better, each song counting once), and how often that chord is among its first four.

The rules, in four groups, the key first:

  key      how many notes are outside the key; the home chord; the roots IV, V and ♭VII
  root     how the root moves: a fifth down or up, a step up or down, a third up or down
  settles  the chord settles the last one (hearsight/waiting.py: M. Rohrmeier 2020, rules (1)-(13), pp. 16-19), and the
           five steps of pop and rock (Open Music Theory, version 2, pp. 605-643)
  shape    how the voices move: notes held, half steps moved (triads.half_steps), the flips P, L and R

Rules tried after these, one at a time, each written down before its first reading (`TRIED`, `--try`):

  borrowed dominant   a major chord with a note from outside the key goes a fifth down to a major or minor chord of the
                      key: D to G in C, its F♯ a half step under G; E to Am in C and in A minor. The applied dominant of
                      hearsight/moves.py (`_triad_applies`; Open Music Theory, version 2, "Tonicization", p. 447). "settles" has
                      these steps too, with every other fifth down: the new part is that the note from outside matters
  minor climb         above a minor home, a major chord on a note of the key climbs a whole step to the major chord on the
                      next note of the key: ♭VI to ♭VII (F to G in A minor), ♭III to IV (C to D), and with them IV to V, ♭VII
                      to I and I to II, where songs rarely go. Its parts have sources: the aeolian cadence ♭VI ♭VII i (Open Music
                      Theory, version 2, "Modal Schemas", p. 631), the loop i or I, ♭III, IV (P. Tagg, Everyday Tonality II,
                      pp. 442-444; N. Biamonte 2010, p. 106). That they are one habit is our reading, in neither. "root" has
                      a step up, whatever the chords, and "settles" has ♭VI to ♭VII: the new part is major to major
  dominant home       the major chord on the fifth note of the key goes to the home chord, major or minor: G to C in C, E to Am in
                      A minor. The authentic cadence (Open Music Theory, version 2, "Introduction to Harmony, Cadences, and Phrase
                      Endings", p. 378). "key" has the home chord, "root" and "settles" every fifth down: the new part is that this
                      one, into home, draws more than those say together. It is one step in each kind of home, so its weight
                      is close to a count of that step: it says that V comes home more than other fifths, not why
  phrase order        the chords of a key in the order of a phrase: the weak predominants (iii and vi; in minor ♭III, ♭VI and ♭VII) go to
                      the strong ones (ii and IV; in minor iv), and the strong ones to V. In C: Em or Am to Dm or F, Dm or F to G.
                      Open Music Theory, version 2, "Introduction to Harmony, Cadences, and Phrase Endings" (the groups and
                      their order), "The Mediant Harmonizing Mi in the Bass" (iii goes on by a strong predominant) and "La in the
                      Bass at Beginnings, Middles, and Endings" (vi joins the tonic to them), read in the LibreTexts edition, which
                      has no page numbers. V to I, the last step, is the dominant home above; ii° and vii° are not in the table (triads,
                      major and minor). "settles" has vi to ii, ii to V and IV to V: the new part is that the groups go in order.
                      It speaks of several steps, so it has a second mark, set before its first reading (`--orders`): among the 180 ways
                      to share the key's six major and minor chords out as home, dominant and two pairs, the book's must be
                      one of the best nine (5%) in both views
A rule is kept when it lowers the bits of songs it was not learned from, added to all the rules (and those kept before it) on top of how
common each chord is, in both views, each 95% interval of the songs' own differences leaving out 0. If not, it is dropped and said so. The
borrowed dominant is kept (PLAN.md has the numbers): the sketchpad says it (schemas.borrowed_pull). The
dominant home is kept, with a caution found after: a rule of one step passes too easily. Of the 552 single steps above a major home,
144 pass the same mark (`--steps`), 134 of them because songs play the step less than the rules say. So its pass says that songs play V to I more than the other
rules say, not that a reason is found; a next rule must speak of several steps, and one alone is no longer tried. The
phrase order is kept, above a major home: it lowers the bits in both views, and of the 180 ways to share out the six chords the book's is the
best on every change and the seventh the first time (the mark was nine): the sketchpad says it (schemas.phrase_step). Above a minor home it shows nothing: its weight there is near 0 or below. The
minor climb is dropped: it brings nothing in either view. Few songs have a minor home, and there the rules already do as well as
the counts (the last lines of the run with no option), so no rule of the minor key can show itself on these songs.
These rules were looked for where the first ones miss on these same songs: their weights are learned on other songs, the idea is not.
Only a set not read so far (Isophonics) can confirm them.

A rule says nothing of how much it matters, so each has a weight, fitted on songs, for major and minor homes apart (a
log-linear model, the usual one for a choice among several: D. McFadden 1974). Counted models: how common each chord is
(23 numbers a kind of home), and what follows each chord (552).

Two views, each fitted and scored on itself:

  all   every change of chord, so a loop played eight times counts eight times
  new   a change the first time its song plays it: closer to someone who writes, and who has not chosen it yet

`memory`: a song plays its own loop again. A model with memory mixes its guess with what followed the same chord earlier
in this song, then with what followed the same two chords; the weight of its guess is fitted.

Limits: triads only, no metre, no melody, no form; the weights come from songs, so the rules are not free of them; what
"explained" means here is the share of the gap between two models, so it says nothing of how a chord sounds.

  uv run scripts/theory_songs.py [--choco DIR] [--misses] [--memory] [--styles] [--try] [--steps] [--orders] [--check]

      (no option)  the rules against the counts, each half of the songs predicted from the other
      --misses     the changes songs play more, or less, than the rules say
      --memory     what the song's own loop explains
      --styles     rock and pop learned apart, each tried on the other
      --try        the rules tried since: what each adds to all the others, and what it does to the changes missed
      --steps      each single step above a major home as a rule of its own: how many pass the mark (15 s)
      --orders     the phrase order against the 179 other ways to share out the key's six chords (10 s)
      --check      made-up songs that follow a known rule: the weights must come back

Isophonics is set aside: no option reads it, until a final reading (PLAN.md, "Can theory catch up with the songs?").
"""

import argparse
import sys
from collections import Counter, defaultdict
from collections.abc import Callable, Iterable
from dataclasses import dataclass
from itertools import combinations, permutations, product
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "scripts")]

import keypath_eval  # noqa: E402
import next_count  # noqa: E402

from hearsight import moves, schemas, triads, waiting  # noqa: E402
from hearsight.pitch import PitchClass, between, up  # noqa: E402

CHORDS = triads.TRIADS
SIZE = len(CHORDS)
ME = np.arange(SIZE)
HOME = PitchClass(0)
SCALE = ({0, 2, 4, 5, 7, 9, 11}, {0, 2, 3, 5, 7, 8, 10})   # major, natural minor, above the home note
NUMERAL = ("I", "♭II", "II", "♭III", "III", "IV", "♯IV", "V", "♭VI", "VI", "♭VII", "VII")
GROUPS = {"key": ("outside", "home", "IV", "V", "♭VII"),
          "root": ("fifth down", "fifth up", "step up", "step down", "third up", "third down"),
          "settles": ("settles", "pop step"),
          "shape": ("holds one", "holds two", "half steps", "P", "L", "R")}
ALL = ("each chord", "root", "settles", "shape")   # what a rule tried is added to, with the KEPT tried before it
TRIED = ("borrowed dominant", "minor climb", "dominant home", "phrase order")
WEAK, STRONG = {"♭III", "♭VI", "♭VII"}, {"iv"}   # a phrase's predominants above a minor home (a major one: schemas.phrase_step)
KEPT = ("borrowed dominant", "dominant home", "phrase order")
RIDGE = 0.5        # pulls the weights towards 0, so a rule never seen stays finite: our choice
PULL = 6           # how many changes the chords' frequencies count for when what follows a chord is counted: our choice
KEEP = (0.1, 0.25, 0.5, 1, 2, 4, 8, 16, 32)   # how many earlier changes a guess is worth beside the song's own: tried on the songs learned from


@dataclass(frozen=True)
class Song:
    name: str
    half: str
    style: str
    runs: list[tuple[int, list[int]]]   # (0 major or 1 minor, the chords as places in CHORDS)


def numeral(i: int) -> str:
    word = NUMERAL[between(HOME, CHORDS[i].root)]
    return word if CHORDS[i].major else word.lower()


def rules(minor: int) -> dict[str, np.ndarray]:
    """{rule: its value for each chord (row) and next chord (column)} above a major or a minor home."""
    key, clock = waiting.Key(0, "minor" if minor else "major"), waiting.CLOCKS[12]
    named = [waiting.Chord(waiting.place_of(between(HOME, c.root)), "maj" if c.major else "min") for c in CHORDS]
    home = next(i for i, c in enumerate(CHORDS) if c.root == HOME and c.major != bool(minor))
    out = {name: np.zeros((SIZE, SIZE)) for group in (*GROUPS.values(), TRIED) for name in group}
    chart = [moves.Chord(between(HOME, up(moves.MINOR_HOME if minor else HOME, between(HOME, c.root))), "" if c.major else "m") for c in CHORDS]
    outside = [sum(n not in SCALE[minor] for n in triads.notes(c)) for c in CHORDS]
    for i, a in enumerate(CHORDS):
        for j, b in enumerate(CHORDS):
            if i == j:
                continue
            step, move = between(a.root, b.root), triads.move_between(a, b)
            jazz = waiting.dep(named[i], named[j], key, clock) is not None
            values = {"outside": outside[j], "home": j == home,
                      "IV": b.root == 5, "V": b.root == 7, "♭VII": b.root == 10,
                      "fifth down": step == 5, "fifth up": step == 7, "step up": step in (1, 2), "step down": step in (10, 11),
                      "third up": step in (3, 4), "third down": step in (8, 9),
                      "settles": jazz, "pop step": not jazz and waiting.dep(named[i], named[j], key, clock, True) is not None,
                      "holds one": len(triads.held(a, b)) == 1, "holds two": len(triads.held(a, b)) == 2,
                      "half steps": triads.steps_apart(triads.notes(a), triads.notes(b)), **{f: move == f for f in "PLR"},
                      "minor climb": minor and a.major and b.major and step == 2 and {int(between(HOME, c.root)) for c in (a, b)} <= SCALE[1],
                      "dominant home": a.major and between(HOME, a.root) == 7 and j == home,
                      "phrase order": numeral(i) in WEAK and numeral(j) in STRONG or numeral(i) in STRONG and numeral(j) == "V"
                                      if minor else schemas.phrase_step(chart[i], chart[j]) is not None,
                      "borrowed dominant": schemas.borrowed_pull(chart[i], chart[j]) is not None}
            for name, value in values.items():
                out[name][i, j] = float(value)
    return out


RULES = (rules(0), rules(1))
FREQUENT = [np.tile(np.eye(SIZE)[j], (SIZE, 1)) for j in range(SIZE)]   # a weight for each chord: how common it is


def design(groups: tuple[str, ...]) -> list[np.ndarray]:
    """The rules of these groups (or rules named alone) as one array for each kind of home; "each chord": a weight a chord."""
    out = []
    for minor in (0, 1):
        columns = []
        for g in groups:
            columns += FREQUENT if g == "each chord" else [RULES[minor][r] for r in GROUPS.get(g, (g,))]
        out.append(np.stack(columns, -1))
    return out


# ---------- the songs ----------

def read_songs(choco: Path) -> list[Song]:
    """The two sets, a song found in both read once: by title alone, since the Rock Corpus often names no performer."""
    place = {(int(c.root), "maj" if c.major else "min"): i for i, c in enumerate(CHORDS)}
    out: dict[str, Song] = {}
    for style, (partition, folder) in next_count.SETS.items():
        earlier = {name.split("/")[0] for name in out}
        for f in keypath_eval.choco_files(choco / "partitions" / partition / "choco" / folder, partition):
            title, name = next_count.names(f)
            song = None if title in earlier or name in out else keypath_eval.choco(f)
            if song is None:
                continue
            parts = []
            for minor, chords in next_count.runs(song):
                run: list[int] = []
                for x in [*chords, None]:
                    i = None if x is None else place.get((int(x[0]), x[1]))   # a diminished chord ends the run
                    if i is None:
                        parts.append((int(minor), run))
                        run = []
                    elif not run or run[-1] != i:
                        run.append(i)
            parts = [(m, r) for m, r in parts if len(r) > 1]
            if parts:
                out[name] = Song(name, keypath_eval.choco_half(f), style, parts)
    return list(out.values())


def changes(song: Song, view: str) -> list[tuple[int, int, int]]:
    """A song's changes (kind of home, chord, next chord), in order; "new": each the first time only."""
    every = [(m, a, b) for m, run in song.runs for a, b in zip(run, run[1:], strict=False)]
    return every if view == "all" else list(dict.fromkeys(every))


def table(songs: list[Song], view: str) -> np.ndarray:
    """How often each change is played, a song weighing the square root of its number of changes."""
    out = np.zeros((2, SIZE, SIZE))
    for song in songs:
        found = changes(song, view)
        for m, a, b in found:
            out[m, a, b] += len(found) ** -0.5
    return out


# ---------- the models ----------

def chances(scores: np.ndarray) -> np.ndarray:
    scores = scores.copy()
    scores[..., ME, ME] = -np.inf   # a chord held is no change
    scores -= scores.max(-1, keepdims=True)
    p = np.exp(scores)
    return p / p.sum(-1, keepdims=True)


def fit(played: np.ndarray, x: np.ndarray) -> np.ndarray:
    """The weights that make the changes played likeliest (Newton's method, the step halved while it does not help)."""
    def worth(w: np.ndarray) -> float:
        p = chances(x @ w)
        return float((played * np.log(np.where(played > 0, p, 1))).sum() - RIDGE / 2 * w @ w)
    w, out = np.zeros(x.shape[-1]), played.sum(1)
    for _ in range(100):
        p = chances(x @ w)
        mean = np.einsum("ab,abk->ak", p, x)
        slope = np.einsum("ab,abk->k", played, x) - out @ mean - RIDGE * w
        if np.abs(slope).max() < 1e-6:
            return w
        spread = np.einsum("a,ab,abk,abl->kl", out, p, x, x, optimize=True) - np.einsum("a,ak,al->kl", out, mean, mean)
        step, size, now = np.linalg.solve(spread + RIDGE * np.eye(len(w)), slope), 1.0, worth(w)
        while worth(w + size * step) < now and size > 1e-9:
            size /= 2
        w = w + size * step
    if np.abs(slope).max() > 1e-3:
        raise RuntimeError("the weights did not settle")
    return w


def ruled(played: np.ndarray, groups: tuple[str, ...]) -> np.ndarray:
    x = design(groups)
    return np.stack([chances(x[m] @ fit(played[m], x[m])) for m in (0, 1)])


def counted(played: np.ndarray) -> np.ndarray:
    """What follows each chord, counted, leaning on how common the chords are where few songs go."""
    common = played.sum(1) + 0.1
    prior = PULL * common / common.sum(-1, keepdims=True)
    p = played + prior[:, None]
    p[:, ME, ME] = 0
    return p / p.sum(-1, keepdims=True)


FROM_NOTHING = {"nothing known": (), "the key": ("key",), "the key, the root's move": ("key", "root"),
                "the key, the root's move, what settles": ("key", "root", "settles"),
                "all the rules, with the shape": ("key", "root", "settles", "shape"),
                "the shape alone": ("shape",), "counted: how common each chord is": ("each chord",)}
ON_TOP = {"how common each chord is": ("each chord",), "+ the root's move": ("each chord", "root"),
          "+ what settles": ("each chord", "settles"), "+ the shape": ("each chord", "shape"),
          "+ the flips P, L, R alone": ("each chord", "P", "L", "R"),
          "+ the root's move, what settles": ("each chord", "root", "settles"),
          "+ all the rules": ("each chord", "root", "settles", "shape"),
          "+ all the rules, the borrowed dominant": ("each chord", "root", "settles", "shape", "borrowed dominant"),
          "+ all these, the dominant home": ("each chord", "root", "settles", "shape", "borrowed dominant", "dominant home"),
          "+ all these, the phrase order": ("each chord", "root", "settles", "shape", "borrowed dominant", "dominant home", "phrase order")}
FOLLOWS = "counted: what follows each chord"


def models(songs: list[Song], view: str, sets: dict[str, tuple[str, ...]]) -> dict[str, np.ndarray]:
    played = table(songs, view)
    out = {name: ruled(played, groups) if groups else chances(np.zeros((2, SIZE, SIZE))) for name, groups in sets.items()}
    return {**out, FOLLOWS: counted(played)}


# ---------- the scores ----------

def among(p: np.ndarray, b: int, first: int) -> float:
    """Whether `b` is among the `first` likeliest, chords as likely as it sharing the places left."""
    above, level = int((p > p[b] + 1e-12).sum()), int((np.abs(p - p[b]) <= 1e-12).sum())
    return min(1.0, max(0.0, (first - above) / level))


def score(p: np.ndarray, songs: list[Song], view: str) -> np.ndarray:
    """A row a song: the bits of a change, the share of its next chords among the first four."""
    top = np.array([[[among(p[m, a], b, 4) if a != b else 0 for b in range(SIZE)] for a in range(SIZE)] for m in (0, 1)])
    rows = []
    for song in songs:
        m, a, b = np.array(changes(song, view)).T
        rows.append((-np.log2(p[m, a, b]).mean(), top[m, a, b].mean()))
    return np.array(rows)


def halves(songs: list[Song]) -> list[tuple[list[Song], list[Song]]]:
    dev = [s for s in songs if s.half == "dev"]
    rest = [s for s in songs if s.half != "dev"]
    return [(dev, rest), (rest, dev)]


def interval(x: np.ndarray) -> str:
    return f"{x.mean():+.2f} ± {1.96 * x.std(ddof=1) / len(x) ** 0.5:.2f}"


def show(title: str, folds: list[tuple[list[Song], list[Song]]], view: str, sets: dict[str, tuple[str, ...]]) -> None:
    """Each model's bits, the gap to the counts, and the share of the way from the first model to the counts."""
    found: dict[str, list[np.ndarray]] = defaultdict(list)
    for learned, tried in folds:
        for name, p in models(learned, view, sets).items():
            found[name].append(score(p, tried, view))
    rows = {name: np.concatenate(parts) for name, parts in found.items()}
    start, goal = next(iter(rows.values()))[:, 0], rows[FOLLOWS][:, 0]
    print(f"\n{title} ({len(goal)} songs)\n{'':44}{'bits':>5}  {'gap to the counts':17}{'explained':>9}{'first 4':>9}")
    for name, r in rows.items():
        print(f"  {name:42}{r[:, 0].mean():5.2f}  {interval(r[:, 0] - goal):17}{(start - r[:, 0]).mean() / (start - goal).mean():9.0%}{r[:, 1].mean():9.0%}")


def homes(songs: list[Song], view: str) -> None:
    """How far the rules (with those KEPT, on top of how common each chord is) are from the counts, above a major and a minor home:
    where they are no worse, these songs leave no room to see a new rule help."""
    for m, kind in enumerate(("major", "minor")):
        gaps = []
        for learned, tried in halves(songs):
            played = table(learned, view)
            ours, goal = ruled(played, (*ALL, *KEPT)), counted(played)
            for song in tried:
                found = [c for c in changes(song, view) if c[0] == m]
                if found:
                    gaps.append(np.mean([np.log2(goal[c] / ours[c]) for c in found]))
        print(f"  the rules' gap to the counts, {kind} homes ({len(gaps)} songs): {interval(np.array(gaps))}")


# ---------- what the rules miss ----------

def misses(songs: list[Song], view: str, groups: tuple[str, ...], fewest: int = 30, rows: int = 7) -> None:
    """The changes songs play more, or less, than the rules say: a song that leaves the chord counts once, with the share
    of its departures that go there; the rules learned from the other half. Printed when the 95% interval leaves out 0."""
    gaps: dict[tuple[int, int, int], list[tuple[float, float]]] = defaultdict(list)
    for learned, tried in halves(songs):
        p = ruled(table(learned, view), groups)
        for song in tried:
            left: dict[tuple[int, int], Counter[int]] = defaultdict(Counter)
            for m, a, b in changes(song, view):
                left[m, a][b] += 1
            for (m, a), to in left.items():
                for b in range(SIZE):
                    if b != a:
                        gaps[m, a, b].append((to[b] / to.total(), p[m, a, b]))
    for m, kind in enumerate(("major", "minor")):
        found = []
        for (minor, a, b), pairs in gaps.items():
            x = np.array(pairs)
            d = x[:, 0] - x[:, 1]
            if minor == m and len(x) >= fewest and abs(d.mean()) > 1.96 * d.std(ddof=1) / len(x) ** 0.5:
                found.append((d.mean() * len(x), f"{numeral(a)} → {numeral(b)} {x[:, 0].mean():.0%} against {x[:, 1].mean():.0%} ({len(x)})"))
        found.sort()
        print(f"  {kind}, songs more than the rules (songs that leave the chord): {'; '.join(t for d, t in found[::-1][:rows] if d > 0)}")
        print(f"  {kind}, songs less than the rules: {'; '.join(t for d, t in found[:rows] if d < 0)}")


# ---------- a rule tried ----------

def tried_out(songs: list[Song], rule: str) -> None:
    """What `rule` adds to all the others: the bits it takes off songs it was not learned from (below 0: it helps), over
    all songs, by style and by the half learned from; on the changes that leave a chord it speaks of alone; the same without the
    chords' frequencies; its weight."""
    before = tuple(r for r in TRIED[:TRIED.index(rule)] if r in KEPT)
    beside = f" (beside the {', the '.join(before)})" if before else ""
    print(f"\n{rule}: bits with it less bits without it{beside}")
    for view, words in (("all", "every change"), ("new", "the first time its song plays it")):
        for start in (ALL, ("key", *ALL[1:])):
            base = (*start, *before)
            rows, tried_on, weights, there = [], [], [], []
            for learned, tried in halves(songs):
                played = table(learned, view)
                new, old, goal = ruled(played, (*base, rule)), ruled(played, base), counted(played)
                rows.append(score(new, tried, view) - score(old, tried, view))
                for song in tried:   # the share of its changes that leave a chord the rule speaks of, and their bits in each model
                    found = [(m, a, b) for m, a, b in changes(song, view) if RULES[m][rule][a].any()]
                    bits = [-np.log2([p[c] for c in found]).mean() for p in (old, new, goal)] if found else [np.nan] * 3
                    there.append((len(found) / len(changes(song, view)), *bits))
                tried_on += tried
                x = design((*base, rule))
                weights.append([fit(played[m], x[m])[-1] for m in (0, 1)])
            gain = np.concatenate(rows)
            parts = [("all songs", gain)] + [(s, gain[[t.style == s for t in tried_on]]) for s in ("rock", "pop")] + \
                    [(f"half {k + 1}", r) for k, r in enumerate(rows)]
            print(f"  {words}, {'on top of how common each chord is' if start is ALL else 'from nothing'}")
            print("    " + "; ".join(f"{name} {x[:, 0].mean():+.3f} ± {1.96 * x[:, 0].std(ddof=1) / len(x) ** 0.5:.3f}" for name, x in parts))
            part = np.array(there)
            spoken = part[part[:, 0] > 0]
            print(f"    on the chords it speaks of, {part[:, 0].mean():.1%} of the changes ({len(spoken)} songs): {(spoken[:, 2] - spoken[:, 1]).mean():+.3f} ± "
                  f"{1.96 * (spoken[:, 2] - spoken[:, 1]).std(ddof=1) / len(spoken) ** 0.5:.3f}, from {spoken[:, 1].mean():.2f} to {spoken[:, 2].mean():.2f}, "
                  f"counted {spoken[:, 3].mean():.2f}")
            print(f"    in the first 4 {gain[:, 1].mean():+.1%}; weight, major homes {weights[0][0]:+.2f} and {weights[1][0]:+.2f}, "
                  f"minor homes {weights[0][1]:+.2f} and {weights[1][1]:+.2f}")


def beside(songs: list[Song], groups: tuple[str, ...]) -> Callable[[np.ndarray], tuple[list[tuple[float, float]], float]]:
    """What a rule above a major home adds to `groups`: a function from the rule (chord by next chord) to its bits in each view
    (mean and the interval's half width; every change, then the first time) and the lowest of its four weights."""
    x, off = design(groups)[0], ~np.eye(SIZE, dtype=bool)
    folds = [(view, tried, table(learned, view)[0]) for view in ("all", "new") for learned, tried in halves(songs)]
    old = [chances(x @ fit(played, x)) for _, _, played in folds]
    left = [[[(i, j) for m, i, j in changes(song, view) if not m] for song in tried] for view, tried, _ in folds]
    of = [[len(changes(song, view)) for song in tried] for view, tried, _ in folds]

    def adds(rule: np.ndarray) -> tuple[list[tuple[float, float]], float]:
        with_it = np.concatenate([x, rule[..., None]], -1)
        gains: dict[str, list[float]] = defaultdict(list)
        weights = []
        for (view, _, played), before, songs_left, sizes in zip(folds, old, left, of, strict=True):
            w = fit(played, with_it)
            weights.append(w[-1])
            more = np.zeros((SIZE, SIZE))
            more[off] = np.log2(before[off] / chances(with_it @ w)[off])
            gains[view] += [sum(more[c] for c in found) / size for found, size in zip(songs_left, sizes, strict=True)]
        return [(float(np.mean(g)), float(1.96 * np.std(g, ddof=1) / len(g) ** 0.5)) for g in gains.values()], min(weights)
    return adds


def orders(songs: list[Song]) -> None:
    """The phrase order above a major home, beside the other rules kept, against the 179 other ways to share the key's six chords out
    as home, dominant, and a first and a second pair; then the book's order with each of its steps left out."""
    adds, at = beside(songs, (*ALL, *(r for r in KEPT if r != "phrase order"))), {numeral(i): i for i in range(SIZE)}
    six = ("I", "ii", "iii", "IV", "V", "vi")

    def steps(pairs: Iterable[tuple[str, str]]) -> np.ndarray:
        rule = np.zeros((SIZE, SIZE))
        for a, b in pairs:
            rule[at[a], at[b]] = 1
        return rule
    found = []
    for home, dominant in permutations(six, 2):
        rest = [c for c in six if c not in (home, dominant)]
        for first in combinations(rest, 2):
            second = tuple(c for c in rest if c not in first)
            means, low = adds(steps([*product(first, second), *product(second, (dominant,))]))
            found.append((means, low, f"{'/'.join(first)} → {'/'.join(second)} → {dominant}, home {home}"))
    book = "iii/vi → ii/IV → V, home I"
    print(f"\nThe phrase order among the {len(found)} ways to share out {', '.join(six)} (bits; below 0 it helps)")
    for k, words in enumerate(("every change", "the first time")):
        ranked = sorted(found, key=lambda f: f[0][k][0])
        place = next(i for i, f in enumerate(ranked, 1) if f[2] == book)
        passing = sum(all(mean + wide < 0 for mean, wide in f[0]) for f in found)
        print(f"  {words}: the book's is number {place}; {passing} pass the first mark in both views, {sum(f[1] > 0 and all(m + w < 0 for m, w in f[0]) for f in found)} of them played more")
        for means, low, name in ranked[:9]:
            print(f"    {means[k][0]:+.4f} ± {means[k][1]:.4f}  lowest weight {low:+.2f}  {name}")
    print("  the book's steps, the bits lost when each is left out (every change, first time):")
    whole = [*product(("iii", "vi"), ("ii", "IV")), *product(("ii", "IV"), ("V",))]
    full = adds(steps(whole))[0]
    for step in whole:
        less = adds(steps(s for s in whole if s != step))[0]
        print(f"    {step[0]} → {step[1]}: {less[0][0] - full[0][0]:+.4f}, {less[1][0] - full[1][0]:+.4f}")


def single_steps(songs: list[Song]) -> None:
    """Each step above a major home (V to I, iii to IV...) as a rule of its own, beside all the rules and the borrowed dominant: how
    many pass the mark a rule must pass, and those that songs play more than the rules say. What a pass is worth for one step."""
    adds, found = beside(songs, (*ALL, "borrowed dominant")), []
    for a, b in np.argwhere(~np.eye(SIZE, dtype=bool)):
        one = np.zeros((SIZE, SIZE))
        one[a, b] = 1
        means, low = adds(one)
        if all(mean + wide < 0 for mean, wide in means):
            found.append((means[1][0], low > 0, f"{numeral(a)} → {numeral(b)} " + ", ".join(f"{mean:+.4f} ± {wide:.4f}" for mean, wide in means)))
    print(f"\nSingle steps above a major home that pass the mark, each a rule of its own: {len(found)} of {SIZE * (SIZE - 1)}")
    print("  those songs play more than the rules say (bits every change, first time):")
    for _, _, words in sorted(f for f in found if f[1]):
        print(f"    {words}")


# ---------- the song's own loop ----------

def remembered(p: np.ndarray, song: Song, keep: float, two: bool) -> np.ndarray:
    """The chance given to each change of the song, in order, when the song's earlier changes are remembered: after the
    same chord, and with `two` after the same two chords. Nothing later in the song is read."""
    after: dict[tuple[int, int], np.ndarray] = defaultdict(lambda: np.zeros(SIZE))
    pair: dict[tuple[int, int, int], np.ndarray] = defaultdict(lambda: np.zeros(SIZE))
    out = []
    for m, run in song.runs:
        for i, (a, b) in enumerate(zip(run, run[1:], strict=False)):
            seen = after[m, a]
            guess = (seen + keep * p[m, a]) / (seen.sum() + keep)
            if two and i:
                more = pair[m, run[i - 1], a]
                guess = (more + keep * guess) / (more.sum() + keep)
                more[b] += 1
            out.append(guess[b])
            seen[b] += 1
    return np.array(out)


def memory(songs: list[Song]) -> None:
    sets = {"nothing known": (), "the key, the root's move, what settles": ("key", "root", "settles"),
            "all the rules, with the shape": ("key", "root", "settles", "shape")}
    found: dict[str, list[tuple[float, float, float]]] = defaultdict(list)
    again = []
    for learned, tried in halves(songs):
        for name, p in models(learned, "all", sets).items():
            for label, two in (("no memory", None), ("after the same chord", False), ("and the same two", True)):
                def bits(song: Song, keep: float, p=p, two=two) -> np.ndarray:
                    if two is None:
                        m, a, b = np.array(changes(song, "all")).T
                        return -np.log2(p[m, a, b])
                    return -np.log2(remembered(p, song, keep, two))
                keep = 0.0 if two is None else min(KEEP, key=lambda k: np.mean([bits(s, k).mean() for s in learned]))
                for song in tried:
                    every = changes(song, "all")
                    first = np.array([c not in every[:i] for i, c in enumerate(every)])
                    x = bits(song, keep)
                    found[f"{name:42}{label}"].append((x.mean(), x[first].mean(), x[~first].mean() if (~first).any() else np.nan))
        again += [1 - len(changes(s, "new")) / len(changes(s, "all")) for s in tried]
    print(f"\nThe song's own loop ({len(again)} songs; {np.mean(again):.0%} of a song's changes were played earlier in it)")
    print(f"{'':68}{'bits':>5}{'first time':>12}{'played before':>15}")
    for name, rows in found.items():
        x = np.array(rows)
        print(f"  {name:66}{x[:, 0].mean():5.2f}{x[:, 1].mean():12.2f}{np.nanmean(x[:, 2]):15.2f}")


# ---------- the method, on songs that follow a known rule ----------

def check() -> bool:
    """600 made-up songs whose next chord follows known weights: the fit must find them, and the rules explain all of it."""
    names, true = ("outside", "home", "fifth down"), np.array([-1.0, 1.0, 1.5])
    p = np.stack([chances(x @ true) for x in design(names)])
    draw = np.random.default_rng(0)
    songs = []
    for k in range(600):
        run = [int(draw.integers(SIZE))]
        while len(run) < 60:
            run.append(int(draw.choice(SIZE, p=p[k % 2, run[-1]])))
        songs.append(Song(str(k), "dev" if k % 4 < 2 else "holdout", "made up", [(k % 2, run)]))
    played = table(songs, "all") * 59 ** 0.5
    weights = [fit(played[m], design(names)[m]) for m in (0, 1)]
    near = all(np.abs(w - true).max() < 0.05 for w in weights)
    learned, tried = halves(songs)[0]
    best, ours = (score(q, tried, "all")[:, 0].mean() for q in (p, ruled(table(learned, "all"), names)))
    whole = [remembered(p, s, 1e12, True) for s in songs[:5]]   # a guess worth everything: memory changes nothing
    same = all(np.allclose(w, p[np.array(changes(s, "all")).T[0], np.array(changes(s, "all")).T[1], np.array(changes(s, "all")).T[2]]) for w, s in zip(whole, songs, strict=False))
    loop = Song("loop", "dev", "made up", [(0, [0, 1, 2, 3] * 10)])
    held = remembered(p, loop, 0.1, True)[-4:].min() > 0.95
    for name, ok in (("the weights come back", near), ("the rules found are as good as the true ones", ours - best < 0.01),
                     ("no memory when the guess is worth everything", same), ("a loop played ten times is expected", held)):
        print(f"{'ok  ' if ok else 'FAIL'} {name}")
    return near and ours - best < 0.01 and same and held


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--choco", type=Path, default=ROOT / "data" / "choco")
    for option in ("--misses", "--memory", "--styles", "--try", "--steps", "--orders", "--check"):
        ap.add_argument(option, action="store_true")
    args = ap.parse_args()
    if args.check:
        sys.exit(not check())
    songs = read_songs(args.choco)
    rock, pop = ([s for s in songs if s.style == style] for style in ("rock", "pop"))
    print(f"{len(songs)} songs: rock {len(rock)}, pop {len(pop)}")
    if args.misses:
        for view in ("all", "new"):
            print(f"\nWhat all the rules miss, {'every change' if view == 'all' else 'a change the first time its song plays it'}")
            misses(songs, view, ("key", "root", "settles", "shape"))
    if args.memory:
        memory(songs)
    if args.styles:
        for view in ("all", "new"):
            for sets in (FROM_NOTHING, ON_TOP):
                show(f"Learned from pop, tried on rock, {view}", [(pop, rock)], view, sets)
                show(f"Learned from rock, tried on pop, {view}", [(rock, pop)], view, sets)
    if getattr(args, "try"):
        for rule in TRIED:
            tried_out(songs, rule)
            print("\n  What is still missed, a change the first time its song plays it")
            misses(songs, "new", ("key", "root", "settles", "shape", *(r for r in TRIED[:TRIED.index(rule)] if r in KEPT), rule))
    if args.steps:
        single_steps(songs)
    if args.orders:
        orders(songs)
    if not (args.misses or args.memory or args.styles or args.steps or args.orders or getattr(args, "try")):
        for view, words in (("all", "Every change"), ("new", "A change the first time its song plays it")):
            show(f"{words}, from nothing", halves(songs), view, FROM_NOTHING)
            show(f"{words}, on top of how common each chord is", halves(songs), view, ON_TOP)
            homes(songs, view)


if __name__ == "__main__":
    main()
