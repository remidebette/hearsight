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

Limits: those of schemas.py; the sets say nothing of the genre, so there is no count for soul, funk or neo soul.

Usage:
  uv run scripts/next_count.py [--choco DIR] [--write] [C Am ...]
      --write     both files from the sets (then theory_snapshot.py --accept)
      C Am ...    what follows these chords in C major, for each set
"""

import argparse
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
import keypath_eval  # noqa: E402
from hearsight import schemas  # noqa: E402
from hearsight.chordname import read  # noqa: E402
from hearsight.pitch import Interval, PitchClass, between  # noqa: E402

DATA = ROOT / "hearsight" / "next_data.py"
PAGE = ROOT / "docs" / "next_counts.js"
SETS = {"rock": ("rock-corpus", "jams-converted"), "pop": ("billboard", "jams")}
HEAD = '''"""How many songs go from a chord, or two in a row, to each next one: written by scripts/next_count.py (which says how),
read by hearsight/schemas.py. NEXT_COUNTS[set][kind of home][the chords before]: the songs that go on from there, and those
that go to each chord. Numerals above the home note; "I5" is a root, whatever the chord on it. {songs}.

Counted from ChoCo (J. de Berardinis et al., Scientific Data 10, 2023, CC BY 4.0): the Rock Corpus (T. de Clercq and
D. Temperley, 2011) and McGill Billboard (J. A. Burgoyne, J. Wild and I. Fujinaga, 2011).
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


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("chords", nargs="*")
    ap.add_argument("--choco", type=Path, default=ROOT / "data" / "choco")
    ap.add_argument("--write", action="store_true")
    args = ap.parse_args()
    if not (args.choco / "partitions").is_dir():
        sys.exit(f"no ChoCo in {args.choco}: scripts/move_count.py says how to fetch it")
    sets = {name: songs_of(args.choco, *where) for name, where in SETS.items()}
    titles = {title for title, _ in sets["rock"]}
    sets["both"] = {**sets["rock"], **{k: v for k, v in sets["pop"].items() if k[0] not in titles}}
    counts = {name: schemas.count_next({"/".join(k): v for k, v in songs.items()}) for name, songs in sets.items()}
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
