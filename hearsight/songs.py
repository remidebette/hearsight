"""Real test songs: one folder per song in songs/<name>/ of the private folder (`HEARSIGHT_PRIVATE`, default
`data/`: hearsight/paths.py), never committed.

  capture.wav, capture.json   the recording (live_piano.py --log <private>/songs/<name>/capture.json,
                              or a file you own saved as capture.wav), 16 kHz mono
  capture_full.wav            the same recording at 48 kHz stereo
  sheets/                     scores and tabs you own: PDFs, Guitar Pro, MuseScore files
  reference.mid               the song's notes, one track per instrument
  score.musicxml              the score, when there is one (chord symbols, bars)
  chords.json                 the song's chords, by source (hearsight/chordfile.py)
  aligned.mid                 reference.mid warped onto the capture (scripts/align_score.py)

The scripts take a song name ("my_song") or a path. Model outputs stay in out/ (they can be made
again), named by song. Without the private folder's songs/ (a public clone), every() lists none and need() stops
with one line saying so. Standard library only: imported from every environment.
"""

from pathlib import Path

from hearsight import paths

ROOT = paths.ROOT
SONGS = paths.SONGS


def every() -> list[Path]:
    """Every song folder, by name: none without the private folder's songs/ (for the tools that list songs)."""
    return paths.song_folders(SONGS)


def need() -> list[Path]:
    """Every song folder, by name, or a stop with one line when there is no songs/ folder (for the tools that need
    the real songs)."""
    return paths.need_songs(SONGS)


def folder(song: str | Path) -> Path | None:
    """The song's folder, from a name, a folder or any file in it (None if it isn't a song)."""
    p = Path(song)
    if (SONGS / str(song)).is_dir():
        return SONGS / str(song)
    p = p.resolve()
    for d in (p, *p.parents):
        if d.parent == SONGS:
            return d
    return None


def name(path: str | Path) -> str:
    """A short name for outputs: the song's name for its files, else the file's stem."""
    d = folder(path)
    return d.name if d else Path(path).stem


def file(song: str | Path, kind: str) -> Path:
    """A file of the song ("capture.wav", "chords.json", ...); a path to a file of that type is
    taken as it is."""
    if Path(song).is_file() and Path(song).suffix == Path(kind).suffix:
        return Path(song)
    d = folder(song)
    if d is None and not SONGS.is_dir():
        raise SystemExit(f"{song}: no such file. {paths.no_songs(SONGS)}")
    if d is None:
        raise SystemExit(f"{song}: no such file, and no song folder {SONGS / str(song)}")
    return d / kind
