"""How often each chord move is used: the changes between consecutive chords of chord charts, named and counted.

Method. Each chord of a chart is reduced to its major or minor triad: a seventh, a ninth, an added note or a bass
note is folded into the triad under it (C7, Cmaj9 and C/E are C; Am7 is Am). A chord that is neither breaks the
chain: sus, diminished, half-diminished, augmented, a power chord (C5, and Harte labels that leave the third out,
`maj(*3)` or `min(*b3)`), a chord of bare intervals (`(1,5)`), no chord (N) and an unknown one (X). A repeat of the
same triad is no change. Each change between two triads gets one name (hearsight/triads.py `move_between`, proved
in spec/lean/MusicSpec/MoveNames.lean): P, L, R, S, N, H or R′ when that move leads from the first to the second,
counted apart from a major and from a minor chord (R from major is C to Am, R from minor Am to C); else the two
written from C, the first moved to C ("C G", a fifth up; "Cm B♭"), grouped as fifths, steps, mediants (the same
kind a third apart), half steps, the tritone, and the five pairs of the other kind with no name. For each name: its
share of all the changes of a set, and how many of its songs hold it at least once.

Limits. A chart lists every bar, so a loop repeated eight times counts eight times, and a song built on one loop
weighs as much as its length; the number of songs holding a move is the measure that does not. A song is matched
across sets by its title and performers as written: the Rock Corpus names no performer for many songs, so a song
it shares with another set may be counted twice (once in each). Sevenths are
folded, so a blues's I7 to IV7 is a fifth down like C to F, and a chord that is only its notes (a riff, a
power-chord song) leaves gaps. The names are those of the 12-note clock. Harte labels are read by
hearsight/chordname.py `read_label`; a quality it does not know breaks the chain.

The public sets. ChoCo, the Chord Corpus (github.com/smashub/choco, CC BY 4.0), converts many chord datasets to
JAMS with Harte labels. Four of its partitions, about 45 MB in all, by git sparse checkout into data/ (git-ignored):

  git clone --depth 1 --filter=blob:none --sparse https://github.com/smashub/choco data/choco
  cd data/choco
  git sparse-checkout set partitions/billboard/choco partitions/isophonics/choco partitions/uspop2002/choco \\
      partitions/rock-corpus/choco

  partitions/billboard/choco/jams              McGill Billboard: 739 songs from the Billboard Hot 100, 1958-1991
                                               (its annotations CC0)
  partitions/isophonics/choco/jams             Isophonics: the Beatles, Queen, Carole King, Zweieck (218 left)
  partitions/uspop2002/choco/jams              USPop 2002 (187 left)
  partitions/rock-corpus/choco/jams-converted  the Rock Corpus of de Clercq and Temperley (176 left)

A song is counted once, in the first folder given that holds it (the same title and performers, in any case): the
numbers left are those after the sets before it in the order above. Each set's own licence is in its folder.

Chordonomicon (`chordonomicon FILE`): 666,000 songs' chords as their users wrote them, one CSV of 264 MB
(huggingface.co/datasets/ailsntua/Chordonomicon, `chordonomicon_v2.csv`, CC BY-NC 4.0: kept in data/, never
committed; Kantarelis et al., arXiv 2410.22046). No titles: a song is a row with its genre and decade, so the count
is given by `--by main_genre` (the default), `decade` or `rock_genre`, without examples. Its chords are written
'Csmin', 'A/Cs', 'Bbmaj7' (s a sharp), between section marks ('<verse_1>') that are skipped: a song is one chain.
User-entered charts are less sure than the musicians' annotations above.

The private songs (`songs`): the same count on their chords.json (the community source, section by section,
hearsight/chordfile.sections), printed only. Its results stay in the private notes, never in this repository.

The committed table (`--write FILE`, docs/move_counts.js): each row's share and songs for each set, the groups'
shares, the sets with their songs, changes and licences, as one line of JSON in a classic script (MOVE_COUNTS), read by
the theory guide's figure "Change a chord" (its songs overlay, docs/change.html) and checked against the guide's
"Heard in" tables by scripts/guide_page_test.py; `read_counts` reads it back. The file committed now holds only the
numbers published from an earlier run (PLAN.md, theory entry 8: every named move in the four sets, 16 other
rows and the groups in Billboard), marked partial: the data sets were not on the machine that wrote it. A run on
them with --write fills every row.

Usage:
  uv run scripts/move_count.py jams FOLDER [FOLDER ...] [--examples N] [--write docs/move_counts.js]
      one column per folder (named after its partition); --examples N lists, for each move, the N songs that use it
      most, with the first two chords as annotated and where the second is (seconds into the recording; bar.beat for
      the Rock Corpus, a set of scores)
  uv run scripts/move_count.py jams data/choco/partitions/billboard/choco/jams \\
      data/choco/partitions/isophonics/choco/jams data/choco/partitions/uspop2002/choco/jams \\
      data/choco/partitions/rock-corpus/choco/jams-converted --examples 40
  uv run scripts/move_count.py chordonomicon data/chordonomicon_v2.csv [--by main_genre|decade|rock_genre]
  uv run scripts/move_count.py songs [--examples N]
"""

import argparse
import csv
import json
import re
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from hearsight import chordfile, chordname, songs, triads  # noqa: E402
from hearsight.pitch import FLAT_NAMES, Interval, PitchClass, between  # noqa: E402
from hearsight.triads import Triad  # noqa: E402

# The annotations read: ChoCo writes Harte labels under "chord", and under "chord_harte" where it converted them
NAMESPACES = ("chord", "chord_harte")
# The root's move between two chords of the same kind, by its distance up, and the group it is in (the 12-note
# clock's distances)
SAME_KIND = {7: ("fifths", "a fifth up"), 5: ("fifths", "a fifth down"), 2: ("steps", "a whole step up"),
             10: ("steps", "a whole step down"), 4: ("mediants", "a major third up"),
             8: ("mediants", "a major third down"), 3: ("mediants", "a minor third up"),
             9: ("mediants", "a minor third down"), 1: ("half steps", "a half step up"),
             11: ("half steps", "a half step down"), 6: ("tritone", "a tritone")}
GROUPS = ["named moves", "fifths", "steps", "mediants", "half steps", "tritone", "other kind, no name"]
# The committed table, and the sets it is made from: each partition's title and the licence of its annotations as
# known here (ChoCo itself is CC BY 4.0; a set's own licence is in its ChoCo folder)
COUNTS_FILE = ROOT / "docs" / "move_counts.js"
COUNTS_VAR = "var MOVE_COUNTS = "
SETS = {"billboard": ("McGill Billboard", "CC0 (its annotations)"), "isophonics": ("Isophonics", None),
        "uspop2002": ("USPop 2002", None), "rock-corpus": ("Rock Corpus", None)}


def triad_of_label(label: str) -> Triad | None:
    """The major or minor triad of a Harte label, None for any other chord: 'C:maj7', 'C:7(#9)' and 'C' are C;
    'A:min7/b3' is Am; 'C:maj(*3)' (the third left out: a power chord), 'C:sus4', 'C:hdim7', 'C:5', 'C:(1,5)' and
'N' are None, and so is a label that is not in Harte's notation (some converted sets keep a few as written)."""
    try:
        c = chordname.read_label(label)
    except ValueError:
        return None
    if c is None:
        return None
    base, _, extra = c.quality.partition("(")
    left_out = extra.rstrip(")").split(",")
    if "*3" in left_out or "*b3" in left_out or "b5" in left_out:
        return None
    if base.startswith("min"):
        return Triad(c.root, False)
    if base.startswith("maj") or base in ("7", "9", "11", "13"):
        return Triad(c.root, True)
    return None


def triad_of_name(name: str) -> Triad | None:
    """The major or minor triad of a chord name as a chart writes it ('Am7' is Am, 'C/E' C), None for another."""
    c = chordname.read(name)
    if c is None or c.kind not in ("maj", "min"):
        return None
    return Triad(c.root, c.kind == "maj")


_CHORDONOMICON = re.compile(r"([A-G])(s(?!us)|b)?([^/]*)(?:/([A-G])(s|b)?)?")


def triad_of_chordonomicon(token: str) -> Triad | None:
    """The major or minor triad of a Chordonomicon chord ('Csmin7' is C♯m, 'A/Cs' A, 'Asus4' and 'Cno3d' None)."""
    m = _CHORDONOMICON.fullmatch(token)
    if not m or "no3" in m.group(3):
        return None
    return triad_of_name(m.group(1) + {"s": "#", "b": "b", None: ""}[m.group(2)] + m.group(3))


def row(a: Triad, b: Triad) -> str:
    """The row a change is counted in: the move's letter and where it starts ('R from major'), else its name."""
    name = triads.move_between(a, b)
    if name in triads.NAMED:
        return f"{name} from {'major' if a.major else 'minor'}"
    return name


def rows() -> list[tuple[str, str, str]]:
    """Every row, in the order printed: (row, group, in words). The 46 changes between two different triads, by
    their names from C and from Cm."""
    out = []
    for major in (True, False):
        a = Triad(PitchClass(0), major)
        for b in triads.TRIADS:
            if b == a:
                continue
            name, step = triads.move_between(a, b), between(a.root, b.root)
            written = f"C{'' if major else 'm'} {FLAT_NAMES[step]}{'' if b.major else 'm'}"
            if name in triads.NAMED:
                out.append((row(a, b), "named moves", written))
            elif a.major == b.major:
                group, words = SAME_KIND[step]
                out.append((name, group, f"{'major' if major else 'minor'}, {words}"))
            else:
                out.append((name, "other kind, no name", f"to the {'minor' if major else 'major'} {words_of(step)}"))
    named_order = [f"{k} from {d}" for k in triads.NAMED for d in ("major", "minor")]
    return sorted(out, key=lambda r: (GROUPS.index(r[1]), named_order.index(r[0]) if r[0] in named_order else 0,
                                      r[0].startswith("Cm"), r[0]))


def words_of(step: Interval) -> str:
    """A root's move in words: 'a whole step up'."""
    return SAME_KIND[step][1]


@dataclass
class Tally:
    """One set's count: changes per row, songs holding each row, and each song's own count and first change."""
    songs: int = 0
    changes: Counter[str] = field(default_factory=Counter)
    holding: Counter[str] = field(default_factory=Counter)
    examples: dict[str, list[tuple[int, str, str]]] = field(default_factory=lambda: defaultdict(list))


def add_song(tally: Tally, song: str, chains: list[list[tuple[Triad | None, str, str]]]):
    """Count one song's chains of (triad or None, the label as written, where it is: "at 12 s", "at bar 3.1")."""
    own: Counter[str] = Counter()
    first: dict[str, str] = {}
    for chain in chains:
        prev: tuple[Triad | None, str, str] | None = None
        for t, label, at in chain:
            if t is not None and prev is not None and prev[0] is not None and t != prev[0]:
                r = row(prev[0], t)
                own[r] += 1
                first.setdefault(r, f"{prev[1]} > {label} {at}")
            prev = (t, label, at)
    tally.songs += 1
    tally.changes.update(own)
    for r, n in own.items():
        tally.holding[r] += 1
        tally.examples[r].append((n, song, first[r]))


def read_jams(folders: list[Path]) -> dict[str, Tally]:
    """A tally per folder, each song once: in the first folder that holds its title and performers."""
    seen: set[tuple[str, tuple[str, ...]]] = set()
    out: dict[str, Tally] = {}
    for folder in folders:
        name = folder.parts[-3] if len(folder.parts) >= 3 and folder.parts[-2] == "choco" else folder.name
        tally = out.setdefault(name, Tally())
        for f in sorted(folder.glob("*.jams")):
            j = json.loads(f.read_text(encoding="utf-8"))
            meta, who = j.get("file_metadata", {}), j.get("sandbox", {}).get("performers", []) or []
            # a file without a title is its own song
            key = (str(meta.get("title") or f.stem).lower(), tuple(str(p).lower() for p in who))
            ann = next((a for a in j["annotations"] if a["namespace"] in NAMESPACES), None)
            if ann is None or key in seen:
                continue
            seen.add(key)
            song = f"{meta.get('title') or f.stem} ({', '.join(map(str, who))})"
            # an audio partition's times are seconds, a score's (the Rock Corpus) bar.beat
            score = j.get("sandbox", {}).get("type") == "score"
            add_song(tally, song, [[(triad_of_label(o["value"]), o["value"],
                                     f"at bar {o['time']}" if score else f"at {float(o['time']):.0f} s") for o in ann["data"]]])
    return out


def read_chordonomicon(file: Path, by: str) -> dict[str, Tally]:
    """A tally per value of the column `by` (a song without one under "none"), each row a song and one chain."""
    out: dict[str, Tally] = {}
    csv.field_size_limit(10 ** 9)
    with open(file, encoding="utf-8", newline="") as f:
        for line in csv.DictReader(f):
            group = (line.get(by) or "none").removesuffix(".0")
            chain = [(triad_of_chordonomicon(c), c, "") for c in line["chords"].split() if not c.startswith("<")]
            add_song(out.setdefault(group, Tally()), line["id"], [chain])
    return dict(sorted(out.items(), key=lambda kv: (kv[0] == "none", kv[0] if by == "decade" else -kv[1].songs)))


def read_songs() -> dict[str, Tally]:
    """The private songs' chords.json, the community source, each section a chain."""
    tally = Tally()
    for folder in songs.need():
        sections = chordfile.sections(folder)
        if sections:
            add_song(tally, folder.name, [[(triad_of_name(c["name"]), c["name"], f"in {s.get('name', 'a section')}") for c in s["chords"]]
                                          for s in sections])
    return {"songs": tally}


def show(tallies: dict[str, Tally], examples: int):
    """The table, by group (each group's share on its line), then the examples of each row."""
    w, left = 22, 49
    share = lambda t, n: 100 * n / max(1, sum(t.changes.values()))  # noqa: E731
    print("Changes between two major or minor triads: the share of all changes, and the songs holding the move")
    print(" " * left + "".join(f"{name:>{w}s}" for name in tallies))
    print(" " * left + "".join(f"{f'{t.songs} songs':>{w}s}" for t in tallies.values()))
    print(" " * left + "".join(f"{f'{sum(t.changes.values())} changes':>{w}s}" for t in tallies.values()))
    group = None
    for r, g, words in rows():
        if g != group:
            totals = [share(t, sum(t.changes[x] for x, gx, _ in rows() if gx == g)) for t in tallies.values()]
            print((f"\n{g:{left}s}" + "".join(f"{s:>12.1f}%" + " " * (w - 13) for s in totals)).rstrip())
            group = g
        cells = "".join(f"{share(t, t.changes[r]):>12.2f}%{t.holding[r]:>{w - 13}d}" for t in tallies.values())
        print(f"  {r:14s} {words:32s}{cells}")
    if examples:
        for r, _, words in rows():
            found = sorted(((n, song, first, name) for name, t in tallies.items() for n, song, first in t.examples[r]),
                           key=lambda x: (-x[0], x[1]))
            print(f"\n## {r} ({words}): {len(found)} songs")
            for n, song, first, name in found[:examples]:
                print(f"  {n:4d}x  {song}  {first}  [{name}]")


def counts_data(tallies: dict[str, Tally]) -> dict:
    """The committed table from a run: the sets (title, songs, changes, licence), each row's [share in percent, songs
    holding it] per set, each group's share per set."""
    total = {name: max(1, sum(t.changes.values())) for name, t in tallies.items()}
    rows_out = {r: {name: [round(100 * t.changes[r] / total[name], 2), t.holding[r]] for name, t in tallies.items()}
                for r, _, _ in rows()}
    groups = {g: {name: round(100 * sum(t.changes[r] for r, gr, _ in rows() if gr == g) / total[name], 1)
                  for name, t in tallies.items()} for g in GROUPS}
    sets = [{"id": name, "title": SETS.get(name, (name, None))[0], "songs": t.songs, "changes": sum(t.changes.values()),
             "licence": SETS.get(name, (name, None))[1]} for name, t in tallies.items()]
    return {"partial": False, "source": "ChoCo, the Chord Corpus (github.com/smashub/choco, CC BY 4.0)",
            "sets": sets, "rows": rows_out, "groups": groups}


def write_counts(path: Path, data: dict) -> None:
    """The table as a classic script: a comment saying what it is, then MOVE_COUNTS as one line of JSON."""
    head = ("/* How often each change between two major or minor chords comes in open sets of chord charts, written by\n"
            "   scripts/move_count.py --write (its docstring says how). rows: the change as move_count.row names it (\"R from\n"
            "   major\", \"C G\"), then for each set [share of all its changes in percent, songs holding it]; groups: each group's\n"
            "   share; sets: title, songs, changes, licence. How often, not how good: a rare move is not a wrong one. */\n")
    path.write_text(head + COUNTS_VAR + json.dumps(data, ensure_ascii=False, separators=(",", ":")) + ";\n", encoding="utf-8")


def read_counts(path: Path = COUNTS_FILE) -> dict:
    """The committed table back (write_counts' MOVE_COUNTS)."""
    line = next(x for x in path.read_text(encoding="utf-8").splitlines() if x.startswith(COUNTS_VAR))
    return json.loads(line[len(COUNTS_VAR):].rstrip(";"))


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("source", choices=["jams", "chordonomicon", "songs"])
    ap.add_argument("folders", nargs="*", type=Path,
                    help="jams: folders of JAMS files, one column each; chordonomicon: its CSV file")
    ap.add_argument("--by", default="main_genre", choices=["main_genre", "decade", "rock_genre"],
                    help="chordonomicon: the column that makes the table's columns")
    ap.add_argument("--examples", type=int, default=0, help="the songs that use each move most, this many")
    ap.add_argument("--write", type=Path, help="jams: also write the table for the guide (docs/move_counts.js)")
    args = ap.parse_args()
    if args.source == "jams":
        if not args.folders:
            ap.error("jams needs at least one folder")
        tallies = read_jams(args.folders)
    elif args.source == "chordonomicon":
        if len(args.folders) != 1:
            ap.error("chordonomicon needs its CSV file")
        tallies = read_chordonomicon(args.folders[0], args.by)
        args.examples = 0  # its songs have no titles
    else:
        tallies = read_songs()
    show(tallies, args.examples)
    if args.write:
        if args.source != "jams":
            ap.error("--write takes the jams sets only")
        write_counts(args.write, counts_data(tallies))
        print(f"\nwritten: {args.write}")


if __name__ == "__main__":
    main()
