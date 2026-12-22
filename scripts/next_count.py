"""Which chord songs go to next: the counts behind the sketchpad's Where songs go next (hearsight/schemas.py), from
public chord charts, written to hearsight/next_data.py and, for the page, docs/next_counts.js.

Each chord is reduced to its triad and written above the home note the set gives at that moment; a chord with no triad
(sus, power chord, no chord) and a change of home break the song in two runs. The home is minor when its minor chord is
played longer than its major one in the song, and a run round a home whose own chord is never played, or played as long
both ways, is left out. What is counted is schemas.count_next: songs, not times.

The sets, from ChoCo, the Chord Corpus (github.com/smashub/choco, CC BY 4.0; J. de Berardinis et al., Scientific Data 10,
2023), fetched into data/ as scripts/move_count.py says (git-ignored; only the counts are committed):
  rock   the Rock Corpus (T. de Clercq and D. Temperley, Popular Music 30(1), 2011), its chords and home by the ear of
         one of its authors
  pop    McGill Billboard (J. A. Burgoyne, J. Wild and I. Fujinaga, ISMIR 2011), songs of the Hot 100, 1958-1991, CC0
  both   the two together, a song found in both (the same title, whoever plays it) counted from the Rock Corpus
A song listed twice in a set (title and performer) is read once.

  soul, neo soul, blues   Chordonomicon (S. Kantarelis et al., arXiv 2410.22046, 2024; CC BY-NC 4.0, so these counts too):
         charts written by users, with genres, which are the artist's and not the song's (STYLE_OF). Its authors have taken
         it down for now (github.com/spyroskantarelis/chordonomicon, seen 2026-12-22); read here from a copy
         (huggingface.co/datasets/Musictheory94/Chordonomicon, one CSV of 264 MB, its SHA-256 below) kept in
         data/chordonomicon/ and never committed. A song (its Spotify number, else its artist and chords) is read once.

Chordonomicon gives no home note: it is guessed (HomeGuess). From the songs of the first two sets that keep one home, the
model learns how often each chord comes, and comes after each other one, above a major and a minor home; the home of a
song is the one of the 24 under which its chords are the likeliest. `--check` tests it on those songs, each half guessed
by a model that learned the other, and what the wrong guesses do to the counts.

Limits: those of schemas.py. One home a song in Chordonomicon; what the guess learned from rock and chart songs may pull
soul's homes their way; users' charts are less sure than the two annotated sets.

Usage:
  uv run scripts/next_count.py [--choco DIR] [--chordonomicon FILE] [--write] [--check] [C Am ...]
      --write     both files from the sets (then theory_snapshot.py --accept)
      --check     how good the guessed homes are, and the counts made with them
      C Am ...    what follows these chords in C major, for each set
"""

import argparse
import csv
import hashlib
import json
import math
import re
import sys
from collections import Counter, defaultdict
from functools import cache
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
import keypath_eval  # noqa: E402
from hearsight import moves, schemas  # noqa: E402
from hearsight.chordname import read  # noqa: E402
from hearsight.pitch import Interval, PitchClass, between  # noqa: E402

DATA = ROOT / "hearsight" / "next_data.py"
PAGE = ROOT / "docs" / "next_counts.js"
COPY_SHA = "9d2f4ccdc876a4e816712f128e4772b2af558c2a2923cce5be3a0364fbad9a8d"
SETS = {"rock": ("rock-corpus", "jams-converted"), "pop": ("billboard", "jams")}
HEAD = '''"""How many songs go from a chord, or two in a row, to each next one: written by scripts/next_count.py (which says how),
read by hearsight/schemas.py. NEXT_COUNTS[set][kind of home][the chords before]: the songs that go on from there, and those
that go to each chord. Numerals above the home note; "I5" is a root, whatever the chord on it. {songs}.

rock, pop, both: from ChoCo (J. de Berardinis et al., Scientific Data 10, 2023, CC BY 4.0): the Rock Corpus (T. de Clercq
and D. Temperley, 2011) and McGill Billboard (J. A. Burgoyne, J. Wild and I. Fujinaga, 2011). soul, neo soul, blues: from
Chordonomicon (S. Kantarelis et al., arXiv 2410.22046, 2024), CC BY-NC 4.0: these counts are not for commercial use; the
homes are guessed.
"""

NEXT_COUNTS: dict[str, dict[str, dict[str, tuple[int, dict[str, int]]]]] = {{
'''


def plain(text) -> str:
    """A title or a name to compare: letters and digits alone, what is in brackets left out."""
    return re.sub(r"[^a-z0-9]", "", re.sub(r"\\(.*?\\)", "", str(text).lower()))


def runs(song: keypath_eval.Song) -> list[tuple[bool, list[schemas.Heard]]]:
    """A song's runs of chords above one home, each with whether that home is minor (the module docstring)."""
    out: list[tuple[PitchClass, list[schemas.Heard]]] = []
    length: dict[tuple[PitchClass, schemas.Heard], float] = defaultdict(float)
    home, fresh = None, True
    for h, label in zip(song.chords, song.labels, strict=True):
        if h.triad is None or label is None:
            fresh = True
            continue
        x = (between(PitchClass(label.tonic), PitchClass(h.triad[0])), h.triad[1])
        length[label.tonic, x] += h.beats
        if fresh or label.tonic != home:
            out.append((label.tonic, []))
            home, fresh = label.tonic, False
        out[-1][1].append(x)
    major, minor = ({t: length[t, (Interval(0), kind)] for t, _ in out} for kind in ("maj", "min"))
    return [(minor[t] > major[t], cs) for t, cs in out if minor[t] != major[t]]


def songs_of(choco: Path, partition: str, folder: str) -> dict[tuple[str, str], list[tuple[bool, list[schemas.Heard]]]]:
    """{(title, performer): its runs} for a partition, each song once."""
    out = {}
    for f in keypath_eval.choco_files(choco / "partitions" / partition / "choco" / folder, partition):
        meta = json.loads(f.read_text(encoding="utf-8"))["file_metadata"]
        name = (plain(meta["title"]), plain(meta.get("artist")))
        song = None if name in out else keypath_eval.choco(f)
        if song is not None:
            out[name] = runs(song)
    return out


# ---------- a set with no home note: Chordonomicon ----------

Triads = list[tuple[PitchClass, schemas.ThirdFamily]]
SOUL = {"soul", "classic soul", "southern soul", "memphis soul", "motown", "motown soul", "philly soul", "northern soul", "chicago soul",
        "soul blues", "retro soul", "british soul", "funk", "p funk", "modern funk", "jazz funk", "disco funk", "quiet storm"}
# Which songs a style counts, by their artist's genres; `rocks`: a genre of rock, metal or punk among them
STYLE_OF = {"soul": lambda g, rocks: bool(g & SOUL) and "neo soul" not in g and not rocks,
            "neo soul": lambda g, rocks: "neo soul" in g,
            "blues": lambda g, rocks: any(x.endswith("blues") for x in g) and not rocks}
_TOKEN = re.compile(r"([A-G])([sb])?(.*)")


@cache
def triad_of(token: str) -> tuple[PitchClass, schemas.ThirdFamily] | None:
    """The triad under a Chordonomicon chord ('Csmin7' is C♯m, 'A/Cs' A), or None: no third ('Ano3d', 'Asus4'), not read."""
    m = _TOKEN.fullmatch(token)
    name = read(m[1] + {"s": "#", "b": "b", None: ""}[m[2]] + m[3]) if m and "no3" not in m[3] else None
    quality = moves.name_quality(name) if name else None
    family = schemas.third_family(quality) if quality is not None else "open"
    return None if name is None or family == "open" else (name.root, family)


class HomeGuess:
    """Which home a song's triads have (the module docstring): learned from [(home, whether it is minor, triads)]. Each
    song weighs the square root of its length, a chord after another is smoothed by how often the chord comes at all (as
    if seen PULL times), an unseen chord counts as SMALL: our choices."""
    PULL, SMALL = 3, 0.3

    def __init__(self, songs) -> None:
        self.chords, self.after, self.songs = (Counter(), Counter()), (defaultdict(Counter), defaultdict(Counter)), Counter()
        for home, minor, triads in songs:
            self.songs[minor] += 1
            for before, x in self.steps(home, triads):
                self.chords[minor][x] += len(triads) ** -0.5
                self.after[minor][before][x] += len(triads) ** -0.5
        self.known = cache(self._known)

    @staticmethod
    def steps(home, triads):
        above = [(between(home, root), family) for root, family in triads]
        return zip(["start", *above], [*above, "end"])

    def _known(self, minor, before, x) -> float:
        chords, after = self.chords[minor], self.after[minor][before]
        share = (chords[x] + self.SMALL) / (chords.total() + self.SMALL * (len(NOTES) * 3 + 1))
        return math.log((after[x] + self.PULL * share) / (after.total() + self.PULL))

    def __call__(self, triads: Triads) -> tuple[PitchClass, bool]:
        return max(((home, minor) for home in NOTES for minor in (False, True)), key=lambda h: math.log(self.songs[h[1]])
                   + sum(self.known(h[1], before, x) for before, x in self.steps(h[0], triads)))


NOTES = [PitchClass(n) for n in range(12)]


def one_home(choco: Path) -> list[tuple[str, str, PitchClass, bool, Triads]]:
    """The songs of the two ChoCo sets with one home: (name, half of ChoCo, home, whether it is minor, triads)."""
    out = {}
    for partition, folder in SETS.values():
        for f in keypath_eval.choco_files(choco / "partitions" / partition / "choco" / folder, partition):
            meta, song = json.loads(f.read_text(encoding="utf-8"))["file_metadata"], keypath_eval.choco(f)
            name = f"{plain(meta['title'])}/{plain(meta.get('artist'))}"
            kinds = {minor for minor, _ in runs(song)} if song else set()
            homes = {label.tonic for label in song.labels if label} if song else set()
            if name in out or len(homes) != 1 or len(kinds) != 1:
                continue
            triads = schemas._once([h.triad for h in song.chords if h.triad is not None])
            if len(set(triads)) > 1:
                out[name] = name, keypath_eval.choco_half(f), PitchClass(homes.pop()), kinds.pop(), triads
    return list(out.values())


def chordonomicon(file: Path, guess: HomeGuess) -> dict[str, dict[str, list]]:
    """{style: {song: its runs above the home guessed}} of STYLE_OF."""
    csv.field_size_limit(10**9)
    out: dict[str, dict[str, list]] = {style: {} for style in STYLE_OF}
    seen = set()
    with file.open(encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            genres = set(re.findall(r"'([^']*)'", row["genres"]))
            rocks = any(g.split()[-1:] in (["rock"], ["metal"], ["punk"]) for g in genres)
            styles = [s for s, holds in STYLE_OF.items() if holds(genres, rocks)]
            song = row["spotify_song_id"] or (row["artist_id"], row["chords"])
            if not styles or song in seen:
                continue
            seen.add(song)
            parts: list[Triads] = [[]]
            for token in row["chords"].split():
                if not token.startswith("<"):   # a section's name: the song goes on
                    x = triad_of(token)
                    parts = [*parts, []] if x is None else [*parts[:-1], [*parts[-1], x]]
            triads = schemas._once([x for part in parts for x in part])
            if len(set(triads)) < 2:
                continue
            home, minor = guess(triads)
            for style in styles:
                out[style][row["id"]] = [(minor, [(between(home, root), family) for root, family in part]) for part in parts if part]
    return out


def agreement(a, b, kind: str, among: int = 20) -> str:
    """How alike two tables are after the chords that at least `among` songs of the first play (not the roots alone)."""
    rows = [(to, n, b[kind][ctx]) for ctx, (n, to) in a[kind].items() if n >= among and "5" not in ctx and ctx in b[kind]]
    first = sum(next(iter(x)) == next(iter(y)) for x, _, (_, y) in rows)
    three = sum(len(set(list(x)[:3]) & set(list(y)[:3])) / min(3, len(x)) for x, _, (_, y) in rows)
    return f"{kind}: after {len(rows)} chords or pairs, the same first {100 * first / len(rows):.0f}%, the first three shared {100 * three / len(rows):.0f}%"


def check(known) -> None:
    """The guess on songs whose home is known, and the counts made with the guessed homes against the true ones."""
    guessers = {half: HomeGuess([(h, m, t) for _, side, h, m, t in known if side != half]) for half in ("dev", "holdout")}
    guessed = [(name, *guessers[half](triads), triads) for name, half, _, _, triads in known]
    right = [(g[1] == k[2], g[1:3] == k[2:4]) for g, k in zip(guessed, known, strict=True)]
    print(f"the home guessed on {len(known)} songs: the note {100 * sum(a for a, _ in right) / len(right):.1f}%, with major or minor {100 * sum(b for _, b in right) / len(right):.1f}%")

    def counted(songs):
        return schemas.count_next({name: [(minor, [(between(home, r), f) for r, f in triads])] for name, home, minor, triads in songs})
    true = [(name, home, minor, triads) for name, _, home, minor, triads in known]
    halves = [counted([x for x in true if hashlib.sha256(x[0].encode()).digest()[1] % 2 == k]) for k in (0, 1)]
    for kind in ("major", "minor"):
        print(f"  the counts with the homes guessed, against the true ones, {agreement(counted(true), counted(guessed), kind)}")
    print(f"  for scale, one half of the songs against the other, true homes, {agreement(*halves, 'major')}")


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("chords", nargs="*")
    ap.add_argument("--choco", type=Path, default=ROOT / "data" / "choco")
    ap.add_argument("--chordonomicon", type=Path, default=ROOT / "data" / "chordonomicon" / "chordonomicon_v2.csv")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--write", action="store_true")
    args = ap.parse_args()
    if not (args.choco / "partitions").is_dir():
        sys.exit(f"no ChoCo in {args.choco}: scripts/move_count.py says how to fetch it")
    sets = {name: songs_of(args.choco, *where) for name, where in SETS.items()}
    titles = {title for title, _ in sets["rock"]}
    sets["both"] = {**sets["rock"], **{k: v for k, v in sets["pop"].items() if k[0] not in titles}}
    known = one_home(args.choco)
    if args.check:
        check(known)
    if not args.chordonomicon.exists():
        sys.exit(f"no Chordonomicon in {args.chordonomicon} (the docstring says where it was)")
    if hashlib.sha256(args.chordonomicon.read_bytes()).hexdigest() != COPY_SHA:
        print("note: not the copy these counts were made from (another SHA-256)")
    sets.update(chordonomicon(args.chordonomicon, HomeGuess([(h, m, t) for _, _, h, m, t in known])))
    counts = {name: schemas.count_next({k if isinstance(k, str) else "/".join(k): v for k, v in songs.items()}) for name, songs in sets.items()}
    said = ", ".join(f"{name}: {len(songs)} songs" for name, songs in sets.items())
    print(said)
    if args.chords:
        words = [schemas.word_of((between(PitchClass(0), c.root), schemas.third_family(c.quality))) for c in map(read, args.chords) if c]
        for name in counts:
            among, to = counts[name]["major"].get(" ".join(words), (0, {}))
            print(f"{name}: {among} songs go on from {' '.join(words)}: " + ", ".join(f"{w} {n}" for w, n in to.items()))
    if args.write:
        body = "".join(f"    {json.dumps(name)}: {{\n" + "".join(f"        {json.dumps(kind)}: {{\n" + "".join(
            f"            {json.dumps(before, ensure_ascii=False)}: ({among}, {json.dumps(to, ensure_ascii=False)}),\n"
            for before, (among, to) in rows.items()) + "        },\n" for kind, rows in kinds.items()) + "    },\n" for name, kinds in counts.items())
        DATA.write_text(HEAD.format(songs=said) + body + "}\n", encoding="utf-8")
        PAGE.write_text("/* " + HEAD.split('"""')[1].format(songs=said).replace("NEXT_COUNTS[set]", "NEXT_COUNTS (hearsight/next_data.py)[set]")
                        + "*/\nvar NEXT_COUNTS = " + json.dumps(counts, ensure_ascii=False, separators=(",", ":")) + ";\n", encoding="utf-8")
        print(f"wrote {PAGE.relative_to(ROOT)} and {DATA.relative_to(ROOT)}: {sum(len(r) for k in counts.values() for r in k.values())} rows, {DATA.stat().st_size // 1024} KB")


if __name__ == "__main__":
    main()
