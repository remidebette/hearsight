"""Where the data lives: the public downloads in data/, the private folder apart.

The repository can go public; its data (never committed) is in two parts:

  DATA      ROOT/data: what anyone can download or make again (weights, datasets, sounds, renders: README, Setup)
  PRIVATE   the private folder: the real test songs and everything that names or scores them
    SONGS          songs/<song>/       one folder per real song (hearsight/songs.py)
    NOTES          notes/              the local notes on the real songs' results
    RESULTS        results/            the results store (hearsight/results.py), the experiments, the listening verdicts
    PRIVATE_TERMS  private_terms.txt   what the commit guard keeps out besides the song names (scripts/commit_guard.py)
    BOOKS          books/              books kept locally (their files are never committed)
    OUT            out/                what the tools make from the real songs: listening files, scan reports,
                                       renders of their scores, model outputs on their captures, the scorecard's
                                       page and logs

OUT is PRIVATE/out when the private folder is set (configured()), else ROOT/out, so a public clone keeps everything
in out/ as before. ROOT/out keeps what names no real song: the spec's tables, the snapshots, the planted mistakes'
copies, the made-up band songs' outputs. A tool that reads the real songs writes under OUT, never ROOT/out.

PRIVATE is, in this order (HOW says which):
  "env"      the environment variable HEARSIGHT_PRIVATE;
  "file"     else the first line of .hearsight-private at the repository root (git-ignored). A git worktree without
             one reads its main checkout's, found from the worktree's .git file (git isn't run);
  "default"  else ROOT/data, the layout from before the split, and a public clone's.
A relative path is taken from the root that holds the setting. Under Linux (WSL) a Windows path, C:\\x, is read as
/mnt/c/x, so one setting serves both sides. The docs and usage lines write the private folder `<private>`.

The private folder is optional. Without songs, a tool that needs them stops with one line (need_songs) and one that
lists them lists none; the quick checks, the guides, the live page and the made-up songs (scripts/demo_songs.py, and
the --rendered tests on them) work without it.

Usage:
  uv run python -m hearsight.paths
      each path, how it was set and whether it exists, then counts (song folders, results rows, private terms):
      tab-separated, and never a song's name (the output can end up in logs)

Standard library only: imported from every environment.
"""

import gzip
import os
import re
import sys
from collections.abc import Mapping
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
ENV = "HEARSIGHT_PRIVATE"
SETTING = ".hearsight-private"


def native(text: str) -> str:
    """A path as this system writes it: under Linux, a Windows path C:\\x as WSL mounts it, /mnt/c/x."""
    if os.name != "nt" and re.match(r"^[A-Za-z]:[\\/]", text):
        return "/mnt/" + text[0].lower() + text[2:].replace("\\", "/")
    return text


def main_checkout(root: Path) -> Path | None:
    """The main checkout of a git worktree at `root` (None when `root` is not a worktree), from the gitdir line of
    its .git file and the commondir file there, as git finds it."""
    dotgit = root / ".git"
    if not dotgit.is_file():
        return None
    line = dotgit.read_text(encoding="utf-8").strip()
    if not line.startswith("gitdir:"):
        return None
    gitdir = root / native(line[len("gitdir:"):].strip())   # an absolute gitdir replaces root
    common = gitdir / "commondir"
    if common.is_file():
        return (gitdir / native(common.read_text(encoding="utf-8").strip())).resolve().parent
    return gitdir.parent.parent.parent   # <main>/.git/worktrees/<name>


def resolve(root: Path = ROOT, environ: Mapping[str, str] = os.environ) -> tuple[Path, str, Path | None]:
    """(the private folder, how it was set: "env", "file" or "default", the setting file read or None)."""
    value = environ.get(ENV, "").strip()
    if value:
        return root / native(value), "env", None
    for base in (root, main_checkout(root)):
        setting = base / SETTING if base else None
        if base and setting and setting.is_file():
            lines = [x.strip() for x in setting.read_text(encoding="utf-8-sig").splitlines() if x.strip()]
            if lines:
                return base / native(lines[0]), "file", setting
    return DATA, "default", None


PRIVATE, HOW, SETTING_FILE = resolve()
PRIVATE = PRIVATE.resolve()
SONGS = (PRIVATE / "songs").resolve()   # a worktree's data/songs may link to the main checkout's
NOTES = PRIVATE / "notes"
RESULTS = PRIVATE / "results"
PRIVATE_TERMS = PRIVATE / "private_terms.txt"
BOOKS = PRIVATE / "books"


def configured() -> bool:
    """Whether the private folder was set on purpose (HEARSIGHT_PRIVATE or .hearsight-private)."""
    return HOW != "default"


OUT = PRIVATE / "out" if configured() else ROOT / "out"


def no_songs(songs: Path = SONGS) -> str:
    """The one line a tool that needs the real songs stops with when there are none."""
    return (f"No private songs folder ({songs}): set {ENV} to the private folder (README, The private folder), "
            "or make the made-up songs with scripts/demo_songs.py, which study mode and the --rendered tests read")


def song_folders(songs: Path = SONGS) -> list[Path]:
    """Every song folder, by name; none without a songs/ folder (a public clone)."""
    return sorted((d for d in songs.iterdir() if d.is_dir()), key=lambda d: d.name) if songs.is_dir() else []


def need_songs(songs: Path = SONGS) -> list[Path]:
    """song_folders(), or a stop with no_songs()'s line when there is no songs/ folder."""
    if not songs.is_dir():
        raise SystemExit(no_songs(songs))
    return song_folders(songs)


def counts() -> dict[str, int]:
    """Song folders, results rows and private terms: sizes only, for a log."""
    results = RESULTS / "results.jsonl.gz"  # the store, gzipped (hearsight/results.py)
    with gzip.open(results, "rt", encoding="utf-8") if results.is_file() else open(os.devnull) as f:
        rows = sum(1 for line in f if line.strip())
    terms = PRIVATE_TERMS.read_text(encoding="utf-8").splitlines() if PRIVATE_TERMS.is_file() else []
    return {"song folders": len(song_folders()), "results rows": rows,
            "private terms": sum(1 for t in terms if t.strip() and not t.startswith("#"))}


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[union-attr]  # ty: ignore[missing-union-attribute]
    how = HOW + (f" ({SETTING_FILE})" if SETTING_FILE else "")
    rows = [("ROOT", ROOT, ""), ("DATA", DATA, ""), ("PRIVATE", PRIVATE, how), ("SONGS", SONGS, ""),
            ("NOTES", NOTES, ""), ("RESULTS", RESULTS, ""), ("PRIVATE_TERMS", PRIVATE_TERMS, ""), ("BOOKS", BOOKS, ""), ("OUT", OUT, "")]
    for name, path, set_by in rows:
        print("\t".join([name, str(path), "exists" if path.exists() else "missing", set_by]).rstrip("\t"))
    for name, n in counts().items():
        print(f"{name}\t{n}")


if __name__ == "__main__":
    main()
