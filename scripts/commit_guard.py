"""The repository's content rules, checked on what is about to be committed (git hooks in .githooks/).

The repository may become public (CLAUDE.md, Content rules), so a commit must not carry:
  - the private test songs: the folder names of songs/ in the private folder (`HEARSIGHT_PRIVATE`, default `data/`:
    hearsight/paths.py; never committed, read here on each machine) in
    the added lines, the file names or the commit message. A name of two words or more is looked for with
    underscores or spaces (my_song, "my song"); a one-word name (a plain word) only as a path,
    songs/<name>, since the word alone is too common to tell; a song named after a scale is skipped, and
    so are the made-up demo_* songs of scripts/demo_songs.py;
  - the terms of the private folder's private_terms.txt, one a line (never committed, so that the list does not name them
    itself): the addresses of the sites scores and tabs come from, and anything else to keep out;
  - the committer's own e-mail address (git config user.email), and machine-local paths with the user name;
  - data and binaries: anything under data/ or out/, audio, MIDI, scores, model weights, files over 5 MB.
What it cannot see: lyrics, a song named in other words, results that point at a song without naming it.
A private folder set on purpose (HEARSIGHT_PRIVATE or .hearsight-private) that is missing fails the check: passing
would let the song names through. With none set and no songs/ (a public clone), it says so and runs the rest.

Hooks (`git config core.hooksPath .githooks`, once per clone): pre-commit and commit-msg run this script,
pre-push runs scripts/quick_check.py. `git commit --no-verify` skips them: only for a reason said in the
commit message.

Usage:
  uv run --no-sync scripts/commit_guard.py               the staged changes (pre-commit)
  uv run --no-sync scripts/commit_guard.py --message F   a commit message file (commit-msg)
  uv run --no-sync scripts/commit_guard.py --range A..B  commits already made (a branch before merging it)
      exit code 1 when something is found, with each finding on its own line
"""

import argparse
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from hearsight import paths  # noqa: E402

SCALE_NAMES = ROOT / "hearsight" / "pitch.py"  # a test song named after a scale is not named by the scale's name
DEMO = "demo_"  # the made-up songs of scripts/demo_songs.py, named in the code: not private
BINARY = {".wav", ".mp3", ".flac", ".ogg", ".m4a", ".aac", ".opus", ".mid", ".midi", ".pdf", ".mxl", ".musicxml",
          ".gp", ".gp5", ".gpx", ".onnx", ".ckpt", ".pt", ".pth", ".safetensors", ".bin", ".npz", ".npy", ".h5",
          ".tflite", ".mlmodel", ".mlpackage", ".apk", ".ipa"}
MAX_BYTES = 5_000_000


def git(*args: str, check: bool = True) -> str:
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, encoding="utf-8",
                          errors="replace", check=check).stdout


def main_data() -> Path:
    """The main checkout's data/ (a worktree has no private files of its own); this copy's data/ outside a git
    repository, as in a build from an exported tree (Vercel's: scripts/site_check.py imports this module)."""
    common = git("rev-parse", "--path-format=absolute", "--git-common-dir", check=False).strip()
    return Path(common).parent / "data" if common else ROOT / "data"


# The private folder as hearsight/paths.py sets it (a worktree reads its main checkout's setting); with none set, the
# main checkout's data/ (main_data). Never committed
PRIVATE = paths.PRIVATE if paths.configured() else main_data()
SONGS = PRIVATE / "songs"
PRIVATE_TERMS = PRIVATE / "private_terms.txt"  # one term a line (the score and tab sites' addresses...), # comments


def private_folder() -> None:
    """Stop when the private folder was set but isn't there; say so when there are no songs to look for."""
    if paths.configured() and not PRIVATE.is_dir():
        how = paths.ENV if paths.HOW == "env" else str(paths.SETTING_FILE)
        print(f"commit_guard: the private folder set by {how} is missing ({PRIVATE}): the song names can't be "
              "checked. Fix the setting (README, The private folder)")
        sys.exit(1)
    if not SONGS.is_dir():
        print(f"commit_guard: no private songs folder ({SONGS}): the generic checks only", file=sys.stderr)


def song_patterns() -> list[tuple[str, re.Pattern[str]]]:
    """(song, pattern) for each private song folder: see the module docstring."""
    out = []
    terms = SCALE_NAMES.read_text(encoding="utf-8").lower() if SCALE_NAMES.exists() else ""
    for d in sorted(SONGS.iterdir()) if SONGS.is_dir() else []:
        if not d.is_dir() or d.name.replace("_", " ") in terms or d.name.startswith(DEMO):
            continue
        words = d.name.split("_")
        if len(words) >= 2:
            pat = r"(?<![a-z0-9])" + r"[_\s-]+".join(map(re.escape, words)) + r"(?![a-z0-9])"
        else:
            pat = r"songs[/\\]" + re.escape(d.name) + r"(?![a-z0-9_])"
        out.append((d.name, re.compile(pat, re.IGNORECASE)))
    return out


def private_terms() -> list[tuple[str, re.Pattern[str]]]:
    listed = PRIVATE_TERMS.read_text(encoding="utf-8").splitlines() if PRIVATE_TERMS.exists() else []
    terms = [(f"private term {t.strip()}", re.compile(re.escape(t.strip()), re.IGNORECASE))
             for t in listed if t.strip() and not t.startswith("#")]
    email = git("config", "user.email", check=False).strip()
    if email:
        terms.append(("the committer's e-mail", re.compile(re.escape(email), re.IGNORECASE)))
    home = Path.home()
    terms.append(("a local path with the user name", re.compile(re.escape(home.name) + r"[/\\](git|Documents|AppData)",
                                                                re.IGNORECASE)))
    return [(f"song {name}", p) for name, p in song_patterns()] + terms


def check_text(where: str, lines: list[str], terms: list[tuple[str, re.Pattern[str]]]) -> list[str]:
    found = []
    for n, line in enumerate(lines, 1):
        for what, pat in terms:
            if pat.search(line):
                found.append(f"{where}:{n}: {what}: {line.strip()[:120]}")
    return found


def check_diff(diff_args: list[str], terms: list[tuple[str, re.Pattern[str]]]) -> list[str]:
    """The added lines and the files of `git diff <diff_args>`."""
    found = []
    for status_line in git("diff", "--name-status", "--no-renames", *diff_args).splitlines():
        status, path = status_line.split("\t", 1)
        if status == "D":
            continue
        p = Path(path)
        if p.parts and p.parts[0] in ("data", "out"):
            found.append(f"{path}: under {p.parts[0]}/ (never committed)")
        if p.suffix.lower() in BINARY:
            found.append(f"{path}: a {p.suffix} file (audio, scores and model weights stay out of the repository)")
        found += [f"{path}: {what} in the file name" for what, pat in terms if pat.search(path)]
    for line in git("diff", "--numstat", "--no-renames", *diff_args).splitlines():
        added, _, path = line.split("\t", 2)
        if added == "-" and Path(path).suffix.lower() not in BINARY:
            found.append(f"{path}: a binary file")
    if "--cached" in diff_args:
        for path in git("diff", "--name-only", "--diff-filter=AM", "--cached").splitlines():
            f = ROOT / path
            if f.is_file() and f.stat().st_size > MAX_BYTES:
                found.append(f"{path}: {f.stat().st_size / 1e6:.1f} MB (over {MAX_BYTES / 1e6:.0f} MB)")
    path, n = "?", 0
    for line in git("diff", "-U0", "--no-renames", "--no-color", *diff_args).splitlines():
        if line.startswith("+++ "):
            path = line[6:] if line.startswith("+++ b/") else line[4:]
        elif line.startswith("@@"):
            n = int(re.match(r"@@ -\S+ \+(\d+)", line).group(1)) - 1  # type: ignore[union-attr]
        elif line.startswith("+"):
            n += 1
            found += [f"{path}:{n}: {what}: {line[1:].strip()[:120]}" for what, pat in terms if pat.search(line[1:])]
    return found


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[union-attr]
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--message", type=Path, help="a commit message file (the commit-msg hook)")
    ap.add_argument("--range", help="commits already made, A..B: their changes and their messages")
    args = ap.parse_args()
    private_folder()
    terms = private_terms()
    if args.message:
        lines = [x for x in args.message.read_text(encoding="utf-8").splitlines() if not x.startswith("#")]
        found = check_text("commit message", lines, terms)
    elif args.range:
        found = check_diff([args.range.replace("..", "...", 1) if "..." not in args.range else args.range], terms)
        for sha in git("rev-list", args.range).split():
            found += check_text(f"message of {sha[:9]}", git("log", "-1", "--format=%B", sha).splitlines(), terms)
    else:
        found = check_diff(["--cached"], terms)
    if found:
        print("commit_guard: the repository may become public; this would put private content in it:")
        print("\n".join(f"  {f}" for f in found))
        print("Fix it, or skip with --no-verify only for a reason said in the commit message.")
        sys.exit(1)
    print(f"commit_guard: nothing private found ({len(terms)} terms)")


if __name__ == "__main__":
    main()
